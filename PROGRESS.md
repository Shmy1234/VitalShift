# PROGRESS (rewrite each session; newest state only; under 60 lines)

## 2026-12-12 release output safety fix (round 4b)
- Fixed: `build_release` no longer deletes `out_dir` or a `.partial` sibling. It stages in a unique temp dir beside the output, refuses symlinked/junctioned output or parent, a non-directory, or nonempty content that is not a prior simulated release, re-checks before swap, swaps via unique backup, restores on failure and removes only its own staging.
- `build_zip` writes to a unique temp file and replaces only a prior VitalShift archive (exact entry set) and a well-formed `.sha256` sidecar; unrelated files, foreign ZIPs and links are refused untouched.
- Default `--out-dir` is now `artifacts/release/package`.
- Evidence: `tests/test_release_safety.py` with disposable sentinel dirs: unrelated dir, file target, junction output (Windows `mklink /J`), existing `.partial`, rebuild, failure mid-render preserves prior release, ZIP overwrite refusals; 17 passed, 1 skipped (file symlink needs privilege on this host). `./verify --fast` PASS; dashboard 24/24. Rebuilt release ZIP digest unchanged (2d13a120...e736); fresh unzip verifies; `--out-dir artifacts` refused with exit 1.

## 2026-12-12 offline distribution ZIP (round 4)
- `vitalshift-release --zip PATH`: verifies the package, then writes a byte-reproducible ZIP (fixed timestamps, sorted entries) with index.html, study.json, manifest.json, LICENSE (Apache-2.0, packaged copy tested equal to repo LICENSE) and OFFLINE.txt (open/serve/verify/reproduce/keyboard instructions), plus `PATH.sha256`. Refuses unverified packages. CI workflow now builds and uploads the ZIP.
- Creation command: `APP_ENV=release LOG_LEVEL=info RANDOM_SEED=1234 vitalshift-release --out-dir artifacts/release/package --zip artifacts/release/vitalshift-synthetic.zip`
- Local result (not committed, artifacts/ ignored): sha256 2d13a120a4555f4bde4d8652626cd1873563812205b237a63ef7b2baba2fe736, 37,066 bytes, 10 seeds, simulated.
- Fresh unzip to scratch: `--verify` PASS; served via stdlib HTTP on 127.0.0.1: index.html and study.json 200, lang/skip link present, all leakage checks passed, missing file 404.
- Keyboard navigation and failure states: dashboard Node tests 24/24 PASS (focus retention, arrow-key navigation, Escape, empty/invalid/non-simulated studies). Real-browser and screen-reader pass not run.
- Next gate: CI run of release-package.yml after push; owner screen-reader review.

## 2026-12-12 CI package workflow, entry points, recovery (round 3)
- Protected changes for integration review: `pyproject.toml` adds `[project.scripts]` (vitalshift, vitalshift-demo, vitalshift-release -> `run()`); new `.github/workflows/release-package.yml` (contents: read, persist-credentials false, no deploy): dashboard Node tests, wheel build, clean-venv install, release build + verify, tampered package must fail, upload artifact (14 days). Existing `verify.yml` and guard untouched.
- Release CLI returns exit 1 with a message on settings errors too.
- Dashboard refuses studies not labelled "simulated" or missing config (role=alert, aria-busy reset).
- Evidence: `./verify --fast` PASS; dashboard Node tests 24/24 PASS; wheel built and installed in a clean Windows venv; `vitalshift-release` built and verified a 2-seed package, tampered package exited 1.
- Not verified: workflow has not run on GitHub (no push); NVDA/VoiceOver pass.
- Next gate: push branch for CI review of `release-package.yml`, then owner decides static hosting.

## 2026-12-12 release package and leakage audit (round 2)
- `vitalshift.leakage.audit_leakage`: window inside clock, patient split disjoint per seed, features invariant to post-cutoff perturbation, labels recomputed from onset. Results embedded in `study.json` as `leakage`.
- `python -m vitalshift.release --out-dir DIR [--verify]`: builds index.html + study.json + manifest.json (sha256, seed, config, leakage, label "simulated") via staging dir; refuses and writes nothing on failed leakage; verify detects tampering, missing files and missing manifest (exit 1).
- Dashboard footer lists leakage checks; failed or missing audit renders role=alert.
- Evidence: `./verify --fast` PASS (104 Python tests); dashboard Node tests 22/22 PASS; default release (10 seeds, 800 patients, seed 1234) built in 22.7 s on 1 CPU thread and verified; all 4 leakage checks passed (simulated).
- Gaps: Node tests and release build not in CI (`.github/` and `verify` protected, need owner); no console script entry (pyproject protected); NVDA/VoiceOver pass unverified; no hosting.
- Next gate: owner adds release job to CI, then static hosting of the verified synthetic package.

