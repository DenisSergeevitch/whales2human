"""Minimize earlier pulse choices on the equal-length panel of #4516."""
from collections import Counter, defaultdict
from csv import DictReader
from decimal import Decimal
from fractions import Fraction as F
from hashlib import sha256
from io import StringIO
from itertools import accumulate, combinations, product
from math import lcm
from pathlib import Path
import sys

BASE = Path(__file__).resolve().parents[2]
P, Q = 6000, 1000009
PINS = {
    "S19A": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "tools/coda-pairs.csv": "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b",
    "tools/shared-clicks.csv": "6a8acf9fd0b114f3bc40c42ffb71ed519d95942727c7453dd05b74b033cffcc2",
    "experiments/s19a-rows/rows.csv": "cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494",
}
DATES = {"sw119": "2014-04-29", "sw078": "2015-03-19", "sw090": "2015-03-31",
         "sw091": "2015-04-01", "sw133": "2016-05-12"}


def load(path, key):
    b = Path(path).read_bytes()
    if key != "S19A":
        b = b.replace(b"\r\n", b"\n")
    assert sha256(b).hexdigest() == PINS[key], key
    return list(DictReader(StringIO(b.decode("utf-8-sig"))))


def panel(path):
    rows = dict(enumerate(load(path, "S19A"), 2))
    starts = Counter((r["Tag"], F(r["TsTo"])) for r in rows.values())
    other = {key: load(BASE/key, key) for key in PINS if key != "S19A"}
    flagged = {int(r["line"]) for r in other["experiments/s19a-rows/rows.csv"]}
    flagged.update(int(r[k]) for r in other["tools/shared-clicks.csv"] if r["table"] == "S19A"
                   for k in ("line", "other_line"))

    def read(i):
        row = rows[i]
        tag, start = row["Tag"], F(row["TsTo"])
        if starts[tag, start] != 1 or (tag == "sw106a" and start >= 30625):
            return
        n = F(row["nClicks"] or "0")
        if n.denominator != 1 or not 3 <= n <= 41:
            return
        gaps = [Decimal(row[f"ICI{k}"] or "0") for k in range(1, int(n))]
        if any(not v.is_finite() or v < Decimal(".015") for v in gaps):
            return
        times = list(accumulate((F(v)*1000 for v in gaps), initial=F(0)))
        shifts = [Decimal(row.get(f"IPI{k}") or "0") for k in range(1, int(n)+1)]
        return [(t, F(s) if s.is_finite() and 0 < s <= 10 else F(0))
                for t, s in zip(times, shifts)]

    by_pair = defaultdict(list)
    for r in other["tools/coda-pairs.csv"]:
        if r["table"] == "S19A":
            i, j = int(r["line"]), int(r["other_line"])
            tags = rows[i]["Tag"], rows[j]["Tag"]
            assert tags == (r["tag"], r["other_tag"])
            by_pair[tuple(sorted(tags))].append((i, j, int(r["part"])))
    assert sum(map(len, by_pair.values())) == 461
    for (a, b), group in by_pair.items():
        used = Counter(index for i, j, _ in group for index in (i, j))
        for i, j, part in group:
            if part or max(used[i], used[j]) > 1:
                continue
            left, right = read(i), read(j)
            if not left or not right or len(left) != len(right):
                continue
            assert a[:-1] == b[:-1]
            date = DATES[a[:-1]]
            yield date, (i, j), not (flagged & {i, j}), left, right


def options(left, right, scale):
    def moves(t, step):
        return [(int((t-z)*scale), int(bool(z))) for z in ([0, step] if step else [0])]
    return [[(x, y, c+d) for (x, c), (y, d) in product(moves(*a), moves(*b))]
            for a, b in zip(left, right)]


def solve(groups, scale):
    # Each new u and v must be within 2 ms above every preceding
    # value. Only the two running minima affect later feasibility.
    states = {(None, None): 0}
    for choices in groups:
        keep = {}
        for x, y, cost in choices:
            u, v = (Q-P)*x - (Q+P)*y, (Q-P)*y - (Q+P)*x
            for (lo, low), spent in states.items():
                if lo is None:
                    key = u, v
                elif max(u-lo, v-low) <= 2*scale*Q:
                    key = min(lo, u), min(low, v)
                else:
                    continue
                if key not in keep or spent+cost < keep[key]:
                    keep[key] = spent+cost
        states = keep
    return min(states.values(), default=None)


def independent(groups, scale):
    # Direct inequalities on every pair. Assign a click with the
    # fewest remaining choices first, trying the cheaper moves first.
    def ok(a, b):
        x, y = abs(a[0]-b[0]), abs(a[1]-b[1])
        return Q*abs(x-y) <= P*(x+y) + 2*scale*Q

    best = 2*len(groups)+1

    def visit(remaining, spent):
        nonlocal best
        if not remaining:
            best = min(spent, best)
            return
        if any(not g for g in remaining):
            return
        if spent + sum(min(c[2] for c in g) for g in remaining) >= best:
            return
        idx = min(range(len(remaining)), key=lambda i: len(remaining[i]))
        for item in sorted(remaining[idx], key=lambda c: c[2]):
            if spent+item[2] < best:
                narrowed = [[p for p in g if ok(p, item)]
                            for i, g in enumerate(remaining) if i != idx]
                visit(narrowed, spent + item[2])

    visit(groups, 0)
    return best if best <= 2*len(groups) else None


