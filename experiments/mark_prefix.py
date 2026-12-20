"""Retrospective S01 endpoint audit. Run this file alone for synthetic tests."""
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from statistics import mean

PIN = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
MS = 1_000_000
SECOND = 1000 * MS


def ns(value):
    return round(Decimal(value) * SECOND)


# Left minus right, from #217. These clock estimates used complete series.
# Use them only to challenge recorded endpoints after forecasting.
CLOCKS = {"sw078a": ("sw078c", ns("2466.83795")),
          "sw090a": ("sw090b", ns("1449.71375")),
          "sw119a": ("sw119b", ns("1870.1608"))}


@dataclass(frozen=True)
class Row:
    line: int
    rec: str
    start: int
    gaps: tuple


def load(path):
    if sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("Expected pinned S01 dialogues")
    tags = set(CLOCKS) | {tag for tag, _ in CLOCKS.values()}
    rows = defaultdict(dict)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for line, r in enumerate(csv.DictReader(stream), 2):
            tag = r["REC"][:6]
            if tag in tags:
                gaps = tuple(ns(r[f"ICI{i}"]) for i in range(1, int(r["nClicks"])))
                rows[tag][line] = Row(line, r["REC"], ns(r["TsTo"]), gaps)
    return rows


def candidates(a, rows, k, offset):
    """Ignore labels, total length beyond k and every gap after the prefix."""
    return [b for b in rows if len(b.gaps) >= k-1
            and abs(a.start - b.start - offset) <= 100*MS
            and all(abs(a.gaps[i] - b.gaps[i]) <= MS for i in range(k-1))]


def link(rows, decisions, shift=0):
    pairs, counts = [], Counter()
    for rec, line, k, *probs in decisions:
        tag = rec[:6]
        if tag not in CLOCKS:
            counts["no clock"] += 1
            continue
        partner, lag = CLOCKS[tag]
        lag += shift*SECOND
        left = rows[tag][line]
        if left.rec != rec or not 1 <= k <= len(left.gaps)+1:
            raise ValueError((rec, line, k))
        hits = candidates(left, rows[partner].values(), k, lag)
        if len(hits) != 1:
            counts["ambiguous" if hits else "no match"] += 1
            continue
        right = hits[0]
        # Competing left rows need not be eligible forecast decisions.
        if len(candidates(right, rows[tag].values(), k, -lag)) != 1:
            counts["reverse ambiguity"] += 1
            continue
        pairs.append((left, right, k, probs))
    uses = Counter(right.line for _, right, _, _ in pairs)
    kept = [item for item in pairs if uses[item[1].line] == 1]
    counts["reused"] = len(pairs)-len(kept)
    counts["kept"] = len(kept)
    return kept, dict(sorted(counts.items()))


def audit(path, decisions):
    """Swap only the label for presence of click k+1. Hold probabilities fixed."""
    rows = load(path)
    decisions = list(decisions)
    pairs, counts = link(rows, decisions)
    print("prefix eligibility", len(decisions), counts)
    for shift in range(-10, 11):
        if shift:
            decoys, _ = link(rows, decisions, shift)
            print("prefix displaced seconds", shift, "pairs", len(decoys))
    groups = defaultdict(list)
    for left, right, k, probs in pairs:
        y, z = int(len(left.gaps) >= k), int(len(right.gaps) >= k)
        if len(probs) != 3 or not all(0 <= p <= 1 for p in probs):
            raise ValueError((left.line, probs))
        print("prefix pair", left.rec, left.line, right.rec, right.line, k, y, z,
              *(f"{p:.10f}" for p in probs))
        losses = tuple((p-label)**2 for label in (y, z) for p in probs)
        groups[left.rec[:6]].append((y == z, *losses))
    print("prefix Brier order: primary base cue1 cue2, other base cue1 cue2")
    all_rows, averages = [], []
    for tag, values in sorted(groups.items()):
        average = [mean(column) for column in zip(*values)]
        print("prefix", tag, "agree", sum(x[0] for x in values), "of", len(values),
              *(f"{x:.8f}" for x in average[1:]))
        all_rows.extend(values)
        averages.append(average)
    if all_rows:
        print("prefix agreement", sum(x[0] for x in all_rows), "of", len(all_rows))
        for name, values in (("pooled", all_rows), ("equal date", averages)):
            print("prefix", name, "agreement fraction and scores",
                  *(f"{mean(column):.8f}" for column in zip(*values)))
    return [(a.line, b.line, k) for a, b, k, _ in pairs]


def synthetic():
    tag = "sw078a"
    other, lag = CLOCKS[tag]
    a = Row(2, tag, lag+100*MS, (80*MS, 90*MS))
    b = Row(3, other, 0, (81*MS, 89*MS, 120*MS))
    rows = {tag: {2: a}, other: {3: b}}
    cases = [(tag, 2, 3, .2, .3, .4)]
    matches, _ = link(rows, cases)
    assert len(matches) == 1  # Both inclusive limits, different outcomes.
    assert not link(rows, cases*2)[0] and not link(rows, cases, 1)[0]
    assert not candidates(a, [Row(4, other, -1, b.gaps)], 3, lag)
    assert not candidates(a, [Row(4, other, 0, (81*MS+1, 89*MS))], 3, lag)
    assert not candidates(a, [Row(4, other, 0, (80*MS,))], 3, lag)
    rows[other][4] = Row(4, other, 0, a.gaps)
    assert link(rows, cases)[1]["ambiguous"] == 1
    del rows[other][4]
    rows[tag][5] = Row(5, tag, lag, a.gaps)
    assert link(rows, cases)[1]["reverse ambiguity"] == 1
    print("Passed synthetic prefix checks.")


if __name__ == "__main__":
    synthetic()
