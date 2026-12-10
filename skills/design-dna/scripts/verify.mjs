#!/usr/bin/env node
// Color-palette diagnostics for the design-dna skill, not overall visual review.
//
// Usage:
//   node scripts/verify.mjs implementation.png measured.json
//     [--mode distribution|palette]
//
// Both modes check mean ΔE <= 5 and bidirectional significant-color max ΔE <= 20.
// Distribution mode also checks coverage drift <= 0.35. Palette mode reports
// coverage drift without using it as a gate, for different content/layouts.
// Exit code 0 = palette checks pass, 2 = checks fail, 1 = invalid input/tool error.

import { readFileSync } from "node:fs";
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { dirname, extname, join } from "node:path";
import { COLOR_DIFFERENCE, COLOR_SPACE, deltaE, parseHex } from "./color-math.mjs";

const usage = "usage: node scripts/verify.mjs <implementation-image> <reference.json> [--mode distribution|palette]";
const SIGNIFICANT_COVERAGE = 0.005;
const COVERAGE_SUM_TOLERANCE = 0.001; // Measurement rounds up to 16 entries to 4 decimals.
const FLOAT_EPSILON = 1e-12;

function parseArguments(values) {
  const positional = [];
  let mode = "distribution", modeSeen = false, positionalOnly = false;
  for (let i = 0; i < values.length; i++) {
    const value = values[i];
    if (!positionalOnly && value === "--") {
      positionalOnly = true;
    } else if (!positionalOnly && value.startsWith("--")) {
      if (value !== "--mode") throw new Error(`unknown option ${value}`);
      if (modeSeen) throw new Error("duplicate option --mode");
      modeSeen = true;
      mode = values[++i];
      if (!["distribution", "palette"].includes(mode)) {
        throw new Error("--mode must be distribution or palette");
      }
    } else {
      positional.push(value);
    }
  }
  if (positional.length !== 2) throw new Error("an implementation image and a reference JSON file are required");
  return { imgFile: positional[0], specFile: positional[1], mode };
}

function isObject(value) {
  return value !== null && typeof value === "object" && !Array.isArray(value);
}

function readReference(file) {
  let contents;
  try {
    contents = readFileSync(file, "utf8");
  } catch (err) {
    throw new Error(`cannot read reference ${file}: ${err.message}`);
  }
  let spec;
  try {
    spec = JSON.parse(contents);
  } catch (err) {
    throw new Error(`invalid JSON in ${file}: ${err.message}`);
  }
  if (!isObject(spec)) throw new Error("reference must be a JSON object");
  const embedded = spec.design_system?.color;
  const palette = spec.palette ?? embedded?.measured_palette;
  const palettePath = spec.palette != null ? "palette" : "design_system.color.measured_palette";
  if (!Array.isArray(palette) || palette.length === 0) {
    throw new Error(`${palettePath} must be a non-empty array from measure-colors.mjs`);
  }
  let totalCoverage = 0;
  palette.forEach((entry, i) => {
    const path = `${palettePath}[${i}]`;
    if (!isObject(entry)) throw new Error(`${path} must be an object`);
    if (typeof entry.hex !== "string" || !/^#[0-9a-f]{6}$/i.test(entry.hex)) {
      throw new Error(`${path}.hex must be a six-digit hex color (#rrggbb)`);
    }
    if (typeof entry.coverage !== "number" || !Number.isFinite(entry.coverage) || entry.coverage < 0 || entry.coverage > 1) {
      throw new Error(`${path}.coverage must be a finite number from 0 to 1`);
    }
    if (entry.role !== undefined && typeof entry.role !== "string") {
      throw new Error(`${path}.role must be a string when provided`);
    }
    totalCoverage += entry.coverage;
  });
  if (Math.abs(totalCoverage - 1) > COVERAGE_SUM_TOLERANCE + FLOAT_EPSILON) {
    throw new Error(`${palettePath} coverage must sum to 1 (tolerance ${COVERAGE_SUM_TOLERANCE}); received ${totalCoverage}`);
  }

  const configuration = spec.measurement ?? embedded?.measurement ?? {};
  if (!isObject(configuration)) throw new Error("measurement must be an object when provided");
  return { spec, palette, configuration };
}

