"""Self-test on synthetic clips (no inputs needed).

usage: python3 -I selftest.py
A coda cropped by the rule under test (first click at 0.5 s) must be supported at
the anchor and its crop edges must rank high; the same clicks moved 200 ms later
must lose both. Also checks the WAV reader, the chain rebuild, the one-sample
length tolerance of map_check.py and Wilson bounds.
"""
import os
import sys
import tempfile
import wave

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import PAD, clip_detections, pattern, read_pcm, read_wav, wilson
from edge_rank import one as edge_one
from map_check import TOL, candidates, chain
from score import anchored, free

FS = 48000
ICI = [0.20, 0.25, 0.18, 0.30]


def write_clip(path, first_click, seed):
    rng = np.random.default_rng(seed)
    span = sum(ICI)
    n = int(round((span + 2 * PAD) * FS))
    x = rng.normal(0, 300, (n, 2))
    t = np.arange(int(0.002 * FS)) / FS
    burst = 12000 * np.sin(2 * np.pi * 9000 * t) * np.exp(-t / 0.0004)
    for c in first_click + pattern(ICI):
        i = int(round(c * FS))
        if 0 <= i < n - len(burst):
            x[i:i + len(burst), 0] += burst
            x[i + 30:i + 30 + len(burst), 1] += 0.7 * burst
    pcm = np.clip(np.round(x), -32768, 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(FS)
        w.writeframes(pcm.tobytes())
    return pcm


def main():
    with tempfile.TemporaryDirectory() as d:
        good, late = os.path.join(d, "1.wav"), os.path.join(d, "2.wav")
        pcm = write_clip(good, PAD, 1)
        write_clip(late, PAD + 0.2, 2)
        x, fs = read_wav(good)
        assert fs == FS and np.array_equal(read_pcm(good)[0], pcm) and np.array_equal(x, pcm / 32768.0)
        p, decoy = pattern(ICI), pattern([0.08, 0.08, 0.08, 0.35])
        res = {}
        for name, path in (("crop", good), ("late", late)):
            _, dur, ts, _, live = clip_detections(path)
            dets = [np.sort(t) for t in ts]
            res[name] = (anchored(dets, p), free(dets, p, dur), anchored(dets, decoy), edge_one(path), live)
        a, f, dcy, edge, live = res["crop"]
        assert a == 5 and f == 5 and dcy < 4 and live == [True, True], res["crop"]
        assert edge["start_rank"] >= 0.9 and edge["end_rank"] >= 0.9, edge
        a, f, dcy, edge, _ = res["late"]
        assert a <= 1 and f == 5, res["late"]
        assert edge["start_rank"] < 0.9 and edge["end_rank"] < 0.9, edge
    ch = chain([1, 2, 3, 4], {1: [10, 50], 2: [11], 3: [5, 12], 4: [13, 3]})
    assert ch == {1: 10, 2: 11, 3: 12, 4: 13}, ch
    # Length rule: one sample (25 us) at 48 kHz, not the first version's 0.6 ms (~30 samples).
    assert TOL == 0.000025 and TOL < 1.25 / FS, TOL
    cand = candidates({1: 0.5, 2: 0.5 + 1 / FS, 3: 0.5 + 30 / FS, 4: 0.5 - 30 / FS}, {10: 0.5, 11: 0.7})
    assert cand == {1: [10], 2: [10], 3: [], 4: []}, cand
    lo, hi = wilson(0, 21)
    assert lo == 0 and abs(hi - 0.1546) < 1e-3
    lo, hi = wilson(1, 695)
    assert abs(lo - 0.00025) < 1e-4 and abs(hi - 0.0081) < 1e-3, (lo, hi)
    print("selftest passed")


if __name__ == "__main__":
    main()
