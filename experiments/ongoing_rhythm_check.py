"""Independent paired calculation for #1209. Run after the full checksum-verified screen."""

import json
from math import log
from pathlib import Path
from statistics import median, mean
import subprocess
import sys

import numpy as np
from scipy.signal import butter, find_peaks, sosfiltfilt
import xlrd

F = 60_000


def load(root, stem):
    path = root / stem
    pcm = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", str(path.with_suffix(".flac")), "-f", "s16le", "-"]
    )
    x = np.frombuffer(pcm, "<i2").astype(float) / 32768
    t = xlrd.open_workbook(path.with_suffix(".xls")).sheet_by_index(0)
    filtered = sosfiltfilt(butter(3, [2500, 20000], fs=F, btype="bandpass", output="sos"), x)
    return t, filtered, np.convolve(filtered**2, np.ones(12) / 12, mode="same")


def candidates(data, line, shift):
    sheet, _, e = data
    row = sheet.row_values(line - 1)
    assert row[:2] == [7, 0]
    a, b = [round(s * F) + shift * F for s in (row[4], row[10])]
    noise = np.median(e[a - 61200 : a - 1200])
    peaks = find_peaks(e[a - 120000 : b + 180001], height=64 * noise, distance=720)[0] + a - 120000
    return b, [peaks[peaks < a - 600] - b, peaks[peaks >= b + 18000] - b]


def check(A, B, line, shift, original):
    a, xs = candidates(A, line, shift)
    b, ys = candidates(B, line, shift)

    def score(i):
        u = A[1][a + i - 300 : a + i + 300]
        v = np.lib.stride_tricks.sliding_window_view(B[1][b + i - 900 : b + i + 900], 600)
        den = np.sqrt(np.einsum("ij,ij->i", v, v) * np.dot(u, u))
        r = abs(np.einsum("ij,j->i", v, u) / den)
        k = int(r.argmax())
        return k - 600, r[k]

    pairs = []
    for left, right in zip(xs, ys):
        mutual = []
        for i in left:
            j = min(right, key=lambda t: abs(t - i))
            if abs(i - j) <= 600 and min(left, key=lambda t: abs(t - j)) == i:
                mutual.append((i, j, *score(i)))
        pairs.append(mutual)
    lag = median([p[2] for p in pairs[0] if p[3] >= 0.5])
    kept = [[p for p in side if abs(p[2] - lag) <= 90 and p[3] >= 0.4] for side in pairs]
    for phase, stored in zip(kept, original["tracks"], strict=True):
        np.testing.assert_allclose(phase, stored, rtol=0, atol=1e-7)
    values = []
    for channel in (0, 1):
        pre, post = (np.diff([p[channel] for p in phase]) / 60 for phase in kept)
        gaps = [median(pre), median(post)]
        expected = [original["before"], original["after"]] if not channel else original["b_gaps"]
        np.testing.assert_allclose(gaps, np.array(expected) * 1000, atol=1e-8, rtol=0)
        values.append(log(gaps[1] / gaps[0]))
        print(
            line,
            shift,
            "AB"[channel],
            "ms",
            np.round(gaps, 3).tolist(),
            "change %",
            round(100 * (gaps[1] / gaps[0] - 1), 3),
            "pre halves ms",
            np.round([median(pre[:2]), median(pre[-2:])], 3).tolist(),
        )
    return values


def main():
    directory = Path(sys.argv[1]) / "S04"
    a, b = (load(directory, n) for n in ("sw140a_Coda_15", "sw140b_Coda_19"))
    with open(sys.argv[2]) as src:
        items = [
            r
            for r in map(json.loads, src)
            if r.get("role") == "00" and r["threshold"] == 0.4 and not r["shift"]
        ]
    results = []
    for r, line, shift in zip(items, (2, 6), (8, -8), strict=True):
        assert r["offset"] == shift
        results.append((check(a, b, line, 0, r), check(a, b, line, shift, r["control"])))
    for k in (0, 1):
        print(
            "AB"[k],
            "absolute log",
            *[round(mean(abs(t[i][k]) for t in results), 6) for i in (0, 1)],
        )


if __name__ == "__main__":
    main()
