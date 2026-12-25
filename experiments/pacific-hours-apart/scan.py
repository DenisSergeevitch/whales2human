"""Twenty seconds of every half hour at Pacific places, and the pace of the whale that stands out. Rules in plan.md.

    python3 -I scan.py list  files.json
    python3 -I scan.py read  files.json OUT PROCESSES THREADS place [place ...]     add trial=N to read N files of each deployment
    python3 -I scan.py join  OUT pieces.csv looks.csv

The clicks, rows and paces are found by sound.py of @NikitaZhidkov (T-2636), unchanged. New here: the half-hour grid,
the reader and the spacing of the pulses. Keeps no sound. Needs numpy, scipy and ffmpeg."""
import csv
import datetime as dt
import http.client
import importlib.util
import json
import os
import re
import struct
import sys
import threading
import time
import urllib.parse
from concurrent.futures import ThreadPoolExecutor
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("sound", HERE.parent / "pacific-pace-hour" / "sound.py")
S = importlib.util.module_from_spec(spec)
spec.loader.exec_module(S)
SR, GRID, LATE = 10000, 1800, 600                 # samples a second; a look every 1,800 s; or the next sound within 600 s
mine = threading.local()


def get(name, a, b):
    """bytes a to b of a file, over one lasting connection per thread"""
    for k in range(12):
        try:
            if getattr(mine, "c", None) is None:
                mine.c = http.client.HTTPSConnection("storage.googleapis.com", timeout=10)
            mine.c.request("GET", f"/{S.BUCKET}/{urllib.parse.quote(name)}", headers={"Range": f"bytes={a}-{b - 1}"})
            r = mine.c.getresponse()
            d = r.read()
            if r.status != 206:
                raise OSError(r.status)
            return d
        except Exception as e:                    # noqa: BLE001  the network
            err, mine.c = e, None
            time.sleep(.3 * k)
    raise err


S.get = get


