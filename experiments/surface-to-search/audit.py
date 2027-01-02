"""T-3751. Run with retag.csv clall.txt S06. Only aggregate outputs."""
import csv
import os
import sys
from collections import Counter, defaultdict
from itertools import permutations
from math import floor
from pathlib import Path
from statistics import mean

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
os.environ["S06_REPAIR"] = "faults,end,compass"
sys.path.insert(0, str(ROOT / "partner-coda-first-click"))
import lib  # noqa: E402

CLOCK = {"119a": 0, "119b": 1870.17, "061b": 0, "061c": 3833.84,
         "078a": 0, "078b": 1224.22, "078c": 2466.84,
         "090a": 0, "090b": 1449.72, "091a": 0, "091b": 2000.24}
SHIFTS = [s * d for d in (1, 300, 600, 900, 1200, 1500, 1800) for s in (-1, 1)]


def gaps(k, start, end):
    i, j = k.searchsorted([start, end])
    d = np.diff(k[i:j])
    return int(np.count_nonzero((d > .25) & (d <= 2)))


class Record:
    def __init__(self, name, z, k, codas):
        self.name, self.offset = name, CLOCK[name]
        self.z, self.k, self.codas = z, np.unique(k), codas
        self.own = [c for c in codas if c["focal"] == 1]
        self.cross = np.flatnonzero((z[:-1] <= 10) & (z[1:] > 10))
        self.start = np.maximum.accumulate(np.where(z > 10, -1, np.arange(len(z))))
        self.start[~np.isin(self.start, self.cross)] = -1
        self.worn_clicks = self.k[(self.k >= 0) & (self.k < len(z))]
        self.worn_clicks = self.worn_clicks[np.isfinite(z[self.worn_clicks.astype(int)])]

    def worn(self, i, j):
        return 0 <= i < j <= len(self.z) and np.isfinite(self.z[i:j]).all()

    def surface(self, c):
        i, j = floor(c["start"]), floor(c["end"]) + 1
        return (3 <= c["n"] <= 41 and min(c["icis"]) >= .015
                and 0 < c["end"] - c["start"] <= 5 and self.worn(i, j)
                and max(self.z[i:j]) <= 10)

    def deep(self, t):
        return self.z[t-10] >= 200 and self.z[t-1] >= 200

    def searching(self, t):
        return (self.worn(t-70, t) and self.deep(t) and self.start[t-1] >= 0
                and gaps(self.k, t-40, t-10) >= 20)

    def listing(self, c, offset, t):
        near = [r for r in self.codas if r["start"] < t
                and abs(r["start"] - (c["start"] + offset)) <= 2]
        linked = (len(near) == 1 and near[0]["end"] < t and near[0]["focal"] == 0
                  and near[0]["n"] == c["n"]
                  and max(abs(near[0]["icis"] - c["icis"])) <= .005)
        return bool(near), bool(linked)

    def complete(self, t):
        return self.worn(t, t+30) and np.any(self.worn_clicks >= t+30)

    def changes(self, t):
        p = gaps(self.k, t-40, t-10)
        return gaps(self.k, t, t+30) - p, p - gaps(self.k, t-70, t-40)

    def controls(self, t, a, offset):
        s = self.start[t-1]
        for x in self.cross:
            u = int(x + t - s)
            if x == s or not self.searching(u) or self.start[u-1] != x:
                continue
            if (abs(self.z[t-1] - self.z[u-1]) > 100
                    or abs((self.z[t-1] - self.z[t-31]) - (self.z[u-1] - self.z[u-31])) > 15
                    or abs(gaps(self.k, t-40, t-10) - gaps(self.k, u-40, u-10)) > 10):
                continue
            i = floor(u - 5 - offset)
            same = (a.worn(i, i+1) and a.z[i] <= 10
                    and not any(u-40 <= c["end"] + offset < u for c in a.own))
            yield u, same


def load(table, clicks, folder):
    spans = ROOT / "behaviour-labels/deployments.csv"
    assert lib.sha(spans) == "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"
    with spans.open() as f:
        wear = {r["tag"]: (int(r["on_whale_s"]), int(r["off_whale_s"])) for r in csv.DictReader(f)}
    codas, k = lib.codas(table), lib.clicks(clicks, CLOCK)
    records = {}
    for name in CLOCK:
        lib.check_prh(folder, name)
        first, end = wear[lib.full(name)]
        z = lib.depth(folder, name)[:end]
        z[:max(first, 6503 if name == "091a" else 0)] = np.nan
        records[name] = Record(name, z, k[name], codas.get(name, []))
    return records


