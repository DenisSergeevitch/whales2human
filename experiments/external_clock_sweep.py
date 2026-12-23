"""Exact issue cells for external-clock-plan.md. Only the standard library.

Input is (end, records) from external_clock_input. Times, lo and hi use
integer clock units. Shift and phase arguments are in milliseconds.
Only keys and x enter the updated forecast. Row IDs and cell boundaries
are for accounting, never model inputs.
"""
from bisect import bisect_right
from collections import Counter
from fractions import Fraction
from itertools import pairwise
from random import Random
from typing import NamedTuple


MS = 3 * 10**18
STEP = 200 * MS
A_EDGES = (50, 150, 250, 450, 850, 1650, 4000)
B_EDGES = (0, 50, 100, 150, 200, 400, 800, 1000, 1600, 4000)


class Cell(NamedTuple):
    weight: Fraction
    keys: tuple
    own: tuple
    m: int
    x: Fraction
    recent: bool
    cue: tuple
    involved: frozenset
    n: int
    k: int
    nb: int
    kb: int
    target: tuple
    lo: int
    hi: int


class _Marks:
    """Chronological marks of one role. Keep ties and repeated row IDs."""

    def __init__(self, records, role):
        marks = sorted((z, line, j > 0) for line, (_, r, times) in records.items()
                       if r == role for j, z in enumerate(times))
        self.times = tuple(z for z, _, _ in marks)
        self.ids = tuple(line for _, line, _ in marks)
        self.cont = tuple(later for _, _, later in marks)

    def cut(self, t):
        return bisect_right(self.times, t)

    def continuations(self, left, right):
        return sum(self.cont[left:right])


