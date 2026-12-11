# PROGRESS (rewrite each session; newest state only; under 60 lines)

## Current goal
v1 finish on branch `agent/v1-finish` (from merged base): cross-site shift study, results dashboard, one-command demo, recruiter README. Awaiting owner review.

## Done (verified locally: `./verify --fast` PASS, 38 Python tests, Python 3.11.9, Windows)
- Base from PR #4: synthetic simulator, per-site observation policies, leakage-safe features, patient-level splits, logistic regression, AUROC/ECE, bootstrap intervals, CLI.
- `experiment.evaluate_trial(seed, train_site, config)` now returns scored predictions for any training site; `run_trial` reuses it (same results as before).
- `curves` and `study`: every train site x test site x method (standard, policy-randomized) over 10 seeds with intervals, ROC and reliability curves, shift summary, paired mitigation effect, explorer inputs.
- `demo` and `web/dashboard.html`: `python -m vitalshift.demo --open` writes `artifacts/demo/study.json` and a self-contained `index.html` (dark-first, light toggle, accent #2DD4BF): headline tiles, cross-site matrix (AUROC/ECE), ROC small multiples, calibration plots, shift summary, observation-policy explorer. Template split into `web/{dashboard,styles,results,explorer}.html`. Checked by eye in the in-app browser (desktop, dark and light); no console errors. Interaction tests: `node --test tests/dashboard.test.mjs` (7 pass: focus kept on slider and button updates, URL hash restores site and metric, empty and error states, seeded policy draw, keyboard CI disclosure); not wired into `./verify` (no package.json).
- README rewritten with a results table; `docs/architecture.md` updated.
- `pyproject.toml` changed once: package-data for `web/*.html` (protected, own commit).

## Simulated results (seed 1234, 10 seeds; synthetic, not clinical)
- Randomization removes AUROC drop: A +0.009 (-0.005 to 0.026), B +0.037 (0.003 to 0.072), C +0.057 (0.013 to 0.111). ECE rise removed: A +0.008, B +0.050, C +0.057.
- Site C "drop" is negative because its in-site model is the weakest (information loss).

## Not verified / not done
- `./verify --full` and CI not run; no axe/Playwright accessibility check; mobile layout not inspected (emulation stayed 1024 wide), contrast not formally measured.
- No acceptance tests in `acceptance/` (owner-owned); spec still draft.
- No LightGBM, GRU, abstention analysis, benchmark smoke test or hosted dashboard. Dashboard is static HTML, not React.
- Generator signal is weak (AUROC about 0.58 to 0.68); site policies are placeholders.
- Screenshots in README are placeholders.

## Next (max 5, ordered)
1. Owner approves `docs/spec.md`, adds acceptance tests.
2. Strengthen the generator so the policy shortcut matters more, re-run study.
3. LightGBM and GRU baselines (dependency approval needed).
4. Playwright + axe check of the dashboard; take README screenshots.
5. Host the dashboard (GitHub Pages).

## Gotchas / do not
- Never edit protected paths. Fetch of `origin` failed (private repo, wrong gh account); branch cut from the local `origin/main` ref (91ee311, PR #4 merge).
