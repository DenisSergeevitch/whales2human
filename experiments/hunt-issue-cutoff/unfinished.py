"""Direct single-bearing eligibility scan for T-4223 at 34bdcab1."""
import hashlib
from pathlib import Path
import runpy
from statistics import median
import sys

import numpy as np

DIGEST = 'c2843777cd1ec77f7b5eb8e5f522ac86679130f7ed2bd5a13abd69efa35edcf7'
END = 130


def steady(times):
    # One bearing only. Collapse copies using the preceding raw click.
    kept = [t for i, t in enumerate(times) if i == 0 or t-times[i-1] > .12]
    gaps = [b-a for a, b in zip(kept, kept[1:])]
    if len(gaps) < 6:
        return False
    count = 0
    for i, gap in enumerate(gaps):
        mid = median(gaps[max(0, i-5):i+6])
        count += .4 < mid < 2 and abs(gap/mid-1) < .25
    return count >= 6


def direct(times, rows, a, z, reverse, all_rows):
    # No parent masks, cached windows, neighbour lists or moved-call indices.
    known = [(b, e) for b, e in rows if all_rows or (b >= a if reverse else e <= z)]
    x, y = (a-3, a) if reverse else (z, z+3)
    visible = [t for t in times if (t >= x if reverse else t < y)
               and not any(b-.01 <= t <= e+.12 for b, e in known)]
    for t in visible:
        if x <= t < y and not any(.12 < abs(t-q) <= .4 for q in visible):
            return False
    starts = range(x, z+31) if reverse else range(a-45, y-14)
    return not any(steady([t for t in visible if s <= t < s+15]) for s in starts)


def examples():
    for sign in (1, -1):
        for end in (0., .01, 3.2):
            marks = [60.0, 60.6, 61., 61.08, 63.9, 64.15]
            rows = [(60., 61.+end), (63.9, 64.15)]
            if sign < 0:
                marks = [121-t for t in marks]
                rows = [(121-z, 121-a) for a, z in rows]
            yield sorted(marks), rows
    rng = np.random.default_rng(4392)
    for _ in range(24):
        start = int(rng.integers(37, 81))
        train = [start+i*.75 for i in range(10)]
        marks = [int(t)/100 for t in rng.integers(3000, 10000, size=25)]
        marks += train + [60., 61., 63.95, 64., 64.2, 57., 56.8]
        rows = [(60., 61.), (60., 64.2), (56.8, 57.), (start, train[-1])]
        rows += [(t, t+1.25) for t in marks[:8]]
        yield sorted(marks), rows


def main(path):
    source = Path(path).read_bytes()
    if hashlib.sha256(source).hexdigest() != DIGEST:
        raise ValueError('Expected steady.py from 34bdcab1')
    m = runpy.run_path(path)
    u = np.array([1., 0., 0.])
    counts = np.zeros((2, 4), int)
    for times, rows in examples():
        t, v = np.array(times), np.tile(u, (len(times), 1))
        membership = m['taken'](t, v, [(a, z, u) for a, z in rows])
        flags = m['steady'](t, v, u, END, *membership)
        decisions = m['moved'](flags, 60., 1., END)
        free = np.isinf(membership[0])
        unrestricted = m['steady'](t[free], v[free], u, END)
        removed = m['moved'](unrestricted, 60., 1., END)
        assert len(decisions) == END
        for shift, decision in enumerate(decisions):
            a = (60+shift) % END
            assert decision[0] == (45 <= a <= END-46)
            if not decision[0]:
                continue
            for back, column in enumerate((1, 3)):
                expected = direct(times, rows, a, a+1, back, False)
                control = direct(times, rows, a, a+1, back, True)
                assert control == removed[shift, column]
                counts[back] += [1, expected, decision[column] != expected,
                                 control != expected]
    print('direction decisions eligible mismatches all_rows_disagree')
    for label, row in zip(('forward', 'reverse'), counts):
        print(label, *row)
    assert not counts[:, 2].any() and counts[:, 3].sum() > 0


if __name__ == '__main__':
    main(sys.argv[1])
