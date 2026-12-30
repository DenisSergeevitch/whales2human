"""Shape competition on twelve pressure windows and no other sounds."""

import itertools
import sys
from fractions import Fraction as F
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
import maydistance as md
from common import pinned, table


def read(folder):
    _, marks, peaks = md.read(folder)
    signal = {}
    for k, stem in enumerate(md.STEMS):
        with sf.SoundFile(pinned(folder, stem + ".flac")) as sound:
            for j, (i, n) in enumerate(itertools.product((2, 6), (1, 2, 3))):
                key = k, i, n
                centre = int(marks[key] * md.RATE)
                off = int((peaks[90][key] - marks[key]) * md.RATE)
                assert centre >= 180
                sound.seek(centre - 180)
                x = sound.read(360, dtype="int16").astype("float64")
                assert len(x) == 360 and np.max(np.abs(x)) < 32767
                signal[k, j] = x, off + 180
    return signal, peaks[90]


def normal(x):
    y = x - np.mean(x, axis=-1, keepdims=True)
    s = np.linalg.norm(y, axis=-1, keepdims=True)
    assert np.min(s) > 0
    return y / s


def settings(signal, r, w):
    offsets = np.array(sorted(range(-w, w + 1), key=lambda d: (abs(d), d)))
    ix = np.arange(-r, r + 1)[None, :] + offsets[:, None]
    values = np.empty((2, 6, len(offsets), 2 * r + 1))
    for (d, j), (x, o) in signal.items():
        assert o - r - w >= 0 and o + r + w < len(x)
        values[d, j] = normal(x[ix + o])
    # corr[d,i,j] holds i on recorder d fixed and shifts j on the other recorder.
    C = np.empty((2, 6, 6))
    shift = np.empty((2, 6, 6), int)
    for d in range(2):
        for i in range(6):
            coeff = values[1 - d] @ values[d, i, 0]
            m = np.argmax(abs(coeff), axis=1)
            shift[d, i] = offsets[m]
            C[d, i] = coeff[np.arange(6), m]
    assert np.max(abs(C)) <= 1 + 1e-12
    return C, shift


def rank(C):
    matrix = (abs(C[0]) + abs(C[1].T)) / 2
    ix = np.arange(6)
    true = matrix[ix, ix].mean()
    all_scores = [
        (matrix[ix, p].mean(), all(x % 3 == y % 3 for x, y in enumerate(p)))
        for p in itertools.permutations(range(6))
    ]
    assert len(all_scores) == 720 and sum(ok for _, ok in all_scores) == 8
    whole = matrix[ix, (ix + 3) % 6].mean()
    return {
        "observed": round(true, 8),
        "whole_swap": round(whole, 8),
        "better720": sum(s > true + 1e-12 for s, _ in all_scores),
        "tied720": sum(abs(s - true) <= 1e-12 for s, _ in all_scores),
        "better8": sum(ok and s > true + 1e-12 for s, ok in all_scores),
        "tied8": sum(ok and abs(s - true) <= 1e-12 for s, ok in all_scores),
    }


def main(folder, out):
    sig, peaks = read(folder)
    rows = []
    summary = []
    for r, w in itertools.product((21, 10, 42), (30, 0, 15, 60, 120)):
        C, T = settings(sig, r, w)
        stats = rank(C)
        passes = []
        results = []
        for k, source in enumerate(["R", "S"]):
            passed = []
            alt = dict(peaks)
            for i, (line, n) in enumerate(itertools.product((2, 6), (1, 2, 3))):
                signed = C[k, i, i]
                lag = int(T[k, i, i])
                rival = max(abs(q) for j, q in enumerate(C[k, i]) if i != j)
                ok = bool(abs(signed) > rival and abs(signed) >= 0.75)
                passed.append(ok)
                alt[1 - k, line, n] += F(lag, md.RATE)
                rows.append(
                    {
                        "radius": r,
                        "search": w,
                        "source": source,
                        "epoch": (line == 6) + 1,
                        "index": n,
                        "signed": round(signed, 8),
                        "shift_samples": lag,
                        "edge": int(w > 0 and abs(lag) == w),
                        "rival": round(rival, 8),
                        "win": int(ok),
                    }
                )
            passes.append(passed)
            x, y = md.durations(alt, 3)
            z = md.bound(x, y)
            results.append((round(float((x - y) * 1000), 8), z["slack_ms"]))
        joint = [a and b for a, b in zip(*passes)]
        info = dict(
            radius=r,
            search=w,
            forward=sum(passes[0]),
            backward=sum(passes[1]),
            both=sum(joint),
            third=int(joint[2]) + int(joint[5]),
            boundary=sum(q["edge"] for q in rows[-12:]),
            max_abs_shift=max(abs(q["shift_samples"]) for q in rows[-12:]),
            forward_diff_ms=results[0][0],
            backward_diff_ms=results[1][0],
            forward_slack_ms=results[0][1],
            backward_slack_ms=results[1][1],
            **stats,
        )
        summary.append(info)
        print(*info.values())
    table(out, "may-components.tsv", rows)
    table(out, "may-components-summary.tsv", summary)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
