"""Reconstruct the T-3585 sectors and compare each isolated mark with a dropout."""
from collections import Counter, defaultdict
import csv
from datetime import date
import gzip
from hashlib import sha256
from pathlib import Path
import re
import runpy
import sys

import numpy as np
import pyarrow.parquet as pq

ROOT = Path("experiments")
parent = runpy.run_path(str(ROOT / "isolated-start/frames.py"))
audit = parent["audit"]
distance = audit["distance"]


def verify(path):
    plan = Path(__file__).with_name("plan.md").read_text()
    pins = re.findall(r"^    ([0-9a-f]{64})  (\S+)$", plan, re.M)
    if len(pins) != 7:
        raise ValueError("incomplete pin list")
    for digest, name in pins:
        src = path if name == "2024.parquet" else ROOT / name
        raw = src.read_bytes()
        if src.suffix in {".csv", ".json"}:
            raw = raw.replace(b"\r\n", b"\n")
        if sha256(raw).hexdigest() != digest:
            raise ValueError(name)


def manifest():
    _, rec, bout, around, nr, nb = audit["PINS"][2024]
    read = audit["read"]
    lengths = {r["recording"]: int(r["seconds"]) for r in read(2024, "recordings", rec, nr)}
    bouts = defaultdict(list)
    for r in read(2024, "bouts", bout, nb):
        bouts[r["recording"]].append(tuple(float(r[k]) for k in ("begin", "end", "bearing")))
    with gzip.open(ROOT / "whale-minutes/recordings/2024.csv.gz", "rt") as f:
        fit = {r["recording"]: float(r["fit"] or 0) for r in csv.DictReader(f)}
    cells = defaultdict(list)
    for r in read(2024, "around", around, nr):
        name = r["recording"]
        key = name.split(".")[1]
        seconds = lengths[name]
        if seconds <= 90:
            continue
        bearings = list(map(float, r["bearings"].split()))
        for i, az in enumerate(bearings, 1):
            near = any(distance(az, v) < 30 for j, v in enumerate(bearings, 1) if j != i)
            same = [(a, b) for a, b, v in bouts[name] if distance(az, v) < 6]
            cells[key[:8], seconds > 400].append((key, i, az, seconds, same, fit.get(key, 0), int(near)))
    return [cell for cell in cells.values() if len({s[-1] for s in cell}) == 2]


def detections(path):
    table = pq.read_table(path, columns="recording second loud low alike echo x y up".split())

    def col(k, digits):
        return table[k].to_numpy().astype(float).round(digits)

    vectors = np.stack([col(k, 3) for k in ("x", "y", "up")])
    transform = parent["correction"](ROOT / "whale-minutes/recorders.csv")
    norm, az = transform(2024, vectors)
    t = table["second"].to_numpy().astype(float)
    loud, alike = col("loud", 1), col("alike", 2)
    use = (abs(norm - 1) < .12) & (loud > 11.8) & (alike > .4) & ~table["echo"].to_numpy()
    keys = table["recording"].combine_chunks().dictionary_encode()
    groups = keys.indices.to_numpy()[use]
    order = np.flatnonzero(use)[np.argsort(groups, kind="stable")]
    ends = np.cumsum(np.bincount(groups, minlength=len(keys.dictionary)))
    rows = np.column_stack((t, az, col("low", 2), loud, alike, vectors.T))[order]
    rows[:, 5:] /= np.linalg.norm(rows[:, 5:], axis=1)[:, None]
    return dict(zip(keys.dictionary.to_pylist(), np.split(rows, ends[:-1]), strict=True))


def candidates(files):
    cells = manifest()
    print("cells", len(cells), "sectors", sum(map(len, cells)))
    for cell in cells:
        for key, ordinal, az, seconds, bouts, fit, near in cell:
            x = files[key]
            hits = x[(x[:, 0] >= 0) & (x[:, 0] < seconds) & (distance(x[:, 1], az) < 6)]
            t, first = np.unique(hits[:, 0], return_index=True)
            marks = hits[first]
            offset = distance(marks[:, 1], az)
            runs = audit["runs"](t)
            for k, (b, _) in enumerate(runs):
                if audit["isolated"](k, runs, t, marks[:, 2], offset, bouts, seconds - 10):
                    yield key, ordinal, near, fit, marks, b, runs, offset, bouts, seconds


