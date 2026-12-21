# VitalShift | Same physiology. Different observations.

Start with the [VitalShift site](site/README.md) for the guest demo, saved studies, synthetic matrix, trajectories and cited interval explanations. The original offline report remains a reproducible Python export.

**Does an early-warning model learn patient risk, or a hospital's measurement habits?**
VitalShift makes observation-policy shift visible: a seeded synthetic study, paired mitigation estimates, and an interactive research lab in one reproducible pipeline.

`Python 3.11+` · `NumPy` · `scikit-learn` · `Next.js 16 / TypeScript / Postgres` · `141 Python + 21 Node tests`

![VitalShift cross-site matrix with Site B to Site C intervals open beside the transfer findings](site/docs/screenshots/matrix-desktop-dark.png)

## In short

VitalShift uses simulated patients to study how measurement schedules affect prediction. The original ten-seed study below compares three simulated sites.

In a [separate 20-seed experiment](docs/panel-study.md), the model faced a new schedule that measured all signals together every six hours. Randomizing training schedules narrowed the AUROC gap mainly because in-site AUROC fell by 0.01470. Held-out AUROC changed by -0.00131 (95% interval -0.00423 to +0.00141). Calibration improved externally and worsened in-site. Neither study used patient records.

**Walkthrough video:** [watch the two-minute demo](docs/media/walkthrough.mp4). It walks through the real app, the key code and the measured results, with music, sound effects and burned-in captions. An [SRT copy](docs/media/walkthrough.srt) and the [image credits](docs/media/walkthrough-credits.md) are alongside.

## Headline Performance & Verification Metrics

**All model results are `simulated`: synthetic patients, research use only, no clinical evidence.** The default study uses seeds **1234–1243**, 800 patients at each training site (patient-level train/holdout split), 400 patients per external test site, and logistic regression. Values below are means with bootstrap **95% confidence intervals**, rounded to three decimals.

AUROC drop = in-site AUROC minus mean external-site AUROC. Positive means worse transfer. Mitigation effects are **paired per seed**, computed before rounding.

| Training policy | Standard AUROC drop (`simulated`) | Randomized AUROC drop (`simulated`) | AUROC drop removed (`simulated`, paired 95% CI) |
|---|---|---|---|
| A · escalation | +0.051 (0.021 to 0.080) | +0.042 (0.010 to 0.074) | +0.009 (-0.005 to 0.026) |
| **B · routine dense** | **+0.096 (0.057 to 0.141)** | **+0.058 (0.037 to 0.077)** | **+0.037 (0.003 to 0.072)** |
| C · routine sparse | -0.014 (-0.069 to 0.033) | -0.071 (-0.102 to -0.040) | +0.057 (0.013 to 0.111) |

| Training policy | ECE rise removed (`simulated`, paired 95% CI) | In-site standard AUROC (`simulated`) |
|---|---|---|
| A · escalation | +0.008 (0.001 to 0.016) | 0.666 |
| B · routine dense | +0.050 (0.013 to 0.113) | 0.678 |
| C · routine sparse | +0.057 (0.025 to 0.091) | 0.584 |

ECE is expected calibration error; its rise is mean external ECE minus in-site ECE. A positive paired reduction means randomization reduced that rise.

**Read the caveats with the headline.** Site B has the largest standard AUROC drop and a paired mitigation interval above zero. Site A's AUROC interval includes zero. Site C starts with weak in-site discrimination: its negative drop means denser external sites are easier, rather than establishing robust generalization. Absolute in-site AUROC is only **0.584–0.678**.

| Verification / runtime evidence | Provenance | Reproduction / evidence |
|---|---|---|
| 141 Python tests passing; formatting, lint and types passing | `measured` locally | `bash ./verify --fast` |
| 21 dashboard tests passing | `measured` locally | `node --test tests/dashboard.test.mjs` |
| Full default study around 6 seconds on a laptop | `measured` historical observation; hardware-dependent | `Measure-Command { .venv/Scripts/python -m vitalshift.demo --trials 10 --patients 800 }` after setup below |
| 0 axe-core violations; 0 horizontal overflow at 1440px desktop and 375px mobile, both themes of the previous design | `measured` prior browser QA; automated checks do not establish full accessibility | Prior dashboard QA; regenerate with the demo command below, then repeat axe-core, keyboard and overflow checks at both viewport sizes |

Reproduce the original matrix with the **exact seeded command sequence** in the demo section. The complete cross-site matrix, ROC and reliability curves, and intervals are written to `artifacts/demo/study.json`; aggregation lives in [study.py](src/vitalshift/study.py). Runtime and browser QA history are documented in [walkthrough notes](docs/video-notes.md) and [PROGRESS.md](PROGRESS.md).

## Key Engineering & Research Highlights

- **Separate physiology from the observation process.** Hidden severity, three physiological signals and deterioration onset are generated independently of site policy. Base sampling rates and severity-dependent escalation then determine what a model can observe.
- **Make the intervention inspectable.** Policy-randomized training re-observes the same training patients under four sampled policies. The explorer compares schedules on the same trajectory and random variates, so the mechanism is visible hour by hour.
- **Prevent patient and temporal leakage.** Patient-level splits keep identities apart. Last value, measured flag, time since measurement and measurement count use observations only up to each prediction time; the target is onset within the next six hours.
- **Evaluate transfer and uncertainty together.** Every training site is tested against every test site for both methods over ten seeds. Paired effects, bootstrap intervals, ROC curves and calibration bins preserve the uncertainty behind the headline.
- **Connect research code to a usable artifact.** A single command emits labelled JSON and a self-contained dashboard in one fixed clinical palette, shareable hash state, matrix curve inspection, keyboard controls, mobile cards and reduced-motion-aware replay.

