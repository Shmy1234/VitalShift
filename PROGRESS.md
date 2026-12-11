# PROGRESS (rewrite each session; newest state only; under 60 lines)

## Current goal
v3 design pass on branch `agent/v3-design` (from `origin/main`): observation research lab visual system, paired single-trajectory observation schedule explorer, inline matrix curve inspector, phone-readable matrix cards and charts, Playwright and axe-core verification, and refreshed README screenshots.

## Done (verified locally on Windows: Python 3.11.9, Node v26.13.1, Chrome via Playwright)
- Research lab design system (`src/vitalshift/web/{dashboard,styles,explorer,results}.html`):
  - Semantic light and dark theme tokens with `prefers-color-scheme` default, editorial serif display headings, tabular monospace numerals, and reduced-motion-safe hover feedback.
  - Paired observation-policy explorer comparing the active policy against the sparse reference on the same synthetic trajectory and random draw, with measurement-hour disclosures and deterministic policy draws.
  - Study landmark navigation (`Explore`, `Results`, `Methods`), in-site AUROC range and Site C negative-drop caveats near results, inline matrix curve inspector (ROC + calibration + paired mitigation CI) with Escape/Close focus restoration and `#test=` URL sync, and explicit empty-bin calibration caption.
  - Phone readability at 375 px: stacked matrix cards preserving explicit ARIA table roles, compact SVG viewBoxes keeping rendered chart labels readable (`>= 10.5 px`), non-overlapping shift axis ticks, and accessible `Exact intervals` disclosures on shift plots.
- Node dashboard tests (`tests/dashboard.test.mjs`): expanded to 19 passing tests covering paired schedule comparison, matrix curve inspector focus and Escape handling, empty calibration bins, valid `aria-current="true"`, and shift axis tick spacing.
- Design spec and refreshed media: added `.plans/vitalshift-design-spec.md`, regenerated `artifacts/demo/{study.json,index.html}` via `python -m vitalshift.demo` (seed 1234, 10 seeds), replaced `docs/images/dashboard-{dark,light,mobile}.png` with fresh 2x Playwright Chrome captures, and updated `README.md`.
- Zero protected paths edited.

## Verification results
- `bash ./verify --fast`: PASS (`docs`, `hygiene`, `py-format`, `py-lint`, `py-types`, `py-tests` 76 passed).
- `node --test tests/dashboard.test.mjs`: PASS (19 passed, 0 failed).
- `scripts/guard.py docs`, `hygiene`, `diff --base origin/main`, `commits --base origin/main`: PASS.
- Playwright Chrome + axe-core audit (`1440px` and `375px`, dark and light, default and expanded curve inspector/details): PASS (`0` axe violations, `0` console/page errors, `scrollWidth == innerWidth`, keyboard focus and Escape restoration verified).

## Simulated results (seed 1234, 10 seeds; synthetic, not clinical)
- Paired AUROC drop removed by randomization: A +0.009 (-0.005 to 0.026), B +0.037 (0.003 to 0.072), C +0.057 (0.013 to 0.111).
- Paired ECE rise removed by randomization: A +0.008 (0.001 to 0.016), B +0.050 (0.013 to 0.113), C +0.057 (0.025 to 0.091).
- In-site standard AUROC: A 0.666, B 0.678, C 0.584 (synthetic signal remains weak; not clinical evidence).

## Not verified / unavailable
- Full screen-reader (NVDA/VoiceOver) manual pass and assistive-technology conformance remain unverified.
- No acceptance tests in `acceptance/` (owner-owned); spec still draft; no LightGBM/GRU baselines yet.

## Next (max 5, ordered)
1. Merge `agent/v3-design` after green GitHub CI.
2. Owner approves `docs/spec.md` and adds acceptance tests.
3. Strengthen synthetic generator signal so policy shortcut is larger, then re-run study.
4. Add LightGBM and GRU baselines (requires dependency approval).
5. Wire dashboard Node tests into CI and host static dashboard on GitHub Pages.
