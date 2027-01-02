"""Water keeps its way for hours, but carry.py draws a new moment for every recording. Here all recordings of one date at one place share one moment,
or all of a run of dates without a gap of more than a day. After the score, no vote

    python3 days.py currents.csv.gz"""
import sys

import numpy as np

import carry as C


def runs(P):
    """number of the run of dates of every pair"""
    day = np.array([C.when(r[0][1]) for r in P.rows])
    out, last, n = np.zeros(len(day), int), {}, 0
    for i in np.argsort(day, kind="stable"):
        s = P.rows[i][0][1][:-8]
        if s not in last or day[i] - last[s][0] > 1:
            n += 1
            last[s] = (day[i], n)
        last[s] = (day[i], last[s][1])
        out[i] = last[s][1]
    return out


if __name__ == "__main__":
    W = C.model(sys.argv[1])
    P = C.Pairs(C.INSIDE)
    rows = P.rows
    r = runs(P)
    for name, unit in (("one moment for each recording, as planned", [x[0] for x in rows]), ("one moment for each date and recorder", [("", x[0][1]) for x in rows]),
                       ("one moment for each run of dates", [(int(k), x[0][1][:-8] + "20000101") for k, x in zip(r, rows)])):
        P.rows = [(u, *x[1:]) for u, x in zip(unit, rows)]
        print(f"{name}: {len(set(unit))} moments")
        for key, f in (("mean", 1), ("mean", 1.5), ("top", 1), ("top", 1.5)):
            C.show(f"{key}, times {f}", P.tries(W[key], f, C.SPEED, 2000, 31), P.likeness)
