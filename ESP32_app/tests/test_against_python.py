"""Compile the C++ core on the PC and compare it with the Python package (needs g++)."""
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

APP = Path(__file__).resolve().parents[1]
ROOT = APP.parent
sys.path.insert(0, str(ROOT / "flet_app" / "src"))
from concrete_strength import config, predict            # noqa: E402

config.MODEL_DIR, config.SCALER_DIR = ROOT / "model", ROOT / "scaler"
exe = Path(tempfile.mkdtemp()) / "host_test"
subprocess.run(["g++", "-O2", "-std=c++17", f"-I{APP / 'include'}", str(APP / "src/core.cpp"),
                str(APP / "tests/host_main.cpp"), "-o", str(exe)], check=True)


def run(text):
    out = subprocess.run([str(exe)], input=text, capture_output=True, text=True, check=True)
    return np.array([line.split() for line in out.stdout.splitlines()], float)


ref = pd.read_csv(ROOT / "flet_app/src/concrete_strength/reference_mixes.csv")
rows = ref[config.FEATURES]
cpp = run("".join("p " + " ".join(map(str, r)) + "\n" for r in rows.to_numpy()))[:, 0]
gap = np.abs(cpp - predict(rows)).max()
print(f"Prediction: {len(rows)} mixes, max difference {gap:.6f} MPa")
assert gap < 0.01

for age, target, cement in [(28, 40, -1), (28, 30, 300), (7, 25, -1), (90, 60, -1)]:
    mixes = run(f"d {age} {target} 1 {cement}\n")
    if not len(mixes):
        print(f"Design {age} d, {target} MPa: no mix found")
        continue
    df = pd.DataFrame(mixes[:, :7], columns=config.DOSAGES).assign(age=age)
    check = predict(df)
    print(f"Design {age} d, {target} MPa: {len(mixes)} mixes, Python gives "
          + ", ".join(f"{v:.2f}" for v in check))
    assert np.abs(check - mixes[:, 7]).max() < 0.01
print("OK")
