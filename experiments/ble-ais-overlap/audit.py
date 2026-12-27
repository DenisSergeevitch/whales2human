"""Audit joint BLE instrument time and vessel opportunities. Python 3.12."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import datetime
import gzip
import hashlib
from math import atan2, cos, degrees, hypot, isfinite, radians
from pathlib import Path
import sys
from zipfile import ZipFile

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from headers import DAYS, HZ, inventory

EPOCH = datetime(2019, 11, 11)
DAY = 86400
LIMIT = 2 * DAY
STREAMS = {
    ("384", DAYS[0]): "2be9b67b6c24f724f24ba40ad83d468b0bd216ea3a0b2e133d4ac90a6e8d22cb",
    ("705", DAYS[0]): "08c0f576b6b8ba6d51dcba647fe040b2296ec7a7bdcd763441c6550642d1e56c",
    ("384", DAYS[1]): "aa75092c4e3d941de50c9680a5552a9167c04061d621aa669280e4166d2acf1a",
    ("705", DAYS[1]): "468704be8f6ab45dad35bf628b2729196309475cf6306e55386ca1295c5587f6",
}
TABLES = {
    "recorders.csv": "5c5d41b30872180a477bbbc8db9d0e9bf4c495c75f937faf2fc815b2bcb0b12e",
    "ships-passed.csv.gz": "a14f05c1e1d9232e36d8601052a5b3745b5564b7e90b00bc1cbfdc77d6bb9b10",
}
ARCHIVES = [
    ("AIS_2019_11_11.zip", 287179040, "0d4cf989f602910a21a55446254d1b95123a0886a18348b9583e1bd6bbbf4aa2"),
    ("AIS_2019_11_12.zip", 291198434, "0e3521bf56946789bb1df364617cbc2a9ad48be53ad868dc7659ce4673f7830f"),
]


def verify(path, digest):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != digest:
            raise ValueError("Digest mismatch for " + path.name)


def clocks(cache):
    out = defaultdict(list)
    print("file start dates UTC | instrument | files | total seconds before clipping")
    for (rec, date), pin in STREAMS.items():
        files, digest = inventory(cache, rec, date)
        if digest != pin:
            raise ValueError("File list or header changed")
        print(date, rec, len(files), sum(files.values()) / HZ)
        for start, length in files.items():
            sec = int((datetime.strptime(start, "%Y%m%dT%H%M%SZ") - EPOCH).total_seconds())
            out[rec].append((sec * HZ, sec * HZ + length))
    return out


def union_length(spans):
    total = end = 0
    for a, b in sorted(spans):
        total += max(0, b - max(a, end))
        end = max(b, end)
    return total


def midpoints(a, b):
    # End is excluded in the signal, allowed as the right boundary of a window.
    return range((a + HZ - 1) // HZ + 30, b // HZ - 30 + 1)


def schedule(streams, shift):
    def clip(rec, dt):
        spans = [(max(0, a + dt * HZ), min(b + dt * HZ, LIMIT * HZ))
                 for a, b in streams[rec]]
        assert all(a < b for a, b in spans)
        assert union_length(spans) == sum(b - a for a, b in spans)
        return spans

    A, B = clip("384", shift), clip("705", 0)
    pairs = sorted((max(a, c), min(b, d)) for a, b in A for c, d in B
                   if max(a, c) < min(b, d))
    total = sum(b - a for a, b in pairs)
    assert total == union_length(A) + union_length(B) - union_length(A + B)
    slots = {t: j for j, (a, b) in enumerate(pairs) for t in midpoints(a, b)}
    assert len(slots) == sum(len(midpoints(a, b)) for a, b in pairs)
    print("A shift s | UTC | joint pairs | joint seconds | pairs >=60s | starts | disjoint")
    for j, day in enumerate(DAYS):
        # No common pair in this inventory straddles the intervening midnight.
        part = [(a, b) for a, b in pairs if a // (DAY * HZ) == j]
        assert all(b <= (j + 1) * DAY * HZ for _, b in part)
        n = [len(midpoints(a, b)) for a, b in part]
        print(shift, day, len(n), sum(b-a for a, b in part) / HZ, sum(bool(k) for k in n),
              sum(n), sum((k + 59) // 60 for k in n))
    print(shift, "both", len(pairs), total / HZ, len(set(slots.values())), len(slots),
          sum((len(midpoints(a, b)) + 59) // 60 for a, b in pairs))
    return slots


def number(s):
    try:
        return float(s)
    except ValueError:
        return float("nan")


def read_reference(folder):
    for name, digest in TABLES.items():
        verify(folder / name, digest)
    with (folder / "recorders.csv").open(encoding="utf-8", newline="") as f:
        a, = (r for r in csv.DictReader(f) if r["recorder"] == "BLE2018-384")
    with gzip.open(folder / "ships-passed.csv.gz", "rt", encoding="utf-8", newline="") as f:
        lengths = {number(r["length"]) for r in csv.DictReader(f)
                   if r["recorder"].startswith("BLE")}
    return float(a["latitude"]), float(a["longitude"]), {x for x in lengths if isfinite(x)}


@dataclass(frozen=True)
class Point:
    e: float
    n: float
    speed: float
    length: float
    prior_name: bool


def load_ais(cache, lat, lon):
    rows = defaultdict(dict)
    scale = 6371000 * cos(radians(lat))
    print("date | AIS rows | in 10km | invalid id/time | duplicates | kept | vessels")
    for j, (name, size, pin) in enumerate(ARCHIVES):
        path = cache / name
        if path.stat().st_size != size:
            raise ValueError("Unexpected AIS archive size")
        verify(path, pin)
        seen = set()
        near = bad = dup = kept = 0
        with ZipFile(path) as z:
            member, = z.namelist()
            assert member.endswith(".csv")
            with z.open(member) as f:  # read to EOF to check ZIP CRC
                fields = next(f).decode("utf-8-sig").strip().split(",")
                assert fields[:5] == ["MMSI", "BaseDateTime", "LAT", "LON", "SOG"]
                ni, li = fields.index("VesselName"), fields.index("Length")
                for i, line in enumerate(f, 1):
                    # Four unquoted leading fields in this release. Decode the
                    # other fields using a CSV parser only inside the radius.
                    key, stamp, y, x, _ = line.split(b",", 4)
                    n = 6371000 * radians(float(y) - lat)
                    if abs(n) > 10000:
                        continue
                    e = scale * radians(float(x) - lon)
                    if not hypot(e, n) <= 10000:
                        continue
                    near += 1
                    try:
                        t = (datetime.fromisoformat(stamp.decode("ascii")) - EPOCH).total_seconds()
                    except (TypeError, ValueError):
                        t = -1
                    if not (len(key) == 9 and key.isdigit() and int(key) > 0
                            and j * DAY <= t < (j + 1) * DAY):
                        bad += 1
                        continue
                    if t in rows[key]:
                        dup += 1
                        continue
                    row = next(csv.reader([line.decode("latin1")]))
                    assert len(row) == len(fields)
                    rows[key][t] = Point(e, n, number(row[4]), number(row[li]),
                                         "ARMSTRONG" in row[ni].upper())
                    kept += 1
                    seen.add(key)
        assert near == bad + dup + kept
        print(DAYS[j], i, near, bad, dup, kept, len(seen), flush=True)
    print("both days kept", sum(map(len, rows.values())), "vessels", len(rows))
    return rows


def brackets(ships, slots, gap=120, lag=0):
    times = sorted(slots)
    out = defaultdict(dict)
    for key, points in ships.items():
        track = sorted((t + lag, pt) for t, pt in points.items() if 0 <= t + lag < LIMIT)
        for (a, p), (b, q) in zip(track, track[1:]):
            if b - a > gap:
                continue
            for t in times[bisect_left(times, a):bisect_right(times, b)]:
                w = (t - a) / (b - a)
                e, n = p.e + w * (q.e - p.e), p.n + w * (q.n - p.n)
                out[t].setdefault(key, (e, n, p, q))  # earlier bracket wins
    return out


def screen(ships, slots, lengths, gap=120, outer=5000, lag=0):
    counts = Counter()
    keep = {}
    for t, vessels in sorted(brackets(ships, slots, gap, lag).items()):
        for key, (e, n, p, q) in vessels.items():
            counts["bracketed"] += 1
            if not 500 <= hypot(e, n) <= outer:
                continue
            counts["radius"] += 1
            if any(k != key and hypot(v[0], v[1]) <= 5000 for k, v in vessels.items()):
                counts["other"] += 1
            elif not all(3 <= r.speed <= 40 and isfinite(r.length) and r.length >= 30
                         for r in (p, q)):
                counts["size_speed"] += 1
            elif any(abs(r.length - old) <= 1 for r in (p, q) for old in lengths):
                counts["similar"] += 1
            elif p.prior_name or q.prior_name:
                counts["prior"] += 1
            else:
                counts["pass"] += 1
                keep.setdefault((key, slots[t]), (t, e, n))
    assert counts["radius"] == sum(counts[k] for k in
                                   ["other", "size_speed", "similar", "prior", "pass"])
    return counts, keep


def models(path):
    # Read the two literal arrays from T-3426. Never execute external code.
    import ast
    verify(path, "470843cf5d380c8aa4dcd90deb4b748cebce8a72fcc7f7694e2532533c8875cc")
    xy = {}
    for stmt in ast.parse(path.read_bytes()).body:
        if isinstance(stmt, ast.Assign) and isinstance(stmt.targets[0], ast.Name):
            name = stmt.targets[0].id
            if name in ("C", "D"):
                xy[name] = ast.literal_eval(stmt.value.args[0])
    return xy["C"], xy["D"]


def difference(a, b):
    return abs((a - b + 180) % 360 - 180)


def summarize(label, counts, kept, path):
    sector = separated = both = 0
    if kept:
        offsets = models(path)
        for _, e, n in kept.values():
            alt = difference(degrees(atan2(e, n)), 168.36) >= 90
            bearings = [degrees(atan2(e-x, n-y)) for x, y in offsets]
            resolved = difference(*bearings) >= 1
            sector += alt
            separated += resolved
            both += alt and resolved
    print(label, *(counts[k] for k in ("bracketed", "radius", "other", "size_speed",
                                       "similar", "prior", "pass")), len(kept),
          len({k for k, _ in kept}), len({t // DAY for t, _, _ in kept.values()}),
          len({j for _, j in kept}), sector, separated, both)


def controls():
    assert list(midpoints(0, 60 * HZ)) == [30]
    assert not midpoints(1, 60 * HZ)
    assert difference(179, -179) == 2
    p = Point(0, 500, 3, 30, False)
    q = Point(0, 5000, 40, 32, False)
    slots = {30: 0, 90: 0, 150: 1}
    one = {1: {30: p, 150: q}}
    hits, kept = screen(one, slots, set())
    assert hits["pass"] == 3 and len(kept) == 2 and kept[1, 0][0] == 30
    assert brackets(one, slots)[90][1][1] == 2750
    assert not brackets(one, slots, 119)
    assert not brackets(one, slots, lag=3600)
    assert screen(one, slots, {33})[0]["similar"] == 3
    assert screen({**one, 2: one[1]}, slots, set())[0]["other"] == 6
    assert brackets({1: {30: p, 90: p, 150: q}}, slots)[90][1][-1] == p
    print("synthetic window, wrap, inclusivity, interpolation, censoring and tie checks passed")


def main(cache, folder, geometry):
    controls()
    streams = clocks(cache)
    schedules = {s: schedule(streams, s) for s in (-51, -58, -44)}
    lat, lon, old = read_reference(folder)
    print("distinct BLE exclusion lengths", len(old))
    ships = load_ais(cache, lat, lon)
    print("test | bracketed | radius | reject-other | size/speed | length-match | name |"
          " kept | vessel-pairs | vessels | dates | pairs | sector | separated | both")
    for label, shift, kwargs in [
        ("primary", -51, {}),
        ("A-58", -58, {}),
        ("A-44", -44, {}),
        ("90s", -51, dict(gap=90)),
        ("180s", -51, dict(gap=180)),
        ("3km", -51, dict(outer=3000)),
        ("7km", -51, dict(outer=7000)),
        ("+1h", -51, dict(lag=3600)),
    ]:
        summarize(label, *screen(ships, schedules[shift], old, **kwargs), geometry)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
