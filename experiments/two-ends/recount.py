"""The main numbers of again.py once more, by a program that shares no line with it. Only numpy and ends.csv.gz.

    python3 recount.py          # recount.txt. Then: what single days and runs of days carry, and whole runs of days turned round at random"""
import csv
import datetime as dt
import gzip
import io

import numpy as np

rows = list(csv.DictReader(io.TextIOWrapper(gzip.open("ends.csv.gz"))))
SPARE = {"test": [(2000, 300), (2500, 450), (3000, 1100), (3500, 1650), (9999, 2000)], "development": [(2500, 300), (3500, 400), (9999, 650)]}
u = 2.5 / (1 - 2.5 / 1500)


def spare(kind, r):
    return next(s for lim, s in SPARE[kind] if r < lim)


def stage(kind):
    out = []
    names = sorted({r["deployment"] for r in rows if (r["deployment"] in ("ble384", "ble705")) == (kind == "development")})
    for n in names:
        q = [r for r in rows if r["deployment"] == n]
        z, r, b = (np.array([float(x[k]) for x in q]) for k in ("depth", "range", "bearing"))
        b = b * np.pi / 180
        X = np.stack([np.ones(len(q)), r, r * r, np.sin(b), np.cos(b)]).T
        X = X / abs(X).max(0)
        e = z - X @ np.linalg.solve(X.T @ X + 1e-12 * np.eye(5), X.T @ z)
        e /= np.sqrt(np.mean(e ** 2) - np.mean(e) ** 2)
        start = [dt.datetime.strptime(x["file"], "%Y%m%dT%H%M%S") for x in q]
        sec = np.array([(s - dt.datetime(2017, 1, 1)).total_seconds() for s in start])
        for j, x in enumerate(q):
            mates = []
            for i in np.flatnonzero((sec <= sec[j] + 3600) & (sec > sec[j] - 7200)):
                y = q[i]
                quiet = sec[j] + float(x["first"]) - sec[i] - float(y["last"])
                if 60 <= quiet < 2700:
                    most = u * (sec[j] + float(x["till0"]) - sec[i] - float(y["from1"]) + 1) + max(spare(kind, r[i]), spare(kind, r[j]))
                    if np.hypot(float(y["x1"]) - float(x["x0"]), float(y["y1"]) - float(x["y0"])) > most:
                        mates.append(e[i])
            if mates:
                out.append((n, start[j].date().toordinal(), e[j], np.mean(mates), np.mean(e[j] * np.array(mates)), np.mean((e[j] ** 2 + np.array(mates) ** 2) / 2), len(mates)))
    return out


T = {k: stage(k) for k in SPARE}
for kind, other in (("test", "development"), ("development", "test")):
    o, w = np.array([x[2:] for x in T[kind]], float), np.array([x[2:] for x in T[other]], float)
    m = (w[:, 0] @ w[:, 1]) / (w[:, 1] @ w[:, 1])
    save = o[:, 0] ** 2 - (o[:, 0] - m * o[:, 1]) ** 2
    print(f"{kind}: {o[:, 4].sum():.0f} pairs, {len(o)} later whales, likeness {o[:, 2].sum() / o[:, 3].sum():+.2f}, forecast {m:.2f} times, {save.sum() / (o[:, 0] ** 2).sum():+.1%}")
    key = [(x[0], x[1]) for x in T[kind]]
    days = sorted(set(key))
    d = np.array([days.index(k) for k in key])
    c, v, s, q = (np.bincount(d, x) for x in (o[:, 2], o[:, 3], save, o[:, 0] ** 2))
    one = [((c.sum() - c[i]) / (v.sum() - v[i]), (s.sum() - s[i]) / (q.sum() - q[i])) for i in range(len(days))]
    print(f"  without any one day: likeness {min(x[0] for x in one):+.2f} to {max(x[0] for x in one):+.2f}, forecast {min(x[1] for x in one):+.1%} to {max(x[1] for x in one):+.1%}; above 0 on {np.sum(c > 0)} of {len(days)} days")
    print(f"  every day alike: likeness {np.mean(c / v):+.2f}")
    run = np.cumsum([1] + [int(a[0] != b[0] or b[1] > a[1] + 1) for a, b in zip(days, days[1:])]) - 1
    C, Q = np.bincount(run, c), np.bincount(run, s)
    turn = np.random.default_rng(5).choice([-1.0, 1.0], (100000, len(C)))
    print(f"  {len(C)} runs of days turned round at random: likeness as high in {np.mean(turn @ C >= C.sum() - 1e-9):.4f}")
