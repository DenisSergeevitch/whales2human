"""Exhaustive small tests, including the later concentration proposition."""

from fractions import Fraction as Q
from itertools import product, pairwise
import numpy as np

import concentration as cc
from geometry import MINIMUM, MODES, FOLLOW, graph, value
from roster import Mark, Piece
from solver import Solver, local
from witness import verify


def words(original, bounds, used):
    """Enumerate every gap allocation and every inserted word."""
    if not bounds:
        if not used:
            yield ()
        return
    lo, hi = bounds[0]
    for k in range(lo, min(hi, used)+1):
        for suffix in words(original[1:], bounds[1:], used-k):
            for prefix in product((0, 1), repeat=k):
                yield prefix+original[:1]+suffix


def score(x):
    return value(len(x), sum(x), sum(a != b for a, b in pairwise(x)))


def tiny():
    cap = 4
    comparisons = 0
    for t in ((0,), (0, 32, 96), (0, 40, 10020, 20060),
              (0, 10010, 30011), (0, 30000, 50100)):
        for labels in product((0, 1), repeat=len(t)):
            # An early long tail can hide the apparent opening after row two.
            rows = tuple(Mark(i, '', '', b, Q(u, 1000), (), Q(30+80*(i == 0), 1000))
                         for i, (u, b) in enumerate(zip(t, labels)))
            run = Piece(0, rows)
            for mode in MODES+FOLLOW:
                groups = graph([run], {0: MINIMUM}, mode, cap)
                optimizer = Solver(groups, cap)
                solved = optimizer.solve()
                for budget in range(cap+1):
                    selected = optimizer.witness(solved, budget)
                    verify(selected, [run], mode)
                for group in (g for options in groups for g in options):
                    boxes = [(s.need, s.room) for s in group.slots]
                    for m in range(sum(a for a, _ in boxes), min(cap, sum(b for _, b in boxes))+1):
                        brute = min(map(score, words(group.roles, boxes, m)))
                        fast, chosen = local(group, m)
                        assert brute == fast
                        comparisons += 1
    print('Enumerated slot comparisons', comparisons)
    # First obstacle 30 ms, next mark 64 ms. Exactly one new 30 ms
    # interval fits with both clearances. Shorten the gap by one tick.
    for ticks, room in ((639, 0), (640, 1), (641, 1)):
        rows = (Mark(0, '', '', 1, Q(0), (), MINIMUM),
                Mark(1, '', '', 0, Q(ticks, 10000), (), MINIMUM))
        block = graph([Piece(0, rows)], {0: MINIMUM}, 'Inside', 2)[0][0]
        assert block.slots[1].room == room
    # The first call still blocks the gap after the second.
    rows = tuple(Mark(i, '', '', 1, Q(t, 1000), (), Q(w, 1000))
                 for i, (t, w) in enumerate(((0, 120), (40, 30), (130, 30))))
    block = graph([Piece(0, rows)], {0: MINIMUM}, 'Inside', 2)[0][0]
    assert block.slots[2].room == 0


def concentration():
    cases = 0
    for n in range(1, 5):
        for x in product((0, 1), repeat=n):
            for h in product((0, 1, 2), repeat=n-1):
                bounds = [(k, 4) for k in (0, *h, 0)]
                sizes = np.arange(sum(h), 5, dtype=np.int64)
                if not len(sizes):
                    continue
                truth = []
                for m in sizes:
                    best = [None]*4
                    for y in words(x, bounds, int(m)):
                        s = sum(a != b for a, b in pairwise(y))
                        count = y.count(1-x[0]) if s == 1 and len(set(x)) == 1 else 0
                        v = score(y)
                        for k in range(4):
                            if k < 3 and k < count:
                                continue
                            if best[k] is None or v < best[k]:
                                best[k] = v
                    truth.append(best)
                for k in range(4):
                    relaxed = cc.bound(x, h, k < 3, k, sizes)
                    for answers, estimate in zip(truth, relaxed):
                        assert Q(int(estimate), cc.DEN) <= answers[k]
                        cases += 1
    print('Enumerated concentration lower bounds', cases)
