# VitalShift progress

## 21 December 2026

Issue #16 adds a [synthetic panel study](docs/panel-study.md) alongside the
existing site and ten-seed dashboard. Protocol c5a227e preceded scoring.
Twenty paired seeds showed a smaller AUROC gap driven by in-site deterioration.
External AUROC change was -0.00131 with a 95% interval spanning zero.
External ECE improved and in-site ECE worsened.

Local replay matched byte for byte. The fast gate passed with 141 Python
tests, including six focused regression tests. No restricted data, new
dependencies, service calls for scoring or site changes. Hospital validation
remains unperformed and requires independent approvals. Earlier site and
walkthrough work remains available in Git history.