function measurementOptions(spec, configuration) {
  const warnings = [];
  const supportedSettings = new Set(["k", "merge_delta_e", "alpha_background", "color_space", "color_difference", "sampling"]);
  for (const key of Object.keys(configuration)) {
    if (!supportedSettings.has(key)) throw new Error(`unsupported measurement.${key}; reference settings cannot be reproduced`);
  }
  const k = configuration.k === undefined ? 8 : configuration.k;
  if (!Number.isInteger(k) || k < 2 || k > 16) {
    throw new Error("measurement.k must be an integer from 2 to 16");
  }
  const background = configuration.alpha_background === undefined ? "#ffffff" : configuration.alpha_background;
  if (typeof background !== "string" || !/^#[0-9a-f]{6}$/i.test(background)) {
    throw new Error("measurement.alpha_background must be a six-digit hex color (#rrggbb)");
  }
  if (configuration.color_space !== undefined && configuration.color_space !== COLOR_SPACE) {
    throw new Error(`unsupported measurement.color_space; expected ${COLOR_SPACE}`);
  }
  if (configuration.color_difference !== undefined) {
    const difference = configuration.color_difference;
    if (!isObject(difference) || difference.method !== COLOR_DIFFERENCE.method || difference.white_point !== COLOR_DIFFERENCE.white_point) {
      throw new Error("unsupported measurement.color_difference; expected {method: 'CIE76', white_point: 'D65'}");
    }
    for (const key of Object.keys(difference)) {
      if (!["method", "white_point"].includes(key)) throw new Error(`unsupported measurement.color_difference.${key}`);
    }
  }

  const sampling = configuration.sampling;
  if (sampling !== undefined) {
    if (!isObject(sampling)) throw new Error("measurement.sampling must be an object");
    for (const key of Object.keys(sampling)) {
      if (!["method", "weighting", "max_pixels", "sampled_pixels"].includes(key)) {
        throw new Error(`unsupported measurement.sampling.${key}; reference settings cannot be reproduced`);
      }
    }
    if (sampling.method !== undefined && sampling.method !== "deterministic_stratified") {
      throw new Error("unsupported measurement.sampling.method; remeasure the reference with the current tool");
    }
    if (sampling.weighting !== undefined && sampling.weighting !== "stratum_size") {
      throw new Error("unsupported measurement.sampling.weighting; expected stratum_size");
    }
    if (sampling.max_pixels !== undefined && sampling.max_pixels !== 160_000) {
      throw new Error("unsupported measurement.sampling.max_pixels; expected 160000");
    }
    if (sampling.sampled_pixels !== undefined && (!Number.isInteger(sampling.sampled_pixels) || sampling.sampled_pixels < 1 || sampling.sampled_pixels > 160_000)) {
      throw new Error("measurement.sampling.sampled_pixels must be an integer from 1 to 160000");
    }
  }
  if (sampling?.weighting === undefined) {
    warnings.push("Legacy reference has no sampling-weight identity; remeasure it to avoid differences from the corrected weighted sampler.");
  }

  let mergeDeltaE = configuration.merge_delta_e;
  if (mergeDeltaE !== undefined) {
    if (typeof mergeDeltaE !== "number" || !Number.isFinite(mergeDeltaE) || mergeDeltaE < 0) {
      throw new Error("measurement.merge_delta_e must be a finite, non-negative number");
    }
  } else {
    // New measurements always persist this value. For legacy standalone files,
    // recover the old default from the recorded source; an embedded old DNA may
    // lack that evidence, so retain automatic detection and disclose the gap.
    if (typeof spec.source?.format === "string") {
      mergeDeltaE = spec.source.format.toLowerCase() === "jpeg" ? 5 : 2.5;
      warnings.push("Legacy merge threshold was inferred from source.format; remeasure to persist it explicitly.");
    } else if (typeof spec.source?.file === "string") {
      mergeDeltaE = [".jpg", ".jpeg"].includes(extname(spec.source.file).toLowerCase()) ? 5 : 2.5;
      warnings.push("Legacy merge threshold was inferred from the recorded source filename; remeasure to confirm the actual format and threshold.");
    } else {
      warnings.push("Legacy reference has no merge threshold or source format; the implementation format supplies the default. Remeasure the reference for a reproducible comparison.");
    }
  }
  return { k, background, mergeDeltaE, warnings };
}

function runMeasurement(image, options) {
  const here = dirname(fileURLToPath(import.meta.url));
  const argumentsList = [join(here, "measure-colors.mjs"), "--k", String(options.k), "--background", options.background];
  if (options.mergeDeltaE !== undefined) argumentsList.push("--merge-delta-e", String(options.mergeDeltaE));
  argumentsList.push("--", image);
  let out;
  try {
    out = execFileSync(process.execPath, argumentsList, { encoding: "utf8", stdio: ["ignore", "pipe", "pipe"] });
  } catch (err) {
    throw new Error(`cannot measure implementation: ${err.stderr?.trim() || err.message}`);
  }
  return JSON.parse(out);
}

