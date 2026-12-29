"""Synthetic checks with direct circular comparisons and Cartesian products."""
from itertools import product
from pathlib import Path
import sys
from types import SimpleNamespace

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bounds
import grid


def distance(a, b, unit):
    return abs((a - b + 180*unit) % (360*unit) - 180*unit)


def direct(file, t, angle, phase, unit, reverse):
    centres = 2*unit*np.arange(360) + phase
    member = distance(centres[:, None], 2*angle, 2*unit) < 12*unit
    sizes = member.sum(1)
    priority = sorted(range(360), key=lambda i: (-sizes[i], -i if reverse else i))
    chosen = []
    active = np.zeros((len(file.starts), 2), int)
    near = np.full((len(file.original), len(file.starts)), grid.MISSING)
    count = 0
    for i in priority:
        if sizes[i] < 30:
            break
        if any(distance(i, j, 1) < 13 for j in chosen):
            continue
        chosen.append(i)
        ticks = np.sort(t[member[i]])
        if sum(.25 < b-a < 1.6 for a, b in zip(ticks, ticks[1:])) < 20:
            continue
        count += 1
        for j, start in enumerate(file.starts):
            intervals = [sum(sum(5*k <= ticks) - sum(5*(k+1) <= ticks) >= 2
                             for k in range(begin, begin+12))
                         for begin in (start-12, start)]
            active[j] += intervals
            match = distance(file.original * 2*unit, centres[i], 2*unit) <= 12*unit
            near[match, j] = intervals[1] - intervals[0]
    return count, active[:, 0], active[:, 1], near


def compare(t, az):
    file = SimpleNamespace(starts=np.array([12, 34]), original=np.arange(0, 360, 15))
    unit = 100
    angle = np.rint(np.array(az)*unit).astype(int) + 180*unit
    keys = sorted({0, 1} | {2*int(x % unit) + v for x in angle for v in (0, 1)})
    for reverse in (False, True):
        out = grid.sweep(file, np.array(t), np.array(az), unit, reverse)
        np.testing.assert_array_equal(out.key, keys)
        for i, key in enumerate(keys):
            expected = direct(file, np.array(t), angle, key, unit, reverse)
            actual = out.count[i], out.before[i], out.after[i], out.nearby[i]
            for a, b in zip(expected, actual):
                np.testing.assert_array_equal(a, b)
    return out


def beams():
    compare([], [])
    for size in (29, 30, 31):
        example = compare(np.arange(size)*.5, [-180]*size)
        assert all(example.count == int(size >= 30))
    for gaps in (19, 20):
        ticks = np.r_[np.zeros(10), np.arange(gaps+1)*.5, 18., 18.25]
        assert all(compare(ticks, np.zeros(len(ticks))).count == int(gaps >= 20))
    # The first candidate at 0 degrees fails, suppressing the good one at +7.
    data = np.r_[np.zeros(200), np.arange(30)*.5]
    angle = np.repeat([-5.75, 5.75, 7.], [100, 100, 30])
    assert compare(data, angle).count[0] == 0
    # Both gap endpoints are excluded. Use an exact stored float for 1.6.
    data = np.r_[0., 1.6, 4. + np.arange(20)*.5, 32. + np.arange(8)*.25]
    assert all(compare(data, np.zeros(len(data))).count == 0)
    scores = np.zeros((3, 360), int)
    scores[:, [0, 12, 13, 348, 347]] = 30
    for reverse, expected in [(False, [0, 13, 347]), (True, [348, 13])]:
        row, col = grid.selected(scores.copy(), reverse)
        assert list(col[row == 0]) == expected
    rng = np.random.default_rng(17)
    for _ in range(5):
        ticks = rng.choice(np.arange(500)*.5, size=300)
        angle = rng.choice([-180, 174, -174, 179.99, -179.5, 12, 13, 24,
                            25.01, 30, 32.5, 37.2, 40], size=len(ticks))
        compare(ticks, angle)


def products():
    rng = np.random.default_rng(111)
    for size in (1, 2, 3):
        for _ in range(30):
            arrays = []
            for j in range(size):
                shape = (19, rng.integers(1, 6))
                arrays.append((rng.integers(1, 120, shape), rng.integers(-12, 13, shape)))
            scores = []
            for keys in product(*(range(n.shape[1]) for n, _ in arrays)):
                n = sum(a[:, k] for (a, _), k in zip(arrays, keys))
                d = sum(b[:, k] for (_, b), k in zip(arrays, keys))
                scores.append(100*d/(12*n))
            for high, fun in [(False, np.min), (True, np.max)]:
                np.testing.assert_array_equal(bounds.ratios(arrays, high)[0],
                                              fun(scores, axis=0))
    p = bounds.panel([np.array([[0, 10, 4, -1], [0, 20, 1, 0], [5, 20, -1, 0],
                                [8, 10, 2, 1], [8, 10, -2, -1], [9, 20, 1, 0]])])
    assert list(p.key) == [0, 5, 9]
    assert sorted(len(q.weeks) for q in bounds.blocks(p)) == [1, 2]
    assert tuple(p.at(8)[0]) == (4, 0)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Keep assertions enabled.")
    beams()
    products()
    print("Direct sector enumeration, suppression, thresholds and ratio products passed.")
