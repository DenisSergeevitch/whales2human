"""T-170. Predict a detected stroke after a zero minute in S160W."""
import argparse
import hashlib
from bisect import bisect_right
from collections import Counter, defaultdict
from math import isfinite
from pathlib import Path
from typing import NamedTuple

import numpy as np
import rdata

SHA = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
PAIRS = {1: ("241a", "241b"), 3: ("244a", "245a"),
         8: ("255b", "255c"), 9: ("259a", "259b")}
SCALE = np.array([200, 50, 50, 5, 5, 1, 1, 200, 50, 1, 5, 5, 60])


class Minute(NamedTuple):
    row: int
    base: bool
    z: float
    strokes: float
    buzz: float

    def valid(self):
        return (self.base and isfinite(self.z) and self.buzz in (0, 1)
                and isfinite(self.strokes) and self.strokes >= 0)


class Case(NamedTuple):
    exp: int
    tag: str
    b: int
    a: int
    cue: int
    target: int
    features: tuple


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected pinned Supplementary_data.Rdata")
    data = rdata.read_rda(path)
    table = data["mtab"]
    tags = {tag: {} for pair in PAIRS.values() for tag in pair}
    for i, r in enumerate(table.itertuples(), 1):
        tag = r.ind.removeprefix("sw19_")
        if tag in tags:
            t = round(r.datetime * 10)  # tenths of a second
            if t in tags[tag] or abs(t - r.datetime*10) > .001:
                raise ValueError("Ambiguous timestamp")
            tags[tag][t] = Minute(i, data["fitBool_baseline"][i-1],
                                  r.depth_first, r.fluken, r.BUZZ_pres)
    print("archive", len(table), "paired", sum(map(len, tags.values())))
    return tags


def select(exp, tag, b, a):
    counts = Counter()
    times = sorted(a)
    for t, now in sorted(b.items()):
        if not now.base:
            counts["outside"] += 1
            continue
        if not isfinite(now.z) or now.z < 50:
            counts["depth"] += 1
            continue
        past = [b.get(t-600*i) for i in (1, 2, 3)]
        if not all(p and p.valid() for p in past):
            counts["history"] += 1
            continue
        last, prev, old = past
        if last.strokes:
            counts["active"] += 1
            continue
        j = bisect_right(times, t-900)-1
        if j < 0 or times[j] <= t-1500 or times[j]-600 not in a:
            counts["no_pair"] += 1
            continue
        s = times[j]
        cue, prior = a[s], a[s-600]
        if not cue.valid() or not prior.valid():
            counts["donor"] += 1
            continue
        if not isfinite(now.strokes) or now.strokes < 0:
            counts["missing"] += 1
            continue
        counts["used"] += 1
        x = (now.z, now.z-last.z, last.z-prev.z, prev.strokes, old.strokes,
             last.buzz, prev.buzz+old.buzz, cue.z, cue.z-prior.z, prior.buzz,
             prior.strokes, cue.strokes, (t-s-600)/10)
        yield Case(exp, tag, now.row, cue.row, int(cue.buzz), int(now.strokes > 0), x)
    print("eligibility", tag, len(b), dict(counts))


def forecast(rows, details):
    x = np.array([r.features for r in rows])
    experiments = np.array([r.exp for r in rows])
    locators = np.array([r.b for r in rows])
    flags = np.array([r.cue for r in rows])
    outcomes = np.array([r.target for r in rows])
    groups = defaultdict(list)
    if details:
        print("experiment,B,Brow,Arow,lead,flag,restart,base,risk,base_loss,cue_loss,shift_loss")
    for i, r in enumerate(rows):
        pool = np.flatnonzero(experiments != r.exp)
        if len(pool) < 25:
            print("abstain", r.b)
            continue
        distance = (abs(x[pool]-x[i])/SCALE).sum(axis=1)
        peers = pool[np.lexsort((locators[pool], distance))[:25]]
        p = outcomes[peers].mean()
        rates = np.clip(p + .1*(np.arange(2)-flags[peers].mean()), 0, 1)
        groups[r.tag].append((r, p, rates))
    for group in groups.values():
        n = len(group)
        total = sum(r.cue for r, _, _ in group)
        for r, p, rates in group:
            # Across nonzero rotations each other flag visits this row once.
            fraction = (total-r.cue)/(n-1) if n > 1 else r.cue
            loss = (rates-r.target)**2
            errors = ((p-r.target)**2, loss[r.cue],
                      (1-fraction)*loss[0]+fraction*loss[1])
            if details:
                print(r.exp, r.tag, r.b, r.a, r.features[-1], r.cue, r.target,
                      p, rates[r.cue], *errors, sep=",")
            yield r, errors


def report(label, rows):
    scores = []
    for exp in PAIRS:
        group = [(r, e) for r, e in rows if r.exp == exp]
        if not group:
            print(label, exp, "empty")
            continue
        scores.append(np.mean([e for _, e in group], axis=0))
        counts = Counter((r.cue, r.target) for r, _ in group)
        print(label, exp, len(group), dict(counts), scores[-1])
    if len(scores) == len(PAIRS):
        a = np.array(scores)
        print(label, "equal experiments", a.mean(axis=0))
        gain = a[:, 0]-a[:, 1]
        print(label, "omit", (gain.sum()-gain)/3)


def sample(tags):
    return [r for exp, pair in PAIRS.items() for b, a in (pair, pair[::-1])
             for r in select(exp, b, tags[b], tags[a])]


def diagnostics(tags, results):
    report("all", results)
    for first in (True, False):
        report("first" if first else "long",
               [(r, e) for r, e in results if bool(r.features[3]) == first])

    if not results:
        return

    # Post hoc attribution of gain, without refitting.
    by_exp = Counter(r.exp for r, _ in results)
    for flag in (0, 1):
        gain = sum((e[0]-e[1])/by_exp[r.exp] for r, e in results if r.cue == flag)
        print("contribution", flag, gain/len(by_exp))
    mixed = [np.mean([e for r, e in results if r.exp == k], axis=0)
             for k in by_exp if len({r.cue for r, _ in results if r.exp == k}) == 2]
    print("mixed experiments", len(mixed), np.mean(mixed, axis=0) if mixed else None)
    print("mixed directions", sorted(k for k in tags
          if len({r.cue for r, _ in results if r.tag == k}) == 2))
    print("worst B row", max(results, key=lambda item: item[1][1]-item[1][0])[0].b)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    tags = read(args.file)
    diagnostics(tags, list(forecast(sample(tags), args.details)))
