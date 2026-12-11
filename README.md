# VitalShift

Does an early-warning model learn physiology, or the measurement habits of the hospital that produced its training data? VitalShift builds synthetic hospitals that differ only in when they measure, trains a model at one, tests it at the others, and shows how much accuracy and calibration are lost.

Research use only. Every number below comes from synthetic patients; none is clinical evidence.

![VitalShift observation research lab dashboard showing paired measurement schedules and cross-site performance in dark mode](docs/images/dashboard-dark.png)

## Problem

A site's measurement policy (how often each vital sign is taken, and whether sicker patients are measured more) is itself a signal. A model can learn "this patient was measured often" instead of "this patient is deteriorating", then fail when a new hospital measures differently. Real multi-hospital data cannot show this cleanly because physiology and policy are entangled, so VitalShift generates data where physiology is identical across sites and only the observation policy changes.

## What it does

- Generates synthetic patients with a hidden severity trajectory, three signals and at most one deterioration onset.
- Defines a site purely as an observation policy: a base measurement rate per signal plus an informativeness strength that raises the rate when severity is high.
- Builds leakage-safe features (last value, measured flag, hours since last measurement, count) using only data up to the prediction time, with patient-level splits.
- Trains a logistic regression at each site (standard) and a policy-randomized variant that sees the training patients under several random policies (the mitigation).
- Evaluates every train-site by test-site pair over 10 seeds: AUROC, expected calibration error (ECE), ROC and reliability curves, bootstrap 95% intervals.
- Renders all of it in a static dashboard: cross-site matrix, per-site ROC curves, calibration plots, shift summary, and an interactive observation-policy explorer.

## Quick start

```powershell
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements-dev.txt
$env:PYTHONPATH = "src"; $env:APP_ENV = "development"; $env:LOG_LEVEL = "info"; $env:RANDOM_SEED = "1234"
python -m vitalshift.demo --open
```

The demo runs the full study (about 6 s measured on a laptop for the default 10 seeds), writes `artifacts/demo/study.json` and a self-contained `artifacts/demo/index.html`, and opens it. `python -m vitalshift.cli --out results.json` runs the smaller single-training-site experiment. `./verify --fast` runs format, lint, types and tests.

## Architecture

```mermaid
flowchart LR
    P[physiology: hidden severity and signals] --> O[policy: per-site measurement]
    S[sites: A, B, C and random policies] --> O
    O --> F[features: leakage-safe, patient splits]
    F --> M[models: standard and policy-randomized]
    M --> E[experiment: one trial per seed and train site]
    E --> ST[study: matrix, curves, intervals]
    ST --> D[demo: study.json and dashboard HTML]
```

More detail in `docs/architecture.md`; the spec is `docs/spec.md`.

## Results

Simulated, seed 1234, 10 seeds, 800 training-site patients, 400 patients per other site. Produced by `python -m vitalshift.demo` (see `artifacts/demo/study.json`). Mean and bootstrap 95% interval of the AUROC drop (in-site minus other-site AUROC, averaged over the two other sites; positive means worse away from home).

| Training site | Standard drop | Randomized drop | Drop removed by randomization (paired) |
|---|---|---|---|
| A escalation | +0.051 (0.021 to 0.080) | +0.042 (0.010 to 0.074) | +0.009 (-0.005 to 0.026) |
| B routine dense | +0.096 (0.057 to 0.141) | +0.058 (0.037 to 0.077) | +0.037 (0.003 to 0.072) |
| C routine sparse | -0.014 (-0.069 to 0.033) | -0.071 (-0.102 to -0.040) | +0.057 (0.013 to 0.111) |

Calibration (ECE rise at other sites): randomization removed +0.008 (0.001 to 0.016) at A, +0.050 (0.013 to 0.113) at B and +0.057 (0.025 to 0.091) at C, all simulated.

What this shows and does not show:

- Training at a dense-measurement site and testing elsewhere loses the most AUROC, and randomized training removes part of that loss with an interval that excludes zero.
- At site A (the informative-measurement site) the AUROC benefit is small and its interval includes zero.
- Site C has the weakest in-site AUROC (0.584 standard) because few measurements carry little information, so its "drop" is negative: other sites are easier for it, which is lost information rather than a learned shortcut.
- Absolute signal is weak (in-site AUROC 0.58 to 0.68), the sites and task are placeholders, and the model is a logistic regression. These results say nothing about real hospitals.

## Dashboard views

The static dashboard follows an observation-research-lab layout with dark and light themes (`prefers-color-scheme` default, persisted toggle, `#theme=` override), URL hash state (`#train=...&metric=...&test=...`), landmark navigation, a paired single-trajectory observation schedule comparison, an inline matrix curve inspector, exact shift interval disclosures, and stacked mobile matrix cards. Verified in Playwright Chrome with axe-core (0 violations) and keyboard checks at 1440px desktop and 375px mobile in both themes with zero horizontal overflow.

| Light mode (1440px desktop) | Mobile layout (375px dark) |
|---|---|
| ![VitalShift observation research lab dashboard in light mode](docs/images/dashboard-light.png) | ![VitalShift observation research lab dashboard on 375px mobile viewport](docs/images/dashboard-mobile.png) |

## Limitations

- Synthetic physiology and three hand-picked policies; no real or restricted data.
- Logistic regression only. LightGBM, GRU with missingness masks, abstention and coverage-risk analysis are not built.
- One mitigation (policy randomization); the intervals for it overlap zero at one of three training sites.
- The spec is still a draft awaiting owner approval and acceptance tests.

## Status

v3 design: simulator, evaluation, cross-site study, observation-research-lab dark/light/mobile dashboard with paired schedule explorer and matrix curve inspector, Python and Node test suites, Playwright and axe-core checks, and refreshed dashboard screenshots. See `PROGRESS.md` for what is verified and what is not.
