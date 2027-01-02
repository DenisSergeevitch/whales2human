"""curves.py TABLE.csv CURVES.csv: question 1 without reading any voice. Is the whole curve at the far place more like his curve or like the other's?"""
import contextlib
import io
import sys

import numpy as np

with contextlib.redirect_stdout(io.StringIO()):
    import score as q
R = q.R
lines = [x.split(",") for x in open(sys.argv[2]).read().split()]
lag = np.array(lines[0][5:], float) >= 5.75
curve = {(float(x[0]), x[1], float(x[2]), x[3]): np.log1p(np.array(x[5:], float)[lag]) for x in lines[1:]}
of = lambda i, place: curve[R["time"][i], R["site"][i], R["way"][i], place]
like = lambda a, b: np.corrcoef(a, b)[0, 1]
cases = []
for s, t, i, j in q.two:
    if q.clear[s][i] and q.clear[s][j] and q.turn(i, j) >= 3:
        for f in ("C", "AB".replace(s, "")):
            if q.clear[f][i]:
                cases.append((q.NIGHT[i], like(of(i, f), of(i, s)) > like(of(i, f), of(j, s)), q.gap(R["voice" + s][i], R["voice" + s][j]) >= q.DIFFER))
cases = np.array(cases, float)
for name, apart in (("voices .1 ms apart or more", 1), ("closer voices", 0)):
    k = cases[cases[:, 2] == apart]
    print(f"{name}: {k[:, 1].sum():.0f} of {len(k)} right ({k[:, 1].mean():.1%}), {len(set(k[:, 0]))} nights, {q.span(q.interval(k, lambda x: x[:, 1].mean()))}")
