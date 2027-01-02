"""Recount via integer-degree buckets and compare the sole hit with T-2827."""

import csv
import gzip
import hashlib
import itertools
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent
DATA = ROOT.parent / "whale-minutes"


def table(path):
    with gzip.open(path, "rt") if path.suffix == ".gz" else path.open() as f:
        return list(csv.DictReader(f))


def gap(a, b):
    return min(abs(a - b), 3600 - abs(a - b))


def separate(times):
    unique = []
    for t in sorted(times):
        if not unique or t >= unique[-1] + 0.2:
            unique.append(t)
    return unique


def history(events, onset, a):
    buckets = defaultdict(list)
    for t, bearing in events:
        if onset - 40.1 <= t < onset - 10.1 and gap(a, bearing) > 150:
            for k in range(bearing // 10 - 5, bearing // 10 + 7):
                if abs(bearing - 10 * k) < 60:
                    buckets[(k + 180) % 360 - 180].append(t)
    found, taken = [], []
    for c in sorted(buckets, key=lambda x: (-len(buckets[x]), x)):
        if len(buckets[c]) < 30:
            break
        if any(gap(10 * c, x) < 130 for x in taken):
            continue
        taken.append(10 * c)
        series = separate(buckets[c])
        good = sum(0.25 < right - left < 1.6 for left, right in itertools.pairwise(series))
        if (
            len(series) >= 30
            and good >= 20
            and series[-2] >= onset - 13.1
            and gap(10 * c, a) >= 300
        ):
            found.append((len(series), 10 * c))
    return found


def recount(folder):
    calendar = {(r["recorder"], r["day"]): r["kind"] for r in table(DATA / "days.csv")}
    census = Counter()
    pairs = []
    for year in ("2022", "2023", "2024"):
        rec = {r["recording"]: r for r in table(DATA / f"recordings/{year}.csv.gz")}
        first = {}
        for r in table(DATA / f"slow/{year}.csv.gz"):
            key = r["recording"]
            if key not in first or float(first[key]["begin"]) > float(r["begin"]):
                first[key] = r
        detections = defaultdict(list)
        query = """SELECT recording, second, bearing, loud, alike, x, y, up
                   FROM read_parquet(?) WHERE recording IN (SELECT unnest(?))"""
        for key, t, angle, loud, alike, x, y, z in duckdb.execute(
            query, [str(folder / f"{year}.parquet"), list(first)]
        ).fetchall():
            if round(loud, 1) <= 11.8 or round(alike, 2) <= 0.4:
                continue
            if abs(math.hypot(round(x, 3), round(y, 3), round(z, 3)) - 1) < 0.12:
                detections[key].append((t, round(10 * angle)))
        bouts = table(ROOT.parent / f"slow-listeners/{year}-bouts.csv")
        for key, r in sorted(first.items()):
            census["files"] += 1
            u = float(r["begin"])
            if (
                float(rec[key]["fit"] or 0) < 70
                or u < 40.1
                or float(rec[key]["seconds"]) < u + 3.6
                or calendar.get((year, key[:8])) == "other"
            ):
                continue
            events = detections[key]
            centres = history(events, u, round(10 * float(r["bearing"])))
            census[len(centres)] += 1
            for other in centres[1:]:
                if gap(other[1], centres[0][1]) >= 300:
                    if centres[0][0] != other[0]:
                        pair = sorted([centres[0], other])
                        series = [
                            [time for time, aim in events if gap(aim, c) < 60] for _, c in pair
                        ]
                        windows = [
                            [
                                separate(t for t in track if offset <= t - u < offset + 3)
                                for track in series
                            ]
                            for offset in (-9.4, -4.4, -3.1, 0.6)
                        ]
                        counts = [[len(v) for v in w] for w in windows]
                        hit = [
                            b >= pair[0][0] / 10 + 1 and c <= pair[1][0] / 10 - 1 for b, c in counts
                        ]
                        matches = [
                            v
                            for v in bouts
                            if v["recording"].endswith("." + key)
                            and abs(float(v["begin"]) - u) <= 0.05
                        ]
                        print(key, pair, counts, hit, "T-2038", [v["begin"] for v in matches])
                        assert len(matches) == 1
                        pairs.append((key, u, pair, counts))
                        if hit[-1]:
                            trace(key, u, windows)
                    break
    print(census)
    return pairs


def trace(key, u, windows):
    # Post hoc correspondence by shared detections, never by raw bearing across frames.
    for r in table(ROOT.parent / "slow-click-beat/trains-2023.csv.gz"):
        first = float(r["slow_clicks"].split()[0])
        if r["recording"].endswith("." + key) and abs(first - u) <= 0.05:
            track = list(map(float, r["hunting_clicks"].split()))
            matched = [
                sum(
                    any(abs(s - time) <= 0.001 for s in track)
                    for i in [1, 3]
                    for time in windows[i][j]
                )
                for j in [0, 1]
            ]
            delays = [
                min(abs(s - time) for s in track)
                for i in [1, 3]
                for time in windows[i][int(r["case"])]
            ]
            print(
                "Assigned track marks",
                len(delays),
                "maximum discrepancy ms",
                round(1000 * max(delays), 1),
            )
            recent, after = [
                sum(start <= time - u < start + 3 for time in track) for start in [-3.1, 0.6]
            ]
            before = max(x for x in track if x < first)
            following = min(x for x in track if x >= first)
            print(
                "T-2827",
                r["case"],
                first,
                "matches B,C",
                matched,
                "recent, after",
                recent,
                after,
                "bracketing gap",
                round(following - before, 4),
            )
            assert (matched, recent, after) == {"0": ([14, 0], 8, 8), "1": ([0, 7], 6, 1)}[
                r["case"]
            ]


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    for pin in ("inputs.sha256", "overlap.sha256"):
        for line in (ROOT / pin).read_text().splitlines():
            sha, name = line.split()
            f = (folder if name.endswith(".parquet") else ROOT) / name
            if hashlib.sha256(f.read_bytes()).hexdigest() != sha:
                raise ValueError(name)
    assert recount(folder) == [
        ("20220526T142110Z", 100.7, [(64, 100), (73, -1350)], [[2, 8], [0, 6], [0, 5], [4, 5]]),
        ("20230817T172138Z", 252.9, [(46, -1100), (49, -700)], [[6, 6], [6, 7], [8, 6], [8, 1]]),
        ("20240622T004124Z", 247.4, [(40, -1550), (62, 240)], [[4, 7], [3, 5], [1, 6], [0, 6]]),
    ]
