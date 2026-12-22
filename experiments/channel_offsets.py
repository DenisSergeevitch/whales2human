"""Descriptive timing control. Both calculations reuse the locked ABX anchors."""
from collections import defaultdict
from itertools import product
from pathlib import Path
from runpy import run_path
import sys

import numpy as np

HERE = Path(__file__).parent
main = run_path(str(HERE / "channel_abx.py"))
audit = run_path(str(HERE / "channel_abx_check.py"))


def run(root, log):
    totals = defaultdict(list)
    files = main["W"]["inventory"](root / "S07")
    offsets = list(product((10, 30), repeat=2))
    for line in log.read_text().splitlines():
        if line.startswith("direction "):
            direction = line.split()[1]
            rev = int(direction == "reverse")
        if not line.startswith("case "):
            continue
        _, num, hz, *items = line.split()
        rate, samples = main["W"]["read"](files[int(num)])
        assert rate == int(hz)
        frames = np.asarray([list(map(int, x.split(","))) for x in items[:5]])
        data = samples[:, ::-1] if rev else samples
        scores = []
        for pair in offsets:
            shifted = frames - np.rint(rate * np.asarray(pair) / 1000).astype(int)
            assert shifted.min() >= round(.002 * rate)
            v, _ = main["spectra"](data, rate, shifted)
            score = main["choose"](v, main["offset"](v))
            other, _ = audit["measure"](samples, shifted, rate, rev, False)
            assert audit["decisions"](other, audit["adj"](other)) == score
            scores.append(sum(score))
        totals[direction, rate].append(scores)
        totals[direction, 0].append(scores)
    print("direction rate queries hits", offsets)
    for (direction, rate), rows in sorted(totals.items()):
        print(direction, rate or "all", 2*len(rows), np.sum(rows, 0).tolist())


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]))