def match(marks, b, runs, offset, bouts, seconds):
    t, _, low, loud = marks[:, :4].T
    a = b - 1
    gap = t[b] - t[a]
    best = None
    for start, end in runs:
        for c in range(start, end - 4):
            if t[c] < 30 or low[c] <= .55 or offset[c] >= 4:
                continue
            dl = abs(round(10 * loud[c]) - round(10 * loud[a]))
            if dl > 60 or any(u - 20 <= t[c] <= v + 20 for u, v in bouts):
                continue
            for d in range(c + 1, end - 3):
                h = t[d] - t[c]
                if h >= 15 or h > gap + 1 or t[d] >= seconds - 10:
                    break
                if h <= 2.5 or h < gap - 1 or not (d + 4 < a or c > b + 4):
                    continue
                # Integer weights put both rounded covariates on the same scale.
                cost = 300 * abs(h - gap) + 5 * dl + 3 * abs(round(100 * low[c]) - round(100 * low[a]))
                trial = (cost, c, d)
                if best is None or trial < best:
                    best = trial
    return None if best is None else best[1:]


def measure(marks, a, b):
    six = marks[[a, *range(b, b + 5)]]
    centre = six[1:, 5:].sum(axis=0)
    length = np.linalg.norm(centre)
    if length == 0:
        return np.nan, np.inf, False
    angles = np.degrees(np.arccos(np.clip(six[:, 5:] @ (centre / length), -1, 1)))
    return angles[0], max(angles[1:]), min(six[:, 4]) >= .6


def pairs(cases):
    print("file sector near A B gap status [C D angleAB angleCD radiusB radiusD strong]")
    for key, ordinal, near, fit, x, b, *args in cases:
        t = x[:, 0]
        a = b - 1
        g = t[b] - t[a]
        print(key, ordinal, near, t[a], t[b], g, end=" ")
        if fit < 70:
            print("fit")
            continue
        sham = match(x, b, *args)
        if sham is None:
            print("unmatched")
            continue
        c, d = sham
        u, r, high = measure(x, a, b)
        v, s, strong = measure(x, c, d)
        keep = max(r, s) <= 3
        print("keep" if keep else "spread", t[c], t[d],
              *(f"{z:.6f}" for z in (u, v, r, s)), int(high and strong))
        if keep:
            yield key, near, u, v, g, high and strong, t[c], t[d]


def summary(rows):
    print("kept", len(rows), "controls", len({(r[0], *r[-2:]) for r in rows}))
    days = defaultdict(list)
    for key, near, u, v, gap, strong, c, d in rows:
        days[key[:8]].append(int(u > 6) - int(v > 6))
    for label, group in [("all", rows), ("strong", [r for r in rows if r[5]]),
                         ("alone", [r for r in rows if not r[1]]), ("near", [r for r in rows if r[1]])]:
        print(label, "n both real-only sham-only neither", len(group),
              *(sum((r[2] > 6, r[3] > 6) == z for r in group)
                for z in [(1, 1), (1, 0), (0, 1), (0, 0)]))
    if not rows:
        return
    print("median degrees", np.median([r[2:4] for r in rows], axis=0))
    for flag in (True, False):
        gaps = [r[4] for r in rows if (r[2] > 6) == flag]
        if gaps:
            print("separate", flag, "min median max", min(gaps), np.median(gaps), max(gaps))
    plant = sum(min(r[3] + 12, 348 - r[3]) > 6 for r in rows)
    print("plant", plant, "/", len(rows))
    weeks = defaultdict(list)
    for day, diffs in sorted(days.items()):
        week = (date.fromisoformat(day) - date(1970, 1, 1)).days // 7
        weeks[week].append(np.mean(diffs))
        print("date", day, len(diffs), sum(diffs))
    print("dates weeks", len(days), len(weeks))
    if len(weeks) < 2:
        print("inconclusive")
        return
    sums, n = np.array([(sum(w), len(w)) for w in weeks.values()]).T
    leave = (sums.sum() - sums) / (n.sum() - n)
    draw = np.random.default_rng(3585).integers(len(n), size=(10000, len(n)))
    lo, hi = np.quantile(sums[draw].sum(1) / n[draw].sum(1), [.025, .975])
    print("difference interval leave-week", sums.sum() / n.sum(), lo, hi, min(leave), max(leave))
    adequate = len(days) >= 10 and plant >= .8 * len(rows)
    if adequate and lo > 0 and min(leave) > 0:
        print("excess")
    else:
        print("contrary" if adequate and hi <= 0 else "inconclusive")


if __name__ == "__main__":
    path = Path(sys.argv[1])
    verify(path)
    cases = list(candidates(detections(path)))
    counts = Counter(r[2] for r in cases)
    print("parent", counts, "distinct", len({(k, *x[b-1:b+1, 0]) for k, _, _, _, x, b, *_ in cases}))
    if counts != {0: 126, 1: 121}:
        raise ValueError("T-3585 replay mismatch")
    summary(list(pairs(cases)))
