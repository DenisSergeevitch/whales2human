"""Run from the checkout with python -I score.py INPUTS. See method.md."""

import sys
from pathlib import Path

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clocks import clock_test
from movement import evaluate

import records as rec


def main(root):
    rec.verify(root)
    data, marks = rec.calls(root)
    windows, blocks = {}, {}
    for k, t in rec.regular(root):
        windows[k] = rec.windows(k, t, marks[k], 8)
        blocks[k] = rec.windows(k, t, marks[k], 48)
    clock_test(data, windows)

    def inputs():
        for k, train in blocks.items():
            m = loadmat(root / "S06" / (rec.full(k) + "prh10.mat"), variable_names=["fs", "A", "M"])
            a, b = m["A"].astype(float), m["M"].astype(float)
            if m["fs"].item() != 10 or a.ndim != 2 or a.shape[1] != 3 or a.shape != b.shape:
                raise ValueError(f"{k} schema")
            yield (
                k,
                train,
                (
                    a,
                    np.linalg.norm(a, axis=1, keepdims=True),
                    np.linalg.norm(b, axis=1, keepdims=True),
                ),
            )

    evaluate(data, inputs())


if __name__ == "__main__":
    main(Path(sys.argv[1]))
