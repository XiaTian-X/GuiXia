# Design DNA Profile Contract

## Contents

- Contract and evidence
- Top-level structure and field catalog
- Field types and units
- Field guidance
- Example and interoperability

## Contract and evidence

Treat this document as a field contract for a Design DNA profile, not a machine-readable JSON Schema. New profiles use `meta.schema_version: "1.0"`; preserve the existing three dimension names and field paths. Accept older profiles without a version. Preserve user extensions, and avoid silently treating missing legacy values as evidence of absence.

Include `meta`, `design_system`, `design_style`, and `visual_effects` as objects for a reusable profile. Within them, include relevant fields supported by evidence or needed to express a material unknown. For a requested full template, include the complete catalog with unknown values set to `null`; do not populate unseen states with invented defaults.

Use these distinctions consistently:

| Representation | Meaning |
|---|---|
| A concrete value plus evidence | A measurement, observation, inference, provided value, or design proposal; consult its evidence status. |
| `null` | Relevant but unknown; for example, hover timing from a still image. |
| Omitted field | Outside the requested scope or not assessed. |
| Empty array | The list was assessed and has no entries; not a substitute for missing evidence. |
| `enabled: true` | The effect is present in the inspected scope or explicitly selected for implementation; distinguish these through evidence. |
| `enabled: false` | Confirmed absent in the inspected scope or explicitly excluded from the target design. |
| `enabled: null` | Presence/behavior is not established; do not add the effect during generation. |

Record material evidence in `meta.field_evidence` as an array of objects:

- `paths`: JSON Pointer strings identifying a field or group; group evidence applies to descendants unless a more specific entry overrides it.
- `status`: `measured`, `observed`, `inferred`, `provided`, `proposed`, `unknown`, or `not_applicable`.
- `source_ids`: reference IDs from `meta.source_references`; use `[]` for an independent proposal.
- `confidence`: `high`, `medium`, `low`, or `null`; describe support, not a numerical probability.
- `method`: concise method such as `computed style`, `pixel clustering`, `visual inspection`, or `user specification`.
- `notes`: relevant scale assumptions, region, limitation, or reason.

Use `measured` for tool-derived numeric observations and `observed` for directly inspected characteristics. Use `provided` for unverified input profiles. Keep uncertain font identities and size estimates `inferred`. Keep implementation additions `proposed`; put unapplied suggested values in `meta.proposed_defaults` as `{ "path", "value", "reason" }` entries rather than overwriting unknown source facts.

For multiple references, keep each source's measurement and scope separate. Use separate profiles for conflicting themes/states; a synthesized profile uses `meta.decisions` entries `{ "path", "source_ids", "reason" }` to explain which source guides each part. Preserve measurement artifacts per reference. A single embedded `measurement`/`measured_palette` pair must refer to one coherent reference scope, never a mixture of incompatible references.

Three-dimensional design profile:

- **design_system** — measurable tokens
- **design_style** — qualitative perception
- **visual_effects** — visual treatments and behavior implemented with CSS, SVG, video, Canvas, WebGL, or other suitable technologies

Use the catalog below as available coverage, not a requirement to fabricate every value. All relevant leaf fields may be `null`. Keep meaningful units and preserve actual source formats where needed.

## Top-Level Structure

### `meta`

- `schema_version` — string; `"1.0"` for this contract
- `name` — string
- `description` — string
- `source_references` — array of objects with `id`, `type` (`image`, `url`, `code`, `video`, `profile`, or `brief`), `location`, and `scope`; optionally record `viewport`, `device_pixel_ratio`, `zoom`, `theme`, `state`, and `access_limitations` when known. A URL alone does not imply it was rendered.
- `created_at` — ISO 8601 date/time when known; do not invent a capture timestamp
- `field_evidence` — array using the contract above
- `output_medium` — optional target such as web, slides, print, or image
- `constraints` — optional user/project constraints
- `decisions` — optional synthesis/adaptation decisions
- `proposed_defaults` — optional unapplied suggestions
- `limitations` — optional array of material unknowns or unavailable checks

For legacy `source_references` strings, preserve their locations and assign local IDs when adding evidence. An absent historical timestamp may remain `null`.

### `design_system`

The structural and measurable layer.

#### `design_system.color`