def spacing(x, t):
    """time between the pulses of a click (ms) from the whitened autocorrelation of each half of the row; is it clear?"""
    y, up, n = S.sosfiltfilt(S.SOS, x), 4, 1024
    f = np.fft.rfftfreq(n, 1 / SR)
    band, A = (f > 2000) & (f < 4700), []
    for u in t:
        c = int(u * SR)
        if c < 100 or c + 250 > len(y):
            continue
        c += int(np.argmax(abs(y[c - 40:c + 40]))) - 40
        if c < 20 or c + 130 > len(y):
            continue
        P = abs(np.fft.rfft(y[c - 15:c + 115] * np.r_[np.hanning(20)[:10], np.ones(100), np.hanning(40)[20:]], n)) ** 2
        P = np.where(band, P / (np.convolve(P, np.ones(41) / 41, "same") + 1e-30), 0)
        P = np.where(band, P - P[band].mean(), 0)
        a = np.fft.irfft(np.r_[P, np.zeros((up - 1) * n // 2)], up * n)
        q = np.fft.irfft(np.r_[-1j * P, np.zeros((up - 1) * n // 2)], up * n)
        A.append(np.hypot(a, q)[:int(.009 * SR * up)])
    if len(A) < 8:
        return None
    m, lo, hi = len(A) // 2, int(.0022 * SR * up), int(.007 * SR * up)

    def flat(v):
        v = v[int(.0015 * SR * up):]
        return (v - np.median(v)) / (1.4826 * np.median(abs(v - np.median(v))) + 1e-12)
    c = np.minimum(flat(np.mean(A[:m], 0)), flat(np.mean(A[m:], 0)))
    o = int(.0015 * SR * up)
    c = c[lo - o:hi - o]
    k = int(np.argmax(c))
    d = c.copy()
    d[max(0, k - 16):k + 17] = 0
    return (k + lo) / SR / up * 1e3, float(c[k]), float(d.max())


def one(name):
    """all looks of one file: (looks, pieces)"""
    h = S.head(name)
    dep = name.split("/")[4].replace("pipan_", "")
    if h["sr"] != SR or "blocks" not in h or "seek" not in h:
        return dep, name, "no clock", [], []
    b = get(name, h["seek"], h["seek"] + 18 * h["points"])
    at, off = np.frombuffer(b, np.dtype([("s", ">u8"), ("o", ">u8"), ("n", ">u2")])).T["s"], np.frombuffer(b, np.dtype([("s", ">u8"), ("o", ">u8"), ("n", ">u2")]))["o"]
    looks, pieces, last = [], [], None
    B = [v for v in h["blocks"] if v[2] >= 25 * SR]
    if not B:
        return dep, name, "no block", [], []
    zero = dt.datetime(2000, 1, 1)
    t, end = zero + dt.timedelta(seconds=-(-(B[0][1] - zero).total_seconds() // GRID) * GRID), B[-1][1] + dt.timedelta(seconds=B[-1][2] / SR)
    k = 0
    while t < end:
        while k < len(B) and B[k][1] + dt.timedelta(seconds=B[k][2] / SR) <= t:
            k += 1
        for pos, s, n in B[k:k + 40]:
            if (s - t).total_seconds() > LATE:
                break
            a = pos + max(0, int((t - s).total_seconds() * SR)) + int(.3 * SR)
            i = int(np.searchsorted(at, a))
            if i + 2 < len(at) and at[i + 2] <= pos + n and at[i + 2] - at[i] < 25 * SR:
                when = s + dt.timedelta(seconds=float(int(at[i]) - pos) / SR)
                if last is not None and (when - last).total_seconds() < 600:
                    break
                last = when
                b0, b2 = int(off[i]) + h["start"], int(off[i + 2]) + h["start"]
                cut = b0 + int((int(off[i + 1]) - int(off[i])) * .65)
                d = get(name, b0, cut)
                x = S.decode(h, d)[:6 * SR]
                if len(x) < 5 * SR:
                    break
                go = S.starts(x)
                looks.append((dep, when.isoformat(timespec="seconds"), int(go)))
                if go:
                    x = S.decode(h, d + get(name, cut, b2))[:20 * SR]
                    if len(x) >= 15 * SR:
                        q, m, noise = S.pace(x)
                        v = spacing(x, q[4]) if q else None
                        clear = v is not None and v[1] > 5 and v[1] > 1.3 * v[2]
                        pieces.append((dep, when.isoformat(timespec="seconds"), m, f"{noise:.1f}", *((f"{q[0]:.4f}", q[1], f"{q[2]:.3f}", f"{q[3]:.1f}") if q else ("",) * 4),
                                       *((f"{v[0]:.3f}", f"{v[1]:.1f}", f"{v[2]:.1f}", int(clear)) if v else ("", "", "", 0)), name.split("/")[-1], int(at[i])))
                break
        t += dt.timedelta(seconds=GRID)
    return dep, name, "", looks, pieces


def group(a):
    names, out, threads = a
    S.decoders = threading.Semaphore(2)

    def safe(n):
        f = Path(out) / (n.split("/")[-1] + ".json")
        if f.exists():
            return
        try:
            r = one(n)
        except Exception as e:                    # noqa: BLE001  told in the table of files
            r = (n.split("/")[4].replace("pipan_", ""), n, "error " + repr(e)[:80], [], [])
        f.with_suffix(".tmp").write_text(json.dumps(r))
        os.replace(f.with_suffix(".tmp"), f)
    with ThreadPoolExecutor(threads) as ex:
        list(ex.map(safe, names))
    return len(names)


def read(path, out, processes, threads, *places):
    trial = [int(p[6:]) for p in places if p.startswith("trial=")]
    names, by = [], {}
    for i in json.load(open(path)):
        d = i["name"].split("/")[4]
        if d.split("_")[1] in places or d.replace("pipan_", "") in places:
            by.setdefault(d, []).append(i["name"])
    for d, v in sorted(by.items()):
        v.sort()
        names += [v[int((k + .5) * len(v) / trial[0])] for k in range(min(trial[0], len(v)))] if trial else v
    names = sorted(set(names), key=lambda n: n[::-1])
    Path(out).mkdir(exist_ok=True)
    n, t0, done = 40, time.time(), 0
    jobs = [(names[k:k + n], out, int(threads)) for k in range(0, len(names), n)]
    with Pool(int(processes)) as p:
        for c in p.imap_unordered(group, jobs):
            done += c
            print(done, "of", len(names), "files", round(time.time() - t0), "s", flush=True)


def join(out, a, b):
    P, L, F = [], {}, []
    for f in sorted(Path(out).glob("*.json")):
        dep, name, what, looks, pieces = json.loads(f.read_text())
        P += pieces
        F.append((dep, name.split("/")[-1], len(looks), len(pieces), what))
        for d, t, go in looks:
            v = L.setdefault((d, t[:10]), [0, 0])
            v[0] += 1
            v[1] += go
    P.sort(), F.sort()
    w = csv.writer(open(a, "w", newline=""), lineterminator="\n")
    w.writerow("deployment utc sounds noise pace clicks unevenness level spacing peak second clear file sample".split())
    w.writerows(P)
    w = csv.writer(open(b, "w", newline=""), lineterminator="\n")
    w.writerow("deployment day looks rows".split())
    w.writerows((*k, *v) for k, v in sorted(L.items()))
    bad = [f for f in F if f[4]]
    print(len(F), "files,", len(bad), "not read", sorted({f[4] for f in bad})[:5], "|", sum(v[0] for v in L.values()), "looks,", sum(v[1] for v in L.values()), "with a row,", len(P), "pieces,", sum(p[4] != "" for p in P), "with a pace")


if __name__ == "__main__":
    {"list": S.index, "read": read, "join": join}[sys.argv[1]](*sys.argv[2:])
