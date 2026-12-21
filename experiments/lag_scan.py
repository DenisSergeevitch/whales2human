"""Exact within-recording lag scan on the published W03 opportunities."""
import csv
from itertools import product
from pathlib import Path


def scan(rows, omitted):
    data = [r for r in rows if r["date"] != omitted]
    groups = {}
    for row in data:
        groups.setdefault(row["recording"], []).append(row)
    sizes = list(map(len, groups.values()))
    cuts = sorted({r["lag"] for r in data})[:-1]
    histories = []
    for offsets in product(*(range(n) for n in sizes)):
        hits = []
        for group, shift in zip(groups.values(), offsets):
            for i, row in enumerate(group):
                if group[(i + shift) % len(group)]["both_split"] == "1":
                    hits.append(row["lag"])
        histories.append([sum(x <= c for x in hits) for c in cuts])

    # Every column uses the same denominator. Rank each history against
    # all rotations, including itself, before optimizing its cutoff.
    ranks = [[sum(other[j] >= count for other in histories)
              for j, count in enumerate(h)] for h in histories]
    best = list(map(min, ranks))
    fixed = max(i for i, c in enumerate(cuts) if c <= 250)
    tail = sum(b <= best[0] for b in best)
    print(omitted, len(data), sizes, len(histories), histories[0][fixed],
          ranks[0][fixed], cuts[ranks[0].index(best[0])], best[0], tail,
          best.count(min(best)))


if __name__ == "__main__":
    with Path(__file__).with_name("paired-starts.csv").open(newline="") as f:
        rows = [dict(r, lag=float(r["lag_ms"])) for r in csv.DictReader(f)]
    print("omit pairs sizes rotations hits250 tail250 best_ms raw scan floor")
    for date in ["all", *sorted({r["date"] for r in rows})]:
        scan(rows, date)
    print("date pair lag_ms observed predicted250")
    for r in rows:
        print(r["date"], r["earlier"], r["later"], r["lag"],
              r["both_split"], int(r["lag"] <= 250))
