"""Independent source-line check and forward replay using raw decimal gaps."""

import csv
import hashlib
import sys
from collections import defaultdict
from decimal import Decimal as D
from itertools import accumulate
from math import exp
from pathlib import Path
from statistics import mean, median

path = Path(sys.argv[1])
if (
    hashlib.sha256(path.read_bytes()).hexdigest()
    != "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
):
    raise ValueError("unexpected S19A release")

days = defaultdict(list)
start, gaps, count = {}, {}, {}
with path.open(encoding="utf-8-sig") as f:
    for i, row in enumerate(csv.DictReader(f), 2):
        days[row["Tag"]].append(i)
        start[i] = D(row["TsTo"])
        count[i] = int(D(row["nClicks"]))
        gaps[i] = []
        for j in range(1, 41):
            gap = D(row[f"ICI{j}"] or 0)
            if not gap.is_finite() or gap <= 0:
                break
            gaps[i].append(gap)


def agrees(i, j, n):
    return len(gaps[j]) >= n and all(
        exp(-0.15) <= gaps[i][m] / gaps[j][m] <= exp(0.15) for m in range(n)
    )


# A superset of every earlier comparison set, even before any screening.
b = 3100
earlier = [j for j in days["sw103a"] if start[j] < start[b] and agrees(b, j, 3)]
assert earlier == [3096, 3099] and count[b] == 4
ref = [3096, 3105, 3205]
assert all(agrees(b, j, 3) and count[j] == 5 for j in ref)
delay = start[3101] - start[b] - sum(gaps[b])
margin = median(gaps[j][3] for j in ref) - delay - D(".15")
print("earlier raw", earlier, "entry after fourth (s)", delay, "margin (s)", margin)
assert delay > 0 and margin > 0

# Walk in acquisition order, storing qualifying prefixes for later forecasts.
wait = D(".15")
losses, hits = [], []
total = 0
close = []
shifts = {D("-.003"): [], D(".003"): []}
for day in sorted({tag[2:5] for tag in days}):
    tag = max((x for x in days if x[2:5] == day), key=lambda x: len(days[x]))
    history = defaultdict(list)
    costs = []
    order = sorted(days[tag], key=start.get)
    for pos, i in enumerate(order):
        if pos and start[i] - start[order[pos - 1]] <= wait:
            continue
        a = start[order[pos + 1]] - start[i] if pos + 1 < len(order) else D("Infinity")
        times = [t for t in accumulate(gaps[i]) if t < 15]
        for n in range(2, len(times) + 1):
            t = times[n - 1]
            if not wait < t < a:
                continue
            pool = history[n]
            pool.append((i, times[n] - t if n < len(times) else None))
            peers = []
            for j, g in reversed(pool):
                if start[i] - start[j] >= 15 and agrees(i, j, n):
                    peers.append(g)
                    if len(peers) == 5:
                        break
            if len(peers) < 3 or peers.count(None) * 5 > len(peers):
                continue
            mark = t + median(g for g in peers if g) - wait
            if not t < mark < 15 or (n < len(times) and times[n] <= mark):
                continue
            if len(gaps[i]) + 1 != count[i]:
                continue
            y = int(n == len(times))
            if a <= mark:
                hits.append((i, n + 1, y))
                if a - t <= D(".003"):
                    close.append((i, n + 1, a - t <= D(".001")))
            # Post-score: perturb just the cue on these fixed steps.
            for dt, changed in shifts.items():
                if (t < a + dt <= mark) != (a <= mark):
                    changed.append((i, n + 1, y))
            error = peers.count(None) / len(peers) - y
            costs.append(
                [
                    error**2,
                    (error + 0.05 * (a <= mark)) ** 2,
                    (error + 0.05 * (a + wait <= mark)) ** 2,
                ]
            )
    if costs:
        losses.append([mean(col) for col in zip(*costs)])
        total += len(costs)

print("within 3 ms (line, k, within 1 ms)", close)
print("prefix steps", total, "exposed (line, k, stop)", hits)
print("date means", *(f"{mean(col):.9f}" for col in zip(*losses)))
for dt, changed in shifts.items():
    print("shift (s)", dt, "changed (line, k, stop)", changed)
