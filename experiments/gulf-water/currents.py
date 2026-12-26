"""Currents of NOAA's Gulf of Maine model (GoMOFS) at five recorders, every three hours of every fourth day of 2025. Nothing here knows of whales.

    python3 currents.py buoy-model.csv.gz --buoy   the same moments at the buoy M01 in Jordan Basin and at the recorder 38 km from it
    python3 currents.py currents.csv.gz [DAYS]     reads a few hundred numbers of each file over the web, about 4 MB of 737. Takes 20 to 30 minutes

Files gomofs.tHHz.DATE.fields.nNNN.nc of https://registry.opendata.aws/noaa-ofs. Ten of thirty levels, turned to east and north. Written for each moment and
place: the mean of 100 to 200 m below the surface (to the floor where it is shallower), and the strongest level below 50 m."""
import concurrent.futures as cf
import csv
import datetime as dt
import gzip
import io
import struct
import sys
import time
import urllib.request

import h5py
import numpy as np

BASE = "https://noaa-nos-ofs-pds.s3.amazonaws.com/gomofs/netcdf/"
PLACES = {"entrance": (42.304, -65.988), "second": (42.841, -66.731), "georges": (42.621, -68.143), "jordan": (43.806, -67.680), "wilkinson": (42.866, -70.064)}
LEVELS = range(1, 30, 3)
if "--buoy" in sys.argv:                                                               # the buoy M01 and the recorder nearest to it
    sys.argv.remove("--buoy")
    PLACES = {"buoy": (43.490, -67.880), "jordan": PLACES["jordan"]}


def get(url, a, n):
    for k in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"Range": f"bytes={a}-{a + n - 1}"}), timeout=60) as r:
                d = r.read()
            if len(d) == n:
                return d
        except Exception:
            if k == 5:
                raise
        time.sleep(1 + 2 * k)
    raise OSError(url)


