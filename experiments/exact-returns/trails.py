"""Exact numbers of fixed-transition strings by overlapping return count."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import lru_cache


def returns(seq):
    return sum(x == z for x, z in zip(seq, seq[2:]))


def histogram(seq, width=None):
    """Fix the initial symbol and directed edge counts in each consecutive block."""
    # State between blocks: penultimate symbol and returns already seen.
    result = {(None, 0): 1}
    width = width or len(seq)
    for i in range(0, len(seq), width):
        block = seq[i:i+width]
        edges = Counter(zip(block, block[1:]))
        out = defaultdict(list)
        for j, (u, v) in enumerate(edges):
            out[u].append((j, v))

        @lru_cache(maxsize=100000)
        def walk(before, now, remaining):
            """Every possible next symbol is tried once, not once per identical edge."""
            if not any(remaining):
                return {(before, 0): 1}
            answers = Counter()
            for pos, nxt in out[now]:
                if remaining[pos]:
                    left = remaining[:pos] + (remaining[pos]-1,) + remaining[pos+1:]
                    for (last, k), n in walk(now, nxt, left).items():
                        answers[last, k+(before == nxt)] += n
            return answers

        first = block[0]
        suffix = walk(seq[i-1] if i else None, first, tuple(edges.values()))
        joined = Counter()
        for (prev, a), x in result.items():
            for (last, b), y in suffix.items():
                joined[last, a+b+(prev == first)] += x*y
        result = joined
        walk.cache_clear()

    counts = Counter()
    for (_, k), v in result.items():
        counts[k] += v
    assert counts[returns(seq)] > 0
    return counts


def combine(tables):
    result = {0: 1}
    for table in tables:
        new = Counter()
        for a, x in result.items():
            for b, y in table.items():
                new[a+b] += x*y
        result = new
    return result


def moments(table):
    total = sum(table.values())
    mean = F(sum(k*v for k, v in table.items()), total)
    var = F(sum(k*k*v for k, v in table.items()), total) - mean**2
    return total, mean, var


def test(table, observed):
    total = sum(table.values())
    p = F(sum(v for k, v in table.items() if k >= observed), total)
    cumulative, rejected = 0, 0
    for k in sorted(table, reverse=True):
        cumulative += table[k]
        if 20*cumulative <= total:
            rejected += table[k] * 2**k
    power = F(rejected, sum(v*2**k for k, v in table.items()))
    return p, power
