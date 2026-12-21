# Frozen synthetic panel experiment (issue 16)

Freeze before scoring. No tuning or selection. Use all 20 integer seeds
81601 through 81620 inclusive, with independent spawned streams for physiology,
partition, training schedules, in-site sampling and panel phase. Within each
seed randomly partition 1,600 default 48-step simulated patients once into
800 training, 400 in-site and 400 external patients. Preserve global IDs.
Predict at hours 12, 24 and 36 among patients event-free through that hour.
Use only observations through that hour inclusive. Label onset in (t, t+6].
Pool eligible windows within seed. Patients contribute up to three windows.

Standard uses one escalation view. Randomized uses four sample_policy draws
(independent Bernoulli measurements given latent state, rates 0.03 to 0.60,
strength 0 to 3). Repeat uses four independent escalation views to control
for row count and repeated sampling. Same training patients and labels.
Use existing window features, training-only standardization and default
logistic regression for all. Share evaluation matrices across methods.
In-site uses escalation. External uses a synchronized panel of all three
signals every six hours with uniform patient phase 0 through 5, independent
of physiology. This periodic joint mask is excluded from all fitting.

Primary is mean within-seed external AUROC (randomized minus standard).
Secondary report each method's absolute AUROC and ten equal-width bin ECE,
in-site and external changes, and changes in signed gap (in-site minus
external for AUROC, reverse for ECE), including repeat versus standard.
Lower ECE is better. Use two-sided 95% percentile intervals of 1,000
bootstrap means over whole paired seeds, RNG seed 81600 reset per contrast.
No multiplicity adjustment. Record undefined single-class AUROC as null,
exclude only incomplete pairs by estimand and report denominators.
Record eligible and positive counts and process CPU time for the run.
No clinical data or clinical inference.
