import assert from "node:assert/strict";
import { execFile } from "node:child_process";
import { copyFile, mkdtemp, rm, writeFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { promisify } from "node:util";
import test from "node:test";
import sharp from "sharp";
import { deltaE, parseHex } from "../color-math.mjs";

const execFileAsync = promisify(execFile);
const scriptsDir = dirname(dirname(fileURLToPath(import.meta.url)));
const measureScript = join(scriptsDir, "measure-colors.mjs");
const verifyScript = join(scriptsDir, "verify.mjs");

async function createTempDir(t) {
  const dir = await mkdtemp(join(tmpdir(), "design-dna-colors-"));
  t.after(() => rm(dir, { recursive: true, force: true }));
  return dir;
}

async function run(script, args, expectedCode = 0) {
  try {
    const result = await execFileAsync(process.execPath, [script, ...args], {
      cwd: scriptsDir,
      maxBuffer: 10 * 1024 * 1024,
    });
    assert.equal(expectedCode, 0, `expected exit ${expectedCode}, got 0`);
    return result;
  } catch (error) {
    assert.equal(error.code, expectedCode, error.stderr || error.message);
    return { stdout: error.stdout, stderr: error.stderr };
  }
}

async function measure(image, args = []) {
  const { stdout } = await run(measureScript, [image, ...args]);
  return JSON.parse(stdout);
}

async function saveSpec(dir, name, spec) {
  const file = join(dir, name);
  await writeFile(file, JSON.stringify(spec));
  return file;
}

async function verify(image, specFile, expectedCode = 0, args = []) {
  const { stdout } = await run(verifyScript, [image, specFile, ...args], expectedCode);
  return JSON.parse(stdout);
}

async function writeRgb(file, width, height, pixelAt) {
  const data = Buffer.alloc(width * height * 3);
  for (let y = 0; y < height; y++) {
    for (let x = 0; x < width; x++) {
      const offset = (y * width + x) * 3;
      const color = pixelAt(x, y);
      data[offset] = color[0];
      data[offset + 1] = color[1];
      data[offset + 2] = color[2];
    }
  }
  await sharp(data, { raw: { width, height, channels: 3 } }).png().toFile(file);
}

test("measure -> verify reuses the persisted k for plain, embedded, and legacy specs", async (t) => {
  const dir = await createTempDir(t);
  const image = join(dir, "gradient.png");
  await writeRgb(image, 400, 80, (x) => {
    const amount = x / 399;
    return [Math.round(255 * (1 - amount)), 0, Math.round(255 * amount)];
  });

  const defaultMeasurement = await measure(image);
  assert.equal(defaultMeasurement.measurement.k, 8);
  const defaultSpec = await saveSpec(dir, "default.json", defaultMeasurement);
  assert.equal((await verify(image, defaultSpec)).pass, true);

  const legacyMeasurement = structuredClone(defaultMeasurement);
  delete legacyMeasurement.measurement;
  const legacySpec = await saveSpec(dir, "legacy.json", legacyMeasurement);
  const legacyReport = await verify(image, legacySpec);
  assert.equal(legacyReport.measurement.k, 8);
  assert.equal(legacyReport.pass, true);

  const customMeasurement = await measure(image, ["--k", "3"]);
  assert.equal(customMeasurement.measurement.k, 3);
  const customSpec = await saveSpec(dir, "custom.json", customMeasurement);
  const customReport = await verify(image, customSpec);
  assert.equal(customReport.measurement.k, 3);
  assert.equal(customReport.pass, true);

  const embeddedSpec = await saveSpec(dir, "embedded.json", {
    design_system: {
      color: {
        measured_palette: customMeasurement.palette,
        measurement: customMeasurement.measurement,
      },
    },
  });
  const embeddedReport = await verify(image, embeddedSpec);
  assert.equal(embeddedReport.measurement.k, 3);
  assert.equal(embeddedReport.pass, true);
});

test("a significant wrong implementation cluster cannot be averaged away", async (t) => {
  const dir = await createTempDir(t);
  const reference = join(dir, "white.png");
  const implementation = join(dir, "white-with-black.png");
  await writeRgb(reference, 100, 100, () => [255, 255, 255]);
  await writeRgb(implementation, 100, 100, (x) =>
    x < 4 ? [0, 0, 0] : [255, 255, 255]
  );

  const specFile = await saveSpec(dir, "white.json", await measure(reference));
  const report = await verify(implementation, specFile, 2);
  const black = report.implementationClusters.find((c) => c.imageHex === "#000000");
  assert.ok(black);
  assert.equal(black.imageCoverage, 0.04);
  assert.ok(black.deltaE > 90);
  assert.ok(report.maxDeltaE > 90);
  assert.equal(report.pass, false);
});

test("a large wrong region matched to a rare reference color still fails", async (t) => {
  const dir = await createTempDir(t);
  const reference = join(dir, "rare-black.png");
  const implementation = join(dir, "large-gray.png");
  await writeRgb(reference, 100, 100, (x, y) =>
    y * 100 + x < 40 ? [0, 0, 0] : [255, 255, 255]
  );
  await writeRgb(implementation, 100, 100, (x, y) =>
    y * 100 + x < 1750 ? [85, 85, 85] : [255, 255, 255]
  );

  const specFile = await saveSpec(dir, "rare.json", await measure(reference));
  const report = await verify(implementation, specFile, 2);
  const gray = report.implementationClusters.find((c) => c.imageHex === "#555555");
  assert.ok(gray);
  assert.equal(gray.imageCoverage, 0.175);
  assert.ok(gray.deltaE > 20);
  assert.ok(report.coverageDrift < report.thresholds.coverageDrift);
  assert.equal(report.pass, false);
});

test("a missing significant reference color is checked in the reverse direction", async (t) => {
  const dir = await createTempDir(t);
  const reference = join(dir, "black-and-white.png");
  const implementation = join(dir, "only-white.png");
  await writeRgb(reference, 100, 100, (x) =>
    x < 10 ? [0, 0, 0] : [255, 255, 255]
  );
  await writeRgb(implementation, 100, 100, () => [255, 255, 255]);

  const specFile = await saveSpec(dir, "black-and-white.json", await measure(reference));
  const report = await verify(implementation, specFile, 2);
  const missingBlack = report.entries.find((entry) => entry.specHex === "#000000");
  assert.ok(missingBlack);
  assert.equal(missingBlack.nearestImageHex, "#ffffff");
  assert.ok(missingBlack.deltaE > 90);
  assert.equal(report.pass, false);
});

test("a sub-percent remnant does not preserve a significant reference color", async (t) => {
  const dir = await createTempDir(t);
  const reference = join(dir, "ten-percent-black.png");
  const implementation = join(dir, "trace-black.png");
  await writeRgb(reference, 100, 100, (x, y) =>
    y * 100 + x < 1000 ? [0, 0, 0] : [255, 255, 255]
  );
  await writeRgb(implementation, 100, 100, (x, y) =>
    y * 100 + x < 10 ? [0, 0, 0] : [255, 255, 255]
  );

  const specFile = await saveSpec(dir, "reference.json", await measure(reference));
  const report = await verify(implementation, specFile, 2);
  const missingBlack = report.entries.find((entry) => entry.specHex === "#000000");
  assert.ok(missingBlack);
  assert.equal(missingBlack.imageCoverage, 0.001);
  assert.equal(missingBlack.nearestImageHex, "#ffffff");
  assert.ok(missingBlack.deltaE > 90);
  assert.ok(report.coverageDrift < report.thresholds.coverageDrift);
  assert.equal(report.pass, false);
});

test("entry deltaE always describes its nearestImageHex", async (t) => {
  const dir = await createTempDir(t);
  const reference = join(dir, "reference.png");
  const implementation = join(dir, "implementation.png");
  await writeRgb(reference, 100, 100, (x) =>
    x < 50 ? [0, 0, 0] : [255, 255, 255]
  );
  await writeRgb(implementation, 100, 100, (x) => {
    if (x < 25) return [20, 20, 20];
    if (x < 50) return [80, 80, 80];
    return [245, 245, 245];
  });

  const specFile = await saveSpec(dir, "reference.json", await measure(reference));
  const report = await verify(implementation, specFile, 2);
  for (const entry of report.entries) {
    const expected = Number(
      deltaE(parseHex(entry.specHex), parseHex(entry.nearestImageHex)).toFixed(2)
    );
    assert.equal(entry.deltaE, expected);
  }
});

test("bounded sampling preserves both colors in alternating 1 px stripes", async (t) => {
  const dir = await createTempDir(t);
  const stripes = join(dir, "stripes.png");
  await writeRgb(stripes, 800, 400, (x) =>
    x % 2 === 0 ? [255, 0, 0] : [0, 0, 255]
  );

  const result = await measure(stripes);
  assert.equal(result.measurement.sampling.sampled_pixels, 160_000);
  const red = result.palette.find((entry) => entry.hex === "#ff0000");
  const blue = result.palette.find((entry) => entry.hex === "#0000ff");
  assert.ok(red, "red stripe color should be sampled");
  assert.ok(blue, "blue stripe color should be sampled");
  assert.ok(red.coverage > 0.48 && red.coverage < 0.52);
  assert.ok(blue.coverage > 0.48 && blue.coverage < 0.52);
});

test("accent assignment favors perceptual separation over tinted surface area", async (t) => {
  const dir = await createTempDir(t);
  const image = join(dir, "dark-dashboard.png");
  await writeRgb(image, 100, 100, (x, y) => {
    const index = y * 100 + x;
    if (index < 250) return [243, 246, 254];
    if (index < 500) return [110, 231, 255];
    if (index < 1300) return [27, 37, 63];
    return [15, 21, 38];
  });

  const result = await measure(image);
  assert.equal(result.palette.find((entry) => entry.role === "text")?.hex, "#f3f6fe");
  assert.equal(result.palette.find((entry) => entry.role === "accent")?.hex, "#6ee7ff");
  assert.equal(
    result.palette.find((entry) => entry.hex === "#1b253f")?.role,
    "unassigned"
  );
});

test("coverage drift reports enough precision to explain a boundary failure", async (t) => {
  const dir = await createTempDir(t);
  const reference = join(dir, "reference.png");
  const implementation = join(dir, "implementation.png");
  await writeRgb(reference, 100, 100, (x, y) =>
    y * 100 + x < 10 ? [0, 0, 0] : [255, 255, 255]
  );
  await writeRgb(implementation, 100, 100, (x, y) =>
    y * 100 + x < 1761 ? [0, 0, 0] : [255, 255, 255]
  );

  const specFile = await saveSpec(dir, "reference.json", await measure(reference));
  const report = await verify(implementation, specFile, 2);
  assert.equal(report.coverageDrift, 0.3502);
  assert.equal(report.thresholds.coverageDrift, 0.35);
  assert.equal(report.pass, false);
});

test("unequal sampling strata retain true coverage after a one-pixel stripe shift", async (t) => {
  const dir = await createTempDir(t);
  const reference = join(dir, "stripes.png");
  const shifted = join(dir, "shifted-stripes.png");
  await writeRgb(reference, 600, 400, (x) => x % 3 === 0 ? [0, 0, 0] : [255, 255, 255]);
  await writeRgb(shifted, 600, 400, (x) => x % 3 === 1 ? [0, 0, 0] : [255, 255, 255]);

  const original = await measure(reference);
  const translated = await measure(shifted);
  for (const result of [original, translated]) {
    assert.equal(result.measurement.sampling.sampled_pixels, 160_000);
    assert.equal(result.measurement.sampling.weighting, "stratum_size");
    const black = result.palette.find((entry) => entry.hex === "#000000");
    assert.ok(Math.abs(black.coverage - 1 / 3) < 0.01);
    assert.equal(result.palette.find((entry) => entry.role === "background").hex, "#ffffff");
  }
  const specFile = await saveSpec(dir, "stripes.json", original);
  const report = await verify(shifted, specFile);
  assert.equal(report.meanDeltaE, 0);
  assert.ok(report.coverageDrift < 0.02);
});

test("stratum weights also determine RGB cluster centroids", async (t) => {
  const dir = await createTempDir(t);
  const image = join(dir, "weighted-centroid.png");
  await writeRgb(image, 600, 400, (x, y) => {
    if (y >= 200) return [255, 255, 255];
    return x % 3 === 0 ? [0, 0, 0] : [30, 30, 30];
  });
  const result = await measure(image, ["--k", "2"]);
  assert.deepEqual(result.palette.map(({ hex, coverage }) => ({ hex, coverage })), [
    { hex: "#141414", coverage: 0.5 },
    { hex: "#ffffff", coverage: 0.5 },
  ]);
});

test("JPEG format detection ignores filenames and verification reuses its merge threshold", async (t) => {
  const dir = await createTempDir(t);
  const source = join(dir, "source.png");
  const jpeg = join(dir, "reference.jpg");
  const renamed = join(dir, "jpeg-with-png-extension.png");
  const decoded = join(dir, "decoded.png");
  await writeRgb(source, 100, 100, (x, y) => {
    const index = y * 100 + x;
    return index < 500 ? [78, 78, 78] : index < 2500 ? [85, 85, 85] : [96, 96, 96];
  });
  await sharp(source).jpeg({ quality: 100, chromaSubsampling: "4:4:4" }).toFile(jpeg);
  await copyFile(jpeg, renamed);
  await sharp(jpeg).png().toFile(decoded);
  const reference = await measure(jpeg);
  const renamedMeasurement = await measure(renamed);
  assert.equal(reference.source.format, "jpeg");
  assert.equal(reference.measurement.merge_delta_e, 5);
  assert.equal(renamedMeasurement.source.format, "jpeg");
  assert.equal(renamedMeasurement.measurement.merge_delta_e, 5);
  assert.deepEqual(renamedMeasurement.palette, reference.palette);
  assert.equal((await measure(decoded)).measurement.merge_delta_e, 2.5);

  const standalone = await saveSpec(dir, "reference.json", reference);
  const report = await verify(decoded, standalone);
  assert.equal(report.measurement.merge_delta_e, 5);
  assert.equal(report.coverageDrift, 0);
  const embedded = await saveSpec(dir, "embedded.json", {
    design_system: { color: { measured_palette: reference.palette, measurement: reference.measurement } },
  });
  assert.equal((await verify(decoded, embedded)).pass, true);

  const legacy = structuredClone(reference);
  delete legacy.measurement;
  delete legacy.source.format;
  const legacyFile = await saveSpec(dir, "legacy-jpeg.json", legacy);
  const legacyReport = await verify(decoded, legacyFile);
  assert.equal(legacyReport.measurement.merge_delta_e, 5);
  assert.ok(legacyReport.limitations.some((message) => message.includes("source filename")));
});

test("custom alpha background and color-math identity are persisted and reused", async (t) => {
  const dir = await createTempDir(t);
  const image = join(dir, "transparent.png");
  const data = Buffer.alloc(100 * 100 * 4);
  for (let i = 0; i < 1000; i++) data.set([255, 0, 0, 255], i * 4);
  await sharp(data, { raw: { width: 100, height: 100, channels: 4 } }).png().toFile(image);
  const defaultMeasurement = await measure(image);
  assert.equal(defaultMeasurement.palette.find((entry) => entry.role === "background").hex, "#ffffff");
  const reference = await measure(image, ["--background", "#102030", "--merge-delta-e", "1"]);
  assert.equal(reference.palette.find((entry) => entry.role === "background").hex, "#102030");
  assert.equal(reference.measurement.alpha_background, "#102030");
  assert.equal(reference.measurement.merge_delta_e, 1);
  assert.equal(reference.measurement.color_space, "srgb");
  assert.deepEqual(reference.measurement.color_difference, { method: "CIE76", white_point: "D65" });
  const specFile = await saveSpec(dir, "transparent.json", reference);
  const report = await verify(image, specFile);
  assert.equal(report.measurement.alpha_background, "#102030");
  assert.equal(report.measurement.merge_delta_e, 1);
  assert.equal(report.meanDeltaE, 0);
});

test("coverage drift exactly at 0.35 passes despite binary floating-point noise", async (t) => {
  const dir = await createTempDir(t);
  const reference = join(dir, "reference.png");
  const implementation = join(dir, "implementation.png");
  await writeRgb(reference, 100, 100, (x, y) => y * 100 + x < 1000 ? [0, 0, 0] : [255, 255, 255]);
  await writeRgb(implementation, 100, 100, (x, y) => y * 100 + x < 2750 ? [0, 0, 0] : [255, 255, 255]);
  const specFile = await saveSpec(dir, "reference.json", await measure(reference));
  const report = await verify(implementation, specFile);
  assert.equal(report.coverageDrift, 0.35);
  assert.equal(report.pass, true);
});

test("palette mode permits area changes while reporting its limited scope", async (t) => {
  const dir = await createTempDir(t);
  const reference = join(dir, "reference.png");
  const implementation = join(dir, "implementation.png");
  await writeRgb(reference, 100, 100, (x) => x < 50 ? [0, 0, 0] : [255, 255, 255]);
  await writeRgb(implementation, 100, 100, (x) => x < 10 ? [0, 0, 0] : [255, 255, 255]);
  const specFile = await saveSpec(dir, "reference.json", await measure(reference));
  const distribution = await verify(implementation, specFile, 2);
  assert.equal(distribution.mode, "distribution");
  assert.equal(distribution.coverageCheckApplied, true);
  const { stdout, stderr } = await run(verifyScript, [implementation, specFile, "--mode", "palette"]);
  const palette = JSON.parse(stdout);
  assert.equal(palette.mode, "palette");
  assert.equal(palette.scope, "color_palette_only");
  assert.equal(palette.coverageCheckApplied, false);
  assert.equal(palette.coverageDrift, 0.8);
  assert.equal(palette.pass, true);
  assert.match(stderr, /PASS.*color-palette diagnostics only/);
});

test("palette mode still fails omitted reference colors and unexpected image colors", async (t) => {
  const dir = await createTempDir(t);
  const blackAndWhite = join(dir, "black-and-white.png");
  const white = join(dir, "white.png");
  await writeRgb(blackAndWhite, 100, 100, (x) => x < 10 ? [0, 0, 0] : [255, 255, 255]);
  await writeRgb(white, 100, 100, () => [255, 255, 255]);
  const twoColorSpec = await saveSpec(dir, "two-colors.json", await measure(blackAndWhite));
  const whiteSpec = await saveSpec(dir, "white.json", await measure(white));
  for (const [image, spec] of [[white, twoColorSpec], [blackAndWhite, whiteSpec]]) {
    const report = await verify(image, spec, 2, ["--mode", "palette"]);
    assert.ok(report.maxDeltaE > 90);
    assert.equal(report.pass, false);
  }
});

test("invalid reference palettes produce field-specific errors without reports or stacks", async (t) => {
  const dir = await createTempDir(t);
  const image = join(dir, "white.png");
  await writeRgb(image, 10, 10, () => [255, 255, 255]);
  const cases = [
    [{ palette: [] }, /palette.*non-empty/],
    [{ palette: [{ hex: "#fff", coverage: 1 }] }, /palette\[0\]\.hex/],
    [{ palette: [{ hex: "#fffffg", coverage: 1 }] }, /palette\[0\]\.hex/],
    [{ palette: [{ hex: "#ffffff", coverage: "1" }] }, /palette\[0\]\.coverage/],
    [{ palette: [{ hex: "#ffffff", coverage: -1 }] }, /palette\[0\]\.coverage/],
    [{ palette: [{ hex: "#ffffff", coverage: 0.8 }] }, /coverage must sum to 1/],
    [{ design_system: { color: { measured_palette: [{ hex: "#ffffff", coverage: null }] } } }, /design_system\.color\.measured_palette\[0\]\.coverage/],
  ];
  for (const [i, [spec, message]] of cases.entries()) {
    const specFile = await saveSpec(dir, `invalid-${i}.json`, spec);
    const { stdout, stderr } = await run(verifyScript, [image, specFile], 1);
    assert.equal(stdout, "");
    assert.match(stderr, message);
    assert.doesNotMatch(stderr, /TypeError|\n\s+at /);
  }
  const overflowingNumber = join(dir, "infinite.json");
  await writeFile(overflowingNumber, '{"palette":[{"hex":"#ffffff","coverage":1e309}]}');
  assert.match((await run(verifyScript, [image, overflowingNumber], 1)).stderr, /coverage.*finite/);
});

test("invalid CLI options and unsupported measurement settings fail explicitly", async (t) => {
  const dir = await createTempDir(t);
  const image = join(dir, "white.png");
  await writeRgb(image, 10, 10, () => [255, 255, 255]);
  for (const args of [
    ["--k", "NaN"], ["--k", "0"], ["--k", "17"], ["--k", "2.5"], ["--k"],
    ["--k", "8", "--k", "3"], ["--background", "#fff"], ["--merge-delta-e", "-1"],
    ["--merge-delta-e", "Infinity"], ["--unknown", "x"], ["extra.png"],
  ]) {
    const { stdout, stderr } = await run(measureScript, [image, ...args], 1);
    assert.equal(stdout, "");
    assert.match(stderr, /^error:/);
  }
  const reference = await measure(image);
  const specFile = await saveSpec(dir, "valid.json", reference);
  for (const args of [["--mode", "bad"], ["--mode"], ["--unknown"]]) {
    assert.match((await run(verifyScript, [image, specFile, ...args], 1)).stderr, /^error:/);
  }
  const invalidSettings = [
    ["k", 17], ["alpha_background", "#fff"], ["merge_delta_e", -1], ["color_space", "lab"],
    ["color_difference", { method: "CIEDE2000", white_point: "D65" }],
    ["color_difference", { method: "CIE76", white_point: "D65", observer: 10 }],
    ["sampling", { method: "deterministic_stratified", max_pixels: 100 }],
    ["sampling", { method: "deterministic_stratified", resize: "nearest" }],
    ["gamma", 2.2],
  ];
  for (const [name, value] of invalidSettings) {
    const invalid = structuredClone(reference);
    invalid.measurement[name] = value;
    const invalidFile = await saveSpec(dir, `${name}.json`, invalid);
    const { stdout, stderr } = await run(verifyScript, [image, invalidFile], 1);
    assert.equal(stdout, "");
    assert.ok(stderr.includes(`measurement.${name}`));
  }
});
