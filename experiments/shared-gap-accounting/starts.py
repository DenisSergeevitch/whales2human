"""Post hoc T-3149 target check. Retain the original rows and all predictors."""
from dataclasses import replace
from pathlib import Path
import runpy
import sys
from types import SimpleNamespace

import numpy as np

score = SimpleNamespace(**runpy.run_path(str(Path(__file__).with_name("score.py"))))
check = SimpleNamespace(**runpy.run_path(str(Path(__file__).with_name("check.py"))))


def main(path):
    rows, _ = score.records(score.old.load_paired_tags(path))
    d, x, y, keep = map(np.array, zip(*check.rebuild(check.load(path), starts=True)))
    np.testing.assert_array_equal(d, [r.direction[:8] for r in rows])
    np.testing.assert_array_equal(keep, [r.unchanged() for r in rows])
    np.testing.assert_allclose(y, [r.started for r in rows], atol=1e-10, rtol=0)
    assert (len(rows), keep.sum()) == (8235, 7649)
    for label, mask in (("all", np.ones(len(rows), bool)), ("unchanged pauses", keep)):
        selected = [r for r, use in zip(rows, mask) if use]
        print(label, "with carried time", sum(r.target - r.started > score.EPS for r in selected),
              "with new gaps", sum(r.started > 0 for r in selected))
        new = [replace(r, target=r.started) for r in selected]
        gain, _ = score.compare("new gaps, " + label, new, stress=True)
        verified = check.contributions(d[mask], x[mask], y[mask]).sum()
        np.testing.assert_allclose(gain, verified, atol=1e-9, rtol=0)
        print(f"Independent prior gain {verified:+.6f}%")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
