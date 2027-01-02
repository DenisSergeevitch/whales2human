"""BLE recording opportunities from public headers and AR40 GNSS. No audio frames."""
from bisect import bisect_left
from concurrent.futures import ThreadPoolExecutor
import csv
from datetime import datetime, timedelta
import gzip
from hashlib import sha256
from io import BytesIO, TextIOWrapper
import json
from math import atan2, cos, degrees, hypot, radians
from pathlib import Path
import re
import subprocess
import sys
import tarfile
from urllib.parse import urlencode

from pypdf import PdfReader

DROP = datetime(2019, 10, 28, 14, 58)
HZ = 16000
MINUTE = 60 * HZ
FULL = (0, 62 * MINUTE)
SPLIT = (47 * 60 + 27) * HZ
BUCKET = "noaa-passive-bioacoustic"
LISTS = {"384": "db2af342138c528d4caf1aac23a3a0d3d4c4f278c569112da4f9880284e47926",
         "705": "13f2a7f1db0b0e48c20ab9176a0ceef4e1a743f9cb9abb33fb6ceef14e73d356"}
COUNTS = {"384": ("BLE2018-384", "ed3d5357ed38a9100313ec22dde3f39a7c0fd5d3424cb21f1b5c4998a5c9052a"),
          "705": ("BLE2019-705", "3639180914dc70eec823d85b09b988f617b3ec14ba8476a4aa2d50190af40627")}


def checked(raw, expected):
    if sha256(raw).hexdigest() != expected:
        raise ValueError("Unexpected input digest")
    return raw


def cached(path, url, header=False):
    if path.exists():
        return path.read_bytes()
    args = ["--range", "0-41", "--max-filesize", "42", "-w", "%{http_code}"] if header else []
    raw = subprocess.check_output(["curl", "-q", "-fsS", "--retry", "3", "--max-time", "45", *args, url])
    if header:
        if len(raw) != 45 or raw[-3:] != b"206":
            raise ValueError("Expected a 42-byte partial response")
        raw = raw[:42]
    path.write_bytes(raw)
    return raw


def catalogue(folder, n, digest):
    root = f"adeon/audio/ble/adeon_ble_amar{n}.1-2-3-4.16/audio/AMAR{n}."
    params = urlencode(dict(prefix=root+"20191028", maxResults=1000,
                            fields="items(name,size,md5Hash),nextPageToken"))
    url = f"https://storage.googleapis.com/storage/v1/b/{BUCKET}/o?" + params
    page = json.loads(cached(folder / f"files{n}.json", url))
    checked(json.dumps(page, sort_keys=True, separators=(",", ":")).encode(), LISTS[n])
    assert not page.get("nextPageToken")

    def header(k):
        return cached(folder / (Path(k).stem+".bin"), f"https://storage.googleapis.com/{BUCKET}/"+k, True)

    keys = sorted(item["name"] for item in page["items"])
    assert all(re.fullmatch(re.escape(root)+r"20191028T\d{6}Z\.flac", k) for k in keys)
    files = {}
    bits = set()
    with ThreadPoolExecutor(4) as pool:
        for k, raw in zip(keys, pool.map(header, keys)):
            assert len(raw) == 42 and raw[:4] == b"fLaC" and raw[4] & 127 == 0
            assert int.from_bytes(raw[5:8], "big") == 34
            word = int.from_bytes(raw[18:26], "big")
            count = word & ((1 << 36)-1)
            assert word >> 44 == HZ and ((word >> 41) & 7)+1 == 4 and count > 0
            bits.add(1+((word >> 36) & 31))
            stamp = k[len(root):-5]
            assert stamp not in files
            files[stamp] = count
            digest.update(k.encode()+b"\0"+raw)
    print(n, len(files), "files, 4 x 16000 Hz, bits", sorted(bits),
          "duration range s", min(files.values())/HZ, max(files.values())/HZ)
    return files


def ticks(stamp, shift=0):
    t = datetime.strptime(stamp, "%Y%m%dT%H%M%SZ")
    return (int((t-DROP).total_seconds()) + shift)*HZ


def clock(t):
    return (DROP+timedelta(seconds=t/HZ)).strftime("%H:%M:%S.%f").rstrip("0").rstrip(".")


def clip(intervals, bounds=FULL):
    lo, hi = bounds
    return [(max(a, lo), min(b, hi), k) for a, b, k in intervals if a < hi and b > lo]


def schedule(files, shift):
    intervals = sorted((ticks(k, shift), ticks(k, shift)+count, k) for k, count in files.items())
    assert all(b <= c for (_, b, _), (c, _, _) in zip(intervals, intervals[1:]))
    return clip(intervals)


