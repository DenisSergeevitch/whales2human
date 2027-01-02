#!/usr/bin/env python3
"""Is there sound above 8 kHz in the double click? One minute at 512 kHz lies directly beside each recording. Described, not planned as a test (amendment 4).

  wide.py OUT WIDE             needs the shapes that after.py writes for the sets virginia and listed, fetches at most 16 minutes (0.5 GB)
"""
import base64
import csv
import datetime
import gzip
import hashlib
import pathlib
import sys
import urllib.parse
import urllib.request
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor

import numpy as np
import soundfile
from scipy.signal import find_peaks, resample_poly

import after
import ticks

FOLDER = {"VAC2018-510": "adeon/audio/vac/amar510.1.512/audio/", "VAC2019-510": "adeon/audio/vac/adeon_vac_amar510.1.512/audio/"}
RATE, MOST, N = 512000, 16, 4096
BANDS = ((1, 2), (2, 3.5), (3.5, 5), (5, 8), (8, 12), (12, 20), (20, 40), (40, 80), (80, 150), (150, 240))


def edges(out):
    """Double trains that reach the first or last half minute of a recording, with the minute at 512 kHz beside it, the loudest first"""
    when = lambda s: datetime.datetime.strptime(s, "%Y%m%dT%H%M%SZ"); found = []; minutes = {n: ticks.listing(FOLDER[n]) for n in FOLDER}
    length = {n: {r["recording"]: float(r["seconds"]) for r in csv.DictReader(gzip.open(ticks.MINUTES / f"recordings/{n}.csv.gz", "rt"))} for n in FOLDER}
    for f in ("virginia", "listed"):
        for r in ticks.read(out / f"{f}-measured.csv"):
            if r["role"] == "usual" or not ticks.double(r): continue
            s = length[r["recorder"]][r["recording"]]
            for edge, ok, low, high in (("before", r["first"] == 0, -70, -50), ("after", r["last"] >= int(s // 30) - 1, s - 5, s + 20)):
                near = [k for k in minutes[r["recorder"]] if ok and low <= (when(k) - when(r["recording"])).total_seconds() <= high]
                if near: found.append((r, edge, near[0], *minutes[r["recorder"]][near[0]]))
    one = {}
    for f in sorted(found, key=lambda a: -a[0]["loud"]): one.setdefault((f[0]["recorder"], f[2]), f)
    return list(one.values())


def spectrum(job):
    r, edge, path, mean = job; x = soundfile.read(path, dtype="float32")[0]; y = ticks.filtered(resample_poly(x, 1, 32)[None], 1500)[0]; m = mean[120:300] - mean[120:300].mean()
    like = np.correlate(y, m, "valid") / np.sqrt(np.convolve(y ** 2, np.ones(len(m)), "valid") * (m @ m)); at = [(i + 8) * 32 for i in find_peaks(like, height=0.6, distance=int(0.8 * ticks.FS))[0]]; at = [a for a in at if a > 40000 and a + N < len(x)]
    if len(at) < 5: return None
    power = lambda a: abs(np.fft.rfft(x[a:a + N] * np.hanning(N))) ** 2; click = np.median([power(a) for a in at], 0); quiet = np.median([np.median([power(a - j) for j in (8000, 16000, 24000, 32000)], 0) for a in at], 0); f = np.fft.rfftfreq(N, 1 / RATE) / 1000
    return r["recorder"], r["recording"], edge, len(at), [10 * np.log10(click[(f > a) & (f < b)].mean() / quiet[(f > a) & (f < b)].mean()) for a, b in BANDS]


def main(out, folder):
    out, folder = pathlib.Path(out), pathlib.Path(folder); folder.mkdir(exist_ok=True); jobs = edges(out); key = lambda r: (r["recorder"], r["recording"], r["first"], r["bearing"])
    shapes = {key(r): r["mean"] for r in after.load(out, "virginia,listed")}; print(f"{len(jobs)} minutes at 512 kHz lie beside a double train, the loudest {MOST} are used")
    def get(job):
        r, edge, k, name, md5, _ = job; p = folder / f"{r['recorder']}.{k}.flac"
        if not p.exists():
            b = urllib.request.urlopen(ticks.BUCKET + urllib.parse.quote(name), timeout=120).read(); assert base64.b64encode(hashlib.md5(b).digest()).decode() == md5, name; p.write_bytes(b)
        return r, edge, p, shapes[key(r)]
    with ThreadPoolExecutor(8) as pool: jobs = list(pool.map(get, jobs[:MOST]))
    with ProcessPoolExecutor(3) as pool: found = [f for f in pool.map(spectrum, jobs) if f]
    print("dB above the background, by band in kHz: " + ", ".join(f"{a}-{b}" for a, b in BANDS))
    for a, b, edge, n, level in found: print(f"{a} {b} {edge}, {n} clicks: " + " ".join(f"{v:.1f}" for v in level))
    print(f"middle of {len(found)} minutes: " + " ".join(f"{v:.1f}" for v in np.median([f[4] for f in found], 0)))


if __name__ == "__main__": main(*sys.argv[1:])
