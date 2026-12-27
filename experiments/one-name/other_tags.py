"""Chosen after the score, for a comment by @crimeacs on the pull request.   python3 -I experiments/one-name/other_tags.py S19A   (standard library)

On tags other than sw061b the same number agrees with itself in two conversations more often than two different numbers do.
How sure is that when whole tags are drawn again, and does it stay when halves of a number are compared in both places?
"""
import csv, itertools, random, statistics as st, sys
from collections import defaultdict

clicks = lambda r: int(float(r["nClicks"]))
D, span = defaultdict(list), {}
for r in csv.DictReader(open(sys.argv[1], encoding="utf-8-sig")):
    tag, b, t = r["Tag"].lower(), r["Bout"], float(r["TsTo"])
    end = t + float(r["Duration"] or 0)
    lo, hi = span.get((tag, b), (t, end))
    span[tag, b] = min(lo, t), max(hi, end)
    x = [v for v in (float(r[f"IPI{k}"] or 0) for k in range(1, min(clicks(r), 40) + 1)) if 1 < v < 10]
    if len(x) >= 3 and int(float(r["Whale"])) != 1:
        D[tag, b, int(float(r["Whale"]))].append((t, st.median(x)))


def parts(v, how):
    x = [a for _, a in sorted(v)]
    h = len(x) // 2
    return {"whole": (st.median(x), st.median(x)), "halves": (st.median(x[:h] or x), st.median(x[h:]))}[how]


def table(how, least, on, far=False):
    """by tag: alike and all, for the same number and for different numbers, in two conversations over 30 s apart.
    Parts nearest in time are compared, or with far=True those farthest apart"""
    out = defaultdict(lambda: [0, 0, 0, 0])
    K = [(k, parts(v, how)) for k, v in sorted(D.items()) if len(v) >= least and on(k[0])]
    for (p, x), (q, y) in itertools.combinations(K, 2):
        if p[0] != q[0] or p[1] == q[1]:
            continue
        a, b = sorted((span[p[:2]], span[q[:2]]))
        if b[0] - a[1] <= 30:
            continue
        if a != span[p[:2]]:
            x, y = y, x
        n = 0 if p[2] == q[2] else 2
        out[p[0]][n] += abs(x[0] - y[1] if far else x[1] - y[0]) <= .1
        out[p[0]][n + 1] += 1
    return out


def gain(rows):
    a, b, c, d = (sum(r[i] for r in rows) for i in range(4))
    return 100 * (a / b - c / d) if b and d else None


print("two conversations of one tag over 30 s apart, pulse intervals within 0.10 ms")
for name, on in (("sw061b", lambda t: t == "sw061b"), ("other tags", lambda t: t != "sw061b")):
    for how, least, far in (("whole", 3, 0), ("halves", 3, 0), ("halves", 3, 1), ("halves", 6, 0), ("halves", 6, 1)):
        T = table(how, least, on, far)
        rows, rng = list(T.values()), random.Random(20261224)
        a, b, c, d = (sum(r[i] for r in rows) for i in range(4))
        text = f"{name:10s} {how + (', far' if far else ', near' if how == 'halves' else ''):12s} {least} codas or more: same number {a}/{b} ({a / b:.0%}), different {c}/{d} ({c / d:.0%}), gain {gain(rows):+.1f} points"
        if len(rows) > 1:
            g = sorted(x for x in (gain([rng.choice(rows) for _ in rows]) for _ in range(10000)) if x is not None)
            text += f", tags drawn again {g[int(.025 * len(g))]:+.0f} to {g[int(.975 * len(g))]:+.0f}, {len(rows)} tags"
        print(text)
