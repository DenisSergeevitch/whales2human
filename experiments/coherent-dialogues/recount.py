"""Independent exact recount from retained pairs, using distinct answer strings."""

from collections import Counter, defaultdict
from math import factorial, fsum, log, prod
from operator import add


def _strings(counts, length):
    if not length:
        yield ()
        return
    for kind in counts:
        if counts[kind]:
            counts[kind] -= 1
            for suffix in _strings(counts, length - 1):
                yield (kind,) + suffix
            counts[kind] += 1


def _changes(movable, counts):
    # Subtract the original entries once; locked rows stay in the observed table.
    rows = [4 * p.a.kind for p in movable]
    removed = [0] * 16
    for row, p in zip(rows, movable):
        removed[row + p.b.kind] -= 1
    changes = Counter()
    for answers in _strings(counts, len(rows)):
        delta = removed.copy()
        for row, answer in zip(rows, answers):
            delta[row + answer] += 1
        changes[tuple(delta)] += 1
    return changes


def _count(groups, locked, observed, mi):
    all_assignments = denominator = 1
    tables = Counter({observed: 1})
    for group in groups:
        movable = [p for p in group if p.b.line not in locked]
        counts = Counter(p.b.kind for p in movable)
        ways = factorial(len(movable)) // prod(map(factorial, counts.values()))
        all_assignments *= ways
        # Decide membership before locking, even if all surviving moves now tie.
        if len({p.a.kind for p in group}) < 2 or len({p.b.kind for p in group}) < 2:
            continue
        denominator *= ways
        if ways == 1:
            continue
        changes = _changes(movable, counts)
        updated = Counter()
        for table, weight in tables.items():
            for delta, multiplicity in changes.items():
                updated[tuple(map(add, table, delta))] += weight * multiplicity
        tables = updated

    if tables.total() != denominator:
        raise ArithmeticError("enumerated mass differs from multinomial count")
    cutoff = mi(observed) - 1e-12
    tail = sum(weight for table, weight in tables.items() if mi(table) >= cutoff)
    return tail, denominator, len(tables), all_assignments


def recount(pairs):
    """Return inclusive tail, original-group mass, table count and full mass per lock."""
    groups = defaultdict(list)
    cues, histories = set(), set()
    observed = [0] * 16
    for p in pairs:
        b = p.b
        history = None if p.h is None else p.h.kind
        bout = None if b.role == '1' else b.bout
        groups[b.file, b.role, history, bout].append(p)
        cues.add(p.a.line)
        if p.h is not None:
            histories.add(p.h.line)
        observed[4 * p.a.kind + b.kind] += 1

    # Both margins stay fixed under every assignment.
    n = len(pairs)
    rows = [sum(observed[i:i + 4]) for i in range(0, 16, 4)]
    cols = [sum(observed[i::4]) for i in range(4)]
    margins = [r * c for r in rows for c in cols]

    def mi(table):
        return fsum(x / n * log(x * n / m) for x, m in zip(table, margins) if x)

    locks = {'free': set(), 'A': cues, 'H': histories, 'both': cues | histories}
    return {name: _count(groups.values(), locked, tuple(observed), mi)
            for name, locked in locks.items()}
