"""Recover recorder times from published click spectra without using crop duration."""
from collections import defaultdict
from decimal import Decimal

import numpy as np
from scipy.ndimage import uniform_filter1d
from scipy.signal import find_peaks, welch

from clips import pcm
from forecast import EXTRA, SEC, checked
from review import read


def detail(power):
    log = np.log(power + power.max(axis=1, keepdims=True)*1e-7 + 1e-15)
    fine = log - uniform_filter1d(log, 11, axis=1)
    fine -= fine.mean(axis=1, keepdims=True)
    return fine / np.maximum(1e-10, np.linalg.norm(fine, axis=1, keepdims=True))


def identify(folder, library):
    """Look up peaks first. Use timing and series identity only after the search."""
    identifiers = library[:, :2].astype(int)
    reference = detail(library[:, 10:173])
    matches = defaultdict(list)
    for i in range(1, 1502):
        fs, audio = pcm(folder, i)
        if fs != 120000 or i < 1258:  # leave out the entire calibration block
            continue
        channel = audio[:, 0].astype(float)
        y = np.abs(channel - np.median(channel))
        peaks = find_peaks(y, height=max(10*np.median(y), .02*y.max()), distance=1200)[0]
        peaks = peaks[(peaks >= 240) & (peaks+180 <= len(y))]
        if not len(peaks):
            continue
        snippets = channel[peaks[:, None] + np.arange(-240, 180)]
        power = welch(snippets, fs, nperseg=420, nfft=512)[1]
        features = detail(power[:, 8:171])
        for reverse, values in [(False, features), (True, features[:, ::-1].copy())]:
            scores = values @ reference.T
            best = scores.argmax(axis=1)
            rows = np.arange(len(peaks))
            top = scores[rows, best]
            scores[rows, best] = -2
            for j in np.flatnonzero((top >= .95) & (top - scores.max(axis=1) >= .025)):
                code, which = identifiers[best[j]]
                matches[i, str(code), reverse].append((int(which), int(peaks[j])))
    return matches


def verify(root, folder):
    path = checked(root, "S13/clickspec.csv")
    library = np.loadtxt(path, delimiter=",", skiprows=1)
    if library.shape != (7168, 259):
        raise ValueError("Expected 7,168 S13 spectra")
    index = {r["codaNUM2018"]: r for r in read(checked(root, EXTRA))}
    verified = defaultdict(list)
    accepted = mirrored = reversed_order = 0
    for (i, code, reverse), peaks in identify(folder, library).items():
        if len(peaks) < 2:
            continue
        steps = np.diff([j for j, _ in peaks])
        if reverse:
            mirrored += int((steps > 0).all())
            continue
        reversed_order += int((steps < 0).all())
        if not (steps > 0).all():
            continue
        accepted += 1
        r = index[code]
        n = peaks[-1][0]
        if n > int(r["nClicks"]):
            continue
        gaps = [float(r[f"ICI{j}"] or 0) for j in range(1, n)]
        if not all(g > 0 for g in gaps):
            continue
        times = float(r["TsTo"]) + np.cumsum([0]+gaps)
        offsets = [times[j-1] - sample/120000 for j, sample in peaks]
        if np.ptp(offsets) <= .001:
            start = round(Decimal(f"{np.median(offsets):.8f}") * SEC)
            verified[i].append((code, r["Tag"][2:], start, peaks))
    print("Ordered candidates, time checks, distinct series, mirrored and reversed controls",
          accepted, sum(map(len, verified.values())),
          len({code for result in verified.values() for code, *_ in result}), mirrored, reversed_order)
    return verified
