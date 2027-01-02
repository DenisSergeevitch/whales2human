"""Test whether one clock can follow the interchannel lags in each history."""
import hashlib
import sys
import wave
from collections import Counter
from itertools import combinations
from pathlib import Path

import numpy as np

FILES = [
    ("SpermSurvey.wav", 358, "3b10094ad7d7c6a5a2656f8bf2f04026882e8e147b92892e1994880b814286e5"),
    ("spermWhalesPlusSeismic.wav", 291, "8a8f0579b04bdfea1e5707b34030e262283adc90444eeeb90d2ef6baa24c0f3e"),
    ("GomSpermWhales.wav", 179, "8bd5807e2ed73b88e1a254bdc753b0ad84ae8d2bcacfb0e91253979afe405b8d"),
]
TABLE = Path(__file__).resolve().parents[1] / "stereo-spacing/output.txt"
COPIES = {"gain": (17, 0), "fast": (-12.5, .0004), "slow": (12.5, -.0004)}
J = np.arange(-24, 25)
FIR = np.hamming(49) * (26/48 * np.sinc(26/48 * J) - 6/48 * np.sinc(6/48 * J))


def verify(path, expected):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != expected:
            raise ValueError(f"Unexpected SHA-256 for {path.name}")


def histories(start):
    verify(TABLE, "8af656712aacc9d13b5ba43d31b148711df35e3dcd173e8b08e6145138dc9116")
    rows = TABLE.read_text().splitlines()
    heading = "0 150 primary" if start == 0 else "150 358 primary"
    for row in rows[rows.index(heading)+4:]:
        if not row.startswith(("H ", "L ")):
            break
        t, _, age, a0, a, b0, b = map(int, row.split()[1:8])
        yield (t, t-b, t-b-b0, t-age, t-age-a, t-age-a-a0)


def blocks(audio, seconds):
    for start in range(0, seconds-2, 3):
        x = audio[start*48000:(start+3)*48000, 0].astype(float)
        peaks = (x.reshape(3, 1000, 48)**2).sum(axis=2).argmax(axis=1)
        yield tuple((start+i)*48000 + 48*int(p) + 24 for i, p in enumerate(peaks))


def measure(audio, u, mode, mid, rank, pad):
    n = np.arange(u-180, u+180)
    if n[0] < 0 or n[-1] >= len(audio):
        return "edge"
    x = audio[n, 0].astype(float)
    if mode in COPIES:
        q, d = COPIES[mode]
        src = (n-mid-q)/(1+d)+mid
        lo, hi = int(np.floor(src[0])), int(np.ceil(src[-1]))
        if lo < 0 or hi >= len(audio):
            return "edge"
        gain = (.5, -.8)[rank % 2]
        y = np.rint(gain * np.interp(src, np.arange(lo, hi+1), audio[lo:hi+1, 0]))
    else:
        pos = n - (1440 if mode == "shift" else 0)
        if pos[0] < 0:
            return "edge"
        y = audio[pos, 1].astype(float)
    if max(abs(x).max(), abs(y).max()) >= 32767:
        return "clip"
    # First valid difference is at u-179, first valid FIR centre at u-155.
    ref = np.convolve(np.diff(x), FIR, "valid")[119:191]
    match = np.convolve(np.diff(y), FIR, "valid")[19:291]
    cuts = np.lib.stride_tricks.sliding_window_view(match, 72)
    norm = np.linalg.norm(ref) * np.linalg.norm(cuts, axis=1)
    peaks = np.flatnonzero((norm > 0) & (abs(cuts @ ref) >= .70 * norm))
    if not len(peaks):
        return "weak"
    return (u, int(peaks[0])-100-pad, int(peaks[-1])-100+pad)


def fit(intervals):
    if max(lo for _, lo, _ in intervals) <= min(hi for _, _, hi in intervals):
        return "fixed"
    low, high = -np.inf, np.inf
    for (s, a, b), (t, c, d) in combinations(sorted(intervals), 2):
        low = max(low, (c-b)/(t-s))
        high = min(high, (d-a)/(t-s))
    return "slope" if low <= high else "reject"


