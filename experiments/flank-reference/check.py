"""Recount without the parent code. Half-tenths, explicit weights and vector axes."""

import csv
import gzip
import hashlib
import itertools
from cmath import phase
from collections import Counter, defaultdict
from math import cos, degrees, radians, sin
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "whale-minutes"
SHEET = ROOT / "flank-pace/decisions.csv"
MANIFEST = ROOT / "flank-yaw/inputs.sha256"


def check(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(path.name)


def read(name):
    path = DATA / name
    with (gzip.open if path.suffix == ".gz" else open)(path, "rt") as source:
        yield from csv.DictReader(source)


def recount(recs):
    chosen = defaultdict(list)
    for row in read(SHEET):
        rec, t = row["rec"], row["file"]
        if (
            rec in recs
            and row["y"] in ("0", "1")
            and bool(row["plus"]) != bool(row["minus"])
        ):
            chosen[rec, t].append(row)
    starts = {}
    views = defaultdict(dict)
    for rec in recs:
        for x in read(f"whales/{rec}.csv.gz"):
            starts[rec, x["recording"], x["whale"]] = int(x["first"])
        for x in read(f"minutes/{rec}.csv.gz"):
            t = x["recording"]
            if (rec, t) in chosen and x["bearing"] and int(x["clicks"]) >= 12:
                views[rec, t, x["whale"]][int(x["minute"])] = round(
                    float(x["bearing"]) * 10
                )
    dates = defaultdict(set)
    counts = Counter()
    records = defaultdict(list)
    stable = set()
    candidates = 0
    for (rec, t), batch in chosen.items():
        labels = [w for k, s, w in starts if (k, s) == (rec, t)]
        for row in batch:
            b, a = row["B"], row["plus"] + row["minus"]
            m = int(row["m"])
            if any(starts[rec, t, w] + 90 > 60 * m for w in (a, b)):
                continue
            slopes = {}
            for w in labels:
                v = views[rec, t, w]
                if m + 2 in v and m + 3 in v:
                    angle = (v[m + 3] - v[m + 2]) % 3600
                    slopes[w] = angle if angle < 1800 else angle - 3600
            d = slopes[b]
            assert d != 0 and (d > 0) == int(row["y"])
            if any(w not in (a, b) and abs(x) <= 4 for w, x in slopes.items()):
                stable.add((rec, t))
                candidates += 1
            dates[row["block"]].add(t[:8])
            counts[t[:8]] += 1
            records[rec, t].append(
                (d, row["block"], float(row["motion"]), float(row["cue"]))
            )
    print("rows, steady rows, files", sum(counts.values()), candidates, len(stable))
    for cap in range(6):
        result = 0
        for key, batch in records.items():
            n = len(dates) * len(dates[batch[0][1]]) * counts[key[1][:8]]
            r = cap if key in stable else 5
            result += (
                max(
                    sum(
                        (p - q) * (p + q - 2 * (2 * d > offset)) for d, _, p, q in batch
                    )
                    for offset in range(1 - 2 * r, 2 * r, 2) or [0]
                )
                / n
            )
        print(cap / 10, f"{result:+.6f}")


def cross(a, b):
    x, y, z = a
    u, v, w = b
    return y * w - z * v, z * u - x * w, x * v - y * u


def project(site, sound):
    lean, az = map(radians, map(float, (site["lean"], site["toward"])))
    up = (sin(lean) * cos(az), sin(lean) * sin(az), cos(lean))
    side = cross(up, (1, 0, 0))
    forward = cross(side, up)
    for p in sound:
        if float(p["agree"]) > 0.65:
            v = [float(p[k]) for k in ("x", "y", "up")]
            xy = sum(z * complex(x, y) for z, x, y in zip(v, forward, side))
            yield float(p["second"]), degrees(phase(xy)) - float(site["north"])


def windows(points, nav, clock):
    positions = {
        float(x["second"]): complex(float(x["north"]), float(x["east"])) for x in nav
    }
    times = sorted(positions)
    shift = clock + 0.4 * max(30, float(nav[0]["length"])) / max(
        2, float(nav[0]["knots"]) * 0.514
    )
    minutes = defaultdict(list)
    for t, h in points:
        q = t - shift
        for a, b in itertools.pairwise(times):
            if a <= q < b and b - a <= 180:
                z = (positions[a] * (b - q) + positions[b] * (q - a)) / (b - a)
                minutes[int(t // 60)].append((t, h, z))
                break
    for j in sorted(minutes):
        left, right = minutes[j], minutes.get(j + 1, [])
        if any(
            len(part) < 8 or part[0][0] > 60 * k + 10 or part[-1][0] < 60 * k + 50
            for k, part in ((j, left), (j + 1, right))
        ):
            continue
        rows = left + right
        if any(b[0] - a[0] > 15 for a, b in itertools.pairwise(rows)):
            continue
        if min(abs(z) for _, _, z in rows) < 3000 or any(
            abs(degrees(phase(z / w))) > 5 for _, _, z in rows for _, _, w in rows
        ):
            continue

        def angle(x):
            return degrees(phase(complex(cos(radians(x)), sin(radians(x)))))

        errors = [angle(h - degrees(phase(z))) for _, h, z in rows]
        if max(map(abs, errors)) > 15:
            continue
        heard = [angle(h - left[0][1]) for _, h, _ in rows]
        yield (
            j,
            tuple(
                median(xs[len(left) :]) - median(xs[: len(left)])
                for xs in (heard, errors)
            ),
        )


def navigation(recs):
    sites = {r["recorder"]: r for r in read("recorders.csv")}
    clocks = {
        r["recorder"]: float(r["clock"])
        for r in read("ships.csv")
        if r["recorder"] in recs
    }
    moves = list(read("moved.csv"))
    nav, sounds = defaultdict(list), defaultdict(list)
    for name, panel in (("passed", nav), ("heard", sounds)):
        for r in read(f"ships-{name}.csv.gz"):
            if r["recorder"] in recs:
                panel[r["recorder"], r["recording"]].append(r)
    totals = Counter()
    for rec, t in sorted(nav.keys() & sounds.keys()):
        changes = [r for r in moves if r["recorder"] == rec and r["from"] <= t]
        site = sites[rec] | max(changes, key=lambda r: r["from"], default={})
        points = sorted(project(site, sounds[rec, t]))
        runs = [
            dict(windows(points, nav[rec, t], clocks[rec] + offset))
            for offset in (-15, 0, 15)
        ]
        for j in set.intersection(*(set(r) for r in runs)):
            x, y = zip(*(r[j] for r in runs))
            stable = max(map(abs, x)) <= 0.4
            large = all(v > 0.4 for v in y) or all(v < -0.4 for v in y)
            totals[stable, large] += 1
            if stable and large:
                print(rec, t, j, *(round(v, 5) for v in y))
    print(totals)


if __name__ == "__main__":
    check(MANIFEST, "a4afe09a8b4694c33eee2132b6512c61edca43c635b4550a63efd4d9bf4ebf71")
    check(SHEET, "be046faf619503736b839de20c114e9aab3fe2cd0d48ebe763e981f2455c0ec5")
    recs = set()
    for line in MANIFEST.read_text().splitlines():
        digest, name = line.split()
        check(DATA / name, digest)
        if name.startswith("whales/"):
            recs.add(name.split("/")[1].split(".")[0])
    recount(recs)
    navigation(recs)