def minimum(left, right):
    scale = lcm(5, *(v.denominator for point in left+right for v in point))
    groups = options(left, right, scale)
    answer = solve(groups, scale)
    assert answer == independent(groups, scale)
    return answer


def deficit(left, right):
    # Largest original excess in ms over the direct-motion inequality.
    excess = []
    for i, j in combinations(range(len(left)), 2):
        x, y = left[j][0]-left[i][0], right[j][0]-right[i][0]
        excess.append(abs(y-x) - F(P, Q)*(x+y) - 2)
    return max(excess)


def continuous(left, right):
    """Post hoc converse: construct 0-10 ms advances, or certify a violation."""
    x, y = [[t for t, _ in row] for row in (left, right)]
    times = [(a+b)/2-5 for a, b in zip(x, y)]
    lags = [b-a for a, b in zip(x, y)]
    slope = F(2*P, Q)
    adjusted = [max(d-11-slope*abs(t-u) for d, u in zip(lags, times)) for t in times]
    if any(a-d > 11 for a, d in zip(adjusted, lags)):
        return False
    corrected = []
    for marks, sign in ((x, -1), (y, 1)):
        exact = [t+sign*d/2 for t, d in zip(times, adjusted)]
        shifts = [min(10, max(0, m-e)) for m, e in zip(marks, exact)]
        revised = [(m-a, F(0)) for m, a in zip(marks, shifts)]
        assert all(abs(z[0]-e) <= F(1, 2) for z, e in zip(revised, exact))
        assert all(a < b for a, b in zip(exact, exact[1:]))
        corrected.append(revised)
    assert minimum(*corrected) == 0
    return True


def alternatives(left, right):
    def replace(row, rotation):
        return [(t, row[(i+rotation) % len(row)][1]) for i, (t, _) in enumerate(row)]

    def generic(row):
        return [(t, F(16, 5) if step else F(0)) for t, step in row]

    actual = minimum(left, right)
    fixed = minimum(generic(left), generic(right))
    rotations = [minimum(replace(left, k), replace(right, k)) for k in range(1, len(left))]
    return actual, fixed, rotations


def synthetic():
    a = [(F(x), F(0)) for x in (0, 100, 200)]
    b = [(F(x), F(s)) for x, s in [(0, 0), (107, 7), (200, 0)]]
    assert minimum(a, a) == 0
    assert alternatives(a, b) == (1, None, [None, None])
    assert minimum(b, a) == 1
    rigid = [(F(0), F(0)), (F(140), F(10)), (F(200), F(0))]
    assert minimum(a, rigid) is None and not continuous(a, rigid)
    # Equality boundary and a perturbation of one billionth of a ms.
    y = F(100*(Q+P)+2*Q, Q-P)
    for delta, expected in [(0, 0), (F(1, 10**9), None)]:
        assert minimum(a[:2], [a[0], (y+delta, F(0))]) == expected
        z = F(100*(Q+P)+22*Q, Q-P)
        assert continuous(a[:2], [a[0], (z+delta, F(0))]) == (delta == 0)


def summarize(label, records):
    bad = [result for _, _, _, result in records if result]
    def profile(costs):
        return [sum(c == 1 for c in costs), sum(c == 2 for c in costs),
                sum(c is not None and c >= 3 for c in costs), costs.count(None)]
    own = profile([r[0] for r in bad])
    constant = profile([r[1] for r in bad])
    rotate = [sum(F(profile(r[2])[k], len(r[2])) for r in bad) for k in range(4)]
    print(label, len(records), len(bad), sum(r[3] > 20 for r in bad),
          *own, *constant, *(f"{float(x):.3f}" for x in rotate),
          "one wins", own[0] > max(constant[0], rotate[0]))


def main(path, details):
    synthetic()
    records = []
    for date, lines, clean, left, right in panel(path):
        error = deficit(left, right)
        assert continuous(left, right) == (error <= 20)
        unedited = minimum([(t, F(0)) for t, _ in left], [(t, F(0)) for t, _ in right])
        assert (unedited == 0) == (error <= 0)
        item = None
        if error > 0:
            actual, fixed, rotations = alternatives(left, right)
            item = actual, fixed, rotations, error
            if details:
                print("lines", *lines, "actual", actual, "constant", fixed,
                      "rotations", rotations, "excess_ms", round(float(error), 6))
            if error > 20:
                assert all(c is None for c in [actual, fixed, *rotations])
        records.append((date, lines, clean, item))
    assert len(records) == 433 and sum(bool(r[3]) for r in records) == 59
    print("scope N failed >20ms then {one two three_or_more impossible}"
          " for actual, fixed, mean rotation")
    summarize("all", records)
    for day in sorted(DATES.values()):
        summarize(day, [r for r in records if r[0] == day])
        summarize("omit"+day, [r for r in records if r[0] != day])
    summarize("noSkips", [r for r in records if r[0] not in {"2015-03-19", "2015-04-01"}])
    summarize("noFlags", [r for r in records if r[2]])


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O to keep input and cross-check assertions enabled.")
    main(Path(sys.argv[1]), "--details" in sys.argv)
