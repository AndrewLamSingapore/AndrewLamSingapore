# Public visual design standard — ORQEVIA monochrome

Owner direction: 11 December 2026 supersedes the 9 December colour policy. Black, white and neutral grayscale are the estate-wide visual identity, including ORQEVIA, God's Eye and all ten repositories' owner-controlled UI. This is a source qualification standard, not a deployed migration or 10/10 claim. Preserve product ownership, private execution, and the submitted coursework milestone.

## Reference tokens

| Role | Dark | Light |
| --- | --- | --- |
| Canvas | #000000 | #FFFFFF |
| Surface | #0B0B0B | #F7F7F7 |
| Raised | #1A1A1A | #EEEEEE |
| Main text | #FFFFFF | #141414 |
| Secondary text | #B3B3B3 | #525252 |
| Decorative separator | #303030 | #D4D4D4 |
| Functional control boundary | #777777 | #767676 |
| Primary button background | #FFFFFF | #141414 |
| Primary button foreground | #000000 | #FFFFFF |
| Success text | #FFFFFF | #141414 |
| Warning text | #FFFFFF | #141414 |
| Error text | #FFFFFF | #141414 |
| Information text | #FFFFFF | #141414 |

Use semantic names, not global hex substitutions. Apply to public navigation, page chrome, cards, typography, forms, dialogs and interaction states. All UI surfaces, controls, charts, diagrams, icons and status styling must be achromatic; no chromatic gradients or accents. Distinguish success, warning, error, information, pending, disabled and stale with explicit text and iconography, patterns or line styles. Never convey status by luminance alone. Preserve native photographs, scientific source imagery, original evidence screenshots and external brand marks when recolouring would alter meaning; decorative media may be grayscale. Preserve chart values, labels, legends and domain semantics; do not apply blanket CSS grayscale filters to evidence or product views. Focus must be clearly visible against adjacent surfaces; test actual rendered states. Retain user-selectable light/dark modes where supported; never force dark mode.

## Contrast observations

Calculated opaque sRGB pairs, not rendered acceptance: ORQEVIA white/black 21:1, muted #B3B3B3/black 10.02:1, #303030/#0B0B0B 1.49:1, ghost border #555555/#0B0B0B 2.64:1, proposed #777777/#0B0B0B 4.40:1. The first separator can remain decorative, but an essential control boundary needs an appropriate contrast treatment. Light muted #525252/white 7.81:1. Reference: https://www.w3.org/TR/WCAG22/ (1.4.1, 1.4.3, 1.4.11). Target 7:1 for ordinary body text where practical, WCAG AA minimum 4.5:1 ordinary text and 3:1 qualifying large text and applicable non-text UI. Test composited backgrounds, gradients, hover, active, disabled, selected, focus, errors and both themes; automated findings alone are not conformance.

## Typography and usability

Target body 17–18 CSS px, controls 16 px, captions and status 14 px, decorative microtext 12 px only. Chinese body 18 px with generous line-height. Use relative sizing and responsive heading scale; test 200% enlargement, reflow, text spacing, 44px recommended touch targets, keyboard and screen-reader behaviour. Measure actual computed styles, not only source declarations.

## Migration sequence

1. Authority Engine public shell and ORQEVIA public product, then shared gateway, evidence, contact and static pages.
2. THE PORTAL, Living Worlds and Sky Tablet public chrome; convert interactive visualisations with labels and patterns while preserving source art and research evidence.
3. VELYQUA website and application together: reconcile canonical brand tokens, app theme, marketing Tailwind configuration, hard-coded colour utilities and alerts. Preserve water-quality meaning via text, icons, patterns and explicit thresholds; do not modify care logic or data.
4. Maxwell public learning surface and workload lab.
5. GitHub profile and repository banners/README diagrams, not GitHub-owned native chrome. Include Flask portfolio in source and standalone UX review; preserve submitted coursework and grading access. No production coursework changes without separate authorization.
6. Protected ORQEVIA workspace and God's Eye: prepare offline source candidates against existing tokens and qualify all states on authorized infrastructure. No change to access policy, runtime, credentials or ABEX while parked.

For each owning repository: inventory existing roles; migrate tokens and styles on a review branch; inspect light/dark, narrow/wide, English/Chinese, focus/hover/active/error, enlarged text and actual task journeys; verify CI, exact production revision and anonymous browser evidence; preserve rollback. No claim of all buttons working from a DOM inventory or render-only check. Do not deploy an untested global CSS override.

## Owner scope and release boundaries — 11 December 2026

All ten repositories: ORQEVIA, Authority Engine, VELYQUA, The Portal, Living Worlds, Sky Tablet, VELYQUA Website, Maxwell Operations Toolkit, the GitHub profile and Flask Portfolio. Preserve existing design architecture; no duplicate runtime or global grayscale filter. Each candidate needs an inventory of actual colour usages, review of semantic labels, exact-source regression tests and visual/keyboard acceptance before promotion. Preserve Vercel hold, ABEX parking, private runtime and billing. Draft source artefacts do not establish production acceptance.
