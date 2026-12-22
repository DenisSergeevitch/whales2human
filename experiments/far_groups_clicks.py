"""Usage: python3 -I experiments/far_groups_clicks.py [DATA_DIR] [--procs N]

The single clicks behind the codas on the scored legs of far-groups-plan.md, so that the coda table can be checked without
NOAA's 10 GB of audio for these minutes. Without DATA_DIR it rebuilds the coda rows of the legs from far-groups-clicks.csv
with array_codas.py's own functions and compares them with far-groups-codas.csv. With DATA_DIR (see array_codas.py) it
first writes far-groups-clicks.csv from the audio.

One row per click that array_codas.py detects, other species included: NOAA's file (its SHA-256 is in
far-groups.sha256), seconds after 19 July 2017, 00:00 UTC, delay between hydrophone 2 and the pair 3-4 in ms, level over
the noise in dB, and the share of its energy above 12 kHz. Needs numpy and scipy.
"""

import argparse
import csv
import multiprocessing
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import array_codas as ac

LEGS = ((37.6, 68), (86, 117))  # minutes after midnight: legs 1 to 4 and legs 5a to 5c
CLICKS, CODAS = HERE / "far-groups-clicks.csv", HERE / "far-groups-codas.csv"


def minutes():
    """The files that hold the legs, with at least half a minute more on either side."""
    out = []
    for stem, (_, day, _) in ac.manifest().items():
        start = (ac.when(stem) - ac.MIDNIGHT).total_seconds() / 60
        if day == ac.DAY and any(start + 1 > lo - 0.5 and start < hi + 0.5 for lo, hi in LEGS):
            out.append(stem)
    return sorted(out, key=ac.when)


def write(data, procs):
    day = [s for s, (_, recording, _) in ac.manifest().items() if recording == ac.DAY]
    around = {stem: (stem, before, after) for part in ac.segments(day) for stem, before, after in ac.neighbours(part)}
    stems = minutes()
    with multiprocessing.get_context("fork").Pool(procs) as pool:
        found = pool.map(ac.one_minute, [(data, *around[s]) for s in stems], chunksize=1)
    with CLICKS.open("w", newline="") as f:
        rows = csv.writer(f, lineterminator="\n")
        rows.writerow(["file", "time", "delay_ms", "level_db", "high_share"])
        for stem, (clicks, _) in zip(stems, found, strict=True):
            start = (ac.when(stem) - ac.MIDNIGHT).total_seconds()
            for t, level, delay, high in clicks:
                rows.writerow([stem, f"{start + t:.6f}", f"{delay:.6f}", f"{level:.4f}", f"{high:.6f}"])


def rebuild():
    """The coda table's rows on the legs, made again from the clicks."""
    with CLICKS.open() as f:
        rows = list(csv.DictReader(f))
    clicks = np.array([[float(r[k]) for k in ("time", "level_db", "delay_ms", "high_share")] for r in rows])
    print(f"{len(rows)} clicks in {len({r['file'] for r in rows})} files, all in the manifest: "
          f"{ {r['file'] for r in rows} <= ac.manifest().keys() }")  # fmt: skip
    made, inside = [], lambda t: any(lo * 60 <= t < hi * 60 for lo, hi in LEGS)
    for part in np.split(clicks, np.flatnonzero(np.diff(clicks[:, 0]) > ac.MINUTE) + 1):
        made += [r for r in ac.table(part) if inside(r[0])]
    with CODAS.open() as f:
        listed = [r for r in csv.DictReader(f) if inside(float(r["start"]))]
    same = Counter()
    for a, b in zip(made, listed, strict=True):
        same["start, end"] += abs(a[0] - float(b["start"])) < 2e-4 and abs(a[1] - float(b["end"])) < 2e-4
        same["clicks, kind, stray"] += (str(a[2]), a[5], str(a[6])) == (b["clicks"], b["kind"], b["stray"])
        same["delay"] += abs(a[3] - float(b["delay_ms"])) < 1.1e-3
        same["gaps"] += np.allclose(1000 * a[7], [float(g) for g in b["gaps_ms"].split()], atol=0.11)
    print(f"{len(listed)} runs of the coda table begin on the legs, {len(made)} rebuilt from the clicks")
    print("identical: " + ", ".join(f"{k} {v}" for k, v in same.items()))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("data", type=Path, nargs="?")
    ap.add_argument("--procs", type=int, default=1)
    args = ap.parse_args()
    if args.data:
        write(args.data, args.procs)
    rebuild()


if __name__ == "__main__":
    main()
