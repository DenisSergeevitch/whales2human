"""Check detector kernels, history windows, time bands, matching and taper."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import detector as d
import run as r


def reference(fn):
    return getattr(fn, "py_func", fn)


def run():
    rng = np.random.default_rng(3921)
    x = rng.normal(0, 0.002, (4, 32000)).astype("f4")
    x[:, [100, 200, 5000, 16000, 31500]] += 0.1
    lander = d.lander
    y = np.stack([reference(lander._band)(c, lander.SOS) for c in x])
    np.testing.assert_allclose(y, [d.band(c, lander.SOS) for c in x], atol=1e-10)
    e = reference(lander._energy)(y, 8)
    np.testing.assert_allclose(e, d.energy(y, 8), rtol=1e-6)
    nf = np.median(e.reshape(2, -1)[:, ::8], axis=1)
    np.testing.assert_array_equal(reference(lander._pick)(e, nf, 15., 128), d.pick(e, nf, 15., 128))
    a = np.array([1., 2., 15., 3., 2., 1.])
    assert d.history(a, "last").tolist() == [1, 1, 2, 15, 3, 2]
    assert d.history(a, "three").tolist() == [1, 2, 15, 2, 3, 3]
    axis = np.array([[1., 0, 0]])
    assert d.matched((np.array([128]), axis), (np.array([144]), axis))[0]
    assert not d.matched((np.array([128]), axis), (np.array([145]), axis))[0]
    assert not d.matched((np.array([128]), axis), (np.array([128]), -axis))[0]
    t = np.arange(120*16000)
    for _, lo, hi in r.BANDS:
        # Compare all endpoints and gaps against explicit intervals.
        for phase in range(6):
            expected = np.zeros(t.shape, bool)
            for i in range(3+((phase-3) % 6), 117, 6):
                expected[16000*i+lo:16000*i+hi] = True
            np.testing.assert_array_equal(r.index(t, phase, lo, hi), expected)
    x = np.zeros((1, 126*16000), "f4")
    z = r.mixture(x, x+1, 1, 3)[0]
    assert np.count_nonzero(z) == 19*6398
    assert np.all(z[116800:123200] == z[116800:123200][::-1])
    print("Original kernels, history, bands, matching and 19 tapered cuts OK")


if __name__ == "__main__":
    run()
