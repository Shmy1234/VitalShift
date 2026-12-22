# VitalShift progress

## 21 December 2026

Issue #18 verified the two frozen simulations on Windows. A fresh external
Python 3.11 environment installed the package and ran vitalshift-demo at seed
1234, 10 trials and 800 patients. Offline Chrome showed B to C standard AUROC
0.546 (0.529 to 0.563) and randomized ECE 0.029 (0.020 to 0.036). The complete
report JSON matched site/data/runs/800.json after excluding site-only replay
masks. The paired B drop reduction of 0.037 aggregates both external sites.

The production guest site used disposable loopback PostgreSQL and no provider
keys. A whitespace question returned HTTP 400. The validation message persisted
after correction before the fix. The [regression](site/tests/recovery.spec.ts)
checks that it clears and that Source restores the same randomized B to C ECE
interval. It also checks the homepage and matrix against ten-seed values.

Independent means from the [20-seed scores](docs/panel-results.json) confirm
external AUROC 0.58720 to 0.58589 and in-site 0.67462 to 0.65992. Paired
external change -0.00131 (95% interval -0.00423 to +0.00141). The smaller gap
mainly reflects in-site deterioration. External ECE improved and in-site ECE
worsened. Replay matched apart from the final CRLF versus LF. Protocol
c5a227e and all scores remain unchanged. Synthetic evidence only.

See [verification](README.md#verification) for commands. The guest check
excludes account creation and screenshot-writing tests. No hospital data,
clinical validation, remote inference or deployment.