def pair(a, b, shifts, results):
    offset = a.offset - b.offset
    date = a.name[:3]
    counts = Counter(own=len(a.own))
    first = {"projected": {}, "linked": {}}
    for t in range(70, len(b.z)+1, 10):
        i = floor(t-5-offset)
        if b.searching(t):
            counts["grid"] += 1
            if a.worn(i, i+1) and a.z[i] <= 10:
                counts["joint"] += 1
    for c in a.own:
        if not a.surface(c):
            continue
        counts["surface"] += 1
        t = floor(c["end"] + offset) + 4
        if not b.worn(t-70, t):
            continue
        counts["history"] += 1
        search = b.searching(t)
        for shift in SHIFTS:
            u = t + shift
            if b.worn(u-70, u):
                shifts[date][shift] += [1, int(search), int(b.searching(u))]
        any_mark, linked = b.listing(c, offset, t)
        if not b.deep(t):
            counts["other_any"] += any_mark
            counts["other_link"] += linked
            continue
        counts["deep"] += 1
        counts["any"] += any_mark
        counts["link"] += linked
        if search:
            counts["search"] += 1
            counts["search_link"] += linked
            for key, keep in first.items():
                if key == "projected" or linked:
                    s = b.start[t-1]
                    keep[s] = min(t, keep.get(s, t))
    for key, keep in first.items():
        for s, t in keep.items():
            counts[key + "_dives"] += 1
            results[key].append((a, b, t))
    return counts


def contrast(events):
    by_date = defaultdict(list)
    for a, b, t in events:
        offset = a.offset - b.offset
        controls = list(b.controls(t, a, offset))
        # A click at the decision boundary or any replacement of the
        # subsequent click list must leave the eligibility screen unchanged.
        original = b.k
        b.k = np.append(original[original < t], [t, t + .5])
        assert b.searching(t)
        b.k = original
        overlap = np.any((a.k + offset >= t-40) & (a.k + offset < t+30))
        obs = b.changes(t) if b.complete(t) else None
        print(a.name, b.name, "D,L", obs, "A clicks", bool(overlap))
        for mode in ("age", "company"):
            eligible = [u for u, same in controls if mode == "age" or same]
            vals = [b.changes(u) for u in eligible if b.complete(u)]
            print(mode, "controls, complete", len(eligible), len(vals))
            if vals and obs:
                by_date[mode, a.name[:3]].append(obs - np.mean(vals, axis=0))
    for mode in ("age", "company"):
        estimates = []
        for (m, date), diffs in by_date.items():
            if m == mode:
                estimates.append(np.mean(diffs, axis=0))
                print(mode, date, len(diffs), "excess D,L", estimates[-1])
        if estimates:
            print(mode, "mean", np.mean(estimates, axis=0))
        if len(estimates) > 1:
            loo = [np.mean(np.delete(estimates, i, axis=0), axis=0) for i in range(len(estimates))]
            print(mode, "deletion range", np.min(loo, axis=0), np.max(loo, axis=0))


def main(*paths):
    records = load(*paths)
    shifts = {d: {s: np.zeros(3, dtype=int) for s in SHIFTS} for d in dict.fromkeys(n[:3] for n in CLOCK)}
    results = defaultdict(list)
    total, dates = Counter(), Counter()
    cols = ("own surface history deep any link search search_link projected_dives linked_dives "
            "other_any other_link grid joint").split()
    print("A B", *cols)
    for a, b in permutations(records.values(), 2):
        if a.name[:3] != b.name[:3] or a.name == "061c":
            continue
        c = pair(a, b, shifts, results)
        print(a.name, b.name, *(c[k] for k in cols))
        total.update(c)
        dates[a.name[:3]] += c["search"]
    print("sum", *(total[k] for k in cols))
    drop = max(dates, key=dates.get)
    print("shift common true displaced | without", drop)
    for s in SHIFTS:
        print(s, *sum(d[s] for d in shifts.values()), *sum(d[s] for name, d in shifts.items() if name != drop))
    for key in ("projected", "linked"):
        events = results[key]
        print(key, len(events), "distinct B dives", len({(b.name, b.start[t-1]) for a, b, t in events}))
        contrast(events)


if __name__ == "__main__":
    main(*sys.argv[1:])
