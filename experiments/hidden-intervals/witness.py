"""Construct hidden times. Check all occupied pairs and independently reblock."""

from collections import Counter
from dataclasses import dataclass
from fractions import Fraction as Q
from itertools import pairwise

from geometry import CLEAR, NO_TIME, changes, value


@dataclass
class Entry:
    t: Q
    role: int
    length: Q
    added: bool


def times(group, words):
    width = group.length+CLEAR
    marks = []
    for i, word in enumerate(words):
        m = len(word)
        if i == 0:
            t = group.rows[0].t-width*m
        else:
            t = group.rows[i-1].t+group.slots[i].free
        for j, b in enumerate(word):
            if 0 < i < len(group.rows):
                # Stay close enough to the right endpoint after every start.
                t = max(t, group.rows[i].t-10*(m-j))
            marks.append(Entry(t, b, group.length, True))
            t += width
        if i < len(group.rows):
            row = group.rows[i]
            marks.append(Entry(row.t, row.role, row.length, False))
    return marks


def rescore(marks, extra):
    """Check all added intervals directly and rebuild ten-second cuts."""
    assert all(x.t < y.t for x, y in pairwise(marks))
    for i, x in enumerate(marks):
        if not x.added:
            continue
        for prev in marks[:i]:
            width = prev.length if prev.added or prev.role or not extra else 0
            assert prev.t+width+CLEAR <= x.t
        for later in marks[i+1:]:
            assert x.t+x.length+CLEAR <= later.t
    pieces = [[]]
    for i, x in enumerate(marks):
        if i and x.t-marks[i-1].t > 10:
            pieces.append([])
        pieces[-1].append(x)
    scores = []
    for p in pieces:
        assert any(not x.added for x in p)
        word = [x.role for x in p]
        scores.append(value(len(word), sum(word), changes(word)))
    return scores


def verify(selected, runs, mode, limit=None):
    """Check run membership and reserve rules separately from optimization."""
    j = added = joins = mandatory = ends = 0
    contributions = Counter()
    allocations = Counter()
    for run in runs:
        n = len(run.rows)
        offset = 0
        correct, expected = [], []
        while offset < n:
            g, words, score = selected[j]
            j += 1
            right = offset+len(g.rows)
            assert g.rows == run.rows[offset:right]
            count = sum(map(len, words))
            joins += g.joins
            mandatory += sum(x.need for x in g.slots)
            added += count
            ends += len(words[0])+len(words[-1])
            allocations[g.day] += count
            contributions[g.day] += score
            if mode not in NO_TIME:
                marks = times(g, words)
                if mode.startswith('Inside'):
                    assert not words[0] and not words[-1]
                for outer, word in ((not offset, words[0]), (right == n, words[-1])):
                    if mode == 'InnerEnds' and outer or mode == 'OuterEnds' and not outer:
                        assert not word
                    if outer and limit is not None:
                        assert len(word) <= limit
                if words[0]:
                    t = g.rows[0].t
                    assert marks[0].t >= t-10
                    if offset:
                        assert 2*marks[0].t >= t+run.rows[offset-1].t+10
                if words[-1]:
                    t = g.rows[-1].t
                    finish = marks[-1].t+marks[-1].length+CLEAR
                    assert finish <= t+10
                    if right < n:
                        assert 2*finish <= t+run.rows[right].t-10
                correct.extend(marks)
                expected.append(score)
            else:
                x = []
                for i, word in enumerate(words):
                    assert len(word) >= g.slots[i].need
                    x.extend(word)
                    if i < len(g.rows):
                        x.append(g.rows[i].role)
                assert value(len(x), sum(x), changes(x)) == score
            offset = right
        if mode not in NO_TIME:
            assert rescore(correct, mode.endswith('+')) == expected
    assert j == len(selected)
    return added, joins, mandatory, ends, allocations, contributions
