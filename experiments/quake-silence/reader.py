"""Pieces of the PIPAN 10 kHz recordings by byte range, not kept, and the short sounds in them.

The reading of the files, the finder of short sounds (events), the steady row (row) and the test for a whale that
stands out (starts) are copied unchanged from experiments/pacific-pace-hour/sound.py of T-2636 (#2636).
stretch() and peek() are new. Needs numpy, scipy and ffmpeg."""
import bisect
import datetime as dt
import json
import re
import struct
import subprocess
import threading
import time
import urllib.parse
import urllib.request

import numpy as np
from scipy.ndimage import maximum_filter1d
from scipy.signal import butter, sosfiltfilt

HOST = "https://storage.googleapis.com/"
BUCKET = "noaa-passive-bioacoustic"
SR = 10000
SOS = butter(4, [2000, 4700], "bandpass", fs=SR, output="sos")
used, lock, decoders = [0], threading.Lock(), threading.Semaphore(2)


def get(name, a, b):
    """bytes a to b of a file"""
    for k in range(6):
        try:
            q = urllib.request.Request(f"{HOST}{BUCKET}/{urllib.parse.quote(name)}", headers={"Range": f"bytes={a}-{b - 1}"})
            d = urllib.request.urlopen(q, timeout=60).read()
            with lock:
                used[0] += len(d)
            return d
        except Exception as e:                  # noqa: BLE001  the network
            err = e
            time.sleep(1 + 2 * k)
    raise err


