"""T-3419 follow-up. Follow earlier positions without using later identity labels."""

import csv
import gzip
import hashlib
import itertools
import math
import random
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
from statistics import mean, median

import duckdb

HERE = Path(__file__).resolve().parent
OLD = HERE / "decisions.csv"
PINS = HERE.parent / "silent-neighbour/inputs.csv"
ROTATIONS = (0, 90, -90, 180)


def verify(path, expected):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != expected:
            raise ValueError(f"Hash mismatch for {path.name}")


def read(path):
    with (gzip.open if path.suffix == ".gz" else open)(path, "rt", newline="") as src:
        return list(csv.DictReader(src))


def inputs(directory):
    verify(OLD, "be046faf619503736b839de20c114e9aab3fe2cd0d48ebe763e981f2455c0ec5")
    verify(PINS, "c7d375eb4d59611858afd6920db0e685adecb00f3d87971102763a359bd322d7")
    pins = {r["file"]: r["sha256"] for r in read(PINS) + read(HERE / "inputs.csv")}
    rows = read(OLD)
    files = defaultdict(set)
    for r in rows:
        files[r["rec"]].add(r["file"])
    assert len(files) == 13 and sum(map(len, files.values())) == 143
    for rec in files:
        verify(directory / (rec + ".parquet"), pins[rec + ".parquet"])
        minutes = "minutes/" + rec + ".csv.gz"
        verify(HERE.parent / "whale-minutes" / minutes, pins["whale-minutes/" + minutes])
    return rows, files


# One unit is 0.05 degrees so medians of two rounded detections stay exact.
def angle(x):
    return (x + 3600) % 7200 - 3600


@lru_cache(maxsize=8000)
def hav(x):
    return math.sin(math.radians(x / 40)) ** 2


@lru_cache(maxsize=4000)
def cosine(h):
    return math.cos(math.radians(h / 20))


def inside(old, new, degrees):
    b, h = old
    x, y = new
    return hav(h - y) + cosine(h) * cosine(y) * hav(angle(b - x)) <= hav(20 * degrees)


