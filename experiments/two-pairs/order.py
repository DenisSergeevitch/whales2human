"""Expected duration association over independent gap exchanges. Python 3.12."""
import csv
import hashlib
import itertools
import math
import sys
from collections import Counter, defaultdict
from datetime import datetime
from fractions import Fraction
from pathlib import Path
from statistics import mean

TABLE = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
PAIRS = "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"


def table(p, sha):
    data = Path(p).read_bytes()
    if hashlib.sha256(data).hexdigest() != sha:
        raise ValueError("digest differs: " + Path(p).name)
    return csv.DictReader(data.decode("utf-8-sig").splitlines())


def groups(path):
    links = Path(__file__).resolve().parents[2] / "tools" / "coda-pairs.csv"
    drop = {max(int(r["line"]), int(r["other_line"])) for r in table(links, PAIRS)
            if r["table"] == "DominicaCodas"}
    counts = Counter()
    by = defaultdict(list)
    for i, r in enumerate(table(path, TABLE), 2):
        if i in drop:
            counts["second copy"] += 1
            continue
        if r["CodaType"].strip() != "1+1+3":
            counts["other type"] += 1
            continue
        gaps = []
        for k in range(1, 10):
            try:
                value = Fraction(r[f"ICI{k}"])
            except ValueError:
                break
            if value <= 0:
                break
            gaps.append(value)
        if r["nClicks"] != "5" or len(gaps) != 4:
            counts["count mismatch"] += 1
            continue
        day = datetime.strptime(r["Date"].replace("-", "/"), "%d/%m/%Y").date()
        by[day].append(tuple(gaps))
        counts["candidate"] += 1
    print("screen", dict(counts))
    return by


def ranks(x):
    """Twice the centered midrank of each value."""
    idx = sorted(range(len(x)), key=x.__getitem__)
    out = [0] * len(x)
    a = 0
    while a < len(x):
        b = a + 1
        while b < len(x) and x[idx[b]] == x[idx[a]]:
            b += 1
        for i in range(a, b):
            out[idx[i]] = a + b - len(x)
        a = b
    return out


def corr(x, y, uniform=False):
    n = len(x)
    sx = sum(a*a for a in x)
    sy = n * (n*n-1) / 3 if uniform else sum(b*b for b in y)
    if not sx or not sy:
        return None
    return sum(a*b for a, b in zip(x, y)) / math.sqrt(sx * sy)


def parent(data):
    stats = []
    for rows in data.values():
        if len(rows) < 6:
            continue
        t = ranks([sum(map(float, g)) for g in rows])
        y = ranks([math.log(float(c) / float(b)) for _, b, c, _ in rows])
        r = corr(t, y)
        if r is not None:
            stats.append((r, len(rows)))
    n, size, value = len(stats), sum(k for _, k in stats), mean(x for x, _ in stats)
    print("parent float Spearman", n, size, f"{value:.8f}")
    if (n, size) != (56, 3312) or abs(value + .3287) > .0001:
        raise ValueError("parent replay differs")


def expected(x, options):
    """Pool m equally weighted options per row and integrate over both draws.

    Each expanded rank sums signs against all nm options. For each row,
    the self-comparisons cancel when summing over its m options. Dividing
    by m^2 averages over the choices in both rows of every comparison.
    """
    m = len(options[0])
    y = ranks(list(itertools.chain.from_iterable(options)))
    row_sums = [sum(y[i:i+m]) for i in range(0, len(y), m)]
    return corr(x, row_sums, uniform=True) / (m*m)


def score(rows):
    x = ranks([sum(g) for g in rows])
    y = ranks([g[2] / g[1] for g in rows])
    spearman = corr(x, y)
    if spearman is None:
        return None
    actual = corr(x, y, uniform=True)
    first = expected(x, [(c/b, c/a) for a, b, c, d in rows])
    second = expected(x, [(c/b, d/b) for a, b, c, d in rows])
    both = expected(x, [(c/b, c/a, d/b, d/a) for a, b, c, d in rows])
    # Uniformly choosing an ordered pair is equivalent to all 24 orders.
    free = expected(x, [[a/b for a, b in itertools.permutations(g, 2)] for g in rows])
    assert free == 0
    disjoint = corr(ranks([a+d for a, b, c, d in rows]), y, uniform=True)
    return spearman, actual, first, second, both, free, disjoint


def small():
    # Four rows, one duration tie, repeated ratios.
    rows = [tuple(map(Fraction, v)) for v in [(4, 3, 2, 1), (3, 4, 2, 1),
                                              (3, 2, 2, 1), (5, 4, 2, 2)]]
    x = ranks([sum(g) for g in rows])
    options = [(c/b, c/a, d/b, d/a) for a, b, c, d in rows]
    value = mean(corr(x, ranks(arr), True) for arr in itertools.product(*options))
    assert abs(score(rows)[4] - value) < 1e-12
    assert score([(b, a, d, c) for a, b, c, d in rows])[4] == score(rows)[4]
    print("tiny test: 256 joint assignments checked")


def fmt(seq):
    return " ".join("-" if v is None else f"{v:+.8f}" for v in seq)


def report(data, name, n=6, guard=lambda r: True):
    scored = {}
    for day, rows in sorted(data.items()):
        keep = [g for g in rows if guard(g)]
        if len(keep) >= n and (v := score(keep)) is not None:
            scored[day] = (len(keep), v)
    if not scored:
        print(name, "no dates")
        return
    samples, values = zip(*scored.values())
    cols = list(zip(*values))
    means = [mean(v for v in col if v is not None) for col in cols]
    ratio = means[4] / means[1] if means[1] < 0 else None
    print(name, len(samples), sum(samples), fmt(means + [ratio]),
          "outer dates", sum(v is not None for v in cols[6]))
    if name != "all":
        return
    print("date n Spearman observed swap_first swap_last swap_both free outer")
    leave, failures = [], []
    for day, (size, vals) in scored.items():
        print(day, size, fmt(vals))
        x, y = [mean(s[j] for d, (_, s) in scored.items() if d != day) for j in (1, 4)]
        if x < 0:
            leave.append((y/x, day))
        if x >= 0 or y > x/2:
            failures.append(day.isoformat())
    print("negative dates observed / swap_both", sum(s < 0 for s in cols[1]),
          sum(s < 0 for s in cols[4]))
    if leave:
        for label, (r, day) in [("min", min(leave)), ("max", max(leave))]:
            print("omit", day, label, f"{r:.8f}")
    print("deletion failures", len(failures), *failures)


def main(path):
    small()
    data = groups(path)
    parent(data)
    print("panel dates n Spearman observed swap_first swap_last swap_both free outer retained")
    report(data, "all")
    report(data, "dense", 20)
    report({d: r for d, r in data.items() if d.year <= 2014}, "through_2014")
    report({d: r for d, r in data.items() if d.year >= 2015}, "from_2015")

    def long_gaps(g):
        return min(g) > Fraction(1, 20)

    def ordered(g):
        return min(g[:2]) > max(g[2:])

    report(data, "above_50ms", guard=long_gaps)
    report(data, "opening_larger", guard=ordered)
    report(data, "both_guards", guard=lambda g: long_gaps(g) and ordered(g))


if __name__ == "__main__":
    main(sys.argv[1])
