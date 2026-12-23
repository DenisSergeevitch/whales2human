"""Second calculation of feeding beside a companion. recount_3.py DIR clall.txt. Builds on recount.py and the click reader of
recount_2.py, shares no code with feed_near.py. Plain least squares with both effects at once."""
import contextlib
import io
import sys
from math import log2
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
with contextlib.redirect_stdout(io.StringIO()):
    import recount_2 as a  # noqa: E402

q = a.q
FIRST, LAST = 670, 1357
fed = []
for (k, zero), limit in zip(a.ZERO.items(), a.LIMIT):
    t = [v + zero for v in sorted(a.times[k])]
    s = dict.fromkeys(range(FIRST, LAST), 0.0)
    for u, v in zip(t, t[1:]):
        if 3 < v - u < 60:
            for m in {int(u // 60), int(v // 60)}:
                if m in s:
                    s[m] += max(0, min(v, m * 60 + 60) - max(u, m * 60))
    fed.append({m: float(v >= limit) for m, v in s.items()})
deep = [{m: q.depth[w].get(q.n_at(m), 0) >= 300 for m in range(FIRST, LAST)} for w in range(3)]
since = []
for w in range(3):
    run, s = 0, {}
    for m in range(FIRST, LAST):
        run = run + 1 if deep[w][m] and m > FIRST else 0
        s[m] = run
    since.append(s)
rows = []
for p, pair in q.WHO.items():
    for s, l in (pair, pair[::-1]):
        for m in range(FIRST + 8, LAST - 8):
            h = q.apart(p, m)
            if h and deep[s][m] and all(deep[l][m + k] for k in range(-3, 4)):
                rows.append((p, (s, l), m, sum(fed[l][m + k] for k in (1, 2, 3)) / 3, sum(fed[l][m - k] for k in (0, 1, 2)) / 3,
                             log2(h / 1000), since[l][m]))
WHO = [(0, 1), (1, 0), (1, 2), (2, 1), (0, 2), (2, 0)]
for name, own in (("distance as it is", False), ("against the pair's usual", True)):
    usual = {p: sum(r[5] for r in rows if r[0] == p) / sum(r[0] == p for r in rows) if own else 0 for p in q.WHO}
    x, y = [], []
    for p, who, m, out, before, d, n in rows:
        d -= usual[p]
        f = fed[who[0]][m]
        x.append([float(who == w) for w in WHO] + [before, d, n / 10, n * n / 100, f, -f * d])
        y.append(out)
    k = range(len(x[0]))
    b = q.solve([[sum(r[i] * r[j] for r in x) for j in k] for i in k], [sum(r[i] * v for r, v in zip(x, y)) for i in k])
    print(f"{name}: {len(rows)} rows, {int(sum(r[-2] for r in x))} beside feeding, each halving of distance {b[-1]:+.3f}")
