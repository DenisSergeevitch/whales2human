"""T-175. Two-minute gaps in marked buzz starts, using S160W."""
import argparse
import hashlib
from collections import Counter, defaultdict
from math import isfinite
from pathlib import Path
from statistics import mean
from typing import NamedTuple

import rdata

SHA = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
PAIRS = {1: ("241a", "241b"), 3: ("244a", "245a"),
         8: ("255b", "255c"), 9: ("259a", "259b")}
SCALES = (200, 200, 50, 50, 50, 5, 5, 5, 1, 1)


class Case(NamedTuple):
    exp: int
    b: str
    row: int
    donor: int
    lead: float
    cue: int
    target: int
    later: int | None
    features: tuple


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Wrong S160W input")
    data = rdata.read_rda(path)
    table = data["mtab"]
    base = data["fitBool_baseline"]
    records = {k: {} for pair in PAIRS.values() for k in pair}
    for i, row in enumerate(table.itertuples(), 1):
        k = row.ind.removeprefix("sw19_")
        if k in records:
            t = round(row.datetime*10)
            if abs(t-row.datetime*10) > .001 or t in records[k]:
                raise ValueError("Ambiguous timestamp")
            records[k][t] = (i, row, bool(base[i-1]))
    print("archive", len(table), "selected", sum(map(len, records.values())))
    return records


def window(series, start, n):
    rows = []
    for j in range(n):
        item = series.get(start+600*j)
        if not item or not item[2] or item[1].BUZZ_pres not in (0, 1):
            return None
        rows.append(item[1])
    return rows


def select(exp, key, b, a):
    counts = Counter()
    origin = min(a)
    if any((s-origin) % 600 for s in a):
        raise ValueError("Unexpected tag clock")
    for t in sorted(b):
        past = window(b, t-1800, 3)
        if not past:
            counts["B history"] += 1
            continue
        old, prev, last = past
        if not last.BUZZ_pres:
            counts["no B start"] += 1
            continue
        # GMT in tenths of seconds. Use the scheduled bin, never backfill.
        s = origin + ((t-1500-origin)//600)*600
        donor = window(a, s-600, 2)
        if not donor:
            counts["A coverage"] += 1
            continue
        prior, cue = donor
        if not prior.BUZZ_pres:
            counts["no prior A"] += 1
            continue
        z = b[t][1].depth_first
        if not isfinite(z) or not all(isfinite(r.depth_first) and isfinite(r.fluken)
                                      for r in past+donor):
            counts["fields"] += 1
            continue
        follow = window(b, t, 2)
        if not follow:
            counts["follow-up"] += 1
            continue
        features = (z, cue.depth_first, z-last.depth_first,
                    last.depth_first-prev.depth_first, cue.depth_first-prior.depth_first,
                    last.fluken, prev.fluken, cue.fluken, old.BUZZ_pres, prev.BUZZ_pres)
        # Post-outcome negative control only. Never used in selection or fitting.
        future = window(a, s+3000, 2)
        later = int(not future[1].BUZZ_pres) if future and future[0].BUZZ_pres else None
        counts["scored pool"] += 1
        yield Case(exp, key, b[t][0], a[s][0], (t-s-1200)/10, int(not cue.BUZZ_pres),
                   int(not any(r.BUZZ_pres for r in follow)), later, features)
    print(key, len(b), dict(counts))


def predict(cases, details, training=None):
    if training is None:
        training = cases
    groups = defaultdict(list)
    for q in cases:
        def distance(r):
            return (sum(abs(x-y)/w for x, y, w in zip(q.features, r.features, SCALES)),
                    r.row)

        peers = sorted((r for r in training if r.exp != q.exp), key=distance)[:25]
        if len(peers) < 25:
            print("abstain", q.row)
            continue
        p = mean(r.target for r in peers)
        ref = mean(r.cue for r in peers)
        prob = [min(1, max(0, p+.1*(flag-ref))) for flag in (0, 1)]
        groups[q.b].append((q, p, prob))

    if details:
        print("exp,B,Brow,Arow,lead,break,gap,guard,later,p,adjusted,base,cue,rotation,future")
    for group in groups.values():
        n = len(group)
        flags = sum(q.cue for q, _, _ in group)
        for q, p, prob in group:
            losses = [(v-q.target)**2 for v in prob]
            # Each other flag visits this forecast once across all nonzero shifts.
            share = (flags-q.cue)/(n-1) if n > 1 else q.cue
            rot = (1-share)*losses[0]+share*losses[1]
            future = None if q.later is None else losses[q.later]
            errors = ((p-q.target)**2, losses[q.cue], rot, future)
            if details:
                print(*q[:7], int(q.features[-1]), q.later, p, prob[q.cue], *errors, sep=",")
            yield q, errors


def report(label, data):
    scores = []
    for exp in PAIRS:
        block = [(q, e) for q, e in data if q.exp == exp]
        counts = Counter((q.cue, q.target) for q, _ in block)
        cols = 4 if label == "later" else 3
        if not block:
            print(label, exp, "empty")
            continue
        scores.append([mean(e[i] for _, e in block) for i in range(cols)])
        print(label, exp, len(block), dict(counts), *scores[-1])
    if len(scores) == len(PAIRS):
        print(label, "equal", *map(mean, zip(*scores)))
        gains = [s[0]-s[1] for s in scores]
        print(label, "omit", *[(sum(gains)-v)/3 for v in gains])


def sensitivity(cases, tags):
    # Times are in tenths of seconds. Both ranges are half open.
    starts = {v[0]: t for series in tags.values() for t, v in series.items()}
    omit = defaultdict(set)
    for q in cases:
        if q.exp != 3:
            continue
        t, s = starts[q.row], starts[q.donor]
        for lo, hi in ((t-1800, t+1200), (s-600, s+600)):
            for block in range(lo//6000, (hi-1)//6000+1):
                omit[block].add(q.row)
    for block, removed in sorted(omit.items()):
        kept = [q for q in cases if q.row not in removed]
        gains = defaultdict(list)
        for q, e in predict(kept, False):
            gains[q.exp].append(e[0]-e[1])
        gain = mean(map(mean, gains.values())) if len(gains) == 4 else None
        print("drop", block*600, len(removed), gain, sorted(removed))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--blocks", action="store_true")
    args = parser.parse_args()
    tags = read(args.file)
    cases = [q for exp, pair in PAIRS.items() for b, a in (pair, pair[::-1])
             for q in select(exp, b, tags[b], tags[a])]
    results = list(predict(cases, args.details))
    report("all", results)
    report("guard", [(q, e) for q, e in results if q.features[-1]])
    report("later", [(q, e) for q, e in results if q.later is not None])
    if args.blocks:
        sensitivity(cases, tags)