function diagnose(imgFile, specFile, mode) {
  const { spec, palette: specPalette, configuration } = readReference(specFile);
  const options = measurementOptions(spec, configuration);
  const impl = runMeasurement(imgFile, options);
  const dE = (a, b) => deltaE(parseHex(a), parseHex(b));

  // Aggregate nearby implementation clusters for coverage; score each cluster
  // separately so a wrong color cannot be hidden by a group average.
  const assigned = specPalette.map(() => []);
  for (const c of impl.palette) {
    let best = 0, bd = Infinity;
    specPalette.forEach((s, i) => {
      const distance = dE(s.hex, c.hex);
      if (distance < bd) (bd = distance), (best = i);
    });
    assigned[best].push(c);
  }
  const significantImagePalette = impl.palette.filter((c) => c.coverage >= SIGNIFICANT_COVERAGE);
  const entries = specPalette.map((s, i) => {
    const cov = assigned[i].reduce((total, c) => total + c.coverage, 0);
    // A tiny remnant cannot preserve a significant reference color, in either
    // mode. The reverse comparison also detects missing reference colors.
    const candidates = s.coverage >= SIGNIFICANT_COVERAGE && significantImagePalette.length > 0
      ? significantImagePalette : impl.palette;
    let nearest, nearestDE = Infinity;
    for (const c of candidates) {
      const distance = dE(s.hex, c.hex);
      if (distance < nearestDE) (nearestDE = distance), (nearest = c.hex);
    }
    return {
      specHex: s.hex,
      role: s.role,
      nearestImageHex: nearest,
      deltaE: Number(nearestDE.toFixed(2)),
      specCoverage: s.coverage,
      imageCoverage: Number(cov.toFixed(4)),
    };
  });
  const implementationClusters = impl.palette.map((c) => {
    let nearestSpec, nearestRole, nearestDE = Infinity;
    for (const s of specPalette) {
      const distance = dE(s.hex, c.hex);
      if (distance < nearestDE) {
        nearestDE = distance;
        nearestSpec = s.hex;
        nearestRole = s.role;
      }
    }
    return {
      imageHex: c.hex,
      imageCoverage: c.coverage,
      nearestSpecHex: nearestSpec,
      nearestSpecRole: nearestRole,
      deltaE: Number(nearestDE.toFixed(2)),
    };
  });

  let meanDE = 0, imageWeight = 0, drift = 0;
  for (const c of implementationClusters) {
    meanDE += c.deltaE * c.imageCoverage;
    imageWeight += c.imageCoverage;
  }
  for (const entry of entries) drift += Math.abs(entry.specCoverage - entry.imageCoverage);
  meanDE = imageWeight > 0 ? meanDE / imageWeight : 0;
  const maxImplementationDE = Math.max(0, ...implementationClusters.filter((c) => c.imageCoverage >= SIGNIFICANT_COVERAGE).map((c) => c.deltaE));
  const maxReferenceDE = Math.max(0, ...entries.filter((e) => e.specCoverage >= SIGNIFICANT_COVERAGE).map((e) => e.deltaE));
  const maxDE = Math.max(maxImplementationDE, maxReferenceDE);
  const coverageCheckApplied = mode === "distribution";
  // Decimal coverages such as 0.9 / 0.725 can yield 0.3500000000000001.
  // This only absorbs floating-point noise; a drift of 0.3502 still fails.
  const pass = meanDE <= 5 + FLOAT_EPSILON && maxDE <= 20 && (!coverageCheckApplied || drift <= 0.35 + FLOAT_EPSILON);
  const report = {
    implementation: imgFile,
    reference: specFile,
    measurement: impl.measurement,
    scope: "color_palette_only",
    mode,
    limitations: [
      "PASS covers color-palette diagnostics only; it does not assess layout, typography, imagery, effects, or overall visual fidelity.",
      "Palette colors are clustered RGB centroids, not guaranteed original design tokens; role labels are heuristics.",
      "Coverage is estimated from weighted samples. Colors below 0.5% coverage do not contribute to the maximum-error gate.",
      "Transparency is composited over measurement.alpha_background; the reported colors depend on that background.",
      coverageCheckApplied
        ? "Distribution mode compares pixel-area coverage; changed content, crop, or viewport can change that coverage."
        : "Palette mode reports coverage drift without applying its threshold.",
      ...options.warnings,
    ],
    entries,
    implementationClusters,
    meanDeltaE: Number(meanDE.toFixed(2)),
    maxDeltaE: Number(maxDE.toFixed(2)),
    coverageDrift: Number(drift.toFixed(4)),
    coverageCheckApplied,
    thresholds: { meanDeltaE: 5, maxDeltaE: 20, coverageDrift: 0.35, significantCoverage: SIGNIFICANT_COVERAGE },
    pass,
  };
  console.log(JSON.stringify(report, null, 2));
  console.error(`${pass ? "PASS" : "FAIL"} — color-palette diagnostics only (${mode}); mean ΔE ${meanDE.toFixed(2)}, max ΔE ${maxDE.toFixed(2)}, coverage drift ${drift.toFixed(4)}${coverageCheckApplied ? "" : " (informational)"}`);
  return pass ? 0 : 2;
}

const args = process.argv.slice(2);
if (args.length === 1 && args[0] === "--help") {
  console.log(usage);
  process.exit(0);
}
let parsed;
try {
  parsed = parseArguments(args);
} catch (err) {
  console.error(`error: ${err.message}\n${usage}`);
  process.exit(1);
}
try {
  process.exitCode = diagnose(parsed.imgFile, parsed.specFile, parsed.mode);
} catch (err) {
  console.error(`error: ${err.message}`);
  process.exitCode = 1;
}
