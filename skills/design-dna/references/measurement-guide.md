# Color Measurement and Verification

Use this guide for quantitative color extraction or palette diagnostics. Skip scripts for qualitative-only analysis, unrelated field edits, or sources that cannot be sampled; state the available evidence accurately.

## Setup and paths

Resolve `SKILL_ROOT` to the absolute directory containing `SKILL.md`. Use absolute input/output paths and unique measurement filenames per reference or region. Keep output outside the skill folder and follow the active artifact-storage rules for user-facing files.

Use an existing compatible Node/sharp environment when available. Otherwise install the dependencies once, only when execution needs them and the environment permits it:

```bash
npm install --prefix "$SKILL_ROOT/scripts" --no-audit --no-fund
node "$SKILL_ROOT/scripts/measure-colors.mjs" "$REFERENCE_IMAGE" > "$MEASUREMENT_JSON"
```

Do not install on every invocation or hide installation errors. Never commit generated dependencies or machine-specific links. If setup is unavailable, continue with bounded visual analysis or another available sampling method; do not label estimated hex values as measured.

## Measure a reference

```bash
node "$SKILL_ROOT/scripts/measure-colors.mjs" "$REFERENCE_IMAGE" \
  --k 8 --background '#ffffff' > "$MEASUREMENT_JSON"
```

Options:

- `--k`: integer `2..16`, default `8`; clustering budget, not a promise that this many semantic colors exist.
- `--background`: six-digit sRGB hex used to composite transparency, default `#ffffff` for legacy compatibility. Use the intended display surface for transparent input; if unknown, record the assumption and do not treat the result as a background-independent palette.
- `--merge-delta-e`: explicit non-negative cluster-merge threshold when needed. By default the decoded input format selects the threshold (JPEG `5`, other formats `2.5`); the resulting configuration is persisted and reused by verification.

Copy the raw `palette` and complete `measurement` objects into `design_system.color.measured_palette` and `design_system.color.measurement` if embedding them in a profile. Retain the full external measurement artifact with `source` for traceability, and connect its reference to `meta.source_references`/`field_evidence`.

### What the result means

- The script converts/composites to an sRGB raster, samples deterministically, and clusters RGB colors. Cluster centers are representative averages; they need not be colors appearing verbatim in the original image or source CSS.
- Coverage is a fraction `0..1`, rounded to four decimals. For unequal sampling strata, weights account for the number of source pixels each sample represents.
- The sample cap bounds clustering input, not decoder memory or total source-image size. Use sensible image/region sizes and existing image-size protections.
- `background`, `text`, and `accent` roles are heuristic suggestions. Inspect the visual region and semantic role before mapping them to design tokens. Photos, gradients, tinted surfaces, and antialiasing can mislead role assignment.
- The script uses CIE76-style Euclidean Lab distance with a D65 reference white; it is not CIEDE2000, a CSS `lab()` D50 value, or a contrast-ratio calculation. Preserve the reported algorithm/configuration.
- Pixel measurements reflect the selected crop, rasterization, color conversion, alpha background, and image compression. Prefer available source/computed values when recovering authored tokens.

Separate UI regions from imagery when that serves the question. Keep source files intact, record crop coordinates/scale, and use the same meaningful regions for later comparisons. Do not remove inconvenient regions merely to obtain a passing score.

## Verify a palette

For equivalent content, crop, viewport, theme, and state:

```bash
node "$SKILL_ROOT/scripts/verify.mjs" "$IMPLEMENTATION_SCREENSHOT" "$MEASUREMENT_JSON"
```

A Design DNA JSON with an embedded measured palette/configuration can replace the standalone measurement JSON. Use `--mode distribution` explicitly if desired; it is the default and includes a coverage-drift gate.

For style transfer where content or layout legitimately changes:

```bash
node "$SKILL_ROOT/scripts/verify.mjs" "$IMPLEMENTATION_SCREENSHOT" "$DESIGN_DNA_JSON" \
  --mode palette
```

Palette mode omits the coverage gate but still checks color differences and significant missing reference colors. Whole-image photos or new colors can still make it inappropriate; choose matching UI regions or inspect the selected semantic tokens directly. Do not interpret this mode as a complete style-similarity metric.

### Interpret the report

- Exit `0`: the selected palette diagnostic passed; exit `2`: a diagnostic threshold failed; exit `1`: bad input, unsupported configuration, or an execution error.
- Inspect per-color distances, coverage, the measurement settings, mode, and limitations. The diagnostic compares distributions, not the spatial placement or function of colors.
- The existing defaults—mean ΔE `5`, significant-color max ΔE `20`, coverage drift `0.35`, significant coverage `0.005`—are local heuristics. The coverage drift is the sum of absolute fraction differences and ranges from `0` to `2`; `0.35` is not a claim that “35% of pixels are wrong.”
- A PASS does not establish correct typography, layout, imagery, content, interaction, accessibility, or perceived similarity. Colors below the significance cutoff may still matter semantically.
- Compare against the selected target/reference scope. Keep conflicting references separate; do not require a synthesis to match every source distribution.
- Fix a failed comparison only after identifying its cause: wrong token, role, asset/region, capture scope, or processing settings. Preserve justified adaptations rather than blindly iterating to PASS.

For legacy measurements, the verifier uses compatible defaults where settings are absent and reports ambiguity. Older measurements made with unweighted unequal strata may encode biased coverage; remeasure the source before relying on a strict coverage check. For strict reproduction, regenerate missing preprocessing metadata and use a consistent runtime/dependency version; record actual versions when they matter.
