"""Exact response-table distributions with shared rows fixed, and a sequence challenge."""

import argparse
import sys
from collections import Counter, defaultdict
from itertools import product
from math import factorial, log, prod
from operator import add
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from events import TYPES, panels
from recount import recount
from strings import challenge
from paths import check_paths

BLOCKS = ('061', '078', '085', '090+091', '097+100', '106', '114', '115', '119', '133+134')


def multiplicity(counts):
    return factorial(sum(counts)) // prod(map(factorial, counts))


def allocations(rows, columns):
    """Fill a 4×4 table one A type at a time; allocate labelled slots, not tokens."""
    if len(rows) == 1:
        yield columns, multiplicity(columns)
        return
    size = rows[0]
    for first in product(*(range(min(size, n) + 1) for n in columns[:3])):
        last = size - sum(first)
        if 0 <= last <= columns[3]:
            cells = first + (last,)
            rest = tuple(n - k for n, k in zip(columns, cells))
            ways = multiplicity(cells)
            for tail, count in allocations(rows[1:], rest):
                yield cells + tail, ways * count


def margins(group, side):
    bins = Counter(p[side].kind for p in group)
    return tuple(bins[i] for i in range(4))


def varies(group):
    return len({p.a.kind for p in group}) > 1 and len({p.b.kind for p in group}) > 1


def histogram(pairs):
    table = [0] * 16
    for p in pairs:
        table[4 * p.a.kind + p.b.kind] += 1
    return tuple(table)


def power(cells):
    # With both margins fixed this orders tables by MI exactly, ties included.
    return prod(n ** n for n in cells if n > 1)


def exact(groups, locked, observed, report_max=False):
    full = mass = 1
    fixed = []
    variable = []
    for group in groups:
        free = [p for p in group if p.b.line not in locked]
        ways = multiplicity(margins(free, 1))
        full *= ways
        if varies(group):
            mass *= ways  # keep the original informative strata as denominator
        if varies(free):
            fixed.extend(p for p in group if p.b.line in locked)
            variable.append(free)
        else:
            fixed.extend(group)

    distribution = Counter({histogram(fixed): 1})
    for group in variable:
        new = Counter()
        for cells, count in allocations(margins(group, 0), margins(group, 1)):
            for t, w in distribution.items():
                new[tuple(map(add, t, cells))] += w * count
        distribution = new
    threshold = power(observed)
    support = distribution.total()
    assert mass % support == 0
    scores = Counter()
    for cells, count in distribution.items():
        scores[power(cells)] += count
    numerator = sum(w for s, w in scores.items() if s >= threshold) * (mass // support)
    if report_max:
        print('  post-score: distinct information values, mass at maximum, observed maximal:',
              len(scores), scores[max(scores)] * (mass // support), threshold == max(scores))
    matches = Counter()
    for cells, w in distribution.items():
        matches[sum(cells[::5])] += w
    mean = sum(k * w for k, w in matches.items()) / support
    ids = {p.b.line for group in variable for p in group}
    return (numerator, mass, len(distribution), full), ids, (min(matches), mean, max(matches))


def witness(groups, pairs, locked, role):
    for group in groups:
        if not varies(group):
            continue
        for x, y in product(group, repeat=2):
            if x.b.line in locked and x.b.kind != y.b.kind and x.a.kind != y.a.kind:
                z = next(p for p in pairs if x.b == (p.a if role == 'A' else p.h))
                print(f'Swap B lines {x.b.line} and {y.b.line}: {x.b.line} changes from '
                      f'{TYPES[x.b.kind]} to {TYPES[y.b.kind]} but is fixed as {role} for {z.b.line}.')
                return


def audit(pairs, name, *, details=True):
    strata = defaultdict(list)
    for pair in pairs:
        strata[pair.stratum].append(pair)
    groups = list(strata.values())
    a, b, h = ({c.line for c in column if c} for column in zip(*pairs))
    active = {p.b.line for g in groups if varies(g) for p in g}
    observed = histogram(pairs)
    n = len(pairs)
    mi = (log(power(observed)) + n * log(n) - log(power(margins(pairs, 0)))
          - log(power(margins(pairs, 1)))) / n
    if name == 'primary':
        assert (n, sum(observed[::5]), len(active)) == (1095, 955, 61)
    if details:
        print(f'\n{name}: {n} pairs, {len(a & b)} B also A, {sum(observed[::5])} matches, {mi:.8f} nats')
        print('variable B, also A, also H, either:', len(active), len(active & a),
              len(active & h), len(active & (a | h)))
        print('lock  variable  tables  upper/assignments  tail  all-assignments  matches[min mean max]')
    results = {}
    for key, locked in [('free', set()), ('A', a), ('H', h), ('both', a | h)]:
        if not details and key in ('A', 'H'):
            continue
        result, ids, (lo, avg, hi) = exact(groups, locked, observed, name == 'primary' and key == 'both')
        top, total, tables, full = result
        if name == 'primary' and key == 'free' and (top, total, tables) != (4405440, 89413632, 140):
            raise ArithmeticError(f'Parent exact distribution not recovered: {result}')
        results[key] = result
        if details:
            print(f'{key:4} {len(ids):3} {tables:4} {top}/{total} {top/total:.8f} {full} [{lo} {avg:.5f} {hi}]')
        if name == 'primary' and key == 'both':
            witness(groups, pairs, h, 'H')
            witness(groups, pairs, a, 'A')
            for day in sorted({p.b.day for p in pairs}):
                calls = {p.b.line for p in pairs if p.b.day == day}
                print('day, pairs, variable before/after:', day, len(calls), len(calls & active), len(calls & ids))
    if details:
        assert results == recount(pairs), 'Independent answer-string enumeration disagrees'
        print('independent recount agrees for all four locks')
    else:
        print(name, n, *(f'{x/y:.8f} ({k} tables)' for x, y, k, _ in results.values()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('dialogues', 'catalogue', 'retag'):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    calls, primary, single, clean, bad = panels(args.dialogues, args.catalogue, args.retag)
    samples = [('primary', primary), ('either secondary excluded', single), ('screened', clean)]
    for name, pairs in samples:
        audit(pairs, name)
    print('\nOmit block, remaining pairs, free and both tails (tables)')
    for block in BLOCKS:
        days = block.split('+')
        audit([p for p in primary if p.b.day not in days], block, details=False)
    support = challenge(calls, primary)
    check_paths(calls, samples, bad, BLOCKS, support)


if __name__ == '__main__':
    main()