- `palette_type`
- `primary.hex`
- `primary.role`
- `secondary.hex`
- `secondary.role`
- `accent.hex`
- `accent.role`
- `neutral.scale`
- `neutral.usage`
- `foreground.primary`, `foreground.secondary`, `foreground.muted`, `foreground.inverse` — optional semantic foreground colors; use these for observed colored text rather than forcing it into a neutral scale
- `semantic.success`
- `semantic.warning`
- `semantic.error`
- `semantic.info`
- `surface.background`
- `surface.card`
- `surface.elevated`
- `contrast_strategy`
- `measurement` *(optional)* — copy the complete configuration from `scripts/measure-colors.mjs`, including clustering, merge threshold, sampling, color space, and alpha background. Retain its source record alongside the external measurement artifact.
- `measured_palette` *(optional)* — copy the unedited measured palette (`hex`, `coverage`, `role` per entry); coverage is a `0..1` fraction. Cluster centers are representative rendered colors, and roles are heuristic suggestions. Keep semantic token corrections outside this raw evidence.

#### `design_system.typography`

- `type_scale.display.size`
- `type_scale.display.weight`
- `type_scale.display.line_height`
- `type_scale.display.tracking`
- `type_scale.heading_1.size`
- `type_scale.heading_1.weight`
- `type_scale.heading_1.line_height`
- `type_scale.heading_1.tracking`
- `type_scale.heading_2.size`
- `type_scale.heading_2.weight`
- `type_scale.heading_2.line_height`
- `type_scale.heading_2.tracking`
- `type_scale.heading_3.size`
- `type_scale.heading_3.weight`
- `type_scale.heading_3.line_height`
- `type_scale.heading_3.tracking`
- `type_scale.body.size`
- `type_scale.body.weight`
- `type_scale.body.line_height`
- `type_scale.body.tracking`
- `type_scale.body_small.size`
- `type_scale.body_small.weight`
- `type_scale.body_small.line_height`
- `type_scale.body_small.tracking`
- `type_scale.caption.size`
- `type_scale.caption.weight`
- `type_scale.caption.line_height`
- `type_scale.caption.tracking`
- `type_scale.overline.size`
- `type_scale.overline.weight`
- `type_scale.overline.line_height`
- `type_scale.overline.tracking`
- `font_families.heading`
- `font_families.body`
- `font_families.mono`
- `font_style_notes`

#### `design_system.spacing`

- `base_unit`
- `scale`
- `content_density`
- `section_rhythm`

#### `design_system.layout`

- `grid_system`
- `max_content_width`
- `columns`
- `gutter`
- `breakpoints`
- `alignment_tendency`

#### `design_system.shape`

- `border_radius.small`
- `border_radius.medium`
- `border_radius.large`
- `border_radius.pill`
- `border_usage`
- `divider_style`

#### `design_system.elevation`

- `shadow_style`
- `levels.low`
- `levels.medium`
- `levels.high`
- `depth_cues`

#### `design_system.iconography`

- `style`
- `stroke_weight`
- `size_scale`
- `preferred_set`

#### `design_system.motion`

- `easing`
- `duration_scale.micro`
- `duration_scale.normal`
- `duration_scale.macro`
- `entrance_pattern`
- `exit_pattern`
- `philosophy`

#### `design_system.components`

- `button_style`
- `input_style`
- `card_style`
- `navigation_pattern`
- `modal_style`
- `list_style`
- `component_notes`
- `states` — optional map keyed by component and state (`default`, `hover`, `focus`, `active`, `disabled`, `loading`, `error`); document only observed/provided states or explicit proposals

### `design_style`

The qualitative and perceptual layer.

#### `design_style.aesthetic`

- `mood`
- `visual_metaphor`
- `era_influence`
- `genre`
- `personality_traits`
- `adjectives`

#### `design_style.visual_language`

- `complexity`
- `ornamentation`
- `whitespace_usage`
- `visual_weight_distribution`
- `focal_strategy`
- `contrast_level`
- `texture_usage`

#### `design_style.composition`

- `hierarchy_method`
- `balance_type`
- `flow_direction`
- `grouping_strategy`
- `negative_space_role`

#### `design_style.imagery`

- `photo_treatment`
- `illustration_style`
- `graphic_elements`
- `pattern_usage`
- `image_shape`

#### `design_style.interaction_feel`

- `feedback_style`
- `hover_behavior`
- `transition_personality`
- `loading_style`
- `microinteraction_density`

#### `design_style.brand_voice_in_ui`