## System Architecture

```mermaid
flowchart LR
    P[Seeded latent physiology] --> O[Observation values and masks]
    S[Named and randomized policies] --> O
    O --> F[Time-safe features and patient splits]
    F --> M[Standard and randomized logistic regression]
    M --> E[Per-seed cross-site evaluation]
    E --> A[Paired effects, curves and bootstrap intervals]
    A --> J[Labelled study JSON]
    J --> D[Self-contained interactive dashboard]
```

| Layer | Modules under `src/vitalshift/` | Responsibility |
|---|---|---|
| Synthetic world | `physiology.py`, `policy.py`, `sites.py` | Latent trajectories, observation masks, named policies and policy sampling |
| Learning boundary | `features.py`, `splits.py`, `models.py` | Time-safe features, patient splits and a small predictor interface |
| Research evaluation | `experiment.py`, `metrics.py`, `curves.py`, `study.py` | Seeded trials, AUROC/ECE, paired shift effects and cross-site aggregation |
| Artifact delivery | `report.py`, `demo.py`, `web/` | Provenance-labelled JSON and static dashboard rendering |
| Entry points | `settings.py`, `cli.py` | Typed environment validation and a smaller single-training-site experiment |

Randomness flows through seeded NumPy generators; core modules do not read the clock. See the [architecture](docs/architecture.md) and [draft specification](docs/spec.md) for boundaries and study definitions.

## 60-Second Interactive Demo

From the repository root in **PowerShell**, with Python 3.11+:

```powershell
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements-dev.txt
$env:PYTHONPATH = "src"
$env:APP_ENV = "development"
$env:LOG_LEVEL = "info"
$env:RANDOM_SEED = "1234"
.venv/Scripts/python -m vitalshift.demo --trials 10 --patients 800 --open
```

This generates `artifacts/demo/study.json` and `artifacts/demo/index.html`, then opens the dashboard. The HTML runs offline after generation.

| Time | Try this | What to notice |
|---|---|---|
| 0–15 s | In **Explore**, compare A escalation with the C sparse reference; play or step the measurement replay | Same trajectory and draw, different observation schedules; default example has 68 versus 18 measurements |
| 15–30 s | Select **B routine dense**, then draw a randomized-training policy | Density and escalation change independently of hidden physiology |
| 30–45 s | In **Results**, switch training site to B, then A and C | Largest drop, null-effect caveat and negative-drop caveat remain visible together |
| 45–60 s | Toggle **AUROC / ECE**, open a matrix cell's **Intervals**, then **Inspect curves** | Discrimination, calibration and paired uncertainty tell different parts of the story |

| Desktop | Mobile |
|---|---|
| ![VitalShift study view: train by test site matrix and transfer findings](docs/images/dashboard-light.png) | ![VitalShift mobile layout with the cross-site matrix first](docs/images/dashboard-mobile.png) |

For a longer presentation, use the [video walkthrough](docs/video-notes.md). For a smaller experiment, run `.venv/Scripts/python -m vitalshift.cli --out results.json` with the same environment.

## Look and Motion

The homepage hero is a layered valley with a live vital-sign trace. Sampling dots travel the trace at two cadences, echoing dense and sparse observation schedules. Headline results sit in glass-like cards that reveal on scroll with a staggered entrance and count up to their real values, the hero carries a light grain texture, and matrix cells ease in when a study loads. All motion is CSS, SVG and the existing `motion` package, and it stops under `prefers-reduced-motion`.

| Homepage | Headline results |
|---|---|
| ![VitalShift homepage hero with layered hills and a vital-sign trace](docs/images/home-light.png) | ![VitalShift headline result cards above the cross-site matrix example](docs/images/home-metrics.png) |

## Verification

After installing the development requirements, run from the repository root (the first command uses Bash):

```sh
bash ./verify --fast
node --test tests/dashboard.test.mjs
```

Standalone documentation checks in PowerShell:

```powershell
.venv/Scripts/python scripts/guard.py docs
.venv/Scripts/python scripts/guard.py hygiene
```

The fast verifier checks documentation, repository hygiene, Ruff formatting/lint, strict mypy and Python tests. Run the Node suite explicitly: it is separate from the Python verification path. Browser QA recorded in [PROGRESS.md](PROGRESS.md) covers replay, navigation state, curve inspection and forced-colors behavior; full manual screen-reader verification remains outstanding.

## Honest Scope & Limitations

- **Synthetic research only.** Three hand-picked policies and simplified physiology isolate an observation-process mechanism inside the simulator. They establish no clinical validity or causal conclusion about real hospitals.
- **A deliberately small baseline.** Logistic regression and one mitigation are implemented. LightGBM, GRU with missingness masks, abstention and coverage-risk analysis remain unbuilt.
- **Uneven mitigation evidence.** Site A's AUROC benefit is inconclusive; Site C's negative drop reflects weak sparse-site signal. Ten seeds and these fixtures do not justify broad robustness claims.
- **Verification has boundaries.** The spec remains a draft awaiting owner approval, owner-authored acceptance tests are absent, and automated accessibility checks do not replace assistive-technology testing.
