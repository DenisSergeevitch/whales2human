"""Usage: python3 -s -E experiments/aeon_species.py CLICKS_DIR FILES.csv OUT.csv [--procs N] | --test

Which files of AEON's Northeast Channel recorder hold sperm whale trains? For each four-channel file, the one-minute 512 kHz
files of the same recorder just before and just after it are streamed and only counts and levels are kept. One animal at a
time: nothing here compares two trains. The rule is that of our separate species check of 78 files (aeon-coupling-plan.md).

clear:  in a neighbouring minute at least 12 evenly spaced clicks (0.3 to 1.5 s) are strongest below 16.5 kHz, stand 8 dB
        over the noise there and lose 15 dB or more towards 24-40 kHz, where dolphins, pilot and beaked whales are strongest
likely: such clicks are too faint for the last two limits, or the file itself holds 100 clicks in whale tracks
thin:   neither. Thin files are not used

It stops unless every listed file has its click table. OUT.csv is written only if no neighbouring minute failed to download.
"""

import argparse
import csv
import io
import json
import multiprocessing
import sys
import urllib.parse
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import aeon_coupling as ac

API = "https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o?"
LOW, HIGH = (3000, 16000), (22000, 120000)  # Hz
EVEN, STEP, LIKE = 0.08, (0.3, 1.5), 10.0  # share of the step; s; dB between clicks of one train
CHAIN, PEAK, OVER, DROP, TRACKED = 12, 16.5, 8.0, 15.0, 100  # clicks; kHz; dB; dB; clicks
DOLPHINS = 100  # high clicks in the two minutes
NAMES = ("before_or_after", "low_clicks", "evenly_spaced", "peak_khz", "low_db", "high_db", "high_clicks")


