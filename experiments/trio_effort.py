"""T-372. Rank proportional ODBA changes on the two other tags."""
import argparse
import csv
import hashlib
import math
from collections import Counter, defaultdict
from itertools import groupby, product
from pathlib import Path
from statistics import mean
from typing import NamedTuple

SHA = "a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797"
START = {"a": 47147, "b": 52995, "c": 61032}


class Bin(NamedTuple):
    key: int
    z: float
    activity: float
    flag: int


class Case(NamedTuple):
    roles: str
    t: int
    keys: tuple
    features: tuple
    rank: float
    earlier: float
    ratios: tuple


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected S23 release")
    series = {k: {} for k in START}
    total = Counter()
    with path.open(newline="") as f:
        for r in csv.DictReader(f):
            if r["tagid"] not in {"sw05_199"+k for k in START}:
                continue
            tag = r["tagid"][-1]
            total[tag] += 1
            if r["experiment"] != "post SON 05":
                continue
            s = float(r["sfromtot"])
            t = START[tag]+round(s)
            assert abs(round(s)-s) < .001 and t not in series[tag]
            x = Bin(int(r[""]), float(r["depth"]), float(r["ODBA"]), int(r["buzz"]))
            assert x.flag in (0, 1) and x.activity > 0 and math.isfinite(x.activity+x.z)
            series[tag][t] = x
    for k, seq in series.items():
        assert list(seq) == sorted(seq) and all((t-START[k]) % 60 == 0 for t in seq)
        print("records", k, total[k], len(seq))
    return series


def rank(x, y):
    return .5 if x == y else float(x > y)


def cases(data, verbose=True):
    origin = {k: min(g) for k, g in data.items()}
    for a, seq in data.items():
        skip = Counter()
        for t, cue in seq.items():
            if t-60 not in seq:
                skip["prior A"] += 1
                continue
            if cue.z < 50:
                skip["A shallow"] += 1
                continue
            decision = t+90
            peers = []
            for b in sorted(set(data)-{a}):
                g = data[b]
                last = decision-60-(decision-origin[b]) % 60
                target = decision+(origin[b]-decision) % 60
                pre = t-60-(t-origin[b]) % 60
                if any(i not in g for i in range(pre-60, last+1, 60)):
                    skip["history"] += 1
                    break
                if any(i not in g for i in range(last+60, target+1, 60)):
                    skip["follow"] += 1
                    break
                x, y = g[last], g[last-60]
                peers.append((abs(x.z-cue.z), b, x, y, g[target], g[pre], g[pre-60]))
            if len(peers) != 2:
                continue
            if min(p[2].z for p in peers) < 50:
                skip["peer shallow"] += 1
                continue
            peers.sort()
            if peers[1][0]-peers[0][0] < 20:
                skip["margin"] += 1
                continue
            features = []
            for x, y in [(cue, seq[t-60])] + [p[2:4] for p in peers]:
                features.extend((x.z/200, (x.z-y.z)/50, math.log(x.activity)/.5))
            features.extend(p[3].flag for p in peers)
            features.extend(p[2].flag for p in peers)
            ratios = tuple(p[4].activity/p[2].activity for p in peers)
            early = [p[5].activity/p[6].activity for p in peers]
            keys = (cue.key, *(x.key for p in peers for x in p[2:]))
            skip["used"] += 1
            yield Case(a+peers[0][1]+peers[1][1], t, keys, tuple(features),
                       rank(*ratios), rank(*early), ratios)
        if verbose:
            print("selection", a, dict(skip))


