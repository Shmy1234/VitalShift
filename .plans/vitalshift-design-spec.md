# VitalShift v3 Design Spec

## Direction

VitalShift is an observation research lab for studying whether an early-warning model learns synthetic physiology or hospital measurement habits. It avoids clinical alert styling or diagnostic framing.

- Visual metaphor: the same hidden severity trajectory paired with different measurement schedules.
- Themes: warm paper light theme (`#f6f4ee` canvas, `#fffdf8` surface, `#202924` text) and deep slate-green dark theme (`#171d1b` canvas, `#202824` surface, `#eef1e9` text). Initial theme follows `prefers-color-scheme` unless overridden by saved preference or `#theme=`.
- Accents: muted teal (`#216c5f` light, `#8ed4bd` dark) for policy-randomized training and active controls, rust orange (`#98491f` light, `#ecaa82` dark) for standard training, cobalt (`#3458bf` light, `#a4baff` dark) for reference schedule and focus outlines.
- Typography: editorial serif (`Iowan Old Style`, `Palatino Linotype`, `Georgia`) for display and section headings, grotesk sans (`Inter`, `Segoe UI`, `system-ui`) for interface copy, tabular monospace (`IBM Plex Mono`, `Consolas`) for numerical readouts, intervals, and SVG axes.

## Functionality Matrix

| Capability | Classification | Notes |
|---|---|---|
| Synthetic physiology, site policies, logistic predictor, 10-seed bootstrap study | Existing | Unchanged engine and `study.json` schema. |
| Observation-policy presets, sliders, random policy draw, redraw button | Existing | Preserved deterministic PRNG and keyboard focus retention. |
| Paired single-trajectory schedule comparison (`selected` vs `routine_sparse` reference) | Implemented in v3 | Both tracks share one trajectory and random draw. |
| Research lab design system, theme tokens, landmark navigation | Implemented in v3 | Semantic tokens in `styles.html`, `<nav>` to Explore, Results, Methods. |
| Matrix cell curve inspector with paired mitigation context | Implemented in v3 | Opens ROC and calibration for a selected train/test pair; Escape and Close restore focus. |
| Mobile stacked matrix cards, readable SVG viewBoxes, exact shift interval disclosures | Implemented in v3 | Zero horizontal overflow at 375 px; non-overlapping shift axis ticks. |
| LightGBM, GRU with missingness masks, abstention, real clinical validation | Explicitly future | Not built; no UI controls rendered for unsupported capabilities. |

## States, Motion, and Accessibility

- States: loading message before JSON parse, empty state when `study.cells` is empty, actionable error banner with `role="alert"` on malformed JSON, empty-patient explorer fallback, and empty-bin calibration caption when no bin reaches 30 pooled predictions.
- Motion: routine selection and keyboard actions update instantaneously; subtle button hover transition runs only under `(hover: hover) and (prefers-reduced-motion: no-preference)`.
- Keyboard and focus: skip link, arrow/Home/End navigation across segmented controls, matrix disclosure triggers, and chart panels; focus preserved across re-renders; curve inspector moves focus to its heading and restores focus on close or Escape.
- Provenance: every metric is labeled `Simulated`, caveats on weak in-site AUROC (0.584 to 0.678) and Site C negative standard drop sit adjacent to the results, and the research-only disclaimer appears in the hero and footer.

## Verification

- `bash ./verify --fast`: docs, hygiene, ruff format/lint, mypy, pytest (76 tests).
- `node --test tests/dashboard.test.mjs`: 19 tests covering state, URL hash, theme preference, paired timeline determinism, empty/error states, curve inspector focus, keyboard navigation, and shift axis tick spacing.
- Playwright (Chrome) + axe-core at 1440 px and 375 px in both dark and light themes, default and expanded states: 0 axe violations, 0 console/page errors, `scrollWidth === innerWidth`.
