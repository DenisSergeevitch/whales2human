"""Reproduce the prespecified map screening from GPS only. No pressure data."""

import argparse
from datetime import datetime, timezone
from hashlib import sha256
from math import hypot
from pathlib import Path

import h5py

from fetch import index

STARS = {"A": (366, 56), "B": (364, -109), "C": (172, -109)}
EXPECTED = "554b16f035373ebe8b563f9b73997d67172a8039ab8f4d5febe6ce1bf60f1b8f"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("situation", type=Path)
    args = parser.parse_args()
    if sha256(args.situation.read_bytes()).hexdigest() != EXPECTED:
        raise ValueError("Different Situation.h5")
    with h5py.File(args.situation, "r") as f:
        origin = [f.attrs["X interrogator"], f.attrs["Y interrogator"]]
        track = f["Tracks/2022-01-27 Morning"]
        start = datetime.fromisoformat(track.attrs["TimeStart"].decode())
        values = track[:, :3]
        print("speed reported in m/s:", f.attrs["Speed of sound (m/s)"])
    pairs = {}
    for z in (2, 4):
        for row in index(args.directory, z, local_only=True):
            date, time, stop, _ = Path(row.filename).stem.split("--")
            t = datetime.strptime(date + time, "%Y-%m-%d%H-%M-%S").replace(tzinfo=timezone.utc)
            sec = (t - start).total_seconds()
            subset = values[(values[:, 0] >= sec) & (values[:, 0] < sec + 25)]
            x, y = subset[:, 1:].mean(axis=0) - origin
            pairs.setdefault(stop, []).append({b: hypot(x-u, y-v) for b, (u, v) in STARS.items()})
    rows = []
    for n, (lo, hi) in pairs.items():
        r = min(STARS, key=lambda b: max(lo[b], hi[b]))
        rows.append((max(lo[r], hi[r]), n, r, lo[r], hi[r]))
    print("file star horizontal ranges, m (map estimates)")
    for _, n, r, low, high in sorted(rows):
        print(n, r, f"{low:.2f}", f"{high:.2f}")


if __name__ == "__main__":
    main()
