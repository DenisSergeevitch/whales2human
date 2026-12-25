"""Independent array and integer arithmetic check on the T-174 digitization."""
import sys
from pathlib import Path

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gulf_ascent import gulf


def main(path):
    tags = gulf(path)
    axis = sorted(set.intersection(*(set(z.source) for z in tags)))
    assert np.all(np.diff(axis) == 1)
    ix = [np.searchsorted(z.source, axis) for z in tags]
    depths = np.stack([z.depth[i] for z, i in zip(tags, ix)])
    flags = np.stack([z.buzz[i] for z, i in zip(tags, ix)])
    windows = sliding_window_view(depths, 9, axis=1)
    usable = np.isfinite(windows[:, :, :6]).all(axis=(0, 2))
    rows = []
    for k, panel in enumerate(windows):
        others = [i for i in range(3) if i != k]
        ok = (usable & (panel[:, 5] >= 100) & np.isfinite(panel).all(axis=1)
              & ((windows[others, :, 5]-panel[:, 5]) >= 20).all(axis=0))
        for i in np.where(ok)[0]:
            delta = np.diff(panel[i]).astype(int)
            before, after = np.ptp(delta[1:5]), np.ptp(delta[5:])
            marks = flags[others, i+1:i+4].sum(axis=1)
            rows.append((k, i, int(marks.sum()), np.count_nonzero(marks),
                         abs(5*before-5*after), abs(4*before-5*after)))
    data = np.array(rows)
    assert len(set(data[:, 1])) == len(rows)
    double = data[:, 3] == 2
    print("full", len(rows), "errors x5", data[:, 4].sum(),
          np.where(double, data[:, 5], data[:, 4]).sum(), data[:, 5].sum())
    for k in range(3):
        sel = data[double & (data[:, 0] == k)]
        print(tags[k].tag, len(sel), "double errors x5", sel[:, 4:].sum(axis=0))
    print("loss/win extremes")
    cases = data[double]
    gain = cases[:, 4]-cases[:, 5]
    for k, i, _, _, x, y in cases[[gain.argmin(), gain.argmax()]]:
        print(axis[i+5], tags[k].tag, x/5, y/5)
    for total in [2, 3]:
        for count in [1, 2]:
            part = data[(data[:, 2] == total) & (data[:, 3] == count)]
            print("total and tracks", total, count, len(part), "errors x5", part[:, 4:].sum(axis=0))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
