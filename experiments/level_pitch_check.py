"""Recompute T-618 scores at reported S01 locators without the primary model."""
from bisect import bisect_left
from collections import defaultdict
import csv
from decimal import Decimal
from hashlib import sha256
from math import degrees, isclose
from pathlib import Path
from statistics import mean, median
import sys

from scipy.io import loadmat


def check(root, report):
    hashes = {file: digest for digest, file in (s.split() for s in
              Path(__file__).with_name("pair-range.sha256").read_text().splitlines())}

    def path(name):
        file = root/name
        assert sha256(file.read_bytes()).hexdigest() == hashes[name]
        return file

    times = defaultdict(list)
    records = {}
    with path("S01/sperm-whale-dialogues.csv").open(newline="") as stream:
        for i, r in enumerate(csv.DictReader(stream), 2):
            tag = r["REC"][2:6]
            t = Decimal(r["TsTo"])
            times[tag].append(t)
            records[i] = (tag, t, r["Whale"], Decimal(r["ICI1"]), Decimal(r["ICI2"]))
    for ticks in times.values():
        ticks.sort()
    traces = {}

    def state(row, shift):
        tag, t, _, _, _ = records[row]
        if tag not in traces:
            year = "14" if tag.startswith("119") else "15"
            traces[tag] = loadmat(path(f"S06/sw{year}_{tag}prh10.mat"),
                                  squeeze_me=True, variable_names=["p", "pitch"])
        end = t+shift
        k = int(10*end)

        def sample(field, delta):
            return float(median(traces[tag][field][k+delta-9:k+delta+1]))

        z0, z1, z2 = [max(0, sample("p", j)) for j in (0, -50, -100)]
        tilt = degrees(sample("pitch", 0))
        count = bisect_left(times[tag], end)-bisect_left(times[tag], end-10)
        features = [z0/5, (z0-z1)/1.5, (z1-z2)/1.5, tilt/10, count/3]
        return features, z0, abs(tilt), abs(degrees(sample("pitch", 40)))

    def predict(a, b):
        prior = []
        for lag in [0, *range(10, 181, 5)]:
            fa, za, _, _ = state(a, -lag)
            fb, zb, now, after = state(b, 2-lag)
            x = fa+fb+[abs(za-zb)/2]
            if lag == 0:
                current, truth, features = now, after, x
            else:
                prior.append((sum(abs(u-v) for u, v in zip(features, x)), lag, after-now))
        h = min(90, max(0, current+median(d for _, _, d in sorted(prior)[:5])))
        updated = h*.9 if records[b][4] < records[b][3] else h
        return h, updated, truth

    by_day = defaultdict(list)
    for line in report.read_text().splitlines():
        if not line.startswith("trial ") or line.startswith("trial A"):
            continue
        fields = line.split()
        a, b = map(int, fields[3:5])
        assert records[a][2] == "1" and records[b][2] != "1"
        assert all(abs(records[a][j]-records[b][j]) <= Decimal(".001") for j in (3, 4))
        h, q, y = predict(a, b)
        assert all(isclose(value, float(fields[j]), abs_tol=1e-8)
                   for value, j in [(h, 9), (q, 10), (y, 12)]), (a, b)
        r, s, z = predict(b, a)
        e, f = abs(h-y), abs(q-y)
        # Right derivative of |h-y| - |(1-k)h-y| on cued rows.
        slope = (h if h > y else -h) if q != h else 0
        reverse = (r if r > z else -r) if s != r else 0
        by_day[records[a][0][:3]].append((e, f, max(e-f, abs(r-z)-abs(s-z)),
                                         slope, max(slope, reverse)))
    assert by_day
    result = []
    for day, rows in by_day.items():
        scores = list(map(mean, zip(*rows)))
        print(day, len(rows), *scores)
        result.append(scores)
    print("history updated best-role-gain slope best-role-slope", *map(mean, zip(*result)))


if __name__ == "__main__":
    check(Path(sys.argv[1]), Path(sys.argv[2]))
