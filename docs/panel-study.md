# Does randomization help on a held-out schedule?

**Synthetic methods study only.** The AUROC gap narrowed because discrimination
fell more in-site than externally. The primary held-out change was -0.00131
(95% interval -0.00423 to +0.00141). This offers no clear evidence of better
held-out discrimination. External calibration improved while in-site calibration
worsened. Repeating the original schedule produced little detectable change.

The [protocol](panel-protocol.md) was committed at c5a227e before scoring.
All 20 seeds contributed to every estimate. No metric was undefined.
These are means across seeds. ECE measures absolute calibration error in ten
equal-width probability bins. Smaller values are better.

| Training | In-site AUROC | Panel AUROC | AUROC gap | In-site ECE | Panel ECE | ECE gap |
|---|---:|---:|---:|---:|---:|---:|
| Standard | .67462 | .58720 | .08741 | .01436 | .02660 | .01224 |
| Repeat | .67434 | .58849 | .08586 | .01328 | .02675 | .01347 |
| Randomized | .65992 | .58589 | .07403 | .01915 | .02228 | .00313 |

Changes below subtract standard within seed, before rounding. Brackets give
paired 95% seed bootstrap intervals. The AUROC gap subtracts panel from in-site.
The ECE gap subtracts in-site from panel.

| Contrast | In-site change | Panel change | Gap change |
|---|---:|---:|---:|
| Randomized AUROC | -.01470 [-.02465, -.00542] | -.00131 [-.00423, .00141] | -.01339 [-.02321, -.00455] |
| Repeat AUROC | -.00027 [-.00555, .00471] | .00128 [-.00115, .00365] | -.00156 [-.00631, .00309] |
| Randomized ECE | .00479 [.00112, .00857] | -.00432 [-.00737, -.00157] | -.00911 [-.01323, -.00518] |
| Repeat ECE | -.00108 [-.00278, .00035] | .00015 [-.00142, .00172] | .00123 [-.00053, .00329] |

Across seeds, 16,000 assigned training patients contributed 15,271 eligible
patients and 40,936 windows (2,478 positive). Each four-view arm had 163,744
rows (9,912 positive), including repeats of those same patients. The first
repeat view is the standard view. Of 8,000 assigned per evaluation group,
7,642 in-site patients contributed 20,336 windows (1,278 positive) and
7,655 panel patients contributed 20,413 windows (1,290 positive).

## Replay

From the repository root in Git Bash with the project virtual environment
active and requirements-dev.txt installed, run

```bash
OPENBLAS_NUM_THREADS=1 PYTHONPATH=src python -m vitalshift.panel_report panel-replay.json
python -m pytest -q tests/test_panel.py
python -c "import json; assert json.load(open('panel-replay.json')) == json.load(open('docs/panel-results.json'))"
```

The [per-seed file](panel-results.json) records counts as eligible patients,
windows and positive windows. Summary arrays contain valid seed count, mean,
lower and upper limits. First run and replay produced identical bytes locally
on Windows with Python 3.11.9, NumPy 2.4.6 and scikit-learn 1.9.1. Measured
process CPU time was 3.219 and 3.156 seconds respectively for generation,
fitting, scoring, checks, aggregation and writing, excluding imports.
Floating point results can vary across platforms.

For each prediction vector the runner checks AUROC by counting positive versus
negative wins with half credit for ties, and ECE by summing absolute bin
residual totals. Tests reconstruct assignments and endpoint labels across
all seeds, challenge future and masked values, inspect scaler and prediction
inputs and recompute published intervals from the stored scores.

## Prior work and limits

The [earlier YAIB review](evaluation.md) motivated grouping by patient before
expanding windows. The [original matrix](../README.md) used three Bernoulli
policies. Here the unseen joint periodic schedule breaks that sampling model.
The assessment still shares a physiology generator and a built-in pre-event
ramp. Separate evaluation cohorts add sampling noise to gaps. Seed intervals
capture simulator variability only. ECE depends on binning and prevalence.
Secondary contrasts are exploratory. No subgroup, hospital or causal
conclusions follow.

A future hospital-held-out replication requires site permission, governance
and ethics review, appropriate data agreements and an approved secure
environment. Prespecify harmonized units, event definitions, timestamps of
actual result availability, censoring and minimum event counts. Resolve
patient overlap across hospitals, reserve entire hospitals before tuning,
fit preprocessing on development data alone, and lock the analysis before
external scoring. Assess uncertainty across hospitals and patients, missingness,
case mix and subgroup calibration. No such data or approvals were sought here.
