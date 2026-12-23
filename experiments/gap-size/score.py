"""Frozen S01 conditional prediction. All times and gaps in ms."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict, namedtuple
from decimal import Decimal as D
from pathlib import Path
from statistics import mean

SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
TAGS = "sw106a sw114b sw119a sw061b sw078a sw085a sw090a".split()
Row = namedtuple("Row", "t line role gap")
Case = namedtuple("Case", "b0 b1 prev a target")
methods = "H C F R".split()


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("S01 digest mismatch")
    groups = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for n, r in enumerate(csv.DictReader(stream), 2):
            if r["REC"][:6] in TAGS:
                groups[r["REC"]].append(Row(D(r["TsTo"])*1000, n,
                                            int(r["Whale"]), D(r["ICI1"])*1000))
    return groups


def issue(prefix, a):
    # Only starts through decision are passed. No later click fields needed.
    before = [r for r in prefix if a.t-30000 <= r.t < a.t]
    if sum(r.t >= a.t for r in prefix) != 1:
        return "overlap"
    if not before or before[-1].role != 1:
        return "order"
    b = [r for r in before if r.role == 1]
    p = [r for r in before if r.role == 2]
    if len(b) < 2 or not p:
        return "history"
    past = b[-2], b[-1], p[-1]
    if any(sum(r.t == x.t for r in before) != 1 for x in past):
        return "ties"
    if any(x.t+x.gap >= a.t for x in past):
        return "unfinished"
    if a.t-b[-1].t <= 1000 and abs(a.gap-b[-1].gap) <= 2:
        return "copy"
    return past


def collect(rows, counts):
    rows = sorted(rows)
    if any(r.gap <= 0 for r in rows):
        counts["invalid"] += sum(r.role == 2 for r in rows)
        return []
    out = []
    for a in rows:
        if a.role != 2:
            continue
        decision = a.t+a.gap
        past = issue([r for r in rows if r.t <= decision], a)
        if isinstance(past, str):
            counts[past] += 1
            continue
        y = next((r for r in rows if r.role == 1 and r.t > decision), None)
        if y is None or y.t-decision > 10000:
            counts["missing"] += 1
        elif y.t-decision < 100:
            counts["early"] += 1
        elif sum(r.t == y.t for r in rows) > 1:
            counts["target_tie"] += 1
        else:
            counts["scored"] += 1
            out.append(Case(*past, a, y))
    return out


def evaluate(case, decoy):
    b0, b, prev, a, target = case
    h = abs(b.gap-b0.gap)
    predictions = [h]+[(3*h+abs(r.gap-b.gap))/4 for r in (prev, a, decoy)]
    y = abs(target.gap-b.gap)
    return y, predictions, [abs(y-p) for p in predictions]


def fmt(values):
    return " ".join(f"{v:.6f}" for v in values)


def main():
    groups = read(Path(sys.argv[1]))
    dates, targets = {}, []
    details = csv.writer(sys.stdout) if "--details" in sys.argv else None
    if details:
        details.writerow("tag b0 b1 prev a target rotated Y H C F R eH eC eF eR".split())
    for tag in TAGS:
        counts, errors = Counter(), []
        total = cues = movable = recs = 0
        for rec, rows in sorted(groups.items()):
            if rec[:6] != tag:
                continue
            total += len(rows)
            recs += 1
            cues += sum(r.role == 2 for r in rows)
            cases = collect(rows, counts)
            movable += len(cases) if len(cases) > 1 else 0
            for case, other in zip(cases, cases[1:]+cases[:1]):
                y, pred, err = evaluate(case, other.a)
                targets.append(case.target.line)
                errors.append(err)
                if details:
                    details.writerow([tag, *(r.line for r in case), other.a.line,
                                      y, *pred, *err])
        assert sum(counts.values()) == cues
        if errors:
            dates[tag] = list(map(mean, zip(*errors)))
        if not details:
            print(tag, recs, total, cues, dict(counts), "movable", movable,
                  "MAE H C F R", fmt(dates.get(tag, [])))
    if details:
        return
    print("cases", len(targets), "unique", len(set(targets)))
    if len(dates) < 4 or len(targets) < 30:
        print("inconclusive")
        return
    full = list(map(mean, zip(*dates.values())))
    print("equal date H C F R", fmt(full))
    gains = []
    for tag in dates:
        h, c, f, r = map(mean, zip(*(v for k, v in dates.items() if k != tag)))
        gains.extend([h-f, c-f])
        print("without", tag, "H-F C-F R-F", fmt([h-f, c-f, r-f]))
    h, c, f, r = full
    print("retire" if min(h-f, c-f) < 1 else
          "candidate" if f < r and min(gains) > 0 else "inconclusive")


if __name__ == "__main__":
    main()
