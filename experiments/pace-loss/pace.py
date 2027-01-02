"""T-4277. Composition and transport limits for paired pace calibration."""

import argparse
import csv
import hashlib
import io
from collections import Counter
from fractions import Fraction
from itertools import combinations
from math import inf
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

DIGEST = "d35dc3b7e2d525dd491daf484dfaddc26c6bace47f9aba18c7c728c94c310230"
LEVELS = tuple(range(6, 21, 2))
GRID = LEVELS[2:]
VERSIONS = ("all", "half", "other half")


def design(path):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != DIGEST:
        raise ValueError(f"Expected found.csv SHA-256 {DIGEST}")
    rows = list(csv.DictReader(io.StringIO(data.decode("utf-8"), newline="")))
    by = {}
    for row in rows:
        key = row["recorder"], row["recording"]
        cell = int(row["level"]), row["version"]
        group = by.setdefault(key, {})
        assert cell not in group and row["found"] in ("yes", "no")
        group[cell] = row
    groups = {"fast": [], "slow": []}
    for group in by.values():
        kinds = {row["kind"] for row in group.values()}
        assert len(kinds) == 1
        kind = kinds.pop()
        expected = VERSIONS if kind == "fast" else ("all",)
        assert set(group) == {(level, v) for level in LEVELS for v in expected}
        assert len({row["quiet_recording"] for row in group.values()}) == 1
        groups[kind].append(group)
    fast, slow = groups["fast"], groups["slow"]
    assert (len(fast), len(slow)) == (66, 22)
    print("rows, fast, slow", len(rows), len(fast), len(slow))
    print("maximum dB departure", max(abs(float(r["level_reached"]) - int(r["level"])) for r in rows))
    for success in ("yes", "no"):
        pool = [r for r in rows if r["found"] == success]
        missing = {k: sum(not r[k] for r in pool) for k in rows[0]}
        print("found", success, len(pool), "blank", {k: n for k, n in missing.items() if n})
    for subset in (fast + slow, fast):
        hosts = Counter((first(g)["recorder"], first(g)["quiet_recording"]) for g in subset)
        print("donors, distinct backgrounds, shared backgrounds, max uses",
              len(subset), len(hosts), sum(k > 1 for k in hosts.values()), max(hosts.values()))
    return fast, slow


def first(group):
    return group[LEVELS[0], "all"]


def keep(row, pace, cut):
    if row["found"] != "yes":
        return False
    if pace and not (float(row["steady"] or 0) >= 60 and float(row["fit"] or 0) >= 70
                     and 0.5 <= float(row["uneven"] or 0) < 10):
        return False
    return cut is None or float(row["loud"] or "-inf") >= cut


def array(groups, pace=False, cut=None, natural=False):
    """Donor, planted level, version. Keep failures in the denominator."""
    versions = VERSIONS[:1] if natural else VERSIONS
    return np.array([[[int(keep(g[d, v], pace, cut)) for v in versions] for d in LEVELS]
                     for g in groups], dtype=int)


def ratio(f, h):
    if h:
        return Fraction(int(f), int(h))
    return inf if f else None


def show(x):
    return "undefined" if x is None else f"{float(x):.6f}"


def reproduce(raw):
    a = raw[:, :, 0]
    h = raw[:, :, 1:].mean(axis=2)
    print("replay", *LEVELS)
    print("full %", *np.rint(a.mean(axis=0)*100).astype(int))
    print("half %", *np.rint(h.mean(axis=0)*100).astype(int))
    rng = np.random.default_rng(1)
    n = len(raw)
    per = rng.integers(n, size=(10000, n))
    per_limits = np.percentile((a-h)[per].mean(axis=1), [2.5, 97.5], axis=0)
    print("level difference intervals", np.round(per_limits.T, 4).tolist())
    idx = rng.integers(n, size=(10000, n))
    diff = (a - h)[:, 2:-1].mean(axis=1)
    limits = np.percentile(diff[idx].mean(axis=1), [2.5, 97.5])
    x, y = a[:, 2:-1], h[:, 2:-1]
    result = np.rint(np.array([x.mean(), y.mean(), diff.mean(), *limits])*100).astype(int)
    better = np.sum((x == 1) & (y == 0)), np.sum((x == 0) & (y > 0))
    print("10-18 pooled F H diff limits", *(show(v) for v in (x.mean(), y.mean(), diff.mean(), *limits)))
    print("discordant", *better, "matches published",
          result.tolist() == [73, 42, 31, 26, 37] and better == (84, 2))


