import csv
import hashlib
import math
import sys
from bisect import bisect_right
from collections import Counter, namedtuple
from pathlib import Path

import numpy as np

ORIGIN = dict(zip(("182a", "182b", "186a", "186b"), (60953, 62236, 61431, 83338)))
SPAN = {"182": (62236, 108052), "186": (83333, 128792)}
Mark = namedtuple("Mark", "start end key regular depth good")
Window = namedtuple("Window", "tag t a b restart x end transition")


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d":
        raise ValueError("Check release")
    data = {tag: {} for tag in ORIGIN}
    counts = Counter()
    with path.open() as f:
        for r in csv.DictReader(f):
            tag = r["ind"].removeprefix("sw17_")
            if tag not in data:
                continue
            t = ORIGIN[tag]*1000 + round(float(r["sfromtot"])*1000)
            d = round(float(r["duration"])*1000)
            assert d >= 0 and r["label"] in ("RC", "BUZZ")
            regular = r["label"] == "RC"
            key = t, d, regular
            if not d:
                counts["empty"] += 1
            elif key in data[tag]:
                counts["duplicate"] += 1
            else:
                counts[r["label"]] += 1
                depth = float(r["depth_first"]) if r["depth_first"] not in ("NA", "") else math.nan
                good = regular and 5 <= float(r["ClickN"]) <= d/200
                data[tag][key] = Mark(t, t+d, r[""], regular, depth, good)
    print(dict(counts))
    return {tag: sorted(rows.values()) for tag, rows in data.items()}


def build(data, day, shift=0, lag=0, quality=False):
    lo, hi = (1000*s for s in SPAN[day])
    out = []
    for role, other in ("ab", "ba"):
        tag = day+role
        aa, bb = data[day+other], data[tag]
        assert all(x.end <= y.start for x, y in zip(bb, bb[1:]))
        starts = [a.start for a in aa]
        counts = Counter()
        for j, b in enumerate(bb):
            if not b.regular:
                continue
            prev = bb[j-1] if j else None
            gap = min(60000, b.start-prev.end) if prev else 60000
            change = b.depth-prev.depth if prev and math.isfinite(prev.depth) else 0
            near = j+1 < len(bb) and not bb[j+1].regular and bb[j+1].start-b.end <= 1000
            for t in range(b.start+10000, b.end, 10000):
                clock = t + shift*(role == "a")
                u = clock - shift*(other == "a") - lag
                i = bisect_right(starts, u)-1
                a = aa[i]
                if b.start+shift*(role == "a") < lo or clock+11000 > hi:
                    counts["coverage"] += 1
                elif i < 0 or not a.regular or a.end <= u or a.start+shift*(other == "a") < lo:
                    counts["noA"] += 1
                elif not math.isfinite(a.depth+b.depth):
                    counts["depth"] += 1
                elif quality and not (a.good and b.good):
                    counts["quality"] += 1
                else:
                    age = u-a.start
                    restart = (3000 <= age < 13000 and i > 0 and aa[i-1].regular
                               and 1000 <= a.start-aa[i-1].end <= 15000)
                    if not restart and age < 23000:
                        counts["other"] += 1
                        continue
                    x = (math.log2((t-b.start)/1000), b.depth/200, a.depth/200,
                         gap/60000, int(bool(prev and not prev.regular)), change/200)
                    end = int(b.end <= t+10000)
                    out.append(Window(tag, clock, a.key, b.key, restart, x, end, end*near))
                    counts["restart" if restart else "stable"] += 1
        if not (shift or lag or quality):
            print(tag, dict(counts))
    return out


def evaluate(test, train, details):
    features = np.array([r.x for r in train])
    outcomes = np.array([r.end for r in train])
    stable = [r for r in test if not r.restart]
    local = np.array([r.x for r in stable])
    rows = [r for r in test if r.restart]
    errors, matched = [], []
    for r in rows:
        distance = np.abs(features-r.x).sum(axis=1)
        p = outcomes[np.argsort(distance, kind="stable")[:30]].mean()
        q = min(1, p+.05)
        errors.append([(p-r.end)**2, (q-r.end)**2])
        dist = np.abs(local-r.x).sum(axis=1)
        pool = [j for j, s in enumerate(stable) if s.tag == r.tag and s.b != r.b
                and abs(s.t-r.t) <= 1800000]
        controls = [stable[j] for j in sorted(pool, key=dist.__getitem__)[:5]]
        if controls:
            matched.append([r.end, np.mean([s.end for s in controls]), r.transition,
                            np.mean([s.transition for s in controls])])
        if details:
            print("trial", r.tag, r.t, r.a, r.b, r.end, r.transition, round(p, 6),
                  round(q, 6), len(controls), sum(s.end for s in controls))
    blocks = np.array([r.t//600000 for r in rows])
    gains = np.subtract(*np.array(errors).T)
    omitted = [gains[blocks != b].mean() for b in set(blocks)]
    print(test[0].tag[:3], "stable", len(stable), sum(s.end for s in stable),
          "restart, unique A/B, ends", len(rows), len({r.a for r in rows}),
          len({r.b for r in rows}), sum(r.end for r in rows),
          "Brier", np.mean(errors, axis=0), "gain", round(gains.mean(), 8),
          "omit", len(omitted), np.round([min(omitted), max(omitted)], 8),
          "matched", len(matched), np.mean(matched, axis=0))


if __name__ == "__main__":
    data = read(Path(sys.argv[1]))
    for options in ({}, {"quality": True}, {"shift": -2000}, {"shift": 2000}, {"lag": 60000}):
        print("settings", options)
        first, second = [build(data, day, **options) for day in SPAN]
        evaluate(first, second, not options)
        evaluate(second, first, not options)
