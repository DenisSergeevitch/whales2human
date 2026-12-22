import csv
import itertools
import sys
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
from statistics import median

import numpy as np
from scipy.io import loadmat


def measure(pitch, t):
    def positive(j):
        return sum(pitch[j - 9 : j + 1]) * 4 > sum(pitch[j - 39 : j + 1])

    def excursion(a, b):
        slope = (pitch[b] - pitch[a]) / (b - a)
        residual = [pitch[j] - slope * (j - a) for j in range(a, b + 1)]
        return max(residual) - min(residual)

    crossings = [
        j for j in range(t - 400, t + 201) if positive(j) and not positive(j - 1)
    ]
    prior = [j for j in crossings if j <= t][-4:]
    future = [j for j in crossings if j > t]
    scale = median(excursion(a, b) for a, b in itertools.pairwise(prior))
    if len(future) < 2 or not 30 <= future[1] - future[0] <= 100:
        return scale, np.nan
    return scale, excursion(*future[:2])


def check(root, output):
    with (root / "S01/sperm-whale-dialogues.csv").open() as stream:
        calls = dict(enumerate(csv.DictReader(stream), 2))
    errors = defaultdict(list)
    n = 0
    last = None
    for line in output.read_text().splitlines():
        if not line.startswith("pair "):
            continue
        _, tag, row, t, u, _, *values = line.split()
        r = calls[int(row)]
        assert r["REC"][:6] == tag and int(Decimal(r["TsTo"]) * 10) + 10 == int(t)
        for j, candidate in calls.items():
            if (
                candidate["REC"][2:5] == tag[2:5]
                and candidate["REC"][:6] != tag
                and candidate["nClicks"] == r["nClicks"]
                and all(
                    abs(Decimal(candidate[f"ICI{k}"]) - Decimal(r[f"ICI{k}"]))
                    <= Decimal(".002")
                    for k in range(1, int(r["nClicks"]))
                )
            ):
                print("other view", row, j, candidate["Whale"])
        if tag != last:
            path = next((root / "S06").glob("sw??_" + tag[2:] + "prh10.mat"))
            pitch = np.rad2deg(
                loadmat(path, variable_names=["pitch"])["pitch"].flatten()
            ).tolist()
            last = tag
        prior, actual = measure(pitch, int(t))
        other, control = measure(pitch, int(u))
        base = prior * control / other
        gain = abs(actual - base) - abs(actual - 0.8 * base)
        np.testing.assert_allclose(
            [actual, control, base, 0.8 * base, gain],
            list(map(float, values)),
            atol=0.00000051,
            rtol=0,
            equal_nan=True,
        )
        n += 1
        if np.isfinite(gain):
            errors[tag].append(
                [abs(actual - f) for f in [base, 0.8 * base, prior, 0.8 * prior]]
                + [abs(control - other), abs(control - 0.8 * other)]
            )
            print(row, round(prior, 3), round(actual, 3))
    assert n == 13 and sum(map(len, errors.values())) == 9
    print(
        "checked",
        n,
        "equal-date errors",
        np.mean([np.mean(g, axis=0) for g in errors.values()], axis=0),
    )


if __name__ == "__main__":
    check(*map(Path, sys.argv[1:]))
