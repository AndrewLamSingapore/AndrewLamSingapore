# Public visual design standard — ORQEVIA monochrome

Owner direction: 9 December 2026. Unify public UI around ORQEVIA's visual identity. Candidate standard; not a deployed migration or 10/10 claim. The public reference is Authority Engine's ORQEVIA monochrome product, not the separate olive/cream protected workspace. Preserve product identity, source ownership, private execution, and historical coursework.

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
| Success text | #86EFAC | #166534 |
| Warning text | #FACC78 | #854D0E |
| Error text | #FCA5A5 | #991B1B |
| Information text | #93C5FD | #1E40AF |

Use semantic names, not global hex substitutions. Apply to public navigation, page chrome, cards, typography, forms, dialogs and interaction states. Neutral actions should not use semantic warning or success colours. Keep native photographs, cinematic scenes, product marks and meaningful chart, aquarium and game-state colours. Status must include a text label, icon or pattern, not colour alone. Focus must be clearly visible against adjacent surfaces; test actual rendered states. Retain user-selectable light/dark modes where supported; never force dark mode.

## Contrast observations

Calculated opaque sRGB pairs, not rendered acceptance: ORQEVIA white/black 21:1, muted #B3B3B3/black 10.02:1, #303030/#0B0B0B 1.49:1, ghost border #555555/#0B0B0B 2.64:1, proposed #777777/#0B0B0B 4.40:1. The first separator can remain decorative, but an essential control boundary needs an appropriate contrast treatment. Light muted #525252/white 7.81:1. Reference: https://www.w3.org/TR/WCAG22/ (1.4.1, 1.4.3, 1.4.11). Target 7:1 for ordinary body text where practical, WCAG AA minimum 4.5:1 ordinary text and 3:1 qualifying large text and applicable non-text UI. Test composited backgrounds, gradients, hover, active, disabled, selected, focus, errors and both themes; automated findings alone are not conformance.

## Typography and usability

Target body 17–18 CSS px, controls 16 px, captions and status 14 px, decorative microtext 12 px only. Chinese body 18 px with generous line-height. Use relative sizing and responsive heading scale; test 200% enlargement, reflow, text spacing, 44px recommended touch targets, keyboard and screen-reader behaviour. Measure actual computed styles, not only source declarations.

## Migration sequence

1. Authority Engine public shell and ORQEVIA public product, then shared gateway, evidence, contact and static pages.
2. THE PORTAL, Living Worlds and Sky Tablet public chrome; preserve meaningful game/research visualisation and art.
3. VELYQUA website and application public chrome; preserve water-quality status, charts, alert meaning and native data visualisation.
4. Maxwell public learning surface and workload lab.
5. GitHub profile and repository banners/README diagrams, not GitHub-owned native chrome. Historical Flask coursework remains preserved, excluded from active release gates; prior contrast findings remain unresolved.
6. Separate approval and qualification for protected ORQEVIA workspace palette changes, if ever required.

For each owning repository: inventory existing roles; migrate tokens and styles on a review branch; inspect light/dark, narrow/wide, English/Chinese, focus/hover/active/error, enlarged text and actual task journeys; verify CI, exact production revision and anonymous browser evidence; preserve rollback. No claim of all buttons working from a DOM inventory or render-only check. Do not deploy an untested global CSS override.
