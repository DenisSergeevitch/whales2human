"""Finite necessary test on a subset. Exhaust label and order choices before rejection."""
from itertools import combinations

from model import RAYS, between, connect, potentials


def obstruction(problem, chosen, g, latent=True, copies=True):
    """Return (excluded, branches visited). Suitable for small contradictory subsets."""
    step = 5 if latent else 1
    base = {i: j*step for j, i in enumerate(sorted(chosen))}
    options = {(i, j): list(problem.pairs[i, j].choices(g, copies))
               for i, j in combinations(base, 2)}
    count = 0

    def possible(states, table):
        nonlocal count
        count += 1
        # Arc consistency only discards labels with no compatible neighbor.
        while True:
            reduced = False
            for (i, j), choices in table.items():
                choices = [r for r in choices if r[0] in states[i] and r[1] in states[j]]
                if not choices:
                    return False
                table[i, j] = choices
                for k, mark in enumerate((i, j)):
                    seen = {row[k] for row in choices}
                    if states[mark] != seen:
                        states[mark] = seen
                        reduced = True
            if not reduced:
                break
        # Hull every choice left on each edge. A negative cycle excludes them all.
        edges = []
        if latent:
            for i, x in base.items():
                for side, tag in enumerate(problem.nodes[i]):
                    d = x+1+2*side
                    rays = {RAYS[label][side] for label in states[i]}
                    edges.extend(between(d, d+1, 0, tag.extra))
                    edges.extend(between(x, d, tag.lo-tag.extra*('R' in rays), tag.hi))
                    edges.extend(between(x, d+1, tag.lo, tag.hi+tag.extra*('D' in rays)))
        for key, choices in table.items():
            i, j = key
            endpoints = [row[3] for row in choices]
            span = min(x for x, y in endpoints), max(y for x, y in endpoints)
            tie = all(row[2] == 0 for row in choices)
            edges.extend(connect(base[i], base[j], problem.pairs[key], span, tie, latent))
        if potentials(step*len(base), edges) is None:
            return False
        undecided = [i for i in base if len(states[i]) > 1]
        if undecided:
            i = min(undecided, key=lambda k: len(states[k]))
            return any(possible({**states, i: {s}}, table.copy()) for s in sorted(states[i]))
        for key, choices in table.items():
            if len(choices) > 1:
                return any(possible(states.copy(), {**table, key: [r]}) for r in choices)
        return True

    ok = possible({i: set(range(4)) for i in base}, options)
    return not ok, count