def match(rows, data, shift=0, continuous=False):
    flags = {}
    for a, seq in data.items():
        runs = groupby(enumerate(seq), lambda x: x[1]-60*x[0] if continuous else 0)
        for _, run in runs:
            times = [t for i, t in run]
            for i, t in enumerate(times):
                flags[a, t] = seq[times[(i-shift) % len(times)]].flag
    groups = defaultdict(list)
    marks = []
    for r in rows:
        if flags[r.roles[0], r.t]:
            marks.append(r)
        else:
            groups[r.roles].append(r)
    pairs = []
    for m in marks:
        a = m.roles[0]

        def cost(c):
            d = sum(abs(x-y) for x, y in zip(m.features, c.features))
            d += abs(flags[a, m.t-60]-flags[a, c.t-60])
            return d, abs(m.t-c.t), c.t

        controls = [c for c in groups[m.roles] if 360 <= abs(m.t-c.t) <= 3600]
        if controls:
            pairs.append((m, min(controls, key=cost)))
    return marks, pairs


def score(pairs):
    return mean(m.rank-c.rank for m, c in pairs)


def report(label, marks, pairs):
    reuse = Counter(c for m, c in pairs)
    print(label, len(marks), sum(m.rank for m in marks), len(pairs),
          sum(m.rank for m, c in pairs), sum(c.rank for m, c in pairs),
          sum(m.earlier for m, c in pairs), sum(c.earlier for m, c in pairs),
          len(reuse), max(reuse.values(), default=0),
          Counter((m.rank, c.rank) for m, c in pairs))


def run(data, details):
    rows = list(cases(data))
    marks, pairs = match(rows, data)
    report("all", marks, pairs)
    for a in data:
        report(a, *match([r for r in rows if r.roles[0] == a], data))
    report("quiet", *match([r for r in rows if not any(r.features[-2:])], data))
    if details:
        for m, c in pairs:
            for label, r in (("cue", m), ("control", c)):
                print(label, r.roles, *r.keys, r.rank, r.earlier, *r.ratios)
    dropped = []
    for block in sorted({(r.t+90)//1800 for r in rows}):
        _, sub = match([r for r in rows if (r.t+90)//1800 != block], data)
        dropped.append((mean(m.rank for m, c in sub), score(sub)))
        if details:
            print("omit", block, len(sub), *dropped[-1])
    print("blocks", len(dropped), [(min(x), max(x)) for x in zip(*dropped)])
    for continuous in (False, True):
        rotations(rows, data, pairs, details, continuous)
    sensitivities(rows, data, pairs, details)


def sensitivities(rows, data, pairs, details):
    times = {v.key: t for seq in data.values() for t, v in seq.items()}
    close = [r for r in rows if abs(times[r.keys[3]]-times[r.keys[8]]) <= 30]
    report("close", *match(close, data))
    starts = [r for r in rows if not data[r.roles[0]][r.t].flag
              or not data[r.roles[0]][r.t-60].flag]
    report("start", *match(starts, data))
    grouped = defaultdict(list)
    for m, c in pairs:
        grouped[c].append(m.rank)
    print("unique", len(grouped), mean(map(mean, grouped.values())),
          mean(c.rank for c in grouped))
    results = []
    for b, c in product(range(-5, 6), repeat=2):
        delta = dict(a=0, b=b, c=c)
        shifted = {k: {t+delta[k]: v for t, v in seq.items()} for k, seq in data.items()}
        _, sub = match(list(cases(shifted, False)), shifted)
        results.append((len(sub), mean(m.rank for m, ctrl in sub)-.5, score(sub)))
        if details:
            print("clock", b, c, *results[-1])
    for name, values in zip(("count", "chance", "control"), zip(*results)):
        print("clock-range", name, min(values), max(values), sum(v > 0 for v in values),
              sum(v == 0 for v in values))
    print("both", sum(x > 0 and y > 0 for n, x, y in results))


def rotations(rows, data, pairs, details, continuous):
    shifts = []
    for k in range(-60, 61):
        if abs(k) >= 6:
            _, sub = match(rows, data, k, continuous)
            if sub:
                shifts.append(score(sub))
                if details:
                    print("offset", continuous, k, len(sub), shifts[-1])
    print("rotations", continuous, score(pairs), sum(x >= score(pairs) for x in shifts), len(shifts))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("path", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    run(read(args.path), args.details)
