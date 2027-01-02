"""Search for earlier copies consistent across one opening at one receiver."""

import itertools
import sys
from fractions import Fraction as F
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.ndimage import maximum_filter1d

sys.path.insert(0, str(Path(__file__).resolve().parent))
import maydistance as md
from common import pinned, table

LAGS = np.arange(120, 7201)
SIGNAL = 10**0.6
RATE = md.RATE
PRIMARY = 21


def get(folder, marks, peaks, k, line, r):
    n = 2 * r + 1
    with sf.SoundFile(pinned(folder, md.STEMS[k] + ".flac")) as s:
        origin = int(marks[k, line, 1] * RATE)
        s.seek(origin - 10800)
        raw = s.read(10800 - 1260, dtype="int16").astype("float64")
        assert len(raw) == 9540 and abs(raw).max() < 32767
        background = np.median(raw[: len(raw) // n * n].reshape(-1, n).var(axis=1))
        assert background > 0
        data = []
        last = None
        for position in range(1, 4):
            q = int(peaks[k, line, position] * RATE)
            b = int(marks[k, line, position] * RATE)
            start, stop = q - 7200 - r, q + r + 1
            assert b - 10800 <= start and stop <= b + 180 and 0 <= start < stop <= len(s)
            if last is not None:
                assert start > last
            s.seek(start)
            y = s.read(stop - start, dtype="int16").astype("float64")
            assert len(y) == stop - start and abs(y[-n:]).max() < 32767
            data.append(y)
            last = stop
    return np.stack(data), background


def waves(data, r, power, plant=None):
    n = 2 * r + 1
    ref = data[:, -n:] - data[:, -n:].mean(axis=1, keepdims=True)
    refnorm = (ref**2).sum(axis=1) ** 0.5
    assert min(refnorm) > 0
    if plant:
        delay, gain = plant
        data = data.copy()
        region = data[:, -delay - n : -delay]
        region += gain * ref
        if abs(region).max() >= 32767:
            return None
    # Offsets run backwards. At delay d use the window whose end precedes
    # the template end by d samples, preserving the original waveform order.
    y = np.lib.stride_tricks.sliding_window_view(data, n, axis=1)[:, 7200 - LAGS, :]
    valid = np.max(abs(y), axis=2) < 32767
    sig = y - y.mean(axis=2, keepdims=True)
    norm = np.sqrt((sig * sig).sum(axis=2))
    valid &= norm**2 >= power * SIGNAL * n
    scores = np.sum(sig * ref[:, None, :], axis=2) / (refnorm[:, None] * np.maximum(norm, 1e-30))
    assert np.max(abs(scores)) <= 1 + 1e-10
    return scores, norm / refnorm[:, None], valid


def combine(q, polarity, floor):
    scores, ratio, valid = q
    z = np.where((ratio >= floor) & valid, scores * polarity, -2.0)
    prev = maximum_filter1d(z[:2], 61, axis=1, mode="constant", cval=-2.0)
    return np.minimum(prev.min(axis=0), z[2])


def minimum_delay(early, k, line, peaks):
    a = peaks.copy()
    a[k, line, 3] -= F(early, RATE)
    b = md.bound(*md.durations(a, 3))
    return bool(b["R_first"] or b["S_first"])


def threshold(k, line, peaks):
    left, right = 0, 7200
    assert not minimum_delay(left, k, line, peaks) and minimum_delay(right, k, line, peaks)
    while right - left > 1:
        m = (left + right) // 2
        if minimum_delay(m, k, line, peaks):
            right = m
        else:
            left = m
    assert minimum_delay(right, k, line, peaks) and not minimum_delay(right - 1, k, line, peaks)
    return right


def best(q, eligible):
    v = np.where(eligible, q, -2.0)
    h = int(np.argmax(v))
    return {
        "maxscore": round(float(v[h]), 8) if v[h] > -2 else "",
        "delay_ms": round(LAGS[h] / 60, 6) if v[h] > -2 else "",
        "eligible": int(np.sum(v > -2)),
        "at50": int(np.sum(v >= 0.5)),
        "at75": int(np.sum(v >= 0.75)),
        "at90": int(np.sum(v >= 0.90)),
    }


def main(folder, out):
    _, marks, all_peaks = md.read(folder)
    peaks = all_peaks[90]
    grid = []
    controls = []
    for k, line in itertools.product((0, 1), (2, 6)):
        label = "RS"[k] + ("1" if line == 2 else "2")
        t = threshold(k, line, peaks)
        for r in (21, 10, 42):
            data, base = get(folder, marks, peaks, k, line, r)
            q = waves(data, r, base)
            for sign, floor in itertools.product((-1, 1), (0.1, 0.01, 0)):
                z = combine(q, sign, floor)
                for gate in (0, 1):
                    res = best(z, LAGS >= (t if gate else 0))
                    row = dict(
                        site=label,
                        radius=r,
                        polarity=sign,
                        rms=floor,
                        reversal=gate,
                        min_helpful_ms=round(t / 60, 6),
                        **res,
                    )
                    grid.append(row)
                    if r == PRIMARY and sign == -1 and floor == 0.1:
                        print("primary", *row.values())
            if r != PRIMARY:
                continue
            for delay, gain in itertools.product(
                (6, 10, 20, 40, 80), (-0.05, -0.10, -0.25, -0.50, 0.25)
            ):
                q = waves(data, r, base, (delay * 60, gain))
                item = {
                    "site": label,
                    "delay_ms": delay,
                    "gain": gain,
                    "rail": int(q is None),
                    "exact": "",
                    "close": "",
                    "any_hit": "",
                    "at_center": "",
                }
                if q is not None:
                    z = combine(q, -1, 0.1)
                    score = z[delay * 60 - LAGS[0]]
                    item.update(
                        exact=int(score >= 0.75),
                        close=int(np.any(z[np.abs(LAGS - delay * 60) <= 30] >= 0.75)),
                        any_hit=int(np.any(z >= 0.75)),
                        at_center=round(score, 7) if score > -2 else "",
                    )
                controls.append(item)
    table(out, "may-earlier.tsv", grid)
    table(out, "may-planted.tsv", controls)
    print("gain n rail exact close any_hit")
    for g in (-0.05, -0.10, -0.25, -0.50, 0.25):
        sub = [r for r in controls if r["gain"] == g]
        print(
            g,
            len(sub),
            *(sum(q[k] or 0 for q in sub) for k in ("rail", "exact", "close", "any_hit")),
        )
    print(
        "Synthetic copies in previously selected recorded pressure. No field false-alarm estimate."
    )


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
