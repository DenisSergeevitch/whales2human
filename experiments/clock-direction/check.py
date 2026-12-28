"""T-4035. Cyclic schedules, repeated phases and finite dependence checks."""
from collections import Counter
from decimal import Decimal as D
from fractions import Fraction as F
from itertools import combinations_with_replacement, product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shifts import profile
from laws import bound, common_rank, independent, mean, tail


def gaps(seq):
    return [b-a for a, b in zip(seq, seq[1:]+[seq[0]+6])]


def circle():
    choices = [[i for i in range(6) if mask >> i & 1] for mask in range(1, 64)]
    tests = 0
    for w, o in product(choices, repeat=2):
        tally = Counter()
        for j in range(6):
            # Double time coordinates to use half-integer shifts.
            marks = [(2*x, 1) for x in w] + [((2*(x+j)+1) % 12, 0) for x in o]
            marks.sort()
            for (a, i), (b, k) in zip(marks, marks[1:]+marks[:1]):
                if i != k:
                    tally[i, (b-a) % 12] += 1
        for t in range(7):
            expected = sum(min(a, b, t) for a, b in product(gaps(w), gaps(o)))
            for first in (0, 1):
                got = sum(tally[first, z] for z in range(1, 2*t+1, 2))
                assert got == expected
                tests += 1
        n = len(w)+len(o)
        assert 2*expected == 6*n-sum(abs(a-b) for a, b in product(gaps(w), gaps(o)))
    print("circle schedule pairs, directional comparisons", len(choices)**2, tests)


def dependence():
    # Two scores on three equally likely atoms. The first may be sorted.
    # Add an independent cluster worth either -1 or +1.
    count = 0
    extra = Counter([-1, 1])
    for a in combinations_with_replacement((-1, 0, 1), 3):
        for b in product((-1, 0, 1), repeat=3):
            coupled = Counter(i+j for i, j in zip(a, b))
            high = common_rank([Counter(a), Counter(b)])
            exact = independent([coupled, extra])
            major = independent([high, extra])
            assert mean(exact) == mean(major)
            for value in range(-3, 4):
                def hinge(hist):
                    return F(sum(max(k-value, 0)*v for k, v in hist.items()), hist.total())
                assert hinge(exact) <= hinge(major)
                assert tail(exact, value) <= bound(major, value)
                count += 1
    print("finite hinge and tail checks", count)


def repeated():
    block = [(D(2*j)+shift, label, D(".05")) for j in range(10)
             for shift, label in ((D("0"), True), (D(".4"), False))]
    single = profile("clock", block)
    h = single.primary
    n = 16
    iid = independent([h]*n)
    together = common_rank([h]*n)
    assert h == Counter({10: 899, -9: 899, 0: 102, 1: 1})
    print("single score histogram", sorted(h.items()))
    obs = n*single.score
    print("designated D, mean, independent tail, shared tail, upper",
          obs, mean(iid), float(tail(iid, obs)), float(tail(together, obs)),
          float(bound(together, obs)))
    for name, test in [("independent", lambda v: tail(iid, v)),
                       ("cluster", lambda v: bound(together, v))]:
        hits = sum(w for d, w in h.items() if 20*test(n*d) <= 1)
        print("common phase flagged by", name, hits, "/", h.total())
    return iid, together


def designs(iid, together):
    # Directly merge the two regular clocks at every allowed integer offset.
    scores = {}
    for delay in range(50, 1951):
        rows = sorted((i*2000+z, bit) for i in range(10)
                      for z, bit in ((0, 1), (delay, 0)))
        scores[delay] = sum(u-v for (t, u), (s, v) in zip(rows, rows[1:])
                            if 100 < s-t <= 1000)
    center = [x for x, y in scores.items() if y in (0, 1)]
    cases = [center + [x for x, y in scores.items() if y == sign for _ in range(2)]
             for sign in (-9, 10)]
    for name, tables in (("spread", [list(scores)]), ("aligned", cases)):
        offset_counts = [Counter() for _ in range(16)]
        sums = Counter()
        for table in tables:
            assert len(table) == 1901
            for u in range(1901):
                total = 0
                for j, counts in enumerate(offset_counts):
                    x = table[(u+1901*j//16) % 1901]
                    counts[x] += 1
                    total += scores[x]
                sums[total] += 1
        assert all(c == Counter({x: len(tables) for x in scores}) for c in offset_counts)
        probabilities = {k: tail(iid, k) for k in sums}
        flagged = sum(v for k, v in sums.items() if 20*probabilities[k] <= 1)
        safe = sum(v for k, v in sums.items() if 20*bound(together, k) <= 1)
        print(name, "sums", min(sums), max(sums), "tail range",
              float(min(probabilities.values())), float(max(probabilities.values())),
              "flagged", flagged, "/", sums.total(), "cluster flags", safe)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O for the checks.")
    circle()
    dependence()
    designs(*repeated())