def detections(db, path, names):
    # Limit the query to the frozen list. No amplitude, pace or forecast-dependent ordering.
    sql = """
        SELECT recording, second, bearing, height, coalesce(whale,-1)
        FROM read_parquet(?,file_row_number=true)
        WHERE recording IN (SELECT unnest(?)) AND NOT echo
          AND loud::DOUBLE>11.8 AND alike::DOUBLE>0.4 AND khz::DOUBLE<4.6
          AND sqrt(x::DOUBLE**2+y::DOUBLE**2+up::DOUBLE**2)>0.88
          AND sqrt(x::DOUBLE**2+y::DOUBLE**2+up::DOUBLE**2)<1.12
        ORDER BY recording,second,bearing,height,file_row_number
    """
    windows = defaultdict(list)
    for f, t, b, h, w in db.execute(sql, [str(path), sorted(names)]).fetchall():
        windows[f, int((t + 15) // 30)].append((t, (2 * round(10 * b), 2 * round(10 * h)), w))
    return windows


def step(clicks, position, missed):
    nearby = [c for c in clicks if inside(position, c[1], 7 if missed else 4)]
    kept = [v for i, v in enumerate(nearby) if i == 0 or v[0] - nearby[i - 1][0] > 0.12]
    if len(kept) < 6:
        return None
    gaps = [b[0] - a[0] for a, b in itertools.pairwise(kept)]
    if (
        sum(
            0.35 < a < 2 and 0.35 < b < 2 and abs(b - a) < 0.2 * b
            for a, b in itertools.pairwise(gaps)
        )
        < 3
    ):
        return None
    x = position[0]
    new = (angle(x + median(angle(p[0] - x) for _, p, _ in kept)), median(p[1] for _, p, _ in kept))
    if abs(new[1]) > 1200 or not inside(position, new, 6 if missed else 3):
        return None
    return new, [w for _, _, w in kept]


def follow(start, windows):
    if start is None or abs(start[1]) > 1200:
        return "seed", [], False
    point = start
    used = []
    gap = skipped = False
    for i, clicks in enumerate(windows):
        update = step(clicks, point, gap)
        if update is None:
            if skipped or i in (3, 5):
                return "lost", [], skipped
            skipped = gap = True
            continue
        point, ids = update
        used.append(ids)
        gap = False
        if i == 3:
            first = point[0]
    change = angle(point[0] - first)
    if abs(change) < 10 or abs(change) == 3600:
        return "small", [], skipped
    return str(int(change > 0)), used, skipped


def search(directory, rows, files):
    with duckdb.connect() as db:
        for rec, names in files.items():
            track = read(HERE.parent / "whale-minutes" / "minutes" / (rec + ".csv.gz"))
            anchors = {
                (r["recording"], r["whale"], r["minute"]): (
                    round(float(r["bearing"]) * 20),
                    round(float(r["height"]) * 20),
                )
                for r in track
                if r["recording"] in names and r["bearing"] and r["height"]
            }
            windows = detections(db, directory / (rec + ".parquet"), names)
            for r in rows:
                if r["rec"] != rec:
                    continue
                f, w, m = r["file"], r["B"], r["m"]
                point = anchors.get((f, w, m))
                bins = [windows[f, 2 * (int(m) + 1) + i] for i in range(6)]
                for offset, key in zip(ROTATIONS, ("path", "plus90", "minus90", "opposite")):
                    seed = None if point is None else (angle(point[0] + 20 * offset), point[1])
                    outcome, marks, skipped = follow(seed, bins)
                    r[key] = outcome
                    if offset == 0:
                        r["flag"] = int(
                            any(
                                4 * sum(j >= 0 and j != int(w) for j in ids) >= len(ids)
                                for ids in marks
                            )
                        )
                        r["gap"] = int(skipped and bool(marks))


def score(data, name):
    dates, blocks = defaultdict(list), defaultdict(list)
    for r, y in data:
        if y in ("0", "1"):
            dates[r["block"], r["file"][:8]].append(
                [(float(r[k]) - int(y)) ** 2 for k in ("motion", "cue")]
            )
    for (b, d), a in sorted(dates.items()):
        blocks[b].append([mean(v) for v in zip(*a)])
    if not blocks:
        print(name, "no measured directions")
        return
    base, cue = map(list, zip(*[[mean(v) for v in zip(*a)] for a in blocks.values()]))
    gains = [a - b for a, b in zip(base, cue)]
    rng = random.Random(2444)
    draws = sorted(math.fsum(rng.choices(gains, k=len(gains))) / len(gains) for _ in range(9999))
    drop = (
        [(sum(gains) - v) / (len(gains) - 1) for v in gains] if len(gains) > 1 else [float("nan")]
    )
    print(
        name,
        sum(map(len, dates.values())),
        len(dates),
        len(gains),
        *(
            f"{v:.7f}"
            for v in (
                mean(base),
                mean(cue),
                mean(gains),
                draws[249],
                draws[9749],
                min(drop),
                max(drop),
            )
        ),
    )


def bounds(data):
    day = Counter(r["file"][:8] for r, y in data)
    blocks = Counter(b for b, d in {(r["block"], r["file"][:8]) for r, y in data})
    floor = 0
    swings = []
    for r, y in data:
        w = 1 / (len(blocks) * blocks[r["block"]] * day[r["file"][:8]])
        p, q = float(r["motion"]), float(r["cue"])
        values = [w * ((p - t) ** 2 - (q - t) ** 2) for t in ([int(y)] if y.isdigit() else [0, 1])]
        floor += min(values)
        if len(values) == 2:
            swings.append(max(values) - min(values))
    curve = [floor]
    for v in sorted(swings, reverse=True):
        curve.append(curve[-1] + v)
    print(
        "unresolved",
        len(swings),
        "limits",
        f"{floor:+.8f}",
        f"{curve[-1]:+.8f}",
        "minimum for >0 and >=.010",
        next((i for i, v in enumerate(curve) if v > 0), None),
        next((i for i, v in enumerate(curve) if v >= 0.010), None),
    )


def report(rows):
    measured = [r for r in rows if r["y"].isdigit()]
    missing = [r for r in rows if not r["y"].isdigit()]

    def usable(r):
        return r["path"].isdigit() and not r["flag"]

    def off(r):
        return sum(r[k].isdigit() for k in ("plus90", "minus90", "opposite"))

    for name, g in (("measured", measured), ("unscored", missing)):
        print(
            name,
            len(g),
            dict(sorted(Counter(r["path"] for r in g).items())),
            "flagged",
            sum(r["flag"] for r in g),
            "off-axis",
            sum(map(off, g)),
            "of",
            3 * len(g),
        )
    overlap = [r for r in measured if usable(r)]
    same = sum(r["path"] == r["y"] for r in overlap)
    extra = [r for r in missing if usable(r)]
    nblocks = len({r["block"] for r in extra})
    print("agreement", same, "of", len(overlap), "additional", len(extra), "in", nblocks, "blocks")
    print("original reason", dict(sorted(Counter(r["y"] for r in extra).items())))
    for r in overlap:
        if r["path"] != r["y"]:
            print("first disagreement", r["rec"], r["file"], r["B"], r["m"], r["y"], r["path"])
            break
    passed = (
        len(extra) >= 10
        and nblocks >= 5
        and 3 * sum(r["path"].isdigit() for r in missing) > 2 * sum(map(off, missing))
        and len(overlap) >= 30
        and 5 * same >= 4 * len(overlap)
    )
    print("measurement gates", "pass" if passed else "fail: stress test only")
    print("set n dates blocks motion cue gain lo hi delete_min delete_max")
    original = [(r, r["y"]) for r in rows]
    score(original, "original")
    bounds(original)
    score([(r, r["path"]) for r in extra], "additional")
    for name, keep in (
        ("extended", usable),
        ("with_flags", lambda r: True),
        ("no_gaps", lambda r: usable(r) and not r["gap"]),
    ):
        augmented = [(r, r["y"] if r["y"].isdigit() or not keep(r) else r["path"]) for r in rows]
        score(augmented, name)
        if name == "extended":
            bounds(augmented)


def main():
    directory = Path(sys.argv[1])
    rows, files = inputs(directory)
    search(directory, rows, files)
    report(rows)
    if len(sys.argv) > 2:
        with open(sys.argv[2], "w", newline="") as out:
            writer = csv.DictWriter(
                out,
                fieldnames=[
                    "rec",
                    "file",
                    "m",
                    "B",
                    "path",
                    "gap",
                    "flag",
                    "plus90",
                    "minus90",
                    "opposite",
                ],
                extrasaction="ignore",
                lineterminator="\n",
            )
            writer.writeheader()
            writer.writerows(rows)


if __name__ == "__main__":
    main()
