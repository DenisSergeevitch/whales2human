"""Post-score audit of the depth landmark, independent of the scoring code."""

from collections import Counter
import csv
from hashlib import sha256
from itertools import groupby
from pathlib import Path
from statistics import median
import sys

import numpy as np


MANIFEST_SHA = "d261f8e68e5da7cdbdac05dbb1954bf3b6c7809cfb0085ccdbb1efb16068f17d"


def checked(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"SHA-256 mismatch for {path.name}")
    return path


def rows(path):
    with path.open(newline="", encoding="utf-8-sig") as handle:
        yield from csv.DictReader(handle)


def landmarks(bins):
    if not bins:
        return None
    deepest = bins.index(max(bins))
    index = deepest + 1
    for is_shallow, group in groupby(bins[index:], key=lambda depth: depth <= 15):
        length = sum(1 for _ in group)
        if is_shallow and length >= 10:
            surface = index
            break
        index += length
    else:
        return None
    for landmark in range(deepest, surface - 29):
        limit = bins[landmark]
        if (limit >= 50 and bins[landmark + 30] <= limit - 15
                and all(depth < limit - 5 for depth in bins[landmark + 30:surface + 1])):
            return deepest, landmark, surface
    return None


def main(root):
    manifest = checked(root / "manifest.csv", MANIFEST_SHA)
    pins = {row["path"]: row["sha256"] for row in rows(manifest)}

    def source(name):
        return checked(root / "dswp" / name, pins["data/dswp/" + name])

    audit = Counter()
    surface_leads = []
    for row in rows(source("trajectory_index.csv")):
        trajectory = source(row["file"])
        if row["truncated"] == "True":
            continue
        if row["truncated"] != "False" or float(row["sampling_rate_hz"]) != 25:
            raise ValueError("Unexpected trajectory sampling or truncation metadata")
        with np.load(trajectory, allow_pickle=False) as archive:
            xyz = archive["xyz_m"]
            if xyz.shape != (int(row["n_samples"]), 3):
                raise ValueError("Unexpected trajectory shape")
            if not np.isfinite(xyz[:, 2]).all():
                raise ValueError("Nonfinite depth")
            depth = xyz[:, 2].tolist()
        bins = [median(depth[i:i + 25]) for i in range(0, len(depth) - 24, 25)]
        found = landmarks(bins)
        if found is None:
            continue
        peak, departure, shallow = found
        shallowest = bins[departure]
        rebound = 0
        for depth in bins[departure + 1:shallow + 1]:
            rebound = max(rebound, depth - shallowest)
            shallowest = min(shallowest, depth)
        audit.update(dated=1, at_deepest=departure == peak, within_30_s=departure - peak <= 30,
                     re_descent_20_m=rebound >= 20, re_descent_50_m=rebound >= 50)
        surface_leads.append(shallow - departure)
    print(dict(audit))
    print("Median seconds from landmark to near-surface block", median(surface_leads))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
