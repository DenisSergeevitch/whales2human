"""Find both mandatory and optional pairs. Endpoints are distinct source lines."""
from collections import Counter, defaultdict
from typing import NamedTuple


class Choice(NamedTuple):
    size: int
    forced: set
    possible: set


def ordered(edges, time):
    """All longest chains, strict on both tag clocks. No distance tie-break."""
    sequence = sorted((time[a], time[b], (a, b)) for a, b in edges)

    def lengths(order, sign):
        done, result = [], {}
        for a, b, e in order:
            u, v = sign * a, sign * b
            length = 1 + max((n for x, y, n in done if x < u and y < v), default=0)
            done.append((u, v, length))
            result[e] = length
        return result

    prefix = lengths(sequence, 1)
    suffix = lengths(reversed(sequence), -1)
    size = max(prefix.values(), default=0)
    # A member of a longest chain has a fixed rank. It is compulsory
    # exactly when no other member of any longest chain has that rank.
    possible = {e for e in prefix if prefix[e] + suffix[e] == size + 1}
    ranks = Counter(prefix[e] for e in possible)
    forced = {e for e in possible if ranks[prefix[e]] == 1}
    return Choice(size, forced, possible)


def components(edges):
    touching = defaultdict(set)
    for e in edges:
        for z in e:
            touching[z].add(e)
    pending = set(edges)
    while pending:
        group = set()
        stack = [pending.pop()]
        while stack:
            edge = stack.pop()
            group.add(edge)
            for z in edge:
                found = pending & touching[z]
                stack.extend(found)
                pending.difference_update(found)
        yield group


def cardinality(group):
    """Largest disjoint subset by augmenting paths."""
    neighbors, owner = defaultdict(list), {}
    for a, b in group:
        neighbors[a].append(b)

    def augment(a, seen):
        for b in neighbors[a]:
            if b not in seen:
                seen.add(b)
                if b not in owner or augment(owner[b], seen):
                    owner[b] = a
                    return True
        return False

    return sum(augment(a, set()) for a in neighbors)


def disjoint(edges):
    size, forced, possible = 0, set(), set()
    for group in components(edges):
        n = cardinality(group)
        size += n
        for e in group:
            if cardinality(group - {e}) < n:
                forced.add(e)
            remaining = {(a, b) for a, b in group if a != e[0] and b != e[1]}
            if 1 + cardinality(remaining) == n:
                possible.add(e)
    return Choice(size, forced, possible)


def closest(scores, side):
    """Unique nearest counterpart per query on the given side."""
    offered = defaultdict(list)
    for e, d in scores.items():
        offered[e[side]].append((d, e))
    choices = set()
    for options in offered.values():
        best = min(d for d, _ in options)
        ties = [e for d, e in options if d == best]
        if len(ties) == 1:
            choices.add(ties[0])
    return choices


def compare(scores, time, side):
    near = closest(scores, side)
    mutual = near & closest(scores, 1 - side)
    return {
        "near": Choice(len(near), near, near),
        "mutual": Choice(len(mutual), mutual, mutual),
        "one": disjoint(scores),
        "order": ordered(scores, time),
    }
