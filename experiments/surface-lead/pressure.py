"""Post hoc pressure audit suggested in the review of T-3599, independent of the movement score."""

import ast
from collections import defaultdict
import csv
import math
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.io import loadmat


def report(label, rows):
    depth, rates = np.array([(r[0], r[1]) for r in rows]).T
    down = int((rates > 0.2).sum())
    up = int((rates < -0.2).sum())
    print(
        label,
        len(rows),
        f"{depth.min():.2f}",
        f"{np.median(depth):.2f}",
        down,
        len(rows) - down - up,
        up,
    )


def main(dialogues, data, root):
    # Reuse only hash pins and file readers from the original scorer.
    base = runpy.run_path(str(Path(__file__).with_name("check.py")))
    checked = base["checked"]
    read = base["read"]
    lab = root / "experiments/behaviour-labels"
    manifest = read(root / "experiments/dive-events.csv", base["EVENTS"])
    pins = {
        line.split()[-1]: line.split()[0]
        for line in checked(lab / "inputs.sha256", base["PINS"], True).splitlines()
    }
    wear = {
        r["tag"]: (float(r["on_whale_s"]), float(r["off_whale_s"]))
        for r in read(lab / "deployments.csv", base["WEAR"])
    }
    tree = ast.parse(checked(root / "tools/s06.py", base["READER"], True))
    (faults,) = [
        ast.literal_eval(x.value)
        for x in tree.body
        if isinstance(x, ast.Assign) and getattr(x.targets[0], "id", "") == "FAULTS"
    ]
    checked(dialogues, base["DIALOGUES"])
    with dialogues.open(encoding="utf-8-sig", newline="") as f:
        calls = dict(enumerate(csv.DictReader(f), 2))

    groups = defaultdict(list)
    for row in manifest:
        groups["sw" + row["date"][2:4] + "_" + row["tag"][2:]].append(row)
    if len({r["dialogue_row"] for r in manifest}) != 45 or len(manifest) != 45:
        raise ValueError("expected all 45 selected events")
    by_trip = {"0": [], "1": []}
    gaps, missing, spans, minima = [], [], [], []
    for tag, rows in groups.items():
        path = data / (tag + "prh10.mat")
        checked(path, pins[path.name])
        d = loadmat(path, variable_names=["p", "fs"], squeeze_me=True)
        if d["fs"] != 10:
            raise ValueError("sample rate")
        p = np.asarray(d["p"], dtype=float)
        on, off = wear[tag]
        for row in rows:
            n = int(row["dialogue_row"])
            c = calls[n]
            if c["REC"][:6] != row["tag"] or c["Whale"] != "1" or int(c["nClicks"]) < 5:
                raise ValueError(n)
            spans.append(sum(float(c[f"ICI{k}"]) for k in range(1, 5)))
            t = float(c["TsTo"])
            j = math.floor(t * 10)
            # Check every possible first-click sample in the wider clock scenario.
            extra = 17 if tag == "sw15_078c" and t > 16346 else 0
            left, right = j - 50 - 10 * extra, j + 50
            start = min(left, j - 100)
            if (
                not 0 <= start <= right < len(p)
                or not np.isfinite(p[start : right + 1]).all()
            ):
                raise ValueError(f"incomplete pressure at row {n}")
            if not on + 30 <= start / 10 <= right / 10 <= off - 30:
                raise ValueError(f"wear limits at row {n}")
            if any(
                start / 10 <= b + 1 and right / 10 >= a - 1
                for a, b in faults.get(tag, [])
            ):
                raise ValueError(f"pressure fault at row {n}")
            if tag == "sw15_078c" and start <= 163460 <= right:
                raise ValueError("skip at 078c")
            minima.append(float(p[left : right + 1].min()))
            by_trip[row["away"]].append((p[j], (p[j] - p[j - 100]) / 10))
            # Descriptive previous shallow sample on the raw record as in the review.
            k = np.flatnonzero(p[: j + 1] <= 5)
            if len(k):
                gaps.append((j - k[-1]) / 10)
            else:
                missing.append(n)

    pooled = by_trip["1"] + by_trip["0"]
    print("group n min_m median_m down level up")
    report("all", pooled)
    report("long", by_trip["1"])
    report("short", by_trip["0"])
    print("first-to-fifth span s min max", f"{min(spans):.5f}", f"{max(spans):.5f}")
    print(
        "previous sample <=5 m count, gap s min median",
        len(gaps),
        f"{min(gaps):.1f}",
        f"{np.median(gaps):.1f}",
    )
    print("no previous sample <=5 m, source rows", *missing)
    print("nominal depth >5 m", sum(int(u > 5) for u, v in pooled))
    print(
        "entire clock range >5 m",
        sum(m > 5 for m in minima),
        "min m",
        f"{min(minima):.2f}",
    )


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
