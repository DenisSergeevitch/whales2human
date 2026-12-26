"""Post-score diagnostics. Read audit-plan.md before interpreting these counts."""
import argparse
import csv
import hashlib
import math
from bisect import bisect_left
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from statistics import median

import numpy as np
import pyarrow.parquet as pq


S = 16_000
PINS = {"384": ("BLE2018-384.parquet",
                "25e5e0070b5186a761e2e917a7b77800d824b531a34e4dfaf346671e39d05fd4"),
        "705": ("BLE2019-705.parquet",
                "52991c7b17f5306b5c2b410b2bf3e795e2d6cd0e6f0ef7e3a60a7ad6afec94e8")}


def checked(path, digest):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != digest:
            raise ValueError(f"Wrong version of {path.name}")
    return path


def read(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def ceiling(issues):
    # Displace A equally at the two receivers. No hits or track labels used.
    count = defaultdict(lambda: np.zeros(4*S+1, dtype=int))
    shift = np.arange(-2*S, 2*S+1)
    for row in issues:
        diff = int(row["a"]) - int(row["b"]) + shift
        count[row["day"]] += ((abs(diff) < 384) &
                              (abs(diff + int(row["u"]) - int(row["v"])) >= 1280))
    pooled = sum(count.values())
    print("warnings: nominal, best common, sum of date maxima",
          pooled[2*S], pooled.max(), sum(z.max() for z in count.values()))
    print("day, maximum", " ".join(f"{k}:{count[k].max()}" for k in sorted(count)))


def labels(folder, examples):
    # Keep supplied track IDs. We do not reselect examples or fit the parent's tracks.
    result = defaultdict(list)
    cols = "recording second bearing loud whale echo".split()
    for s, (name, digest) in PINS.items():
        files = sorted({row["file"+s] for row in examples})
        table = pq.read_table(checked(folder/name, digest), columns=cols,
                              filters=[("recording", "in", files)])
        for file, t, b, l, w, echo in zip(*(table[k].to_pylist() for k in cols)):
            if w >= 0 and not echo and math.isfinite(b) and math.isfinite(l):
                result[s, file, w].append(round(S*t))
    for times in result.values():
        times.sort()
    return result


def before_flank(w, l, index):
    # T-3326 alignment outside a masked window, for one given link only.
    start = w[index] // (10*S) * (10*S)
    a, b = ([t for t in track if not start-40000 <= t < start+200000]
            for track in (w, l))
    diffs = sorted(y-x for x in a for y in b if abs(y-x) < 2*S)
    low = max(diffs, key=lambda d: bisect_left(diffs, d+480) - bisect_left(diffs, d))
    i = j = 0
    matched = []
    while i < len(a) and j < len(b):
        gap = b[j] - a[i]
        if low <= gap < low+480:
            matched.append(gap)
        if gap >= low:
            i += 1
        if gap < low+480:
            j += 1
    if len(matched) < 12:
        raise ValueError("Insufficient matches")
    lag = median(matched)
    x, y, z = w[index-1:index+2]
    left, right = [next_one(l, t+lag) for t in (x, z)]
    centre = round((l[left]*(z-y) + l[right]*(y-x)) / (z-x))
    return centre, right == left+1, l[max(0,left-3):left+1]


def next_one(times, when):
    i, = [i for i, t in enumerate(times) if abs(t-when) <= 480]
    return i


def project(prefix):
    if len(prefix) < 4:
        return None, False
    lo, mid, hi = sorted(b-a for a, b in zip(prefix, prefix[1:]))
    return prefix[-1]+mid, lo >= 5600 and hi < 32000 and 5*hi <= 6*lo

def replay(example, arm, labels_by_file, warnings):
    def stamp(s):
        return datetime.strptime(example["file"+s], "%Y%m%dT%H%M%SZ")

    def minute(side, number):
        key = side, example["file"+side], number
        return [t-base[side] for t in labels_by_file[key] if 0 <= t-base[side] < 60*S]

    l = example["target"]
    w = "384" if l == "705" else "705"
    offset = int((stamp("384") - stamp("705")).total_seconds()) - 51
    origin = int(example["minute"])*60*S
    base = {"384": origin, "705": origin + offset*S}
    pair = list(map(int, example["ids"].split("/")))
    centres, witness, forecast = [], [], []
    mask = 0
    for bit, i in enumerate(map(int, example[arm].split("/"))):
        wm, lm = minute(w, pair[2*bit]), minute(l, pair[2*bit+1])
        centre, gap, prefix = before_flank(wm, lm, i)
        centres.append(centre)
        mask |= int(gap) << bit
        witness.append(wm[i])
        forecast.append(project(prefix))

    sep, expected = ("sep", "g") if arm == "close" else ("refsep", "u")
    if abs(centres[1]-centres[0]) != int(example[sep]) or mask != int(example[expected]):
        raise ValueError("Failed to reconstruct the published case")
    a, b = forecast
    available = a[0] is not None and b[0] is not None
    projected = abs(a[0]-b[0]) if available else None
    regular = a[1] and b[1]
    flag = available and projected < 384
    apart = abs(witness[0]-witness[1]) >= 1280
    nearby = any(abs(c+base[l]-p) <= 1280 for c in centres
                 for p in warnings[l, example["file"+l]])
    return dict(gap=bool(mask), available=available, regular=regular, flag=flag,
                regular_flag=regular and flag, with_witness=regular and flag and apart,
                nearby=nearby, samples=projected)


def run(folder, cases, output):
    checked(cases, "dfd878c3e373af23e338fe56591aa994475a7f765d92cd00d5b518657af93a6e")
    rows = [r for r in read(cases) if r["shift"] == "0"]
    issues = read(output/"issues.csv")
    views = {v["pair"]: v for v in read(output/"views.csv")}
    ceiling(issues)
    warnings = defaultdict(list)
    for issue in issues:
        if issue["kind"] == "warn":
            view = views[issue["pair"]]
            s = issue["side"]
            warnings[s, view["file"+s]].append(int(issue["b"]) + S*int(view["offset"+s]))
    data = labels(folder, rows)
    results = []
    for i, r in enumerate(rows, 1):
        for arm in ("close", "control"):
            values = replay(r, arm, data, warnings)
            results.append(dict(case=i, arm=arm, day=r["day"], **values))
    with (output/"recount.csv").open("w", encoding="utf-8", newline="") as f:
        out = csv.DictWriter(f, fieldnames=results[0], lineterminator="\n")
        out.writeheader()
        out.writerows(results)

    print("scope arm n gaps available regular flag regular_flag with_witness nearby")
    for arm in ("close", "control"):
        subset = [r for r in results if r["arm"] == arm]
        days = sorted({r["day"] for r in subset})
        for d in ["all", *days, *("omit-"+day for day in days)]:
            keep = [r for r in subset if d in ("all", r["day"])
                    or d.startswith("omit-") and d[5:] != r["day"]]
            keys = "gap available regular flag regular_flag with_witness nearby".split()
            print(d, arm, len(keep), *(sum(r[k] for r in keep) for k in keys))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("cases", type=Path)
    parser.add_argument("output", type=Path, help="strict run directory")
    args = parser.parse_args()
    run(args.folder, args.cases, args.output)