- `tone`
- `formality`
- `cta_style`
- `empty_state_approach`
- `error_tone`

### `visual_effects`

The visible treatment and behavior layer. CSS-only treatments belong here too; appearance does not establish a renderer.

#### `visual_effects.overview`

- `effect_intensity`
- `performance_tier`
- `fallback_strategy`
- `primary_technology`

#### `visual_effects.background_effects`

- `enabled`
- `type`
- `description`
- `technology`
- `params.color_palette`
- `params.speed`
- `params.density`
- `params.opacity`
- `params.blend_mode`

#### `visual_effects.particle_systems`

- `enabled`
- `type`
- `description`
- `technology`
- `params.count`
- `params.shape`
- `params.size_range`
- `params.movement_pattern`
- `params.color_behavior`
- `params.interaction`
- `params.spawn_area`

#### `visual_effects.3d_elements`

- `enabled`
- `type`
- `description`
- `technology`
- `params.renderer`
- `params.lighting`
- `params.camera`
- `params.materials`
- `params.geometry`
- `params.post_processing`
- `params.interaction_model`

#### `visual_effects.shader_effects`

- `enabled`
- `type`
- `description`
- `technology`
- `params.uniforms`
- `params.vertex_manipulation`
- `params.fragment_output`
- `params.noise_type`
- `params.distortion`

#### `visual_effects.scroll_effects.parallax`

- `enabled`
- `layers`
- `depth_range`
- `speed_curve`

#### `visual_effects.scroll_effects.scroll_triggered_animations`

- `enabled`
- `trigger_points`
- `animation_type`
- `scrub_behavior`

#### `visual_effects.scroll_effects.scroll_morphing`

- `enabled`
- `description`

#### `visual_effects.text_effects`

- `enabled`
- `type`
- `description`
- `technology`
- `params.split_strategy`
- `params.animation_per_unit`
- `params.stagger`
- `params.effect_style`

#### `visual_effects.cursor_effects`

- `enabled`
- `type`
- `description`
- `params.shape`
- `params.size`
- `params.blend_mode`
- `params.trail`
- `params.interaction_zone`

#### `visual_effects.image_effects`

- `enabled`
- `type`
- `description`
- `technology`
- `params.filter_pipeline`
- `params.hover_transform`
- `params.reveal_animation`
- `params.distortion_type`

#### `visual_effects.glassmorphism_neumorphism`

- `enabled`
- `style`
- `params.blur_radius`
- `params.transparency`
- `params.border_treatment`
- `params.shadow_type`
- `params.light_source_angle`

#### `visual_effects.canvas_drawings`

- `enabled`
- `type`
- `description`
- `technology`
- `params.draw_method`
- `params.animation_loop`
- `params.color_scheme`
- `params.responsiveness`
- `params.interaction`

#### `visual_effects.svg_animations`

- `enabled`
- `type`
- `description`
- `params.animation_method`
- `params.path_morphing`
- `params.stroke_animation`
- `params.filter_effects`

#### `visual_effects.composite_notes`

- Free-text notes for layered effects, implementation ambiguity, performance trade-offs, or screenshot-only observations

## Field types and units

Apply these types to the field catalog. Known values must use their real type; unknown values use JSON `null`, not the string `"unknown"` or an empty string.

| Fields | Type/convention |
|---|---|
| Descriptions, styles, role notes, technology names | String; distinguish a confirmed technology from a proposed one through evidence. |
| Hex palette and semantic colors | Six-digit sRGB hex string when measured by the script. Preserve supplied CSS wide-gamut/alpha colors as source values; do not claim the sRGB measurement retains them exactly. |
| `neutral.scale` | Array of colors ordered from light to dark, independent of the active theme. |
| Color coverage, opacity, transparency | Number in `0..1`. Coverage is not a percentage integer. |
| Size, spacing, gutter, radius, tracking, shadow offsets | Explicit unit-bearing strings, such as `"16px"`, `"1rem"`, `"0.02em"`; record the unit/scale assumption when inferred. Keep valid source expressions such as `clamp(...)` when extracted from code. |
| Font weight | Number `1..1000` or a supplied CSS weight keyword. A visual estimate remains inferred. |
| Line height | Unitless number for a ratio, or a unit-bearing source string. |
| Duration | Unit-bearing string such as `"180ms"` or `"0.4s"`. |
| `layout.columns`, particle `count`, parallax `layers` | Non-negative integer when known; do not encode counts as strings. |
| Breakpoints | Object mapping names to unit-bearing widths; use `null` if a single viewport provides no breakpoint evidence. |
| Spacing/size scales, moods, traits, adjectives, color palettes, post-processing steps | Arrays of the corresponding values. |
| Font families | String or ordered array of family names; identify unresolved visual matches as candidates in evidence, not confirmed font files. |
| Effect `enabled` | Boolean or `null`, consistently across categories. |
| Effect `params` | Object with only relevant parameters. A disabled effect does not require fabricated parameters. |
| `composite_notes` | String describing layering, uncertainty, and trade-offs. |

