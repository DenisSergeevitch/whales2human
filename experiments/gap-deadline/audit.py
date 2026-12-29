"""Audit the fixed-wait interpretation of T-138. Run from repository root."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from pathlib import Path
from statistics import median
from typing import NamedTuple

TAGS = "106a 114b 119b 061b 078a 085a 090b 091b 097a 100b 115b 133b 134a".split()
MULTI = {"sw061b002", "sw061b003", "sw061b004", "sw100b003"}
OPEN = D(".25")
MIN_GAP = D(".015")


class Call(NamedTuple):
    line: int
    rec: str
    role: int
    start: D
    gaps: tuple

    @property
    def duration(self):
        return sum(self.gaps)

    @property
    def tag(self):
        return self.rec[2:6]

    def clean(self):
        return self.rec not in MULTI and self.line not in (52, 129) and min(self.gaps) >= MIN_GAP


def read(path, digest):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != digest:
        raise ValueError(f"Wrong input version: {Path(path).name}")
    with open(path, newline="") as stream:
        yield from csv.DictReader(stream)


def calls(path):
    rows = read(path, "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2")
    for line, r in enumerate(rows, 2):
        gaps = [D(r[f"ICI{k}"]) for k in range(1, int(r["nClicks"]))
                if r.get(f"ICI{k}") not in (None, "", "NaN")]
        while gaps and not gaps[-1]:
            gaps.pop()
        if gaps:
            yield Call(line, r["REC"], int(r["Whale"]), D(r["TsTo"]), tuple(gaps))


def span(group):
    origin = min(c.start for c in group) - 1
    return origin, max(c.start + c.duration for c in group) + 1 - origin


def exclusive(t, d, m):
    end = d + OPEN < t <= d + 2
    start = max(m, d) + OPEN < t <= m + 2
    if end == start:
        return "-"
    if start:
        return "S"
    return "early" if t <= m + OPEN else "late"


def matches(primary, lookup, m):
    pairs = defaultdict(list)
    for r in read("tools/coda-pairs.csv",
                  "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"):
        if r["table"] == "dialogues":
            i, j = int(r["line"]), int(r["other_line"])
            pairs[i].append((j, int(r["part"])))
            pairs[j].append((i, int(r["part"])))
    links = {}
    counts = Counter()
    for a in primary:
        options = pairs[a.line]
        if len(options) != 1 or options[0][1]:
            counts["none" if not options else "multiple/part"] += 1
            continue
        b = lookup[options[0][0]]
        if any(len(c.gaps) < 2 or min(c.gaps) < MIN_GAP for c in (a, b)):
            counts["click screen"] += 1
        elif any(abs(sum(a.gaps[:k]) - sum(b.gaps[:k])) > D(".005") for k in (1, 2)):
            counts["prefix"] += 1
        else:
            links[a] = b
            diff = abs(a.duration - b.duration)
            counts["eligible"] += 1
            counts["equal duration"] += diff == 0
            counts["difference >= separation"] += diff >= abs(a.duration - m)
    print("paired", dict(counts))
    for tag in TAGS:
        same = [a for a in links if a.tag == tag]
        if same:
            print("paired", tag, len(same), "changed duration",
                  sum(a.duration != links[a].duration for a in same))
    if links:
        a = max(links, key=lambda a: (abs(a.duration - links[a].duration), -a.line))
        print("largest", a.line, links[a].line, a.duration, links[a].duration,
              "separation", abs(a.duration - m))
    return links


class Hit(NamedTuple):
    a: Call
    b: Call
    kind: str
    h: D


def report(label, hits):
    if not hits:
        print(label, "no hits")
        return
    aa = {x.a for x in hits}
    g = max(max(a.gaps) for a in aa)
    h = min(x.h for x in hits)
    print(label, *(sum(x.kind == k for x in hits) for k in ("early", "late", "S")),
          len(aa), len({x.b for x in hits}), g, h, sum(max(a.gaps) > OPEN for a in aa),
          sum(x.h <= g for x in hits), sum(x.h <= max(x.a.gaps) for x in hits))
    if label in ("all", "clean", "shift"):
        print("G lines", sorted(a.line for a in aa if max(a.gaps) == g),
              "H pairs", [(x.a.line, x.b.line) for x in hits if x.h == h])


def main(path):
    lookup = {a.line: a for a in calls(path)}
    records = defaultdict(list)
    for a in lookup.values():
        if a.tag in TAGS:
            records[a.rec].append(a)
    groups = [cs for cs in records.values() if len({c.role for c in cs}) >= 2 and span(cs)[1] >= 30]
    primary = [a for cs in groups for a in cs]
    m = median(a.duration for a in primary)
    print("REC total/kept, rows total/kept, median, premature at .25",
          len(records), len(groups), sum(map(len, records.values())), len(primary),
          m, sum(max(a.gaps) > OPEN for a in primary))
    links = matches(primary, lookup, m)
    real, shifted = [], []
    changes = Counter()
    identity = 0
    for group in groups:
        origin, length = span(group)
        for a in group:
            d = a.duration
            for b in group:
                if a.role == b.role:
                    continue
                t = b.start - a.start
                kind = exclusive(t, d, m)
                if kind != "-":
                    real.append(Hit(a, b, kind, t - d))
                u = origin + (b.start - origin + length / 2) % length - a.start
                control = exclusive(u, d, m)
                if control != "-":
                    shifted.append(Hit(a, b, control, u - d))
                if a in links or a.line == 129:
                    alt = links[a].duration if a in links else d + D(".172")
                    after = exclusive(t, alt, m)
                    changes["paired" if a in links else "129", kind, after] += 1
                    if alt == d:
                        identity += 1
                        assert after == kind
                    if after != kind:
                        print("change", a.line, b.line, kind, after, d, alt, t)
    print("transitions", dict(changes), "unchanged controls", identity)
    print("sample early late S distinct_A distinct_B G H premature_A late_at_G impossible_per_A")
    report("all", real)
    if len(real) != 120 or sum(x.kind == "S" for x in real) != 46:
        raise ValueError("Check T-138 count before interpreting timers")
    report("clean", [x for x in real if x.a.clean() and x.b.clean()])
    report("shift", shifted)
    for tag in TAGS:
        report(tag, [x for x in real if x.a.tag == tag])
        report("omit-" + tag, [x for x in real if x.a.tag != tag])
    print("REC A B class h max_gap separation")
    for a, b, kind, h in real:
        print(a.rec, a.line, b.line, kind, h, max(a.gaps), abs(a.duration - m))


if __name__ == "__main__":
    main(sys.argv[1])
