# Generation Guide

Apply a Design DNA profile to the user's content and target medium. Read only the sections relevant to that output.

## Contents

- Scope and profile intake
- Translate the three dimensions
- Choose visual implementations
- Runtime lifecycle and fallback
- Accessibility and quality checks

## Scope and profile intake

1. Preserve the requested medium, existing project stack, and approved content. Use the appropriate artifact skill or workflow for building and delivery.
2. Parse JSON and inspect only fields needed for the task. Check types, units, aliases, effect states, and selected source/theme. Treat supplied values as provided, unless independently verified.
3. Support older profiles with missing metadata. Preserve extensions; resolve material ambiguity without rewriting unrelated fields. Treat missing or `null` effects as unselected. For legacy effects without `enabled`, a concrete effect type may express a choice; `type: "none"` disables it.
4. Separate source observations from additions. Record required defaults, substitutions, and accessibility changes as proposed/derived decisions. A reference URL provides style evidence; it does not automatically request reuse of that reference's branding, copy, or images.
5. Prioritize the user's goal, content hierarchy, readability, and functional constraints. Color, type, rhythm, and composition often carry identity; their importance depends on the reference. Avoid unsupported percentage claims about visual identity.

| Target | Translate DNA into | Scope effects appropriately |
|---|---|---|
| Existing web/app project | Existing tokens, components, styles, and framework | Reuse its rendering and lifecycle conventions. |
| New website/app | The available website-building workflow | Implement only the needed interactions and selected effects. |
| Single-file preview | HTML with inline styles/scripts when appropriate | Identify remote dependencies; a CDN-dependent file is not offline self-contained. |
| Slides/document/PDF | Native type styles, colors, spacing, grids, and object treatments | Render a representative static frame where useful; omit hover/cursor requirements. |
| Image/illustration | Composition, palette, typography, and image treatment | Use the image workflow; preserve needed raster texture and lighting rather than defaulting to vector simplification. |

## Translate the three dimensions

### Design system

Map supported, resolved tokens into the target's native styles. Keep primitive values, semantic roles, and component states distinct. For web output, typical mappings are:

| Profile path | Implementation role |
|---|---|
| `design_system.color.surface.background` | Page/screen background |
| `design_system.color.foreground.primary` | Primary text; use legacy neutral-role notes if no foreground token exists |
| `design_system.color.accent.hex` | Selected action/emphasis role, not every decorative element |
| `design_system.typography.font_families` | Verified available font families and ordered fallbacks |
| `design_system.typography.type_scale` | Heading/body styles with explicit units and line heights |
| `design_system.spacing.scale` | Reusable gaps and padding |
| `design_system.layout` | Width, grid, alignment, and evidence-supported responsive behavior |
| `design_system.shape` / `elevation` | Radius, borders, and shadows |
| `design_system.components` | Component patterns and explicitly defined states |
| `design_system.motion` | Shared timing/easing policy for selected motion |

Use CSS custom properties or the project's token mechanism; do not mechanically create declarations from `null` values. Do not assume a particular Tailwind version or configuration format. Resolve conflicts with the existing project before adding a second token system.

Check actual font availability and glyph coverage, including the content's writing systems. A visually similar font is a substitute, not a confirmed match. Preserve the source palette measurement separately when adapting colors for content or contrast. Brand colors may remain unchanged in decoration while accessible foreground/background roles use documented derived values.

### Design style

Use qualitative fields to make specific decisions:

- Translate whitespace and hierarchy into relative prominence, grouping, and rhythm.
- Translate mood and imagery into composition, image treatment, and ornamentation rather than arbitrary new effects.
- Use interaction feel to shape supported states; use motion tokens for shared timing and `visual_effects` for specific behavior.
- Apply brand voice only within the requested copy-editing scope; preserve supplied facts and claims.

Use original assets when the task requests their reuse or clearly calls for them and access permits it. For style transfer, select assets that fit the new content. If a required asset cannot be obtained, explain the specific substitution or leave a clear placeholder while completing independent work.

### Visual effects

Match the intended visible result and behavior. Confirmed source technology is useful context, not an automatic requirement to reproduce the same stack. A still render of a 3D object does not require an interactive 3D scene.

## Choose visual implementations

Use this table as engineering guidance, not a performance classification or standards requirement:

| Desired result | Candidate implementation and qualification |
|---|---|
| Simple transitions, gradients, highlights | CSS; inspect which properties trigger layout, paint, or compositing. |
| Static grain/texture | An appropriate image, CSS, or SVG treatment; avoid a per-frame noise generator for a static result. |
| Mesh-gradient appearance | Layered CSS radial gradients or a rendered asset; evaluate Canvas/WebGL for real-time deformation. Do not assume SVG `<mesh>` is a supported browser feature. |
| 2D particles or generative drawing | Canvas or an existing renderer; choose by drawing cost, interaction, pixel area, and target measurements, without a universal particle-count threshold. |
| Real 3D geometry or spatial interaction | Existing 3D stack or Three.js when justified; keep a useful static fallback. |
| Shader distortion | Canvas/WebGL as appropriate to the actual effect and budget; keep source content available if initialization fails. |
| Scroll-triggered appearance | IntersectionObserver for entry/exit triggers; use scroll progress or supported scroll-animation APIs for continuous scrubbing. |
| SVG path reveal/morph | Native SVG/CSS or a suitable library; morph only compatible path structures, otherwise normalize paths or use a crossfade. |
| Gradient or animated text | CSS or scoped animation; preserve selectable/accessibly named text and avoid disrupting reading order when splitting glyphs. |
| Image hover/reveal | CSS or shader only as needed; provide an equivalent usable touch/keyboard state. |
| Glass or layered blur | CSS backdrop-filter where supported, with a readable fallback; verify contrast against the actual composited background. |
| Video background | Muted media only where appropriate, a poster fallback, and controls/alternatives required by the interaction and accessibility scope. |
| Pointer decoration | Keep the native cursor by default; use `pointer-events: none` for purely decorative overlays. |

