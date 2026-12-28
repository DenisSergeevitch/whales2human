"""Look for AR40 calibration opportunities without distributing its track."""
from array import array
from collections import defaultdict
import csv
from datetime import datetime, timedelta
from hashlib import sha256
from io import BytesIO, TextIOWrapper
from itertools import combinations, groupby
from pathlib import Path
import re
from statistics import median
import sys
import tarfile

import numpy as np
from pypdf import PdfReader

DROP = datetime(2019, 10, 28, 14, 58)
R = 6_371_000.
DAY = 86400


def checked(data, digest):
    if sha256(data).hexdigest() != digest:
        raise ValueError("Unexpected source bytes")
    return data


def references(folder):
    pdf = checked((folder / "AR040.pdf").read_bytes(),
                  "c0d1975405c129c4509dba5b21d8524d25b9e1406887fb533e12c5d01258aa87")
    # Table 2, page 6. Read decimal arcminutes as in T-3314.
    page = PdfReader(BytesIO(pdf)).pages[5].extract_text()
    row, = [s for s in page.splitlines() if s.startswith("BLE")]
    assert DROP.strftime("%Y-%m-%d %H:%M") in row
    pairs = re.findall(r"(\d+)°\s*(\d+\.\d+)’\s*([NW])", row)
    assert "".join(k for _, _, k in pairs) == "NWNW"
    a, b, c, d = [(int(g)+float(m)/60) * (1 if k == "N" else -1) for g, m, k in pairs]
    return (a, b), (c, d)


def windows(folder):
    data = checked((folder / "windows.csv").read_bytes(),
                   "4a0d351c60d878d5cbab48e49138775f3eb6fe21816f0b52f0b7792c1fb20d49")
    out = []
    for r in csv.DictReader(data.decode().splitlines()):
        t = datetime.strptime(r["A"], "%Y%m%dT%H%M%SZ") + timedelta(seconds=60*int(r["minute"])-51)
        assert t.strftime("%Y-%m-%dT%H:%M:%SZ") == r["start_utc"]
        out.append((int((t-DROP).total_seconds()), (r["A"], r["B"]), bool(r["d_ms"])))
    assert len(out) == 570 and sum(w[2] for w in out) == 141
    return sorted(out)


def read_product(folder, bath=False):
    # Read just one member as text. Never extract the archive to disk.
    if bath:
        name, member = "bath", "609422/data/AR40_136173_dp.geoCSV"
        digest = "22047a25a2aa6acb40088dd64d9ae7064030b90490ad4f0ee11d355ce2a31ab9"
    else:
        name, member = "nav", "611086/data/AR40_bestres.geoCSV"
        digest = "30caf6ccb9e0b9d3dc6757b614d1da0faf120ba2bf461c13b587716dc7873528"
    with tarfile.open(folder / ("AR40_" + name + ".tar.gz")) as ar:
        raw = checked(ar.extractfile("AR40/" + member).read(), digest)
    table = (s for s in TextIOWrapper(BytesIO(raw), encoding="utf-8") if not s.startswith("#"))
    rows = csv.reader(table)
    assert next(rows)[:3] == ["iso_time", "ship_longitude", "ship_latitude"]
    ts, lat, lon, depth = (array("d") for _ in range(4))
    for total, row in enumerate(rows, 1):
        if bath:
            if row[4] != "0" or not row[3] or not 0 < float(row[3]) < float("inf"):
                continue
            depth.append(float(row[3]))
        elif row[3] not in {"1", "2", "4", "5"}:
            continue
        ts.append((datetime.fromisoformat(row[0].removesuffix("Z")) - DROP).total_seconds())
        lon.append(float(row[1] or "nan"))
        lat.append(float(row[2] or "nan"))
    ts, lat, lon = map(np.asarray, (ts, lat, lon))
    keep = np.flatnonzero((abs(lat) <= 90) & (abs(lon) <= 180))
    if not bath:
        _, indices = np.unique(ts[keep], return_index=True)
        keep = keep[indices]
    print(name, "read", total, "excluded", total-len(keep), "retained", len(keep))
    return ts[keep], lat[keep], lon[keep], np.asarray(depth)[keep] if bath else None


def geometry(data, centre):
    _, lat, lon, _ = data
    phi = np.radians(centre[0])
    dy = np.radians(lat - centre[0])
    dl = np.radians(lon - centre[1])
    dx = dl * np.cos(phi + dy/2)
    dist = R * np.hypot(dx, dy)
    bearing = np.degrees(np.arctan2(dx, dy)) % 360
    arc = np.sin(dy/2)**2 + np.cos(phi)*np.cos(phi + dy)*np.sin(dl/2)**2
    gc = 2 * R * np.arcsin(np.sqrt(arc))
    for cutoff in (500, 1000, 5000, 10000):
        assert np.array_equal(dist <= cutoff, gc <= cutoff)
    assert np.array_equal(dist >= 500, gc >= 500)
    return dist, bearing


def stamp(t):
    return (DROP + timedelta(seconds=float(t))).strftime("%Y-%m-%dT%H:%M:%S")


