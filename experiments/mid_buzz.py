"""T-236. Changes in detected click rate during overlapping feeding buzzes."""
import csv
import hashlib
import io
import math
import sys
import zipfile
from bisect import bisect_right
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
from typing import NamedTuple

# Recording origins from #119, seconds UTC. Bounds use physical attachment.
ORIGIN = {"199a": 47147-7200, "199b": 52995-7200, "199c": 61032-7200,
          "182a": 61235-282, "182b": 62236, "186a": 61431, "186b": 83333+5}
SPAN = {"199": (61032-7200, 52995-7200+48600),
        "182": (62236, 108052), "186": (83333, 128792)}


class Bin(NamedTuple):
    row: str
    depth: float
    hz: float


class Trial(NamedTuple):
    time: int
    b: str
    a: str
    rows: tuple
    lead: int
    rise: bool
    own: bool
    slowing: bool
    past: float
    target: float

    @property
    def baseline(self):
        return self.past*(.75 if self.own else 1)

    def errors(self, flag):
        base = self.baseline
        return tuple(abs(x-self.target) for x in
                     (self.past, base, base*(.75 if flag else 1), base*.75))


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != (
            "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5"):
        raise ValueError("Expected original S101B Data Sheet 1")
    bins, marks = defaultdict(dict), defaultdict(list)
    with zipfile.ZipFile(path) as z:
        for name in ("btab", "ltab"):
            with z.open("IsojunnoMiller_2018_"+name+".csv") as f:
                for r in csv.DictReader(io.TextIOWrapper(f)):
                    k = r["ind"][5:]
                    if k not in ORIGIN or not r["ind"].startswith(("sw05_", "sw17_")):
                        continue
                    t = ORIGIN[k]*1000+round(1000*float(r["sfromtot"]))
                    width = round(1000*float(r["duration"]))
                    if name == "btab":
                        marks[k].append((t, t+width, r[""]))
                    elif width == 500:
                        assert t+500 not in bins[k]
                        depth, hz = (float(r[x]) if r[x] != "NA" else math.nan
                                     for x in ("depth", "clickrate"))
                        bins[k][t+500] = Bin(r[""], depth, hz)
    result = {}
    for k in ORIGIN:
        result[k] = [(start, key, {t: v for t, v in bins[k].items()
                                  if start+500 <= t <= end})
                     for start, end, key in sorted(marks[k])]
    return result


def rising(seq, t):
    rates = [seq[x].hz for x in range(t-1500, t+1, 500) if x in seq]
    if len(rates) == 4 and all(map(math.isfinite, rates)):
        return sum(rates[2:]) > sum(rates[:2])
    return None


def depth(seq, t):
    return [seq[x].depth for x in range(t-2000, t+1, 500)
            if x in seq and math.isfinite(seq[x].depth)]


def select(data, day, lag, shift, verbose):
    lo, hi = [s*1000 for s in SPAN[day]]
    tags = [k for k in data if k.startswith(day)]
    trials = []
    for k in tags:
        donors = defaultdict(list)
        for j in tags:
            if j == k:
                continue
            for _, a, seq in data[j]:
                for x in seq:
                    flag = rising(seq, x)
                    if flag is not None and lo+2000 <= x+shift <= hi:
                        donors[x+shift].append((a, seq[x].row, flag))
        ends = sorted(donors)
        counts = Counter()
        for start, b, seq in data[k]:
            reason = "no B history"
            for t in sorted(seq):
                if t < lo+2500 or t > hi:
                    continue
                past = depth(seq, t)
                own = rising(seq, t)
                if len(past) != 5 or own is None:
                    continue
                reason = "no A"
                i = bisect_right(ends, t-lag)-1
                if i < 0 or ends[i] <= max(start, t-lag-500):
                    continue
                u = ends[i]
                if len(donors[u]) != 1:
                    reason = "tie"
                    break
                a, row, flag = donors[u][0]
                future = depth(seq, t+2000)
                if t+2000 > hi or len(future) != 5:
                    reason = "missing follow-up"
                    break
                reason = "scored"
                slowing = abs(past[4]-past[2]) < abs(past[2]-past[0])
                rows = row, seq[t].row, seq[t+2000].row
                trials.append(Trial(t, b, a, rows, t-u, flag, own, slowing,
                                    abs(past[4]-past[0]), abs(future[4]-future[0])))
                break
            counts[reason] += 1
        if verbose:
            print(k, len(data[k]), counts)
    return sorted(trials)


def report(trials, details):
    losses = []
    for r in trials:
        peers = [x for x in trials if x.b.rsplit("_", 1)[0] == r.b.rsplit("_", 1)[0] and x != r]
        raw, base, cue, fixed = r.errors(r.rise)
        rotated = mean(r.errors(x.rise)[2] for x in peers) if peers else cue
        losses.append((raw, base, cue, fixed, rotated))
        if details:
            print("case", r.b, r.a, *r.rows, r.lead, int(r.rise), int(r.own),
                  int(r.slowing), r.past, r.target, base-cue)
    print(len(trials), len({r.a for r in trials}), sum(r.rise for r in trials),
          sum(r.slowing for r in trials), *(round(mean(x), 6) for x in zip(*losses)))


def diagnostics(trials):
    # The objective is piecewise linear. Its minimum occurs at a knot or endpoint.
    knots = {0., 1.}
    knots.update(r.target/r.baseline for r in trials
                 if r.rise and 0 < r.baseline and r.target < r.baseline)

    def loss(scale):
        return mean(abs(r.target-r.baseline*(scale if r.rise else 1)) for r in trials)

    scale = min(knots, key=lambda x: (loss(x), -x))
    changes = [r.errors(r.rise)[2]-r.errors(r.rise)[1] for r in trials]
    drops = [(sum(changes)-x)/(len(trials)-1) for x in changes]
    # Post hoc dependence check. A buzz can occur on either side of a pair.
    groups = {key: {key} for r in trials for key in (r.a, r.b)}
    for r in trials:
        merged = groups[r.a] | groups[r.b]
        for key in merged:
            groups[key] = merged
    components = set(map(frozenset, groups.values()))
    if len(components) > 1:
        leave = [mean(x for r, x in zip(trials, changes) if r.b not in g) for g in components]
        print("linked groups", len(components), "omit one", min(leave), max(leave))
    print("best in sample", scale, loss(scale), "drop one", min(drops), max(drops),
          "wins and losses", sum(x < 0 for x in changes), sum(x > 0 for x in changes))


if __name__ == "__main__":
    data = load(Path(sys.argv[1]))
    for day in SPAN:
        for lag, shift in ((2000, 0), (2000, -1000), (2000, 1000), (5000, 0)):
            primary = lag == 2000 and not shift
            trials = select(data, day, lag, shift, primary)
            print(day, lag, shift, end="\n" if primary and "--rows" in sys.argv else " ")
            report(trials, primary and "--rows" in sys.argv)
            if primary:
                diagnostics(trials)
                print(day, "first use", end=" ")
                report(sorted({r.a: r for r in reversed(trials)}.values()), False)
                print(day, "not slowing", end=" ")
                report([r for r in trials if not r.slowing], False)
