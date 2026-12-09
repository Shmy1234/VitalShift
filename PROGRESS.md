# PROGRESS (rewrite each session; newest state only; under 60 lines)

## Current goal
v0.1 base version on branch `agent/v01-base`: draft spec plus the core simulator-to-evaluation workflow. Awaiting owner review.

## Done (verified locally: `./verify --fast` PASS on Python 3.11.9, Windows)
- `docs/spec.md` (Status: draft, pending owner approval) and `docs/architecture.md`.
- Python package `vitalshift` in `src/`: synthetic physiology (hidden latent severity, onsets, three signals), per-site observation policies, leakage-safe features, patient-level splits, logistic regression, AUROC, ECE, bootstrap intervals, standard vs policy-randomized training, JSON report, CLI.
- 28 tests in `tests/` covering determinism, leakage, patient-level splits, metrics, settings, end to end CLI.
- `pyproject.toml` and pinned `requirements-dev.txt` (protected paths, review as protected-change). Ruff excludes `scripts/` because the protected `scripts/guard.py` does not pass the project lint rules.

## How to run
```
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements-dev.txt
PYTHONPATH=src RANDOM_SEED=1234 APP_ENV=development LOG_LEVEL=info python -m vitalshift.cli --out artifacts/results.json
./verify --fast
```
Default experiment (10 seeds, 800 train-site patients) took about 4 s on a laptop (measured, one run).

## Simulated results (seed 1234, 10 trials; synthetic, not clinical)
- Standard in-site AUROC 0.666, routine_dense 0.655, routine_sparse 0.575; randomized 0.659, 0.658, 0.577.
- Mean cross-site AUROC degradation: standard 0.051, randomized 0.042; the bootstrap intervals overlap, so the base does not show that randomization helps. Signal is weak (AUROC near 0.66) and sparse-site loss is partly lost information, not only a learned shortcut.

## Not verified / not done
- No acceptance tests in `acceptance/` (protected, owner-owned); spec names proposed ones.
- No LightGBM, GRU, dashboard, benchmark smoke test or packaging. No package install step (tests and CLI use `PYTHONPATH=src` / pytest `pythonpath`).
- `./verify --full` not run; CI not run; coverage and mutation testing not run.
- Site policies and task parameters are placeholders pending the owner's choice.

## Next (max 5, ordered)
1. Owner reviews and approves or edits `docs/spec.md`; add acceptance tests.
2. Tune generator so the policy shortcut matters more (stronger precursor signal, check degradation with intervals).
3. Add LightGBM and GRU baselines (approval for dependencies needed).
4. Static dashboard (Vite + React) reading the results JSON.
5. Benchmark smoke test and release packaging in CI.

## Gotchas / do not
- Never edit protected paths; `pyproject.toml` and `requirements-dev.txt` changed here only as part of this reviewed base.

## Open questions for human
- Approve the spec; confirm site policies, prediction task and dashboard hosting.
