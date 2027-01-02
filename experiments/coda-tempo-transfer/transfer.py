"""Cross-region test on the five pinned T-3198 and T-4480 tables."""
import csv
import hashlib
import math
import os
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path

os.environ["OPENBLAS_NUM_THREADS"] = "1"
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REGIONS = ("Blake", "Gulf")


def inputs():
    tables = {}
    for line in (HERE / "input.sha256").read_text().splitlines():
        digest, name = line.split()
        path = ROOT / name
        assert hashlib.sha256(path.read_bytes()).hexdigest() == digest, name
        with path.open(newline="") as stream:
            tables[name.split("experiments/")[1]] = list(csv.DictReader(stream))
    return tables


def inventory(tables, site):
    blake = site == "Blake"
    calls = tables["coda-answer/rows.csv" if blake else "pace-after-call/calls.csv"]
    onset = defaultdict(list)
    candidates = {}
    dropped = Counter()
    for r in calls:
        a, b, n = float(r["first"]), float(r["last"]), int(r["clicks"])
        if blake:
            file = (r["recorder"], r["recording"])
            onset[file].append(a)
            if r["out"]:
                dropped["out"] += 1
                continue
            key = (*file, r["first"])
            start = datetime.strptime(file[1], "%Y%m%dT%H%M%SZ")
            group = file
        else:
            key = (r["deployment"], r["call"])
            file = (key[0], key[1].split("@")[0])
            group = r["encounter"]
            start = datetime.strptime(file[1], "%Y%m%d_%H%M%S")
        time = start + timedelta(seconds=a)
        if not blake and "_s9" in key[0] and time >= datetime(2020, 4, 2):
            dropped["S9"] += 1
            continue
        assert key not in candidates and b > a and n >= 2
        candidates[key] = (time, file, group, n, math.log((b-a)/(n-1)/.15))

    days = sorted({v[0].date() for v in candidates.values()})
    check = (HERE / "dates.txt").read_text().splitlines()
    pos = check.index(f"{site} {len(days)} candidate dates UTC") + 1
    assert list(map(str, days)) == check[pos:pos+len(days)]
    block = {d: d for d in days}
    for i, d in enumerate(days[1:]):
        if (d-days[i]).days <= 2:
            block[d] = block[days[i]]
    links = {}
    for time, file, group, _, _ in candidates.values():
        day = time.date()
        for link in (file, group):
            other = links.setdefault(link, day)
            lo, hi = sorted((block[day], block[other]))
            if lo != hi:
                block = {d: lo if b == hi else b for d, b in block.items()}

    result = {}
    for key, (time, file, group, n, x) in candidates.items():
        if blake and any(float(key[-1])-30 <= t < float(key[-1]) for t in onset[file]):
            dropped["inside_bout"] += 1
            continue
        angle = 2*math.pi*(time-datetime.combine(time.date(), datetime.min.time())).total_seconds()/86400
        result[key] = (str(block[time.date()]), n, x, angle, str(time.date()), file, group)
    print(site, "rows", len(calls), "excluded", dict(dropped), "candidate dates", len(days),
          "calls", len(result), "blocks", len(set(block.values())))
    return result


def series(tables, site, early):
    rows = defaultdict(list)
    if site == "Blake":
        for r in tables["coda-answer/scored/score-listeners.csv"]:
            if r["window"] == "coda":
                k = (r["recorder"], r["recording"], r["first"])
                rows[k].append((r["pace"], r["pace_change_before" if early else "pace_change"]))
    else:
        def identity(r):
            return tuple(r[k] for k in ("deployment", "call", "listener", "steps", "pace_s"))
        selected = []
        for r in tables["pace-after-call/rows.csv"]:
            if r["place"] == ("none" if early else "call") and r["listener"]:
                selected.append(identity(r))
                rows[r["deployment"], r["call"]].append((r["pace_s"], r["change"]))
        if not early:
            assert selected == list(map(identity, tables["pace-after-call/listeners.csv"]))
    return rows


class Sample:
    def __init__(self, tables, site, calls, early=False):
        self.site = site
        rows = series(tables, site, early)
        self.keys = [k for k in calls if rows[k]]
        groups = Counter(calls[k][0] for k in self.keys)
        self.blocks = sorted(groups)
        self.cells = defaultdict(list)
        self.names, data = [], []
        for j, k in enumerate(self.keys):
            day, n, x, h, *_ = calls[k]
            self.cells[day, n].append(j)
            pace = [math.log(float(p)/.6) for p, _ in rows[k]]
            m = len(pace)-1
            weight = 1/(len(groups)*groups[day]*len(pace))
            for i, (p, (_, y)) in enumerate(zip(pace, rows[k])):
                self.names.append("/".join(k)+f"/{i}")
                others = (sum(pace)-p)/m if m else 0
                data.append((self.blocks.index(day), j, weight, float(y or "nan"),
                             1, math.sin(h), math.cos(h), (n-5)/5, p, p*p,
                             min(m, 4)/4, int(m > 0), others, x))
        a = np.array(data)
        self.block, self.call = a[:, :2].T.astype(int)
        self.w, self.y = a[:, 2:4].T
        self.X = a[:, 4:]
        self.x = np.array([calls[k][2] for k in self.keys])
        self.known = np.isfinite(self.y)
        assert np.isclose(sum(self.w), 1) and np.isfinite(self.X).all()
        def counts(keys):
            return (len(keys), *(len({calls[k][i] for k in keys}) for i in (4, 5, 6, 0)))
        measured = [self.keys[j] for j in sorted(set(self.call[self.known]))]
        print(site, "earlier" if early else "after", "no series", len(calls)-len(self.keys),
              "calls/days/files/source groups/blocks", counts(self.keys), "measured", counts(measured),
              "series", len(a), "observed", sum(map(int, self.known)),
              "weight %.6f" % self.w[self.known].sum(), "over .30", int((abs(self.y) > .3).sum()))

    def shuffled(self, rng):
        x = self.x.copy()
        for _, idx in sorted(self.cells.items()):
            x[idx] = rng.permutation(self.x[idx])
        return x[self.call]