def describe(nav, dist, bath, bd):
    ts, bt, z = nav[0], bath[0], bath[3]
    for label, left, right in [("before24h", -DAY, 0), ("after24h", 0, DAY),
                                ("later", DAY, np.inf)]:
        for radius in (5000, 1000):
            chosen = ts[(ts >= left) & (ts < right) & (dist <= radius)]
            span = (stamp(min(chosen)), stamp(max(chosen))) if len(chosen) else ("-", "-")
            print(label, radius, "m occupied minutes", len(np.unique(chosen//60)), *span)
        v = z[(bt >= left) & (bt < right) & (bd <= 500)]
        stats = f"{min(v):.2f} {median(v):.2f} {max(v):.2f}" if len(v) else "-"
        print(label, "within 500 m, soundings", len(v), "min median max m", stats)


def spread(angles):
    return max((abs((b-a+180) % 360 - 180) for a, b in combinations(angles, 2)), default=0.)


def enough(angles):
    return len(angles) >= 3 and spread(angles) >= 90


def check_bins(rows, ts, shift):
    # Independently assign fixes to nonoverlapping windows by integer second.
    starts = np.array([r[0]+shift for r in rows])
    assert np.all(np.diff(starts) >= 60)
    seconds = np.floor(ts).astype(np.int64)
    bins = np.searchsorted(starts, seconds, side="right") - 1
    members = defaultdict(list)
    for k in np.flatnonzero((bins >= 0) & (seconds < starts[bins]+60)):
        members[starts[bins[k]]].append(k)
    out = {}
    for t, group in members.items():
        if len({seconds[k] for k in group}) >= 50:
            best = min(group, key=lambda k: (abs(ts[k]-(t+30)), ts[k]))
            if abs(ts[best]-(t+30)) <= 1:
                out[t] = best
    return out


def screen(label, rows, nav, geo, outer=5000, shift=0, detailed=False):
    ts = nav[0]
    d, az = geo
    by_day = defaultdict(list)
    times = []
    nearest = np.inf
    valid = 0
    compare = check_bins(rows, ts, shift)
    for t, pair, _ in rows:
        t += shift
        day = stamp(t)[:10]
        left, right = ts.searchsorted([t, t+60])
        sec = ts[left:right].astype(np.float64)
        ok = False
        if len(sec):
            offset = abs(sec-t-30)
            j = left + offset.argmin()
            ok = len(np.unique(np.floor(sec))) >= 50 and offset.min() <= 1
        assert (j if ok else None) == compare.get(t)
        if ok:
            nearest = min(nearest, d[j])
            valid += 1
        hit = ok and t >= 0 and 500 <= d[j] <= outer
        by_day[day].append((pair, ok, az[j] if hit else None))
        if hit:
            times.append(t)
    passed = False
    for day, group in sorted(by_day.items()):
        angles = {}
        for pair, _, angle in group:
            if angle is not None:
                angles.setdefault(pair, angle)
        passed |= enough(angles.values())
        if detailed:
            covered = sum(ok for _, ok, _ in group)
            hits = sum(a is not None for _, _, a in group)
            print(day, len(group), covered, len(group)-covered, covered-hits, hits,
                  len(angles), f"{spread(angles.values()):.2f}", enough(angles.values()))
    print(label, "windows", len(rows), "covered", valid, "eligible", len(times),
          "nearest_m", f"{nearest:.1f}", "pass", passed)
    if label == "ship only":
        for _, run in groupby(enumerate(times), key=lambda p: p[1]-60*p[0]):
            block = [v for _, v in run]
            print("eligible UTC starts, first and last", stamp(block[0]), stamp(block[-1]))
    elif detailed and times:
        print("eligible UTC starts", *map(stamp, times))


def main(folder):
    assert enough([352, 82, 5]) and not enough([10, 10, 10]) and not enough([0, 180])
    release, bottom = references(folder)
    paired = windows(folder)
    nav, bath = read_product(folder), read_product(folder, True)
    dropgeo = geometry(nav, release)
    primary = geometry(nav, bottom)
    control = dropgeo[0][(nav[0] >= -60) & (nav[0] < 120)]
    if not len(control) or min(control) > 500:
        print("Drop control failed, abstain")
        return
    print(f"Drop control nearest_m {min(control):.2f}")
    describe(nav, primary[0], bath, geometry(bath, bottom)[0])
    print("UTC_day total covered missing other eligible groups span_deg pass")
    screen("paired", paired, nav, primary, detailed=True)
    screen("contrasts", [r for r in paired if r[2]], nav, primary, detailed=True)
    blocks = [(t, (t + DROP.minute*60)//600, False) for t in range(0, DAY, 60)]
    screen("ship only", blocks, nav, primary, detailed=True)
    screen("release centre", paired, nav, dropgeo)
    screen("10km", paired, nav, primary, outer=10000)
    for offset in (-60, 60):
        screen(f"shift {offset}", paired, nav, primary, shift=offset)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
