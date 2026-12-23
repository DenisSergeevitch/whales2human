"""Audit each decision directly from WAV samples at the reported anchors.

Usage: python -I experiments/channel_abx_check.py "$D" "$D/abx.txt"
No detector rerun. Checks all six scores, both directions, via direct DFT.
"""
from functools import lru_cache
from pathlib import Path
import sys
import wave

import numpy as np


@lru_cache(None)
def kernel(rate):
    width = 2 * round(.002 * rate)
    i = np.arange(width)
    taper = np.sin(np.pi * i / (width - 1))**2
    freqs = np.arange(2000, 8000, 50)
    return taper * np.exp(-2j * np.pi * np.outer(freqs / rate, i))


def measure(audio, pairs, rate, reverse, early):
    basis = kernel(rate)
    hw = basis.shape[1] // 2
    parts = []
    for pair in pairs:
        for index, frame in enumerate(pair):
            t = frame - (round(rate * .01) if early else 0)
            parts.append(audio[t-hw:t+hw, index ^ reverse])
    coeff = np.array(parts) @ basis.T
    p = np.add.reduceat(coeff.real**2+coeff.imag**2, np.arange(0, 120, 10), axis=1)
    logp = np.log(1+p)
    return ((logp-logp.mean(1)[:, None]).reshape(5, 2, 12),
            np.log(1+p.sum(1)).reshape(5, 2, 1))


def adj(v):
    return v[:3, 0].mean(0)-v[:3, 1].mean(0)


def decisions(v, bias=0, joint=False):
    # Differences of squared distances via inner products, no FFT or scorer reuse.
    a, b = v[3:, 0]
    x, y = v[3:, 1] + bias
    high = lambda val: 1. if val > 0 else .5 if val == 0 else 0.
    if joint:
        return (high(np.dot(x-y, a-b)),)*2
    return (high(np.dot(2*x-a-b, a-b)), high(np.dot(2*y-a-b, b-a)))


def check(folder, log):
    groups = {}
    seen = set()
    for line in log.read_text().splitlines():
        if line.startswith("direction "):
            rev = int(line.endswith("reverse"))
        if not line.startswith("case "):
            continue
        _, num, rate, *items = line.split()
        assert (rev, num) not in seen
        seen.add((rev, num))
        points = [tuple(map(int, x.split(","))) for x in items[:5]]
        expected = {key: tuple(map(float, s.split(",")))
                    for key, s in (pair.split("=") for pair in items[5:])}
        with wave.open(str(folder / "S07" / f"{num}.wav")) as reader:
            assert reader.getframerate() == int(rate)
            pcm = np.frombuffer(reader.readframes(reader.getnframes()), "<i2").reshape(-1, 2)
        v, level = measure(pcm, points, int(rate), rev, False)
        earlier, _ = measure(pcm, points, int(rate), rev, True)
        got = dict(raw=decisions(v), corrected=decisions(v, adj(v)),
                   level=decisions(level, adj(level)), early=decisions(earlier, adj(earlier)),
                   joint=decisions(v, joint=True))
        groups.setdefault((rev, rate), []).append((int(num), v, got, expected))
    assert set(r for r, k in groups) == {0, 1}
    totals = np.zeros((2, 3))
    for (rev, rate), group in groups.items():
        group.sort(key=lambda x: x[0])
        for i, (num, v, got, expected) in enumerate(group):
            if len(group) > 1:
                got["foreign"] = decisions(v, adj(group[(i+1) % len(group)][1]))
            if expected != got:
                raise ValueError((rev, num, expected, got))
            totals[rev] += [2, sum(got["raw"]), sum(got["corrected"])]
    print("All reported decisions reproduced at the supplied frames.")
    print("queries/raw/corrected", totals.tolist())


if __name__ == "__main__":
    check(Path(sys.argv[1]), Path(sys.argv[2]))
