"""The Pacific clan test proposed in #5808. Python 3.11+, NumPy 2.x."""
from bisect import bisect_left
from collections import Counter, defaultdict
import csv
import datetime
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from itertools import product
from math import prod
from pathlib import Path
import sys

import numpy as np

DIGEST = '96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf'


def source(path):
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest() != DIGEST:
        raise ValueError("expected S02 v2")
    counts, panels = Counter(), defaultdict(list)
    for r in csv.DictReader(raw.decode('utf-8-sig').splitlines()):
        n = int(r['nclicks'])
        clan, kind, d = r['clan_name'], r['coda_type'], r['date']
        if n not in (7, 8):
            counts['other length'] += 1
            continue
        try:
            date = datetime.date.fromisoformat(d)
        except ValueError:
            counts['partial date'] += 1
            continue
        if date.year != int(r['year']):
            counts['year conflict'] += 1
            continue
        if {clan, kind} & {'', '#N/A'}:
            counts['missing label'] += 1
            continue
        g = [Decimal(r[f'ICI{i}'] or '0') for i in range(1, n)]
        if min(g) < Decimal('.015'):
            counts['short/missing'] += 1
            continue
        # Multiplying by 10**places changes no ratios.
        scale = 10 ** max(-v.as_tuple().exponent for v in g)
        x = tuple(int(v*scale) for v in g)
        coarse = ('1992-06-01' <= d <= '1993-04-30'
                  and all(abs(1000*v-5*round(200*v)) < Decimal('.051') for v in g))
        counts['coarse' if coarse else 'kept'] += 1
        panels[clan, n].append((d, kind, x, coarse))
    print('Sequential row counts', dict(counts))
    return panels


def encode(gaps):
    # Raising normalized gaps to m keeps comparisons rational. Only
    # ranks and the cutoff rank for each possible minimum are needed.
    m = len(gaps[0])
    z = [[Fraction(g**m, prod(row)) for g in row] for row in gaps]
    x = sorted(set(y for row in z for y in row))
    rank = dict(zip(x, range(len(x))))
    a = np.array([[rank[g] for g in row] for row in z], dtype=np.int32)
    cut = np.array([bisect_left(x, v * Fraction(5, 4)**m) for v in x])
    return a, cut


def observed(rows, cut):
    # A strict valley has a descent, an ascent and no later descent.
    delta = rows[:, 1:] - rows[:, :-1]
    return ((delta[:, 0] < 0) & (delta[:, -1] > 0)
            & (delta != 0).all(axis=1)
            & ~((delta[:, :-1] > 0) & (delta[:, 1:] < 0)).any(axis=1)
            & (rows.max(axis=1) >= cut[rows.min(axis=1)]))


def direct(g):
    j = g.index(min(g))
    return (0 < j < len(g)-1 and 4*max(g) >= 5*min(g)
            and all(g[i] > g[i+1] for i in range(j))
            and all(g[i] < g[i+1] for i in range(j, len(g)-1)))


def arm(minima, columns, cut):
    """Probability of a strictly increasing path out from each minimum,
    and of such a path with endpoint below the amplitude threshold."""
    n = len(columns[0])
    v = columns[0]
    p = (v[None, :] > minima[:, None]) / n
    for w in columns[1:]:
        prefix = np.pad(np.cumsum(p, axis=1), ((0, 0), (1, 0)))
        p = prefix[:, np.searchsorted(v, w)] / n
        v = w
    return p.sum(axis=1), (p * (v[None, :] < cut[minima, None])).sum(axis=1)


def null(a, cut):
    cols = np.sort(a.T, axis=1)
    val = 0.
    for i in range(1, len(cols)-1):
        mins, weights = np.unique(cols[i], return_counts=True)
        for start in range(0, len(mins), 128):
            part = slice(start, start+128)
            l, lo = arm(mins[part], cols[:i][::-1], cut)
            r, ro = arm(mins[part], cols[i+1:], cut)
            val += (l*r - lo*ro) @ weights[part] / len(a)
    return val


def mix(a, cut, k, rng):
    i = rng.integers(len(a), size=(k, a.shape[1]))
    return observed(a[i, np.arange(a.shape[1])], cut).mean()


