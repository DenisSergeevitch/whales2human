"""Separate extraction of T-3419 straight paths and independent weighted count."""

import csv
import gzip
import math
import sys
from collections import Counter, defaultdict
from itertools import pairwise
from pathlib import Path
from statistics import median

import duckdb

ROOT = Path(__file__).resolve().parent


def xyz(b, h):
    b, h = math.radians(b), math.radians(h)
    return math.cos(h) * math.cos(b), math.cos(h) * math.sin(b), math.sin(h)


def near(a, b, limit):
    return sum(i * j for i, j in zip(a, b)) >= math.cos(math.radians(limit)) - 1e-14


def drift(row, clicks, point):
    if not point or abs(point[1]) > 60:
        return "seed", 0, 0
    start = 60 * (1 + int(row["m"]))
    last = start - 30
    skipped = flag = 0
    for t in range(start, start + 151, 30):
        previous = xyz(*point)
        gap = t - last == 60
        pool = []
        time = -1
        for sec, b, h, w, v in clicks:
            if t - 15 <= sec < t + 15 and near(previous, v, 7 if gap else 4):
                if sec - time > 0.12:
                    pool.append((sec, b, h, w))
                time = sec
        diffs = [b[0] - a[0] for a, b in pairwise(pool)]
        pairs = sum(
            0.35 < min(x, y) and max(x, y) < 2 and abs(x - y) < 0.2 * y for x, y in pairwise(diffs)
        )
        if len(pool) >= 6 and pairs >= 3:
            bearing = round(
                point[0] + median(math.remainder(c[1] - point[0], 360) for c in pool), 2
            )
            height = round(median(c[2] for c in pool), 2)
            if abs(height) <= 60 and near(previous, xyz(bearing, height), 6 if gap else 3):
                point = bearing, height
                last = t
                others = sum(c[3] >= 0 and c[3] != int(row["B"]) for c in pool)
                flag |= int(others / len(pool) >= 0.25)
                if t == start + 90:
                    first = bearing
                continue
        if skipped or t - start in (90, 150):
            return "lost", 0, 0
        skipped = 1
    d = round(math.remainder(point[0] - first, 360), 2)
    if abs(d) < 0.5 or abs(d) == 180:
        return "small", 0, 0
    return str(int(d > 0)), skipped, flag


def rebuild(folder, rows):
    for name in sorted({r["rec"] for r in rows}):
        local = [r for r in rows if r["rec"] == name]
        files = {r["file"] for r in local}
        source = ROOT.parent / "whale-minutes" / "minutes" / (name + ".csv.gz")
        with gzip.open(source, "rt") as src:
            positions = {
                (r["recording"], r["minute"], r["whale"]): (float(r["bearing"]), float(r["height"]))
                for r in csv.DictReader(src)
                if r["recording"] in files and r["bearing"] and r["height"]
            }
        data = defaultdict(list)
        query = """SELECT recording,second,bearing,height,whale,echo,loud,alike,khz,x,y,up
                 FROM read_parquet(?,file_row_number=true) WHERE recording=ANY(?)
                 ORDER BY recording,second,bearing,height,file_row_number"""
        for f, t, b, h, w, echo, s, a, k, x, y, z in duckdb.execute(
            query, [str(folder / (name + ".parquet")), sorted(files)]
        ).fetchall():
            if not echo and s > 11.8 and a > 0.4 and k < 4.6 and 0.88 < math.hypot(x, y, z) < 1.12:
                b, h = round(b, 1), round(h, 1)
                data[f].append((t, b, h, -1 if w is None else w, xyz(b, h)))
        for r in local:
            key = r["file"], r["m"], r["B"]
            result = drift(r, data[r["file"]], positions.get(key))
            assert result == (r["path"], int(r["gap"]), int(r["flag"])), (
                name,
                key,
                result,
                r["path"],
            )


def average(rows, col):
    bydate = Counter(r["file"][:8] for r in rows)
    perblock = Counter(b for b, d in {(r["block"], r["file"][:8]) for r in rows})
    return math.fsum(r[col] / bydate[r["file"][:8]] / perblock[r["block"]] for r in rows) / len(
        perblock
    )


def main():
    with (ROOT / "decisions.csv").open() as f, (ROOT / "paths.csv").open() as g:
        rows = []
        for r, s in zip(csv.DictReader(f), csv.DictReader(g), strict=True):
            assert all(s[k] == r[k] for k in ("rec", "file", "m", "B"))
            rows.append(r | s)
    rebuild(Path(sys.argv[1]), rows)
    known = []
    for r in rows:
        a, b = float(r["motion"]), float(r["cue"])
        y = r["y"]
        if not y.isdigit() and r["flag"] == "0":
            y = r["path"]
        if y.isdigit():
            r["p"] = (a - int(y)) ** 2
            r["q"] = (b - int(y)) ** 2
            known.append(r)
            r["lo"] = r["hi"] = r["p"] - r["q"]
        else:
            r["lo"], r["hi"] = sorted((a - b) * (a + b - 2 * j) for j in (0, 1))
    print("MATCH", len(rows), "paths,", len(known), "directions with originals")
    print(
        "motion, cue, full lower and upper",
        *(
            f"{v:.8f}"
            for v in (
                average(known, "p"),
                average(known, "q"),
                average(rows, "lo"),
                average(rows, "hi"),
            )
        ),
    )


if __name__ == "__main__":
    main()
