"""Post-score checks: direct walks, exact whole-dialogue tables and an endpoint control."""

from collections import Counter, defaultdict
from decimal import Decimal
from functools import cache
from itertools import groupby, pairwise, product
from math import prod
from operator import add
from random import Random

from strings import DRAWS, SEED, _report, _scores


def walks(word):
    edges = Counter(pairwise(word))
    path = [word[0]]

    def extend():
        if len(path) == len(word):
            yield tuple(path)
            return
        for next_kind in range(4):
            edge = path[-1], next_kind
            if edges[edge]:
                path.append(next_kind)
                edges[edge] -= 1
                yield from extend()
                edges[edge] += 1
                path.pop()

    yield from extend()


def alternatives(calls, cut):
    by_role = defaultdict(list)
    section = 0
    for i, c in enumerate(calls):
        if not c.bout:
            section += 1
            continue
        prev = calls[i-1] if i else None
        if not prev or prev.file != c.file or prev.bout != c.bout or c.t - prev.t > 20:
            section += 1
        by_role[section, c.role].append(c)
    for stream in by_role.values():
        for typed, run in groupby(stream, lambda c: c.kind < 4 and c.line not in cut):
            if typed:
                rows = list(run)
                original = tuple(c.kind for c in rows)
                if len(set(original)) == 1:
                    continue
                options = list(walks(original))
                if len(options) > 1:
                    yield rows, options


def convolve(first, second):
    result = Counter()
    for a, m in first.items():
        for b, n in second.items():
            result[tuple(map(add, a, b))] += m * n
    return result


def block_table(pairs, choices):
    # Only strings sharing a scored edge need joint enumeration. Every other
    # component contributes an independent additive contingency table.
    source = {}
    links = {k: set() for k in range(len(choices))}
    for k, (rows, paths) in enumerate(choices):
        for j, c in enumerate(rows):
            if any(path[j] != c.kind for path in paths):
                source[c.line] = k
    edges = defaultdict(list)
    fixed = [0] * 16
    for a, b, _ in pairs:
        left, right = source.get(a.line), source.get(b.line)
        if left is None and right is None:
            fixed[4 * a.kind + b.kind] += 1
            continue
        if left is not None and right is not None:
            links[left].add(right)
            links[right].add(left)
        edges[left if left is not None else right].append((a, b))
    total = Counter({tuple(fixed): 1})
    while links:
        pending, component = {next(iter(links))}, set()
        while pending:
            k = pending.pop()
            component.add(k)
            pending.update(links.pop(k) - component)
        members = [choices[k] for k in component]
        linked = [pair for k in component for pair in edges[k]]
        hist = Counter()
        for paths in product(*(options for _, options in members)):
            kind = {c.line: t for (rows, _), path in zip(members, paths) for c, t in zip(rows, path)}
            cells = [0] * 16
            for a, b in linked:
                cells[4 * kind.get(a.line, a.kind) + kind.get(b.line, b.kind)] += 1
            hist[tuple(cells)] += 1
        total = convolve(total, hist)
    assert total.total() == prod(len(options) for _, options in choices)
    return total


def margins(cells):
    return [sum(cells[k:k+4]) for k in range(0, 16, 4)] + [sum(cells[k::4]) for k in range(4)]


def ratio(cells):
    # exp(n MI) / n**n. In this experiment both margins can move.
    return prod(v ** v for v in cells), prod(v ** v for v in margins(cells))


SCALE = 10 ** 16


@cache
def term(k):
    # Round k log k once with 28 decimal digits; k <= 1095. Error < 1 scaled unit.
    return round(Decimal(k).ln() * k * SCALE) if k > 1 else 0


def score(cells):
    return sum(map(term, cells)) - sum(map(term, margins(cells)))


def summary(label, by_block, pairs):
    tables = Counter({(0,) * 16: 1})
    for block in by_block.values():
        tables = convolve(tables, block)
    observed = [0] * 16
    for a, b, _ in pairs:
        observed[4 * a.kind + b.kind] += 1
    assert tuple(observed) in tables
    cutoff = score(observed)
    u, v = ratio(observed)
    same = sum(observed[::5])
    n = len(pairs)
    mass = tables.total()
    scores = []
    hits = Counter()
    upper = 0
    for cells, count in tables.items():
        value = score(cells)
        # 16 cells + 8 margins per table. Resolve even near ties by exact integers.
        if abs(value - cutoff) <= 48:
            top, bottom = ratio(cells)
            reaches = top * v >= u * bottom
        else:
            reaches = value > cutoff
        if reaches:
            upper += count
        hits[sum(cells[::5])] += count
        if label == 'primary':
            scores.append(((term(n) + value) / (n * SCALE), count))
    hit_tail = sum(count for k, count in hits.items() if k >= same)
    avg = sum(k * w for k, w in hits.items()) / mass
    print(f'{label}: n={n} tables={len(tables)} ways={mass} '
          f'MI upper={upper} ({upper/mass:.6f}) matches={same} vs {avg:.6f} upper={hit_tail} ({hit_tail/mass:.6f})')
    if label == 'primary':
        print('  MI min/mean/max:', *(f'{x:.8f}' for x in
              (min(scores)[0], sum(k*w for k, w in scores) / mass, max(scores)[0])))
        print('  matches min/max:', min(hits), max(hits))
        for key, dist in by_block.items():
            mean = sum(sum(t[::5]) * w for t, w in dist.items()) / dist.total()
            actual = sum(p.a.kind == p.b.kind for p in pairs if p.b.day in key.split('+'))
            print(f'  block {key}: {actual} vs {mean:.5f}; difference={actual-mean:+.5f}')


def endpoint_check(options, pairs):
    # Shuffle just the interiors of the strings that could change in the walk model.
    import numpy as np
    rng = Random(SEED)
    labels = {}
    for rows, _ in sorted(options, key=lambda x: x[0][0].line):
        interior = rows[1:-1]
        word = [c.kind for c in interior]
        draws = [word]
        for _ in range(DRAWS):
            copy = word.copy()
            rng.shuffle(copy)
            draws.append(copy)
        labels.update(zip((c.line for c in interior), np.array(draws, dtype=np.uint8).T))
    affected, mi, matches = _scores(pairs, labels)
    print('Same strings and endpoints, variable pairs:', affected)
    _report('MI (nats)', mi, 1e-12)
    _report('Matches', matches, 0)


def check_paths(calls, panels, bad, blocks, expected):
    print('\nPost-score exact whole-string check')
    for name, pairs in panels:
        choices = list(alternatives(calls, bad if name == 'screened' else set()))
        tables = {}
        for block in blocks:
            days = block.split('+')
            tables[block] = block_table([p for p in pairs if p.b.day in days],
                                        [x for x in choices if x[0][0].day in days])
        summary(name, tables, pairs)
        if name == 'primary':
            assert prod(t.total() for t in tables.values()) == expected
            for key in blocks:
                remaining = {k: t for k, t in tables.items() if k != key}
                summary('omit ' + key, remaining, [p for p in pairs if p.b.day not in key.split('+')])
            endpoint_check(choices, pairs)
