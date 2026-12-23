import csv
from decimal import Decimal
from functools import cache
from math import atan2, cos, degrees, isclose, remainder, sin
from pathlib import Path
from statistics import mean
import sys

from scipy.io import loadmat

root = Path(sys.argv[1])
with (root / "S01/sperm-whale-dialogues.csv").open() as stream:
    calls = dict(enumerate(csv.DictReader(stream), 2))


@cache
def trace(tag):
    path, = (root / "S06").glob(f"*_{tag}prh10.mat")
    return loadmat(path, variable_names=["pitch", "head"], squeeze_me=True)


def yaw(row, lag):
    record = calls[row]
    gaps = [Decimal(record[f"ICI{i}"]) for i in range(1, 5)]
    end = int(10 * (Decimal(record["TsTo"]) + sum(gaps))) + lag
    data = trace(record["REC"][2:6])

    def bearing(t):
        samples = range(t-9, t+1)
        return degrees(atan2(*(sum(cos(data["pitch"][i]) * trig(data["head"][i])
                                   for i in samples) for trig in (sin, cos))))

    return remainder(bearing(end) - bearing(end-50), 360)


groups = {}
seen = set()
for line in Path(sys.argv[2]).read_text().splitlines():
    if not line.startswith("201"):
        continue
    day, a, b, state, *values = line.split()
    a, b = int(a), int(b)
    assert not seen.intersection((a, b))
    seen.update((a, b))
    stretch, prior_a, prior_b, observed, history, cue, _, _, base_err, cue_err = map(float, values)
    gaps = [float(calls[b][f"ICI{i}"]) for i in range(1, 5)]
    ratio = 2 * sum(gaps[1:3]) / sum(gaps) - 1
    update = history + ratio * max(-20, min(20, yaw(a, -20)))
    outcome = yaw(b, 50)
    expected = [ratio, yaw(a, -20), yaw(b, 0), outcome, update,
                abs(remainder(outcome-history, 360)), abs(remainder(outcome-update, 360))]
    actual = [stretch, prior_a, prior_b, observed, cue, base_err, cue_err]
    assert all(isclose(x, y, abs_tol=1e-6) for x, y in zip(expected, actual)), (a, b)
    groups.setdefault(day, []).append(expected[-2]-expected[-1])
assert sorted(map(len, groups.values())) == [1, 13, 25]
print(len(seen)//2, "verified, mean saving", round(mean(map(mean, groups.values())), 6))
