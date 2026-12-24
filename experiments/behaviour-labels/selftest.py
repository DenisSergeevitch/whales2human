"""Made-up records for released() in build.py. No data needed: python3 selftest.py"""
import numpy as np
import build

FLOAT, SWIM, DEEP = (0, .6, .8), (.8, 0, .6), (.8, -.6, 0)      # three postures, 51 to 111 degrees apart


def record(*parts):
    """Parts of (seconds, depth at the end, posture) to depth and gravity of every second, from the surface."""
    P, A = [0.], []
    for n, z, g in parts:
        P += list(np.linspace(P[-1], z, n + 1)[1:])
        A += [g] * n
    return {"p": np.array(P[1:]), "A": np.array(A, float)}


def check(name, want, *parts):
    build.TAGS["made-up"] = {"floating_by_s": str(sum(n for n, *_ in parts) - 300)}
    got = build.released(record(*parts), "made-up")
    print(f"{name}: off the whale at {got} s, wanted {want[0]} to {want[1]}")
    assert want[0] <= got <= want[1], name


LAST = (1000, 0, FLOAT)                         # the tag floats
# The tag comes off at second 1300, 80 m deep, and rises at 0.27 m/s. The whale swam up to there at 1.2 m/s in one steady posture.
check("whale swims up steadily", (1240, 1300), (1000, 440, DEEP), (300, 80, SWIM), (300, 0, FLOAT), LAST)
# The same, but the whale was on its way down.
check("whale swims down steadily", (1240, 1300), (1000, 0, DEEP), (300, 360, SWIM), (1333, 0, FLOAT), LAST)
# The loose tag, off at second 1000, rises in another posture than it floats in: the second step has to cross the whole rise.
check("tag rises in another posture", (940, 1000), (1000, 80, DEEP), (300, 0, SWIM), LAST)
