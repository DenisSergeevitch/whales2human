"""Transfer boundaries and examples independent of archive outcomes."""

import runpy
from pathlib import Path

import numpy as np

M = runpy.run_path(str(Path(__file__).with_name("transfer.py")))
Call = M["Call"]


def test():
    rows = [
        Call("2000-01-01", i, (0.4, 0.4, 0.17, d))
        for i, d in enumerate([0.16, 0.16199, 0.162, 0.19], 2)
    ]
    rows.extend(
        [
            Call("2000-01-02", 6, (0.4, 0.4, 0.17, 0.16)),
            Call("2000-01-02", 7, (0.4, 0.4, 0.3, 0.16)),
        ]
    )
    assert [x.i for x in M["panel"](rows)] == [2, 4, 5, 6]
    assert len(M["panel"](rows, False)) == 5
    model = M["fit"]([rows[0]])
    np.testing.assert_allclose(
        M["predict"](model, 0.1, 0.06), [0.04, 0.08, 0.16, 0.06, 0.0225]
    )
    assert M["day"]("1992", "1992") is None and M["day"]("1986-06-03", "1987") is None
    assert M["day"]("2000-02-29", "2000") == "2000-02-29"
    assert M["day"]("1999-02-29", "1999") is None
    n = np.array(
        [
            [0.0, 2.0, 2.0, 2.0, 6.0],
            [1.0, 3.0, 3.0, 3.0, 7.0],
            [4.0, 6.0, 6.0, 6.0, 10.0],
        ]
    )
    out = M["summary"](["2000-01-01", "2000-01-01", "2001-02-01"], n)
    np.testing.assert_allclose(out["scores"], [2.25, 4.25, 4.25, 4.25, 8.25])
    np.testing.assert_allclose(out["ci"], [[2, 2, 2, 6], [2, 2, 2, 6]])
    assert not out["enough"] and not out["superior"] and not out["endpoint"]
    assert np.allclose(out["omit_min"], [2, 2, 2, 6])
    assert np.allclose(out["drop_big"], n[2])
    print("Transfer boundary checks passed")


if __name__ == "__main__":
    test()
