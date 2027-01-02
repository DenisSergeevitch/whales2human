"""Independent July matching after the shared reference peak selection."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import hawaii_pace as hp


def best(y, ref, span):
    windows = np.lib.stride_tricks.sliding_window_view(y.astype(float), 50)
    dots = np.einsum("ij,j->i", windows, ref)
    energy = np.einsum("ij,ij->i", windows, windows)
    scores = dots / np.maximum(1e-20, np.sqrt(energy * np.dot(ref, ref)))
    loc = scores.argmax()
    rival = max(0., scores[:max(0, loc-6)].max(initial=0.),
                scores[loc+7:].max(initial=0.))
    return loc-span, float(scores[loc]), round(float(scores[loc]-rival), 3)


def check(path):
    data, bins = hp.reference_peaks(path)
    six = clear = mismatch = passed = 0
    for start in bins:
        base = start*100
        t = base + abs(data[0, base:base+100]).argmax()
        ref = data[0, t-25:t+25].astype(float)
        delays, margins = [], []
        for k, span in enumerate([85, 165, 2800, 2800, 2800], 1):
            lag, score, margin = best(data[k, t-25-span:t+25+span], ref, span)
            if (round(score, 3) if k == 5 else score) < .55:
                break
            delays.append(lag)
            margins.append(margin)
        else:
            six += 1
            if min(margins) < .035:
                continue
            clear += 1
            left, right = np.diff([0, *delays[:2]]), np.diff(delays[2:])
            if abs(left[0]-right[0]) > 10:
                mismatch += 1
            elif all(abs(u-v) <= 5 and abs(u) <= 74 for u, v in (left, right)):
                passed += 1
    print(path.name, six, clear, mismatch, passed, flush=True)


if __name__ == "__main__":
    for line in Path(hp.__file__).with_name("hawaii-pace.sha256").read_text().splitlines():
        name = line.split()[1]
        if name.startswith("1706"):
            check(Path(sys.argv[1])/name)
