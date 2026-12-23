"""Boundary checks; no raw inputs needed."""

import runpy
from pathlib import Path

import numpy as np

m = runpy.run_path(str(Path(__file__).with_name("meter.py")))
slow, early, pair, turns, scan, call = (
    m[k] for k in ("slow", "early", "pair", "turns", "scan", "Call")
)


def test():
    assert (
        slow((0.25, 0.30))
        and slow((0.55, 0.55))
        and not slow((0.25, 0.301))
        and not slow((0.26,))
    )
    assert (
        not early((0.5, 0.5, 0.375))
        and early((0.5, 0.5, 0.374))
        and not early((0.5, 0.5))
    )

    def c(i, t, r, g=(0.4, 0.4, 0.2, 0.2)):
        return call("d", i, g, "rec", str(r), t)

    prev = c(1, 0, 2, (0.4, 0.4, 0.4))
    a = c(2, 2, 1)
    b = c(3, 4, 2, (0.4, 0.4))
    f = c(4, 6, 1, (0.43, 0.43, 0.43))
    assert [(u.i, v.i) for u, v in pair([prev, f, a, b])] == [(1, 2)]
    assert not pair([prev, c(5, 7, 3, (0.5, 0.5, 0.3, 0.2))])
    only = turns([prev, a, b])
    assert len(only) == 1
    assert (only[0]["H"], only[0]["X"], only[0]["Y"]) == (0, 1, 0)
    assert not turns([prev, a, c(4, 3.44, 2)])
    assert not turns([prev, a, c(7, 4, 2), c(8, 4, 2)])
    assert not turns([prev, c(5, 31, 1), c(6, 33, 2)])
    assert not turns([prev, c(7, 1.8, 3), a, b])
    assert only == turns([prev, a, b, c(9, 10, 2)])
    power = np.ones(1000)
    power[[100, 500, 900]] = 1000
    assert scan(power, 1000, 0.1, 0.9, []) is True
    assert scan(power, 1000, 0.1, 0.9, [0.5]) is None
    power[500] = 2
    assert scan(power, 1000, 0.1, 0.9, []) is False

    five = c(10, 0, 2, (0.4, 0.4, 0.18, 0.17))
    other = c(11, 0, 1, (0.4, 0.4, 0.22, 0.16))
    assert m["strict"](five) and not m["strict"](c(12, 0, 1, (0.4, 0.4, 0.1, 0.3)))
    assert len(m["thin"]([five, five, other])) == 2
    assert np.allclose(
        m["errors"](five, (0.15, 0.42, 0.9)), [0.05, 0.01, 0.02, 0.002, 0.01]
    )
    assert m["stats"]([1, 3, 5]) == (3.0, 2.0, 4.0)
    ev = m["fine"]([prev, a, c(3, 4, 2)], 0.5)
    assert len(ev) == 1 and np.allclose(ev[0]["est"], [0.2] * 5)
    assert m["fine"]([prev, a, c(3, 4, 2, (0.4, 0.4, 0.2))], 0.5) == []
    moved, alt, draws = m["rotate"](
        [("x",), ("x",), ("y",)], [1, 5, 8], [0, 0, 0], [1, 5, 8], ["d"] * 3
    )
    assert (
        moved == 2
        and np.allclose(alt, [4, 4, 0])
        and len(draws) == 1999
        and np.isclose(max(draws), 8 / 3)
    )
    assert (
        m["sense"](np.full(60000, 0.01), 60000, [(0.1, 0.3, 0.6, 0.8)], 0, 2, 3)
        is False
    )
    print("Boundary tests passed")


if __name__ == "__main__":
    test()
