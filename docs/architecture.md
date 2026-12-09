# VitalShift architecture (v0.1 base, draft)

Package `vitalshift` under `src/`. Dependencies point downward only.

```
cli -> experiment -> {features, models, metrics, splits, sites, report}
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
| `cli` | Entry point; reads `RANDOM_SEED` and output path. |

Randomness enters only through `numpy.random.Generator` objects built from the seed in `experiment`. No module reads the clock.

Run: `python -m vitalshift.cli --out results.json`.
