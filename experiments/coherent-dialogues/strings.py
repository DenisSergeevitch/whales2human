"""Whole-string controls on the unchanged primary pair panel."""

from collections import Counter
from functools import cache
from itertools import pairwise
from math import factorial, prod
from random import Random

import numpy as np


DRAWS = 9_999
SEED = 5603


def _strings(calls):
    strings = []
    active = {}
    previous = None
    for row in calls:
        if (previous is None or row.file != previous.file or row.bout != previous.bout
                or row.t - previous.t > 20):
            active.clear()
        previous = row
        if row.bout is None:  # Both boundaries break; the row itself stays fixed.
            continue
        if row.kind == 4:
            active.pop(row.role, None)
            continue
        if row.role not in active:
            active[row.role] = []
            strings.append(active[row.role])
        active[row.role].append(row)
    strings.sort(key=lambda s: s[0].line)
    return strings


def _trails(word):
    """Count distinct completions and index them in lexicographic order."""
    edges = [0] * 16
    for a, b in pairwise(word):
        edges[4 * a + b] += 1
    variable = set()

    @cache
    def suffix(a, remaining):
        left = sum(remaining)
        if not left:
            return 1, ()  # The final type is determined by the edge counts.
        ways = 0
        branches = []
        for b in range(4):  # One branch per next type, not per copy of an edge.
            i = 4 * a + b
            if remaining[i]:
                rest = remaining[:i] + (remaining[i] - 1,) + remaining[i + 1:]
                count, children = suffix(b, rest)
                if count:
                    ways += count
                    branches.append((b, count, children))
        position = len(word) - 1 - left
        if ways and word[position] != a:
            variable.add(position)  # Reachable prefix with a complete continuation.
        return ways, tuple(branches)

    size, root = suffix(word[0], tuple(edges))
    suffix.cache_clear()

    def unrank(rank):
        result = [word[0]]
        branches = root
        while branches:
            for b, count, children in branches:
                if rank < count:
                    result.append(b)
                    branches = children
                    break
                rank -= count
            else:
                raise IndexError(rank)
        return result

    return size, variable, unrank


def _sample(strings, preserve):
    rng = Random(SEED)
    support = 1
    varying = 0
    labels = {}
    for string in strings:
        word = [row.kind for row in string]
        if len(set(word)) == 1:
            continue
        if preserve:
            size, positions, unrank = _trails(word)
            if size == 1:
                continue
            if size <= DRAWS:
                unrank = cache(unrank)
            samples = [word] + [unrank(rng.randrange(size)) for _ in range(DRAWS)]
        else:
            size = factorial(len(word)) // prod(factorial(n) for n in Counter(word).values())
            positions = range(len(word))
            samples = [word]
            for _ in range(DRAWS):
                draw = word.copy()
                rng.shuffle(draw)
                samples.append(draw)
        support *= size
        varying += 1
        # Index zero is the observation. Each later index is one complete draw,
        # shared across all occurrences of a row on either side of any pair.
        kinds = np.asarray(samples, dtype=np.uint8)
        for i in positions:
            labels[string[i].line] = kinds[:, i]
    return support, varying, labels


def _scores(pairs, labels):
    tables = np.zeros((DRAWS + 1, 16), dtype=np.int32)
    draws = np.arange(DRAWS + 1)
    fixed = np.zeros(16, dtype=np.int32)
    for pair in pairs:
        a, b = pair.a, pair.b
        if a.line in labels or b.line in labels:
            cells = 4 * labels.get(a.line, a.kind) + labels.get(b.line, b.kind)
            tables[draws, cells] += 1
        else:
            fixed[4 * a.kind + b.kind] += 1
    tables += fixed
    tables = tables.reshape(-1, 4, 4)
    # The A and B margins can both change; recompute their entropies each draw.
    p = np.arange(len(pairs) + 1) / len(pairs)
    p[1:] *= -np.log(p[1:])
    mi = (p[tables.sum(axis=1)].sum(axis=1) + p[tables.sum(axis=2)].sum(axis=1)
          - p[tables].sum(axis=(1, 2)))
    return len(pairs) - fixed.sum(), mi, tables.trace(axis1=1, axis2=2)


def _report(name, scores, tolerance):
    observed, draws = scores[0], scores[1:]
    upper = 1 + np.count_nonzero(draws >= observed - tolerance)
    constant = np.ptp(draws) <= tolerance
    print(f"  {name}: observed={observed:.10g} MC mean={draws.mean():.10g} "
          f"upper={upper}/{DRAWS + 1} ({upper / (DRAWS + 1):.4f}) MC constant={constant}")


def challenge(calls, pairs):
    strings = _strings(calls)
    typed = sum(row.kind < 4 for row in calls)
    print(f"Whole strings: {len(strings)} known-Bout strings, {sum(map(len, strings))} "
          f"of {typed} typed rows; {DRAWS} draws per model, seed {SEED}")
    for preserve, name in ((True, 'First type + transitions'), (False, 'Within-string shuffle')):
        support, varying, labels = _sample(strings, preserve)
        affected, mi, matches = _scores(pairs, labels)
        if preserve:
            path_count = support
        print(f"{name}: {support} distinct orderings; possible variation in "
              f"{varying} strings, {len(labels)} rows, {affected}/{len(pairs)} A-B pairs")
        _report('MI (nats)', mi, 1e-12)
        _report('Matches', matches, 0)
    return path_count
