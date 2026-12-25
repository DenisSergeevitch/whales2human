"""T-181. Compare S23 minute flags with S101B starts and transfer from S160W."""
import argparse
import csv
import hashlib
import io
import math
import zipfile
from collections import Counter, defaultdict
from itertools import permutations
from pathlib import Path
from statistics import mean
from typing import NamedTuple

import rdata

MIN = 60000
START = {"199a": 47147, "199b": 52995, "199c": 61032}
PAIRS = {1: ("241a", "241b"), 3: ("244a", "245a"),
         8: ("255b", "255c"), 9: ("259a", "259b")}
HASHES = ("a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797",
          "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5",
          "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8")


class Minute(NamedTuple):
    row: int
    phase: bool
    depth: float
    flag: float
    effort: float = 0


class Case(NamedTuple):
    exp: int
    b: str
    a: str
    row: int
    donor: int
    cue: int
    gap: int
    features: tuple


def crosswalk(path, archive, details):
    marks = defaultdict(list)
    with zipfile.ZipFile(archive) as z, z.open("IsojunnoMiller_2018_btab.csv") as f:
        for r in csv.DictReader(io.TextIOWrapper(f)):
            k = r["ind"].removeprefix("sw05_")
            if k in START:
                t = round(float(r["sfromtot"])*1000)
                marks[k].append((t, t+round(float(r["duration"])*1000), r[""]))
    flags, starts = defaultdict(dict), defaultdict(dict)
    with path.open(newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            k = r["tagid"].removeprefix("sw05_")
            if k not in START:
                continue
            t = round(float(r["sfromtot"])*1000)
            s = t+1000*START[k]
            assert s not in flags[k] and r["buzz"] in ("0", "1")
            m = Minute(i, r["experiment"] == "post SON 05", float(r["depth"]), int(r["buzz"]))
            flags[k][s] = m
            starts[k][s] = m._replace(flag=int(any(t <= x < t+MIN for x, _, _ in marks[k])))
    for k, series in flags.items():
        counts = Counter()
        interior = Counter()
        covered = 0
        for s, m in series.items():
            t = s-1000*START[k]
            hits = [(x, y, name) for x, y, name in marks[k] if x < t+MIN and y > t]
            covered += sum(x >= t for x, _, _ in hits)
            onset = starts[k][s].flag
            counts[m.flag, onset, int(bool(hits))] += 1
            if details and (m.flag != onset or bool(hits) != onset):
                print("bin", k, m.row, t, m.flag, onset, hits)
            if s-MIN in series and s+MIN in series:
                interior["n"] += 1
                for j in (-1, 0, 1):
                    interior[j] += int(m.flag != starts[k][s+j*MIN].flag)
        print("archive", k, len(series), len(marks[k]), covered, dict(counts), dict(interior))
    return flags, starts


def training(path):
    d = rdata.read_rda(path)
    tags = {k: {} for pair in PAIRS.values() for k in pair}
    for i, r in enumerate(d["mtab"].itertuples(), 1):
        k = r.ind.removeprefix("sw19_")
        if k in tags:
            t = round(r.datetime*1000)
            assert t not in tags[k]
            tags[k][t] = Minute(i, d["fitBool_baseline"][i-1], r.depth_first,
                                r.BUZZ_pres, r.fluken)
    return [q for exp, pair in PAIRS.items() for b, a in permutations(pair)
            for q in select("train", tags, b, a, exp)]


def valid(rows):
    return all(m and m.phase and m.flag in (0, 1) for m in rows)


def select(label, tags, b, a, exp=0):
    own, other = tags[b], tags[a]
    origin = min(other)
    assert all((s-origin) % MIN == 0 for s in other)
    count = Counter()
    for t, now in sorted(own.items()):
        past = [own.get(t-j*MIN) for j in (3, 2, 1)]
        s = origin + ((t-150000-origin)//MIN)*MIN
        pair = [other.get(s-MIN), other.get(s)]
        if not valid(past):
            count["B history"] += 1
        elif not past[-1].flag:
            count["no B"] += 1
        elif not valid(pair):
            count["A coverage"] += 1
        elif not pair[0].flag:
            count["no A"] += 1
        elif not math.isfinite(now.depth) or not all(
                math.isfinite(m.depth) and math.isfinite(m.effort) for m in past+pair):
            count["fields"] += 1
        elif not valid([now, own.get(t+MIN)]):
            count["follow"] += 1
        else:
            old, prev, last = past
            prior, cue = pair
            count["used"] += 1
            yield Case(exp, b, a, now.row, cue.row, int(not cue.flag),
                       int(not (now.flag or own[t+MIN].flag)),
                       (now.depth, cue.depth, now.depth-last.depth, last.depth-prev.depth,
                        cue.depth-prior.depth, old.flag, prev.flag))
    print(label, b, a, len(own), dict(count))


def score(label, cases, train, details):
    groups = defaultdict(list)
    for q in cases:
        def distance(r):
            return (sum(abs(x-y)/w for x, y, w in
                        zip(q.features, r.features, (200, 200, 50, 50, 50, 1, 1))), r.row)
        peers = sorted((r for r in train if r.exp != q.exp), key=distance)[:25]
        assert len(peers) == 25
        p = mean(r.gap for r in peers)
        ref = mean(r.cue for r in peers)
        risks = [min(1, max(0, p+.1*(c-ref))) for c in (0, 1)]
        groups[q.b, q.a].append((q, p, risks))
    rows = {}
    for group in groups.values():
        for q, p, risks in group:
            losses = [(u-q.gap)**2 for u in risks]
            rotation = [losses[r.cue] for r, _, _ in group if r.row != q.row]
            errors = ((p-q.gap)**2, losses[q.cue], mean(rotation or [losses[q.cue]]))
            rows[q.b, q.a, q.row] = (q, errors)
            if details:
                print("case", label, *q[:-1], int(q.features[-1]), p, risks[q.cue], *errors)
    return rows


def report(label, rows, expected):
    groups = defaultdict(list)
    for q, e in rows:
        groups[q.exp or q.b].append((q, e))
    scores = []
    for k in expected:
        block = groups[k]
        if not block:
            print(label, k, "empty")
            continue
        scores.append([mean(c) for c in zip(*(e for _, e in block))])
        print(label, k, len(block), dict(Counter((q.cue, q.gap) for q, _ in block)),
              *scores[-1])
    if len(scores) == len(expected):
        gains = [h-c for h, c, _ in scores]
        print(label, "mean", *map(mean, zip(*scores)), "omit",
              *((sum(gains)-v)/(len(gains)-1) for v in gains))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", type=Path, nargs=3, metavar="INPUT")
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    for path, digest in zip(args.files, HASHES):
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError("Expected S23 CSV, S101B ZIP and S160W Rdata in order")
    flags, starts = crosswalk(*args.files[:2], args.details)
    train = training(args.files[2])
    report("2019", score("2019", train, train, args.details).values(), PAIRS)
    results = {}
    for label, tags in (("flags", flags), ("starts", starts)):
        cases = [q for b, a in permutations(START, 2) for q in select(label, tags, b, a)]
        rows = score(label, cases, train, args.details)
        results[label] = rows
        report(label, rows.values(), START)
        report(label+" guard", [(q, e) for q, e in rows.values() if q.features[-1]], START)
    x, y = results.values()
    common = x.keys() & y.keys()
    print("common", len(common), "cue changes", sum(x[k][0].cue != y[k][0].cue for k in common),
          "outcome changes", sum(x[k][0].gap != y[k][0].gap for k in common))
    for label, rows in results.items():
        report(label+" common", [rows[k] for k in sorted(common)], START)

    # Post hoc sensitivity. Rebuild eligibility before each comparison.
    changes = [(k, s) for k in flags for s in flags[k]
               if flags[k][s].flag != starts[k][s].flag]
    for change in changes + [None]:
        tags = {k: dict(series) for k, series in flags.items()}
        if change:
            k, s = change
            label = "swap"+str(flags[k][s].row)
            tags[k][s] = starts[k][s]
        else:
            label = "masked"
            for k, s in changes:
                tags[k][s] = flags[k][s]._replace(phase=False)
        cases = [q for b, a in permutations(START, 2) for q in select(label, tags, b, a)]
        rows = score(label, cases, train, args.details)
        report(label, rows.values(), START)
        report(label+" guard", [(q, e) for q, e in rows.values() if q.features[-1]], START)
        if args.details:
            for key in sorted(rows.keys() | x.keys()):
                if key not in rows or key not in x or rows[key][0] != x[key][0]:
                    print("changed", label, *key, "kept" if key in rows else "removed")
