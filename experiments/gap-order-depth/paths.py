"""Rebuild all four T-4599 tests from one pressure series per tag and scenario."""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check
import score
from sensitivity import WORLDS, from_rows

RUNS = [(0, False), (-2, False), (2, False), (0, True)]


def pulse(tags, rows, outcomes, wide):
    # Offset a five-sample median exactly. Taper before and after the plateau.
    copied = {
        k: (on, off, p.astype(float, copy=True)) for k, (on, off, p) in tags.items()
    }
    offsets = np.arange(-100, 95)
    knots = [-81, -25, 19, 75] if wide else [-101, -5, -1, 95]
    shape = np.interp(offsets, knots, [0, 1, 1, 0])
    largest = 0
    last = {}
    for (day, j, t, x, _, _, _), y in zip(rows, outcomes, strict=True):
        name, letters = list(score.DAYS.items())[day]
        tag = name + letters[j]
        end = (t + 40) * 100 - j * score.PAIRS[name][letters]
        if tag == "sw15_091a" and end > 644323:
            end -= 1123
        k = (end + 9) // 10
        assert k - 100 >= last.get(tag, 0)
        last[tag] = k + 95
        p = copied[tag][2]
        old = np.median(p[k - 5 : k])
        a = x[40]  # A's final history bin, depth at 30 s
        displacement = a + (1 if old >= a else -1) * (x[0] - y) - old
        largest = max(largest, abs(displacement))
        idx = k + offsets[offsets < len(p) - k]
        p[idx] += displacement * shape[: len(idx)]
    return copied, largest


def trace_gain(shift, nominal, old, updated):
    """Account for each term in the gain from the wide-plateau intervention."""
    signs = {r[:3]: r[5] for r in nominal}
    keys, s, groups, _, centres, y, _ = from_rows(old, shift)
    _, _, _, _, changed, target, _ = updated
    u = np.array([signs.get(k, 0) for k in keys])
    day, side, _ = map(np.array, zip(*keys))
    w = check.weights_for(day, side)
    f, residual = centres["original"]
    new_f, new_residual = changed["original"]
    assert np.all(abs(s) == 1) and np.all(abs(u) <= 1)
    parts = [
        w @ (s * residual - 0.25),
        0.5,
        -0.5 * w[u == 0].sum(),
        -w[u * s < 0].sum(),
        w @ (s * (target - y - 0.5 * u)),
        -w @ (s * (new_f - f)),
    ]
    print("gain terms", shift, np.array(parts))
    # Order: observed then altered pressure, each with shifted then restored signs.
    restored = np.where(u == 0, s, u)
    gains = np.array(
        [
            e**2 - (e - sign / 2) ** 2
            for e in (residual, new_residual)
            for sign in (s, restored)
        ]
    )
    np.testing.assert_allclose(
        (gains @ w)[[0, 2]], [parts[0], sum(parts)], atol=1e-10, rtol=0
    )
    for drop in range(5):  # group labels start at one
        print("omit", drop, np.average(gains, axis=1, weights=w * (groups != drop)))


def run(data, tags, originals, outcomes, wide=False):
    altered, largest = pulse(tags, originals[0], outcomes, wide)
    tests, changed, gains = [], [], []
    for (shift, strict), old in zip(RUNS, originals):
        rows = list(score.cases(data, altered, shift, strict, verbose=False))
        assert [r[:3] + (r[5],) for r in rows] == [r[:3] + (r[5],) for r in old]
        updated = from_rows(rows, shift, strict)
        if wide and shift:
            trace_gain(shift, originals[0], old, updated)
        *_, y, decide = updated
        if not shift and not strict:
            np.testing.assert_allclose(y, outcomes, rtol=0, atol=1e-10)
        before, after = [np.array([r[3] for r in v]) for v in (old, rows)]
        changed.append(int((np.abs(after - before).max(1) > 1e-10).sum()))
        if largest < 1e-10:
            np.testing.assert_allclose(y, [r[-1] for r in old], rtol=0, atol=1e-10)
            assert not changed[-1]
        if not shift and not strict:
            nominal = after
        flags, (_, cross, _) = decide(y)
        assert all(abs(r[5]) == 1 for r in rows)
        gains.append(cross - 0.25)
        tests.extend(flags[:8] if not shift and not strict else flags[-1:])
    return tests, changed, largest, gains, nominal


def main(path, folder):
    data, tags = score.read(Path(path)), score.records(folder)
    originals = [list(score.cases(data, tags, *args, verbose=False)) for args in RUNS]
    keys, s, group, d, centres, _, _ = from_rows(originals[0])
    present = set(keys)
    reused = [
        sum((i, j ^ swap, t + 40) in present for i, j, t in keys) for swap in (0, 1)
    ]
    print("endpoints reused as B and A", reused)
    centre, residual = centres["original"]
    for b in (0, 0.5):
        targets = np.minimum(d, centre + WORLDS[:, group - 1] * residual + b * s)
        results = [run(data, tags, originals, y) for y in targets]
        passed, changed, shifts = map(np.array, zip(*(r[:3] for r in results)))
        assert passed.shape == (16, 11)
        if not b:
            assert shifts[-1] < 1e-10
        print(b, "cumulative", np.logical_and.accumulate(passed, axis=1).sum(0))
        print("failures", (~passed).sum(0), "unreflected", passed[-1].astype(int))
        print(
            "changed histories", changed.min(0), changed.max(0), "max m", shifts.max()
        )

    # Last scenario has the unreflected outcomes with the +/−0.5 m addition.
    primary = results[-1]
    wide = run(data, tags, originals, targets[-1], wide=True)
    np.testing.assert_array_equal(primary[4], wide[4])
    for label, result in [("taper", primary), ("wide", wide)]:
        assert result[2] <= 0.5 + 1e-10
        print(label, "gains", np.array(result[3]), "all pass", all(result[0]))


if __name__ == "__main__":
    main(*sys.argv[1:])
