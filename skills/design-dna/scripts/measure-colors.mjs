#!/usr/bin/env node
// Deterministic color measurement for the design-dna skill.
//
// Instead of perceiving colors from a screenshot (which drifts toward familiar
// palette defaults), this measures them: k-means clustering over the actual
// pixels, perceptual (CIE ΔE) merging of near-duplicate clusters, and coverage
// fractions. The output is meant to be merged into `design_system.color` of
// a Design DNA JSON — representative raster colors with reproducible settings.
//
// Usage:
//   node scripts/measure-colors.mjs <image> [--k 8] [--background '#ffffff']
//     [--merge-delta-e 2.5]
//
// Output (stdout): JSON
//   {
//     "source": { "file", "width", "height" },
//     "measurement": { "k", "sampling" },
//     "palette": [ { "hex", "coverage", "role" } ... ],
//     "measured": true
//   }

import sharp from "sharp";
import { basename } from "node:path";
import { COLOR_DIFFERENCE, COLOR_SPACE, deltaE, hex, hsv } from "./color-math.mjs";

const args = process.argv.slice(2);
const usage = "usage: node scripts/measure-colors.mjs <image> [--k 2..16] [--background '#rrggbb'] [--merge-delta-e N]";

function parseArguments(values) {
  const positional = [];
  const options = { k: 8, background: "#ffffff" };
  const seen = new Set();
  let positionalOnly = false;
  for (let i = 0; i < values.length; i++) {
    const value = values[i];
    if (!positionalOnly && value === "--") {
      positionalOnly = true;
    } else if (!positionalOnly && value.startsWith("--")) {
      if (!["--k", "--background", "--merge-delta-e"].includes(value)) {
        throw new Error(`unknown option ${value}`);
      }
      if (seen.has(value)) throw new Error(`duplicate option ${value}`);
      seen.add(value);
      const argument = values[++i];
      if (argument === undefined || argument.startsWith("--")) {
        throw new Error(`${value} requires a value`);
      }
      if (value === "--k") {
        const k = Number(argument);
        if (!Number.isInteger(k) || k < 2 || k > 16) {
          throw new Error("--k must be an integer from 2 to 16");
        }
        options.k = k;
      } else if (value === "--background") {
        if (!/^#[0-9a-f]{6}$/i.test(argument)) {
          throw new Error("--background must be a six-digit hex color (#rrggbb)");
        }
        options.background = argument.toLowerCase();
      } else {
        const threshold = Number(argument);
        if (!argument.trim() || !Number.isFinite(threshold) || threshold < 0) {
          throw new Error("--merge-delta-e must be a finite, non-negative number");
        }
        options.mergeDeltaE = threshold;
      }
    } else {
      positional.push(value);
    }
  }
  if (positional.length !== 1) throw new Error("exactly one input image is required");
  return { ...options, file: positional[0] };
}

if (args.length === 1 && args[0] === "--help") {
  console.log(usage);
  process.exit(0);
}
let options;
try {
  options = parseArguments(args);
} catch (err) {
  console.error(`error: ${err.message}\n${usage}`);
  process.exit(1);
}
const { file, k: K, background } = options;
const MAX_SAMPLED_PIXELS = 160_000;

// ---------- k-means ----------

