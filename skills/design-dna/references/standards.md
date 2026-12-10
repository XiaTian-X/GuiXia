# Official References and Decision Boundaries

Use these sources for the specific questions below. Reviewed 2026-11-28; recheck version-sensitive APIs and target support before implementation. Distinguish normative requirements, API behavior, and the skill's engineering choices.

## Token exchange and observed values

- [DTCG Format Module 2025.10](https://www.designtokens.org/tr/2025.10/format/): typed values, groups, aliases/references, units, and validation. This is a stable Community Group specification, not a W3C Recommendation. It governs token interchange, not Design DNA's qualitative profile.
- [DTCG Color Module 2025.10](https://www.designtokens.org/tr/2025.10/color/): color-space/components/alpha representation. Preserve source color-space information when exporting; an sRGB measurement is not a lossless copy of every source color.
- [MDN getComputedStyle](https://developer.mozilla.org/en-US/docs/Web/API/Window/getComputedStyle): resolved property values for an inspected element/state. A computed value does not by itself recover the original token name or alias relationship.
- [sharp flatten](https://sharp.pixelplumbing.com/api-operation/#flatten) and [toColourspace](https://sharp.pixelplumbing.com/api-colour/#tocolourspace): alpha compositing and output color-space behavior. Record the chosen background and processing configuration when interpreting pixel measurements.

The skill's clustering, semantic role suggestions, ΔE thresholds, and coverage thresholds are local diagnostics. They are not a standard for recovering authored tokens, accessibility conformance, or overall visual fidelity.

## Rendering compatibility and reproducibility

- [W3C SVG 2 changes](https://www.w3.org/TR/SVG2/changes.html): mesh gradients and related elements were deferred to a future SVG version. Do not use SVG `<mesh>` as the default browser implementation for a mesh-gradient appearance.
- [MDN CSS gradients](https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Images/Using_gradients): supported gradient primitives and layering; choosing them as a mesh-gradient approximation is an engineering choice.
- [jsDelivr documentation](https://www.jsdelivr.com/documentation): complete, ranged, and latest version URLs. Fixed tested versions support reproducibility; `@latest` is a changing dependency selector, not a stable release identifier.
- [Three.js installation](https://threejs.org/manual/pages/installation.html): module/CDN installation and consistent versions/sources for core and addons. Reuse an existing installed version where possible.
- [Three.js WebGLRenderer](https://threejs.org/docs/pages/WebGLRenderer.html): renderer lifecycle and the recommended animation-loop API. Recheck the API for the installed version.

## Performance and lifecycle

- [MDN animation performance](https://developer.mozilla.org/en-US/docs/Web/Performance/Guides/Animation_performance_and_frame_rate): rendering work depends on the animated properties and workload.
- [MDN WebGL best practices](https://developer.mozilla.org/en-US/docs/Web/API/WebGL_API/WebGL_best_practices): draw calls, buffer sizes, resource use, and platform limits. A technology name or a fixed particle count is not a universal performance tier.
- [MDN hardwareConcurrency](https://developer.mozilla.org/en-US/docs/Web/API/Navigator/hardwareConcurrency): available logical processor count; browsers may report a reduced value. Treat it only as a limited signal.
- [MDN requestAnimationFrame](https://developer.mozilla.org/en-US/docs/Web/API/Window/requestAnimationFrame): timestamp-based animation and background-tab behavior.
- [MDN Page Visibility API](https://developer.mozilla.org/en-US/docs/Web/API/Page_Visibility_API): visibility state and visibility-change events. Pausing owned work and resetting elapsed time are implementation decisions.
- [Three.js cleanup](https://threejs.org/manual/pages/cleanup.html), [GSAP context](https://gsap.com/docs/v3/GSAP/gsap.context()/), and [Lottie official repository](https://github.com/airbnb/lottie-web): resource disposal and scoped instance cleanup. Dispose only resources owned by the effect.

## Accessibility and input

- [WCAG 2.2](https://www.w3.org/TR/WCAG22/): the normative requirements. The following Understanding pages explain particular success criteria; they do not constitute a complete audit by themselves.
- [SC 1.4.3 Contrast (Minimum)](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html): ordinary/large text contrast and exceptions.
- [SC 1.4.11 Non-text Contrast](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html): meaningful interface/graphic contrast and exceptions; avoid basing formal checks on anti-aliased boundary pixels.
- [SC 2.1.1 Keyboard](https://www.w3.org/WAI/WCAG22/Understanding/keyboard.html) and [SC 2.4.7 Focus Visible](https://www.w3.org/WAI/WCAG22/Understanding/focus-visible.html): keyboard functionality and visible focus.
- [SC 2.2.2 Pause, Stop, Hide](https://www.w3.org/WAI/WCAG22/Understanding/pause-stop-hide.html): conditional controls for automatic movement and updates. Do not simplify this to a blanket rule about every animation longer than five seconds.
- [SC 2.3.1 Three Flashes or Below Threshold](https://www.w3.org/WAI/WCAG22/Understanding/three-flashes-or-below-threshold.html) and [SC 2.3.3 Animation from Interactions](https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions.html): flashing limits and the distinct Level AAA interaction-motion criterion.
- [MDN prefers-reduced-motion](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/At-rules/@media/prefers-reduced-motion): user preference for reduced nonessential motion, not a low-performance-device flag.
- [MDN cursor](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/cursor) and [pointer media feature](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/At-rules/@media/pointer): pointer display and capability semantics. Keeping the system cursor by default is this skill's usability guidance, not a standalone WCAG prohibition of `cursor: none`.
