"""Independently histogram individual time differences instead of FFT correlation."""

import hashlib
import sys
from itertools import product
from pathlib import Path
from statistics import median

import numpy as np
import soundfile
import xlrd
from scipy import signal


def events(path):
    pins = Path(__file__).resolve().parents[1] / "sensor-shape.sha256"
    for file in (path, path.with_suffix(".xls")):
        if (
            hashlib.sha256(file.read_bytes()).hexdigest() + "  " + file.name
            not in pins.read_text().splitlines()
        ):
            raise ValueError(file.name)
    book = xlrd.open_workbook(str(path.with_suffix(".xls"))).sheets()[0]
    times = [
        tuple(float(z) for z in book.row_values(i, 4) if z != "")
        for i in range(1, book.nrows)
        if book.cell_value(i, 0) != ""
    ]
    x, sr = soundfile.read(str(path), dtype="int16")
    y = signal.sosfiltfilt(
        signal.butter(4, [2000 / (sr / 2), 24000 / (sr / 2)], "band", output="sos"), x / 32768.0
    )
    bins = len(y) // 60
    rms = np.linalg.norm(y[: 60 * bins].reshape(bins, 60), axis=1)
    limit = np.empty(bins)
    for start in range(0, bins, 1000):
        limit[start : start + 1000] = 5 * np.median(rms[start : start + 1000])
    candidates = signal.find_peaks(rms, height=limit, distance=10)[0]
    peaks = {}
    for width in (100, 500):
        bad = np.zeros(bins, bool)
        for t in (t for series in times for t in series):
            centre = t * 1000 - 0.5
            bad[
                max(0, int(np.ceil(centre - width - 1e-6))) : int(np.floor(centre + width + 1e-6))
                + 1
            ] = True
        peaks[width] = candidates[~bad[candidates]]
    return times, peaks, bins, len(x) / 120


def calculation(a, b, n, m):
    delta = np.subtract.outer(b, a).ravel()
    hist = np.bincount(delta + n - 1, minlength=m + n - 1)
    cum = np.pad(hist, (5, 4)).cumsum()
    counts = cum[9:] - cum[:-9]
    best = counts.max()
    h = np.flatnonzero(counts == best)[0]
    other = np.r_[counts[: max(0, h - 5000)], counts[h + 5001 :]]
    if best < 20 or best < 3 * np.quantile(other, 0.999):
        return None
    return np.median(delta[abs(delta - (h - n + 1)) <= 4])


def run(root):
    pairs = {}
    for id_ in ("a15", "a16", "b19", "b21"):
        pairs[id_] = events(root / f"sw140{id_[0]}_Coda_{id_[1:]}.flac")
    for first, second in product(("a15", "a16"), ("b19", "b21")):
        ar, ap, n, mid = pairs[first]
        br, bp, m, _ = pairs[second]
        links = []
        for i, j in product(range(len(ar)), range(len(br))):
            if len(ar[i]) == len(br[j]) >= 4:
                offsets = [1000 * (b - a) for a, b in zip(ar[i], br[j])]
                if (
                    max(offsets) - min(offsets) <= 10.000001
                    and max(abs(np.diff(offsets))) <= 5.000001
                ):
                    links.append((i, j, median(offsets)))
        targets = [
            (ar[i][0] * 1000, t)
            for i, j, t in links
            if sum(i == u or j == v for u, v, _ in links) == 1
        ]
        for ms, rev in ((100, False), (500, False), (100, True)):
            q = m - 1 - bp[ms] if rev else bp[ms]
            before, after = [
                calculation(ap[ms][mask], q, n, m)
                for mask in (ap[ms] + 0.5 < mid - 1000, ap[ms] + 0.5 > mid + 1000)
            ]
            pred = [(d, before if t >= mid else after) for t, d in targets]
            errors = [abs(d - f) for d, f in pred if f is not None]
            print(
                first,
                second,
                ms,
                int(rev),
                before,
                after,
                "references/decided/hit10",
                len(targets),
                len(errors),
                sum(x <= 10.000001 for x in errors),
            )


if __name__ == "__main__":
    run(Path(sys.argv[1]))