function kmeans(pixels, k, iters = 24) {
  // deterministic farthest-point init: start from the darkest pixel, then
  // repeatedly add the pixel farthest from its nearest existing center, so
  // small but distinct color regions get their own cluster
  const sorted = [...pixels].sort(
    (a, b) => a[0] * 3 + a[1] * 6 + a[2] - (b[0] * 3 + b[1] * 6 + b[2])
  );
  // Each sample is [r, g, b, represented source-pixel count]. Unequal strata
  // must keep their different weights in both centroids and coverage.
  const centers = [sorted[0].slice(0, 3)];
  const nearest = new Array(pixels.length).fill(Infinity);
  while (centers.length < k) {
    const last = centers[centers.length - 1];
    let far = 0, fd = -1;
    for (let p = 0; p < pixels.length; p++) {
      const dx = pixels[p][0] - last[0];
      const dy = pixels[p][1] - last[1];
      const dz = pixels[p][2] - last[2];
      const d = dx * dx + dy * dy + dz * dz;
      if (d < nearest[p]) nearest[p] = d;
      if (nearest[p] > fd) (fd = nearest[p]), (far = p);
    }
    if (fd <= 0) break; // fewer distinct colors than k
    centers.push(pixels[far].slice(0, 3));
  }
  k = centers.length;
  const assign = new Array(pixels.length).fill(0);
  for (let it = 0; it < iters; it++) {
    let moved = false;
    for (let p = 0; p < pixels.length; p++) {
      let best = 0, bd = Infinity;
      for (let c = 0; c < k; c++) {
        const dx = pixels[p][0] - centers[c][0];
        const dy = pixels[p][1] - centers[c][1];
        const dz = pixels[p][2] - centers[c][2];
        const d = dx * dx + dy * dy + dz * dz;
        if (d < bd) (bd = d), (best = c);
      }
      if (assign[p] !== best) (assign[p] = best), (moved = true);
    }
    const sums = Array.from({ length: k }, () => [0, 0, 0, 0]);
    for (let p = 0; p < pixels.length; p++) {
      const s = sums[assign[p]];
      const weight = pixels[p][3];
      s[0] += pixels[p][0] * weight;
      s[1] += pixels[p][1] * weight;
      s[2] += pixels[p][2] * weight;
      s[3] += weight;
    }
    for (let c = 0; c < k; c++) {
      if (sums[c][3] > 0) {
        centers[c] = [sums[c][0] / sums[c][3], sums[c][1] / sums[c][3], sums[c][2] / sums[c][3]];
      }
    }
    if (!moved) break;
  }
  const counts = new Array(k).fill(0);
  let totalWeight = 0;
  for (let p = 0; p < pixels.length; p++) {
    counts[assign[p]] += pixels[p][3];
    totalWeight += pixels[p][3];
  }
  return centers
    .map((center, i) => ({ center, share: counts[i] / totalWeight }))
    .filter((c) => c.share > 0)
    .sort((a, b) => b.share - a.share);
}

// merge perceptually-identical clusters (anti-aliasing / jpeg noise)
function mergeSimilar(clusters, maxDE = 2.5) {
  const merged = [];
  for (const c of clusters) {
    const near = merged.find((m) => deltaE(m.center, c.center) <= maxDE);
    if (near) {
      const total = near.share + c.share;
      near.center = near.center.map(
        (v, i) => (v * near.share + c.center[i] * c.share) / total
      );
      near.share = total;
    } else {
      merged.push({ center: [...c.center], share: c.share });
    }
  }
  return merged.sort((a, b) => b.share - a.share);
}

// ---------- role assignment ----------

function assignRoles(clusters) {
  const entries = clusters.map(({ center, share }) => {
    const [h, s, l] = hsv(center);
    return { center, share, h, s, l, role: "unassigned" };
  });
  const taken = new Set();
  // background: largest coverage
  entries[0].role = "background";
  taken.add(0);
  const bgL = entries[0].l;
  // text: strongest lightness contrast vs background with meaningful coverage
  let text = -1, bestC = 0;
  entries.forEach((e, i) => {
    if (taken.has(i)) return;
    const c = Math.abs(e.l - bgL);
    if (e.share >= 0.005 && c > bestC) (bestC = c), (text = i);
  });
  if (text >= 0 && bestC > 0.25) {
    entries[text].role = "text";
    taken.add(text);
  }
  // Accent: prefer colors that are both saturated and perceptually distinct
  // from the background. Coverage only discounts tiny clusters; once a color
  // reaches 2%, a large tinted surface must not outrank a smaller bright CTA.
  const accents = entries
    .map((e, i) => ({ e, i }))
    .filter(
      ({ e, i }) =>
        !taken.has(i) && e.s >= 0.25 && e.share >= 0.002 && e.l >= 0.08 && e.l <= 0.92
    )
    .map(({ e, i }) => ({
      e,
      i,
      score:
        e.s *
        deltaE(e.center, entries[0].center) *
        Math.sqrt(Math.min(e.share, 0.02) / 0.02),
    }))
    .sort((a, b) => b.score - a.score);
  if (accents.length > 0) {
    entries[accents[0].i].role = "accent";
    taken.add(accents[0].i);
  }
  return entries;
}

