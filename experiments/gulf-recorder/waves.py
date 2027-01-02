"""The mended test of echo and waves, with the weather of the right place for the third S1. Needs numpy and scipy.

    python3 experiments/gulf-recorder/waves.py

It puts the 14 rows of weather.csv in place of the old ones and runs compare.py as it is. No file is changed."""
import csv
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
OLD, MENDED = HERE.parent / "echo-and-waves", HERE.parent / "gulf-mended" / "echo-and-waves"
new = {r["call"]: r for r in csv.DictReader(open(HERE / "weather.csv"))}
rows = [new.pop(r["call"], r) for r in csv.DictReader(open(OLD / "weather.csv"))]
assert not new, "a call of weather.csv is not in the old table"
with tempfile.TemporaryDirectory() as folder:
    weather = Path(folder) / "weather.csv"
    with open(weather, "w", newline="") as f:
        out = csv.DictWriter(f, rows[0].keys())
        out.writeheader()
        out.writerows(rows)
    sys.exit(subprocess.run([sys.executable, OLD / "compare.py", MENDED / "waves.csv", MENDED / "noise.csv", weather]).returncode)
