"""Geometry of a candidate partition. Units throughout are seconds."""

from dataclasses import dataclass
from fractions import Fraction as Q
from itertools import pairwise
from math import ceil

CLEAR = Q(2, 1000)
MINIMUM = Q(30, 1000)
MODES = ('Inside', 'Ends', 'Inside+', 'Ends+', 'Unlimited')
FOLLOW = ('InfiniteInside', 'InnerEnds', 'OuterEnds')
NO_TIME = ('Unlimited', 'InfiniteInside')


def changes(word):
    return sum(a != b for a, b in pairwise(word))


def value(n, b, s):
    return s-Q(2*b*(n-b), n)


def deciles(runs, days):
    ans = {}
    for d in days:
        lengths = sorted(x.length for run in runs if run.day != d for x in run.rows)
        ans[d] = lengths[(len(lengths)-1)//10]
    return ans


@dataclass(frozen=True)
class Slot:
    role: int | None   # None permits either label at no extra switch
    weight: int        # cost of releasing a single-role restriction
    need: int          # minimum number of additions for a bridge
    room: int          # maximum number
    free: Q            # time after the preceding start when a new one fits


@dataclass
class Group:
    day: object
    rows: tuple
    slots: tuple
    length: Q
    stop: int          # first original block outside this group

    @property
    def roles(self):
        return tuple(v.role for v in self.rows)

    @property
    def joins(self):
        return sum(g.need > 0 for g in self.slots)


def reserves(left, right):
    if left is None or right is None:
        return Q(10)
    return min(Q(10), (right.t-left.t-10)/2)


def options(run, start, d, mode, cap, outer_limit=None):
    """Yield groups indexed by start and exclusive stop in original blocks."""
    assert mode in MODES+FOLLOW and MINIMUM <= d < 9
    rows = run.rows
    width = d+CLEAR
    unlimited = mode in NO_TIME
    free = []
    end = rows[0].t
    for v in rows:
        stop = v.t if mode.endswith('+') and v.role == 0 else v.end
        end = max(end, stop)
        free.append(end-v.t+CLEAR)
    assert max(free) < 10

    def edge(i, side):
        space = Q(0)
        outer = i == (0 if side == 'before' else len(rows)-1)
        if mode.startswith('Ends') or (mode == 'InnerEnds' and not outer) or (
                mode == 'OuterEnds' and outer):
            if side == 'before':
                space = reserves(rows[i-1] if i else None, rows[i])
            else:
                nxt = rows[i+1] if i+1 < len(rows) else None
                space = reserves(rows[i], nxt)-free[i]
        capacity = cap if mode == 'Unlimited' else max(0, space//width)
        if outer and outer_limit is not None:
            capacity = min(capacity, outer_limit)
        return Slot(rows[i].role, 1, 0, min(cap, capacity), free[i])

    gaps, breaks = [], [0]
    for i, (x, y) in enumerate(pairwise(rows)):
        distance = y.t-x.t
        need = ceil(distance/10)-1
        if need:
            breaks.append(i+1)
        room = cap if unlimited else max(0, (distance-free[i])//width)
        role = x.role if x.role == y.role else None
        gaps.append(Slot(role, 2, need, min(room, cap), free[i]))

    breaks.append(len(rows))
    branches = []
    for j, a in enumerate(breaks[:-1]):
        left = edge(a, 'before')
        paths = []
        for k in range(j+1, len(breaks)):
            b = breaks[k]
            core = gaps[a:b-1]
            if any(g.need > g.room for g in core) or sum(g.need for g in core) > cap:
                break
            slots = (left, *core, edge(b-1, 'after'))
            paths.append(Group(run.day, rows[a:b], slots, d, start+k))
        assert paths
        branches.append(paths)
    return branches


def graph(runs, lengths, mode, cap, outer_limit=None):
    branches = []
    for run in runs:
        branches.extend(options(run, len(branches), lengths[run.day], mode, cap, outer_limit))
    return branches
