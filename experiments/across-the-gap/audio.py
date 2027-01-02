"""Rebuild the roster, fetch seek-aligned FLAC ranges and verify decoded slices."""
import csv
import ctypes as c
import ctypes.util
from datetime import datetime, timedelta
import gzip
import hashlib
import os
from pathlib import Path
import struct
import sys
import time
import urllib.request

import numpy as np

HERE = Path(__file__).resolve().parent
E = HERE.parent
INDEX = E / "whale-minutes"
UNITS = ("BLE2018-384", "BLE2019-705")
FS = 16000
BASE = "https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/ble/"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def hashes(path):
    return {k: v for v, k in (s.split() for s in path.read_text().splitlines())}


def rows(path):
    with (gzip.open if path.suffix == ".gz" else open)(path, "rt", encoding="utf8") as f:
        return list(csv.DictReader(f))


def panel():
    for name, expected in hashes(HERE / "inputs.sha256").items():
        data = (E / name).read_bytes()
        if not name.endswith(".gz"):
            data = data.replace(b"\r\n", b"\n")
        assert digest(data) == expected, name
    days = {(r["recorder"], r["day"]) for r in rows(INDEX / "days.csv") if r["kind"] == "sperm"}
    old = {(r["file384"], r["file705"]) for r in rows(E / "ble-missing-middle/cases.csv")}
    headers = hashes(E / "ble-label-coverage/headers.sha256")

    def clips(unit):
        for r in rows(INDEX / "recordings" / (unit + ".csv.gz")):
            stamp = r["recording"]
            name = "AMAR" + unit[-3:] + "." + stamp
            if ("20191028" <= stamp[:8] <= "20191116" and (unit, stamp[:8]) in days
                    and int(r["fit"] or 0) >= 70 and int(r["whales"] or 0) >= 1
                    and name + ".flac.head" in headers):
                yield datetime.strptime(stamp, "%Y%m%dT%H%M%SZ"), int(r["seconds"]), name

    first, second = [sorted(clips(u)) for u in UNITS]
    pairs = []
    for t, length, x in first:
        for u, other, y in second:
            delta = int((t - timedelta(seconds=51) - u).total_seconds())
            if min(length, other - delta) - max(0, -delta) >= 120:
                assert delta in (329, 330, 331) and length >= 180 and other >= 516
                assert (u + timedelta(seconds=325)).date() == t.date()
                pairs.append((x, y, delta, int((x[8:], y[8:]) in old)))
    assert len(pairs) == len({r[0] for r in pairs}) == len({r[1] for r in pairs}) == 128
    assert sum(r[3] for r in pairs) == 20
    return pairs


def span(name, h):
    assert digest(h[:42]) == hashes(E / "ble-label-coverage/headers.sha256")[name + ".flac.head"]
    assert h[:4] == b"fLaC" and int.from_bytes(h[18:21], "big") == 0x03e807
    i = 4
    while True:
        kind = h[i]
        j = i + 4 + int.from_bytes(h[i+1:i+4], "big")
        if kind & 127 == 3:
            table = list(struct.iter_unpack(">QQH", h[i+4:j]))
        i = j
        if kind & 128:
            break
    start, end = (0, 180) if name.startswith("AMAR384") else (325, 516)
    lo, a, _ = max(t for t in table if t[0] <= start * FS)
    hi, b, _ = min(t for t in table if t[0] >= end * FS)
    return i, i+a, i+b, hi-lo, slice(start*FS-lo, end*FS-lo)


def fetch(name, path):
    # Like T-4350, keep the metadata and only complete frames for the slice.
    url = f"{BASE}adeon_ble_amar{name[4:7]}.1-2-3-4.16/audio/{name}.flac"

    def get(a, b):
        req = urllib.request.Request(url, headers={"Range": f"bytes={a}-{b-1}"})
        for attempt in range(4):
            try:
                with urllib.request.urlopen(req, timeout=100) as r:
                    assert r.status == 206 and r.headers["Content-Range"].startswith(f"bytes {a}-{b-1}/")
                    data = r.read(b-a+1)
                    if len(data) != b-a:
                        raise OSError("short read")
                    return data
            except OSError:
                if attempt == 3:
                    raise
                time.sleep(2**attempt)

    h = get(0, 16384)
    i, a, b, _, _ = span(name, h)
    temp = path.with_suffix(".part")
    temp.write_bytes(h[:i] + get(a, b))
    temp.replace(path)


class Info(c.Structure):
    _fields_ = [("frames", c.c_int64)] + [
        (k, c.c_int) for k in ("rate", "channels", "format", "sections", "seekable")]


def decode(path, n):
    # Sequential libsndfile read. The original seek table no longer describes the file.
    lib = c.CDLL(os.getenv("SNDFILE_LIB") or ctypes.util.find_library("sndfile") or "libsndfile.so.1")
    lib.sf_open.argtypes = [c.c_char_p, c.c_int, c.POINTER(Info)]
    lib.sf_open.restype = c.c_void_p
    lib.sf_readf_int.argtypes = [c.c_void_p, c.c_void_p, c.c_int64]
    lib.sf_readf_int.restype = c.c_int64
    lib.sf_close.argtypes = [c.c_void_p]
    info = Info()
    f = lib.sf_open(os.fsencode(path), 16, c.byref(info))
    assert f, path
    try:
        assert info.channels == 4 and info.rate == FS
        samples = np.empty((n, 4), dtype=np.int32)
        if lib.sf_readf_int(f, samples.ctypes.data, n) != n:
            raise ValueError(f"short decode of {path.name}")
        return samples
    finally:
        lib.sf_close(f)


def read(name, cache):
    path = cache / (name + ".clip")
    with path.open("rb") as f:
        i, a, b, n, cut = span(name, f.read(16384))
    assert path.stat().st_size == i + b - a
    x = decode(path, n)[cut]
    key = name + ".pcm"
    sha = digest(x.astype("<i4", copy=False))
    assert sha == hashes(HERE / "pcm.sha256")[key], name
    previous = hashes(E / "ble-beat-loss/pcm.sha256")
    if key in previous:
        assert sha == previous[key], name
    return x


if __name__ == "__main__":
    cache = Path(sys.argv[1]).resolve()
    assert not cache.is_relative_to(E.parent)
    cache.mkdir(parents=True, exist_ok=True)
    for j, (x, y, _, _) in enumerate(panel(), 1):
        for name in (x, y):
            path = cache / (name + ".clip")
            if not path.exists():
                fetch(name, path)
            read(name, cache)
        print(j, x, y, "verified", flush=True)