def support_after_cut(x):
    """Twice the two retained masses, before conversion to fractions."""
    return np.stack((2*x[:, :, 0], x[:, :, 1:].sum(axis=2)), axis=2)


def summarize(groups, natural, pace, cut):
    x = array(groups, pace, cut)
    clean = support_after_cut(x)
    slow = array(natural, pace, cut, natural=True)
    total = clean.sum(axis=0)
    before = support_after_cut(array(groups, pace)).sum(axis=0)
    print("pace", pace, "cut", cut)
    print("level n full_mass half_mass F H F-H S F/H cut_factor slower_n/potential")
    labels = [(str(d), [i]) for i, d in enumerate(LEVELS)]
    labels.extend([("10-18", list(range(2, 7))), ("10-20", list(range(2, 8)))])
    for name, ii in labels:
        a, b = total[ii].sum(axis=0).tolist()
        u, v = before[ii].sum(axis=0).tolist()
        assert a <= u and b <= v
        # Reconstruct the two marginals directly from full x matched half.
        cells = Counter((int(x[r, i, 0]), int(x[r, i, j]))
                        for r in range(len(groups)) for i in ii for j in (1, 2))
        n = len(groups) * len(ii)
        assert (a, b, 2*n) == (cells[1, 1] + cells[1, 0],
                               cells[1, 1] + cells[0, 1], cells.total())
        s = ratio(a, a+b)
        mult = ratio(a, b)
        factor = ratio(a*v, b*u) if u and v else None
        if b and u:
            assert mult == ratio(u, v) * factor
            assert s == mult / (1 + mult)
        print(name, n, a / 2, b / 2, show(a / (2*n)), show(b / (2*n)),
              show((a-b) / (2*n)), show(s), show(mult), show(factor),
              f"{slow[:, ii].sum()}/{len(ii)*len(slow)}")
    if cut is not None:
        for i in [2, 0]:
            sub = total[i:]
            count = sub[np.array(LEVELS[i:]) < cut].sum(axis=0)
            print("mass below cut among selected from", LEVELS[i], "to 20",
                  *(show(ratio(a, b)) for a, b in zip(count, sub.sum(axis=0), strict=True)))
    return clean[:, 2:, :]


def intervals(fast, mass):
    """The only primary panel. A donor remains paired across every level."""
    totals = mass.sum(axis=1)
    contributed = (totals > 0).sum(axis=0)
    count = totals.sum(axis=0)
    groups = [(first(g)["recorder"], first(g)["quiet_recording"]) for g in fast]
    recorders = [site for site, _ in groups]
    by_site = [totals[np.array(recorders) == k] for k in sorted(set(recorders))]
    sites = (np.array([a.sum(axis=0) for a in by_site]) > 0).sum(axis=0)

    def omission(labels):
        values = []
        for label in sorted(set(labels)):
            mass = totals[[v != label for v in labels]].sum(axis=0)
            values.append(ratio(mass[0], mass.sum()))
        ok = [s for s in values if s is not None]
        print("omit one, defined", len(ok), len(values), "range",
              show(min(ok, default=None)), show(max(ok, default=None)))
        return len(values) == len(ok) and min(ok) > 0.5

    print("primary mass, donors, recorders", count/2, contributed, sites)
    omission(range(len(groups)))
    stable = omission(recorders)
    omission(groups)
    each = np.mean([a.mean(axis=0) for a in by_site], axis=0)
    print("equal recorder weight", show(each[0]/each.sum() if each.sum() else None))
    rng = np.random.default_rng(4270)
    idx = rng.integers(len(totals), size=(20000, len(totals)))
    samples = totals[idx].sum(axis=1)
    valid = samples.sum(axis=1) > 0
    z = samples[valid, 0] / samples[valid].sum(axis=1)
    lo, hi = np.percentile(z, [2.5, 97.5]) if len(z) else (None, None)
    estimate = ratio(count[0], count.sum())
    print("primary, bootstrap limits, n", show(estimate), show(lo), show(hi), len(z))
    enough = min(count) >= 40 and min(contributed) >= 10 and min(sites) >= 2 and len(z) >= 19800
    if enough:
        print("prediction passes", estimate >= Fraction(11, 20) and lo > 0.5 and stable)
    else:
        print("inconclusive")


