"""Second route: track series, direct least squares and brute force group signs."""
import csv
from pathlib import Path
from itertools import product
from collections import defaultdict
import numpy as np

folder = Path(__file__).resolve().parents[1] / "adeon"
series = defaultdict(lambda: defaultdict(dict))
length = {}
with (folder / "corrected/vertical-minutes.csv").open() as f:
    for file, day, duration, whale, t, depth, _ in list(csv.reader(f))[1:]:
        length[file] = int(duration)
        series[file][whale][int(t)] = float(depth)
with (folder / "heading-pairs.csv").open() as f:
    valid = {(file, frozenset([a, b])) for file, a, b, _ in list(csv.reader(f))[1:]}
table = []
for file, tracks in series.items():
    for whale, track in tracks.items():
        for m in track:
            if m+1 >= length[file] or m-1 not in track:
                continue
            first = {w for w, z in tracks.items() if min(z) == m}
            if first and not any((file, frozenset([whale, w])) in valid for w in first):
                continue
            # Previous and current levels span the same columns as current and change.
            company = sum(m-1 in z for z in tracks.values())
            table.append([1, track[m-1], track[m], company, int(bool(first)),
                          track.get(m+1, np.nan)-track[m]])
Y = np.asarray(table)[:, -1]
X = np.asarray(table)[:, :-1]
missing = np.isnan(Y)
print(len(Y), missing.sum())
def coefficient(values):
    return np.linalg.lstsq(X, values, rcond=None)[0][-1]
origin = np.nan_to_num(Y)
value = coefficient(origin)
# Directly raise one missing response by one metre at a time and refit.
inc = []
for j in np.flatnonzero(missing):
    v = origin.copy()
    v[j] = 1
    inc.append(coefficient(v)-value)
assert np.array_equal(np.sign(inc), 2*X[missing, -1]-1)
for d in [10, 20, 30, 60, 90]:
    corners = []
    for a, b in product([-d, d], repeat=2):
        fill = np.where(X[:, -1] == 1, a, b)
        corners.append(coefficient(np.where(missing, fill, Y)))
    lo, hi = min(corners), max(corners)
    np.testing.assert_allclose([lo, hi], value + np.array([-d, d])*sum(map(abs, inc)), atol=1e-8)
    print(d, f"{lo:.5f}", f"{hi:.5f}")
print("caps", *(f"{abs(x-value)/sum(map(abs, inc)):.5f}" for x in (10, -10)))
