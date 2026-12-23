"""T-367. Matched one-minute stroke reductions in S160W."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import groupby
from math import isfinite, prod
from pathlib import Path
from statistics import fmean
from typing import NamedTuple

import rdata

SHA = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
PAIRS = {1: ("241a", "241b"), 3: ("244a", "245a"),
         8: ("255b", "255c"), 9: ("259a", "259b")}
DEVICES = [("248b", "248a"), ("250a", "250b")]


class Minute(NamedTuple):
    key: int
    z: float
    f: float
    buzz: float
    base: bool

    def measured(self):
        return isfinite(self.z) and isfinite(self.f) and self.f >= 0

    def valid(self):
        return self.base and self.measured() and self.buzz in (0, 1)


def read(path):
    if sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected S160W Supplementary_data.Rdata")
    d = rdata.read_rda(path)
    tags = defaultdict(dict)
    for k, r in enumerate(d["mtab"].itertuples(), 1):
        tag = r.ind.removeprefix("sw19_")
        t = round(10*r.datetime)
        assert abs(t-10*r.datetime) < .001 and t not in tags[tag]
        tags[tag][t] = Minute(k, r.depth_first, r.fluken, r.BUZZ_pres,
                              d["fitBool_baseline"][k-1])
    print("archive", len(d["mtab"]))
    return tags


def reduction(seq, t):
    r, p = seq.get(t), seq.get(t-600)
    if r and p and r.measured() and p.measured() and r.z >= 50 and p.f >= 6:
        return int(2*r.f <= p.f)


def devices(tags):
    for b, a in DEVICES:
        counts = Counter()
        times = sorted(tags[a])
        for t in tags[b]:
            y = reduction(tags[b], t)
            if y is None:
                continue
            s = min(times, key=lambda x: (abs(x-t), x))
            if abs(s-t) > 300:
                counts["missing"] += 1
                continue
            z = reduction(tags[a], s)
            counts["ineligible" if z is None else str(y)+str(z)] += 1
        print("devices", b, sum(counts.values()), dict(counts))


class Case(NamedTuple):
    tag: str
    t: int
    b: int
    a: int
    y: int
    early: int
    stable: bool
    group: tuple
    extra: tuple
    s: int
    previous: float


def select(tag, b, a):
    counts = Counter()
    times = sorted(a)
    for t, r in sorted(b.items()):
        p, q = b.get(t-600), b.get(t-1200)
        if not r.base or not (p and q and p.base and q.base):
            counts["coverage"] += 1
        elif not isfinite(r.z) or r.z < 50:
            counts["depth"] += 1
        elif not (p.valid() and q.valid()):
            counts["history"] += 1
        elif p.f < 6:
            counts["inactive"] += 1
        elif not r.measured() or r.buzz not in (0, 1):
            counts["missing"] += 1
        else:
            i = bisect_right(times, t-900)-1
            if i < 0 or times[i] <= t-1500 or times[i]-600 not in a:
                counts["unpaired"] += 1
                continue
            s = times[i]
            u = a[s]
            if not (u.valid() and a[s-600].valid()):
                counts["donor"] += 1
                continue
            counts["eligible"] += 1
            yield Case(tag, t, r.key, u.key, int(2*r.f <= p.f), int(2*p.f <= q.f),
                       p.f >= q.f >= 6, (tag, p.f, p.buzz, r.z >= p.z, r.z//200),
                       (u.z//200, u.f//5), s, q.f)
    print("selection", tag, len(b), dict(counts))


def runs(seq):
    times = sorted(t for t, r in seq.items() if r.base)
    for _, g in groupby(enumerate(times), lambda x: x[1]-600*x[0]):
        yield [t for i, t in g]


def arms(groups, offset):
    out = []
    for cases, seq in groups:
        flags = {t: seq[run[(i-offset) % len(run)]].buzz
                 for run in runs(seq) for i, t in enumerate(run)}
        out.extend((r, int(flags[r.s])) for r in cases
                   if flags[r.s-600] == 0 and flags[r.s] in (0, 1))
    return out


def score(rows, mode="", label="", details=False):
    def key(r):
        return r.group + (r.extra if mode == "caller" else ())

    ctrl = defaultdict(list)
    cues = []
    for r, flag in rows:
        if mode == "stable" and not r.stable:
            continue
        if flag:
            cues.append(r)
        else:
            ctrl[key(r)].append(r)
    pairs = []
    for r in cues:
        c = [v for v in ctrl[key(r)] if abs(v.t-r.t) >= 3000
             and (mode != "hour" or abs(v.t-r.t) <= 36000)]
        if c:
            pairs.append((r, c))
            if details:
                print("match", r.tag, r.b, r.a, r.y, sum(v.y for v in c),
                      *(v.b for v in c))
    if not pairs:
        if label:
            print(label, "empty")
        return None
    hit = sum(r.y for r, c in pairs)
    control = fmean(fmean(v.y for v in c) for r, c in pairs)
    diff = hit/len(pairs)-control
    if label:
        earlier = fmean(r.early-fmean(v.early for v in c) for r, c in pairs)
        reuse = Counter(v for r, c in pairs for v in c)
        print(label, len(rows), len(cues), len(pairs), hit, control, diff, earlier,
              len(reuse), max(reuse.values()), hit+sum(v.y for v in reuse))
    return diff


def support(e, rows):
    controls = [v for v, flag in rows if not flag]
    stages = Counter()
    matched = []
    for r, flag in rows:
        if flag:
            group = [v for v in controls if abs(v.t-r.t) >= 3000]
            for i in range(1, 6):
                group = [v for v in group if v.group[:i] == r.group[:i]]
                stages[i] += bool(group)
            if group:
                matched.append((r, group))
    both = {v for r, g in matched for v in [r, *g]}
    print(e, "support", *stages.values(), sum(v.early for v in both),
          max(v.previous for v in both),
          fmean(r.previous > r.group[1] for r, g in matched),
          fmean(fmean(v.previous > v.group[1] for v in g) for r, g in matched))


def experiment(e, pair, tags, details):
    groups = [(list(select(b, tags[b], tags[a])), tags[a])
              for b, a in (pair, pair[::-1])]
    rows = arms(groups, 0)
    support(e, rows)
    obs = score(rows, label=str(e)+" primary", details=details)
    for tag in pair:
        score([(r, f) for r, f in rows if r.tag == tag], label=tag)
    for mode in ("caller", "hour", "stable"):
        score(rows, mode, str(e)+" "+mode)
    blocks = {r.t//6000 for r, f in rows}
    drops = [score([(r, f) for r, f in rows if r.t//6000 != block])
             for block in blocks]
    kept = [v for v in drops if v is not None]
    print(e, "drops", len(blocks), len(kept), min(kept, default=None), max(kept, default=None))
    shifts = []
    for k in range(-30, 31):
        if abs(k) >= 5:
            v = score(arms(groups, k))
            if details:
                print("offset", e, k, v)
            if v is not None:
                shifts.append(v)
    print(e, "rotations", len(shifts), sum(v >= obs-1e-12 for v in shifts))
    return obs, shifts


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("path", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    data = read(args.path)
    devices(data)
    results = [experiment(e, p, data, args.details) for e, p in PAIRS.items()]
    actual = sum(v for v, _ in results)
    a, b, c, d = [x for _, x in results]
    right = sorted(x+y for x in c for y in d)
    n = sum(len(right)-bisect_left(right, actual-x-y-1e-12) for x in a for y in b)
    print("joint", actual/4, n, prod(len(x) for _, x in results))
