"""Recount S01 clock links. Stay and speed are published labels from #1364."""
import csv
import hashlib
import sys
from collections import defaultdict
from decimal import Decimal as D
from pathlib import Path
from statistics import median

cases = [
    (1532, "078a", 1, 0), (2061, "090b", 1, 0), (2067, "090b", 0, 0),
    (2100, "090b", 1, 1), (2152, "090b", 0, 0), (2227, "090b", 0, 0),
    (2398, "090a", 1, 1), (2472, "090a", 1, 1), (2645, "091b", 1, 1),
    (2765, "091a", 1, 1), (2827, "091a", 1, 1), (3467, "119b", 0, 0),
]


def fit(links):
    bins = defaultdict(list)
    for delta in links:
        bins[round(delta)].append(delta)
    peak = max(map(len, bins.values()), default=0)
    modes = [k for k in bins if len(bins[k]) == peak]
    if peak < 5 or len(modes) != 1:
        return None, None, peak
    return modes[0], median(bins[modes[0]]), peak


def matches(left, right):
    for t, g in left:
        for u, h in right:
            if len(g) == len(h) and all(abs(x-y) < D(".002") for x, y in zip(g[:4], h)):
                yield t + sum(g), u + sum(h), u - t


def main(path):
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2":
        raise ValueError(digest)
    tags = defaultdict(dict)
    with path.open(encoding="utf-8-sig", newline="") as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            n = int(row["nClicks"])
            if n >= 5:
                gaps = [D(row[f"ICI{j}"]) for j in range(1, n)]
                tags[row["REC"][2:6]][i] = D(row["TsTo"]), gaps

    scores = defaultdict(list)
    print("line A B fast full_offset full prior A_only peak keep shift_s A_through_five")
    for i, b, stay, speed in cases:
        a, = [name for name in tags if i in tags[name]]
        start, gaps = tags[a][i]
        fast = sum(gaps[:4]) < D(".5")
        links = list(matches(tags[a].values(), tags[b].values()))
        key, offset, count = fit(d for _, _, d in links)
        assert count == {"119": 73, "078": 10, "090": 188, "091": 60}[b[:3]]
        earlier = [(y, d) for x, y, d in links if x < start]
        prior = [d for y, d in earlier if y < start + offset]
        mode, new, peak = fit(prior)
        kept = mode == key
        print(i, a, b, int(fast), offset, count, sum(round(d) == key for d in prior),
              sum(round(d) == key for _, d in earlier), peak, int(kept),
              new - offset if kept else "-",
              sum(x <= start + sum(gaps[:4]) and round(d) == key for x, _, d in links))
        for group in ("all", b[:3], "fast" if fast else "slow"):
            scores[group].append((kept, fast == stay, speed == stay))
        if b[:3] != "090":
            scores["without090"].append((kept, fast == stay, speed == stay))
    print("group n sound speed retained sound speed")
    for group, rows in scores.items():
        good = [r for r in rows if r[0]]
        print(group, len(rows), sum(r[1] for r in rows), sum(r[2] for r in rows),
              len(good), sum(r[1] for r in good), sum(r[2] for r in good))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
