"""T-789. Post hoc check of four Daren times reported in the T-130 review."""
from hashlib import sha256
from pathlib import Path
import runpy
import sys

import numpy as np

# https://github.com/DenisSergeevitch/whales2human/pull/130#pullrequestreview-6431604142
# Scene 3, Track 4. These are review measurements, not a complete validated file.
REVIEW = {152:34.52444, 154:34.65073, 156:34.76273, 159:34.99713}


def main(pdf):
    file = Path(__file__).with_name("quietjoin.py")
    if sha256(file.read_bytes()).hexdigest() != "0c04e20373712984702c74ac9e73130b81fe52005628e935f0ba5e0d5b4e7c5f":
        raise ValueError("Use T-789 scorer")
    q = runpy.run_path(str(file))
    source = q["source"](pdf)
    lo, hi, pixel, (ali, daren) = source[3]
    revised = daren.copy()
    seen = set()
    for i, mark in REVIEW.items():
        j, = np.flatnonzero(abs(daren-mark) <= pixel)
        if j in seen:
            raise ValueError("overlapping matches")
        seen.add(j)
        revised[j] = mark
        print("track index, original, reviewed, change in pixels", i, daren[j], mark,
              (mark-daren[j])/pixel)
    if np.any(np.diff(revised) <= 0):
        raise ValueError("order changed")
    data = dict(source)
    data[3] = lo, hi, pixel, (ali, revised)
    for shift in np.arange(0,2,.25):
        old, new = (q["grid"](s,shift) for s in (source,data))
        if old.keys() != new.keys():
            raise ValueError("window membership changed")
        q["summary"]("revised offset "+str(shift),new)
        changed = [float(t) for (p,t),v in new.items() if v[:2] != old[p,t][:2]]
        if changed:
            print("changed mark counts at", changed)
        if not shift:
            _, values = q["scores"](new,rng=np.random.default_rng(35789))
            print("as small of 9999",sum(values[2:] <= values[0]+1e-12))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
