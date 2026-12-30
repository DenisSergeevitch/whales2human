"""Whole-date label audit. Python 3.11+, no downloads. See plan.md."""

import argparse
import sys
from collections import Counter, defaultdict
from dataclasses import replace
from fractions import Fraction
from itertools import product
from pathlib import Path
from statistics import mean, median

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import third_click as original

NAMES = ("second", "pace", "change", "spread", "short", "long")
K = range(len(NAMES))


def features(case):
    x, y = case.a.gaps[:2]
    # Twice the feature in microseconds keeps the half-sum exact.
    return 2 * y, x + y, 2 * (y - x), 2 * abs(y - x), 2 * min(x, y), 2 * max(x, y)


def forecast(q, training):
    weights = (1500, 600, 600, 600, 15, 6, 10_000_000)
    history = q.features()
    distances = [
        (sum(w * abs(a - b) for w, a, b in zip(weights, history, h)), r.b.row, r)
        for r, h in training
        if r.day != q.day
    ]
    if len(distances) < 15:
        return None
    peers = [r for _, _, r in sorted(distances)[:15]]
    center = tuple(map(median, zip(*(features(r) for r in peers))))
    # Working unit for predictions and losses is 1/8 microsecond.
    return (
        8 * median(r.b.gaps[1] for r in peers),
        tuple(v - m for v, m in zip(features(q), center)),
    )


def paired(cases, show):
    training = [(q, q.features()) for q in cases]
    groups = defaultdict(list)
    full = defaultdict(list)
    for q in cases:
        prefix = replace(
            q,
            b=replace(q.b, gaps=q.b.gaps[:1]),
            crowded=False,
            a=replace(q.a, gaps=q.a.gaps[:2]),
            p=replace(q.p, gaps=q.p.gaps[:2]),
        )
        result = forecast(prefix, training)
        assert result == forecast(q, training)
        if result is None:
            continue
        base, adj = result
        error = base - 8 * q.b.gaps[1]
        full[q.day].append((abs(error), abs(error + adj[0])))
        groups[q.b.rec, q.a.role, q.b.role].append((q, error, adj))

    n = sum(map(len, full.values()))
    print("issued/scored, abstained on training", n, len(cases) - n)
    print(
        "all dates history, second MAE ms",
        *(
            round(mean(mean(row[j] for row in rows) for rows in full.values()) / 8000, 5)
            for j in (0, 1)
        ),
    )
    dates = defaultdict(list)
    for rows in groups.values():
        if len(rows) == 1:
            continue
        for i, (q, error, adj) in enumerate(rows):
            donor, _, control = rows[i - 1]
            losses = tuple(abs(error + a) for a in adj + control)
            dates[q.day].append((q.b.row, abs(error), losses))
            if show:
                print(
                    "case P A B donorB history real[6] shifted[6] (1/8 us)",
                    q.p.row,
                    q.a.row,
                    q.b.row,
                    donor.b.row,
                    abs(error),
                    *losses,
                )
    print("groups, singletons", len(groups), sum(len(g) == 1 for g in groups.values()))
    return dict(sorted(dates.items()))


def date_gains(rows):
    # History minus each MAE in ms, first real then displaced.
    return tuple(
        Fraction(sum(base - loss[j] for _, base, loss in rows), len(rows) * 8000) for j in range(12)
    )


def count_flags(gains):
    """Select anew in every labeling, including the observed labeling."""
    worlds = []
    for bits in product((0, 6), repeat=len(gains)):
        real = [mean(g[b + j] for b, g in zip(bits, gains)) for j in K]
        delta = [real[j] - mean(g[6 - b + j] for b, g in zip(bits, gains)) for j in K]
        worlds.append((real, delta))
    scores = [delta for _, delta in worlds]
    ranks = [[sum(other[j] >= d[j] for other in scores) for j in K] for d in scores]
    counts = [0] * 5
    strict = [0] * 5
    for i, (real, d) in enumerate(worlds):
        best = min(K, key=ranks[i].__getitem__)
        biggest = max(K, key=d.__getitem__)
        tails = [
            ranks[i][0],
            min(ranks[i]),
            sum(min(r) <= min(ranks[i]) for r in ranks),
            ranks[i][biggest],
            sum(max(t) >= max(d) for t in scores),
        ]
        if i == 0:
            print(
                "actual: min-tail and max-ms winners",
                NAMES[best],
                NAMES[biggest],
                "tails",
                tails,
                "/",
                len(worlds),
            )
        for k, j in enumerate((0, best, best, biggest, biggest)):
            if 20 * tails[k] <= len(worlds):
                counts[k] += 1
                strict[k] += real[j] >= 2
    print("flags", counts, "also >=2ms", strict, "/", len(worlds))
    return counts, strict


def report(dates, omissions=False):
    gains = {day: date_gains(rows) for day, rows in dates.items()}
    for day, g in gains.items():
        print(
            day,
            len(dates[day]),
            "shifted minus real ms",
            *(f"{float(g[j] - g[6 + j]):+.4f}" for j in K),
        )
    all_rows = [r for block in dates.values() for r in block]
    history = mean(mean(r[1] for r in rows) for rows in dates.values()) / 8000
    print(len(all_rows), "history ms", round(history, 5))
    print("cue real shifted active_dates wins/ties/losses_vs_history worst_error_ms/B")
    for j in K:
        avg = [history - float(mean(g[k] for g in gains.values())) for k in (j, 6 + j)]
        wins = Counter((e > l[j]) - (e < l[j]) for _, e, l in all_rows)
        worst, line = max((l[j], row) for row, _, l in all_rows)
        print(
            NAMES[j],
            *(round(a, 5) for a in avg),
            sum(g[j] != g[j + 6] for g in gains.values()),
            wins[1],
            wins[0],
            wins[-1],
            worst / 8000,
            line,
        )
    count_flags(list(gains.values()))
    if omissions:
        for day in gains:
            print("omit", day)
            count_flags([g for d, g in gains.items() if d != day])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dialogues", type=Path)
    parser.add_argument("--cases", action="store_true")
    args = parser.parse_args()
    cases = original.opportunities(original.read(args.dialogues))
    dates = paired(cases, args.cases)
    report(dates, True)
    largest = Counter(q.day for q in cases).most_common(1)[0][0]
    print("refit without", largest)
    report(paired([q for q in cases if q.day != largest], False))
    print("refit without triples using 52 or 129")
    report(paired([q for q in cases if not {52, 129} & {q.a.row, q.b.row, q.p.row}], False))


if __name__ == "__main__":
    main()
