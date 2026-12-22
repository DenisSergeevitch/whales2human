"""Independent, rational-arithmetic reconstruction of the #381 selection test."""
import csv
import sys
from bisect import bisect_left
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from statistics import mean
from typing import NamedTuple

SECOND = 10**9
DEV = "sw106a sw114b sw119a sw061b sw078a sw085a sw090a".split()
FILES = [
    ("S01/sperm-whale-dialogues.csv", DEV,
     "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"),
    ("S19A/retag.csv", ["sw103a"],
     "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
]


class Call(NamedTuple):
    line: int
    role: int
    start: int
    first: int
    span: int  # zero unless the first three clicks are strictly increasing


def read(root):
    recordings = defaultdict(list)
    for name, tags, digest in FILES:
        path = root / name
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(name)
        with path.open(encoding="utf-8-sig", newline="") as stream:
            for n, row in enumerate(csv.DictReader(stream), 2):
                rec = row["REC"]
                tag = row.get("Tag", rec[:6])
                if tag in tags:
                    t = round(Decimal(row["TsTo"]) * SECOND)
                    x, y = [round(Decimal(row["ICI" + str(i)]) * SECOND)
                            if int(row["nClicks"]) > i else 0 for i in (1, 2)]
                    recordings[tag, rec].append(
                        Call(n, int(row["Whale"]), t, x, x+y if min(x, y) > 0 else 0))
    return recordings


def trials(rows):
    rows.sort(key=lambda r: (r.start, r.line))
    times = [r.start for r in rows]
    for i, (a, nxt) in enumerate(zip(rows, rows[1:])):
        start = bisect_left(times, a.start - 30*SECOND)
        window = times[start:i+3]  # check the next row's uniqueness as well
        lag = nxt.start - a.start
        if lag > 8*SECOND or len(window) != len(set(window)):
            continue
        history = rows[start:i]
        roles = defaultdict(list)
        for item in history:
            roles[item.role].append(item)
        if not roles[a.role] or len(roles) < 2:
            continue
        old = roles[a.role][-1]
        b = max((v[-1] for k, v in roles.items() if k != a.role), key=lambda r: r.start)
        two = (0 < a.first <= SECOND//2 and 0 < old.first < a.start-old.start
               and lag >= a.first + SECOND//10)
        three = (0 < a.span <= 9*SECOND//10 and 0 < old.span < a.start-old.start
                 and 0 < b.span < a.start-b.start)
        full = three and lag >= SECOND
        if not (two or full):
            continue
        sign = 0
        if len(roles[b.role]) >= 2:
            wait_b = b.start - roles[b.role][-2].start - (a.start - b.start)
            wait_a = a.start - old.start
            sign = (wait_b < wait_a) - (wait_b > wait_a)
        votes = [r.role == b.role for r in history[-5:]]
        yes, no = 1 + votes.count(True), 2 + votes.count(False)  # A counts against B
        count = Fraction(yes, yes+no)
        yes *= 2 + (sign == 1)
        no *= 2 + (sign == -1)
        projected = Fraction(yes, yes+no)
        flags = (two, two and lag >= SECOND, two and three, full)
        target = int(nxt.role == b.role)
        yield (a.line, old.line, b.line, nxt.line, target, sign, count, projected,
               *map(int, flags), lag)


def audit(tag, sample):
    buckets = defaultdict(list)
    groups = defaultdict(list)
    for rec, row in sample:
        _, _, _, _, y, sign, p, q, e, w, opening, full, _ = row
        losses = ((p-y)**2, (q-y)**2)
        for key, use in zip(("E", "W", "P", "WP", "full", "early"),
                            (e, w, opening, w and opening, full, e and not w)):
            if use:
                buckets[key].append(losses)
        if e:
            groups[rec, sign].append((w, losses[0]-losses[1]))
    gains = {}
    for key, losses in buckets.items():
        c, h = map(mean, zip(*losses))
        gains[key] = c-h
        print(tag, key, len(losses), *(f"{float(x):.10f}" for x in (c, h, c-h)),
              file=sys.stderr)
    expected = Fraction()
    mixed = 0
    for items in groups.values():
        kept, gain = zip(*items)
        expected += sum(kept) * mean(gain)
        mixed += min(kept) != max(kept)
    gains["matched"] = expected / len(buckets["W"])
    print(tag, "mixed/total", mixed, len(groups), file=sys.stderr)
    return gains


def main(root):
    data = defaultdict(list)
    for (tag, rec), rows in read(root).items():
        data[tag].extend((rec, r) for r in trials(rows))
    estimates = {}
    for tag in sorted(data):
        estimates[tag] = audit(tag, data[tag])
        for _, row in sorted(data[tag], key=lambda pair: pair[1][0]):
            print(tag, *row[:6], *(f"{float(p):.12f}" for p in row[6:8]),
                  *row[8:], sep="\t")
    keys = ("E", "W", "P", "WP", "full", "matched")
    print("Gains", *keys, file=sys.stderr)
    for label in ["all", *DEV, "transfer"]:
        tags = ["sw103a"] if label == "transfer" else [t for t in DEV if t != label]
        print(label, *(f"{float(mean(estimates[t][k] for t in tags)):.10f}"
                       for k in keys), file=sys.stderr)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