class Web(io.RawIOBase):
    """the head of a file on the web for h5py, in blocks"""
    SIZE = 1 << 17

    def __init__(self, url, size):
        self.url, self.size, self.at, self.kept = url, size, 0, {}

    def seekable(self):
        return True

    readable = seekable

    def tell(self):
        return self.at

    def seek(self, o, w=0):
        self.at = (0, self.at, self.size)[w] + o
        return self.at

    def readinto(self, b):
        n = min(len(b), self.size - self.at)
        for i in range(self.at // self.SIZE, (self.at + max(n, 1) - 1) // self.SIZE + 1):
            if i not in self.kept:
                self.kept[i] = get(self.url, i * self.SIZE, min(self.SIZE, self.size - i * self.SIZE))
        i = self.at // self.SIZE
        d = b"".join(self.kept[k] for k in range(i, (self.at + max(n, 1) - 1) // self.SIZE + 1))[self.at - i * self.SIZE:][:n]
        b[:n] = d
        self.at += n
        return n


def size(url):
    with urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=60) as r:
        return int(r.headers["Content-Length"])


def where(f):
    """for each place the nearest cell of water, its depth, the angle of the grid, the depth of the levels"""
    lon, lat, wet, h = (f[k][()] for k in ("lon_rho", "lat_rho", "mask_rho", "h"))
    s, c, hc = f["s_rho"][()], f["Cs_r"][()], float(f["hc"][()])
    out = {}
    for name, (y, x) in PLACES.items():
        d = np.hypot((lat - y) * 111.2, (lon - x) * 111.2 * np.cos(np.radians(y))) + 1e6 * (wet < 1)
        j, i = np.unravel_index(d.argmin(), d.shape)
        z = -h[j, i] * (hc * s + h[j, i] * c) / (hc + h[j, i])
        out[name] = (int(j), int(i), float(h[j, i]), float(f["angle"][j, i]), z, float(d[j, i]))
    return out


def point(url, info, chunk, k, j, i):
    """two neighbouring numbers of one level, by their place in the file: along i for u, along j for v"""
    _, ck, cj, ci = chunk
    off = info[k // ck, j // cj, i // ci]
    return off + 4 * (((k % ck) * cj + j % cj) * ci + i % ci)


def one(url, cells):
    with h5py.File(Web(url, size(url)), "r") as f:
        when = dt.datetime(2016, 1, 1) + dt.timedelta(seconds=float(f["ocean_time"][0]))
        V = {}
        for v in "uv":
            d = f[v]
            assert d.compression is None and d.dtype == np.dtype("<f4") and not d.shuffle, url
            V[v] = d.chunks, {}
            for n in range(d.id.get_num_chunks()):
                c = d.id.get_chunk_info(n)
                V[v][1][c.chunk_offset[1] // d.chunks[1], c.chunk_offset[2] // d.chunks[2], c.chunk_offset[3] // d.chunks[3]] = c.byte_offset
    ask = {}
    for name, (j, i, *_) in cells.items():
        for k in LEVELS:
            for a in (0, 1):
                ask[name, k, "u", a] = point(url, V["u"][1], V["u"][0], k, j, i - a)
                ask[name, k, "v", a] = point(url, V["v"][1], V["v"][0], k, j - a, i)
    got = {}
    with cf.ThreadPoolExecutor(12) as pool:
        # neighbours along i are side by side, those along j 1.5 KB apart: one request for both
        jobs = {}
        for name, k, v in {q[:3] for q in ask}:
            a, b = sorted((ask[name, k, v, 0], ask[name, k, v, 1]))
            if b - a < 8192:
                jobs[pool.submit(get, url, a, b - a + 4)] = [(name, k, v, x, ask[name, k, v, x] - a) for x in (0, 1)]
            else:
                for x in (0, 1):
                    jobs[pool.submit(get, url, ask[name, k, v, x], 4)] = [(name, k, v, x, 0)]
        for r in cf.as_completed(jobs):
            for name, k, v, x, o in jobs[r]:
                got[name, k, v, x] = struct.unpack("<f", r.result()[o:o + 4])[0]
    rows = []
    for name, (j, i, h, angle, z, _) in cells.items():
        w = np.array([[(got[name, k, v, 0] + got[name, k, v, 1]) / 2 for v in "uv"] for k in LEVELS])
        assert abs(w).max() < 5, (url, name)
        e = np.column_stack([w[:, 0] * np.cos(angle) - w[:, 1] * np.sin(angle), w[:, 0] * np.sin(angle) + w[:, 1] * np.cos(angle)])
        d = z[list(LEVELS)]
        m = e[(d >= 100) & (d <= 200)].mean(0)
        low = np.flatnonzero(d >= 50)
        top = low[np.hypot(*e[low].T).argmax()]
        rows.append((name, when.strftime("%Y-%m-%dT%H"), *np.round(m, 3), *np.round(e[top], 3), round(float(d[top]))))
    return rows


if __name__ == "__main__":
    out, every = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 4
    days = [dt.date(2025, 1, 1) + dt.timedelta(days=k) for k in range(0, 365, every)]
    urls = [f"{BASE}{d:%Y/%m/%d}/gomofs.t{h:02d}z.{d:%Y%m%d}.fields.n{n:03d}.nc" for d in days for h in (0, 6, 12, 18) for n in (3, 6)]
    with h5py.File(Web(urls[0], size(urls[0])), "r") as f:
        cells = where(f)
    for name, c in cells.items():
        print(f"{name}: cell {c[0]}, {c[1]}, {c[5]:.1f} km away, {c[2]:.0f} m deep", flush=True)
    rows, bad = [], 0
    with cf.ThreadPoolExecutor(14) as pool:
        for n, r in enumerate(cf.as_completed([pool.submit(one, u, cells) for u in urls])):
            try:
                rows += r.result()
            except Exception as e:
                bad += 1
                print("left out:", repr(e)[:150], flush=True)
            if n % 200 == 0:
                print(n, "files", flush=True)
    with gzip.open(out, "wt", newline="") as f:
        w = csv.writer(f)
        w.writerow("place,time,mean_east,mean_north,top_east,top_north,top_depth_m".split(","))
        w.writerows(sorted(rows))
    print(f"{len(urls) - bad} files of {len(urls)}, {len(rows)} rows")
