"""T-340. Does the simultaneous tag beat nonconcurrent matched donors?"""
import csv
import hashlib
import math
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from datetime import datetime
from itertools import pairwise
from pathlib import Path
from statistics import mean
from typing import NamedTuple

import numpy as np
import rdata

AZ = "48c17b4e8dc413f1158f98934f13f17986e67b4586e1002bf1a426cf0bfbbd54"
NO = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
PAIRS = {1: ("241a", "241b"), 3: ("244a", "245a"),
         8: ("255b", "255c"), 9: ("259a", "259b")}


def check(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(path)


def azores(path):
    check(path, AZ)
    table = list(csv.DictReader(path.read_text(encoding="utf8").split("*/")[1]
                                .strip().splitlines(), delimiter="\t"))
    minutes = []
    dates = defaultdict(set)
    for i, r in enumerate(table, 1):
        if r["DDU [s]"] != "60":
            continue
        t = datetime.fromisoformat(r["Date/Time"])
        who = int(r["Spec ID"])
        dates[t.date()].add(who)
        minutes.append((who, r["Dive no"], t, float(r["Dive depth [m]"]),
                        int(r["Dive no buzzes [#]"]), i))
    assert all(len(s) == 1 for s in dates.values())
    data = []
    for p, q in pairwise(minutes):
        if p[:2] != q[:2] or (q[2]-p[2]).total_seconds() != 60:
            continue
        if min(p[4], q[4]) >= 0 and all(math.isfinite(m[3]) for m in (p, q)):
            data.append((q[0], q[5], q[3], q[3]-p[3], p[4] > 0, q[4] > 0))
    print("Azores", len(table), len(minutes), len(data), sum(x[-1] for x in data))
    return np.array(data).T


class Minute(NamedTuple):
    row: int
    base: bool
    z: float
    flag: float

    def valid(self):
        return self.base and math.isfinite(self.z)


def norway(path):
    check(path, NO)
    data = rdata.read_rda(path)
    tags = {k: {} for pair in PAIRS.values() for k in pair}
    for i, r in enumerate(data["mtab"].itertuples(), 1):
        k = r.ind.removeprefix("sw19_")
        if k in tags:
            t = round(r.datetime*10)
            assert t not in tags[k] and abs(r.datetime*10-t) < .001
            tags[k][t] = Minute(i, data["fitBool_baseline"][i-1], r.depth_first, r.BUZZ_pres)
    print("Norway", len(data["mtab"]), sum(map(len, tags.values())))
    return tags


class Trial(NamedTuple):
    tag: str
    b: int
    a: int
    lead: float
    moving: bool
    y: int
    p: float
    flag: int
    matches: dict
    context: tuple
    history: tuple
    block: int


def select(tag, b, a, external):
    counts = Counter()
    times = sorted(a)
    who, row, z, move, old, flag = external
    for t, now in sorted(b.items()):
        if not now.valid() or now.z < 50:
            counts["current"] += 1
            continue
        past = [b.get(t-600*i) for i in range(1, 6)]
        if not all(m and m.valid() and m.flag in (0, 1) for m in past):
            counts["history"] += 1
            continue
        if now.flag not in (0, 1):
            counts["missing"] += 1
            continue
        j = bisect_right(times, t-900)-1
        if j < 0 or times[j] <= t-1500:
            counts["no A"] += 1
            continue
        s = times[j]
        p, q, r = (a.get(s+dt) for dt in (-600, 0, 600))
        if not (p and r and p.valid() and q.valid() and r.valid()
                and p.flag in (0, 1) and q.flag in (0, 1)):
            counts["invalid A"] += 1
            continue
        context = ((q.z+r.z)/2, (r.z-p.z)/2, p.flag)
        dz = abs(z-context[0])/100
        dv = abs(move-context[1])/30
        radius = np.maximum(dz, dv)
        idx = np.flatnonzero((old == p.flag) & (radius <= 1))
        cost = dz[idx]**2 + dv[idx]**2
        # Keep separate minima because the tighter rectangle can change the winner.
        matches = {limit: {} for limit in (1, .5)}
        for i in idx[np.argsort(cost, kind="stable")]:
            for limit, group in matches.items():
                if radius[i] <= limit:
                    group.setdefault(int(who[i]), (int(row[i]), int(flag[i])))
        counts["available"] += 1
        history = (now.z/200, (now.z-past[0].z)/50, (past[0].z-past[1].z)/50,
                   *(m.flag for m in past))
        yield Trial(tag, now.row, q.row, (t-s-600)/10, abs(now.z-past[0].z) > 30,
                    int(now.flag), (1+sum(m.flag for m in past))/7, int(q.flag), matches,
                    context, history, t//6000)
    print("selection", tag, len(b), dict(counts))


def sample(rows, limit=1, omit=None):
    for r in rows:
        group = [v for k, v in r.matches[limit].items() if k != omit]
        if len(group) >= 3:
            yield r, mean(v[1] for v in group)


def score(label, cases):
    n = len(cases)
    if not n:
        print(label, "empty")
        return
    by = defaultdict(list)
    for r, q in cases:
        by[r.tag].append(q)
    totals = Counter(r.tag for r, q in cases if r.flag)
    rates = {k: mean(v) for k, v in by.items()}
    losses = []
    for r, q in cases:
        size = len(by[r.tag])
        rotated = (totals[r.tag]-r.flag)/(size-1) if size > 1 else r.flag
        base = (r.p-r.y)**2
        delta = (r.p+.05-r.y)**2-base
        losses.append([base+u*delta for u in (0, r.flag, q, 1, rotated, rates[r.tag])])
    result = np.mean(losses, axis=0)
    print(label, n, sum(r.y for r, _ in cases), sum(r.flag for r, _ in cases),
          round(sum(q for _, q in cases), 4), *result.round(8), round(result[2]-result[1], 8))
    return result


def local_pool(tags, exclude):
    rows = []
    for k, seq in tags.items():
        if k in exclude:
            continue
        for s, q in seq.items():
            p, r = seq.get(s-600), seq.get(s+600)
            if (p and r and p.valid() and q.valid() and r.valid()
                    and p.flag in (0, 1) and q.flag in (0, 1)):
                rows.append((k, q.row, (q.z+r.z)/2, (r.z-p.z)/2, p.flag, q.flag))
    return list(zip(*sorted(rows)))


def challenge(tags, primary):
    for e, cases in primary.items():
        names, ids, depth, move, prior, flags = local_pool(tags, PAIRS[e])
        z, v, old = map(np.array, (depth, move, prior))
        train = [r for j, seq in primary.items() if j != e for r, _ in seq]
        x = np.array([r.history for r in train])
        loc = np.array([r.b for r in train])
        groups = defaultdict(list)
        for r, _ in cases:
            groups[r.tag, r.block].append(r.flag)
        timing, stronger, common = [], [], []
        for r, q in cases:
            def losses(p, controls):
                base = (p-r.y)**2
                delta = (min(1, p+.05)-r.y)**2-base
                return [base, base+r.flag*delta, base+q*delta, base+controls*delta]

            rate = mean(groups[r.tag, r.block])
            timing.append(losses(r.p, rate))
            distance = ((x-r.history)**2).sum(axis=1)
            peers = np.lexsort((loc, distance))[:50]
            stronger.append(losses(mean(train[i].y for i in peers), rate))
            dz, dv = abs(z-r.context[0])/100, abs(v-r.context[1])/30
            valid = np.flatnonzero((old == r.context[2]) & (dz <= 1) & (dv <= 1))
            nearest = {}
            for i in valid[np.argsort(dz[valid]**2+dv[valid]**2, kind="stable")]:
                nearest.setdefault(names[i], flags[i])
            if len(nearest) >= 3:
                common.append(losses(r.p, mean(nearest.values())))
        for name, scores in (("Norway", common), ("blocks", timing), ("neighbors", stronger)):
            print(name, e, len(scores), *np.mean(scores, axis=0).round(8))


def main(archive, tab, details):
    external, tags = azores(tab), norway(archive)
    replay(external, tags, details)


def replay(external, tags, details):
    results = []
    primary = {}
    for e, pair in PAIRS.items():
        rows = [r for k in (0, 1) for r in select(pair[k], tags[pair[k]], tags[pair[1-k]], external)]
        cases = list(sample(rows))
        primary[e] = cases
        result = score(f"pair{e}", cases)
        results.append(result)
        used = Counter(i for r, _ in cases for i, f in r.matches[1].values())
        print("reuse", e, sum(used.values()), len(used), max(used.values()))
        for flag in (0, 1):
            diff = [(r, q) for r, q in cases if r.flag == flag and r.flag != q]
            score(f"diff{e}-{flag}", diff)
            score(f"movement{e}-{flag}", [(r, q) for r, q in cases if r.moving == flag])
        score(f"tight{e}", list(sample(rows, .5)))
        for i in sorted(set(map(int, external[0]))):
            score(f"omit{e}-{i}", list(sample(rows, omit=i)))
        if details:
            for r, q in cases:
                print("trial", e, r.tag, r.b, r.a, r.lead, int(r.moving), r.y, r.p, r.flag,
                      *(f"{k}/{i}/{f}" for k, (i, f) in sorted(r.matches[1].items())))
    print("equal", *np.mean(results, axis=0).round(8))
    print("drop", *(round(mean(r[2]-r[1] for j, r in enumerate(results) if i != j), 8)
                    for i in range(len(results))))
    challenge(tags, primary)
    return primary


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]), "--rows" in sys.argv)
