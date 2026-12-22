"""Replay the disagreement veto on the S01 dialogue annotations."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from itertools import groupby
from pathlib import Path
from statistics import mean

TAGS = "sw106a sw114a sw119a sw061b sw078a sw085a sw090a".split()
SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"


def forecast(first, previous, cue):
    carry = max(0, first + previous / 2)
    return carry, first, first if previous * cue < 0 else carry


def marks(row, limit=28):
    t = float(row["TsTo"])
    yield t
    for i in range(1, min(limit + 1, int(row["nClicks"]))):
        t += float(row[f"ICI{i}"])
        yield t


def replay(rows, guard, screen=False):
    counts = Counter()
    groups = defaultdict(list)
    for rec, calls in groupby(rows, lambda x: x["REC"]):
        calls = sorted(calls, key=lambda x: float(x["TsTo"]))
        starts = Counter(float(r["TsTo"]) for r in calls)
        counts["recordings"] += 1
        counts["no_history"] += min(2, len(calls))
        for p, a, b in zip(calls, calls[1:], calls[2:]):
            roles = tuple(float(r["Whale"]) for r in (p, a, b))
            if min(roles) <= 0 or roles[0] != roles[2] or roles[0] == roles[1]:
                counts["roles"] += 1
                continue
            t, u, v = (float(r["TsTo"]) for r in (p, a, b))
            if max(u-t, v-u) > 5:
                counts["late"] += 1
                continue
            x, y, z = (1000 * float(r["ICI1"]) for r in (p, a, b))
            h, k = (1000 * float(r["ICI2"]) for r in (p, a))
            if min(x, y, z, h, k) <= 0:
                counts["incomplete"] += 1
                continue
            if min(1000*(u-t)-x-h, 1000*(v-u)-y-k) < guard:
                counts["order"] += 1
                continue
            preds = forecast(z, h-x, k-y)
            actual = 1000 * float(b["ICI2"])
            if actual <= 0:
                counts["missing", (h-x)*(k-y) < 0] += 1
                continue
            if screen:
                label = "veto" if (h-x)*(k-y) < 0 else "carry"
                if max(starts[t], starts[u], starts[v]) > 1:
                    counts["tie", label] += 1
                    continue
                other = [*marks(p), *marks(b, 2)]
                if any(abs(j-l) <= .010 for j in marks(a) for l in other):
                    counts["collision", label] += 1
                    continue
            groups[rec, roles].append(((p["line"], a["line"], b["line"]),
                                       z, h-x, k-y, preds, actual))
    print("guard", guard, "screen", screen, counts)
    by_day = defaultdict(list)
    movable = []
    for (rec, roles), group in groups.items():
        for i, (lines, first, d, cue, preds, actual) in enumerate(group):
            shifted = group[i-1][3]
            errors = tuple(abs(q-actual) for q in (*preds, forecast(first, d, shifted)[2]))
            by_day[rec[:6]].append((d*cue < 0, *errors))
            if len(group) > 1:
                movable.append(errors[3]-errors[2])
            if "--rows" in sys.argv:
                print(rec, *lines, int(d*cue < 0), *errors)
    print("tag n veto better worse carry even veto shifted")
    means = {}
    for tag in TAGS:
        data = by_day[tag]
        if not data:
            print(tag, 0)
            continue
        veto, carry, even, rule, shift = zip(*data)
        means[tag] = list(map(mean, (carry, even, rule, shift)))
        print(tag, len(data), sum(veto), sum(x < y for x, y in zip(rule, carry)),
              sum(x > y for x, y in zip(rule, carry)), *means[tag])
    print("movable n, pooled gain", len(movable), mean(movable) if movable else None)
    for omit in [None, *means]:
        panel = [v for t, v in means.items() if t != omit]
        if panel:
            c, e, r, s = map(mean, zip(*panel))
            print("omit", omit, c, e, r, s, "gains", c-r, e-r, s-r)


path = Path(sys.argv[1])
if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
    raise ValueError("Expected pinned S01 dialogue CSV")
with path.open(newline="", encoding="utf8") as f:
    raw = [dict(r, line=i) for i, r in enumerate(csv.DictReader(f), 2)]
selected = sorted((r for r in raw if r["REC"][:6] in TAGS), key=lambda r: r["REC"])
print(len(raw), len(selected), Counter(r["REC"][:6] for r in selected))
for margin in (100, 250):
    replay(selected, margin)
replay(selected, 100, screen=True)
