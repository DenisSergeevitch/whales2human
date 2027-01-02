"""Exact row support at fixed role strings, first types and transition counts."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product

from paths import walks


def _strings(pieces, bad):
    for piece in pieces:
        active = defaultdict(list)
        for c in piece:
            if c.kind == 4 or c.line in bad:
                if c.role in active:
                    yield active.pop(c.role)
            else:
                active[c.role].append(c)
        yield from active.values()


def _marginals(pieces, bad, rows):
    # H,Y and (when present) A,F are consecutive within their respective
    # strings. A single line can start both a pair and a solo A query.
    needed = defaultdict(set)
    for r in rows:
        needed[r.h.line].add(r.y.line)
        needed[r.a.line].add(r.f.line if r.f else None)

    counts = {}
    for string in _strings(pieces, bad):
        targets = {}
        for i, c in enumerate(string):
            for end in needed.get(c.line, ()):
                if end is not None:
                    assert string[i + 1].line == end
                targets[i, end is not None] = counts[c.line, end] = Counter()
        if targets:
            for path in walks(tuple(c.kind for c in string)):
                for (i, paired), hist in targets.items():
                    hist[path[i], path[i + 1] if paired else None] += 1
    return counts


_PRIMARY = ('primary switch to A', 'primary neither H nor A',
            '  departure from H=A', '  third type with H!=A')
_COMMON = ('common switch to A', 'common switch to F', 'common net A-F')


def _scores(h, y, a, f):
    past = y == a != h
    neither = y != h and y != a
    yield from zip(_PRIMARY, (past, neither, neither and h == a, neither and h != a), strict=True)
    if f is not None:
        future = y == f != h
        yield from zip(_COMMON, (past, future, past - future), strict=True)


def support(pieces, bad, rows):
    """Print expected counts and dates with variable indicators, not a tail test."""
    counts = _marginals(pieces, bad, rows)
    observed, expected, size = Counter(), Counter(), Counter()
    variable = defaultdict(Counter)
    for r in rows:
        actual = dict(_scores(r.h.kind, r.y.kind, r.a.kind, r.f.kind if r.f else None))
        own = counts[r.h.line, r.y.line]
        cues = counts[r.a.line, r.f.line if r.f else None]
        # Only the two roles are independent. Compare the net on each joint
        # assignment, including ties, before deciding whether it can change.
        sums = Counter()
        changed = set()
        for ((h, y), m), ((a, f), n) in product(own.items(), cues.items()):
            for label, value in _scores(h, y, a, f):
                sums[label] += m * n * value
                if value != actual[label]:
                    changed.add(label)
        total = own.total() * cues.total()
        for label, value in actual.items():
            size[label] += 1
            observed[label] += value
            expected[label] += Fraction(sums[label], total)
        for label in changed:
            variable[label][r.y.day] += 1

    print('Fixed transitions: variable rows by date')
    for label in _PRIMARY + _COMMON:
        dates = variable[label]
        detail = ' '.join(f'{day}:{n}' for day, n in sorted(dates.items())) or '-'
        print(f'{label}: n={size[label]} observed={observed[label]} expected={expected[label]:.6f} '
              f'variable={dates.total()} dates={len(dates)} [{detail}]')
