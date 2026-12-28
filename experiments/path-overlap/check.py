"""Measured-path waveform mixtures and a held channel at S06 deployment 1."""
from collections import Counter
from hashlib import file_digest
from itertools import combinations, product
from math import log
from pathlib import Path
import sys

import numpy as np
from scipy.io import wavfile
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter, find_peaks, resample_poly, sosfiltfilt

FS = 48000
CHANNELS = (3, 4, 5)
METHODS = ("gap", "rhythm", "array", "veto")
TIMES = np.array([0, 120, 250, 390, 540, 700])
SCENES = ("two", "split", "copy")


def signal(x):
    y = resample_poly(x.astype(np.float32), 1, 6)
    filt = butter(4, [2000, 20000], "bandpass", fs=FS, output="sos")
    return sosfiltfilt(filt, y).astype(np.float32)


def clip(x, i):
    return x[i-40:i+120].astype(float)


def locate(ref, channel, p, reach):
    near = channel[p-40-reach:p+120+reach].astype(float)
    den = np.sqrt((ref@ref)*np.convolve(near**2, np.ones(len(ref)), mode="valid"))
    cc = abs(np.correlate(near, ref, mode="valid"))
    cc = np.divide(cc, den, out=np.zeros_like(cc), where=den > 0)
    j = int(np.argmax(cc))
    return j-reach, cc[j]


def pair(x, p):
    ref = clip(x[3], p)
    a, b = [locate(ref, x[c], p, 960) for c in (4, 5)]
    return (a[0], b[0]) if min(a[1], b[1]) >= .75 else None


def distance(a, b):
    return max(abs(a[0]-b[0]), abs(a[1]-b[1]))


def groups(x, count):
    power = uniform_filter1d(x[3]**2, 14)
    block = FS//2
    med = np.median(power.reshape(-1, block), axis=1)
    assert np.all(med > 0)
    ratio = power/np.interp(np.arange(len(power)), (np.arange(len(med))+.5)*block, med)
    pulses, _ = find_peaks(ratio, height=20, distance=480)
    count["peaks"] = len(pulses)
    pool = []
    for p in map(int, pulses):
        if min(p, len(power)-p) < 3360 or min(p % FS, FS-p % FS) <= 96:
            count["time"] += 1
            continue
        lag = pair(x, p)
        if lag is None:
            count["weak"] += 1
            continue
        for g in pool:
            if distance(lag, g[0][1]) <= 48:
                g.append((p, lag))
                break
        else:
            pool.append([(p, lag)])
    count["kept"] = sum(map(len, pool))
    count["groups"] = len(pool)
    assert count["kept"]+count["time"]+count["weak"] == count["peaks"]
    return pool


def timed(times, rhythm):
    tracks = []
    for t in times:
        if not rhythm:
            if tracks and t-tracks[-1][-1] <= 550*48:
                tracks[-1].append(t)
            else:
                tracks.append([t])
            continue
        candidates = []
        for i, track in enumerate(tracks):
            gap = t-track[-1]
            if gap > 600*48:
                continue
            single = len(track) == 1
            cost = log(3) if single else abs(log(gap/(track[-1]-track[-2])))
            if cost <= log(3):
                candidates.append((cost, single, -track[-1], i))
        if candidates:
            tracks[min(candidates)[-1]].append(t)
        else:
            tracks.append([t])
    return tracks


def separate(x, times):
    lag = [pair(x, t) for t in times]
    if None in lag:
        return [times]
    a, b = max(combinations(lag, 2), key=lambda ab: distance(*ab))
    if distance(a, b) < 192:
        return [times]
    parts = [[], []]
    for t, k in zip(times, lag):
        first, second = distance(k, a), distance(k, b)
        if min(first, second) > 96:
            return [times]
        parts[int(first > second)].append(t)
    return parts if min(map(len, parts)) >= 3 else [times]


def methods(x, target):
    times = sorted(target[0]+target[1])
    groups = separate(x, times)
    veto = groups
    if len(groups) == 2 and len(groups[0]) == len(groups[1]):
        similarity = []
        for a, b in zip(*groups):
            u, v = clip(x[3], a), clip(x[3], b)
            similarity.append(abs(u@v)/np.sqrt((u@u)*(v@v)))
        if np.median(similarity) >= .95:
            veto = [times]
    answers = [timed(times, False), timed(times, True), groups, veto]
    for answer in answers:
        assert sorted(sum(answer, [])) == times
    exact = [sorted(r) == sorted(target) for r in answers]
    split = [sum(len(g) >= 3 for g in r) >= 2 for r in answers]
    return np.array(exact, int), np.array(split, int)


def scene(x, a, b, lag, amp, mode):
    out = {c: np.zeros(FS) for c in CHANNELS}
    target = [[int(t+100+delay)*48 for t in TIMES] for delay in (0, lag)]
    for stream, times in enumerate(target):
        for i, t in enumerate(times):
            original = a[2*i+stream] if mode == "split" else (a if not stream else b)[i]
            donor = a[i] if stream and mode == "copy" else original
            gain = 1 if not stream else (-amp if mode == "copy" else amp)
            for j, c in enumerate(CHANNELS):
                pos = t+(0, *original[1])[j]
                start = donor[0]+(0, *donor[1])[j]
                out[c][pos-40:pos+120] += gain*clip(x[c], start)
    return methods(out, target)


