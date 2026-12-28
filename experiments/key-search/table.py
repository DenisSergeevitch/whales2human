"""Write every score behind result.txt, or recount the decisions from that table.

python -I table.py write ROOT > scores.tsv   needs the pressure and voltage cuts
python -I table.py recount                   needs only scores.tsv
"""

import csv
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STARTS = (78, 79, 80, 81)
BUOYS = "ABCD"
TIMING = ("aligned", "shifted")


def write(root):
    import numpy as np

    sys.path.insert(0, str(HERE))
    import search as s

    s.c.catalog(root)
    s.c.require(
        s.manifest(root / "seven27") == (HERE / "seven27.sha256").read_text(),
        "pressure digests",
    )
    lib = s.c.bank(s.c.waves(root, 7))
    print("start", "buoy", "timing", *range(180), sep="\t")
    for j, b in s.views():
        (dist,) = np.fromfile(root / "seven27" / f"{j}{b}.f64", dtype="<f8")
        delay = round(dist * s.RATE / 1450)
        ys = [s.c.wave(root / "seven27" / f"{j}{b}-{i}.f32") for i in range(4)]
        for name, shift in zip(TIMING, (0, s.SHAM), strict=True):
            row = s.c.match(lib, ys, delay + shift)
            print(j, b, name, *(f"{x:.9f}" for x in row), sep="\t", flush=True)


def recount(path):
    with path.open() as f:
        head, *rows = csv.reader(f, delimiter="\t")
    want = [(str(j), b, t) for j in STARTS for b in BUOYS for t in TIMING]
    if head[3:] != [str(k) for k in range(180)] or [tuple(r[:3]) for r in rows] != want:
        raise ValueError("table layout")
    for j, b, timing, *values in rows:
        x = [float(v) for v in values]
        if len(x) != 180 or not all(math.isfinite(v) and 0 <= v <= 1 for v in x):
            raise ValueError("score")
        k = max(range(180), key=x.__getitem__)
        print(
            j, b, timing, f"{k}:{x[k]:.6f}", [i for i, v in enumerate(x) if v >= 0.15]
        )


if __name__ == "__main__":
    if sys.argv[1:] == ["recount"]:
        recount(HERE / "scores.tsv")
    elif len(sys.argv) == 3 and sys.argv[1] == "write":
        write(Path(sys.argv[2]))
    else:
        raise SystemExit(__doc__)
