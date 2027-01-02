"""A family of failures is equivalent for certification to its inclusion-minimal sets."""

import json
from collections import Counter, defaultdict
from pathlib import Path
from itertools import chain


def minimal(fail):
    if () in fail or not fail:
        raise ValueError("expected a passing original and at least one failure")
    if any(not 1 <= len(e) <= 2 or len(set(e)) != len(e) for e in fail):
        raise ValueError("expected singleton and pair edits")
    singles = {e[0] for e in fail if len(e) == 1}
    pairs = {tuple(sorted(e)) for e in fail if len(e) == 2 and singles.isdisjoint(e)}
    return singles, pairs


def abstract(groups, fail, listed):
    """Keep only incidence and strata. Graph IDs never denote file or worksheet rows."""
    singles, pairs = minimal(fail)
    targets = {i for (i,) in (e for e in listed if len(e) == 1)}
    if not targets <= singles:
        raise ValueError("expected to include the listed-only requirements")
    adj = defaultdict(set)
    for i, j in pairs:
        adj[i].add(j)
        adj[j].add(i)

    def key(i):
        return (groups[i], -len(adj[i]), sorted((groups[j], len(adj[j])) for j in adj[i]), i)

    order = (
        sorted(targets, key=lambda i: (groups[i], i))
        + sorted(singles - targets, key=lambda i: (groups[i], i))
        + sorted(adj, key=key)
    )
    aliases = {v: k for k, v in enumerate(order)}
    edges = sorted(sorted((aliases[i], aliases[j])) for i, j in pairs)
    counts = Counter(groups.values())
    return dict(
        sizes=[counts[c] for c in range(4)],
        group=[groups[i] for i in order],
        targets=len(targets),
        singles=len(singles),
        edges=edges,
    ), order


def load_graph():
    here = Path(__file__).resolve().parent
    g = json.loads((here / "graph.json").read_text())
    g["edges"] = [[i, j] for i, neighbors in g["edges"] for j in neighbors]
    return g, json.loads((here / "proof.json").read_text())


def edges_of(graph):
    n = graph["singles"]
    group = graph["group"]
    sizes = graph["sizes"]
    pairs = graph["edges"]
    if not (
        0 <= graph["targets"] <= n <= len(group)
        and len(sizes) == 4
        and all(type(i) is int and 0 <= i < 4 for i in group)
        and all(type(s) is int and s >= group.count(c) for c, s in enumerate(sizes))
        and all(type(i) is int and type(j) is int and n <= i < j < len(group) for i, j in pairs)
        and set(chain.from_iterable(pairs)) == set(range(n, len(group)))
        and pairs == sorted(pairs)
        and len(set(map(tuple, pairs))) == len(pairs)
    ):
        raise ValueError("invalid minimal graph")
    return [(i,) for i in range(n)] + list(map(tuple, pairs))
