# VitalShift: context
## Delivery contract
- Web, synthetic research only. Open directly in the working tool. No marketing homepage.
- Release scenario: Compare observation shifts on seeded synthetic cohorts with leakage and calibration checks.
- Use this repository's own ignored .env. Keep the CPU fixture runnable without paid services.
- Verify failure handling, clean install, packaging and online CPU execution. Record commands and gaps in PROGRESS.md.
## Purpose
Medical models can learn hospital measurement practices that change across sites instead of robust physiological patterns. VitalShift serves clinical ML researchers studying observation-policy shifts, uncertainty and robustness.
## Required release
- A CPU synthetic observation-policy simulator.
- Small time-series baselines with leakage controls.
- Calibration and robustness evaluation.
- A browser-hosted demonstration using synthetic or unrestricted data only.
## Optional extensions
- Optional: real cross-hospital validation after credentialing, ethics review and environment approval.
- Optional: separate physiological and observation encoders with justified robust objectives.
- Optional: subgroup and abstention studies where the data supports them.
- Optional: a research SDK and evaluation reports.
## Out of scope
- Clinical deployment or clinical decision support.
- Uploading restricted data, metadata or artifacts to arbitrary online services.
- Clinical validity or causal separation claims from synthetic evidence alone.
- Unconditional MIMIC-IV, eICU or HiRID access.
## Stack
- Python for simulation, preprocessing and evaluation.
- Candidate: NumPy/Pandas for time series; scikit-learn for small baselines.
- JavaScript/TypeScript for the browser research dashboard.
- Optional technologies: PyTorch for neural encoders; LightGBM for boosted-tree comparisons.
- Optional technology: YAIB for approved real-data benchmark work.
## Engineering constraints
- Develop, install, test, benchmark, package and demonstrate the required core online on CPUs.
- Start with the unverified planning envelope of 2 vCPUs, 4 GB RAM and 10 GB storage.
- Use GitHub Actions for builds, tests, benchmark smoke tests and release packaging.
- Seed simulation and splits; define observation windows and prediction endpoints to prevent leakage.
- Keep credentialed data only in explicitly authorized environments.
- Require no mandatory spend; retain synthetic fixtures when real-data access is blocked.
## Evidence rules
- Label synthetic physiology, observation policies and cohorts explicitly.
- Distinguish synthetic policy-shift robustness from measured cross-hospital generalization.
- Report calibration, predictive quality, uncertainty and subgroup limits with repeated-trial uncertainty.
- Separate estimated resources and appendix targets from measurements.
- Existing implementation. Verify from a clean install before any release claim.
## Key risks
- Real data requires credentialing, DUA, ethics review and an approved execution environment.
- Synthetic assumptions may not capture real clinical observation policies.
## Open questions for the owner
- What research supervision and approved data access, if any, are available?
- Which prediction task and synthetic observation policies should define the first study?
- Which online environment and fallback support the unrestricted CPU release?

## Release status (2026-12-12)
Synthetic-only dashboard and byte-reproducible release package (`artifacts/release/vitalshift-synthetic.zip`) verified locally with leakage audit, real-browser keyboard/a11y/contrast checks (0 failures), and safety tests; see `docs/evaluation.md` and `PROGRESS.md`.
Protected changes on `work/release-readiness` (pending integration review): `pyproject.toml` (`[project.scripts]`) and `.github/workflows/release-package.yml` (adds reproducible ZIP and unpacked verification smoke).