def head(name):
    """where the sound begins, the seek table's place, and the time of every block"""
    d, p, h = get(name, 0, 24000), 4, dict(name=name)
    assert d[:4] == b"fLaC"
    base = 0
    while True:
        if p + 4 > base + len(d):
            d, base = get(name, p, p + 40000), p
        last, kind, n = d[p - base] >> 7, d[p - base] & 127, int.from_bytes(d[p - base + 1:p - base + 4], "big")
        q = p + 4
        if kind in (0, 2) and q + n > base + len(d):
            d, base = get(name, q, q + n + 300), q
        b = d[q - base:q - base + n]
        if kind == 0:
            v = int.from_bytes(b[10:18], "big")
            h.update(info=b, sr=v >> 44, n=v & ((1 << 36) - 1))
        elif kind == 3:
            h.update(seek=q, points=n // 18)
        elif kind == 2 and b[:8] == b"riffharp":
            c = b[12:]
            t, pos = [], 0
            for i in range(56, len(c) - 31, 32):
                y, mo, da, hh, mi, ss, ms = struct.unpack("<6BH", c[i:i + 8])
                m = struct.unpack("<4I", c[i + 8:i + 24])[1] // 2
                try:
                    t.append((pos, dt.datetime(2000 + y, mo, da, hh, mi, ss) + dt.timedelta(milliseconds=ms), m))
                except ValueError:
                    pass
                pos += m
            h["blocks"] = t
        p = q + n
        if last:
            h["start"] = p
            return h


def step(i):
    """the seek table has a point every 10 s, moved down to the start of a frame of 4,096 samples"""
    return i * 10 * SR // 4096 * 4096


def decode(h, d):
    with decoders:
        r = subprocess.run(["ffmpeg", "-v", "quiet", "-threads", "1", "-f", "flac", "-i", "pipe:0", "-f", "s16le", "-ac", "1", "pipe:1"],
                           input=b"fLaC\x80" + (34).to_bytes(3, "big") + h["info"] + d, stdout=subprocess.PIPE)
    return np.frombuffer(r.stdout, "<i2").astype(float)


class Recorder:
    """all files of one deployment, in order of time"""

    def __init__(self, rows):
        self.files, self.heads, self.lock = sorted(rows), {}, threading.Lock()

    def head(self, k):
        with self.lock:
            if k not in self.heads:
                self.heads[k] = head(self.files[k][1])
            return self.heads[k]

    def usable(self, k):
        h = self.head(k)
        return h if h["sr"] == SR and "blocks" in h and "seek" in h else None


def recorders(path):
    r = {}
    for i in json.load(open(path)):
        m = re.search(r"_(\d{6})_(\d{6})", i["name"].split("/")[-1])
        r.setdefault(i["name"].split("/")[4], []).append((dt.datetime.strptime("".join(m.groups()), "%y%m%d%H%M%S"), i["name"]))
    return {k: Recorder(v) for k, v in r.items()}


def index(path):
    out, token = [], None
    while True:
        q = dict(prefix="pifsc/audio/pipan_10/", fields="items(name,size,md5Hash),nextPageToken", maxResults=1000)
        if token:
            q["pageToken"] = token
        d = json.load(urllib.request.urlopen(f"{HOST}storage/v1/b/{BUCKET}/o?{urllib.parse.urlencode(q)}", timeout=60))
        out += [i for i in d["items"] if i["name"].endswith(".flac")]
        token = d.get("nextPageToken")
        if not token:
            break
    json.dump(out, open(path, "w"))
    print(len(out), "files")


def points(h, i, j):
    q = get(h["name"], h["seek"] + 18 * i, h["seek"] + 18 * (j + 1))
    return [struct.unpack(">QQH", q[18 * m:18 * m + 18])[:2] for m in range(j - i + 1)]


def peek(r, t, late=25):
    """10 s of sound that starts at t or up to `late` s after it, inside one block: (samples, time) or None"""
    k = bisect.bisect_right([f[0] for f in r.files], t) - 1
    h = r.usable(k) if k >= 0 else None
    if h is None:
        return None
    for pos, b, n in h["blocks"]:
        if b + dt.timedelta(seconds=n / SR) <= t:
            continue
        if b > t + dt.timedelta(seconds=late):
            return None
        a = pos + max(0, int((t - b).total_seconds() * SR)) + 3000        # the disk is heard at the start of a block
        i = -(-a // (10 * SR))
        while step(i) < a:
            i += 1
        if step(i + 1) > pos + n or i + 1 >= h["points"]:
            continue
        p = points(h, i, i + 1)
        if [v[0] for v in p] != [step(i), step(i + 1)]:
            continue
        return decode(h, get(h["name"], p[0][1] + h["start"], p[1][1] + h["start"])), b + dt.timedelta(seconds=(p[0][0] - pos) / SR)
    return None


def stretch(r, t0, t1):
    """all sound between two times: list of (time of the first sample, samples), one per recorded block"""
    out = []
    for k in range(max(0, bisect.bisect_right([f[0] for f in r.files], t0) - 1), len(r.files)):
        if r.files[k][0] > t1:
            break
        h = r.usable(k)
        if h is None:
            continue
        want = []
        for pos, b, n in h["blocks"]:
            a = max(0, int(np.ceil((t0 - b).total_seconds() * SR)))
            z = min(n, int((t1 - b).total_seconds() * SR))
            if z - a >= SR and pos + z <= h["n"]:
                want.append((pos + a, pos + z, b + dt.timedelta(seconds=a / SR)))
        if not want:
            continue
        i = want[0][0] // (10 * SR)
        while step(i) > want[0][0]:
            i -= 1
        p = [v for v in points(h, i, min(-(-want[-1][1] // (10 * SR)) + 1, h["points"] - 1)) if v[0] < 1 << 62]
        x = decode(h, get(h["name"], p[0][1] + h["start"], p[-1][1] + h["start"]))
        for a, z, t in want:
            y = x[a - p[0][0]:z - p[0][0]]
            if len(y) >= SR:
                out.append((t, y))
    return out


def events(x, limit=9.0, merge=.12):
    """times and levels (dB over the usual noise, 2 to 4.7 kHz) of short sounds; what follows a louder one within 0.12 s counts as its reflections"""
    e = sosfiltfilt(SOS, x) ** 2
    n = len(e) // 10
    s = np.convolve(e[:n * 10].reshape(n, 10).mean(1), np.ones(3) / 3, "same")             # steps of 1 ms
    m = max(1, n // 2000)
    med = np.array([np.median(s[i * n // m:(i + 1) * n // m]) for i in range(m)])
    db = 10 * np.log10(s / (np.interp(np.arange(n), (np.arange(m) + .5) * n / m, med) + 1e-12) + 1e-12)
    i = np.flatnonzero((db == maximum_filter1d(db, 61)) & (db > limit))
    i = i[[(db[max(0, j - 30):j + 31] > db[j] - 6).sum() <= 25 for j in i]] if len(i) else i     # short: at most 25 ms within 6 dB
    t, a, free, keep = i / 1000, db[i], np.ones(len(i), bool), []
    for j in np.argsort(-a, kind="stable"):
        if free[j]:
            keep.append(j)
            free[abs(t - t[j]) < merge] = False
    keep = np.sort(np.array(keep, int))
    return t[keep], a[keep], float(10 * np.log10(med.mean() + 1e-12))


def row(t, lo=.35, hi=1.6, tol=.15):
    """longest steady row: each gap within 15% of the one before; single gaps may be double (a click not heard), never two running"""
    n = len(t)
    prev, back, top = [[] for _ in range(n)], {}, (0, None)
    for j in range(n):
        for i in range(j - 1, -1, -1):
            g = t[j] - t[i]
            if g > 2 * hi:
                break
            for m in (1, 2):
                p = g / m
                if not lo <= p <= hi:
                    continue
                add = 1. if m == 1 else .2
                v, b = add, None
                for h, mh, ph, vh in prev[i]:
                    r = abs(np.log(p / ph))
                    if r <= tol and not (m == 2 and mh == 2) and vh + add - r > v:
                        v, b = vh + add - r, (i, h, mh)
                prev[j].append((i, m, p, v))
                back[j, i, m] = b
                if v > top[0]:
                    top = v, (j, i, m)
        prev[j] = sorted(prev[j], key=lambda z: -z[3])[:24]
    s, idx, gaps = top[1], [], []
    if s is None:
        return [], []
    while s:
        idx.append(s[0])
        gaps.append((t[s[0]] - t[s[1]]) / s[2])
        first = s[1]
        s = back[s]
    return (idx + [first])[::-1], gaps[::-1]


def starts(t, a):
    """do these short sounds hold a row of five or more, seven in ten of the sounds as loud?"""
    for level in np.unique(np.round(a))[::-1] if len(t) >= 5 else ():
        k = np.flatnonzero(a >= level - .5)
        if len(k) >= 5:
            r, g = row(t[k])
            if len(r) >= 5 and len(r) >= .7 * len(k) and np.std(np.log(g)) <= .15:
                return True
    return False
