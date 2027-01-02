"""Recount timing in ticks and independently rescore with direct energy sums."""
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.signal import sosfiltfilt

HERE = Path(__file__).resolve().parent
main = runpy.run_path(str(HERE / "check.py"))
inputs = main["inputs"]
F = 16000


def score(pair, time, width, sos):
    start = max(0, round(time * F) // 160 * 160 - 40000)
    center, hw = round(time * F) - start, round(width * F)
    idx = np.arange(center - hw, center + hw + 1)
    power = sosfiltfilt(sos, pair)**2
    energy = np.array([np.convolve(z, np.ones(128)/128, mode="valid")
                       for z in np.pad(power, ((0, 0), (64, 63)), mode="symmetric")])
    grid = np.pad(energy[:, ::160], ((0, 0), (150, 150)), mode="symmetric")
    floor = np.array([np.median(grid[:, k:k+301], axis=1)
                      for k in range(idx[0]//160, idx[-1]//160 + 1)])
    ratio = energy[:, idx] / floor[idx//160 - idx[0]//160].T.clip(min=1e-20)
    return ratio.max(axis=1), idx[ratio.argmax(axis=1)] + start


def recount(root, p, queries):
    # Same paired PCM, bandpass and timing. Separate selection and injection.
    bank, targets = [], []
    for name in sorted(queries):
        rows = queries[name]
        _, data = inputs["cuts"](root, name, rows, p["manifest"]()[name])

        def pair(t):
            c = round(t * F) // 160 * 160
            return data[c].astype(float) * 2.0**-31

        def probe(t, width):
            return score(pair(t), t, width, p["SOS"])[0]

        for q in rows:
            baseline = np.minimum(probe(q.a, .025), probe(q.b, .025))
            if min(baseline) < 4:
                continue
            mid = (q.a + q.b) / 2
            if q.target is None:
                peak = probe(mid, q.width)[0]
                if peak < 4 or 8 * peak < baseline[0]:
                    targets.append((name, q, baseline, pair(mid)))
            elif probe(q.target, .025)[0] < baseline[0]:
                center = round(F*q.target)
                offset = center - max(0, center//160*160 - 40000)
                dist = np.arange(-800, 801)
                pulse = pair(q.target)[:, offset + dist]
                if np.max(abs(pulse)) < .999:
                    w = np.cos(np.maximum(abs(dist)-400, 0)*np.pi/800)**2
                    bank.append((q.target, pulse*w))
    for name, q, base, background in targets:
        t = (q.a + q.b)/2
        c = round(F*t)
        offset = c - max(0, c//160*160 - 40000)
        for ref, pulse in bank:
            for scale in [-1, -.5, -.25, .25, .5, 1]:
                key = (name, q.a, q.prior, abs(scale), ref, int(np.sign(scale)))
                mix = background + np.pad(pulse*scale, ((0, 0),
                                         (offset-800, background.shape[1]-offset-801)))
                if abs(mix[:, offset-800:offset+801]).max() >= .999:
                    yield key, "clip"
                    continue
                peaks, times = score(mix, t, q.width, p["SOS"])
                first, last = (peaks >= 4) & (8*peaks >= base)
                result = "miss"
                if last:
                    result = "broad" if abs(times[1]-c) > 400 else "exact"
                yield key, "first" if first else result


if __name__ == "__main__":
    root = Path(sys.argv[1])
    parent, queries = inputs["design"]()
    audit = runpy.run_path(str(inputs["PARENT"] / "verify.py"))
    labels = parent["labels"]()
    all_q, totals = parent["design"](labels)
    assert np.array_equal(audit["recount"](labels, all_q), totals)
    donors, gaps = main["screen"](root, parent, queries, parent["strength"])
    a = dict(main["challenge"](donors, gaps, parent["strength"]))
    b = dict(recount(root, parent, queries))
    assert len(a) == 6*len(donors)*len(gaps) and a == b
    print("tick designs", sum(map(len, all_q.values())), "identical insertions", len(a))