def program(a, b, box, high):
    """Independent check with y proportional to w, scaled so b*y = 1."""
    n = len(a)
    direction = -1 if high else 1
    ones = np.ones((n, n))
    eye = np.eye(n)
    lhs = np.vstack((ones/12 - eye, eye - ones/4)) if box else None
    fit = linprog(direction*np.array(a), A_ub=lhs, b_ub=np.zeros(2*n) if box else None,
                  A_eq=[b], b_eq=[1], bounds=(0, None), method="highs")
    if high and fit.status == 3:
        return inf
    if not fit.success:
        raise ValueError(fit.message)
    return fit.fun * direction


def extrema(a, b, box):
    """Ratios of linear forms. For box constraints name the three high levels."""
    n = len(a)
    assert n == len(b) and (not box or n == 6)
    points = {}
    for pick in combinations(range(n), 3 if box else 1):
        w = [int(i in pick) for i in range(n)]
        if box:
            w = [1 + 2*z for z in w]
        value = ratio(np.dot(a, w), np.dot(b, w))
        if value is not None:
            points[pick] = value
    if not points:
        return None, None, (), ()
    small = min(points, key=points.get)
    large = max(points, key=points.get)
    lo, hi = points[small], points[large]
    if sum(b):
        for high, value in [(False, lo), (True, hi)]:
            check = program(a, b, box, high)
            assert np.isclose(check, float(value), rtol=1e-10, atol=1e-10)
    else:
        assert lo == hi == inf
    return lo, hi, small, large


def span(lo, hi):
    if lo is None or lo == inf or not hi:
        return None
    if not lo or hi == inf:
        return inf
    return hi / lo


def bounds(mass):
    for box in (False, True):
        lo, hi, p, q = extrema(*mass.sum(axis=0).T, box)
        print("box" if box else "free", show(lo), show(hi), "span", show(span(lo, hi)),
              "low and high vertices", *([GRID[i] for i in z] for z in (p, q)))


def tests():
    assert extrema([0, 0], [0, 0], False)[:2] == (None, None)
    assert extrema([0, 4], [0, 0], False)[:2] == (inf, inf)
    assert extrema([0, 2, 1], [0, 0, 2], False)[:2] == (Fraction(1, 2), inf)
    assert extrema([0, 2], [1, 1], False)[:2] == (0, 2)
    assert span(0, 0) is None and span(inf, inf) is None and span(0, 2) == inf
    assert extrema([1]*6, [1]*6, True)[:2] == (1, 1)
    assert not keep({"found": "no"}, True, 20)
    # Lower planted fraction 2/5 versus 1/2, but odds after selection 2 versus 1.
    lo, hi, _, _ = extrema([3, 1], [1, 1], False)
    assert Fraction(2, 3) * hi == 2 > lo == 1
    print("artificial checks passed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table", type=Path, help="Pinned found.csv from PR 4270")
    table = parser.parse_args().table
    tests()
    fast, slow = design(table)
    reproduce(array(fast))
    for pace in [False, True]:
        for cut in [None, 20, 18, 22]:
            mass = summarize(fast, slow, pace, cut)
            if cut == 20 and not pace:
                intervals(fast, mass)
            bounds(mass)


if __name__ == "__main__":
    main()
