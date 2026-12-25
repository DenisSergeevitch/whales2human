#!/usr/bin/env python3
"""The sound of every known caller off Hawaii (calls of T-1539) at two hydrophones of the towed line, one near each end.

    python3 rows.py FOLDER PROCESSES near.csv far.csv       reads the minutes that hold these calls, 170 MB each, and keeps no sound (FOLDER: room for one minute per process)

Same calls, same minutes and same checksums as known.py of ../who-calls-next. Each file has one line for each call, with two strings.
row: the mean of the clicks after their main pulse. Each click is matched with its own first 1.6 ms. 260 letters, one each .02 ms from 1.60 to 6.78 ms, 1 is the main pulse itself. It keeps the sign: a pulse that comes upside down stays so.
tone: the mean spectrum of the first 1.3 ms, 100 steps of 195 Hz from 2.5 to 21.9 kHz, natural logarithm less its mean, two letters each.
"""
import csv, hashlib, os, pathlib, subprocess, sys
import numpy as np
from collections import defaultdict
from multiprocessing import Pool

HERE = pathlib.Path(__file__).resolve().parent; sys.path[1:1] = [str(HERE.parent / "who-calls-next"), str(HERE.parent / "deep-callers")]
import direction as d, known, voice, whale as w

ROW, TONE = slice(80, 340), slice(13, 113)


def sound(shapes):
    """Row and tone of a call from the shapes of its clicks, every click counts the same."""
    y = voice.align(shapes); z = np.abs(np.fft.rfft(y[:, 8:72] * np.hanning(64), 256, axis=1)) ** 2; t = np.log((z / z.sum(1, keepdims=True)).mean(0)[TONE] + 1e-4)
    return voice.match(y).mean(0)[ROW], t - t.mean()


def write(row, tone):
    a = np.clip(np.round(row / np.abs(row).max() * 31), -31, 31).astype(int) + 32; b = np.clip(np.round(tone / .005), -2047, 2047).astype(int) + 2048
    return "".join(voice.LETTERS[k] for k in a), f"{np.abs(row).max():.4f}", "".join(voice.LETTERS[k // 64] + voice.LETTERS[k % 64] for k in b)


def read(a):
    """One minute: load, check, cut both hydrophones, throw away."""
    import soundfile as sf
    name, digest, C, folder = a; raw = pathlib.Path(folder) / f"{os.getpid()}.flac"; subprocess.run(["curl", "-sSf", "--retry", "5", "-o", str(raw), known.BUCKET + name], check=True); b = raw.read_bytes()
    if hashlib.new("md5" if len(digest) == 32 else "sha256", b).hexdigest() != digest: raise ValueError(f"{name} is not the file of T-1539")
    n = len(b); del b; x, fs = sf.read(raw, dtype="int16", always_2d=True); raw.unlink(); assert fs == known.RATE; o = []
    for c in C:
        for end, ear, late in (("near", c["ear"], 0.), ("far", c["other"], c["delay"] / 1e3)):
            s = [known.shape(x[:, ear], t + late) for t in c["at"]]
            if all(v is not None and np.abs(v).max() > 0 for v in s): o.append((end, c["encounter"], c["start"], len(s), *write(*sound(np.stack([v / np.abs(v).max() for v in s])))))
    return o, n


def main(folder, procs, near, far):
    by, sums = known.minutes(); E = {r["encounter"]: r for r in d.tables()[1]}; delay = {(r["encounter"], r["start"]): float(r["delay_ms"]) for r in d.tables()[0]}; O = []; size = 0
    for C in by.values():
        for c in C: c["other"] = int(E[c["encounter"]]["far"]); c["delay"] = delay[c["encounter"], c["start"]]
    pathlib.Path(folder).mkdir(parents=True, exist_ok=True); w.clicks(np.random.default_rng(0).normal(size=w.FS).astype("f4"))
    with Pool(int(procs)) as pool:
        for k, (o, n) in enumerate(pool.imap_unordered(read, [(*sums[f], C, folder) for f, C in sorted(by.items())])): O += o; size += n; k % 40 or print(k, "of", len(by), "minutes,", len(O), "strings", flush=True)
    for end, out in (("near", near), ("far", far)):
        with open(out, "w", newline="") as f: W = csv.writer(f, lineterminator="\n"); W.writerow("encounter start clicks row height tone".split()); W.writerows(sorted(o[1:] for o in O if o[0] == end))
    print(sum(map(len, by.values())), "calls in", len(by), "minutes,", len(O), "strings,", round(size / 1e9, 1), "GB read")


if __name__ == "__main__": main(*sys.argv[1:5])