For a static target, mark non-applicable interactive/motion fields with evidence or omit them; describe the poster/frame treatment needed for that medium. For legacy effects without `enabled`, preserve an explicit concrete `type` as a declared effect choice after scope checks; `type: "none"` disables it, while missing or ambiguous values remain unknown. Do not add animation from a static-only type such as a gradient fill.

## Field Guidance

### `design_system` (Dimension 1: Structural / Measurable)

Keep declared source values distinct from measured raster appearances and inferred tokens. Screenshot pixel dimensions do not establish CSS units without scale evidence.

- **`color.palette_type`**: "monochromatic", "complementary", "analogous", "triadic", "split-complementary"
- **`color.contrast_strategy`**: How text/background contrast is managed — "high contrast", "subtle layers", "dark-on-light dominant"
- **`typography.font_style_notes`**: e.g. "geometric sans with humanist touches"
- **`spacing.content_density`**: "compact", "comfortable", "spacious"
- **`spacing.section_rhythm`**: How vertical spacing varies between sections
- **`layout.alignment_tendency`**: "strict grid", "centered", "asymmetric", "mixed"
- **`shape.border_usage`**: "none", "subtle 1px", "bold borders", "only on inputs"
- **`elevation.shadow_style`**: "none", "soft diffused", "hard drop", "layered"
- **`elevation.depth_cues`**: "shadows", "overlapping layers", "blur/glass", "color intensity"
- **`motion.philosophy`**: "minimal functional", "playful bouncy", "cinematic", "none"
- **`components`**: Describe observed patterns — e.g. "ghost buttons with thick borders, rounded inputs with inner shadow"

### `design_style` (Dimension 2: Qualitative / Perceptual)

Subjective assessments. Use descriptive language.

- **`aesthetic.mood`**: Array of 3–5 mood words, e.g. ["calm", "professional", "warm"]
- **`aesthetic.genre`**: e.g. "corporate SaaS", "indie creative", "luxury editorial", "neo-brutalist"
- **`aesthetic.personality_traits`**: As if the design were a person, e.g. ["confident", "approachable", "meticulous"]
- **`visual_language.complexity`**: "minimal", "moderate", "rich", "maximal"
- **`visual_language.ornamentation`**: "none", "subtle accents", "decorative", "heavily ornamented"
- **`visual_language.focal_strategy`**: "single hero element", "distributed interest", "progressive reveal"
- **`composition.hierarchy_method`**: "scale contrast", "color weight", "spatial isolation", "typographic hierarchy"
- **`composition.balance_type`**: "symmetric", "asymmetric", "radial", "mosaic"
- **`interaction_feel.transition_personality`**: "snappy", "smooth glide", "bouncy elastic", "fade-subtle"
- **`brand_voice_in_ui.cta_style`**: "direct imperative", "friendly invitation", "urgent scarcity", "subtle suggestion"

### `visual_effects` (Dimension 3: Treatments and Behavior)

Describe visible appearance, observable behavior, and implementation separately. A still image can show a 3D-looking object or glass-like surface without proving a live 3D scene, blur filter, or animation. Record technology/timing as `null` unless supported, and label implementation proposals.

