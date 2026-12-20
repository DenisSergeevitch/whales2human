"""Verify the published travel limits and compute lower spacings without exposing locations."""

import argparse
import csv
from hashlib import sha256
from itertools import combinations
from math import ceil, floor
from pathlib import Path

import numpy as np
from prepare import HERE, archive


def distance(group, left, right, start, n):
    sl = slice(start, start + n)
    a, b = [group["recorders/Rec-" + k + "/track"] for k in (left, right)]
    return np.array([a[k][sl] - b[k][sl] for k in "xyz"]).T


def upper(xyz):
    return ceil((np.linalg.norm(xyz, axis=1).max() + 20) * 1000 / 1390)


def lower(xyz):
    # Project the origin onto each relative horizontal line segment.
    xy = xyz[:, :2]
    d = np.diff(xy, axis=0)
    t = np.clip(-(xy[:-1] * d).sum(1) / np.maximum(1e-20, (d * d).sum(1)), 0, 1)
    low = np.linalg.norm(xy[:-1] + t[:, None] * d, axis=1).min()
    # No interpolation data for the final fraction of a second. Allow both stations 10 m/s.
    return floor(min(low, np.linalg.norm(xy[-1]) - 20))


def bands(xyz):
    # Release changes of inter-station distance band only, in 10 m units.
    q = np.floor(np.linalg.norm(xyz, axis=1) / 10).astype(int)
    changes = np.flatnonzero(np.r_[True, np.diff(q) != 0])
    return " ".join(f"{j}={q[j]}" for j in changes)


def generate(opener, past=None):
    ref = {k: int(v) for k, v in map(str.split, (HERE / "limits.txt").read_text().splitlines())}
    checked = {}
    with (HERE / "buoys.csv").open() as f:
        for row in csv.DictReader(f):
            name = row["file"]
            if name.startswith("2023-12-03"):
                continue
            with opener(name) as obj:
                for start in map(int, row["starts"].split()):
                    key = f"{name[:-5]}_{start}"
                    x = distance(obj, "B", row["second"], start, int(row["length"]))
                    checked[key] = upper(x)
                    if past is not None and row["split"] == "test":
                        past.append(f"{key} {bands(x)}")
                    yield f"{key} {lower(x)} {sha256(np.asarray(x, dtype='<f8').tobytes()).hexdigest()}"
    if checked != ref:
        raise ValueError("Different companion geometry")
    ref = {
        (key, pair): int(v)
        for key, pair, v in map(str.split, (HERE / "witness-limits.txt").read_text().splitlines())
    }
    checked = {}
    with (HERE / "witness.csv").open() as f:
        for row in csv.DictReader(f):
            name = row["file"]
            with opener(name) as obj:
                for start in map(int, row["starts"].split()):
                    key = f"{name[:-5]}_{start}"
                    for a, b in combinations(sorted("BC" + row["stations"]), 2):
                        checked[key, a + b] = upper(distance(obj, a, b, start, int(row["length"])))
    if checked != ref:
        raise ValueError("Different extra-station geometry")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("inputs", type=Path)
    p.add_argument("--remote", action="store_true")
    args = p.parse_args()
    past = []
    rows = list(generate(lambda name: archive(args.inputs / "S09", name, args.remote), past))
    if rows != (HERE / "spacing.txt").read_text().splitlines():
        raise ValueError("Different decoded geometry")
    if past != (HERE / "prior-spacing.txt").read_text().splitlines():
        raise ValueError("Different distance bands")
    print("All 30 spacing rows, 69 travel gates and 29 distance band schedules match.")
