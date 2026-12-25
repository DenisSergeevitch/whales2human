"""List the pairs of whales of one recorder and their speed-ups.

    python3 trains.py TABLES/<recorder> pairs.csv

The script reads the click tables that ``fetch.py`` made. It builds one
click train for each whale with ``lander.py`` and writes one row for
each pair that qualifies. The plan gives every rule.
"""

import csv
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "adeon"))
import lander

# dB. The tracker of lander.py uses the clicks above this level.
SNR_TRACK = 11.8
# Seconds. The median of the six gaps before a speed-up.
MEDIAN_GAP = (0.40, 1.50)
# Each of the six gaps differs from their median by this share at most.
EVEN = 0.30
# The mean of the three short gaps, as a share of the median.
FAST = 0.72
# Each short gap: seconds at least, share of the median at most.
SHORT_GAP = (0.06, 0.85)
# Seconds between two speed-ups of one whale.
REFRACTORY = 15.0
# Seconds. The median gap of a train that enters a pair.
TRAIN_GAP = (0.3, 2.0)
# Seconds for which the recorder hears both whales.
SPAN_MIN = 180.0
# Degrees between the two whales: in space, in azimuth.
SEPARATION = (15.0, 10.0)


def speedups(times: np.ndarray) -> np.ndarray:
    """Return the times of the clicks that start a speed-up.

    A speed-up is three short gaps after six even gaps. The time is
    that of the click before the first short gap.
    """
    gaps = np.diff(times)
    found: list[float] = []
    for i in range(6, len(gaps) - 2):
        six, three = gaps[i - 6 : i], gaps[i : i + 3]
        median = np.median(six)
        if not MEDIAN_GAP[0] <= median <= MEDIAN_GAP[1]:
            continue
        if np.any(np.abs(six - median) > EVEN * median):
            continue
        if (
            three.mean() <= FAST * median
            and three.min() >= SHORT_GAP[0]
            and three.max() <= SHORT_GAP[1] * median
            and (not found or times[i] - found[-1] >= REFRACTORY)
        ):
            found.append(times[i])
    return np.array(found)


def _unit(azimuth: np.ndarray, elevation: np.ndarray) -> np.ndarray:
    a, e = np.radians(azimuth), np.radians(elevation)
    return np.column_stack([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])


def pairs(trains: list[dict[str, np.ndarray]]) -> list[list[object]]:
    """Return one row for each pair of trains that qualifies.

    :returns: Rows of the two train numbers, the start and the end of
        the common span in seconds, the smallest separation in degrees
        and the speed-up times of each whale inside the span.
    """
    rows: list[list[object]] = []
    hunting = [
        TRAIN_GAP[0] <= np.median(np.diff(w["t"])) <= TRAIN_GAP[1] for w in trains
    ]
    for i, first in enumerate(trains):
        for j in range(i + 1, len(trains)):
            second = trains[j]
            start = max(first["t"][0], second["t"][0])
            end = min(first["t"][-1], second["t"][-1])
            if not (hunting[i] and hunting[j]) or end - start < SPAN_MIN:
                continue
            grid = np.arange(start, end, 1.0)
            az = [
                np.interp(grid, w["t"], np.degrees(np.unwrap(np.radians(w["az"]))))
                for w in (first, second)
            ]
            el = [np.interp(grid, w["t"], w["el"]) for w in (first, second)]
            dot = (_unit(az[0], el[0]) * _unit(az[1], el[1])).sum(1)
            apart = np.degrees(np.arccos(np.clip(dot, -1, 1))).min()
            apart_az = np.abs((az[0] - az[1] + 180) % 360 - 180).min()
            if apart < SEPARATION[0] or apart_az < SEPARATION[1]:
                continue
            onsets = []
            for w in (first, second):
                s = speedups(w["t"])
                s = s[(s >= start) & (s <= end)]
                onsets.append(" ".join(f"{x:.3f}" for x in s))
            rows.append([i, j, f"{start:.3f}", f"{end:.3f}", f"{apart:.1f}", *onsets])
    return rows


def _check() -> None:
    steady = np.cumsum(np.full(30, 0.8))
    assert len(speedups(steady)) == 0
    gaps = np.r_[np.full(10, 0.8), 0.5, 0.45, 0.4, np.full(10, 0.8)]
    times = np.cumsum(gaps)
    assert np.allclose(speedups(times), [times[9]])
    print("ok")


def main() -> None:
    """Write the pairs of all recordings of one recorder."""
    if len(sys.argv) < 3:
        _check()
        return
    folder = Path(sys.argv[1])
    site = folder.name.split("_")[0]
    loud: dict[str, np.ndarray] = {}
    for path in sorted(folder.glob("*.npz")):
        with np.load(path) as table:
            clicks = table["d"].astype(float)
        loud[path.name[:-4]] = clicks[clicks[:, 1] >= SNR_TRACK]
    fit = [d for d in loud.values() if 30 <= len(d) <= 40000]
    array = lander.fit_up(fit, lander.fit_array(fit))
    for _ in range(2):
        array = lander.refine_up(fit, array, lander.DEPTH[site])
    print(
        f"{folder.name}: {array['files']} recordings in the array fit, "
        f"{array['on_ellipsoid']:.3f} of clicks on the ellipsoid"
    )
    n_trains = n_speedups = 0
    with open(sys.argv[2], "w", newline="") as target:
        out = csv.writer(target)
        out.writerow(
            [
                "recorder",
                "recording",
                "whale_a",
                "whale_b",
                "start",
                "end",
                "apart",
                "onsets_a",
                "onsets_b",
            ]
        )
        for name, clicks in loud.items():
            if not 100 <= len(clicks) <= 40000:
                continue
            trains, _ = lander.whales(clicks, array, lander.DEPTH[site])
            n_trains += len(trains)
            n_speedups += sum(len(speedups(w["t"])) for w in trains)
            for row in pairs(trains):
                out.writerow([folder.name, name, *row])
    print(f"{len(loud)} recordings, {n_trains} trains, {n_speedups} speed-ups")


if __name__ == "__main__":
    main()