- **`overview.effect_intensity`**: "none", "subtle-accent", "moderate", "heavy-immersive"
- **`overview.performance_tier`**: `"lightweight"`, `"medium"`, `"heavy"`, or `null`; project-specific estimate or measured classification. Do not derive it from a screenshot or technology name alone; record the workload/budget basis in evidence.
- **`overview.fallback_strategy`**: Proposed or observed behavior when capabilities, runtime budget, or user motion preferences require adaptation; preserve content and controls, for example `"static snapshot"`.
- **`overview.primary_technology`**: "CSS only", "Canvas 2D", "WebGL/Three.js", "GSAP", "Lottie", "SVG SMIL", "Pixi.js"
- **`background_effects.type`**: "gradient-animation", "noise-field", "mesh-gradient", "video-bg", "generative-art", "none"
- **`particle_systems.type`**: "floating-dots", "confetti", "snow", "fireflies", "connected-nodes", "custom"
- **`particle_systems.params.interaction`**: "mouse-repel", "mouse-attract", "click-burst", "none"
- **`3d_elements.type`**: "hero-model", "product-viewer", "scene-bg", "text-extrusion", "abstract-geometry"
- **`3d_elements.params.post_processing`**: e.g. ["bloom", "FXAA", "depth-of-field", "chromatic-aberration"]
- **`shader_effects.type`**: "noise-distortion", "wave", "morph", "color-shift", "custom-GLSL"
- **`shader_effects.params.noise_type`**: "perlin", "simplex", "worley", "fbm"
- **`scroll_effects.parallax.layers`**: Number of depth layers, e.g. `3`
- **`scroll_effects.scroll_triggered_animations.animation_type`**: "fade-up", "scale-in", "clip-reveal", "counter", "draw-SVG"
- **`text_effects.type`**: "split-letter-animate", "typewriter", "glitch", "gradient-fill", "3d-extrude", "none"
- **`text_effects.params.split_strategy`**: "by-char", "by-word", "by-line"
- **`cursor_effects.type`**: "custom-cursor", "magnetic-buttons", "spotlight", "trail", "none"
- **`image_effects.type`**: "hover-distortion", "reveal-clip", "parallax-tilt", "rgb-shift", "none"
- **`image_effects.params.distortion_type`**: "barrel", "wave", "liquid", "glitch"
- **`glassmorphism_neumorphism.style`**: "glass", "neumorphic-light", "neumorphic-dark", "frosted-layers", "none"
- **`canvas_drawings.type`**: "generative-lines", "interactive-blobs", "data-visualization", "pattern-fill", "none"
- **`svg_animations.type`**: "path-draw", "morph-shapes", "logo-reveal", "decorative-loop", "none"
- **`composite_notes`**: Free-text description of how multiple effects layer together, performance trade-offs, or effects visible only in screenshots that cannot be fully captured in structured fields


## Example and interoperability

This intentionally partial example demonstrates the evidence contract; its estimates are illustrative, not a measured reference:

```json
{
  "meta": {
    "schema_version": "1.0",
    "name": "Example screenshot profile",
    "description": "One inspected desktop view",
    "source_references": [
      {"id": "ref-1", "type": "image", "location": "reference.png", "scope": "visible desktop frame"}
    ],
    "created_at": null,
    "field_evidence": [
      {"paths": ["/design_system/typography/font_style_notes"], "status": "inferred", "source_ids": ["ref-1"], "confidence": "medium", "method": "visual inspection", "notes": "Exact font family unavailable."},
      {"paths": ["/visual_effects/scroll_effects/parallax"], "status": "unknown", "source_ids": ["ref-1"], "confidence": null, "method": "still image", "notes": "No scrolling was observed."}
    ]
  },
  "design_system": {
    "typography": {"font_families": {"heading": null}, "font_style_notes": "Geometric sans-serif appearance"}
  },
  "design_style": {},
  "visual_effects": {"scroll_effects": {"parallax": {"enabled": null}}}
}
```

### DTCG export when requested

Keep Design DNA's qualitative/evidence profile separate from token interchange. The DTCG Format and Color Modules 2025.10 define a stable Community Group specification, not a W3C Recommendation. Recheck the target tool's supported version before claiming interoperability.

Export only resolved tokens with supported types; retain primitives, semantic aliases, and component references where useful. Keep unknown values and qualitative fields in the DNA profile, not in executable token values. For example:

```json
{
  "palette": {
    "brand": {"$type": "color", "$value": {"colorSpace": "srgb", "components": [0.2, 0.4, 0.8], "alpha": 1}}
  },
  "action": {"background": {"$type": "color", "$value": "{palette.brand}"}},
  "space": {"medium": {"$type": "dimension", "$value": {"value": 16, "unit": "px"}}}
}
```

Check type/value agreement, units, unresolved references, and reference cycles before exporting. This example illustrates the format; it does not make the entire DNA profile DTCG-conformant. See the official sources in `standards.md` before implementing an exporter.
