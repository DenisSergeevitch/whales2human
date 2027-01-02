"""Check the weekly search by enumeration at every feasible denominator."""
from collections import defaultdict
from fractions import Fraction
from itertools import product

import numpy as np


def ranges(data):
    # Rebuild the weekly possibilities directly from the 24-bit words.
    # Retain only extrema for a given N, as all draw weights are nonnegative.
    groups = {}
    for f, leaves in data:
        row = groups.get(f.week, {0: (0, 0)})
        choices = set()
        for leaf in leaves:
            values = [format(x, "024b") for _, words in leaf.roster for x in words]
            d = sum(x[:12].count("1") - x[12:].count("1") for x in values)
            choices.add((len(values), d))
        new = defaultdict(list)
        for (n, ends), (m, d) in product(row.items(), choices):
            new[n+m].extend(x+d for x in ends)
        groups[f.week] = {n: (min(v), max(v)) for n, v in new.items()}
    return groups


def check_profiles(data, results):
    groups = ranges(data)
    supports = {k for k, _ in results}
    fixed = {-1: None, 1: None}
    profiles = 0
    checked = set()
    for support in sorted(supports):
        # Direct array indexing, with the same week order as the parent study.
        k = len(support)
        index = np.random.default_rng(0).integers(0, k, (4000, k))
        hit = {-1: np.zeros(4001, bool), 1: np.zeros(4001, bool)}
        for counts in product(*(sorted(set(groups[w]) - {0}) for w in support)):
            profiles += 1
            n = np.r_[sum(counts), np.array(counts)[index].sum(1)]
            for sign in (-1, 1):
                values = [groups[w][m][int(sign > 0)] for w, m in zip(support, counts)]
                d = np.r_[sum(values), np.array(values)[index].sum(1)]
                _, _, _, a, b = results[support, sign]
                slack = sign * (b*n - a*d)
                assert (slack >= 0).all()
                hit[sign] |= slack == 0
                # 3999 * .025 = 99 + 39/40. The upper tail has 1/40.
                j, r = (99, 39) if sign < 0 else (3899, 1)
                i, h = 1 + np.argpartition(d[1:] / n[1:], [j, j+1])[j:j+2]
                # Certify the two adjacent ranks using integer comparisons.
                for t, rank in ((i, j), (h, j+1)):
                    gap = d[1:]*n[t] - n[1:]*d[t]
                    assert (gap < 0).sum() <= rank < (gap <= 0).sum()
                q = (Fraction(int(d[i]), int(n[i])) * (40-r) +
                     Fraction(int(d[h]), int(n[h])) * r) * Fraction(5, 24)
                if fixed[sign] is None or sign*q > sign*fixed[sign][0]:
                    fixed[sign] = (q, tuple(zip(support, counts, values)))
        assert hit[1].all() and hit[-1].all()
        checked.add(support)
    expected = {tuple(w for w, n in zip(groups, ns) if n)
                for ns in product(*groups.values())}
    assert checked == expected
    return profiles, fixed
