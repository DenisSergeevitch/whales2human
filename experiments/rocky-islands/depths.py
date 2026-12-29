#!/usr/bin/env python3
"""How deep the water is at each recorder, and how steep the ground, from soundings of ships.

    python3 depths.py depths.csv > depths.txt                  the middle of all passes for each recorder, beside what NOAA lists
    python3 depths.py read recorders.csv FILES > depths.csv    reads the soundings again (FILES: names in the bucket, one a line)

The soundings are the .fbt files that go with the multibeam surveys of NOAA's archive (public bucket noaa-dcdb-bathymetry-pds). Of each file the soundings within 250 m of the recorder are taken, 200 or more, and a plane is laid through them:
its height at the recorder is the depth, its tilt the slope. Only where the ground lies is read here, never how strongly it answers.
"""
import csv, math, struct, sys, time, urllib.parse, urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
import numpy as np

BUCKET, NEAR, LEAST = "https://noaa-dcdb-bathymetry-pds.s3.amazonaws.com/", 250., 200


def pings(y):
    """Longitude, latitude, heading and of each beam depth, distance across and along the ship's way, and whether it is good (MB-System's fast bathymetry, old and new)."""
    i = 0
    while i + 44 < len(y):
        f = y[i:i + 2]
        if f in (b"cc", b"##"): i += 130; continue
        if f in (b"V4", b"V5"): _, lon, lat, sonar, _, heading = struct.unpack(">5df", y[i + 2:i + 46]); n, amp, side = struct.unpack(">3h", y[i + 70:i + 76]); down, out = struct.unpack(">2f", y[i + 78:i + 86]); j = i + 90; bad = np.frombuffer(y, "u1", n, j) & 1
        elif f in (b"nn", b"dd", b"ee", b"DD"): h = struct.unpack(">22h", y[i:i + 44]); u = lambda v: v & 0xFFFF; lon, lat, heading, sonar = u(h[6]) / 60 + u(h[7]) / 6e5, u(h[8]) / 60 + u(h[9]) / 6e5 - 90, u(h[10]) * .0055, 0.; n, amp, side = h[12:15]; down, out = h[15] / 1e3, h[16] / 1e3; j = i + 44; bad = np.frombuffer(y, "u1", n, j) != 0
        else: raise ValueError(f"unknown record {f!r} at {i}")
        z, across, along = (np.frombuffer(y, ">i2", n, j + n + 2 * n * k) * (down if k == 0 else out) + (sonar if k == 0 else 0.) for k in range(3)); i = j + 7 * n + 2 * amp + 6 * side; yield lon, lat, heading, z, across, along, bad == 0


def plane(y, lat, lon):
    """Soundings near a spot: their number, depth and slope of the plane through them."""
    P = []; kx = 111320 * math.cos(math.radians(lat))
    for a, b, heading, z, x, l, good in pings(y):
        e, n = ((a - lon + 180) % 360 - 180) * kx, (b - lat) * 110574
        if e * e + n * n > 9e7: continue
        s, c = math.sin(math.radians(heading)), math.cos(math.radians(heading)); X, Y = e + x * c + l * s, n - x * s + l * c; k = (np.hypot(X, Y) < NEAR) & (z > 10) & good; P += zip(X[k], Y[k], z[k])
    if len(P) < LEAST: return len(P), None, None
    P = np.array(P); q = np.linalg.lstsq(np.c_[P[:, :2], np.ones(len(P))], P[:, 2], rcond=None)[0]; return len(P), float(q[2]), math.degrees(math.atan(math.hypot(q[0], q[1])))


def fetch(name):
    for wait in (1, 2, 4, 0):
        try: return urllib.request.urlopen(BUCKET + urllib.parse.quote(name), timeout=120).read()
        except OSError: time.sleep(wait) if wait else sys.exit(f"cannot read {name}")


def read(recorders, files):
    R = list(csv.DictReader(open(recorders))); o = csv.writer(sys.stdout, lineterminator="\n"); o.writerow("recorder listed_m file bytes soundings depth_m slope".split())
    def one(name): y = fetch(name); return [(r["deployment"], r["listed_m"], name, len(y), n, round(z), round(s, 1)) for r in R for n, z, s in [plane(y, float(r["lat"]), float(r["lon"]))] if z is not None]
    with ThreadPoolExecutor(6) as pool: o.writerows(sorted(v for x in pool.map(one, [f.strip() for f in open(files) if f.strip()]) for v in x))


if __name__ == "__main__":
    if sys.argv[1] == "read": read(*sys.argv[2:4]); sys.exit()
    D = defaultdict(list); [D[r["recorder"], int(r["listed_m"])].append((int(r["depth_m"]), float(r["slope"]))) for r in csv.DictReader(open(sys.argv[1]))]; far = 0
    for (d, listed), v in sorted(D.items()): z = int(round(np.median([a for a, _ in v]))); far += abs(z - listed) > 100; print(f"{d:13s} listed {listed:5d} m, ships {z:5d} m from {len(v)} files ({min(a for a, _ in v)} to {max(a for a, _ in v)}), slope {np.median([b for _, b in v]):4.1f} degrees" + ("   more than 100 m apart" if abs(z - listed) > 100 else ""))
    print(f"{far} of {len(D)} recorders more than 100 m apart")
