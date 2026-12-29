"""Post-run invariance and analytic checks for the plane solver."""
import runpy
from pathlib import Path
import numpy as np

api = runpy.run_path(str(Path(__file__).with_name("check.py")))
plane, verify = api["plane"], api["verify"]


def check(p, q, b):
    state, w = plane(p, q, b)
    if state == "yes":
        verify(p, q, b, w)
    return state


def main():
    eye = np.eye(3)
    assert check(eye, eye, [0, 0, 0]) == "unknown"
    # Known tilted plane and unequal error. Break it via a length contradiction.
    n = np.array([3., 4., 0.]) / 5
    p = eye * 20
    q = p - 2 * (p @ n - 500)[:, None] * n
    b = np.array([1., 3., 2.])
    assert check(p, q + .25 * b[:, None] * eye, b) == "yes"
    q[2] += [40, 0, 0]
    assert check(p, q, b) == "no"
    count = 0
    # Change coordinates and exchange P with Q. The anchor may also change.
    r, _ = np.linalg.qr(np.random.default_rng(4504).normal(size=(3, 3)))
    for case, kind, a, z, b, _ in api["panels"]():
        if case != "primary":
            continue
        for p, q in zip(a, z):
            observed = check(p, q, b)
            shifted = check(q[::-1] @ r + [81, -83, 11],
                            p[::-1] @ r + [81, -83, 11], b[::-1])
            if observed != shifted:
                raise AssertionError((kind, observed, shifted))
            count += 1
    print("known checks 3, primary invariance checks", count)


if __name__ == "__main__":
    main()
