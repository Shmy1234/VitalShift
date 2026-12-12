# PROGRESS (rewrite each session; newest state only; under 60 lines)

## 2026-12-12 real-browser a11y/keyboard pass & CI reproducible smoke (round 5)
- Real-browser check on unpacked `artifacts/release/vitalshift-synthetic.zip` (served locally on `127.0.0.1`, server stopped after check):
  - `lang="en"`, `aria-busy="false"`, visible skip link with focus ring (`rgb(23, 79, 139) solid 1.6px`), 1 header/nav/main/footer, clean `H1`–`H4` hierarchy, 0 unnamed interactive elements.
  - WCAG 2.1 AA contrast: 0 failures across 432 rendered text elements.
  - Keyboard navigation: `Tab` -> Skip link; `ArrowRight` + `Enter` on segmented controls (`AUROC` -> `ECE`, hash updated, focus retained); matrix cell opens curve inspector (`#train=escalation&metric=ece&test=escalation`, focus moves to `H3`); `Escape` closes inspector and restores focus to matrix cell.
- Protected change (disclosed): `.github/workflows/release-package.yml` now verifies `.sha256` sidecar (`sha256sum -c`), unpacks the ZIP to `/tmp/unpacked` and runs `vitalshift-release --verify`, and rebuilds to `/tmp/release-b` asserting byte-identical ZIP (`cmp -s`).
- Deterministic package integrity: rebuilt `artifacts/release/package` and `artifacts/release/vitalshift-synthetic.zip` (`RANDOM_SEED=1234`, 1 CPU thread); SHA-256 unchanged (`2d13a120a4555f4bde4d8652626cd1873563812205b237a63ef7b2baba2fe736`, 37,066 bytes, simulated only).

## Verified local state (work/release-readiness)
- `./verify --fast`: PASS (`docs`, `hygiene`, `py-format`, `py-lint`, `py-types`, `py-tests`).
- `node --test tests/dashboard.test.mjs`: PASS (24/24).
- `tests/test_release_safety.py` + `tests/test_entry_points.py`: 13/13 passed, 0 skipped (junction fallback on unprivileged Windows).
- Release package (`artifacts/release/package`, `artifacts/release/vitalshift-synthetic.zip`): verified, byte-reproducible, safe atomic replacement, leakage audit (4/4 checks passed, simulated only; no clinical claims).
- Protected changes on branch (for integration review): `pyproject.toml` (`[project.scripts]`), `.github/workflows/release-package.yml`.

## Simulated results (seed 1234, 10 seeds; synthetic, not clinical)
- Paired AUROC drop removed by randomization: A +0.009 (-0.005 to 0.026), B +0.037 (0.003 to 0.072), C +0.057 (0.013 to 0.111).
- Paired ECE rise removed by randomization: A +0.008 (0.001 to 0.016), B +0.050 (0.013 to 0.113), C +0.057 (0.025 to 0.091).
- In-site standard AUROC: A 0.666, B 0.678, C 0.584 (synthetic signal remains weak; not clinical evidence).

## Not verified / external blockers
- Hosted GitHub Actions run of `release-package.yml` (blocked: local-only, no push/PR/deploy authorized).
- Manual screen-reader (NVDA/VoiceOver) audio pass.
- Static hosting / PyPI publish (blocked: requires owner approval & push).
