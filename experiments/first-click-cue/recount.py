"""Second count of joint starts with plain loops, no code shared. The same agent wrote both. recount.py clall.txt"""
import sys
from bisect import bisect_left, bisect_right
from itertools import combinations

G = [("119", {"sw14_119a": 0, "sw14_119b": 1870.17}), ("061", {"sw15_061b": 0, "sw15_061c": 3833.84}),
     ("078", {"sw15_078a": 0, "sw15_078b": 1224.22, "sw15_078c": 2466.84}), ("078", {"sw15_078c": 2466.84, "sw15_078d": 3053.39}),
     ("090", {"sw15_090a": 0, "sw15_090b": 1449.72}), ("091", {"sw15_091a": 0, "sw15_091b": 2011.47}), ("140", {"sw18_140a": 0, "sw18_140b": 2093.46}),
     ("215", {"sw21_215a": 0, "sw21_215b": 13570.05}), ("254", {"sw02_254a": 40164, "sw02_254b": 37731, "sw02_254c": 38055}),
     ("241", {"sw19_241a": 0, "sw19_241b": 4230})]
want = {t for _, g in G for t in g}
Z = {t: {} for t in want}
with open(sys.argv[1]) as f:
    next(f)
    for line in f:
        _, s, t, z = line.split()
        t = t.strip('"')
        if t in want:
            Z[t].setdefault(float(s), z)
found = early = 0
for n, (date, g) in enumerate(G):
    for pair in combinations(g, 2):
        T = {}
        for t in pair:
            x = sorted(Z[t])
            if t == "sw15_078c":
                x = [s for s in x if (s <= 16316 if n == 2 else s >= 16376)]
            if date == "254":
                x = [s for s in x if s + g[t] >= 55200]
            T[t] = x
        both = max(T[t][0] + g[t] for t in pair)
        S = []
        for t in pair:
            for i, s in enumerate(T[t]):
                if (i == 0 or s - T[t][i - 1] > 300) and bisect_left(T[t], s + 60) - i >= 10:
                    S.append((s + g[t], t, s))
        S.sort()
        last = None
        for p, q in zip(S, S[1:]):
            if p[1] == q[1] or q[0] - p[0] > 600 or p == last or p[0] - 300 < both:
                continue
            x, o = T[q[1]], g[q[1]]
            if bisect_left(x, p[0] - 3 - o) > bisect_left(x, p[0] - 300 - o):
                continue
            found, last = found + 1, q
            early += float(Z[q[1]][q[2]]) / 2 > q[0] - p[0]
print(f"{found} joint starts, second whale already gone in {early}")
