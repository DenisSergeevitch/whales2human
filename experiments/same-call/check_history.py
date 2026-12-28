"""Verify both repaired history columns from direct slices at every T-1079 cutoff."""
import sys
from pathlib import Path

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
from same_call import gather  # noqa: E402


def check(root):
    original = gather(root)
    repaired = gather(root, cut_past=True)
    assert original.keys() == repaired.keys()
    checked = changed = 0
    worst = 0.
    for date, d in repaired.items():
        tag, rows, table = d["tag"], d["row"], d["table"]
        assert original[date]["tag"] == tag
        np.testing.assert_array_equal(original[date]["row"], rows)
        path, = (root / "S06").glob(f"sw??_{tag[2:]}prh*.mat")
        m = loadmat(path, squeeze_me=True, variable_names=["A", "fs"])
        a, fs = np.asarray(m["A"], float), float(m["fs"])
        for name, times in (("after", table["end"][rows]), ("before", table["start"][rows] - 5)):
            ref, cut = (sample[date][name][1] for sample in (original, repaired))
            identical = np.ones(cut.shape[1], dtype=bool)
            identical[[3, 7]] = False
            np.testing.assert_array_equal(ref[:, identical], cut[:, identical])
            for u, past, old in zip(times, cut, ref):
                j = int(np.floor(u * fs))
                left, right = {10.: (10, 10), 12.5: (13, 12)}[fs]
                for seconds, column in ((3, 3), (5, 7)):
                    start = int(np.floor((u - seconds) * fs))
                    assert start >= left
                    energy = []
                    for k in range(start, j):
                        mean = a[k - left:min(k + right + 1, j)].mean(axis=0)
                        energy.append(np.sum((a[k] - mean) ** 2))
                    expected = np.log10(max(np.mean(energy), 1e-12)) / 2
                    worst = max(worst, abs(expected - past[column]))
                    checked += 1
                    changed += int(abs(old[column] - past[column]) > 1e-8)
    print(f"{len(repaired)} dates, {checked} values checked, {changed} changed by >1e-8, max absolute error {worst:.2g}")
    assert worst < 1e-8


if __name__ == "__main__":
    check(Path(sys.argv[1]))
