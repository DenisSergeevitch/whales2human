"""Necessary spacing check for a direct arrival, using #2110's rounded 1 Hz S09 tracks."""
import csv
import gzip
import hashlib
from itertools import combinations
from pathlib import Path

import numpy as np

TRACKS = Path(__file__).resolve().parents[1] / "s09-wideband-rows" / "buoy_tracks.csv.gz"
DIGEST = "489ce5cc0271c3d04eb57cbd2c9e3f7526505184b3488dc190592afe1c47e315"


def positions():
    assert hashlib.sha256(TRACKS.read_bytes()).hexdigest() == DIGEST
    xyz = {}
    with gzip.open(TRACKS, "rt", encoding="ascii") as f:
        for row in csv.DictReader(f):
            key = row["date"], row["buoy"]
            xyz.setdefault(key, []).append(tuple(float(row[k]) for k in ("sec", "x", "y", "z")))
    return {k: np.array(sorted(v)) for k, v in xyz.items()}


def excess(tracks, gap, match):
    date = gap["date"]

    def worst(names, times):
        times = np.array(times) / 16000
        points = []
        for name, t in zip(names, times, strict=True):
            grid = tracks[date, name]
            assert 0 <= t < 239 and np.array_equal(grid[:, 0], np.arange(240))
            i = int(t)
            points.append(grid[i, 1:] + (t-i)*(grid[i+1, 1:] - grid[i, 1:]))
        assert np.isfinite(points).all()
        return max(1468*abs(times[i]-times[j]) - np.linalg.norm(points[i]-points[j])
                   for i, j in combinations(range(len(names)), 2))

    pair = gap["witness"] + gap["target"]
    flanks = [(int(gap["w"+k.upper()]), int(gap[k])) for k in "pabn"]
    out = dict(pair=max(worst(pair, t) for t in flanks))
    if match["da"]:
        out["triple"] = max(worst(pair+"D", (*t, int(match["d"+k])))
                            for t, k in zip(flanks, "pabn"))
    if int(gap["q"]):
        t = int(gap["wM"]), int(gap["at_q"]) + int(gap["offset"])
        out["peak"] = worst(pair, t)
        if match["m"]:
            out["three_peaks"] = worst(pair+"D", (*t, int(match["m"])))
    return out
