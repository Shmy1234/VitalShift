# VitalShift

Research on medical time-series models that stay reliable when hospitals change how often and why they take measurements. Research use only; not a clinical decision system.

## Problem

Medical ML models can learn patterns produced by hospital workflows instead of physiology. Measurement frequency, for example, may track illness severity differently from one hospital to the next, so a model that performs well at one hospital can become unreliable when monitoring practices, populations or measurement patterns change.

## Target Audience

Clinical ML researchers, health-AI companies, hospital research groups and medical data scientists.

## Proposed Solution

Explicitly model observation-policy effects, meaning when and why values are measured, separately from the physiological signal. Then evaluate robustness, calibration and abstention under controlled shifts in measurement policy.

## Core Technical Contribution

A synthetic observation-policy simulator with latent physiology and controllable measurement policies, combined with leakage-controlled evaluation of baselines and robustness-oriented models, including calibration and coverage-risk analysis.

## Planned Technology

- **Required core:** Python, NumPy, Pandas or Polars, scikit-learn, LightGBM, PyTorch (small, CPU-friendly models).
- **Demo:** a browser-hosted demo that uses synthetic or unrestricted data only.

Real cross-hospital validation (e.g. MIMIC-IV, eICU, HiRID) depends on credentialing, data-use agreements, ethics review and an explicitly approved execution environment. No restricted data will be uploaded to arbitrary cloud services or to this repository.

## Research Direction

Can models that separate physiological signal from observation policy generalize better under shifting measurement policies, without giving up in-domain performance or calibration? Planned baselines are logistic regression, gradient-boosted trees, GRU-D, LSTMs, mask-aware transformers, and measurement-only and values-only models. No causal or clinical claims will be made from synthetic evidence alone.

## Development Status

**Planning.** No implementation exists yet. Real-data work is blocked until data access and supervision are confirmed.

## Roadmap

1. Observation-policy simulator and leakage-controlled evaluation protocol.
2. Baseline reproduction on synthetic data.
3. Robustness-oriented models with calibration and abstention evaluation.
4. Research demo on synthetic or unrestricted data.
5. Conditional: real-data validation once access is approved.
6. Paper.

## Portfolio

[sahilregonda.com/vitalshift](https://sahilregonda.com/vitalshift) (planned; this page does not exist yet).
