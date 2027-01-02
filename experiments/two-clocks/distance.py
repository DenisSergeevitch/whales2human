"""Do the timing counterexamples require unrealistically short ranges?"""

import json
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from twins import find


def nearest(w):
    if not w:
        return 0.0
    d = [math.dist(pos, s) for s in w["stations"] for pos in [(0, 0, 0), (w["length"], 0, 0)]]
    assert max(d) < 5000
    return min(d)


def run(rows):
    out = {}
    for r in rows:
        if r["group"] != "close" or "main" not in r:
            continue
        worlds = {}
        for k, mode, ear in [("near", 1, 0), ("offset", 1, 20), ("far", "far", 0)]:
            worlds[k] = find(r["gap"], r["main"], mode, bounded=True, ear=ear)
        # At the exact angular observations, fixed c and zero picking error.
        # For positive coda delay t, use the upper bound on A to B at X and Y separately.
        upper = []
        for e in (0, 20):
            upper.append(
                min(
                    (1500 * (g + 0.015) + e) / (1 - math.cos(math.radians(a)))
                    for g, a in zip(r["gap"], r["main"], strict=True)
                )
            )
        assert nearest(worlds["near"]) <= upper[0] + 1e-8
        assert nearest(worlds["offset"]) <= upper[1] + 1e-8
        print(
            r["index"],
            *[round(nearest(w), 2) for w in worlds.values()],
            *[round(x, 2) for x in upper],
        )
        out[str(r["index"])] = worlds
    for minimum in [10, 20, 50, 100]:
        for name in ["near", "offset"]:
            count = sum(
                min(nearest(z[name]), nearest(z["far"])) >= minimum for z in out.values()
            )
            print("threshold", minimum, name, count)
    return out


if __name__ == "__main__":
    target = Path(sys.argv[2]).resolve()
    if target.is_relative_to(Path(__file__).resolve().parents[2]):
        raise ValueError("External output required")
    witnesses = run(json.loads(Path(sys.argv[1]).read_text()))
    with target.open("x") as f:
        json.dump(witnesses, f, allow_nan=False)
