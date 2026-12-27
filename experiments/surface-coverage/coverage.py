"""Synthetic outcomes under two published coverage margins. Python 3.10+, stdlib."""
from collections import defaultdict
from fractions import Fraction as Q
from hashlib import sha256
from itertools import product
from math import comb, fsum, isclose, prod
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1] / "moved-first" / "results"
DIGEST = {
    "bouts": "18efd78c75435c6a72aac955848fc07272fbcb2c2d34ee0fa7528151d6f79081",
    "worn-classes": "8b28f204f2ee5b4f21fa760cd7e03c130dc9b25d39326ea7f1cae77d25066c60",
}


def read(name):
    text = (ROOT / (name + ".txt")).read_text(encoding="utf8")
    if sha256(text.encode()).hexdigest() != DIGEST[name]:
        raise ValueError("Check T-1487 version: " + name)
    return text


def margins():
    bins = re.findall(r" m +([0-9]+)/ *([0-9]+) +[0-9.]+% +dates", read("worn-classes"))[:3]
    seen, total = zip(*[(int(l), int(n)) for l, n in bins])
    if total != (147, 6, 6) or seen != (14, 4, 5):
        raise ValueError("Unexpected depth counts")
    dates = defaultdict(list)
    for code, l, n in re.findall(r"(sw\d+)[a-z] hears .*?listed +(\d+)/ *(\d+)", read("bouts")):
        dates[code].append((int(l), int(n)))
    assert sum(map(len, dates.values())) == 13
    return total, seen, dates


def expected(n, m, p, d):
    # Each possible cue gets an additional, matched no-cue opportunity.
    listed = sum(k * (v + d) for k, v in zip(m, p))
    both = sum(k * (2 * v + d) for k, v in zip(n, p))
    return listed / sum(m) - (both - listed) / (2 * sum(n) - sum(m))


def masks(n, size):
    """Uniform subset without replacement, grouped by the two smallest bins."""
    for b, c in product(range(n[1] + 1), range(n[2] + 1)):
        a = size - b - c
        if 0 <= a <= n[0]:
            m = (a, b, c)
            yield m, Q(prod(comb(x, y) for x, y in zip(n, m)), comb(sum(n), size))


def distribution(groups):
    """Polynomial convolution of the given counts of identical Bernoulli draws."""
    out = [1.0]
    for count, prob in groups:
        p = float(prob)
        cur = [comb(count, j) * p ** j * (1 - p) ** (count - j)
               for j in range(count + 1)]
        updated = [0.0] * (len(out) + count)
        for i, a in enumerate(out):
            for j, b in enumerate(cur):
                updated[i + j] += a * b
        out = updated
    return out


def signs(n, m, p, d):
    yes = distribution([(k, v + d) for k, v in zip(m, p)])
    no = distribution(list(zip(n, p)) + [(t - k, v + d) for t, k, v in zip(n, m, p)])
    l, u = len(yes) - 1, len(no) - 1
    out = [0., 0., 0.]
    for i, a in enumerate(yes):
        for j, b in enumerate(no):
            out[1 + (i*u > j*l) - (i*u < j*l)] += a * b
    assert isclose(sum(out), 1, abs_tol=1e-12, rel_tol=0)
    return out


def toy():
    n, m, p, d = (2, 1), (1, 1), (Q(1, 10), Q(2, 5)), Q(-1, 20)
    probs = [p[0]+d, p[1]+d, p[0]+d, p[0], p[0], p[1]]
    out = [Q(0)] * 3
    for y in product([0, 1], repeat=6):
        z = 2 * sum(y[:2]) - sum(y[2:])
        out[1 + (z > 0) - (z < 0)] += prod(v if hit else 1-v for hit, v in zip(y, probs))
    assert all(abs(a-b) < 1e-12 for a, b in zip(out, signs(n, m, p, d)))
    print("toy: 64 binary outcomes agree")


def depth(n, seen):
    random = list(masks(n, sum(seen)))
    assert sum(w for _, w in random) == 1
    designs = {"full": [(n, Q(1))], "published": [(seen, Q(1))], "random": random}
    print("g d mask expectation bias P(negative) P(tie) P(positive)")
    for g, d in product((Q(3, 10), Q(0)), (Q(0), Q(-1, 20), Q(1, 20))):
        p = (Q(1, 10), Q(1, 10) + g/3, Q(1, 10) + g)
        for name, choices in designs.items():
            mean = sum(w * expected(n, m, p, d) for m, w in choices)
            if name != "published":
                assert mean == d * sum(n) / (2 * sum(n) - sum(choices[0][0]))
            mix = [(float(w), signs(n, m, p, d)) for m, w in choices]
            freq = [fsum(w * a[j] for w, a in mix) for j in range(3)]
            print(f"{float(g):.2f} {float(d):+.2f} {name:9s} {float(mean):+.6f} "
                  f"{float(mean-d):+.6f}", *(f"{v:.9f}" for v in freq))
        std = sum(t * expected((t,), (k,), (v,), d)
                  for t, k, v in zip(n, seen, p)) / sum(n)
        ref = sum(t * (v + d - v) for t, v in zip(n, p)) / sum(n)
        print(f"depth-standardized {float(std):+.6f} matched controls {float(ref):+.6f}")
    d = Q(-1, 20)
    intercept = expected(n, seen, (Q(1, 10),) * 3, d)
    slope = expected(n, seen, (0, Q(1, 3), Q(1)), Q(0))
    crossing = -intercept / slope if slope else None
    print("zero for d=-0.05 at g", f"{float(crossing):.9f}"
          if crossing is not None and 0 <= crossing <= Q(3, 10) else "outside range")
    success = all(expected(n, seen, (Q(1, 10), Q(1, 5), Q(2, 5)), e) > 0
                  for e in (Q(0), d))
    print("planned example holds" if success else "planned example fails")


def grouped(dates):
    print("date bouts listed/possible")
    totals = {}
    for date, rows in sorted(dates.items()):
        m, n = (sum(col) for col in zip(*rows))
        totals[date] = (m, n)
        print(date, len(rows), f"{m}/{n}" + (" undefined alone" if not m else ""))
    print("excluded date, expected difference range at d=0, d=-0.05")
    for omit in ["none", *totals]:
        m, n = zip(*(v for k, v in totals.items() if k != omit))
        if not sum(m):
            print(omit, "undefined")
            continue
        intervals = []
        for d in (Q(0), Q(-1, 20)):
            diff = [expected(n, m, p, d)
                    for p in product((Q(1, 10), Q(2, 5)), repeat=len(n))]
            intervals.append(f"[{float(min(diff)):+.6f}, {float(max(diff)):+.6f}]")
        print(omit, *intervals)


if __name__ == "__main__":
    toy()
    total, seen, dates = margins()
    depth(total, seen)
    grouped(dates)
