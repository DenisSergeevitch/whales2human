import runpy
from pathlib import Path

import numpy as np

api = runpy.run_path(str(Path(__file__).with_name("stress.py")))
d = api["d"]
Call = d["Call"]
clip = [
    Call("abc", i, x * 100000, i % 2, (100000, 110000), 210000)
    for i, x in enumerate([1, 3, 6, 9, 19, 23, 40, 49])
]
for local in (True, False):
    for seed in range(12):
        alt = api["shuffle"]([clip], np.random.default_rng(seed), local)[0]
        for w in (0, 1):
            x = [e for e in clip if e.who == w]
            y = sorted((e for e in alt if e.who == w), key=lambda e: e.i)
            assert x[0] == y[0] and x[-1] == y[-1]
            assert [(e.i, e.g) for e in x] == [(e.i, e.g) for e in y]
            assert sorted(np.diff([e.t for e in x])) == sorted(
                np.diff([e.t for e in y])
            )
            if local:
                assert sum(a.t != b.t for a, b in zip(x, y, strict=True)) <= 1
f = d["forecast"](d["eligible"](d["build"]([clip])), d["eligible"](d["build"]([clip])))
assert f
for z in f:
    tight, always = api["alternatives"](z)
    for mat in (tight, always):
        for axis in (0, 1):
            np.testing.assert_allclose(
                mat.sum(axis), z.t[0].sum(axis), atol=1e-10, rtol=0
            )
    assert z.r.same and np.allclose(always, z.t[3])
assert api["cue"](f, 9)[:2] == (0, 1.0)
assert (
    api["ipi"](
        {
            "nClicks": "5",
            "IPI1": "65535",
            "IPI2": "0",
            "IPI3": "2.1",
            "IPI4": "3.4",
            "IPI5": "3.5",
        }
    )
    == 3.4
)
print(
    "OK: original intervals and anchors, matched bonus, equal margins, fixed cue and IPI sentinel"
)
