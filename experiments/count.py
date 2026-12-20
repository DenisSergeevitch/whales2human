"""T-15: exact prefix counts from pinned S01 dialogue annotations."""

import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal as D
from itertools import accumulate, combinations
from math import comb
from pathlib import Path

DATES = {
    "sw106a": "2014-04-16", "sw106b": "2014-04-16",
    "sw114a": "2014-04-24", "sw114b": "2014-04-24",
    "sw119a": "2014-04-29", "sw119b": "2014-04-29",
    "sw061b": "2015-03-02",
    "sw078a": "2015-03-19", "sw078b": "2015-03-19", "sw078c": "2015-03-19",
    "sw085a": "2015-03-26",
    "sw090a": "2015-03-31", "sw090b": "2015-03-31",
}
SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
HALF = D("0.5")


@dataclass(frozen=True)
class Call:
    line: int
    rec: str
    role: int
    t: D
    gaps: tuple

    @property
    def tag(self):
        return self.rec[:6]

    @property
    def count(self):
        return 1 + sum(t <= HALF for t in accumulate(self.gaps))


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected the S01 dialogue CSV")
    tags = defaultdict(list)
    groups = defaultdict(list)
    with path.open(newline="") as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            tag = r["REC"][:6]
            if tag not in DATES:
                continue
            gaps = tuple(D(r[f"ICI{i}"]) for i in range(1, int(r["nClicks"])))
            c = Call(line, r["REC"], int(r["Whale"]), D(r["TsTo"]), gaps)
            if c.role < 1 or any(g <= 0 for g in gaps):
                raise ValueError(line)
            tags[tag].append(c)
            groups[DATES[tag], len(gaps)].append(c)
    disputed = set()
    for group in groups.values():
        for x, y in combinations(group, 2):
            if x.tag != y.tag and all(abs(a-b) <= D(".002") for a, b in zip(x.gaps, y.gaps)):
                disputed.update((x.line, y.line))
    print("development calls, tags, disputed calls:", sum(map(len, tags.values())), len(tags), len(disputed))
    return tags, disputed


def select(tags, disputed):
    flow = Counter()
    cases = []
    for calls in tags.values():
        calls.sort(key=lambda c: c.t)
        starts = Counter(c.t for c in calls)
        for i, b in enumerate(calls):
            if b.role == 1:
                continue
            if not i or calls[i-1].role != 1:
                flow["no adjacent prior wearer"] += 1
                continue
            a = calls[i-1]
            if not 1 <= b.t-a.t <= 8:
                flow["prior outside window"] += 1
            elif i+1 == len(calls) or calls[i+1].t-b.t > 8:
                flow["no next mark in window"] += 1
            else:
                c = calls[i+1]
                triple = a, b, c
                if any(starts[x.t] > 1 for x in triple):
                    flow["tied"] += 1
                elif c.role != 1:
                    flow["other intervenes"] += 1
                elif c.t-b.t <= D(".6"):
                    flow["wearer too early"] += 1
                elif any(x.line in disputed for x in triple):
                    flow["disputed"] += 1
                else:
                    cases.append(triple)
    print("other starts:", sum(flow.values()) + len(cases), dict(flow))
    return cases


def isolated(triple, calls):
    return not any(x != y and y.t <= x.t+HALF and y.t+sum(y.gaps) >= x.t
                   for x in triple for y in calls)


def score(label, cases):
    copy = sum(b.count == c.count for a, b, c in cases)
    own = sum(a.count == c.count for a, b, c in cases)
    disagree = sum(a.count != b.count for a, b, c in cases)
    print(label, len(cases), disagree, copy, own, copy-own)
    return copy-own


def stable(triple):
    a, b, c = triple
    margins = [b.t-a.t-1, 8-(b.t-a.t), c.t-b.t-D(".6"), 8-(c.t-b.t)]
    return min(margins) > D(".002") and all(
        x.gaps and all(abs(t-HALF) > D(".002") for t in accumulate(x.gaps))
        for x in triple
    )


def report(cases, tags, rows):
    local = defaultdict(list)
    same, clean = [], []
    if rows:
        print("lines(prior cue target) counts(own copy actual) copy_hit own_hit same_REC isolated")
    for triple in cases:
        a, b, c = triple
        local[b.tag, b.t // 60].append(triple)
        match = a.rec == b.rec == c.rec
        clear = isolated(triple, tags[b.tag])
        if match:
            same.append(triple)
        if clear:
            clean.append(triple)
        if rows:
            print(*(x.line for x in triple), *(x.count for x in triple),
                  int(b.count == c.count), int(a.count == c.count), int(match), int(clear))
    print("sample N disagree copy own net")
    total = score("all", cases)
    score("same_REC", same)
    score("isolated", clean)
    score("stable", [t for t in cases if stable(t)])
    views = Counter(DATES.values())
    score("one_tag_dates", [t for t in cases if views[DATES[t[1].tag]] == 1])
    used = {c for t in cases for c in t}
    print("distinct calls, clicks:", len(used), sum(1+len(c.gaps) for c in used))
    wins = losses = 0
    for day in sorted(set(DATES.values())):
        group = [t for t in cases if DATES[t[1].tag] == day]
        net = score(day, group)
        wins += net > 0
        losses += net < 0
        if len(cases) > len(group):
            print("  omitted gain (pp):", round(100*(total-net)/(len(cases)-len(group)), 2))
    n = wins + losses
    tail = sum(comb(n, i) for i in range(min(wins, losses)+1))
    print("date wins losses sign-p:", wins, losses, min(1, 2*tail/2**n))
    movable = []
    expected = 0
    for group in local.values():
        if len(group) > 1:
            movable.extend(group)
            # Across nonzero rotations each target sees every other cue once.
            expected += sum(b.count == c.count for i, (_, b, _) in enumerate(group)
                            for j, (_, _, c) in enumerate(group) if i != j) / (len(group)-1)
    score("rotatable", movable)
    print("rotated mean hits:", round(expected, 3))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--rows", action="store_true")
    args = parser.parse_args()
    tags, disputed = read(args.csv)
    report(select(tags, disputed), tags, args.rows)
