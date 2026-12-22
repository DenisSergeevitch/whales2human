"""Third-click risk in returning voices. Standard library, Python 3.10+."""
import argparse
import csv
import hashlib
import math
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from itertools import accumulate
from pathlib import Path
from statistics import fmean

DEV = "106a 114b 119b 061b 078a 085a 090a".split()
MANIFEST = Path(__file__).parents[1] / "inputs.sha256"


def read(path, tags, key):
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if not any(line.split() == [digest, key] for line in MANIFEST.read_text().splitlines()):
        raise ValueError(f"Unexpected version of {key}")
    groups = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            if row["REC"][2:6] in tags:
                keys = ["TsTo"] + [f"ICI{k}" for k in range(1, int(row["nClicks"]))]
                marks = tuple(accumulate(Decimal(row[k])*1000 for k in keys))
                assert all(x < y for x, y in zip(marks, marks[1:]))
                groups[row["REC"]].append((i, int(row["Whale"]), marks))
    return groups


def contested(rows, owner, marks, end):
    return any(abs(t-u) <= 2 for i, _, xs in rows if i != owner
               for u in xs if u <= end for t in marks)


def decide(rows, j, guard):
    if j < 2:
        return "no history"
    (h, previous, p), (i, caller, a), (k, target, b) = rows[j-2:j+1]
    if previous != target or caller == target or min(target, caller) <= 0:
        return "roles"
    if len(b) < 2 or len(p) < 3 or len(a) < 3 or max(p[2], a[2]) > b[1]:
        return "short"
    starts = Counter(xs[0] for _, _, xs in rows if xs[0] <= b[1])
    if any(starts[t] != 1 for t in (p[0], a[0], b[0])):
        return "tie"
    waits = a[0]-p[0], b[0]-a[0]
    if max(waits) > 5000:
        return "late start"
    if min(a[0]-p[2], b[0]-a[2]) < guard:
        return "order"
    if any(contested(rows, owner, marks, b[1])
           for owner, marks in [(h, p[:3]), (i, a[:3]), (k, b[:2])]):
        return "collision"
    x = b[1]-b[0]
    features = [x, x, p[1]-p[0], p[2]-p[1], *waits]
    return x, a[1]-a[0], tuple(map(math.log, features))


def ratio(x, y, num, den):
    return max(x, y)*den >= min(x, y)*num


@dataclass
class Turn:
    rec: str
    lines: tuple
    features: tuple
    gap: Decimal
    cue: Decimal
    flag: bool
    event: bool
    rotated: bool = False
    movable: bool = False

    @property
    def day(self):
        return self.rec[2:6]


def turns(records, guard, details):
    groups = defaultdict(list)
    counts = Counter()
    for rec, calls in records.items():
        rows = sorted(calls, key=lambda r: r[2][0])
        for j, (k, role, b) in enumerate(rows):
            decision = decide(rows, j, guard)
            if len(b) >= 2:
                prefix = [(i, r, tuple(t for t in xs if t <= b[1]))
                          for i, r, xs in rows if xs[0] <= b[1]]
                assert decide(prefix, j, guard) == decision
            if isinstance(decision, str):
                counts[decision] += 1
                continue
            gap, cue, features = decision
            flag = ratio(gap, cue, 5, 4)
            if len(b) < 3:
                status = "missing"
            elif b[2]-b[1] > 500:
                status = "late"
            elif contested(rows, k, [b[2]], b[2]+2):
                status = "contested"
            else:
                status = "scored"
            counts[status, int(flag)] += 1
            if status != "scored":
                if details:
                    print("unscored", rec, k, int(flag), status)
                continue
            lines = tuple(row[0] for row in rows[j-2:j+1])
            groups[rec, role, rows[j-1][1]].append(
                Turn(rec, lines, features, gap, cue, flag, ratio(gap, b[2]-b[1], 6, 5)))
    print("candidates", sum(counts.values()), counts)
    result = []
    for group in groups.values():
        for j, t in enumerate(group):
            t.movable = len(group) > 1
            t.rotated = ratio(t.gap, group[j-1].cue, 5, 4)
            result.append(t)
    return result


def predict(t, train):
    neighbors = sorted((sum(abs(x-y) for x, y in zip(t.features, u.features)),
                        u.lines[-1], u.event) for u in train if t.day != u.day)
    assert len(neighbors) >= 25
    return (1 + sum(y for _, _, y in neighbors[:25])) / 27


def average(rows):
    return tuple(map(fmean, zip(*rows)))


def panel(test, train, label, details=False, verbose=False):
    days = defaultdict(list)
    movable = defaultdict(list)
    for t in test:
        p = predict(t, train)
        d = t.flag - p
        q = p + .1*d
        r = p + .1*(t.rotated-p)
        y = t.event
        losses = (p-y)**2, (q-y)**2, (r-y)**2
        days[t.day].append((*losses, d*(y-p), d*d))
        if t.movable:
            movable[t.day].append(losses)
        if details:
            print("turn", t.rec, *t.lines, int(t.flag), int(y), int(t.rotated), p, q, r)
    if not days:
        print(label, "no scores")
        return
    if verbose:
        for tag in sorted(days):
            subset = [t for t in test if t.day == tag]
            print(tag, "n", len(subset), "RECs", len({t.rec for t in subset}),
                  "flag/break", Counter((int(t.flag), int(t.event)) for t in subset),
                  "losses", *average(days[tag])[:3])
        print("movable", sum(map(len, movable.values())), "changed",
              sum(t.flag != t.rotated for t in test),
              "losses", *average(map(average, movable.values())))
    base, warning, rotation, cross, square = average(map(average, days.values()))
    w = max(0, min(1, cross/square))
    print(label, len(test), "Brier", base, warning, rotation,
          "gains", base-warning, rotation-warning, "oracle", w, 2*w*cross-w*w*square)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("s01", type=Path)
    parser.add_argument("s19a", type=Path)
    parser.add_argument("--rows", action="store_true")
    args = parser.parse_args()
    dev = read(args.s01, DEV, "S01/sperm-whale-dialogues.csv")
    extra = read(args.s19a, ["103a"], "S19A/dswp-2014-2016-retagged-maor-2025.csv")
    for tag in DEV + ["103a"]:
        excerpts = [v for k, v in {**dev, **extra}.items() if k[2:6] == tag]
        starts = [xs[0]/1000 for calls in excerpts for _, _, xs in calls]
        print(tag, "REC, rows, first/last onset", len(excerpts), len(starts),
              min(starts), max(starts))
    data = turns(dev, 100, args.rows)
    panel(data, data, "S01", args.rows, True)
    for tag in DEV:
        subset = [t for t in data if t.day != tag]
        panel(subset, subset, "omit "+tag)
    strict = turns(dev, 250, False)
    panel(strict, strict, "250ms", verbose=True)
    panel(turns(extra, 100, args.rows), data, "S19A", args.rows, True)


if __name__ == "__main__":
    main()
