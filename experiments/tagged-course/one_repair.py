"""Does repairing sw14_119b bring it closer to its partner only, or to strangers too? Asked by @YevgeniyMovsesov, written after the score.

    python3 -I one_repair.py AS_RELEASED REPAIRED_MAG REPAIRED_ACC      folders with the prh files, repaired ones from compass-repair/repair.py write"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import course as C  # noqa: E402

A, B = "sw14_119a", "sw14_119b"


def mean_course(w):
    v = w["v"][w["depth"] > C.DEEP]
    x, y = v[np.isfinite(v).all(1)].mean(0)
    return f"{np.degrees(np.arctan2(y, x)):+4.0f} degrees, strength {np.hypot(x, y):.2f}"


def main():
    base, *repaired = (C.motion(f) for f in sys.argv[1:])
    for label, w in (("as released", base), ("119b, magnetometer", {**base, B: repaired[0][B]}), ("119b, accelerometer", {**base, B: repaired[1][B]})):
        value = {}
        for a, b in C.strangers(w):
            r = np.array([C.score(*C.aligned(w[a], w[b], s))[0] for s in C.shifts(w[a], w[b])])
            if np.isfinite(r).any():
                value[a, b] = np.nanmean(r)
        own = [v for k, v in value.items() if B in k]
        print(f"{label:20s} partner {C.score(*C.aligned(w[A], w[B]))[0]:+.3f}  strangers of 119b {np.mean(own):+.3f} ({len(own)} pairs)  "
              f"all strangers {np.mean(list(value.values())):+.3f} ({len(value)})  mean course of 119b {mean_course(w[B])}", flush=True)
    print("mean course below 100 m, as released")
    for k, x in base.items():
        print(f"  {k} {x['name']:8s} {mean_course(x)}")


if __name__ == "__main__":
    main()
