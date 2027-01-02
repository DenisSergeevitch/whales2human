"""sums.py CLICKS_DIR SHA256SUMS.txt FILES.txt OUT.sha256: were the sounds the published ones, and ten minutes long? Writes the sums clicks.py took of the bytes it read"""
import sys
from pathlib import Path

import numpy as np

want = {line.split()[-1].split("/")[-1]: line.split()[0] for line in open(sys.argv[2]) if "BottomHydrophones/flac/" in line}
names, bad, seen = Path(sys.argv[3]).read_text().split(), [], []
for n in names:
    p = Path(sys.argv[1]) / (n[:-5] + ".npz")
    if not p.exists():
        bad.append((n, "missing"))
        continue
    with np.load(p) as z:
        seen.append(f"{z['sha256']}  {n}")
        if str(z["sha256"]) != want[n]:
            bad.append((n, "differs"))
        elif abs(float(z["seconds"]) - 600) > .1:
            bad.append((n, float(z["seconds"])))
Path(sys.argv[4]).write_text("\n".join(seen) + "\n")
print(len(names), "files,", len(names) - len(bad), "as published and 600 s long;", bad[:20])
