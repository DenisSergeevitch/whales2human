"""Verify two independent replay matches before considering a spatial score."""
import csv
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, correlate, sosfiltfilt

FS = 24000
HALF = FS // 8
BIN = 2 * HALF
REF = slice(FS, 9 * FS)
FILTER = butter(4, (300, 6000), fs=FS, btype="bandpass", output="sos")
INFO_HASH = "9bab1af7f53c4a5fc1db7d7b3f1eca4d0ab162aedcebfeea74f16c6e28bdae97"
WAV_HASH = "6feb3b6bca71b3e064b01c7375e2b1cbd95c4572878e309534d46b7b43f90209"


def roster(root):
    if hashlib.sha256((root / "info.csv").read_bytes()).hexdigest() != INFO_HASH:
        raise ValueError("Expected original WHISPER SET 1 v2 info.csv")
    with (root / "info.csv").open(encoding="utf-8", newline="") as fh:
        rows = [r for r in csv.DictReader(fh) if r["path"].startswith("speech_separation/2speakers/")]
    result = {}
    for r in rows:
        pair = "".join(sorted([r["spk1"], r["spk2"]]))
        assert r["timestamp"].startswith("20190222") and r["noise"] == "0"
        assert r["npsk"] == "2" and len(set(pair)) == 2 and set(pair) <= set("0123")
        result[int(r["path"].split("_")[-1])] = pair
    assert len(rows) == len(set(r["timestamp"] for r in rows)) == 27
    assert set(result) == set(range(1, 28)) and len(set(result.values())) == 6
    return result


def read(root, i):
    folder = root / "data" / "speech_separation" / "2speakers" / f"sample_{i}"
    signals, hashes = [], []
    for name in ("calib0.wav", "calib1.wav", "mixture.wav"):
        path = folder / name
        hashes.append(hashlib.sha256(path.read_bytes()).hexdigest())
        fs, x = wavfile.read(path, mmap=True)
        assert fs == FS and x.shape[1] == 16 and x.dtype == np.int16
        signals.append(x)
    assert len(signals[0]) == len(signals[1]) == 10 * FS and len(signals[2]) >= 8 * FS
    return signals, hashes


def cosines(x, y):
    """Cosine of x at all full starts in y."""
    dot = correlate(y, x, mode="valid", method="fft")
    energy = np.r_[0.0, np.cumsum(y * y)]
    denom = np.sqrt(np.dot(x, x) * (energy[len(x):] - energy[:-len(x)]).clip(min=0))
    return np.divide(dot, denom, out=np.zeros_like(dot), where=denom > 0)


def cosine(x, y):
    denom = np.linalg.norm(x) * np.linalg.norm(y)
    return float(x @ y / denom) if denom else 0.0


def alignment(solo, mix, other):
    c = cosines(solo[REF, 0], mix[:, 0])
    lag = int(c.argmax())
    far = np.abs(np.arange(len(c)) - lag) >= FS // 20
    peak = float(c[lag])
    second = float(c[far].max(initial=-1))
    decoy = float(cosines(other[REF, 0], mix[:, 0]).max())
    check = cosine(solo[REF, 1], mix[lag:lag + 8 * FS, 1])
    flags = [name for name, fail in (
        ("weak", peak < 0.20), ("ambiguous", peak - second < 0.08),
        ("decoy", peak - decoy < 0.08), ("unverified", check < 0.15)) if fail]
    return dict(start=lag, peak=peak, second=second, decoy=decoy, check=check, failures=flags)


def dropout(block):
    for channel in block.T:
        boundaries = np.flatnonzero(np.r_[True, channel[1:] != channel[:-1], True])
        if np.max(np.diff(boundaries)) >= 240:
            return True
    return False


def half_errors(solos, starts, target):
    chunks = [x[j:j+HALF] for x, j in zip(solos, starts)]
    errors = set()
    if abs(cosine(*chunks)) > 0.15:
        errors.add("similar")
    for x, j, chunk in zip(solos, starts, chunks):
        score = cosine(chunk, target)
        if score < 0.15:
            errors.add("low_match")
        if score - cosine(x[j+FS//2:j+FS//2+HALF], target) < 0.08:
            errors.add("shift")
        if abs(int(cosines(target, x[j-24:j+HALF+24]).argmax()) - 24) > 2:
            errors.add("drift")
    return errors


def bins(raw, filtered, lags):
    solos = [x[:, 1] for x in filtered[:2]]
    thresholds = [0.01 * np.mean(x[REF] ** 2) for x in solos]
    failures = Counter()
    retained = []
    for t in range(0, len(raw[2])-BIN+1, BIN):
        if not all(lag <= t and t + BIN <= lag + 8 * FS for lag in lags):
            continue
        starts = [FS + t - lag for lag in lags]
        problems = set()
        for x, start, minimum in zip(solos, starts, thresholds):
            if np.mean(x[start:start+BIN] ** 2) < minimum:
                problems.add("quiet")
        for h in (0, HALF):
            problems.update(half_errors(solos, [j+h for j in starts], filtered[2][t+h:t+h+HALF, 1]))
        for x, j in zip(raw, starts + [t]):
            piece = x[j:j+BIN]
            if piece.min() == -32768 or piece.max() == 32767:
                problems.add("rail")
        failures["eligible"] += 1
        failures.update(sorted(problems))
        if not problems:
            retained.append(starts + [t])
    return retained, dict(failures)


def verify(root):
    pairs = roster(root)
    results = []
    hashes = []
    for i in sorted(pairs):
        raw, ids = read(root, i)
        hashes.extend(ids)
        others, _ = read(root, i % 27 + 1)
        filtered = [sosfiltfilt(FILTER, x[:, :2].astype(float), axis=0) for x in raw]
        checks = [alignment(filtered[k], filtered[2], sosfiltfilt(FILTER, others[k][:, 0].astype(float))[:, None])
                  for k in (0, 1)]
        kept, counts = [], {}
        if not any(a["failures"] for a in checks):
            kept, counts = bins(raw, filtered, [a["start"] for a in checks])
        results.append(dict(sample=i, pair=pairs[i], sha256=ids, frames=list(map(len, raw)),
                            checks=checks, windows=kept, bins=counts))
    if len(set(hashes)) != 81 or hashlib.sha256("".join(hashes).encode()).hexdigest() != WAV_HASH:
        raise ValueError("Expected 81 distinct v2 recordings in sample order")
    valid = [r for r in results if len(r["windows"]) >= 4]
    pairs_ok = len(set(r["pair"] for r in valid))
    return dict(samples=results, qualifying=len(valid), pairs=pairs_ok,
                proceed=len(valid) >= 16 and pairs_ok >= 5)


if __name__ == "__main__":
    print(json.dumps(verify(Path(sys.argv[1])), indent=2, allow_nan=False))
