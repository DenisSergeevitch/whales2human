"""T-1438. Compare grids on a fixed band. No waveform or role labels exported."""
from collections import Counter
import hashlib
from pathlib import Path
import sys

import numpy as np
from scipy import signal
from scipy.fft import rfft, irfft
import soundfile as sf
import xlrd

FIR = signal.firwin(121, 18000, fs=60000, window="hann")
HERE = Path(__file__).resolve().parent
FILES = {"140a": [2, 3, 15, 16], "140b": [11, 12, 13, 14, 25, 19, 21],
         "143a": [1, 2, 3, 4, 5, 6, 7, 9]}


def lags(x, rate):
    n = rate // 100
    v = x[:, n:2*n]
    v = v - v.mean(axis=1, keepdims=True)
    # Twice the window length prevents circular wrap-around at positive lags.
    c = irfft(abs(rfft(v, 2*n))**2)
    if np.any(c[:, 0] <= 0):
        raise ValueError("Constant filtered window")
    lo = (rate + 499) // 500
    a = (abs(c[:, lo:rate//200+1]) / c[:, :1]).mean(axis=0)
    j = np.argmax(a)
    offset = 0.
    if 0 < j < len(a)-1:
        left, mid, right = a[j-1:j+2]
        curvature = left - 2*mid + right
        if curvature:
            offset = np.clip(.5*(left-right)/curvature, -.5, .5)
    return (lo+j + np.array([0., offset, -offset])) * 1e6 / rate


def measure(x):
    v = np.array([np.convolve(row, FIR, "same") for row in x])
    low = lags(signal.resample_poly(v, 147, 200, axis=1), 44100)
    native = lags(v, 60000)
    dense = lags(signal.resample_poly(v, 20, 1, axis=1), 1200000)
    return np.r_[low, native[:2], dense[0]]


def synthetic():
    def pulse(t):
        return np.cos(2*np.pi*8000*t)*np.exp(-.5*(t/.00006)**2)

    t = np.arange(-720, 1080) / 60000
    errors = []
    for delay in range(3100, 3200, 5):
        for sign in (-1, 1):
            x = pulse(t) + sign*.6*pulse(t-delay/1e6)
            errors.append(abs(measure(np.tile(x, (4, 1))) - delay))
    avg = np.mean(errors, axis=0)
    print("synthetic MAE", len(errors), avg)
    if not (avg[1] < avg[0] and avg[-1] < 1):
        raise ValueError("Synthetic guard failed")


def inputs(root):
    pins = {}
    for manifest in ("inputs", "may-audio", "sensor-shape"):
        for line in (HERE / (manifest+".sha256")).read_text().splitlines():
            sha, rel = line.split()
            if rel.startswith("S04/") or manifest == "sensor-shape":
                key = Path(rel).name
                assert pins.setdefault(key, sha) == sha
    for tag, nums in FILES.items():
        for num in nums:
            stem = f"sw{tag}_Coda_{num}"
            sheet, audio = [root / "S04" / (stem+ext) for ext in (".xls", ".flac")]
            for f in (sheet, audio):
                if hashlib.sha256(f.read_bytes()).hexdigest() != pins[f.name]:
                    raise ValueError(f.name)
            yield tag+"-"+str(num), sheet, audio


def read(sheet, audio, estimator=measure):
    x, rate = sf.read(audio, dtype="int16")
    assert rate == 60000 and x.ndim == 1
    table = xlrd.open_workbook(str(sheet)).sheet_by_name("Sheet1")
    rows = [[round(float(v)*rate) for v in table.row_values(i)[4:] if v != ""]
            for i in range(1, table.nrows)]
    marks = np.array([t for row in rows for t in row])
    counts = Counter()
    kept = {}
    for line, row in enumerate(rows, 2):
        times = row[:4]
        if len(times) < 4 or min(np.diff(times)) <= 0:
            counts["marks"] += 1
        elif any(np.count_nonzero(abs(marks-t) < 600) > 1 for t in times):
            counts["near"] += 1
        elif times[0] < 720 or times[-1]+1080 > len(x):
            counts["edge"] += 1
        else:
            windows = np.array([x[t-720:t+1080] for t in times], dtype=float)
            if np.any(np.ptp(windows[:, 600:1200], axis=1) == 0):
                counts["constant"] += 1
            elif abs(windows).max() >= 32735:
                counts["clip"] += 1
            else:
                kept[line] = np.diff(times), estimator(windows)
    assert sum(counts.values()) + len(kept) == len(rows)
    print(sheet.stem, "total", len(rows), "kept", len(kept), dict(counts))
    return kept


def summarize(key, e):
    print(key, len(e), "mean", e.mean(0), "median", np.median(e, axis=0),
          ">50", (e > 50+1e-9).sum(0), ">100", (e > 100+1e-9).sum(0))


def paired(data):
    windows = []
    for a, b in [("140a-15", "140b-19"), ("140a-16", "140b-21")]:
        edges = [(i, j) for i, (x, _) in data[a].items()
                 for j, (y, _) in data[b].items() if max(abs(x-y)) <= 120]
        left, right = Counter(i for i, j in edges), Counter(j for i, j in edges)
        pairs = [(data[a][i][1], data[b][j][1]) for i, j in edges
                 if left[i] == right[j] == 1]
        print("reciprocal", a, b, len(pairs))
        windows.append(pairs)
    if min(map(len, windows)) >= 5 and sum(map(len, windows)) >= 20:
        for i, pairs in enumerate(windows):
            for direction in (0, 1):
                summarize(("paired", i, direction), np.array([
                    abs(p[direction][:2]-p[1-direction][-1]) for p in pairs]))


def main(root):
    np.set_printoptions(precision=4)
    synthetic()
    data = {key: read(sheet, audio) for key, sheet, audio in inputs(root)}
    for day in ("140", "143"):
        by_file = []
        for key, rows in data.items():
            if not key.startswith(day) or key in ("140b-19", "140b-21") or not rows:
                continue
            e = np.array([abs(v[:-1]-v[-1]) for gaps, v in rows.values()])
            for line, errors in zip(rows, e):
                print("row", key, line, errors)
            summarize(key, e)
            by_file.append(e)
        if not by_file:
            print(day, "insufficient")
            continue
        all_rows = np.vstack(by_file)
        summarize(day, all_rows)
        means = np.array([e.mean(0) for e in by_file])
        diff = means[:, 0]-means[:, 1]
        print(day, "equal file", means.mean(0), "gain", diff.mean())
        if len(means) < 2 or len(all_rows) < 20:
            print(day, "insufficient")
            continue
        omit = (diff.sum()-diff)/(len(diff)-1)
        gross = (all_rows > 100+1e-9).sum(0)
        print(day, "omit", omit, "pass", bool(diff.mean() >= 1 and
              min(omit) > 0 and gross[1] <= gross[0]))
    paired(data)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