def pairs(A, B):
    return [(max(a, c), min(b, d), (k, j)) for a, b, k in A for c, d, j in B if a < d and c < b]


def outside(intervals, panel):
    for x, y, _ in panel:
        intervals = [(a, min(b, x), k) for a, b, k in intervals if a < x] + [
            (max(a, y), b, k) for a, b, k in intervals if b > y]
    return sorted(intervals)


def duration(intervals):
    return sum(b-a for a, b, _ in intervals)


def coverage(A, B, panel, bounds):
    x, y = bounds
    A, B = clip(A, bounds), clip(B, bounds)
    both = pairs(A, B)
    free = outside(both, panel)
    edges = sorted({x, y} | {v for a, b, _ in A+B+clip(panel, bounds) for v in (a, b)})
    totals = [0]*5
    for lo, hi in zip(edges, edges[1:]):
        a, b, p = [any(l <= lo < r for l, r, _ in stream) for stream in (A, B, panel)]
        for i, include in enumerate((a, b, a and b, not (a or b), a and b and not p)):
            totals[i] += (hi-lo)*include
    assert totals == [duration(A), duration(B), duration(both),
                      y-x-duration(A)-duration(B)+duration(both), duration(free)]
    print("seconds A B both neither both_outside", *(f"{t/HZ:.3f}" for t in totals))


def compare(cache, n, files, intervals):
    name, digest = COUNTS[n]
    raw = checked((cache/(name+".csv.gz")).read_bytes(), digest)
    rows = list(csv.DictReader(gzip.decompress(raw).decode().splitlines()))
    reported = {r["recording"]: float(r["seconds"]) for r in rows}
    assert len(reported) == len(rows)
    errors = [abs(files[k]/HZ-reported[k]) for _, _, k in intervals if k in reported]
    print(n, "in T-2986", len(errors), "of", len(intervals),
          "duration differences > 1 s", sum(d > 1 for d in errors))
    for _, _, k in intervals:
        if k not in reported:
            print("missing", k)
        elif abs(files[k]/HZ-reported[k]) > 1:
            print("duration discrepancy", k, files[k]/HZ, reported[k])


def panel_windows(nav, A, B):
    raw = checked((nav/"windows.csv").read_bytes(),
                  "4a0d351c60d878d5cbab48e49138775f3eb6fe21816f0b52f0b7792c1fb20d49")
    panel = []
    for r in csv.DictReader(raw.decode().splitlines()):
        a = ticks(r["A"], -51+60*int(r["minute"]))
        assert (DROP+timedelta(seconds=a/HZ)).strftime("%Y-%m-%dT%H:%M:%SZ") == r["start_utc"]
        panel.append((a, a+MINUTE, (r["A"], r["B"])))
    assert len(panel) == 570
    part = clip(sorted(panel))
    assert part[0][0] == SPLIT
    for a, b, key in part:
        assert b-a == MINUTE
        have = sum(y-x for x, y, k in clip(pairs(A, B), (a, b)) if k == key)
        print("panel", clock(a), "pair shortfall s", (MINUTE-have)/HZ)
    return part


def inputs(nav):
    # T-3417 centres and first valid fix per UTC timestamp. Keep the target day only.
    raw = checked((nav/"AR040.pdf").read_bytes(),
                  "c0d1975405c129c4509dba5b21d8524d25b9e1406887fb533e12c5d01258aa87")
    page = PdfReader(BytesIO(raw)).pages[5].extract_text()
    row, = [s for s in page.splitlines() if s.startswith("BLE")]
    assert DROP.strftime("%Y-%m-%d %H:%M") in row
    fields = re.findall(r"(\d+)°\s*(\d+\.\d+)’\s*([NW])", row)
    assert "".join(k for _, _, k in fields) == "NWNW"
    a, b, c, d = [(int(g)+float(m)/60) * (1 if k == "N" else -1) for g, m, k in fields]
    with tarfile.open(nav/"AR40_nav.tar.gz") as ar:
        raw = checked(ar.extractfile("AR40/611086/data/AR40_bestres.geoCSV").read(),
                      "30caf6ccb9e0b9d3dc6757b614d1da0faf120ba2bf461c13b587716dc7873528")
    lines = TextIOWrapper(BytesIO(raw), encoding="utf-8")
    rows = csv.reader(s for s in lines if s.startswith(("iso_time,", "2019-10-28T")))
    assert next(rows)[:3] == ["iso_time", "ship_longitude", "ship_latitude"]
    fixes = {}
    for row in rows:
        if row[3] in {"1", "2", "4", "5"}:
            lon, lat = [float(v or "nan") for v in row[1:3]]
            if abs(lat) <= 90 and abs(lon) <= 180:
                t = (datetime.fromisoformat(row[0].removesuffix("Z"))-DROP).total_seconds()
                if -60 <= t < FULL[1]/HZ:
                    fixes.setdefault(t*HZ, (lat, lon))
    return geometry(fixes, a, b), geometry(fixes, c, d)


