"""Exact mean and variance by marked-return contraction. See proof in README.md."""
from collections import Counter
from fractions import Fraction as F
from math import factorial, prod


def determinant(m):
    """Fraction-free elimination on a fresh integer matrix."""
    sign, scale = 1, 1
    for i in range(len(m)-1):
        j = next((k for k in range(i, len(m)) if m[k][i]), None)
        if j is None:
            return 0
        if j != i:
            m[i], m[j] = m[j], m[i]
            sign *= -1
        pivot = m[i][i]
        for row in m[i+1:]:
            for k in range(i+1, len(m)):
                row[k] = (row[k]*pivot - row[i]*m[i][k])//scale
        scale = pivot
    return sign*m[-1][-1] if m else 1


def strings(edges, start, end):
    """Count vertex words, with repeated copies of a directed edge indistinguishable."""
    degree, incoming = Counter(), Counter()
    for (x, y), n in edges.items():
        if n:
            degree[x] += n
            incoming[y] += n
    vertices = set(degree) | set(incoming) | {start, end}
    for x in vertices:
        if degree[x]-incoming[x] != (x == start)-(x == end):
            return 0
        if not degree[x] and x != end:
            return 0
    # Out-Laplacian minor. A loop contributes to degree and cancels on the diagonal.
    rest = sorted(vertices - {end})
    trees = determinant([[degree[x]*(x == y) - edges[x, y] for y in rest] for x in rest])
    orderings = prod(factorial(degree[v]-1) for v in rest)*factorial(degree[end])
    denominator = prod(factorial(n) for n in edges.values())
    result, leftover = divmod(trees*orderings, denominator)
    assert not leftover
    return result


def remove_pair(graph, x, y):
    smaller = graph.copy()
    smaller[x, y] -= 1
    smaller[y, x] -= 1
    return smaller


def moments(seq):
    g = Counter(zip(seq, seq[1:]))
    assert all(x != y for x, y in g)
    start, end = seq[0], seq[-1]
    total = strings(g, start, end)
    first = twice = 0
    for x, y in g:
        if not g[y, x]:
            continue
        h = remove_pair(g, x, y)
        # Two ordered marks on overlapping returns x-y-x and y-x-y in x-y-x-y.
        if h[x, y]:
            twice += 2*h[x, y]*strings(h, start, end)
        h[x, x] += 1
        first += h[x, x]*strings(h, start, end)
        for a, b in g:
            if not h[a, b] or not h[b, a]:
                continue
            j = remove_pair(h, a, b)
            j[a, a] += 1
            twice += h[x, x]*j[a, a]*strings(j, start, end)
    mean = F(first, total)
    return total, mean, F(first+twice, total)-mean**2