def interval(a, cut, hit, blocks, seed):
    rng = np.random.Generator(np.random.PCG64(seed))
    diffs = []
    for _ in range(2000):
        ids = rng.integers(len(blocks), size=len(blocks))
        idx = np.concatenate([blocks[i] for i in ids])
        diffs.append(hit[idx].mean() - mix(a[idx], cut, 4096, rng))
    return np.quantile(diffs, [.025, .975])


def evaluate(rows):
    rows = sorted(rows, key=lambda x: x[0])
    gaps = [r[2] for r in rows]
    a, cut = encode(gaps)
    hit = observed(a, cut)
    assert np.array_equal(hit, [direct(g) for g in gaps])
    days, types = defaultdict(list), defaultdict(list)
    for i, (d, t, _, _) in enumerate(rows):
        days[d].append(i)
        types[t].append(i)
    baseline = null(a, cut)
    check = mix(a, cut, 200000, np.random.default_rng(42))
    assert abs(baseline-check) < .006
    guarded = sum(len(v)*null(a[v], cut) for v in types.values()) / len(rows)
    print(f'{hit.sum()}/{len(rows)} on {len(days)} dates, observed {hit.mean():.6f}, '
          f'mixed {baseline:.6f}, check {check:.6f}, type {guarded:.6f}')
    print(' '.join(f'{d}={sum(hit[v])}/{len(v)}' for d, v in days.items()))
    ok = None
    if len(days) > 1:
        omit = max(days, key=lambda d: len(days[d]))
        keep = np.ones(len(rows), bool)
        keep[days[omit]] = False
        drop = hit[keep].mean() - null(a[keep], cut)
        ci, alt = (interval(a, cut, hit, list(days.values()), seed)
                   for seed in (5808, 15808))
        print(f'excess {hit.mean()-baseline:+.6f}, 95% [{ci[0]:+.6f},{ci[1]:+.6f}] '
              f'check [{alt[0]:+.6f},{alt[1]:+.6f}], '
              f'drop {omit} {drop:+.6f}, over type {hit.mean()-guarded:+.6f}')
        if (ci[0] > 0) == (alt[0] > 0):
            ok = bool(ci[0] > 0 and hit.mean() > baseline)
    return len(rows), set(days), ok


def verify():
    for g in [[(5, 4, 5), (5, 5, 4)], [(16, 8, 9, 10, 11, 12),
              (16, 10, 10, 11, 9, 10), (8, 6, 5, 4, 5, 8)]]:
        a, cut = encode(g)
        brute = sum(observed(np.array(list(product(*a.T))), cut)) / (len(a)**a.shape[1])
        assert abs(brute-null(a, cut)) < 1e-12
        assert np.array_equal(observed(a, cut), [direct(row) for row in g])


def main():
    verify()
    panels = source(sys.argv[1])
    cache = {}
    for all_rows in (False, True):
        print('RESTORED' if all_rows else 'PRIMARY')
        counts = defaultdict(Counter)
        for clan in sorted({c for c, _ in panels}):
            result = {}
            for n in [7, 8]:
                key = clan, n
                rows = [r for r in panels[key] if all_rows or not r[3]]
                stamp = key, len(rows)
                print(clan, n, 'calls', len(rows), flush=True)
                if stamp not in cache:
                    cache[stamp] = evaluate(rows) if rows else (0, set(), None)
                else:
                    print('unchanged')
                result[n] = cache[stamp]
            strict = all(v[0] >= 100 and len(v[1]) >= 5 for v in result.values())
            pooled = (sum(v[0] for v in result.values()) >= 100 and
                      len(result[7][1] | result[8][1]) >= 5)
            flags = [v[2] for v in result.values()]
            for name, eligible in [('strict', strict), ('pooled', pooled)]:
                verdict = ('below gate' if not eligible else 'unassessed' if None in flags
                           else 'pass' if all(flags) else 'miss')
                counts[name][verdict] += 1
                print(clan, name, verdict)
        for key, tally in counts.items():
            print(key, dict(tally))


if __name__ == '__main__':
    main()
