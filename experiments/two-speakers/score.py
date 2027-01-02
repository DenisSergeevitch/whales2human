"""Rank checked joint playback against both matched solos, without fitting."""
import json
import sys
from collections import Counter
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy.signal.windows import hann

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check import BIN, read, verify

LEFT, RIGHT = np.array(list(combinations(range(4), 2))).T
TAPER = hann(480, sym=False)
METHODS = ("spatial", "spectrum", "shifted")


def dispersion(phase):
    # module, channel, frame, frequency
    cross = phase[:, LEFT] * phase[:, RIGHT].conj()
    return 1 - np.mean(np.abs(cross.mean(axis=2)) ** 2)


def scores(block):
    x = block[:, 4:].T.astype(float).reshape(3, 4, BIN)
    x -= x.mean(axis=-1, keepdims=True)
    rms = np.sqrt((x ** 2).mean(axis=-1, keepdims=True))
    x /= np.where(rms == 0, 1, rms)
    frames = np.lib.stride_tricks.sliding_window_view(x, 480, axis=-1)[:, :, ::240, :]
    z = np.fft.rfft(frames * TAPER, axis=-1)[..., 6:81]
    power = (np.abs(z[:, 0]) ** 2).mean(axis=1)
    total = power.sum(axis=1, keepdims=True)
    p = power / np.where(total == 0, 1, total)
    entropy = -(p * np.log(np.where(p == 0, 1, p))).sum(axis=1).mean() / np.log(75)
    # Both signs of floating-point zero must have phase zero.
    phase = np.divide(z, np.abs(z), where=z != 0, out=np.ones_like(z))
    shifted = np.stack([np.roll(phase[:, k], 5*k, axis=1) for k in range(4)], axis=1)
    return np.array([dispersion(phase), entropy, dispersion(shifted)])


def dropout(block):
    for channel in block.T:
        boundaries = np.flatnonzero(np.r_[True, channel[1:] != channel[:-1], True])
        if np.max(np.diff(boundaries)) >= 240:
            return True
    return False


def evaluate(root, gate):
    if not gate["proceed"]:
        raise ValueError("Insufficient verified coverage")
    rows = []
    for r in gate["samples"]:
        if len(r["windows"]) < 4:
            continue
        raw, hashes = read(root, r["sample"])
        if hashes != r["sha256"]:
            raise ValueError("Input changed since playback check")
        for starts in r["windows"]:
            blocks = [x[i:i+BIN] for x, i in zip(raw, starts)]
            a, b, joint = map(scores, blocks)
            rows.append(dict(sample=r["sample"], pair=r["pair"], starts=starts,
                             dropout=[dropout(b) for b in blocks],
                             solo0=a.tolist(), solo1=b.tolist(), joint=joint.tolist(),
                             wins=(joint > np.maximum(a, b)).astype(int).tolist()))
    return rows


def summary(rows):
    sample = {i: np.mean([r["wins"] for r in rows if r["sample"] == i], axis=0)
              for i in sorted({r["sample"] for r in rows})}
    pairs = {}
    for key in sorted({r["pair"] for r in rows}):
        ids = sorted({r["sample"] for r in rows if r["pair"] == key})
        pairs[key] = np.mean([sample[i] for i in ids], axis=0).tolist()
    overall = np.mean(list(pairs.values()), axis=0)
    omitted = {k: np.mean([v for name, v in pairs.items() if name != k], axis=0).tolist()
               for k in pairs}
    passed = (overall[0] >= 0.60 and overall[0] - max(overall[1:]) >= 0.10
              and all(v[0] > max(v[1:]) for v in omitted.values()))
    return dict(methods=METHODS, windows=len(rows), samples=len(sample), pairs=pairs,
                omitted=omitted, overall=overall.tolist(), passed=bool(passed))


if __name__ == "__main__":
    path = Path(sys.argv[1])
    gate = verify(path)
    rows = evaluate(path, gate)
    clean = [r for r in rows if not any(r["dropout"])]
    counts = Counter(r["sample"] for r in clean)
    clean = [r for r in clean if counts[r["sample"]] >= 4]
    print(json.dumps(dict(summary=summary(rows), coverage=gate, trials=rows,
                          sensitivity=summary(clean) if clean else None),
                     indent=2, allow_nan=False))
