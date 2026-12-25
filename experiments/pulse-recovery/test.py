"""Run on constructed data only. No input files needed."""

from pathlib import Path
import runpy
from math import isclose, log

import numpy as np

s = runpy.run_path(str(Path(__file__).with_name("score.py")))
x = np.zeros(360000, np.int32)
t = 180000
p = np.zeros((1, 601), np.int32)
p[0, 300] = 18000
assert not s["detected"](x, t)
assert s["insert"](x, t, p)[0].item()
x[t + 700] = 20000
assert not s["insert"](x, t, p)[0].item()  # swamped
x[t] = 28000
assert s["detected"](x, t)
assert s["insert"](x, t, p)[1:] == (1, 1)  # original wins and sum clips


def row(i, b, start):
    return s["Mark"]("toy", i, b, (start, start + 3000))


b = [row(2, 1, 108000), row(4, 1, t + 12000)]
a = [row(3, 0, t - 12000)]
x[:] = 0
x[a[0].t] = 20000


def first():
    return s["decisions"](x, a, b, 0, False)[0][6][0]


w = first()
assert w.hit and w.cue
x[t:] = 32767
assert first() == w
b[1] = row(4, 1, t + 12001)
assert not first().hit
b[1] = row(4, 1, t)
assert s["decisions"](x, a, b, 0, False)[0][6][0].row == 4
# Two returns in three waits at weights 1,2,3, last two selected.
waits = [s["Wait"](i, i > 1, i == 3, (i,) * 7) for i in (1, 2, 3)]
assert isclose(s["score"]({6: waits}, False)["base"], log(11 / 6))
print("passed insertion, collision, clipping, time bounds, future audio and ties")

# A file end inside an omitted bin is never a restart.
_, omitted = s["decisions"](x[: t + 5], a, [b[0]], 0, False)
assert omitted["cut_clocks"] and not omitted["cut_hits"]
