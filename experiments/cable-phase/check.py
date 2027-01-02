"""Transfer a cable phase within S06 file 005, then test whole-cycle ambiguity."""
import hashlib
import sys
import wave

import numpy as np
from scipy.signal import correlate

DIGEST = "b65e2d6d1f6a0843ae5468ffd51dbdf53b8875653964875cbec7d43c2d3d218f"
F = 288000
OTHERS = (1, 4, 5)
BLOCKS = (31, 40, 49)


def read(path):
    with open(path, "rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != DIGEST:
            raise ValueError("Expected S06 v2 deployment 1 file 005")
    with wave.open(path) as wav:
        if wav.getparams()[:4] != (5, 2, F, 60 * F):
            raise ValueError("Unexpected WAV format or length")
        return np.frombuffer(wav.readframes(60 * F), "<i2").reshape(-1, 5)


def fold(x, channel, start, count, shift=0):
    left = start * F - F // 2 + shift
    samples = x[left - 1:left + count * F + 1, channel - 1].astype(np.int32)
    jumps = np.abs(np.diff(samples, n=2)).reshape(count, F)
    profile = np.median(jumps, axis=0, overwrite_input=True)
    if not profile.any():
        return None, 0.0
    peak = int(profile.argmax())
    return peak - F // 2, profile[peak] / profile.mean()


def residual(phase, ref, offset):
    if None in (phase, ref, offset):
        return None
    return (phase - ref - offset + F // 2) % F - F // 2


def hit(error):
    return int(error is not None and abs(error) <= 2)


def timing(x):
    early = {c: fold(x[:28 * F], c, 1, 27) for c in (3, *OTHERS)}
    print("Early channel, phase in samples, peak/mean")
    for c, (peak, ratio) in early.items():
        print(c, peak, f"{ratio:.2f}")
    print("Block, channel, shift (samples), phase, peak/mean, error, zero-lag error")
    for start in BLOCKS:
        ref, ratio = fold(x, 3, start, 9)
        print(start, 3, 0, ref, f"{ratio:.2f}", "-", "-")
        for c in OTHERS:
            lag = residual(early[c][0], early[3][0], 0)
            for shift in (0, -F, F, 288):
                phase, ratio = fold(x, c, start, 9, shift)
                error = residual(phase, ref, lag)
                zero = residual(phase, ref, 0)
                print(start, c, shift, phase, f"{ratio:.2f}", error, zero)
                yield hit(error), hit(zero)


def differences(x, c, left, right):
    return np.diff(x[left - 1:right, c - 1].astype(float))


def match(template, segment):
    """Absolute cosine at the best lag, allowing either polarity."""
    dots = correlate(segment, template, mode="valid", method="fft")
    power = np.r_[0, np.cumsum(segment ** 2)]
    energy = power[len(template):] - power[:-len(template)]
    norm = np.sqrt(energy * (template @ template))
    scores = np.divide(abs(dots), norm, out=np.zeros_like(dots), where=norm > 0)
    return scores.max()


def sounds(x):
    print("Misses: second, channel, best cosine for previous, released, next")
    for start in BLOCKS:
        for second in range(start, start + 9):
            left = second * F + F // 10
            i = left + int(abs(differences(x, 3, left, left + 8 * F // 10)).argmax())
            template = differences(x, 3, i - 288, i + 288)
            reach = 19584 + 288
            for c in OTHERS:
                scores = [match(template, differences(x, c, j - reach, j + reach))
                          for j in (i - F, i, i + F)]
                win = scores[1] > max(scores[0], scores[2])
                if not win:
                    print(second, c, *(f"{v:.6f}" for v in scores))
                yield win


def totals(label, blocks):
    total = sum(blocks)
    omitted = total - blocks
    print(label, "by block", *blocks, "total", total,
          "drop one", omitted.min(), "to", omitted.max())


def main(path):
    x = read(path)
    hits = np.array(list(timing(x))).reshape(3, 3, 4, 2)
    for k, shift in enumerate((0, -F, F, 288)):
        totals(f"Phase {shift}", hits[:, :, k, 0].sum(axis=1))
    totals("Zero lag, released", hits[:, :, 0, 1].sum(axis=1))
    for k in (1, 2):
        both = hits[:, :, 0, 0] & hits[:, :, k, 0]
        totals(f"Hit both released and {(-F, F)[k - 1]}", both.sum(axis=1))
    wins = np.array(list(sounds(x))).reshape(3, 9, 3).sum(axis=1)
    for c, col in zip(OTHERS, wins.T):
        totals(f"Sound ch{c}", col)
    totals("Sound pooled", wins.sum(axis=1))


if __name__ == "__main__":
    main(sys.argv[1])