def peaks(x, fs, band, up, dead):
    """Samples and levels (dB over the median) of clicks in a band."""
    from scipy.signal import butter, find_peaks, sosfiltfilt

    y, k = sosfiltfilt(butter(3, band, "bandpass", fs=fs, output="sos"), x), int(fs * 0.0002)
    e = (y[: len(y) // k * k].reshape(-1, k) ** 2).mean(1)
    floor = np.median(e) / 0.7
    p = find_peaks(e, height=floor * up, distance=int(dead * fs / k))[0]
    return p * k + k // 2, 10 * np.log10(e[p] / floor)


def chained(t, level):
    """Which clicks belong to four evenly spaced ones of like level?"""
    mark = np.zeros(len(t), bool)
    for i in range(len(t)):
        for j in range(i + 1, len(t)):
            step = t[j] - t[i]
            if step > STEP[1]:
                break
            if step < STEP[0] or abs(level[j] - level[i]) > LIKE:
                continue
            got = [i, j]
            while len(got) < 4:
                due = 2 * t[got[-1]] - t[got[-2]]
                near = [q for q in range(*np.searchsorted(t, [due - EVEN * step, due + EVEN * step])) if q > got[-1] and abs(level[q] - level[i]) < LIKE]
                if not near:
                    break
                got.append(min(near, key=lambda q: abs(t[q] - due)))
            if len(got) == 4:
                mark[got] = True
    return mark


def minute(x, fs):
    """Counts and levels of one minute, in the order of NAMES without the first."""
    x = x - x.mean()
    p, level = peaks(x, fs, LOW, 15, 0.03)
    many = len(peaks(x, fs, HIGH, 40, 0.002)[0])
    good = (p > 0.05 * fs) & (p < len(x) - 0.05 * fs)
    p, level = p[good], level[good]
    m = chained(p / fs, level) if 4 <= len(p) <= 3000 else np.zeros(len(p), bool)
    if m.sum() < 8:
        return len(p), int(m.sum()), np.nan, np.nan, np.nan, many
    q = p[m][np.argsort(-level[m])[: max(8, int(0.7 * m.sum()))]]
    n, w, before = 4096, np.hanning(4096), int(0.012 * fs)
    s, o = (np.mean([abs(np.fft.rfft(x[i - n // 4 - b : i - n // 4 - b + n] * w)) ** 2 for i in q], 0) for b in (0, before))
    f = np.fft.rfftfreq(n, 1 / fs) / 1000
    thirds = 2 ** (np.arange(0, 22) / 3)
    net = [(s - o)[(f >= c / 2 ** (1 / 6)) & (f < c * 2 ** (1 / 6))].sum() for c in thirds]
    db = [10 * np.log10(max(s[k].sum() / o[k].sum() - 1, 1e-3)) for a, b in ((4, 8), (8, 16), (24, 40)) for k in [(f >= a) & (f < b)]]
    return len(p), int(m.sum()), float(thirds[int(np.argmax(net))]), max(db[:2]), db[2], many


def grade(minutes, tracked):
    low = [m for m in minutes if m[2] >= CHAIN and m[3] < PEAK]
    if any(m[4] >= OVER and m[4] - m[5] >= DROP for m in low):
        return "clear"
    return "likely" if low or tracked >= TRACKED else "thin"


def neighbours(path, seconds):
    """The last 512 kHz file that starts in the 130 s before the file, and the first in the 130 s after its end."""
    head, name = path.split("/audio/AMAR")
    head, (recorder, at) = head.replace(".1-2-3-4.16000", ".1.512000") + "/audio/", ("AMAR" + name).split(".")[:2]
    at, found = datetime.strptime(at, "%Y%m%dT%H%M%SZ"), []
    for hour in sorted({f"{at + timedelta(seconds=s):%Y%m%dT%H}" for s in (-130, seconds + 130)}):
        q = {"prefix": f"{head}{recorder}.{hour}", "fields": "items(name)"}
        found += [i["name"] for i in json.loads(ac.get(API + urllib.parse.urlencode(q))).get("items", [])]
    off = sorted(((datetime.strptime(n.split(".")[-2], "%Y%m%dT%H%M%SZ") - at).total_seconds(), n) for n in found)
    return [q for q in off if -130 <= q[0] < 0][-1:] + [q for q in off if 0 < q[0] < seconds + 130][:1]


def one(job):
    import soundfile as sf

    folder, row = job
    z = np.load(folder / f"{Path(row['path']).stem}.npz")
    tracked, minutes = sum(len(t.t) for t in ac.singles(z["c"])), []
    try:
        for off, name in neighbours(row["path"], float(z["seconds"])):
            x, fs = sf.read(io.BytesIO(ac.get(ac.BUCKET + urllib.parse.quote(name))), dtype="float64", always_2d=True)
            if fs == 512000:
                minutes.append(("before" if off < 0 else "after", *minute(x[:, 0], fs)))
            del x
    except Exception as e:
        return row, tracked, minutes, repr(e)
    return row, tracked, minutes, ""


def self_test():
    rng, fs = np.random.default_rng(0), 512000
    t = np.arange(int(0.002 * fs)) / fs
    noise = rng.normal(size=12 * fs) * 0.01
    for khz, step, want in ((6, 0.5, "clear"), (35, 0.5, "thin"), (6, 0.1, "thin")):
        x = noise.copy()
        for s in np.arange(0.4, 11.5, step):
            i = int((s + 0.004 * rng.normal()) * fs)
            x[i : i + len(t)] += np.exp(-(((t - 5e-4) / 1.2e-4) ** 2)) * np.sin(2 * np.pi * khz * 1000 * t)
        m = minute(x, fs)
        assert (grade([("before", *m)], 0) == want) or step == 0.1, (khz, step, m)
        assert (m[5] > 15) == (khz == 35)
    assert grade([], 100) == "likely" and grade([], 99) == "thin"
    print("self-tests passed")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder", type=Path, nargs="?")
    ap.add_argument("files", type=Path, nargs="?")
    ap.add_argument("out", type=Path, nargs="?")
    ap.add_argument("--procs", type=int, default=1)
    ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    if a.test:
        return self_test()
    with a.files.open(newline="") as f:
        rows = list(csv.DictReader(f))
    ac.scanned(a.folder, [r for r in rows if r.get("species") != "thin"])  # --scan leaves out files already graded thin
    jobs = [(a.folder, r) for r in rows if ac.intact(a.folder, r)]
    part = a.out.with_suffix(".part")
    count, failed = {}, 0
    with multiprocessing.get_context("fork").Pool(a.procs, maxtasksperchild=20) as pool, part.open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["file", "grade", "dolphins", "tracked_clicks", *NAMES, *NAMES])
        for row, tracked, m, bad in pool.imap(one, jobs):
            g = grade(m, tracked)
            count[g], failed = count.get(g, 0) + 1, failed + bool(bad)
            if bad:
                print(row["path"], bad, flush=True)
            flat = [round(v, 1) if isinstance(v, float) else v for q in m for v in q]
            w.writerow([Path(row["path"]).stem, g, int(sum(q[6] for q in m) >= DOLPHINS), tracked, *flat])
            f.flush()
    print(len(jobs), "files", count, "failed", failed, flush=True)
    if failed:
        raise SystemExit(f"{failed} of {len(jobs)} files lack a neighbouring minute, so {a.out} was not written; run again")
    part.replace(a.out)


if __name__ == "__main__":
    main()
