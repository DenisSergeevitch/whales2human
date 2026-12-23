"""Rerun the blind programs and look for every submitted number in their output.

Usage: python -I experiments/plan-only/verify.py DATA
Run from the repository root with numpy, scipy, pandas, openpyxl, h5py and rdata.
"""
import csv
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
FAILED = False

with open(HERE / "blind.csv", encoding="utf-8", newline="") as handle:
    submitted = [r for r in csv.DictReader(handle) if r["quantity"] != "verdict"]

for rank in dict.fromkeys(r["rank"] for r in submitted):
    program = HERE / "blind" / f"{int(rank):02d}.py"
    with tempfile.TemporaryDirectory() as folder:
        (Path(folder) / "experiments").symlink_to(ROOT / "experiments")
        run = subprocess.run([sys.executable, "-I", program, Path(sys.argv[1]).resolve()],
                             cwd=folder, capture_output=True, text=True)
        printed = run.stdout + "".join(p.read_text() for p in Path(folder).glob("*.json"))
    found = [float(x) for x in re.findall(r"-?\d*\.?\d+(?:e-?\d+)?", printed)]
    missing = []
    for row in submitted:
        if row["rank"] != rank:
            continue
        for text in row["blind"].split():
            unit = 10.0 ** -len(text.partition(".")[2]) if "." in text else 0
            scale = 100 if "percent" in row["quantity"] else 1
            if not any(abs(x * scale - float(text)) <= 0.51 * unit for x in found):
                missing.append(f"{row['quantity']} {text}")
    FAILED |= bool(missing or run.returncode)
    print(f"{rank:>2}  exit {run.returncode}  {'all found' if not missing else missing}")
sys.exit(FAILED)
