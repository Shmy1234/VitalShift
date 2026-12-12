# VitalShift video walkthrough notes

## Demo command (from a clean clone)

PowerShell:

```powershell
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements-dev.txt
$env:PYTHONPATH = "src"; $env:APP_ENV = "development"; $env:LOG_LEVEL = "info"; $env:RANDOM_SEED = "1234"
.venv/Scripts/python -m vitalshift.demo --open
```

Runs the full 10-seed synthetic study (seed 1234, 800 training-site patients, 400 patients per other site), writes `artifacts/demo/study.json` and the self-contained `artifacts/demo/index.html`, and opens the dashboard in the browser (measured around 6 s on a laptop).

## Walkthrough click path (1440 px)

1. **Problem and framing (hero)**: Show the headline ("Same physiology. Different observations.") and the `Simulated` / research-only label. Point out that real multi-hospital datasets entangle patient physiology with hospital measurement habits.
2. **Observation-policy explorer (`#explore`)**:
   - Start on `A escalation` paired against `Site C: routine sparse (ref)` on the same hidden severity trajectory and random draw (68 vs 18 measurements on the default draw).
   - Click `Play` on the Measurement replay bar to watch marks accumulate hour by hour across both tracks through the simulated onset at 20h, then click `Step` or drag `Replay hour` to compare a single hour.
   - Click `B routine dense` to show how much denser routine sampling is on the exact same trajectory, then click `Draw a randomized-training policy` to preview the mitigation distribution.
3. **Cross-site transfer results (`#results`)**:
   - On `Site A: escalation`, read the four rows under `Transfer findings` beside the matrix (standard AUROC drop, policy-randomized AUROC drop, paired AUROC drop removed, paired ECE rise removed).
   - Switch `Training site` to `Site B: routine dense` to show the largest cross-site AUROC loss and where policy randomization helps with a confidence interval above zero.
   - Switch to `Site C: routine sparse` and point out the caveat directly below the findings: in-site AUROC is lowest (`0.584`), so its standard drop is negative because denser sites are easier.
4. **Matrix and curve inspector (`#matrix`)**:
   - Switch `Metric` between `AUROC` and `ECE`.
   - Open `Intervals` on the `B routine dense` to `C routine sparse` cell, then click `Inspect curves` to open the side-by-side ROC and calibration plots with the paired mitigation interval.
   - Scroll to `Shift summary for every training site` to compare all three training sites on one axis, then close at `Methods and study data` (`#foot`) with the synthetic-data caveat.

## Numbers to say on camera (all simulated)

Every number below is **simulated** on synthetic patients (research use only, not clinical evidence). Source: `python -m vitalshift.demo` (`src/vitalshift/study.py`, `artifacts/demo/study.json`, seeds 1234 to 1243, 800 training-site patients, 400 per external test site, logistic regression, bootstrap 95% intervals):

1. **Worst cross-site AUROC drop (Site B, routine dense, standard training)**: `+0.096` (95% CI `0.057` to `0.141`, simulated). Training at a dense-measurement site and testing elsewhere loses the most discrimination.
2. **AUROC drop removed by policy randomization at Site B**: `+0.037` paired per seed (95% CI `0.003` to `0.072`, simulated), reducing the drop from `+0.096` to `+0.058` (`0.037` to `0.077`).
3. **Calibration error (ECE rise) removed by policy randomization**: `+0.050` at Site B (`0.013` to `0.113`), `+0.057` at Site C (`0.025` to `0.091`), and `+0.008` at Site A (`0.001` to `0.016`), all paired per seed and simulated.
4. **Honest negative/null caveats**: At Site A (escalation), paired AUROC drop removed is `+0.009` (`-0.005` to `0.026`, interval includes zero). Across all three sites, in-site standard AUROC is weak (`0.584` to `0.678`), and Site C's standard AUROC drop is `-0.014` (`-0.069` to `0.033`) because sparse training data loses signal rather than learning a dense shortcut.
5. **Verification footprint**: `76` Python tests (`bash ./verify --fast`) and `21` Node dashboard tests (`node --test tests/dashboard.test.mjs`) pass locally.

## One design idea worth highlighting

**Decoupling physiology from observation policy with paired counterfactual schedules.** Because the simulator holds the latent severity trajectory fixed and swaps only the measurement policy (base rates and severity-dependent escalation), the same training patients can be re-observed under random policies during training (`policy-randomized training`) and compared hour-for-hour on the exact same trajectory and random variates in the explorer replay. That turns a subtle confounding failure mode into something you can both see on one patient timeline and measure with paired per-seed intervals across sites.
