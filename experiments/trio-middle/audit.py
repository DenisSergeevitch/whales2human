"""Finite timing sensitivity for #2102. Only the original predictions are forecasts."""

import sys
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "who-next"))
import choose

GATE = Fraction(1, 200)


def shifted(m, delta):
    delta = max(20000 - m.x, m.y - 600000, min(600000 - m.x, m.y - 20000, delta))
    diff = m.x - m.y + 2 * delta
    return (diff > 0) - (diff < 0)


def options(m, radius):
    # Endpoints give both extremes. Equality additionally needs even parity.
    signs = {shifted(m, -radius), shifted(m, radius)}
    if (m.x + m.y) % 2 == 0 and abs(m.x - m.y) <= 2 * radius:
        signs.add(0)
    return signs


def gain(case, vote):
    p = choose.adjust(case.q.weights, vote)
    return case.loss[3] - (p - int(case.result == "B")) ** 2


def optimum(cases, radius, best=max):
    """Keep the live row assignments with their best accumulated gain."""
    triples = [tuple(m.i for m in c.q.marks) for c in cases]
    last = {i: k for k, ids in enumerate(triples) for i in ids}
    table = {(): 0}
    for k, (case, ids) in enumerate(zip(cases, triples, strict=True)):
        domains = [options(m, radius) for m in case.q.marks]
        choices = [(s, gain(case, choose.vote(s))) for s in product(*domains)]
        updated = {}
        for state, total in table.items():
            prior = dict(state)
            for signs, value in choices:
                if any(i in prior and prior[i] != s for i, s in zip(ids, signs)):
                    continue
                joined = prior | dict(zip(ids, signs))
                key = tuple(sorted((i, s) for i, s in joined.items() if last[i] > k))
                score = total + value
                updated[key] = best(score, updated.get(key, score))
        table = updated
    return table[()] / len(cases)


def threshold(cases):
    def ceiling(r):
        return mean(optimum(part, r) for part in cases.values())

    low, high = -1, 580000
    if ceiling(high) < GATE:
        print("unreachable")
        return
    while high - low > 1:
        mid = (high + low) // 2
        if ceiling(mid) >= GATE:
            high = mid
        else:
            low = mid
    print(
        "first radius (us)", high, "before / at", fmt(ceiling(low)), fmt(ceiling(high))
    )


def fmt(value):
    return f"{float(value):.9f}"


def report(path):
    cases, audit = choose.panel(path)
    print(path.name)
    fields = ("total", "opening", "busy", "tie", "short", "reference", "issued")
    print("tag", *fields)
    for tag in choose.TAGS:
        print(
            tag,
            *(audit[tag][k] for k in fields),
        )
    outcomes = ("B", "C", "end", "tie", "soon", "self", "other")
    print("vote", *outcomes)
    for vote in (1, -1, 0):
        counts = Counter(c.result for c in cases if c.q.vote == vote)
        print(vote, *(counts[k] for k in outcomes))
    groups = defaultdict(list)
    for c in cases:
        if c.loss:
            groups[c.group].append(c)
    scores = [c for c in cases if c.loss]
    hits = sum(c.hit for c in scores)
    votes = sum(bool(c.q.vote) for c in scores)
    if path.name == "dialogues.csv":
        assert (len(scores), hits, votes) == (182, 40, 87)
    print(
        "scored, B, hits, votes",
        len(scores),
        sum(c.result == "B" for c in scores),
        hits,
        votes,
    )
    print("misses A/B/C/next (row numbers)")
    for c in scores:
        if c.q.vote and not c.hit:
            print("/".join(map(str, [*(m.i for m in c.q.marks), c.target])))
    print(
        "group n hits votes mutable history order reverse minGain maxGain looseMax shift- shift+"
    )
    rows = {}
    for g, part in sorted(groups.items()):
        possible = [
            {choose.vote(s) for s in product(*(options(m, 1000) for m in c.q.marks))}
            for c in part
        ]
        rows[g] = (
            *(mean(c.loss[j] for c in part) for j in (3, 4, 5)),
            optimum(part, 1000, min),
            optimum(part, 1000),
            mean(max(gain(c, v) for v in vs) for c, vs in zip(part, possible)),
            *(
                mean(
                    gain(c, choose.vote([shifted(m, d) for m in c.q.marks]))
                    for c in part
                )
                for d in (-1000, 1000)
            ),
        )
        print(
            g,
            len(part),
            sum(c.hit for c in part),
            sum(bool(c.q.vote) for c in part),
            sum(len(v) > 1 for v in possible),
            *map(fmt, rows[g]),
        )
    # Post-score illustrations of shared marks at the S01 boundaries.
    if path.name == "dialogues.csv":
        for i, d in ((3015, 1638), (3366, 130)):
            for c in scores:
                if i in (m.i for m in c.q.marks):
                    v = choose.vote(
                        [shifted(m, d if m.i == i else 0) for m in c.q.marks]
                    )
                    print(
                        "row",
                        i,
                        "shift",
                        d,
                        "at",
                        c.q.a.i,
                        "vote",
                        c.q.vote,
                        "to",
                        v,
                        "outcome",
                        c.result,
                    )
    print("omit group history order reverse minGain maxGain looseMax shift- shift+")
    for drop in [None, *rows]:
        subset = {g: groups[g] for g in rows if g != drop}
        averages = tuple(map(mean, zip(*(rows[g] for g in subset))))
        print("omit", drop, *map(fmt, averages))
        if drop in (None, "061b"):
            threshold(subset)


if __name__ == "__main__":
    for source in list(choose.inputs(sys.argv[1])):
        report(source)
