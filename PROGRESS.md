# PROGRESS (rewrite each session; newest state only; under 60 lines)

## 2026-12-12 strict release provenance & narrow/reduced-motion check (round 6)
- Hardened `verify_release` in `src/vitalshift/release.py` to reject malformed or tampered release metadata with `ReleaseError` (no unhandled JSON/attribute crashes):
  - Rejects invalid JSON, non-object manifests, boolean `format`/`seed`, empty/missing `disclaimer`, non-dict `config`.
  - Enforces exact `files` set (`index.html`, `study.json`), 64-hex SHA-256 digests, and symlink/reparse-point refusal.
  - Rejects empty or non-boolean `leakage` records and verifies `study.json` provenance (`label`, `disclaimer`, `config`, `leakage`) matches `manifest.json`.
- Verified release dashboard accessible navigation, synthetic-only disclosure (`Simulated`, `Research use only`, footer disclaimer), narrow-viewport (`<=480px`) 44px touch targets and scrollable `#study-nav`, and `prefers-reduced-motion: no-preference` gating via `tests/dashboard.test.mjs` (25/25 passed).
- Rebuilt and verified `artifacts/release/package` and `artifacts/release/vitalshift-synthetic.zip` (`RANDOM_SEED=1234`, `OMP_NUM_THREADS=1`); SHA-256 unchanged (`2d13a120a4555f4bde4d8652626cd1873563812205b237a63ef7b2baba2fe736`, simulated only).

## Verified local state (work/release-readiness)
- `ruff check` + `mypy` on `src/vitalshift/release.py` and `tests/test_release.py`: PASS.
- `pytest tests/test_release.py tests/test_release_safety.py tests/test_entry_points.py`: 32/32 passed (including 14 new malformed/tampered metadata cases).
- `node --test tests/dashboard.test.mjs`: 25/25 passed.
- Release package (`artifacts/release/package`, `artifacts/release/vitalshift-synthetic.zip`): verified, byte-reproducible, safe atomic replacement, leakage audit (4/4 checks passed, simulated only; no clinical claims).
- Protected changes on branch (from prior rounds, untouched this pass): `pyproject.toml`, `.github/workflows/release-package.yml`.

## Simulated results (seed 1234, 10 seeds; synthetic, not clinical)
- Paired AUROC drop removed by randomization: A +0.009 (-0.005 to 0.026), B +0.037 (0.003 to 0.072), C +0.057 (0.013 to 0.111).
- Paired ECE rise removed by randomization: A +0.008 (0.001 to 0.016), B +0.050 (0.013 to 0.113), C +0.057 (0.025 to 0.091).
- In-site standard AUROC: A 0.666, B 0.678, C 0.584 (synthetic signal remains weak; not clinical evidence).

## Not verified / external blockers
- Live headless browser run at 375px / `prefers-reduced-motion: reduce` (Playwright not installed in local `.venv`/Node; verified via CSS/DOM assertions in `tests/dashboard.test.mjs`).
- Hosted GitHub Actions run of `release-package.yml` (blocked: local-only, no push/PR/deploy authorized).
- Manual screen-reader (NVDA/VoiceOver) audio pass.
- Static hosting / PyPI publish (blocked: requires owner approval & push).

## 2026-12-12 - Targeted design fixes

The simulated dashboard opens at the matrix. Shared shading replaces boxed cells while dashed held-out outlines and the selection indicator remain.
