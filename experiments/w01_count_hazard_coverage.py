"""Coverage note for the W01 count-clock test: can S782M or S28V test W01?

Counts W01-eligible codas (closing.py opening screen, all gaps positive),
triggers and misses. Requires pandas and openpyxl or the built-in xlsx reader
pandas uses.

python3 -I experiments/w01_count_hazard_coverage.py mediterranean.csv rsos211737_si_002.xlsx
"""
import hashlib
import sys
from pathlib import Path
from runpy import run_path

import pandas as pd

SHA = ["67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
       "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8"]
opening = run_path(str(Path(__file__).resolve().with_name("closing.py")))["opening"]

for path, want in zip(sys.argv[1:3], SHA):
    if hashlib.sha256(open(path, "rb").read()).hexdigest() != want:
        sys.exit(f"checksum mismatch: {path}")
m = pd.read_csv(sys.argv[1])
f = pd.read_excel(sys.argv[2], sheet_name="FULL")
for name, df, ncol in (("S782M", m, "nclicks"), ("S28V", f, "NumClicks")):
    elig = trig = miss = 0
    for _, r in df.iterrows():
        n = int(r[ncol])
        if n < 9:
            continue
        g = [float(r[f"ICI{i}"]) for i in range(1, n)]
        if min(g) <= 0 or opening(g) is None:
            continue
        elig += 1
        k = next((i + 1 for i in range(7, len(g)) if g[i] >= .1), None)
        if k is not None:
            trig += 1
            miss += len(g) - k > 2
    print(f"{name}: {len(df)} rows, max {int(df[ncol].max())} clicks, "
          f"{elig} W01-eligible, {trig} triggered, {miss} misses")
