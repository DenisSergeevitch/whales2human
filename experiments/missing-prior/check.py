"""Count by middle mark and use only necessary conditions on competing starts."""

import sys
from collections import Counter
from hashlib import sha256
from itertools import product
from math import fsum, sqrt
from pathlib import Path

import soundfile
import xlrd


def count(pool, label):
    ties, brackets = Counter(), Counter()
    for i in pool:
        others = [j for j in pool if (margin[j] >= 0) != (margin[i] >= 0)]
        for j in others:
            if j < i and span[j] == span[i]:
                ties[b[i] + b[j]] += 1
        left = [j for j in others if span[j] < span[i]]
        right = [j for j in others if span[j] > span[i]]
        for j, k in product(left, right):
            brackets[b[i] + b[j] + b[k]] += 1
    print(label, len(pool), "ties, brackets by number of B rows", dict(ties), dict(brackets))


base = Path(sys.argv[1]) / "sw140b_Coda_25"
xls, flac = base.with_suffix(".xls"), base.with_suffix(".flac")
for path, manifest in [(xls, "inputs"), (flac, "may-audio")]:
    source = Path(__file__).resolve().parents[1] / (manifest + ".sha256")
    pins = dict(line.split()[::-1] for line in source.read_text().splitlines() if " S04/" in line)
    if sha256(path.read_bytes()).hexdigest() != pins["S04/" + path.name]:
        raise ValueError("input changed")
data = xlrd.open_workbook(str(xls)).sheet_by_name("Sheet1")
samples, rate = soundfile.read(flac)
assert rate == 60000 and samples.ndim == 1
rows = range(2, data.nrows + 1)
b = {i: int(data.cell_value(i - 1, 1)) for i in rows}
raw = {i: [v for v in data.row_values(i - 1, 4) if v != ""] for i in rows}
ticks = {i: [round(v * 1e6) for v in raw[i]] for i in rows}
five = [i for i in rows if len(ticks[i]) == 5]
span = {i: ticks[i][-1] - ticks[i][0] for i in five}
margin = {i: 5 * ticks[i][2] - 3 * ticks[i][-1] - 2 * ticks[i][0] for i in five}
a = [i for i in five if not b[i]]
c = [i for i in a if margin[i] >= 0]
o = [i for i in a if margin[i] < 0]
print("inversions by O", {i: sum(span[j] < span[i] for j in c) for i in o})
print(
    "smallest absolute C/O duration gap and class margin (us)",
    min(abs(span[i] - span[j]) for i, j in product(c, o)),
    min(abs(margin[i]) for i in a),
)
count(a, "A")
clear = []
for i in five:
    start, end = ticks[i][0], ticks[i][-1]
    blocks = [j for j in rows if j != i and start <= ticks[j][0] <= end + 250000]
    if i == 49:
        for j in blocks:
            left, right = ticks[j][0] - start, end - ticks[j][0]
            print("blocker, margins, half minimum (us)", j, left, right, min(left, right) / 2)
    if not blocks and (end + 250000) * rate < len(samples) * 1000000:
        clear.append(i)
count([i for i in clear if not b[i]], "A without competing starts")
count(clear, "any role without competing starts")
for shift in (0, 1800):
    accepted, high = Counter(), 0
    for i in a:
        for v in raw[i]:
            center = round(v * rate) + shift
            if center < 1200 or center + 60 >= len(samples):
                continue
            top = max(abs(float(samples[j])) for j in range(center - 60, center + 61))
            noise = sqrt(
                fsum(float(samples[j]) ** 2 for j in range(center - 1200, center - 300)) / 900
            )
            accepted[i] += int(top > 0 and top >= 5 * noise)
            high += int(top >= 0.99)
    print(
        "shift, accepted, near scale, complete, row 49",
        shift,
        sum(accepted.values()),
        high,
        sorted(i for i in a if accepted[i] == 5),
        accepted[49],
    )


def cost(i, floor, kept):
    """Work backward from A. No other start can occupy its decision window."""
    start, end = ticks[i][0], ticks[i][-1]
    issue = end + 250000
    if issue * rate >= len(samples) * 1000000 or start - 1 <= floor:
        return None
    if any(start <= ticks[j][0] <= issue for j in kept if j != i):
        return None
    prior = [j for j in kept if b[j] and floor < ticks[j][0] < start]
    if prior:
        # Only the last B start can supply a real history.
        p = max(prior, key=lambda j: ticks[j][0])
        earlier_a = any(
            not b[j] and j != i and ticks[j][0] > ticks[p][0] and ticks[p][-1] < ticks[j][-1] <= end
            for j in kept
        )
        tied = any(j != p and ticks[j][0] == ticks[p][0] for j in prior)
        if p in five and end - 10000000 <= ticks[p][-1] < end and not earlier_a and not tied:
            return 0
        if ticks[p][0] >= start - 1:
            return None
    # In integer time a start one tick before A and an end one tick
    # before its end leave no earlier competing A ending possible.
    assert span[i] >= 4
    return 1


for removed in [set(), {47}, {48}, {47, 48}]:
    keep = set(rows) - removed
    totals = Counter()
    for short, middle, long in product(o, c, o):
        if not (span[short] < span[middle] < span[long]):
            continue
        if not {short, middle, long} <= keep:
            continue
        total, previous = 0, -1
        for row in sorted([short, middle, long], key=lambda j: ticks[j][0]):
            need = cost(row, previous, keep)
            if need is None:
                break
            previous = ticks[row][-1] + 250000
            total += need
        else:
            totals[total] += 1
    print("independent insertions after removing", sorted(removed), dict(totals))
