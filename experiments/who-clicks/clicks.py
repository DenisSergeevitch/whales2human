"""clicks.py LIST OUTDIR WORKERS

Fetch ten-minute files of the seven sea-floor hydrophones, find the clicks on every channel, keep their times, levels and short cuts, drop the sound."""
import hashlib
import io
import sys
import time
import traceback
import urllib.request
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter, find_peaks, sosfilt

URL = "https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/BottomHydrophones/flac/"
CUT, BEFORE, STRONG = 1600, 200, 18.0     # samples at 100 kHz, of them before the click, dB over the noise
SOS = butter(4, [2000, 18000], "bandpass", fs=50000, output="sos").astype(np.float32)


def fetch(name):
    for k in range(6):
        try:
            with urllib.request.urlopen(URL + name, timeout=120) as r:
                n, b = int(r.headers["Content-Length"]), r.read()
            if len(b) == n:
                return b
        except Exception as e:
            print("again", name, repr(e)[:90], flush=True)
        time.sleep(4 * 2 ** k)
    raise IOError(name)


def clicks(b):
    """Seven lists of (time s, level dB, noise dB, share of the energy above 6 kHz), and the cuts of the strong ones"""
    zi, out, cuts, keep = np.zeros((len(SOS), 2, 7), np.float32), [[] for _ in range(7)], [[] for _ in range(7)], [[] for _ in range(7)]
    hi = butter(2, 6000, "highpass", fs=50000, output="sos").astype(np.float32)
    with sf.SoundFile(io.BytesIO(b)) as f:
        assert (f.samplerate, f.channels) == (200000, 7)
        at, tail = 0, np.zeros((CUT, 7), np.float32)
        while len(x := f.read(2_000_000, dtype="float32")) >= 400:
            x = x[: len(x) // 4 * 4]
            half = x.reshape(-1, 2, 7).mean(1)
            y, zi = sosfilt(SOS, half.reshape(-1, 2, 7).mean(1), axis=0, zi=zi)
            e = uniform_filter1d(y * y, 100, axis=0)
            h = uniform_filter1d(sosfilt(hi, y, axis=0) ** 2, 100, axis=0)
            pad = np.concatenate([tail, half])
            for c in range(7):
                q = e[::5, c]
                med = float(np.median(q))
                thr = med + 8 * max(float(np.median(abs(q - med))), 1e-14)
                for p in find_peaks(q, height=thr, distance=300)[0]:
                    a, z = max(0, p * 5 - 5), min(len(e), p * 5 + 6)
                    i = a + int(np.argmax(e[a:z, c]))
                    t, lev, noise = at / 200000 + i / 50000, 10 * np.log10(e[i, c] + 1e-20), 10 * np.log10(med + 1e-20)
                    s = 2 * i + CUT - BEFORE
                    if lev - noise >= STRONG and s >= 0 and s + CUT <= len(pad):
                        w = pad[s:s + CUT, c] - pad[s:s + CUT, c].mean()
                        cuts[c].append(np.round(w / (abs(w).max() + 1e-12) * 32000).astype(np.int16))
                        keep[c].append(len(out[c]))
                    out[c].append((t, lev, noise, h[i, c] / (e[i, c] + 1e-20)))
            tail, at = pad[-CUT:], at + len(x)
    d = {"seconds": at / 200000}
    for c in range(7):
        r = np.array(out[c], float).reshape(-1, 4)
        d |= {f"t{c}": r[:, 0], f"a{c}": r[:, 1:].astype(np.float32), f"k{c}": np.array(keep[c], np.int32), f"w{c}": np.array(cuts[c], np.int16).reshape(-1, CUT)}
    return d


def one(a):
    name, out = a
    p = out / (name[:-5] + ".npz")
    if p.exists():
        return
    try:
        s = time.time(); b = fetch(name); m = time.time(); d = clicks(b)
        q = p.with_suffix(".part")
        with open(q, "wb") as f:
            np.savez(f, sha256=hashlib.sha256(b).hexdigest(), **d)
        q.rename(p)
        print(f"{time.strftime('%H:%M:%S')} {name} {len(b) / 1e6:.0f} MB in {m - s:.0f} s, work {time.time() - m:.0f} s, clicks {[len(d[f't{c}']) for c in range(7)]}, cuts {sum(len(d[f'k{c}']) for c in range(7))}", flush=True)
    except Exception:
        print("FAILED", name, traceback.format_exc()[-300:], flush=True)


if __name__ == "__main__":
    out = Path(sys.argv[2]); out.mkdir(exist_ok=True)
    with Pool(int(sys.argv[3])) as p:
        for _ in p.imap_unordered(one, [(n, out) for n in Path(sys.argv[1]).read_text().split()], chunksize=1):
            pass
