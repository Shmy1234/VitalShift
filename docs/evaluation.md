# Synthetic evaluation contract

## Upstream audit, 2026-12-12

Cached rvandewater/YAIB metadata records MIT, active (unarchived, pushed
2026-11-08), commit af9a5b3e135ae11e74cea37940c5c7247e0dfd83.
Reviewed [split_process_data.py](https://github.com/rvandewater/YAIB/blob/af9a5b3e135ae11e74cea37940c5c7247e0dfd83/icu_benchmarks/data/split_process_data.py).
preprocess_data requires group, sequence and label keys. check_sanitize_data
deduplicates group and time rows. make_train_val_pandas groups outcomes by ID.
Adopt the group boundary concept independently. Reject repeated prediction
hours so rows cannot silently receive extra weight. Benchmark grouped splits
against YAIB only if approved external cohorts become available.
Its [manifest](https://github.com/rvandewater/YAIB/blob/af9a5b3e135ae11e74cea37940c5c7247e0dfd83/pyproject.toml)
includes pandas, Polars, scikit-learn 1.5.2 and Torch 2.6 with a CUDA wheel
index. Defer integration to avoid a conflicting sklearn pin and heavy installs.
Grouping is CPU feasible by inspection. No upstream compute measured or code copied.

## Architecture and tests

Split synthetic patient IDs before expanding windows or sampling policies.
Experiment configuration must leave complete follow-up through t + horizon
within the simulated clock. Feature extraction can receive shorter observation
histories with independently supplied outcomes. Reject invalid cutoffs before
slicing. Use observations through t and label onset in (t, t + horizon].
Exclude prior and current events. Keep evaluation sites independent.

Require aligned nonempty binary labels and finite probabilities in [0, 1]
at one shared binning boundary for ECE and dashboard reliability counts.
Keep raw ROC ranking scores unrestricted. Test last valid and first invalid
hours, future perturbation, malformed arrays, exact endpoints and reconstruction
of ECE from counts. Run seeded study and dashboard tests on CPU. Results
describe simulations only.

## Release package

`python -m vitalshift.release` audits leakage before simulating, stages
outputs, then writes a manifest of SHA-256 digests. `--verify` recomputes
digests and rejects tampered, missing or leakage-failed packages. Everything
in the package is simulated.

`--zip PATH` produces a byte-reproducible offline archive with LICENSE,
OFFLINE.txt and a sibling SHA-256 file, only from a verified package.

Output safety: builds never delete unknown content. Existing outputs are
replaced only when they are prior simulated releases (or prior VitalShift
archives), never through links, via unique staging with restore on failure.
