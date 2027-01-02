"""D with the table as it is and reversed. The order of the rows must not matter. Asked by @DenisSergeevitch."""
import numpy as np

from score import Trains, across, like

for name, step in (("table as committed", 1), ("table reversed", -1)):
    U = Trains(sized=False)
    U.d = {k: v[::step] for k, v in U.d.items()}
    U.rec, U.h, U.sp, U.y, U.week, U.place = (v[::step] for v in (U.rec, U.h, U.sp, U.y, U.week, U.place))
    p = across(U, (-0.5, 0.5))
    r = like(U, U.usual(U.y), p)
    ties = int(np.sum(U.h[p[0]] == U.h[p[1]]))
    print(f"{name:20s} {r[0]:+.5f} ({r[1]:+.5f} to {r[2]:+.5f}), {r[3]} pairs, {r[5]} weeks, {ties} of the same hour")
