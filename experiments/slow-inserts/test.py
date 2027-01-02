"""Small checks against the original loops, plus boundaries of the planned windows."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import detector as d
import replay as r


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
    assert r.window(np.array([43200, 43201, 363200, 363201]), 0).tolist() == [43201, 363200]
    assert r.before(np.array([0, 319999, 320000]), 640000) == 2
    assert r.near(np.array([16, 17]), np.array([0])).tolist() == [True, False]
    assert r.pcm(bytes.fromhex("000080 ffffff 000000 ffff7f")).ravel().tolist() == [
        -1.0, -1/8388608, 0, 8388607/8388608]
    print("Filter, energy, peak selection, endpoint rules and signed PCM OK")


if __name__ == "__main__":
    run()