## 2026-12-12 release-readiness slice (work/release-readiness)
- Upstream audit of rvandewater/YAIB (MIT, af9a5b3) recorded in `docs/evaluation.md`: grouped-split concept adopted independently, integration deferred (Torch/CUDA, sklearn pin).
- Added `validate_config`: positive trials/patients/horizon, distinct hours, window t + horizon inside the simulated clock; CLI and demo fail before running or writing.
- ECE and reliability counts reject empty, misaligned, non-binary, non-finite or out-of-range inputs; endpoints 0 and 1 accepted.
- Evidence: `./verify --fast` PASS (94 Python tests), dashboard Node tests 21/21 PASS, local Windows venv, single-thread CPU.
- Next gate: owner review of release scope, then CI run of this branch and static synthetic-only dashboard hosting.

## Current goal
v4 polish and video walkthrough readiness on branch `agent/v4-polish` (from `origin/main`): paired synthetic observation-schedule replay, study-state preservation across section links, forced-colors chart token mapping, shared calibration marker area scale, and `docs/video-notes.md`.

## Done (verified locally on Windows: Python 3.11.9, Node v26.13.1, Chrome via Playwright)
- Paired observation-schedule replay (`src/vitalshift/web/explorer.html`, `styles.html`, `docs/design/motion.md`):
  - Replays the active policy and sparse reference on the same synthetic severity trajectory and random draw with Play, Pause, Step, Reset, and hour slider.
  - Pauses offscreen (`IntersectionObserver`) and on hidden tabs (`visibilitychange`), disables auto-playback under `prefers-reduced-motion: reduce`, and cleans up timers/observers on redraw.
- QA defect fixes (`src/vitalshift/web/{dashboard,styles,results}.html`, `tests/dashboard.test.mjs`):
  - Preserved open matrix curve inspector and study state when following section anchor links (`#explore`, `#results`, `#foot`) and kept theme URL state synchronized.
  - Mapped SVG chart custom properties to CSS system colors (`Canvas`, `CanvasText`, `GrayText`, `Highlight`, `LinkText`) under `@media (forced-colors: active)`.
  - Unified calibration marker area scaling across `standard` (square) and `randomized` (circle) methods and across test-site panels for the selected training site.
- Walkthrough notes (`docs/video-notes.md`):
  - Documented the clean-clone demo command (`python -m vitalshift.demo --open`), 1440 px click path, 5 simulated numbers verified against `artifacts/demo/study.json` and `README.md`, and the paired counterfactual schedule highlight.
- Regenerated `artifacts/demo/{study.json,index.html}` via `.venv/Scripts/python.exe -m vitalshift.demo` (seed 1234, 10 seeds); confirmed all `README.md` numbers match `study.json` to 3 decimal places.
- Zero protected paths edited.

## Verification results
- `bash ./verify --fast`: PASS (`docs`, `hygiene`, `py-format`, `py-lint`, `py-types`, `py-tests` 76 passed).
- `node --test tests/dashboard.test.mjs`: PASS (22 passed, 0 failed).
- `scripts/guard.py docs`, `hygiene`, `diff --base origin/main`, `commits --base origin/main`: PASS.
- Playwright Chrome check at 1440 px (dark/light) and forced-colors dark/light verified replay, inspector, calibration areas, and zero console/page errors.

## Simulated results (seed 1234, 10 seeds; synthetic, not clinical)
- Paired AUROC drop removed by randomization: A +0.009 (-0.005 to 0.026), B +0.037 (0.003 to 0.072), C +0.057 (0.013 to 0.111).
- Paired ECE rise removed by randomization: A +0.008 (0.001 to 0.016), B +0.050 (0.013 to 0.113), C +0.057 (0.025 to 0.091).
- In-site standard AUROC: A 0.666, B 0.678, C 0.584 (synthetic signal remains weak; not clinical evidence).

## Not verified / unavailable
- Full screen-reader (NVDA/VoiceOver) manual pass remains unverified.
- No acceptance tests in `acceptance/` (owner-owned); spec still draft; no LightGBM/GRU baselines yet.

## Next (max 5, ordered)
1. Merge `agent/v4-polish` after green GitHub CI.
2. Owner approves `docs/spec.md` and adds acceptance tests.
3. Strengthen synthetic generator signal so policy shortcut is larger, then re-run study.
4. Add LightGBM and GRU baselines (requires dependency approval).
5. Wire dashboard Node tests into CI and host static dashboard on GitHub Pages.
