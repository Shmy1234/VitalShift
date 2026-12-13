import json
import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from vitalshift.policy import ObservationPolicy, measurement_probability

runs = Path(__file__).resolve().parents[1] / "data" / "runs"
runs.mkdir(parents=True, exist_ok=True)
os.environ.update(APP_ENV="development", RANDOM_SEED="1234", LOG_LEVEL="info")
for size in (800, 400, 1200):
    with TemporaryDirectory() as tmp:
        subprocess.run(
            [sys.executable, "-m", "vitalshift.demo", "--patients", str(size),
             "--trials", "10", "--out-dir", tmp],
            check=True,
        )
        study = json.loads((Path(tmp) / "study.json").read_text(encoding="utf8"))
    explorer = study["explorer"]
    rng = np.random.default_rng(study["seeds"][0])
    for patient in explorer["patients"]:
        latent = np.array([patient["latent"]])
        draws = rng.random((*latent.shape, 3))
        patient["masks"] = {
            name: (draws < measurement_probability(latent, ObservationPolicy(**policy)))[0].tolist()
            for name, policy in explorer["sites"].items()
        }
    (runs / f"{size}.json").write_text(
        json.dumps(study, separators=(",", ":"), allow_nan=False) + "\n", encoding="utf8"
    )