def _state(a, b, t, lag, outcomes):
    # The cuts include all marks at their timestamp. Subtracting the older
    # cut leaves a left-open, right-closed mark window.
    ac = [a.cut(t-lag-age*MS) for age in A_EDGES]
    bc = [b.cut(t-age*MS) for age in B_EDGES]
    cue = tuple(a.ids[i] for i in range(ac[2], ac[0]) if a.cont[i])
    m = len(cue)
    early = a.continuations(ac[2], ac[1])
    coarse = (m, ac[1]-ac[2]-early, ac[0]-ac[1]-(m-early))
    x = Fraction(early, m) if m else Fraction(0)
    recent = bc[0] > bc[7]
    young = tuple(bc[i]-bc[i+1] for i in range(4))
    young += (bc[0]-bc[4]-b.continuations(bc[4], bc[0]),)

    def older(cuts):
        return tuple(min(5, i-j) for i, j in pairwise(cuts))

    # The 1000 ms boundary is used only for the support census.
    b_old = older(bc[4:7] + bc[8:])
    middle = coarse + young
    keys = coarse, middle, middle + b_old + older(ac[2:])
    own = (), young, young + b_old
    stop = half = bc[0]
    if outcomes:
        half, stop = b.cut(t+STEP//2), b.cut(t+STEP)
    target = b.ids[bc[0]:stop]
    involved = frozenset(a.ids[ac[-1]:ac[0]] + b.ids[bc[-1]:stop])
    return (keys, own, m, x, recent, cue, involved, len(target), half-bc[0],
            b.continuations(bc[0], stop), b.continuations(bc[0], half), target)


def cells(stream, *, outcomes=False, shift=0, phase=None):
    """Yield the phase integral on [lo,hi) or weight-one points at lo=hi.

    With outcomes off, target is empty, the four future counts are zero,
    and no target boundaries or target row credits enter the sweep.
    """
    if shift not in (0, 400) or phase not in (None, 0, 100):
        raise ValueError('Unknown clock setting')
    end, records = stream
    start, stop = 4400*MS, end-STEP
    if stop < start:
        return
    a, b = _Marks(records, 0), _Marks(records, 1)
    # A mark of age in [u,v) contributes from z+u through just before z+v.
    # For the discrete grid include the very last allowed issue point.
    limit = stop if phase is None else stop+1
    edges = {start, limit}
    for marks, ages in ((a, tuple(shift+i for i in A_EDGES)),
                        (b, B_EDGES + ((-200, -100) if outcomes else ()))):
        for age in ages:
            offset = age * MS
            edges.update(z+offset for z in marks.times if start < z+offset < limit)
    for lo, hi in pairwise(sorted(edges)):
        if phase is None:
            yield Cell(Fraction(hi-lo, STEP), *_state(a, b, lo, shift*MS, outcomes), lo, hi)
        else:
            first = lo + (phase*MS-lo) % STEP
            if first < hi:
                state = _state(a, b, first, shift*MS, outcomes)
                for t in range(first, hi, STEP):
                    yield Cell(Fraction(1), *state, t, t)


def latent(copied=(0, 2)):
    """Generate both streams from a common script, without a response."""
    records = {}
    for i, (start, d, e) in enumerate(((6000, 410, 480), (14000, 460, 430), (22000, 450, 470))):
        schedule = start, start+d, start+d+e
        records[i] = 'motif', 0, tuple(t*MS for t in schedule)
        if i in copied:
            records[i+3] = 'motif', 1, tuple((t+250)*MS for t in schedule)
    return 30000*MS, records


def _direct(records, twice_t, shift, outcomes):
    """Slow definition on doubled integer time so even half-unit midpoints are exact."""
    def window(role, lower, upper):
        low, high = twice_t+2*lower*MS, twice_t+2*upper*MS
        return sorted((z, line, j) for line, (_, r, times) in records.items() if r == role
                      for j, z in enumerate(times) if low < 2*z <= high)

    def starts(marks):
        return sum(j == 0 for _, _, j in marks)

    early = window(0, -250-shift, -150-shift)
    late = window(0, -150-shift, -50-shift)
    cue = tuple(line for _, line, j in early+late if j)
    m = len(cue)
    x = Fraction(len(early)-starts(early), m) if m else Fraction(0)
    coarse = m, starts(early), starts(late)
    young = tuple(len(window(1, -z-50, -z)) for z in range(0, 200, 50))
    young += (starts(window(1, -200, 0)),)
    old_b = tuple(min(5, len(window(1, -v, -u)))
                  for u, v in ((200, 400), (400, 800), (800, 1600), (1600, 4000)))
    old_a = tuple(min(5, len(window(0, -v-shift, -u-shift)))
                  for u, v in ((250, 450), (450, 850), (850, 1650), (1650, 4000)))
    keys = coarse, coarse+young, coarse+young+old_b+old_a
    own = (), young, young+old_b
    past = window(0, -4000-shift, -50-shift) + window(1, -4000, 0)
    future = window(1, 0, 200) if outcomes else []
    first = window(1, 0, 100) if outcomes else []
    ids = frozenset(line for _, line, _ in past+future)
    return (keys, own, m, x, bool(window(1, -1000, 0)), cue, ids,
            len(future), len(first), len(future)-starts(future), len(first)-starts(first),
            tuple(line for _, line, _ in future))


def synthetic():
    """Only constructed schedules. Compare every field on ties and between boundaries."""
    if not __debug__:
        raise RuntimeError('Assertions required')
    assert not list(cells((4599*MS, {})))
    assert not list(cells((4600*MS, {})))
    last, = cells((4600*MS, {}), phase=0)
    assert last.weight == 1 and last.lo == last.hi == 4400*MS
    quiet, = cells((4900*MS, {}), outcomes=True)
    assert quiet.weight == Fraction(3, 2) and not quiet.involved
    # One unseen row changes only the timing reveal when its second mark moves.
    def one(second):
        fixed = (4600*MS, {9: ('test', 0, (4100*MS, second*MS))})
        c, = cells(fixed, phase=0)
        return c
    early, late = one(4250), one(4350)
    assert early.x == 1 and late.x == 0 and early._replace(x=late.x) == late

    def check(stream, shift, outcomes, unit=False):
        end, records = stream
        seq = list(cells(stream, shift=shift, outcomes=outcomes))
        assert sum(c.weight for c in seq) == Fraction(end-4600*MS, STEP)
        assert seq[0].lo == 4400*MS and seq[-1].hi == end-STEP
        assert all(p.hi == q.lo for p, q in pairwise(seq))
        for c in seq:
            assert 0 < c.weight == Fraction(c.hi-c.lo, STEP)
            assert c[1:-2] == _direct(records, c.lo+c.hi, shift, outcomes)
            if unit:
                assert c.lo % MS == c.hi % MS == 0
                for t in range(c.lo, c.hi, MS):
                    assert c[1:-2] == _direct(records, 2*t+MS, shift, outcomes)
        if outcomes:
            def exposure(rows):
                by_issue = Counter()
                for c in rows:
                    by_issue[c.keys, c.own, c.m, c.x, c.recent, c.cue] += c.weight
                return by_issue
            assert exposure(seq) == exposure(cells(stream, shift=shift))
        for phase in (0, 100):
            fixed = list(cells(stream, shift=shift, outcomes=outcomes, phase=phase))
            assert [c.lo for c in fixed] == list(range((4400+phase)*MS, end-STEP+1, STEP))
            for c in fixed:
                assert c.lo == c.hi and c.weight == 1
                assert c[1:-2] == _direct(records, 2*c.lo, shift, outcomes)

    rng = Random(1569)
    for shift in (0, 400):
        records = {}
        for role, ages in ((0, A_EDGES), (1, B_EDGES+(-100, -200))):
            for age in ages:
                z = (4600-age-(shift if not role else 0))*MS
                records[len(records)] = 'tie', role, (z,)
                records[len(records)] = 'tie', role, (z-1, z, z+1)
        for _ in range(7):
            records[len(records)] = 'capped', 1, (4250*MS,)
        stream = 4800*MS, records
        for outcome in (False, True):
            check(stream, shift, outcome)
        # Replacing every future suffix leaves the issue fields unchanged.
        past = {i: (rec, role, tuple(z for z in times if z <= 4600*MS))
                for i, (rec, role, times) in records.items()}
        before = list(cells((stream[0], past), phase=0, shift=shift))[-1]
        after = list(cells(stream, phase=0, shift=shift))[-1]
        assert before == after and not after.target
        capped = {i for i, (name, _, _) in records.items() if name == 'capped'}
        assert capped <= after.involved and after.own[2][5] == 5
        assert list(cells(stream, phase=0, shift=shift, outcomes=True))[-1].n > 0
        for _ in range(4):
            random_rows = {i: ('test', i % 2, tuple(z*MS for z in sorted(
                rng.sample(range(3850, 4840), rng.randint(1, 6))))) for i in range(10)}
            for outcome in (False, True):
                check((4840*MS, random_rows), shift, outcome, unit=True)

    for copied in ((0, 2), (1,)):
        stream = latent(copied)
        check(stream, 0, True)
        seq = list(cells(stream, outcomes=True))
        assert sum(c.weight for c in seq if c.m) == 6
        assert sum(c.weight for c in seq if c.m and c.n) == 2*len(copied)
        for c in seq:
            if c.m:
                assert c.m == 1 and c.n == int(c.cue[0] in copied)
                if c.n:
                    assert c.k == c.x
