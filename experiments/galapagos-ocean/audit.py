"""Independent raw-data cross-check. Uses neither build.py nor analysis.py."""

import csv
import sys
from collections import defaultdict
from datetime import date, timedelta
from hashlib import sha256
from itertools import combinations
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def raw_grids(root):
    # Read each NOAA time coordinate literally, independently of request indices.
    grids = {}
    for file in sorted(root.glob("[12][09][0-9][0-9].txt")):
        text = file.read_text(encoding="ascii")
        parts = [
            text.split("anom." + key + "[")[-1].splitlines()[1] for key in ("time", "lat", "lon")
        ]
        t, lat, lon = (np.fromstring(line, sep=",") for line in parts)
        values = np.array(
            [
                np.fromstring(s.split(",", 1)[1], sep=",")
                for s in text.splitlines()
                if s.startswith("[")
            ]
        )
        values[np.abs(values) > 25] = np.nan
        for offset, frame in zip(t, values.reshape(len(t), len(lat), len(lon)), strict=True):
            day = date(1800, 1, 1) + timedelta(days=int(offset))
            grids[day] = (lat, lon - 360, frame)
    return grids


def check_sources(root):
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        digest, file = line.split()
        assert sha256((root / file).read_bytes()).hexdigest() == digest, file
    all_calls = read(root / "pacific_coda_data.csv")
    gal = [r for r in all_calls if r["loc"] == "GAL"]
    assert (len(all_calls), len(gal), sum(int(r["nclicks"]) <= 5 for r in gal)) == (
        24237,
        10959,
        5008,
    )
    dates = defaultdict(list)
    for r in gal:
        if r["date"][:4] == r["year"] and int(r["year"]) > 1981 and r["clan_name"] != "#N/A":
            dates[r["date"]].append(r)
    assert len(dates) == 103 and len({r["grpvar"] for v in dates.values() for r in v}) == 103
    hist = {r["date"]: r for r in read(HERE / "data/codas.csv")}
    ocean = {r["date"]: r for r in read(HERE / "data/ocean.csv")}
    assert dates.keys() == hist.keys() == ocean.keys()
    grids = raw_grids(root)
    groups, sites = defaultdict(list), {}
    for key, rows in dates.items():
        h, env = hist[key], ocean[key]
        assert {r["clan_name"] for r in rows} == {h["clan"]}
        assert len({r["grpvar"] for r in rows}) == 1 and len(rows) == int(h["n"])
        if len(rows) >= 20:
            groups[key[:4], h["clan"]].append(key)
        # Reconstruct lengths from non-zero ICIs instead of trusting nclicks.
        intervals = np.array([[float(r[f"ICI{i}"]) for i in range(1, 31)] for r in rows])
        for prefix, vectors in (("n", intervals), ("unique", np.unique(intervals, axis=0))):
            lengths = np.count_nonzero(vectors, axis=1) + 1
            counts = np.bincount(np.minimum(lengths, 10), minlength=11)[2:]
            bins = [str(i) for i in range(2, 10)] + ["10plus"]
            np.testing.assert_array_equal(counts, [int(h[prefix + i]) for i in bins])
        xy = np.unique([[float(r["latitude"]), float(r["longitude"])] for r in rows], axis=0)
        sites[key] = np.median(xy, axis=0)
        lags = {
            -7: "minus7",
            -3: "minus3",
            -2: "minus2",
            -1: "minus1",
            0: "same_day",
            1: "plus1",
            7: "plus7",
        }
        series = {}
        for lag, field in lags.items():
            lat, lon, matrix = grids[date.fromisoformat(key) + timedelta(days=lag)]
            # Grid centres shifted to the north/east boundary of each cell.
            cells = set(
                zip(
                    np.searchsorted(lat + 0.125, xy[:, 0], side="right"),
                    np.searchsorted(lon + 0.125, xy[:, 1], side="right"),
                )
            )
            assert len(cells) == int(env["cells"])
            series[lag] = np.mean(
                [np.nanmean(matrix[j - 1 : j + 2, i - 1 : i + 2]) for j, i in cells]
            )
            assert abs(float(env[field]) - series[lag]) <= 0.0000050001
        assert (
            abs(float(env["prior3_c"]) - np.mean([series[t] for t in (-3, -2, -1)])) <= 0.0000050001
        )
    expected = {
        (a, b)
        for days in groups.values()
        if len(days) >= 5
        for a, b in combinations(sorted(days), 2)
    }
    pairs = read(HERE / "data/pairs.csv")
    assert len(expected) == len(pairs) == 338
    assert {(p["date_a"], p["date_b"]) for p in pairs} == expected
    for p in pairs:
        a, b = (sites[p[k]] for k in ("date_a", "date_b"))
        np.testing.assert_allclose(
            np.abs(a - b), [float(p["dlat"]), float(p["dlon"])], atol=5.001e-6
        )

        # Chord length on the unit sphere, converted to arc length.
        def xyz(point):
            x, y = np.deg2rad(point)
            return np.array([np.cos(x) * np.cos(y), np.cos(x) * np.sin(y), np.sin(x)])

        arc = 12742 * np.arcsin(np.linalg.norm(xyz(a) - xyz(b)) / 2)
        assert abs(float(p["km"]) - arc) <= 0.000501
    used = set().union(*expected)
    assert len(used) == 75 and sum(len(dates[d]) for d in used) == 7927
    print("Verified 103 daily histograms and ocean windows, 338 pairs, 75 days and 7,927 codas.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    check_sources(Path(sys.argv[1]).expanduser())
