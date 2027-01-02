"""Post-review check of the companion peaks reported on PR 5032."""

import json
from pathlib import Path
import sys

import numpy as np
from scipy import ndimage, signal

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import audio


def midpoint(case):
    receivers = np.array(case["receiver"])
    image = np.array(case["xyz"]) * [1, 1, -1]
    dist = np.linalg.norm(receivers - image, axis=1)
    w = np.linalg.solve(receivers[1:] - receivers[0], dist[0] - dist[1:])
    delta = 2 * (dist[0] - (image - receivers[0]) @ w) / (w @ w - 1)
    q = image + delta * w
    assert q[2] > 0
    np.testing.assert_allclose(
        np.linalg.norm(receivers - q, axis=1), dist + delta, atol=1e-8, rtol=0
    )
    m = (receivers[0] + receivers[1]) / 2
    return (
        abs(np.linalg.norm(q - m) - np.linalg.norm(image - m) - delta)
        * 1000
        / case["c"]
    )


def run(folder):
    raw = audio.raw5(folder)
    assert not raw[:, 1].any()
    print("Channel 2 is zero over the full minute.")
    first = [g[0] for g in audio.groups(audio.marks())]
    fs = 288000
    ticks = np.rint(np.arange(30, 701) * fs / 10000).astype(int)
    offsets = np.array([-1, 1])[:, None] * ticks
    print("train phone n | earlier ms dB | later ms dB")
    patterns = {412: [], 413: []}
    later = {412: [], 413: []}
    for phone in audio.CH:
        x = raw[42 * fs : 49 * fs, phone - 1].astype(float)
        y = signal.sosfiltfilt(audio.BAND, x)
        power = ndimage.uniform_filter1d(y * y, 289)
        for tag, n in [(412, 9), (413, 8)]:
            group = [r for r in first if r.track == tag]
            assert len(group) == n
            centers = np.array([4 * r.at(phone) - 42 * fs for r in group])
            margin = ticks[-1] + 144
            assert min(centers) >= margin and max(centers) + margin < len(x)
            idx = centers[:, None, None] + offsets
            ratios = power[idx] / power[centers, None, None]
            assert ratios.min() > 0
            med = np.median(10 * np.log10(ratios), axis=0)
            # Report boundary winners before restricting to interior peaks.
            for side, best in enumerate(med.argmax(axis=1)):
                if best in (0, len(ticks) - 1):
                    ms = offsets[side, best] * 1000 / fs
                    print("edge", tag, phone, f"{ms:.1f} {med[side, best]:.1f}")
            peaks = [signal.find_peaks(row)[0] for row in med]
            k = [p[np.argmax(row[p])] for p, row in zip(peaks, med)]
            delays = offsets[np.arange(2), k] * 1000 / fs
            levels = med[np.arange(2), k]
            print(
                tag,
                phone,
                n,
                f"{delays[0]:.1f} {levels[0]:.1f} {delays[1]:.1f} {levels[1]:.1f}",
            )
            patterns[tag].append(
                np.median([r.at(phone) - r.at(1) for r in group]) / audio.MS
            )
            later[tag].append(delays[1])
    lag = np.array(later[413])
    diff = np.array(patterns[413]) + lag - lag[0] - patterns[412]
    print("B companion minus A, relative to phone 1 (ms)", np.round(diff, 3))
    cases = json.loads((HERE / "cases.json").read_text())
    for name in ("mid", "spread"):
        print(name, "midpoint timing difference (ms)", round(midpoint(cases[name]), 3))


if __name__ == "__main__":
    run(Path(sys.argv[1]))
