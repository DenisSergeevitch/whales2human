"""Where in the archive are sperm whales? One hydrophone, five minutes every few hours. Says nothing about directions.

    python3 seek.py PLACE FROM TO HOURS OUT.csv [H2]      e.g. BACNH 2021-04-01 2021-12-01 3 seek-BACNH-2021.csv

A click is a peak of the envelope from 2 to 5.5 kHz at least 12 dB above the middle of its surroundings (2 s), the highest within 30 ms. Clicks that stand out more by 6 dB from
8 to 15 kHz are of dolphins and beaked whales and left out. A train is a row of at least 8 clicks whose intervals lie between 0.4 and 1.6 s and change by less than a tenth from one
to the next. Dense noise of ships makes long rows by chance, so the longest row is also looked for after every click was moved at random by up to 0.2 s, five times. A file has a whale if its
longest row has at least 12 clicks and twice as many as the longest one after moving. Rows whose intervals vary by less than 1% are machines and counted apart."""
import csv
import io
import re
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import soundfile as sf
from scipy.ndimage import maximum_filter1d
from scipy.signal import butter, sosfilt

import archive as A

RATE, LOW, HIGH = 4000, (2000.0, 5500.0), (8000.0, 15000.0)                  # envelope values a second, bands
OVER, NEAR = 10 ** (12 / 20), 0.03


def envelope(x, fs, band):
    y = sosfilt(butter(4, band, "band", fs=fs, output="sos"), x.astype(np.float32))
    k = fs // RATE
    return np.sqrt(np.maximum((y[:len(y) // k * k].reshape(-1, k) ** 2).mean(1), 1e-12))


def clicks(e, high):
    n = 2 * RATE
    m = len(e) // n
    floor = np.median(e[:m * n].reshape(m, n), 1)
    base = np.repeat(floor, n)
    e = e[:m * n]
    p = np.flatnonzero((e == maximum_filter1d(e, int(2 * NEAR * RATE) + 1)) & (e > OVER * base))
    top = maximum_filter1d(high[:m * n], 21)[p] / np.repeat(np.median(high[:m * n].reshape(m, n), 1), n)[p]                  # within 2.5 ms
    up = e[p] / base[p]
    return p / RATE, 20 * np.log10(up), 20 * np.log10(top), 20 * np.log10(np.median(floor))


def trains(t, lo=0.4, hi=1.6, change=0.1, least=8):
    """longest rows of clicks that keep their beat, longest first, no click twice"""
    n = len(t)
    if n < least or n > 6000:
        return []
    best, back = {}, {}
    for j in range(n):
        for i in range(np.searchsorted(t, t[j] - hi), np.searchsorted(t, t[j] - lo)):
            d, b, q = t[j] - t[i], 2, None
            for h in range(np.searchsorted(t, t[i] - d * (1 + change)), np.searchsorted(t, t[i] - d * (1 - change))):
                if best.get((h, i), 0) + 1 > b:
                    b, q = best[h, i] + 1, h
            best[i, j], back[i, j] = b, q
    out, used = [], set()
    for (i, j), b in sorted(best.items(), key=lambda q: -q[1]):
        if b < least:
            break
        row = [j]
        while i is not None:
            row.append(i)
            i, j = back[i, j], i
        row = row[::-1]
        if not used.intersection(row):
            used.update(row)
            out.append(np.array(row))
    return out


def one(name):
    try:
        x, fs = sf.read(io.BytesIO(A.get("archivefile/download", filename=name)), dtype="float32")
    except (RuntimeError, sf.LibsndfileError) as e:
        return [name] + [""] * 9 + [type(e).__name__]
    if len(x) < 2 * fs:                                                      # too short to tell a click from the noise around it
        return [name] + [""] * 9 + ["TooShort"]
    return [name] + look(x, fs)


def look(x, fs):
    e = envelope(x, fs, LOW)
    t, up, top, floor = clicks(e, e)
    all_ = len(t)
    if all_ >= 8:                                                            # else no row is possible
        t, up, top, floor = clicks(e, envelope(x, fs, HIGH))
        t = t[top < up + 6]
    rng, chance = np.random.default_rng(0), 0
    for _ in range(5):
        r = trains(np.sort(t + rng.uniform(-0.2, 0.2, len(t))))
        chance = max([chance] + [len(q) for q in r])
    whale = machine = longest = 0
    pace = []
    for r in trains(t):
        d = np.diff(t[r])
        if np.std(d) / np.mean(d) < 0.01:
            machine += len(r)
        else:
            whale += len(r)
            longest = max(longest, len(r))
            pace.append(np.median(d))
    return [fs, round(len(x) / fs), all_, len(t), whale, longest, chance, machine, round(floor), " ".join(f"{p:.2f}" for p in pace[:6])]


def names(place, start, end, hours, h="H2"):
    """one FLAC file every so many hours"""
    first, day, last = {}, np.datetime64(start), np.datetime64(end)
    while day < last:
        to = min(day + np.timedelta64(10, "D"), last)
        try:
            f = [x["filename"] for x in A.files(f"{place}.{h}", f"{day}T00:00:00.000Z", f"{to}T00:00:00.000Z", ext="flac")]
        except RuntimeError:
            f = []
        for n in sorted(f):
            q = re.search(r"_(\d{8})T(\d\d)\d{4}\.\d+Z\.flac$", n)
            if q and int(q[2]) % hours == 0:
                first.setdefault(q.groups(), n)
        day = to
    return [first[k] for k in sorted(first)]


def main():
    place, start, end, hours, path = sys.argv[1:6]
    todo = names(place, start, end, int(hours), *sys.argv[6:7])
    print(len(todo), "files", flush=True)
    with open(path, "w", newline="") as f, ProcessPoolExecutor(6) as ex:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("file rate seconds clicks low_clicks in_trains longest longest_by_chance in_machine_trains noise pace".split())
        for r in ex.map(one, todo, chunksize=1):
            w.writerow(r)
            f.flush()


if __name__ == "__main__":
    main()
