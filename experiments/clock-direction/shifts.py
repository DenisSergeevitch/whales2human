"""T-4035. Count neighboring marks by sweeping the allowed phase offsets."""
import csv
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
from typing import NamedTuple

DIGEST = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
TAGS = "106a 114a 119a 061b 078a 085a 090a 091a 097a 100a 103a 115b 133a 134a".split()
GROUPS = dict(A="106a 061b 115b".split(), UF="078a 085a 090a".split(),
              S="119a 091a 097a".split(), J="114a 100a 133a 134a".split())


def panel(path):
    if sha256(Path(path).read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Check the S19A version and line endings")
    tags = defaultdict(list)
    counts = Counter()
    with open(path, newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            counts["rows"] += 1
            tag = row["Tag"]
            if tag[:2] != "sw" or tag[2:] not in TAGS:
                counts["other views"] += 1
                continue
            tags[tag[2:]].append((Decimal(row["TsTo"]), row["REC"],
                                  row["Focal"], Decimal(row["Duration"])))
    result = []
    for tag in TAGS:
        rows = tags[tag]
        freq = Counter(t for t, *_ in rows)
        block = []
        for t, rec, role, dur in sorted(rows):
            bad = freq[t] != 1 or role not in ("0.0", "1.0")
            if block and (bad or rec != last or t-block[-1][0] > 10):
                result.append((tag, block))
                block = []
            if bad:
                counts["tie" if freq[t] != 1 else "invalid"] += 1
                continue
            if not dur.is_finite() or dur <= 0:
                raise ValueError("invalid duration")
            last = rec
            block.append((t, role == "1.0", dur))
        if block:
            result.append((tag, block))
    print("rows, other views, ties, invalid roles",
          *(counts[k] for k in ("rows", "other views", "tie", "invalid")))
    return result


class Profile(NamedTuple):
    tag: str
    marks: int
    switches: int
    wo: int
    ow: int
    broad: Counter
    primary: Counter
    switch_sum: int

    @property
    def score(self):
        return self.wo-self.ow

    @property
    def residual(self):
        return self.score-F(sum(k*n for k, n in self.primary.items()), self.primary.total())


def split(block):
    places = max(3, max(-z.as_tuple().exponent for t, _, d in block for z in (t, d)))
    scale = 10**places
    w, o = [], []
    for t, first, d in block:
        assert t*scale == int(t*scale) and d*scale == int(d*scale)
        (w if first else o).append((int(t*scale), int(d*scale)))
    return w, o, scale//1000


def bridges(left, other, sign, ten, interval):
    # Any within-stream gap >10 s must contain an event of the other stream.
    needed = 0
    for (u, _), (v, _) in zip(left, left[1:]):
        if v-u <= ten:
            continue
        needed += 1
        ranges = sorted((u-t+1, v-t) if sign == 1 else (t-v+1, t-u)
                        for t, _ in other)
        a, b = ranges[0]
        for lo, hi in ranges[1:]:
            if lo > b:
                interval(6, a, b)
                a = lo
            b = max(b, hi)
        interval(6, a, b)
    return needed


def profile(tag, block):
    n = len(block)
    w, o, step = split(block)
    if not w or not o:
        return Profile(tag, n, 0, 0, 0, Counter({0: 1}), Counter({0: 1}), 0)
    ten, two = 10000*step, 2000*step
    first, last = block[0][1], block[-1][1]
    shift0 = -((o[-1][0]-w[0][0]+ten)//step)
    shift1 = (w[-1][0]-o[0][0]+ten)//step+1
    span = max(w[-1][0], o[-1][0])-min(w[0][0], o[0][0])
    lower = span//two*two
    upper = lower+two
    overlaps = 0
    edges = [(a, b) for a, b in zip(block, block[1:]) if a[1] != b[1]]
    quick = Counter(a[1] for a, b in edges if Decimal(".1") < b[0]-a[0] <= 1)
    delta = defaultdict(lambda: [0]*7)
    delta[shift0]
    delta[shift1]

    def interval(col, a, b):
        # Include a, exclude b, in integer ticks. Shift by whole ms only.
        i, j = max(shift0, -(-a//step)), min(shift1, -(-b//step))
        if i < j:
            delta[i][col] += 1
            delta[j][col] -= 1

    def cut(value):
        for i in (value//step, value//step+1):
            if shift0 < i < shift1:
                delta[i]

    for t in (lower, upper):
        cut(w[-1][0]-o[0][0]-t)
        cut(w[0][0]-o[-1][0]+t)
    cut(w[0][0]-o[0][0])
    cut(w[-1][0]-o[-1][0])
    need = bridges(w, o, 1, ten, interval)+bridges(o, w, -1, ten, interval)
    for i, (a, dw) in enumerate(w):
        for j, (b, do) in enumerate(o):
            c = a-b
            overlaps += -dw < c < do
            interval(0, c-do+1, c+dw)  # overlap
            interval(1, c, c+1)        # forbidden tie
            # x = offset-c. W immediately precedes O iff 0 < x <
            # both the next W gap and the preceding O gap.
            hi = shift1*step-c
            if i+1 < len(w):
                hi = min(hi, w[i+1][0]-a)
            if j:
                hi = min(hi, b-o[j-1][0])
            interval(2, c+1, c+hi)
            interval(3, c+100*step+1, c+min(hi, 1000*step+1))
            interval(5, c+ten+1, c+hi)
            hi = c-shift0*step+1
            if j+1 < len(o):
                hi = min(hi, o[j+1][0]-b)
            if i:
                hi = min(hi, a-w[i-1][0])
            interval(2, c-hi+1, c)
            interval(4, c-min(hi-1, 1000*step), c-100*step)
            interval(5, c-hi+1, c-ten)

    broad, primary = Counter(), Counter()
    switch_sum = 0
    points = sorted(delta)
    acc = [0]*7
    baseline = False
    for x, y in zip(points, points[1:]):
        acc = [a+b for a, b in zip(acc, delta[x])]
        ov, tie, turns, wo, ow, long_gap, filled = acc
        if ov != overlaps or tie or long_gap or filled != need:
            continue
        offset = x*step
        start, end = o[0][0]+offset, o[-1][0]+offset
        duration = max(w[-1][0], end)-min(w[0][0], start)
        if not lower <= duration < upper:
            continue
        broad[wo-ow] += y-x
        switch_sum += (y-x)*turns
        if (turns != len(edges) or (w[0][0] < start) != first
                or (w[-1][0] > end) != last):
            continue
        primary[wo-ow] += y-x
        if x <= 0 < y:
            assert (wo, ow) == (quick[True], quick[False])
            baseline = True
    assert baseline
    return Profile(tag, n, len(edges), quick[True], quick[False], broad,
                   primary, switch_sum)


def evaluate(path):
    blocks = panel(path)
    directions = Counter(x[1] for _, b in blocks for x, y in zip(b, b[1:])
                         if x[1] != y[1])
    check = (sum(len(b) for _, b in blocks), len(blocks),
             sum(any(x[1] != b[0][1] for x in b) for _, b in blocks),
             sum(x[1] != y[1] for _, b in blocks for x, y in zip(b, b[1:])))
    assert check == (2888, 221, 109, 1278), check
    rows = [profile(tag, block) for tag, block in blocks]
    shifts = sum(r.broad.total() for r in rows if r.switches)
    expected = sum(F(r.switch_sum, r.broad.total()) for r in rows)
    print("marks, blocks, mixed, switches", *check)
    print("all switches WO OW", directions[True], directions[False])
    print("matched shifts, expected switches", shifts, f"{float(expected):.6f}")
    assert shifts == 247691 and round(expected, 2) == F(128816, 100)
    return rows