If cursor replacement is explicitly needed, scope it to suitable pointer/hover contexts, preserve text-selection and interaction cues, and restore the system cursor on failure or exit. Keyboard focus and touch behavior remain usable independently. Do not equate pointer capability with a desktop device.

### Dependencies and performance

- Reuse installed dependencies. If new dependencies are necessary, verify the relevant official API and target support. Pin a tested complete version for CDN imports; do not deliver floating `@latest` URLs. Three.js core/addons must use matching versions and a consistent source.
- Honor the output environment's network and content-security restrictions. For actual offline delivery, bundle/embed the necessary resources or choose a supported alternative. State external dependencies for a networked preview.
- Estimate cost from canvas area, device-pixel ratio, draw calls, shader/blur complexity, compositing, update rate, and interactions. Measure representative target conditions before calling a performance tier verified.
- Treat `navigator.hardwareConcurrency` only as an optional weak signal of available logical processors; it is not a standalone device-performance score.
- Avoid optimizing for a screenshot score at the expense of content, legibility, or responsiveness.

## Runtime lifecycle and fallback

For interactive output:

1. Keep essential content and controls available before effects initialize and if initialization fails. Choose a static/less dynamic alternative that preserves meaning.
2. Respect `prefers-reduced-motion` at startup and when it changes. This preference concerns motion, not device speed. Reduce or replace nonessential motion without disabling necessary functionality.
3. Drive handwritten animation with `requestAnimationFrame` timestamps, not fixed movement per callback. When using a library, follow its loop API—for example, Three.js `setAnimationLoop()`—rather than nesting a second loop.
4. Suspend nonessential work when the page is hidden or the effect is out of view. On resume, reset/clamp elapsed time as appropriate to prevent a large jump. Do not assume every background task pauses automatically.
5. Size Canvas/WebGL drawing buffers from the displayed dimensions and an appropriate pixel ratio; respond to resize without feedback loops. Reduce buffer resolution if measurements warrant it.
6. On teardown, cancel the owned loop, remove owned listeners, disconnect observers, destroy animation instances, and dispose owned GPU resources. Do not dispose shared resources still used elsewhere.
7. Handle unsupported features, failed asset loads, and renderer/context loss with the stated fallback. Use capability detection and actual runtime behavior; do not infer failure solely from a processor count.

## Accessibility and quality checks

Apply checks to the requested scope and medium. These are implementation checks, not a complete accessibility certification.

### Readability and interaction

- For web text, check actual foreground/background pairs against WCAG 2.2 SC 1.4.3: at least 4.5:1 for ordinary text, 3:1 for qualifying large text (18pt or 14pt bold, or equivalent), with the criterion's stated exceptions. A heading is not automatically large text.
- Check meaningful component/state cues and necessary graphics against SC 1.4.11's 3:1 requirement and exceptions. A palette-wide color-distance score does not measure contrast.
- Test keyboard operation and visible focus for interactive components, not just hover. Preserve accessible names and reading order.
- Check contrast over transparent, image, and moving backgrounds in relevant states. Prefer source/computed colors for formal contrast calculations; anti-aliased edge pixels are not reliable authored foreground values.
- For automatically starting movement/blinking/scrolling lasting more than five seconds alongside other content, apply SC 2.2.2's pause/stop/hide requirement unless the essential-activity exception applies; check auto-updating content under its separate condition. Reduced-motion support alone does not establish this check passed.
- Avoid hazardous flashing. SC 2.3.3's ability to disable nonessential interaction-triggered motion is Level AAA; do not mislabel it as an AA criterion. Follow the user's required conformance target and offer sensible motion alternatives.

### Design and delivery

- Check hierarchy, type, image treatment, spacing, composition, and semantic color use against the selected reference/profile.
- Verify representative viewport/content lengths for responsive output; inspect page/slide boundaries and overflow for static output.
- Verify each selected effect's appearance, trigger, fallback, and cleanup where relevant. Disabled/unknown effects must not appear as invented additions.
- Use palette diagnostics only on comparable scopes. For changed content or layout, compare selected tokens/regions or palette presence rather than forcing identical whole-image coverage.
- Explain material deviations and unavailable checks. Do not report runtime performance, browser support, accessibility, or visual fidelity as verified from JSON structure or a palette PASS alone.

Use the official references in `standards.md` for specific claims and recheck changing APIs before implementing them.
