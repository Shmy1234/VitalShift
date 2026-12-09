Status: draft, pending owner approval

# VitalShift v0.1 base: spec

All results in this spec are simulated. Nothing here is clinical evidence or a measured cross-hospital result.

## Problem
Clinical ML researchers cannot tell whether an early-warning model learned physiology or the measurement habits of the hospital that produced its training data. When habits change at a new site, performance and calibration degrade for reasons unrelated to the patient.

## Users and workflow
A researcher runs one command with a seed. VitalShift generates synthetic patients whose hidden physiology is identical across sites, observes them through different per-site observation policies, trains an early-warning model at one site, and evaluates it at held-out patients of that site and at every other site. It repeats this for a standard model and a policy-randomized model, over several seeds, and writes a labelled results file.

## Scope
- Required core (this base): synthetic generator, per-site observation policies, leakage-safe features, patient-level splits, logistic regression baseline, policy-randomized training, AUROC, ECE and cross-site degradation with confidence intervals over seeds, JSON results, command line entry point.
- First release: LightGBM and a small GRU with missingness masks, browser dashboard, benchmark smoke test, release packaging.
- Later: optional extensions listed in `docs/context.md`.

## Non-goals
- Clinical deployment, clinical validity, causal separation claims from synthetic evidence.
- Real or restricted data of any kind.

## Functional requirements
1. The generator produces, per patient, a hidden latent severity trajectory over a fixed number of hourly steps, three physiological signals derived from it, and at most one deterioration onset time.
2. A site is defined only by its observation policy: a base measurement rate per signal and an informativeness strength that raises the rate when latent severity is high. Physiology generation does not depend on the site.
3. Observing a cohort under a policy yields values with a mask; unmeasured entries carry no value.
4. For each prediction time, features use only observations at or before that time: last observed value, measured flag, hours since last measurement, and measurement count, per signal.
5. The label for a prediction time is deterioration onset within the next 6 hours. Patients already deteriorated at the prediction time are excluded from that time.
6. Splits are by patient: no patient appears in two splits.
7. Same seed and configuration give identical datasets, splits, features and metrics.
8. Standard training fits on the training site. Policy-randomized training fits on the same training patients observed under several randomly drawn policies.
9. Evaluation reports AUROC and ECE at the held-out patients of the training site and at each other site, and the degradation (in-site minus other-site AUROC, other-site minus in-site ECE).
10. An experiment repeats over at least 10 seeds and reports mean and a bootstrap 95 percent confidence interval for each metric and method.
11. Results are written as JSON, with every number labelled `simulated`.

## Nonfunctional requirements
CPU only, within 2 vCPU, 4 GB RAM, 10 GB disk. The default experiment completes in minutes on that envelope (to be measured, not yet measured). Time and randomness are injected; configuration comes only from the environment variables in `.env.example`.

## Success criteria
Each is to become an acceptance test owned by the human in `acceptance/` (not created by this base; names are proposals):
- `test_same_seed_same_results` for requirement 7.
- `test_no_patient_in_two_splits` for requirement 6.
- `test_features_ignore_future_observations` for requirements 4 and 5.
- `test_results_file_labels_simulated` for requirement 11.
- `test_experiment_reports_ten_seeds_with_intervals` for requirements 9 and 10.
Interim equivalents live in `tests/`.

## Research hypothesis and evaluation protocol
Hypothesis: observation-policy randomization during training reduces cross-site AUROC and calibration degradation compared with standard training.
Baselines: logistic regression standard training (this base); LightGBM and GRU later.
Metrics: AUROC, ECE (equal width bins), cross-site degradation. At least 10 seeds, bootstrap confidence intervals. The base does not claim the hypothesis holds; it reports what the simulation shows.

## Testing decisions
Seams: the experiment entry point (end to end, small configuration), the feature builder (leakage), the splitter, the generator and policy (determinism, rates). Good tests use public functions and seeded generators.

## Open questions
- Which synthetic site policies and prediction task define the first study beyond the three placeholder sites in this base?
- Which online environment hosts the dashboard.
- Acceptance tests and approval of this spec by the owner.