// ---------- deterministic bounded sampling ----------

// A single nearest-neighbour resize always samples at the same phase. That can
// erase periodic detail entirely (for example, every other column in 1 px
// stripes). Instead, divide the full row-major pixel sequence into equal
// strata and choose one exact source pixel from each stratum with a fixed hash.
// Weight that sample by its stratum size, since integer boundaries can produce
// unequal strata; treating them equally biases periodic detail and coverage.
// The sample count is bounded, no interpolated colors are introduced, and the
// varying offset breaks the fixed phase that causes periodic aliasing.
function mix32(value) {
  let x = (value + 0x9e3779b9) >>> 0;
  x = Math.imul(x ^ (x >>> 16), 0x21f0aaad);
  x = Math.imul(x ^ (x >>> 15), 0x735a2d97);
  return (x ^ (x >>> 15)) >>> 0;
}

function sampleLocation(sample, totalPixels, sampleCount) {
  const start = Math.floor((sample * totalPixels) / sampleCount);
  const end = Math.floor(((sample + 1) * totalPixels) / sampleCount);
  const weight = end - start;
  return { index: start + (mix32(sample) % weight), weight };
}

async function samplePixels(image, width, height) {
  const totalPixels = width * height;
  const sampleCount = Math.min(totalPixels, MAX_SAMPLED_PIXELS);
  const pixels = [];
  let sample = 0;
  let next = sampleLocation(sample, totalPixels, sampleCount);
  let pixelIndex = 0;
  let carry = Buffer.alloc(0);

  // Only the clustering sample is bounded. Sharp can emit the entire decoded
  // raw image in one chunk, so this does not bound decode/output-buffer memory.
  for await (const chunk of image.raw()) {
    const data = carry.length ? Buffer.concat([carry, chunk]) : chunk;
    const usable = data.length - (data.length % 3);
    const firstPixel = pixelIndex;
    const nextChunkPixel = firstPixel + usable / 3;
    while (sample < sampleCount && next.index < nextChunkPixel) {
      const offset = (next.index - firstPixel) * 3;
      pixels.push([data[offset], data[offset + 1], data[offset + 2], next.weight]);
      sample++;
      if (sample < sampleCount) {
        next = sampleLocation(sample, totalPixels, sampleCount);
      }
    }
    pixelIndex = nextChunkPixel;
    carry = data.subarray(usable);
  }

  if (carry.length !== 0 || pixels.length !== sampleCount) {
    throw new Error(
      `expected ${sampleCount} RGB samples, received ${pixels.length}`
    );
  }
  return pixels;
}

// ---------- main ----------

let img, width, height, format;
try {
  img = sharp(file).flatten({ background }).toColourspace(COLOR_SPACE);
  ({ width, height, format } = await img.metadata());
  if (!Number.isInteger(width) || !Number.isInteger(height) || width <= 0 || height <= 0) {
    throw new Error("image dimensions must be positive integers");
  }
} catch (err) {
  console.error(`error: cannot read ${file}: ${err.message}`);
  process.exit(1);
}
let pixels;
try {
  pixels = await samplePixels(img, width, height);
} catch (err) {
  console.error(`error: cannot sample ${file}: ${err.message}`);
  process.exit(1);
}

// JPEG compression spreads flat colors into wider noise bands than PNG/WebP
const mergeDeltaE = options.mergeDeltaE ?? (format === "jpeg" ? 5 : 2.5);
const palette = assignRoles(mergeSimilar(kmeans(pixels, K), mergeDeltaE));

console.log(
  JSON.stringify(
    {
      source: { file: basename(file), width, height, format },
      measurement: {
        k: K,
        merge_delta_e: mergeDeltaE,
        alpha_background: background,
        color_space: COLOR_SPACE,
        color_difference: COLOR_DIFFERENCE,
        sampling: {
          method: "deterministic_stratified",
          weighting: "stratum_size",
          max_pixels: MAX_SAMPLED_PIXELS,
          sampled_pixels: pixels.length,
        },
      },
      palette: palette.map((p) => ({
        hex: hex(p.center),
        coverage: Number(p.share.toFixed(4)),
        role: p.role,
      })),
      measured: true,
    },
    null,
    2
  )
);
