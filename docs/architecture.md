# VitalShift architecture (draft)

Package `vitalshift` under `src/`. Dependencies point downward only.

```
cli -> experiment -> {features, models, metrics, splits, sites, report}
demo -> study -> {experiment, curves, metrics, sites, physiology, report}
features -> policy -> physiology
sites -> policy
policy -> physiology
```

| Module | Responsibility |
|---|---|
| `settings` | Typed settings from environment variables; fails fast. |
| `physiology` | Hidden latent trajectories, signals, onset times. |
| `policy` | Observation policy value object; applies it to a cohort to give values and masks. |
| `sites` | Named site policies; random policy sampler for randomized training. |
| `features` | Leakage-safe features and labels at prediction times. |
| `splits` | Patient-level splits. |
| `models` | Logistic regression behind a small `Predictor` protocol. |
| `metrics` | AUROC, ECE, bootstrap interval. |
| `experiment` | One trial per seed, then aggregation over seeds. |
| `report` | Labelled JSON results. |
| `curves` | ROC points on a fixed grid and reliability bin counts. |
| `study` | Every train-site by test-site by method cell over seeds: intervals, curves, shift and paired mitigation effect, explorer inputs. |
| `demo` | One command: runs the study, writes `study.json` and the self-contained dashboard (`web/dashboard.html`), optionally opens it. |
| `cli` | Entry point; reads `RANDOM_SEED` and output path. |

Randomness enters only through `numpy.random.Generator` objects built from the seed in `experiment`. No module reads the clock.

Run: `python -m vitalshift.cli --out results.json` for one training site, `python -m vitalshift.demo --open` for the full study and dashboard.
