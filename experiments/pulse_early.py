"""T-85. Forecast an inverted arrival before observing any repeat in S09."""
import argparse
from pathlib import Path
import sys

import numpy as np
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter, resample_poly, sosfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pulse_path import BAND, inputs, locate, predict, slide, snippet

DEPTH = {"A": 10.2, "B": 19.1, "C": 19.4, "D": 9.6}
MANIFEST = Path(__file__).with_suffix(".sha256")
GAPS = np.arange(150, 701)
CUTS = (.65, .50, .75, None)


def triggers(top):
    # A centered RMS uses samples -15 to +14. Freeze noise before 2 s.
    energy = abs(uniform_filter1d(top*top, 30))
    hits = np.flatnonzero(energy >= 64*np.median(energy[:199980]))
    next_ok = 200000
    for i in hits[np.diff(hits, prepend=-200) > 150]:
        if i >= next_ok and i+900 < len(top):
            yield i+np.argmax(energy[i:i+30])
            next_ok = i+1500


def agreement(waves, starts, extra):
    """Weakest channel at every Top lag, in four fixed geometries/signs."""
    # Compute dot products for offsets 100..750 on each channel.
    c = np.array([slide(y, t+425, -snippet(y, t), 325)[0] for y, t in zip(waves, starts)])
    i = GAPS-100
    def weakest(d, sign):
        return np.minimum(sign*c[0, i], (sign*c[1:, i+d]).min(axis=0))
    return np.array([weakest(extra, 1), weakest(0, 1), weakest(-extra, 1),
                     weakest(extra, -1)])


def fractional(waves, starts):
    """Allow a common 1–7 ms gap and independent ±20 µs jitter on a 1 µs grid."""
    curves = []
    for y, s in zip(waves, starts):
        block = resample_poly(y[s:s+800], 10, 1)
        # Sample each 60-point window at the original rate, varying its origin.
        windows = np.lib.stride_tricks.sliding_window_view(block, 591)[680:6721, ::10]
        ref = snippet(y, s)
        norm = np.linalg.norm(windows, axis=1)*np.linalg.norm(ref)
        corr = abs(windows @ ref)/np.maximum(norm, 1e-18)
        curves.append(np.lib.stride_tricks.sliding_window_view(corr, 41).max(axis=1))
    return np.min(curves, axis=0).max()


def challenge(bands, t, first, lag, extra, counts):
    """After scoring, allow the common gap to vary freely in either sign."""
    starts = t+np.r_[0, first]
    weak, free = [], []
    for waves in bands:
        # Lags 98..702. Maximize absolute value within ±2 before taking minimum.
        dots = np.array([slide(y, s+400, -snippet(y, s), 302)[0]
                         for y, s in zip(waves, starts)])
        weak.append(min(dots[np.arange(4), lag-98+np.array([0, extra, extra, extra])]))
        bank = np.lib.stride_tricks.sliding_window_view(abs(dots), 5, axis=1)
        free.append(bank.max(axis=2).min(axis=0).max())
    if min(weak) < .75:
        return
    counts[0] += 1
    if max(free) >= .65:
        return
    counts[1] += 1
    second = locate(bands[0], t+lag)
    if second is None or min(second-first) < 5 or max(abs(second-first-extra)) > 2:
        return
    counts[2] += 1
    fine = [fractional(waves, starts) for waves in bands]
    print("case", t, lag, extra, *first, *second, *[f"{x:.6f}" for x in weak+free+fine])


def measure(data, depth, details, stress):
    waves = [sosfilt(BAND, row) for row in data]
    extra = np.rint(predict(GAPS, depth)).astype(int)
    passed, bands = [0, 0, 0], [waves]
    n = matched = 0
    centers, scores, curves = [], [], []
    for t in triggers(waves[0]):
        n += 1
        first = locate(waves, t)
        if first is None:
            continue
        matched += 1
        e = round(-2*first.mean()/predict(1, depth))
        if not 200 <= e <= 650:
            continue
        # Forecast fixed using samples through t+65. No target before t+79.
        centers.append(e)
        signals = agreement(waves, t+np.r_[0, first], extra)
        win = abs(GAPS-e) <= 50
        best = signals[:, win].max(axis=1)
        scores.append(best)
        curves.append(signals[0])
        at = np.argmax(signals[0, win])
        if stress and best[0] >= .65:
            if len(bands) == 1:
                wide = butter(3, [2000, 35000], fs=100000, btype="bandpass", output="sos")
                bands.append([sosfilt(wide, row) for row in data])
            challenge(bands, t, first, GAPS[win][at], extra[win][at], passed)
        if details:
            print("early", t, *first, e, GAPS[win][at], extra[win][at],
                  *[f"{v:.7f}" for v in best], int(best[0] >= .65))
    k = len(scores)
    print("trigger matched issued", n, matched, k)
    if stress:
        print("two bands, free gap excluded, second located", *passed)
    if not k:
        return 0, None
    scores, curves = np.array(scores), np.array(curves)
    # Each other window visits this event once in the nonzero rotations.
    # Repeated window centers retain their multiplicity.
    unique, counts = np.unique(centers, return_counts=True)
    other = np.array([curves[:, abs(GAPS-e) <= 50].max(axis=1) for e in unique])
    print("hits, echo zero opposite same", (scores >= .65).sum(axis=0))
    out = []
    for cut in CUTS:
        own, all_windows = (scores, other) if cut is None else (scores >= cut, other >= cut)
        rotated = ((counts @ all_windows.sum(axis=1)-own[:, 0].sum())/(k*(k-1))
                   if k > 1 else np.nan)
        out.append(np.r_[own.mean(axis=0), rotated])
    print("echo zero opposite same rotated, .65 .50 .75 mean", np.array(out).round(6))
    return k, np.array(out)


def recordings(args):
    if not args.reuse:
        yield from inputs(args.root, False, args.download, MANIFEST, DEPTH)
        return
    for stem, pilot in [("pulse_path", False), ("pulse_path", True), ("pulse_direction", False)]:
        yield from inputs(args.root, pilot, args.download, MANIFEST.with_name(stem+".sha256"), DEPTH)


def run(args):
    days = {}
    for day, buoy, data in recordings(args):
        print(day, buoy, flush=True)
        count, row = measure(data, DEPTH[buoy], args.details, args.challenge)
        if count >= 10:
            days.setdefault(day, []).append(row)
    if not days:
        return
    scores = np.array([np.mean(rows, axis=0) for rows in days.values()])
    print("Dates", list(days))
    print("Daily", scores[:, 0].round(6))
    print("Date means", scores.mean(axis=0).round(6))
    gains = scores[:, 0, :1]-scores[:, 0, 1:]
    if len(days) > 1:
        print("Omit one date, gains", ((gains.sum(axis=0)-gains)/(len(days)-1)).round(6))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--download", action="store_true", help="retrieve missing S09 slices")
    parser.add_argument("--details", action="store_true", help="sample index, offsets, E, best gap, extra, scores and hit")
    parser.add_argument("--challenge", action="store_true", help="stress test early hits after scoring")
    parser.add_argument("--reuse", action="store_true", help="exploratory replay on the 15 earlier dates only")
    run(parser.parse_args())
