"""Synthetic pace-window check for #3198. No recording or event list required."""
import argparse
from hashlib import sha256
from math import isclose, log
from pathlib import Path
from runpy import run_path
from statistics import median

PIN = "b8b68e446d4afed438b606af8eac06d5c7a563c3fbd44ad981c533100636eaec"
ZERO = (0., 0, 0., 0)
EXAMPLES = {
    "value": [(1400, 1880, 5), (1880, 2100, 6)],
    "before": [(1400, 1550, 5), (1550, 2100, 6)],
    "count": [(1660, 1790, 15), (1825, 1970, 15)],
}


def same(a, b):
    return all(isclose(u, v, rel_tol=0, abs_tol=1e-10) for u, v in zip(a, b, strict=True))


def marks(trains):
    return [t / 10 for segment in trains for t in range(*segment)]


def by_hand(times):
    """At a=180 only. The gaps within each populated window are all regular."""
    windows = [[t for t in times if lo <= t < lo + 15] for lo in (149, 165, 182)]
    pace = []
    for group in windows:
        gaps = [v-u for u, v in zip(group, group[1:])]
        if gaps:
            assert .3 < min(gaps) and max(gaps) < 2 and max(gaps) < 1.25 * min(gaps)
        pace.append(median(gaps) if len(gaps) >= 8 else None)
    old, pre, post = pace
    if pre is None:
        return ZERO
    assert windows[1][0] - 165 < 4 and 180 - windows[1][-1] <= 2 * pre
    now = log(post / pre) if post else 0.
    before = log(pre / old) if old else 0.
    assert abs(now) <= .3 and abs(before) <= .3
    return now, int(bool(post)), before, int(bool(old))


def example(name, trains):
    times = marks(trains)
    original = by_hand(times)
    shifted = by_hand([t+3 for t in times])
    delta = tuple(v-u for u, v in zip(original, shifted))
    # The latest possible off is 60 + 3 + 8 + 30. The earliest look is 180 - 31.
    assert 180 - 31 > 60 + 3 + 8 + 30
    assert not same(delta, ZERO)
    print(name, "full delta", *(round(v, 9) for v in delta), "shortcut", *ZERO)
    return delta


def compare(namespace, name, trains, expected, size):
    """Only the pinned Recording methods, using a single synthetic row and track."""
    import numpy as np

    times = np.r_[np.arange(45.25, 109, .5), marks(trains)]
    z = {"t/toy": times, "b/toy": np.full(len(times), 90.), "h/toy": np.zeros(len(times)),
         "w/toy": np.full(len(times), -1), "l/toy": np.full(len(times), 16.)}
    row = dict(out="", seconds=540, first=250, last=251, bearing=0., height=0.)
    r = namespace["Recording"]("synthetic", "toy", z, [row])
    assert r.sealed
    changed, spans = r.planted(350., "pace", 1., size, np.random.default_rng((1000, 0)))
    assert spans.shape == (1, 2) and spans[0, 1] <= 101
    extended = spans.copy()
    extended[:, 1] = r.end
    errors, affected = np.zeros(4, int), 0
    for a in range(540):
        move = (a - 250.) % 540

        def difference(mask):
            new = r.steady(move, 0, changed, mask)
            old = r.steady(move, 0, None, mask)
            return (new-old).sum(0)[[3, 4, 5, 6]]

        full, fast, fixed = map(difference, (None, spans, extended))
        mismatch = abs(full-fast) > 1e-10
        errors += mismatch
        affected += int(mismatch.any())
        if not same(full, fixed):
            raise ValueError(("Failed repair", name, a))
        if a == 180:
            assert same(fast, ZERO) and same(full, expected if size else ZERO)
    # With only two synthetic moves the ten control draws for k=0 all point to 180 s.
    _, more = namespace["plant"]((r, np.array([350., 470.]), "pace", 1., size, False, 1000))
    assert more[0].shape[0] == 10 and np.all(more[0][:, 0, 3:7] == 0)
    print(name, size, "mismatched starts", affected, "per column", *errors, "extended span 0")
    assert bool(errors.any()) == bool(size)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, nargs="?", help="optional reviewed answer.py at 29649611f9")
    source = parser.parse_args().source
    print("Columns: post sum, post count, earlier sum, earlier count")
    expected = {name: example(name, trains) for name, trains in EXAMPLES.items()}
    if source is not None:
        if sha256(source.read_bytes()).hexdigest() != PIN:
            raise ValueError("Use the exact answer.py from the plan")
        namespace = run_path(str(source))
        for name, trains in EXAMPLES.items():
            for size in (0., .10):
                compare(namespace, name, trains, expected[name], size)


if __name__ == "__main__":
    main()
