"""Recount the two neighboring stays proposed in review of #3796."""
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.io import loadmat

here = Path(__file__).resolve().parent
axis = runpy.run_path(str(here / "axis.py"))
frame = runpy.run_path(str(here.parent / "nose-axis/frame.py"))


def splits(a, b, combine):
    """Combine the first j marks from a with all remaining marks from b."""
    empty = np.zeros((len(a), 1))
    first = np.column_stack((empty, combine.accumulate(a, axis=1)))
    last = np.column_stack((combine.accumulate(b[:, ::-1], axis=1)[:, ::-1], empty))
    return combine(first, last)


def run(root):
    tag = "sw15_090a"
    sample, positive = axis["M"]["selected"](root)
    ticks = np.array([round(a[0]/100) for a, _ in sample.marks if a[1] in positive])
    order = np.argsort(ticks, kind="stable")
    stays = frame["read"](tag)
    left = max(i for i, (_, end, _) in enumerate(stays) if end*10 <= ticks.min())
    pre, post = stays[left:left+2]
    assert pre[1]*10 <= ticks.min()-10 and ticks.max()+10 < post[0]*10
    print("gap endpoints in seconds", pre[1], post[0])
    data = loadmat(root / (tag + "prh10.mat"))
    views = [frame["put_right"](data, tag, [(0, 1e9, stay[2])]) for stay in (pre, post)]
    print("shift_s sign mode best_max_m max_inside")
    for shift in (0, -10, 10):
        r, target, _, _, _ = axis["load"](root, shift)
        for sign in (-1, 1):
            k = ticks + shift
            a, b = [axis["errors"](r, target, x["head"].ravel()[k],
                                    x["pitch"].ravel()[k], sign)[:, order] for x in views]
            worst = splits(a, b, np.maximum)
            count = splits(a <= 1.605, b <= 1.605, np.add)
            for name, col in (("before", -1), ("after", 0), ("strict_change", slice(1,-1)), ("optional_change", slice(None))):
                print(shift//10, sign, name, "%.6f" % worst[:, col].min(),
                      int(count[:, col].max()))


if __name__ == "__main__":
    run(Path(sys.argv[1]))
