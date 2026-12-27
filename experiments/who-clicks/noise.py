"""noise.py CLICKS_DIR FILES.txt OUT.csv: how loud was the sea? For each minute and hydrophone the median of the noise that rule 2 notes with every click, dB"""
import sys
from pathlib import Path

import numpy as np
from voices import NAMES, when

with open(sys.argv[3], "w") as out:
    print("time", *NAMES, sep=",", file=out)
    for name in Path(sys.argv[2]).read_text().split():
        with np.load(Path(sys.argv[1]) / f"{name[:20]}.npz") as z:
            minute, level = [z[f"t{c}"] // 60 for c in range(7)], [z[f"a{c}"][:, 1] for c in range(7)]
        for m in range(10):
            x = [level[c][minute[c] == m] for c in range(7)]
            print(f"{when(name) + 60 * m + 30:.0f}", *(f"{np.median(k):.1f}" if len(k) else "nan" for k in x), sep=",", file=out)