def load():
    tables = inputs()
    calls = [inventory(tables, s) for s in REGIONS]
    return [[Sample(tables, s, c, e) for s, c in zip(REGIONS, calls)] for e in (False, True)]


def forecast(train, test, model, mode="main", omit=-1, shuffle=None):
    cols = {"H": [0, 4, 5], "C": list(range(9)), "F": list(range(10)),
            "R": [0, 1, 2, 3], "RX": [0, 1, 2, 3, 9]}[model]
    def design(s):
        x = s.X[:, cols]
        if shuffle is not None:
            assert model == "F"
            x[:, -1] = shuffle[s.site]
        if mode == "missing":
            return x, (~s.known).astype(float), np.ones_like(s.known)
        bound = .30 if mode == "wide" else .06
        y = s.y + (.03*s.X[:, -1]/math.log(2) if mode == "planted" else 0)
        return x, np.clip(y/bound, -1, 1), s.known

    a, y, known = design(train)
    b, z, seen = design(test)
    w = train.w * (train.block != omit)
    w = (w/w.sum())[known]
    a = a[known]
    penalty = np.eye(len(cols))*.01
    penalty[0, 0] = 0
    beta = np.linalg.solve((a.T*w) @ a + penalty, (a.T*w) @ y[known])
    pred = np.clip(b @ beta, 0 if mode == "missing" else -1, 1)
    loss = np.where(seen, (z-pred)**2, 0)
    return beta[-1], pred, loss


def details(train, test, history, context, full):
    slope, f, lf = full
    _, c, lc = context
    gain = lc-lf
    known = test.known
    w = test.w
    gains = [w @ (x[2]-lf) for x in (history, context)]
    bound = [w[~known] @ (c*c-f*f+sign*2*abs(c-f))[~known] for sign in (-1, 1)]
    print("loss H C F", *(f"{w @ x[2]:.9f}" for x in (history, context, full)),
          "H-F %.9f C-F %.9f" % tuple(gains))
    print("missing extremes %.9f %.9f" % tuple(gains[1]+bound))
    deleted = []
    for i, block in enumerate(train.blocks):
        delta = forecast(train, test, "C", omit=i)[2] - forecast(train, test, "F", omit=i)[2]
        deleted.append((w @ delta, block))
    print("omit train min %.9f %s max %.9f %s" % (*min(deleted), *max(deleted)))
    print("test block | calls | series | measured | C-F within | C-F without")
    for i, block in enumerate(test.blocks):
        k = test.block == i
        print(block, len(set(test.call[k])), k.sum(), known[k].sum(),
              "%.9f %.9f" % (np.average(gain[k], weights=w[k]), np.average(gain[~k], weights=w[~k])))
    for label, fn in (("loss", np.argmin), ("win", np.argmax)):
        i = fn(gain)
        print(label, test.names[i], "gap_s %.5f change %.5f C %.5f F %.5f" %
              (.15*math.exp(test.X[i, -1]), test.y[i], c[i]*.06, f[i]*.06))
    return min(gains) > 0 and slope > 0 and min(deleted)[0] > 0 and all(
        w[test.block != i] @ gain[test.block != i] > 0 for i in range(len(test.blocks)))


def run():
    after, earlier = load()
    refs, observed, gates = [], [], []
    for i in (0, 1):
        train, test = after[1-i], after[i]
        print("\nTrain", train.site, "test", test.site)
        fits = [forecast(train, test, m) for m in ("H", "C", "F")]
        refs.append(test.w @ fits[1][2])
        observed.append(refs[-1]-test.w @ fits[2][2])
        gates.append(details(train, test, *fits))
        for mode in ("main", "wide", "missing", "planted"):
            _, _, lc = forecast(train, test, "C", mode)
            slope, _, lf = forecast(train, test, "F", mode)
            print(mode, "x slope %.9f C %.9f F %.9f gain %.9f" %
                  (slope, test.w @ lc, test.w @ lf, test.w @ (lc-lf)))
        reduced = []
        for sample in (after, earlier):
            s, t = sample[1-i], sample[i]
            reduced.append(t.w @ (forecast(s, t, "R")[2]-forecast(s, t, "RX")[2]))
        print("reduced after %.9f earlier %.9f" % tuple(reduced))
        gates.append(reduced[0] > max(0, reduced[1]))
        print("movable calls", sum(len(idx) for idx in test.cells.values() if len(set(test.x[idx])) > 1),
              "of", len(test.keys))
    rng = np.random.default_rng(1062)
    draws = []
    for _ in range(999):
        shuffled = {s.site: s.shuffled(rng) for s in after}
        draws.append(min(refs[i]-t.w @ forecast(after[1-i], t, "F", shuffle=shuffled)[2]
                         for i, t in enumerate(after)))
    hits = int((np.array(draws) >= min(observed)).sum())
    print("\nJoint minimum %.9f, %d/999 shuffles at least as good" % (min(observed), hits))
    print("passes", all(gates) and hits < 50)


if __name__ == "__main__":
    run()
