"""T-393. Relative third interval at the first returning click."""
import argparse
import csv
import sys
from collections import Counter
from pathlib import Path
from statistics import mean, median

sys.path.insert(0, str(Path(__file__).resolve().parent))
from third_gap import MS, TAGS, read


def shape(c):
    return min(2, max(.25, 2*c.gaps[2]/sum(c.gaps[:2])))


def pulses(path, keys):
    good = {}
    with path.open(encoding="utf8", newline="") as f:
        for k, row in enumerate(csv.DictReader(f), 2):
            if k in keys:
                v = [float(row[f"IPI{i}"] or 0) for i in (1, 2, 3)]
                if all(1 <= x <= 7 for x in v) and max(v)-min(v) <= .30+1e-12:
                    good[k] = median(v)
    return good


def select(recs, focal, counts):
    def disputed(c):
        return any(v.tag[:3] == c.tag[:3] and v.tag != c.tag and
                   max(abs(c.gaps[i]-v.gaps[i]) for i in (0, 1)) <= 2*MS
                   for v in focal)

    for rec, calls in recs.items():
        if rec[2:6] not in TAGS:
            continue
        series = sorted(calls, key=lambda c: c.clicks[0])
        starts = Counter(c.clicks[0] for c in calls)
        marks = [(t, c.key) for c in calls for t in c.clicks]

        def clash(c, clicks, end):
            return any(u <= end and k != c.key and abs(t-u) <= 2*MS
                       for t in clicks for u, k in marks)

        for p, a, b in zip(series, series[1:], series[2:]):
            counts["windows"] += 1
            if not (p.focal and not a.focal and b.focal):
                continue
            counts["roles"] += 1
            t = b.clicks[0]
            if any(starts[c.clicks[0]] > 1 for c in (p, a, b)):
                counts["ties"] += 1
            elif not all(50*MS <= y.clicks[0]-x.clicks[0] <= 6000*MS
                         for x, y in ((p, a), (a, b))):
                counts["lag"] += 1
            elif len(p.gaps) < 3 or len(a.gaps) < 3:
                counts["short"] += 1
            elif p.clicks[3]+20*MS > a.clicks[0]:
                counts["late P"] += 1
            elif a.clicks[3]+20*MS > t:
                counts["late A"] += 1
            elif any(clash(c, c.clicks[:4], t) for c in (p, a, b)):
                counts["collision"] += 1
            elif disputed(p):
                counts["dispute"] += 1
            elif len(b.gaps) < 3:
                counts["missing"] += 1
            else:
                counts["scored"] += 1
                yield p, a, b, disputed(b), clash(b, b.clicks[1:4], b.clicks[3]+2*MS)


def report(label, rows):
    dates = {b.tag for b, _, _, _ in rows}
    if dates:
        daily = [tuple(map(mean, zip(*(e for b, e, _, _ in rows if b.tag == t))))
                 for t in sorted(dates)]
        z = list(map(mean, zip(*daily)))
        print(label, len(rows), len(dates), *z, *(z[i]-z[1] for i in (0, 2, 3)))
    else:
        print(label, 0, 0)


def run(path):
    recs = read(path)
    focal = [c for calls in recs.values() for c in calls if c.focal and len(c.gaps) >= 2]
    typical = {tag: median(shape(c) for c in focal if c.tag in TAGS and
                           c.tag != tag and len(c.gaps) >= 3) for tag in TAGS}
    counts = Counter()
    tests = list(select(recs, focal, counts))
    ipi = pulses(path, {c.key for r in tests for c in r[:3]})
    scores = []
    for p, a, b, disputed, clash in tests:
        alternatives = [shape(x) for _, x, y, *_ in tests if y.rec == b.rec and y != b]
        prior, cue, target = map(shape, (p, a, b))

        def loss(x):
            return abs(.75*prior+.25*x-target)

        errors = (abs(prior-target), loss(cue), loss(typical[b.tag]),
                  mean(map(loss, alternatives or [cue])))
        measured = all(c.key in ipi for c in (p, a, b))
        supported = (measured and abs(ipi[p.key]-ipi[b.key]) <= .10+1e-12 and
                     all(abs(ipi[c.key]-ipi[a.key]) > .10+1e-12 for c in (p, b)))
        scores.append((b, errors, supported, not (disputed or clash)))
        counts.update(measured=int(measured), supported=int(supported),
                      disputedB=int(disputed), clashB=int(clash), movable=int(bool(alternatives)))
        print("trial", b.tag, p.key, a.key, b.key, len(alternatives), int(supported),
              int(disputed), int(clash), prior, cue, target, *errors)
    print("counts", dict(counts))
    for tag in TAGS:
        report(tag, [r for r in scores if r[0].tag == tag])
        report("omit-"+tag, [r for r in scores if r[0].tag != tag])
    report("all", scores)
    report("pulse", [r for r in scores if r[2]])
    report("clean", [r for r in scores if r[3]])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("path", type=Path)
    run(parser.parse_args().path)