def geometry(fixes, lat0, lon0):
    out = {}
    for t, (lat, lon) in sorted(fixes.items()):
        east = radians(lon-lon0)*cos(radians((lat+lat0)/2))
        north = radians(lat-lat0)
        out[t] = (6371000*hypot(east, north), degrees(atan2(east, north)) % 360)
    return list(out), out


def spread(angles):
    return max((abs((a-b+180) % 360 - 180) for a in angles for b in angles), default=0)


def describe(intervals, track):
    times, data = track
    for a, b, k in intervals:
        present = times[bisect_left(times, a):bisect_left(times, b)]
        in_range = [t for t in present if 500 <= data[t][0] <= 5000]
        occupied = len({t//HZ for t in present})
        distances = [data[t][0] for t in present]
        extent = f"{min(distances):.1f}-{max(distances):.1f}m" if present else "-"
        print(k, clock(a), clock(b), f"{(b-a)/HZ:.3f}s", "occupied UTC s", occupied,
              "fixes", len(present), extent, "in range", len(in_range),
              "span", f"{spread([data[t][1] for t in in_range]):.2f}" if in_range else "-")


def qualifying(intervals, track):
    times, data = track
    for a, b, k in intervals:
        for start in range(-(-a//HZ)*HZ, b-MINUTE+1, HZ):
            t0, t1 = bisect_left(times, start), bisect_left(times, start+MINUTE)
            if len({t//HZ for t in times[t0:t1]}) < 50:
                continue
            mid = start + MINUTE//2
            t = min(times[t0:t1], key=lambda t: abs(t-mid))
            distance, bearing = data[t]
            if abs(t-mid) <= HZ and 500 <= distance <= 5000:
                yield k, start, distance, bearing


def screen(label, intervals, track):
    first = {}
    for k, t, distance, angle in qualifying(intervals, track):
        first.setdefault(k, (t, distance, angle))
    span = spread([v[-1] for v in first.values()])
    print(label, f"{duration(intervals)/HZ:.3f}s", "groups", len(first),
          f"span {span:.2f}", "pass", len(first) >= 3 and span >= 90)
    for k, (t, d, angle) in first.items():
        print(" ", k, clock(t), f"{d:.1f}m {angle:.2f}deg")


def run(cache, nav):
    digest = sha256()
    fa, fb = [catalogue(cache, n, digest) for n in LISTS]
    print("header digest", digest.hexdigest())
    assert digest.hexdigest() == "f8b52cde43be932c13d97ea5e06966c02f4ab43dfeb69db91d3d122879db87b2"
    A, B = schedule(fa, -51), schedule(fb, 0)
    compare(cache, "384", fa, A)
    compare(cache, "705", fb, B)
    panel = panel_windows(nav, A, B)
    drop, bottom = inputs(nav)
    nearest = min(d for t, (d, _) in drop[1].items() if -60*HZ <= t < 120*HZ)
    print(f"release control {nearest:.2f}m")
    assert nearest <= 500
    known = list(qualifying(panel, bottom))
    assert len(known) == 3 and len({r[0] for r in known}) == 1
    print("T-3417 qualifying panel starts", *[clock(t) for _, t, _, _ in known])
    both = pairs(A, B)
    describe(A+B+both, bottom)
    for label, bounds in [("full", FULL), ("early", (0, SPLIT)), ("late", (SPLIT, FULL[1]))]:
        print(label)
        coverage(A, B, panel, bounds)
        for name, intervals in [("AB", both), ("A", A), ("B", B)]:
            screen(name, clip(intervals, bounds), bottom)
    screen("outside", outside(both, panel), bottom)
    screen("release", both, drop)
    for da, db in [(-52, 0), (-50, 0), (0, 0), (-111, -60), (9, 60)]:
        aa, bb = schedule(fa, da), schedule(fb, db)
        coverage(aa, bb, panel, FULL)
        screen(f"A{da:+} B{db:+}", pairs(aa, bb), bottom)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Input verification requires assertions")
    assert spread([359, 2]) == 3 and spread([0, 270]) == 90
    assert not pairs([(0, 3, "a")], [(3, 6, "b")])
    short = [(0, MINUTE-1, "a")]
    assert duration(short) == MINUTE-1 and not list(qualifying(short, ([], {})))
    run(*map(Path, sys.argv[1:]))
