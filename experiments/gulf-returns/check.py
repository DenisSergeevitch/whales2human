"""Independent recount from T-2560 tables, using normal equations and bit sets."""

import csv
import gzip
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

import numpy as np

data = Path(__file__).resolve().parents[1] / "gulf-pace"
rows = []
edges = set()
days = set()
levels = {}
for site in ("rest2018", "canyon2019", "slope2019"):
    # Local table labels only. Reconstruct endpoints from minute rows.
    with open(data / f"whales-{site}.csv") as f:
        names = {int(r["whale"]): r["file"] for r in csv.DictReader(f)}
    series = defaultdict(list)
    with gzip.open(data / f"minutes-{site}.csv.gz", "rt") as f:
        for i, t, p, a in list(csv.reader(f))[1:]:
            series[int(i)].append((int(t), float(p), round(1000 * float(a))))
    series = {i: np.array(v).T for i, v in series.items()}
    for i, (t, p, a) in series.items():
        assert (p > 0.2).sum() >= 8
        levels[site, i] = np.log(p[p > 0.2]).mean()
        days.update(range(int(t[0] - 30) // 86400, int(t[-1] + 30) // 86400 + 1))
    with open(data / f"pairs-{site}.csv") as f:
        for i, j, length, apart, same, echo in list(csv.reader(f))[1:]:
            if not (
                int(length) >= 300
                and float(apart) >= 0.04
                and float(same) <= 0.2
                and float(echo) <= 0.25
            ):
                continue
            u, v = series[int(i)], series[int(j)]
            shared, q, r = np.intersect1d(u[0], v[0], return_indices=True)
            sep = u[2, q] - v[2, r]
            if ((sep >= 40).all() or (sep <= -40).all()) and any(
                shared[0] + 60 <= s <= shared[-1] - 60 for s in shared
            ):
                edges.add(frozenset([(site, int(i)), (site, int(j))]))
    for i, (t, p, a) in series.items():
        before = {
            j: series[j][0, -1]
            for j in names
            if names[j] == names[i] and series[j][0, -1] < t[0] - 60
        }
        for issue in np.arange(t[0] + 240, t[-1] - 899, 120):
            past = (t <= issue - 30) & (p > 0.2)
            recent = past & (t >= issue - 240)
            later = (t >= issue + 780) & (t < issue + 1020) & (p > 0.2)
            if past.sum() < 8 or np.ptp(t[past]) < 480 or recent.sum() < 5 or later.sum() < 4:
                continue
            ids = [(site, j) for j in before if 390 <= issue - before[j] < 5400]
            if not any(frozenset(pair) in edges for pair in combinations(ids, 2)):
                continue
            own = np.log(p[past]).mean()
            cue = [levels[k] for k in ids]
            del cue[np.argmin(abs(np.array(cue) - own))]
            x = [
                1,
                np.log(p[recent]).mean(),
                own,
                (issue - t[0]) / 1800,
                np.log(len(ids)),
                a[recent].mean() / 1000,
                np.mean(cue),
            ]
            rows.append(
                (
                    (site, i),
                    int(t[0]) // 86400,
                    x,
                    np.log(p[later]).mean(),
                    ids,
                    max(before[j] for _, j in ids) <= t[0] - 1800,
                )
            )

groups = {}
for day in sorted(days):
    groups[day] = groups.get(day - 1, day)
run = np.array([groups[r[1]] for r in rows])
x, y = np.array([r[2] for r in rows]), np.array([r[3] for r in rows])
counts = Counter(r[0] for r in rows)
w = np.array([1 / counts[r[0]] for r in rows])
fits = []
for m in (6, 7):
    coeff = np.empty((len(x), m))
    for day in set(run):
        use = run != day
        train = x[use, :m]
        xtw = train.T * w[use]
        coeff[~use] = np.linalg.solve(xtw @ train, xtw @ y[use])
    fits.append(coeff)

# Independently verify the four links and distinct-source witnesses from the report.
witness = {
    ("rest2018", 101): (91, 88, 89),
    ("rest2018", 148): (146, 139, 144),
    ("rest2018", 463): (456, 459, 460),
    ("canyon2019", 53): (52, 49, 52),
}
assert len({(s, a) for (s, b), (a, _, _) in witness.items()} | set(witness)) == 8
for long_only in (False, True):
    linked = 0
    sums = np.zeros(5)
    targets = defaultdict(list)
    for i, r in enumerate(rows):
        if not long_only or r[5]:
            targets[r[0]].append(i)
    for b, q in targets.items():
        ids = sorted({k for i in q for k in rows[i][4]})
        allowed = [0]
        for j, a in enumerate(ids):
            blocked = sum(1 << k for k in range(j) if frozenset([a, ids[k]]) in edges)
            allowed += [v + (1 << j) for v in allowed if not v & blocked]
        keep = (np.array(allowed)[:, None] & (1 << np.arange(len(ids)))) == 0
        present = np.array([[a in rows[i][4] for a in ids] for i in q], float)
        cues = ((keep * [levels[a] for a in ids]) @ present.T) / (keep @ present.T)
        base = np.mean((y[q] - (fits[0][q] * x[q, :-1]).sum(1)) ** 2)
        err = y[q] - (fits[1][q, :-1] * x[q, :-1]).sum(1)
        nearest = np.mean((err - fits[1][q, -1] * x[q, -1]) ** 2)
        mse = np.mean((err - fits[1][q, -1] * cues) ** 2, axis=1)
        sums += [base, nearest, mse[0], mse.min(), mse.max()]
        if long_only:
            site = b[0]
            a, v, u = witness[b]
            pair = frozenset([(site, v), (site, u)])
            assert pair in edges and all(pair <= set(rows[i][4]) for i in q)
            linked += mse[allowed.index(1 << ids.index((site, a)))]
            print(
                b, len(q), "base, nearest, worst", *(f"{v:.6f}" for v in (base, nearest, mse.max()))
            )
    print(
        sum(map(len, targets.values())),
        len(targets),
        "nearest, none, best, worst",
        *(f"{1 - e / sums[0]:+.2%}" for e in sums[1:]),
    )
    if long_only:
        assert set(targets) == set(witness)
        print("four disjoint returns", f"{1 - linked / sums[0]:+.2%}")
