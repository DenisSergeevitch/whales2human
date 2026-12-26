"""Exact minimum transversal, lexicographically first, intersection and union."""
from collections import Counter
from functools import lru_cache


def connected(edges):
    adj = {}
    for e in edges:
        for i in e:
            adj.setdefault(i, set()).update(e)
    while adj:
        seen, todo = set(), {min(adj)}
        while todo:
            i = todo.pop()
            seen.add(i)
            todo.update(adj.pop(i)-seen)
        yield frozenset(e for e in edges if e[0] in seen)


def solve(edges):
    @lru_cache(None)
    def rec(left):
        if not left:
            return (), frozenset(), frozenset()
        pieces = list(connected(left))
        if len(pieces) > 1:
            parts = [rec(p) for p in pieces]
            return (tuple(sorted(x for best, _, _ in parts for x in best)),
                    frozenset().union(*(always for _, always, _ in parts)),
                    frozenset().union(*(ever for _, _, ever in parts)))
        degree = Counter(i for e in left for i in e)
        branch = min(left, key=lambda e: (len(e), -sum(degree[i] for i in e), e))
        choices = []
        for i in branch:
            rest = frozenset(e for e in left if i not in e)
            best, always, ever = rec(rest)
            choices.append((tuple(sorted((*best,i))), always | {i}, ever | {i}))
        result = min((b for b, _, _ in choices), key=lambda b: (len(b), b))
        ties = [(a, u) for b, a, u in choices if len(b) == len(result)]
        return result, frozenset.intersection(*(a for a,_ in ties)), frozenset.union(*(u for _,u in ties))

    result = rec(frozenset(edges))
    assert all(set(e).intersection(result[0]) for e in edges)
    assert result[1] <= set(result[0]) <= result[2]
    rec.cache_clear()
    return result
