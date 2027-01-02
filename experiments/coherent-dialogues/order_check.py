"""Independent checks of the relabelled timeline and original parent mismatches."""

from collections import Counter
from itertools import pairwise

_STEPS = {'sw091a': 6432, 'sw078c': 16346}
_OTHER = 4


def _connected(calls, start, stop):
    for i in range(start, stop):
        x, y = calls[i], calls[i + 1]
        if x.file != y.file or x.bout is None or x.bout != y.bout or y.t - x.t > 20:
            return False
        step = _STEPS.get(x.file[:6])
        if step is not None and x.t < step <= y.t:
            return False
    return True


def _ordered(calls, bad):
    # Index before screening: an unusable neighbor cannot be replaced by a farther one.
    last, previous, following = {}, {}, {}
    for i, call in enumerate(calls):
        key = call.file, call.role
        if key in last:
            j = last[key]
            previous[i] = j
            following[j] = i
        last[key] = i

    for i, (a, y) in enumerate(pairwise(calls), 1):
        if a.role == y.role or not 0 < y.t - a.end <= 5 or i not in previous:
            continue
        j = previous[i]
        h = calls[j]
        if h.end >= a.t or y.t - h.t > 20 or not _connected(calls, j, i):
            continue
        if any(c.kind == _OTHER or c.line in bad for c in (h, a, y)):
            continue

        future = None
        # Since Y immediately follows A and differs in role, A's successor is after Y.
        k = following.get(i - 1)
        if k is not None:
            f = calls[k]
            if (0 < f.t - y.end <= 5 and f.kind != _OTHER and f.line not in bad
                    and _connected(calls, i, k)):
                future = f.line
        yield h.line, a.line, y.line, future


def check(calls, bad, rows, parent):
    """Check every line tuple, then partition Y != A using only the parent labels."""
    difference = Counter(_ordered(calls, bad))
    difference.subtract((r.h.line, r.a.line, r.y.line, None if r.f is None else r.f.line)
                        for r in rows)
    for lines, delta in difference.items():
        if delta:
            raise AssertionError(f'H,A,Y,F {lines}: recount minus primary = {delta}')

    missing = untyped = held = left = third = 0
    for p in parent:
        if p.b.kind == p.a.kind:
            continue
        if p.h is None:
            missing += 1
        elif p.h.kind == _OTHER:
            untyped += 1
        elif p.h.kind == p.b.kind:
            held += 1
        elif p.h.kind == p.a.kind:
            left += 1
        else:
            third += 1
    return missing, untyped, held, left, third
