"""A second count with the standard library only, from the plan's text.   python3 -I check.py FOLDER"""
import sys
from datetime import datetime, timezone
from math import hypot

W = [[], [], []]
for l in open(sys.argv[1] + "/NonLinLoc_locations.txt"):
    q = l.split()
    if q and q[0] == "150129" and int(q[1]) >= 1200:
        t = int(q[1][:-2]) * 3600 + int(q[1][-2:]) * 60 + float(q[2])
        x = (83.78 - abs(float(q[5])) - abs(float(q[6])) / 60) * 111.1
        y = (float(q[3]) + float(q[4]) / 60 - 3.27) * 110.6
        h = t / 3600 - 14
        W[0 if y > 5 else 1 if h < 4 and x > -6 + 4 * h else 2].append((t, x, y))
for w in W:
    w.sort()
    for k in range(len(w) - 1, 0, -1):
        if w[k][0] - w[k - 1][0] < 10:
            del w[k]


def where(w, t):
    for a, b in zip(w, w[1:]):
        if a[0] <= t <= b[0]:
            f = (t - a[0]) / (b[0] - a[0])
            return a[1] + f * (b[1] - a[1]), a[2] + f * (b[2] - a[2])


def count(W):
    n = [0] * 7
    for i, me in enumerate(W):
        for j, other in enumerate(W):
            for t, x, y in other if i != j else ():
                p = where(me, t)
                if p is None:
                    continue
                d = hypot(p[0] - x, p[1] - y)
                a = t + d / 1.5
                c = lambda lo, hi, w=me, z=a: sum(z + lo <= k[0] < z + hi for k in w)
                if not (10 <= d < 45 and me[0][0] <= a - 320 and a + 320 <= me[-1][0] and c(-320, 320) < 8 and c(-320, 320, other, t) < 9):
                    continue
                pace = (c(120, 300) + c(-300, -120)) / 360
                trip = 2 * d / 1.5
                for k, v in enumerate((1, c(10, 30), 20 * pace, c(-trip, 0), trip * pace, c(0, 10), 10 * pace)):
                    n[k] += v
    return f"heard {n[0]}; 10 to 30 s after arrival {n[1]} of {n[2]:.1f}; neither has heard the other {n[3]} of {n[4]:.1f}; first 10 s {n[5]} of {n[6]:.1f}"


print("the list:", count(W))
for i, s in (1, "15:36:02"), (0, "15:59:15"), (1, "16:20:12"), (1, "16:45:01"), (0, "17:18:15"), (1, "17:22:50"), (0, "17:34:52"), (2, "18:22:38"), (0, "18:59:53"):
    h, m, z = map(int, s.split(":"))
    t = h * 3600 + m * 60 + z
    W[i].append((t, *where(W[i], t)))
    W[i].sort()
print("with the nine strong finds put back:", count(W))