def check(audio, times, mode):
    mid = (min(times)+max(times))/2
    intervals = [measure(audio, t, mode, mid, sorted(times).index(t),
                         6 if mode == "wide" else 2) for t in times]
    for reason in ("edge", "clip", "weak"):
        if reason in intervals:
            return reason, False, intervals
    status = fit(intervals)
    split = (len(times) == 6 and status == "reject"
             and fit(intervals[:3]) == fit(intervals[3:]) == "fixed")
    return status, split, intervals


def report(audio, units, start=None):
    counts = {}
    print("units", len(units), "distinct centres", len(set().union(*units)))
    print("mode fixed slope reject edge clip weak | splits")
    for mode in ("real", "wide", "shift", *COPIES):
        results = []
        for times in units:
            result = check(audio, times, mode)
            if start is not None:
                assert result == check(audio[:times[0]+1201], times, mode)
            results.append(result)
        group = Counter(status for status, _, _ in results)
        group["split"] = sum(split for _, split, _ in results)
        counts[mode] = group
        print(mode, *(group[k] for k in "fixed slope reject edge clip weak".split()),
              "|", group["split"])
        if mode == "real" and start is not None:
            rows = []
            for times, (status, split, intervals) in zip(units, results):
                block = (times[0]//48000-start)//30
                rows.append((block, split))
                if start:
                    print(times[0], block, status, int(split),
                          *(v if isinstance(v, str) else f"{v[1]}:{v[2]}" for v in intervals))
            for omit in sorted({b for b, _ in rows}):
                kept = [v for b, v in rows if b != omit]
                print("omit", omit, f"{sum(kept)}/{len(kept)}")
    if start == 150:
        real = counts["real"]
        if any(counts[m]["reject"] for m in COPIES):
            verdict = "fail"
        elif any(counts[m]["fixed"]+counts[m]["slope"] < 9 for m in COPIES):
            verdict = "inconclusive"
        elif real["split"] > max(5, counts["shift"]["split"]):
            verdict = "pass"
        elif real["reject"]+real["fixed"]+real["slope"] == 11:
            verdict = "fail"
        else:
            verdict = "inconclusive"
        print("history test", verdict)


def switching_copy(audio, units):
    """Post-score construction deliberately using the published band labels."""
    rows = TABLE.read_text().splitlines()[85:96]
    delays = {}
    for times, row in zip(units, rows, strict=True):
        b, a = (64, 24) if row.startswith("L ") else (24, 64)
        for t, delay in zip(times, [b]*3 + [a]*3):
            if delays.setdefault(t, delay) != delay:
                raise ValueError("inconsistent band labels")
            assert t+179+delay <= times[0]+1200
    assert min(np.diff(sorted(delays))) >= 360
    edited = audio.copy()
    for t, delay in delays.items():
        edited[t-180:t+180, 1] = audio[t-180+delay:t+180+delay, 0]
    split = [check(edited[:times[0]+1201], times, "real")[1] for times in units]
    print("post hoc switching copy", len(delays), "centres", sum(split), "splits of", len(split))


def main(directory):
    for name, seconds, digest in FILES:
        path = directory / name
        verify(path, digest)
        with wave.open(str(path)) as f:
            assert f.getparams()[:3] == (2, 2, 48000)
            audio = np.frombuffer(f.readframes(f.getnframes()), "<i2").reshape(-1, 2)
        print(name, len(audio), "frames")
        if name == "SpermSurvey.wav":
            for start, expected in [(0, 49), (150, 11)]:
                units = list(histories(start))
                assert len(units) == expected
                print("histories from", start)
                report(audio, units, start)
            switching_copy(audio, units)
        print("three-second blocks")
        report(audio, list(blocks(audio, seconds)))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
