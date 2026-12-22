"""T-820 after review. Remove tied centers on either the pulse or its background."""
from collections import Counter, defaultdict
from pathlib import Path
from runpy import run_path
import sys

import numpy as np


def unique_center(x, t):
    v = x[t-120:t+121]
    distance = abs(len(v)*v-v.sum())  # exact for 16-bit PCM in float64
    unique = np.count_nonzero(distance == distance.max()) == 1
    # Independent reversal check. The earliest peak must map to itself.
    forward = np.argmax(abs(v-v.mean()))
    backward = np.argmax(abs(v[::-1]-v[::-1].mean()))
    assert unique == (forward+backward == len(v)-1)
    return unique


def main(root, manifests):
    here = Path(__file__).resolve()
    new = here.name == "coda_820_revise.py"
    base = run_path(str(here.with_name("coda_820.py" if new else "main.py")))
    other = run_path(str(here.with_name("coda_820_check.py" if new else "check.py")))
    initial = base["extract"](root, manifests)
    data, stats, recentered = {}, defaultdict(Counter), {}
    for day, name, x, rows in base["files"](root, manifests):
        live = data[day, name] = {}
        shifted = recentered[day, name] = {}
        for (r, j), record in initial[day, name].items():
            t = rows[r][j-1]
            a, b = unique_center(x, t), unique_center(x, t-1080)
            stats[day].update(foreground_tie=int(not a), background_tie=int(not b),
                              clipped=int(np.max(abs(x[t-180:t+181])) >= .999*32768))
            z = base["peak"](x, t)
            clipped = np.max(abs(x[z-180:z+181])) >= .999*32768
            weak = abs(x[z]-x[t-120:t+121].mean()) < 5*x[t-1200:t-300].std()
            stats[day]["clipped_at_peak"] += int(clipped)
            if a and b:
                shifted[r, j] = (*record[:-1], not (clipped or weak))
                live[r, j] = record
    print("tie audit", dict(stats))
    alt = other["rows_by_file"](root, manifests)
    selection = {name:set(marks) for (day, name), marks in data.items()}
    for name in alt:
        alt[name] = [v for v in alt[name] if (v[0], v[1]+1) in selection[name]]
        assert len(alt[name]) == len(selection[name])
    for strict in (False, True):
        base["score"](data, strict)
        print("same selection, independent scoring")
        other["verify"](alt, strict)
    print("tie-free strict, saturation window centered on the peak")
    base["score"](recentered, True)
    for name, rows in alt.items():
        day = 20 if name.startswith("sw140") else 23
        alt[name] = [(*v[:-1], not recentered[day, name][v[0], v[1]+1][-1]) for v in rows]
    other["verify"](alt, True)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).parent)