def mixtures(x, pool, count, conditions):
    donors = [g for g in pool if len(g) >= 12]
    pairs = [(a, b) for a, b in combinations(donors, 2)
             if distance(a[0][1], b[0][1]) >= 192]
    count["donors"], count["pairs"] = len(donors), len(pairs)
    scores = np.zeros((3, len(METHODS)), dtype=int)
    for a, b in pairs[:4]:
        for order, lag, amp in product([0, 1], [48, 90], [.5, 1, 2]):
            u, v = (b, a) if order else (a, b)
            row = np.array([scene(x, u, v, lag, amp, mode)[j > 0]
                            for j, mode in enumerate(SCENES)])
            scores += row
            conditions[order, lag, amp] += row
            count["trials"] += 1
    return scores


def natural(x, pool, count):
    triples = []
    for g in pool:
        for i in range(len(g)-2):
            t = [r[0] for r in g[i:i+3]]
            if all(50*48 <= b-a <= 350*48 for a, b in zip(t, t[1:])):
                triples.append((t, g[0][1]))
    count["triples"] = len(triples)
    cases = []
    for (u, au), (v, av) in combinations(triples, 2):
        a, b = sorted([u, v])
        if a[0] < b[0] < a[-1] and distance(au, av) >= 192:
            cases.append([a, b])
    count["candidates"] = len(cases)
    seen = set()
    rows = []
    for a, b in sorted(cases):
        if seen.isdisjoint(a+b):
            seen.update(a+b)
            rows.append((a, b, methods(x, [a, b])[0]))
    count["retained"] = len(rows)
    return rows


def held(x, y, row, count):
    a, b, exact = row
    matches = [locate(clip(x[3], t), y, t, 2976) for t in a+b]
    if min(m[1] for m in matches) < .75:
        count["missing"] += 1
        return np.zeros_like(exact)
    count["full"] += 1
    delays = np.array([m[0] for m in matches]).reshape(2, 3)
    times = delays+np.array([a, b])
    order = np.all(np.diff(times, axis=1) > 0) and times[0, 0] < times[1, 0]
    distinct = abs(np.diff(np.median(delays, axis=1))[0]) >= 192
    stable = np.all(np.ptp(delays, axis=1) <= 192)
    ok = bool(order and distinct and stable)
    count["held"] += int(ok)
    return exact*int(ok)


def one(path, digest, conditions):
    with path.open("rb") as stream:
        if file_digest(stream, "sha256").hexdigest() != digest:
            raise ValueError("unexpected WAV digest")
    fs, raw = wavfile.read(path, mmap=True)
    assert fs == 288000 and raw.dtype == np.int16 and raw.shape == (fs*60, 5)
    x = {c: signal(raw[:, c-1]) for c in CHANNELS}
    count = Counter()
    pool = groups(x, count)
    scores = mixtures(x, pool, count, conditions)
    rows = natural(x, pool, count)
    y = signal(raw[:, 0])  # held out until decisions are frozen
    natural_counts = np.zeros((2, len(METHODS)), int)
    for row in rows:
        natural_counts[0] += row[-1]
        natural_counts[1] += held(x, y, row, count)
    return count, scores, natural_counts


def table(values, labels):
    for label, row in zip(labels, values):
        print(label, *row)


def main(root, pins):
    rows = pins.read_text(encoding="utf-8").splitlines()
    files = []
    conditions = {k: np.zeros((3, len(METHODS)), int)
                  for k in product([0, 1], [48, 90], [.5, 1, 2])}
    print("method order", *METHODS)
    keys = ["peaks", "time", "weak", "kept", "groups", "donors", "pairs", "trials",
            "triples", "candidates", "retained", "missing", "full", "held"]
    print("file", *keys)
    for number in (1, 5, 9, 13, 17):
        sha, name = rows[number-1].split()
        assert f"file{number:03d}__" in name
        path = root/name
        if not path.exists() or path.stat().st_size < 172800044:
            print(number, "missing or partial")
            continue
        count, scores, natural_counts = one(path, sha, conditions)
        files.append((count["trials"], scores, natural_counts))
        print(number, *[count[key] for key in keys])
        table(scores, SCENES)
        table(natural_counts, ("natural", "confirmed"))
    if len(files) < 2:
        raise SystemExit("insufficient complete files")
    n, scores, natural_counts = map(sum, zip(*files))
    print("trials per scene", n)
    table(scores, SCENES)
    table(natural_counts, ("natural", "confirmed"))
    assert np.array_equal(scores, sum(conditions.values()))
    print("order lag_ms gain | exact two, split one, split copy in method order")
    for key, result in conditions.items():
        print(*key, *result.ravel())
    for j in (2, 3):
        leave = []
        for m, omitted, _ in files:
            if m and n > m:
                u, v, w = (scores-omitted)[:, j]
                leave.append((u-max(v, w))/(n-m))
        u, v, w = scores[:, j]
        passed = (len(leave) >= 2 and min(leave) > 0 and u >= .8*n
                  and u-scores[0, 1] >= .1*n and max(v, w) <= .1*n)
        print(METHODS[j], "omit_min", f"{min(leave):.3f}" if leave else "-", "pass", bool(passed))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("checks require assertions")
    main(*map(Path, sys.argv[1:]))
