"""T-4035. Directly enumerate integer shifts and sort the merged starts."""
import csv
from bisect import bisect_left, bisect_right
from collections import Counter
from decimal import Decimal as D
from fractions import Fraction
from itertools import groupby
from math import lcm
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shifts import evaluate, profile


def blocks(path):
    names = "106a 114a 119a 061b 078a 085a 090a 091a 097a 100a 103a 115b 133a 134a"
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    for tag in names.split():
        data = sorted((Fraction(row["TsTo"]), row["REC"], row["Focal"],
                       Fraction(row["Duration"])) for row in rows if row["Tag"] == "sw"+tag)
        current = []
        for time, items in groupby(data, lambda x: x[0]):
            same = list(items)
            _, rec, role, length = same[0]
            skip = len(same) != 1 or role not in ("1.0", "0.0")
            if current and (skip or rec != prior or time > current[-1][0]+10):
                yield tag, current
                current = []
            if not skip:
                current.append((time, int(role[0]), length))
                prior = rec
        if current:
            yield tag, current


def brute(block):
    unit = lcm(1000, *(v.denominator for t, _, d in block for v in (t, d)))
    dt = unit//1000
    broad, primary = Counter(), Counter()
    w = [(int(t*unit), int(d*unit)) for t, label, d in block if label]
    o = [(int(t*unit), int(d*unit)) for t, label, d in block if not label]
    if not w or not o:
        return Counter({0: 1}), Counter({0: 1}), 0
    want = sum(x < y+b and y < x+a for x, a in w for y, b in o)
    first = sorted(x-y-b for x, a in w for y, b in o)
    after = sorted(x+a-y for x, a in w for y, b in o)
    expected = sum(u[1] != v[1] for u, v in zip(block, block[1:]))
    span = (block[-1][0]-block[0][0])//2
    fixed = [(x, 1) for x, _ in w]
    count = 0
    # Every candidate has span < 2*(span+1) seconds.
    limit = 2*(span+1)*unit
    lo = (w[-1][0]-o[0][0]-limit)//dt+1
    hi = (w[0][0]-o[-1][0]+limit-1)//dt
    for j in range(lo, hi+1):
        z = j*dt
        crossing = bisect_left(first, z)-bisect_right(after, z)
        if crossing != want:
            continue
        timeline = sorted(fixed + [(x+z, 0) for x, _ in o])
        if (timeline[-1][0]-timeline[0][0])//(2*unit) != span:
            continue
        switches = value = 0
        for (x, u), (y, v) in zip(timeline, timeline[1:]):
            if y == x or y-x > 10*unit:
                break
            if u != v:
                switches += 1
                if unit < 10*(y-x) <= 10*unit:
                    value += u-v
        else:
            broad[value] += 1
            count += switches
            if (switches == expected and timeline[0][1] == block[0][1]
                    and timeline[-1][1] == block[-1][1]):
                primary[value] += 1
    return broad, primary, count


def main(path):
    rows = evaluate(path)
    totals = Counter()
    for i, (row, (tag, block)) in enumerate(zip(rows, blocks(path), strict=True)):
        h, k, s = brute(block)
        assert (row.tag, row.marks) == (tag, len(block)), i
        assert (row.broad, row.primary, row.switch_sum) == (h, k, s), i
        totals["blocks"] += 1
        if row.switches:
            totals["mixed"] += 1
            totals["broad"] += h.total()
            totals["primary"] += k.total()
    print("agreed", dict(totals))
    # Additional implementation checks after scoring. Exact threshold ties,
    # decimal residues, mixed endpoints and long within-stream intervals.
    groups = ["0 .1 1 2", "0 .0001 1.0001 2.0001", "0 10 20 30",
              "0 .5 10.5 20.5", "0 1.00001 1.99999 11.99999"]
    n = 0
    for times in groups:
        for word in ("1010", "0110", "1001", "1100"):
            block = [(D(t), role == "1", D(".1")) for t, role in zip(times.split(), word)]
            r = profile("synthetic", block)
            rational = [(Fraction(t), role, Fraction(d)) for t, role, d in block]
            assert (r.broad, r.primary, r.switch_sum) == brute(rational)
            n += 1
    print("extra implementation checks", n)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O for the checks.")
    main(sys.argv[1])
