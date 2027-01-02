"""Separate read of case 7. Run after the input checks in audit.py."""

import math
import sys
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq
import soundfile as sf


def compare(samples, anchors, centre):
    # Sum unnormalized cross-products across channels before normalizing.
    def cut(t):
        values = samples[t - 24 : t + 24]
        return values[1:] - values[:-1]

    best = 0
    for template in anchors:
        ref = cut(template)
        for t in range(centre - 16, centre + 17):
            signal = cut(t)
            den = math.sqrt((signal**2).sum() * (ref**2).sum())
            if den:
                best = max(best, abs((signal * ref).sum()) / den)
    return best


def earlier_paths(samples, start, early, later, anchors, templates):
    # Evaluate each possible centre once in this minute.
    delta = np.diff(samples[start : start + 960000], axis=0)
    power = np.correlate((delta**2).sum(axis=1), np.ones(47), "valid")
    score = np.zeros_like(power)
    for t in templates:
        ref = np.diff(samples[t - 24 : t + 24], axis=0)
        numerator = sum(np.correlate(c, r, "valid") for c, r in zip(delta.T, ref.T))
        norm = np.sqrt(power * (ref**2).sum())
        score = np.maximum(score, np.abs(numerator) / np.where(norm > 0, norm, 1))

    def search(t):
        return score[t - 1920 - start - 24 : t - 64 - start - 24 + 1]

    real = compare(samples, templates, later)
    before = search(early)
    rivals = []
    for t in anchors:
        if t - 1920 < start + 24 or t - 64 > start + 960000 - 24:
            continue
        if any(t - 1920 - 1600 <= x <= t - 64 + 1600 for x in (later, *templates)):
            continue
        rivals.append(search(t).max())
    print(
        "later, earlier best and sample", f"{real:.6f}", f"{before.max():.6f}", early - 1920 + before.argmax()
    )
    print(
        "scans >= earlier, >= later, total",
        int(sum(x >= before.max() for x in rivals)),
        int(sum(x >= real for x in rivals)),
        len(rivals),
    )


def check(folder, device, file, start, aid, bid, a, b):
    release = "BLE2018-384" if device == 384 else "BLE2019-705"
    rows = pq.read_table(folder / (release + ".parquet"), filters=[("recording", "=", file)]).to_pylist()

    def marks(track):
        return sorted(
            round(r["second"] * 16000)
            for r in rows
            if r["whale"] == track
            and not r["echo"]
            and math.isfinite(r["loud"])
            and math.isfinite(r["bearing"])
            and start <= round(r["second"] * 16000) < start + 960000
        )

    callers, listeners = marks(aid), marks(bid)
    assert a in callers
    sides = max(x for x in listeners if x < b), min(x for x in listeners if x > b)
    if device == 705:
        i = listeners.index(sides[0])
        history = listeners[i - 3 : i + 1]
        assert sides[1] == listeners[i + 1] and b < a
        p = sorted(np.diff(history))[1]
        deadline = history[-1] + p * 1.5
        print("history", history, "deadline", deadline, "next", sides[1])
        assert 0.75 * p <= a - history[-1] and a < deadline < sides[1]
        assert history[-1] < b - 32 < b + 32 < a - 32
        for period in [*np.diff(history), np.mean(np.diff(history))]:
            end = history[-1] + period * 1.5
            issue = 5600 <= period <= 32000 and history[-1] + 0.75 * period <= a < end < start + 960000
            print(
                "period",
                f"{period:.2f}",
                "abstain" if not issue else "skip" if end < sides[1] else "continue",
            )
        print("restored age", a - b)
    else:
        assert b in listeners and a + 32 < b - 32

    samples, hz = sf.read(folder / f"AMAR{device}.{file}.flac")
    assert hz == 16000
    actual = compare(samples, sides, b)
    rivals = []
    for mark in callers:
        fake = mark - a + b
        if fake - 40 < start or fake + 40 > start + 960000:
            continue
        if all(abs(fake - x) > 1600 for x in (*sides, b)):
            rivals.append(compare(samples, sides, fake))
    print(device, sides, round(float(actual), 6), len(rivals), round(float(max(rivals)), 6))
    assert len(rivals) >= 19 and actual > max(rivals)
    if a < b:
        earlier_paths(samples, start, a, b, callers, sides)
    else:
        earlier_paths(
            samples,
            start,
            b,
            a,
            listeners,
            (max(t for t in callers if t < a), min(t for t in callers if t > a)),
        )


if __name__ == "__main__":
    root = Path(sys.argv[1])
    check(root, 384, "20191031T094618Z", 120 * 16000, 0, 1, 2250069, 2250878)
    check(root, 705, "20191031T093958Z", 449 * 16000, 5, 4, 7512418, 7512314)
