"""T-1816 timing check on S19A. See PLAN.md for sources and decision rules."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from decimal import Decimal, ROUND_HALF_UP
from hashlib import sha256
from pathlib import Path
import csv
import io
import sys

US = 1_000_000
ORIGINAL = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
REPAIRED = "8351d107d0d365ebe27d778b8a428c37c540effe7d870628b4e52e71407d9de4"
# Date, tag, on, off, original other, wearer, selected, late, >=60 s.
CONTROLS = """\
2014-04-16 14_106a 9925 30598 20 23 31 19 3
2014-04-29 14_119b 0 31572 40 54 59 49 10
2015-03-02 15_061b 0 26738 857 406 793 515 53
2015-03-19 15_078a 0 35538 112 70 102 55 9
2015-03-26 15_085a 0 34153 227 199 291 245 40
2015-03-31 15_090b 0 32423 255 40 180 146 26
2015-04-01 15_091b 5373 29500 74 54 103 66 11
2015-04-07 15_097a 0 23060 29 15 41 26 3
2015-04-10 15_100b 0 33917 115 55 96 68 9
2016-04-12 16_103a 0 22118 87 47 132 112 22
2016-04-24 16_115b 0 2908 37 7 38 24 6
2016-05-12 16_133a 0 22222 20 30 27 25 5
2016-05-13 16_134a 0 13194 25 17 30 24 6
"""
ORIGINAL_BINS = [[0, 199, 189, 20], [78, 58, 89, 48],
                 [287, 185, 175, 78], [184, 91, 185, 57]]


def check(ok, label):
    if not ok:
        raise ValueError(label)


def micros(x):
    return int((x * US).to_integral_value(rounding=ROUND_HALF_UP))


def kind(row):
    name = row["guy_coda_type"]
    n = Decimal(row["nClicks"])
    if name.startswith("1+1+3"):
        return 0
    if name.startswith("5R"):
        return 1
    return 2 if n == 4 else 3 if n >= 6 else 4


def table(blob, expected, tags):
    check(sha256(blob).hexdigest() == expected, "wrong input version")
    records = defaultdict(list)
    for row in csv.DictReader(io.StringIO(blob.decode("utf-8-sig"), newline="")):
        tag = row["Date"][-2:] + "_" + row["Tag"][2:]
        if tag in tags and row["Focal"]:
            start = Decimal(row["TsTo"])
            end = start + sum(Decimal(row[f"ICI{i}"] or 0) for i in range(1, 41))
            role = Decimal(row["Focal"])
            check(role in (0, 1), "unrecognised role")
            records[tag].append((micros(start), micros(end), int(role), kind(row)))
    return records


def calendar(rows, tag, on, off):
    rows = sorted(rows)
    ends = sorted((end, role) for j, (start, end, role, _) in enumerate(rows)
                  if (j == 0 or start - rows[j-1][0] >= 10000)
                  and on * US <= start and end < off * US)
    roles = [[x for x, f in ends if f == role] for role in (0, 1)]
    chains = []
    for end, _ in ends:
        if not chains or end - chains[-1][-1] > 60 * US:
            chains.append([])
        chains[-1].append(end)
    result = []
    for chain in chains:
        steps = range(chain[0] // US + 5, chain[-1] // US + 6, 5)
        possible = [r for r in steps if r >= 40 and r + 60 < off - 5]
        if len(possible) < 16:
            continue
        block = []
        for r in possible:
            t = r // 5 * 5
            final = t >= on + 45 and t + 65 < off - 5
            if tag == "15_078a" and t - 10 <= 3999 <= t + 31:
                final = False
            first = chain[bisect_left(chain, (r - 5) * US)]
            flags = [int(bisect_left(v, (t - 5) * US) < bisect_left(v, t * US)) for v in roles]
            block.append((r, t, final, first, *flags))
        result.append(block)
    return list(map(len, roles)), result


def group(end, t):
    lag = end - t * US
    return bisect_right((0, 10 * US, 60 * US), lag)


def compare(left, right, total):
    # This shortcut deliberately stops if published totals do not exhaust the
    # upper bound or if any earlier step can be missing on these dates.
    shape = lambda blocks: [[x[:3] for x in block] for block in blocks]
    check(shape(left) == shape(right), "different potential steps")
    ticks = [x[1] for block in left for x in block if x[2]]
    check(len(set(ticks)) == len(ticks) == total, "cannot force every selected step")
    check(all(x[2] for block in left for x in block), "unforced step before rounding screen")
    tally = Counter(chains=len(left), total=total)
    for a, b in zip(left, right, strict=True):
        for i, (x, y) in enumerate(zip(a, b, strict=True)):
            t = x[1]
            # j indexes the sixteenth survivor under a common deletion pattern.
            for j in range(15, len(a)):
                p, q = a[max(i, j)][3], b[max(i, j)][3]
                check(group(p, t) == group(q, t), "delay class changed")
                check((p == t * US) == (q == t * US), "tie status changed")
                tally["pairs"] += 1
                tally["different_time"] += p != q
            # The published count forces survivor 16 to be in position 16.
            p, q = a[max(i, 15)][3], b[max(i, 15)][3]
            tally["earlier"] += p > q
            tally["later"] += p < q
            tally["other_changed"] += x[4] != y[4]
            tally["wearer_changed"] += x[5] != y[5]
            tally["late"] += p >= t * US
            tally["long"] += p >= (t + 60) * US
            tally["tie"] += p == t * US
            for version, row, end in (("original", x, p), ("repaired", y, q)):
                tally[version, "step_only"] += row[3] >= t * US
                tally[version, 2 * row[4] + row[5], group(end, t)] += 1
    return tally


def run(original, repaired):
    fields = [line.split() for line in CONTROLS.splitlines()]
    tags = {line[1] for line in fields}
    old = table(original, ORIGINAL, tags)
    new = table(repaired, REPAIRED, tags)
    daily = {}
    cols = ("total", "late", "long", "earlier", "later", "other_changed", "wearer_changed")
    for date, tag, *nums in fields:
        on, off, other, wearer, total, late, long_wait = map(int, nums)
        counts, before = calendar(old[tag], tag, on, off)
        _, after = calendar(new[tag], tag, on, off)
        check(counts == [other, wearer], date + " original counts")
        d = compare(before, after, total)
        check((d["late"], d["long"]) == (late, long_wait), date + " original delays")
        daily[date] = d
    all_days = sum(daily.values(), Counter())
    check(not all_days["tie"] and all_days["original", "step_only"] == 889, "original timing")
    print("date", *cols)
    for date, d in daily.items():
        print(date, *(d[c] for c in cols))
    for label, totals in (("all", all_days), ("without-2015-03-02", all_days - daily["2015-03-02"])):
        print(label, *(totals[c] for c in cols))
    print("chains, pairs, changed times across pairs",
          all_days["chains"], all_days["pairs"], all_days["different_time"])
    for version in ("original", "repaired"):
        cells = [[all_days[version, i, j] for j in range(4)] for i in range(4)]
        if version == "original":
            check(cells == ORIGINAL_BINS, "original role and time counts")
        print(version, "late ignoring 16-step threshold", all_days[version, "step_only"])
        for role, counts in zip(("neither", "wearer", "other", "both"), cells, strict=True):
            print(role, *counts)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("use replay.py ORIGINAL.csv BOTH.csv")
    run(Path(sys.argv[1]).read_bytes(), Path(sys.argv[2]).read_bytes())
