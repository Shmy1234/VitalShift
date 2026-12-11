# PROGRESS (rewrite each session; newest state only; under 60 lines)

## Current goal
v2 polish pass on branch `agent/v2-polish` (from `origin/main`): accessible dark/light/mobile dashboard, expanded Node and Python test suites, regenerated demo with real rendered screenshots in README.

## Done (verified locally on Windows: Python 3.11.9, Node v26.13.1, Chrome 158.0.8127.108)
- Dashboard polish (`src/vitalshift/web/{dashboard,styles,results,explorer}.html`):
  - Refined dark and light theme tokens for WCAG AA contrast (adjusted light `--accent` `#0d6861`, light `--standard` `#9a4406`, muted ink and subtle matrix tint).
  - Hardened 375px mobile and 1280px desktop layouts (`minmax(min(..., 100%), 1fr)`, `min-width: 0`, scrollable matrix region, native disclosure markers); verified in headless Chrome CDP with zero horizontal overflow (`scrollWidth == innerWidth` at 1280px dark/light and 375px mobile) and zero console errors.
  - Added landmarks (`<main>`, `<footer>`), skip link, `aria-live="polite"` status announcements, `hashchange` handling, optional `#theme=` hash support, `aria-valuetext` on sliders, active training-site row highlight, SVG `<desc>` summaries, and keyboard arrow/Home/End navigation across segmented groups, matrix cells, and chart panels.
- Node dashboard tests (`tests/dashboard.test.mjs`, `tests/dashboard-harness.mjs`): expanded from 7 to 15 passing tests (`node --test tests/dashboard.test.mjs`) covering theme toggle & storage persistence, URL hash roundtrip & `hashchange`, all explorer controls, empty/error/sparse states, ARIA semantics, keyboard navigation, and matrix/ROC/calibration/shift data integrity.
- Python test suite (`tests/`): expanded from 38 to 76 passing tests (`pytest -q`) covering synthetic physiology/policy/site properties, leakage-safe feature boundaries, patient-level split invariants, AUROC/ECE/bootstrap properties, ROC/reliability curves, study aggregation, logistic predictor, and CLI/demo/settings edge cases.
- Demo & README screenshots: regenerated `artifacts/demo/{study.json,index.html}` via `python -m vitalshift.demo` (4.77 s measured for 10 seeds, seed 1234), captured real 2x headless Chrome screenshots into `docs/images/dashboard-{dark,light,mobile}.png`, replaced README screenshot placeholder, and verified every README number against `study.json`.
- Zero protected paths edited.

## Verification results
- `bash ./verify --fast`: PASS (`docs`, `hygiene`, `py-format`, `py-lint`, `py-types` across 27 files, `py-tests` 76 passed).
- `node --test tests/dashboard.test.mjs`: PASS (15 passed, 0 failed).
- `scripts/guard.py docs`, `hygiene`, `diff --base origin/main`, `commits --base origin/main`: PASS.
- Headless Chrome CDP check: PASS (1280px dark, 1280px light, 375px mobile; `overflowX: false`, `consoleErrors: []`).

## Simulated results (seed 1234, 10 seeds; synthetic, not clinical)
- Paired AUROC drop removed by randomization: A +0.009 (-0.005 to 0.026), B +0.037 (0.003 to 0.072), C +0.057 (0.013 to 0.111).
- Paired ECE rise removed by randomization: A +0.008 (0.001 to 0.016), B +0.050 (0.013 to 0.113), C +0.057 (0.025 to 0.091).
- In-site standard AUROC: A 0.666, B 0.678, C 0.584 (synthetic signal remains weak; not clinical evidence).

## Not verified / unavailable
- Automated axe-core / Playwright browser audit not installed in this environment (checked ARIA/focus/keyboard via Node tests and layout/console via headless Chrome CDP).
- `./verify --full` runs `guard.py diff` against local `main` (verified directly with `--base origin/main` as well as `./verify --fast`).
- No acceptance tests in `acceptance/` (owner-owned); spec still draft; no LightGBM/GRU baselines yet.

## Next (max 5, ordered)
1. Owner reviews `agent/v2-polish` and merges to `main`.
2. Owner approves `docs/spec.md` and adds acceptance tests.
3. Strengthen synthetic generator signal so policy shortcut is larger, then re-run study.
4. Add LightGBM and GRU baselines (requires dependency approval).
5. Wire dashboard Node tests into CI and host static dashboard on GitHub Pages.
