# VitalShift | What happens when the measurement schedule changes?

**Held-out AUROC fell from 0.58720 to 0.58589 with randomized training.**
In the [20-seed simulation](docs/panel-study.md), the paired change was -0.00131
(95% bootstrap interval -0.00423 to +0.00141). There was no clear gain in
discrimination on the unseen six-hour schedule. The gap narrowed mainly because
**in-site AUROC fell from 0.67462 to 0.65992**. External calibration error
improved (0.02660 to 0.02228) while in-site error worsened (0.01436 to 0.01915).

Synthetic methods demo only. Neither experiment uses clinical records or establishes clinical validity.

- **Replay the same simulated trajectory** under different schedules to see how observation frequency changes the features available at prediction time.
- **Check what a smaller gap means** against absolute scores and a repeated-sampling control in the [frozen panel protocol](docs/panel-protocol.md) and [per-seed results](docs/panel-results.json).
- **Inspect the separate ten-seed matrix** in the [offline report](#run-the-offline-report) or [local guest site](#run-the-local-guest-site). Both show the original three policies. The panel study is published separately.

[Contributor checks](#verification) · [Limitations](#honest-scope--limitations) · [Site guide](site/README.md)

![VitalShift matrix with Site B to Site C intervals open](site/docs/screenshots/matrix-desktop-dark.png)

**Walkthrough video:** [watch the two-minute demo](docs/media/walkthrough.mp4). It walks through the real app, the key code and the measured results, with music, sound effects and burned-in captions. An [SRT copy](docs/media/walkthrough.srt) and the [image credits](docs/media/walkthrough-credits.md) are alongside.

## Ten-seed matrix results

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

**Read the caveats with the headline.** Site B has the largest standard AUROC drop and a paired mitigation interval above zero. Site A's paired AUROC drop reduction interval includes zero. Site C starts with weak in-site discrimination: its negative drop means denser external sites are easier, rather than establishing robust generalization. Absolute in-site AUROC is only **0.584–0.678**.

## How this differs from prior work

[Che et al., GRU-D](https://www.nature.com/articles/s41598-018-24271-9)
use masks, elapsed time and learned decay in a recurrent model. VitalShift
uses logistic regression with last values, masks, elapsed time and counts.
That simpler model makes schedule changes easier to isolate but cannot learn
the same temporal dynamics.

[Van de Water et al., YAIB](https://arxiv.org/abs/2306.05109) provide a
multi-center ICU benchmarking framework. Here a shared simulator lets us
reobserve identical latent trajectories under different policies. It cannot
establish performance across real institutions.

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

## Run the offline report

From the repository root in PowerShell with Python 3.11+, install a fresh copy
outside the checkout. The commands use the installed console script and leave
the working directory in the temporary folder.

```powershell
$repo = $PWD.Path
$work = New-Item -ItemType Directory (Join-Path $env:TEMP ([guid]::NewGuid().ToString()))
Set-Location $work.FullName
python -m venv env
.\env\Scripts\python -m pip install $repo
$env:APP_ENV = "development"
$env:LOG_LEVEL = "info"
$env:RANDOM_SEED = "1234"
.\env\Scripts\vitalshift-demo --trials 10 --patients 800 --open
```

The export writes `artifacts/demo/index.html` and `artifacts/demo/study.json` under the temporary folder. Open B to C in the matrix. Standard AUROC is **0.546** (0.529 to 0.563).
Switch to ECE. Randomized ECE is **0.029** (0.020 to 0.036).
These are single cells. The paired reduction of **0.037** in B's AUROC drop
combines both external sites. To reproduce the separate 20-seed result,
follow the [panel replay instructions](docs/panel-study.md).

## Run the local guest site

Use Node 22.13+, npm and a running local PostgreSQL server. From the repository
root in a new PowerShell session, use a fresh disposable database. This example
assumes the local postgres role can create databases and connect on the default
port without a password. If local authentication requires a password, supply
your own local connection URL in the process environment.
Keep the same generated secret through seeding, build and start. Leave optional
provider keys unset and use a checkout without a site environment file.

```powershell
Set-Location site
npm ci
createdb -h 127.0.0.1 -U postgres vitalshift_demo
$env:DATABASE_URL = "postgres://postgres@127.0.0.1:5432/vitalshift_demo"
$env:BETTER_AUTH_URL = "http://localhost:3287"
$env:BETTER_AUTH_SECRET = node -p "require('crypto').randomBytes(32).toString('hex')"
npm run migrate
npm run seed
npm run build
npm start -- -p 3287
```

Open [localhost](http://localhost:3287), choose **Open in demo**, then
**Randomized** and **ECE**. Choose **Ask about this cell**. Submit three
spaces to see the validation error, enter a valid question, then follow **Source** to recover B to C
with the same method, metric and interval. No provider key or personal account
is needed. The site serves [precomputed runs](site/data/runs) with extra
replay masks from [grid.py](site/scripts/grid.py).

### Offline walkthrough

| Time | Try this | What to notice |
|---|---|---|
| 0–15 s | In **Explore**, compare A escalation with the C sparse reference; play or step the measurement replay | Same trajectory and draw, different observation schedules; default example has 68 versus 18 measurements |
| 15–30 s | Select **B routine dense**, then draw a randomized-training policy | Density and escalation change independently of hidden physiology |
| 30–45 s | In **Results**, switch training site to B, then A and C | Largest drop, null-effect caveat and negative-drop caveat remain visible together |
| 45–60 s | Toggle **AUROC / ECE**, open a matrix cell's **Intervals**, then **Inspect curves** | Discrimination, calibration and paired uncertainty tell different parts of the story |

| Desktop | Mobile |
|---|---|
| ![VitalShift study view: train by test site matrix and transfer findings](docs/images/dashboard-light.png) | ![VitalShift mobile layout with the cross-site matrix first](docs/images/dashboard-mobile.png) |

## Look and Motion

The homepage hero is a layered valley with a live vital-sign trace. Sampling dots travel the trace at two cadences, echoing dense and sparse observation schedules. Headline results sit in glass-like cards that reveal on scroll with a staggered entrance and count up to their real values, the hero carries a light grain texture, and matrix cells ease in when a study loads. All motion is CSS, SVG and the existing `motion` package, and it stops under `prefers-reduced-motion`.

| Homepage | Headline results |
|---|---|
| ![VitalShift homepage hero with layered hills and a vital-sign trace](docs/images/home-light.png) | ![VitalShift headline result cards above the cross-site matrix example](docs/images/home-metrics.png) |

## Verification

From the repository root with Python 3.11+, Node and Git Bash, run

```bash
python -m venv .venv
source .venv/Scripts/activate
python -m pip install -r requirements-dev.txt
./verify --fast
node --test tests/dashboard.test.mjs
./verify --full
```

On Linux use `source .venv/bin/activate`. Full verification also checks the
diff and commits against main. The Node and site checks run separately.
In the site PowerShell session above, stop the server first. With installed
Chrome and the same database, build and environment, run

```powershell
npm run format:check
npm run lint
npm run typecheck
npm test
npm run e2e -- tests/recovery.spec.ts
```

The [guest regression](site/tests/recovery.spec.ts) starts its own server.
It checks the homepage, matrix and cited interval against the ten-seed study
and exercises the local API without spending question quota.

## Honest Scope & Limitations

- **Synthetic research only.** Three matrix policies, one held-out panel schedule and simplified physiology isolate an observation-process mechanism inside the simulator. They establish no clinical validity or causal conclusion about real hospitals.
- **A deliberately small baseline.** Logistic regression and one mitigation are implemented. LightGBM, GRU with missingness masks, abstention and coverage-risk analysis remain unbuilt.
- **Uneven mitigation evidence.** Site A's paired AUROC interval includes zero; Site C's negative drop reflects weak sparse-site signal. Ten seeds and these fixtures do not justify broad robustness claims.
- **Verification has boundaries.** The spec remains a draft awaiting owner approval, owner-authored acceptance tests are absent, and automated accessibility checks do not replace assistive-technology testing.
