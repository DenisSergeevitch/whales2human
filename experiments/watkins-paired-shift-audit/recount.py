"""Independent raw-audio recount of the frozen #3125 rules (247799d6b).

No benchmark, pipeline, shared detector module or result imports. Use a
range tree for tuple support, lists of immutable hits and a sample mask.
"""
import argparse
import csv
import hashlib
import itertools
import math
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import NamedTuple

import numpy as np
import soundfile as sf
from scipy import fft, signal, spatial

RATE = 40000
ROOT = Path(__file__).resolve().parent


def filter_audio(x):
    out = np.empty(len(x), "f")
    sos = signal.butter(4, [2000, 15000], "bandpass", fs=RATE, output="sos")
    for left in range(0, len(x), 2400000):
        right = min(len(x), left + 2400000)
        start = max(left - 4000, 0)
        y = signal.sosfiltfilt(sos, x[start:right + 4000])
        out[left:right] = y[left - start:right - start]
    return out


def hum(times):
    if len(times) < 18:
        return False
    for gap in np.arange(.014, .018, .00005):
        def nearby(targets):
            j = times.searchsorted(targets)
            error = np.minimum(abs(times[j.clip(max=len(times)-1)] - targets),
                               abs(times[(j-1).clip(min=0)] - targets))
            return error <= .00015
        if (nearby(times + gap) & nearby(times - gap)).mean() >= .30:
            return True
    return False


def detect(x):
    energy = x[1:-1].astype(float)**2 - x[:-2].astype(float)*x[2:]
    env = np.convolve(np.sqrt(np.pad(energy.clip(min=0), 1)), np.full(20, .05), "same")
    limit = np.empty_like(env)
    for i in range(0, len(env), 80000):
        block = env[i:i+80000]
        center = np.median(block)
        limit[i:i+80000] = center + 6*(np.median(abs(block-center)) + 1e-12)
    peaks = signal.find_peaks(env, distance=120, height=limit)[0]
    score = np.median(env[peaks])/np.median(env) if len(peaks) else 0.
    bins = peaks // 80000
    bad = {k for k in np.unique(bins) if hum(peaks[bins == k] / RATE)}
    return peaks, env[peaks], score, bad


def curves(ref, other, samples, valid):
    size = fft.next_fast_len(5120)
    freq = fft.rfftfreq(size, 1/RATE)
    band = (freq >= 2000) & (freq <= 15000)
    y = np.zeros((len(samples), 4801), dtype="f")
    good = np.flatnonzero(valid)
    for pos in range(0, len(good), 96):
        ix = good[pos:pos+96]
        starts = samples[ix, None] - 40
        a = ref[starts + np.arange(160)] * np.hanning(160)
        b = other[starts + np.arange(-2400, 2560)]
        cross = fft.rfft(b, size) * fft.rfft(a, size).conj()
        cross[:, ~band] = 0
        phat = cross / np.maximum(abs(cross), 1e-30)
        y[ix] = abs(fft.ifft(2*phat, size)[:, :4801]) * (size / (2*band.sum()))
    y[:, 2394:2407] = 0
    center = np.median(y, axis=1)
    scale = np.median(abs(y-center[:, None]), axis=1)*1.4826 + 1e-9
    return y, center, scale


def choices(channel, i):
    y, center, scale = channel
    cutoff = max(.06, float(center[i]) + 4*float(scale[i]))
    loc = signal.find_peaks(y[i], height=cutoff, distance=32)[0]
    order = np.argsort(-y[i, loc].astype(float))[:3]
    return [((int(j)-2400)/RATE, float(y[i, j])) for j in loc[order]]


class Hit(NamedTuple):
    index: int
    time: float
    delay: tuple
    height: float


def supported(t, valid, channels):
    triples = []
    for i in np.flatnonzero(valid):
        for combo in itertools.product(*(choices(ch, i) for ch in channels)):
            delays, heights = zip(*combo)
            triples.append(Hit(int(i), float(t[i]), delays, sum(heights)))
    pool = defaultdict(list)
    if not triples:
        return pool
    points = np.array([(h.time, *h.delay) for h in triples])
    bounds = np.array([1.5, .0012, .0012, .0012])
    scaled = points / bounds
    # Pad the tree query only. Recheck the original floating-point bounds.
    tree = spatial.cKDTree(scaled)
    for j, ids in enumerate(tree.query_ball_point(scaled, 1+1e-10, p=np.inf)):
        if len(ids) < 3:
            continue
        diff = abs(points[ids] - points[j])
        count = int(((diff <= bounds).all(axis=1) & (diff[:, 0] > 0)).sum())
        if count >= 2:
            h = triples[j]
            pool[h.index].append((h.height*min(6, count+1), h.height, h.delay))
    return pool


def bearing(track):
    return np.median([h.delay for h in track], axis=0)


def link(t, pool, amp):
    active, closed = [], []
    for i, options in sorted(pool.items()):
        now = float(t[i])
        closed.extend(tr for tr in active if now-tr[-1].time > 3)
        active = [tr for tr in active if now-tr[-1].time <= 3]
        centers = [bearing(tr[-5:]) for tr in active]
        options.sort(reverse=True)
        matches = ((max(abs(center-d)), -support, rank, k)
                   for rank, (support, _, d) in enumerate(options)
                   for k, center in enumerate(centers))
        err, _, rank, k = min(matches, default=(math.inf, 0, 0, 0))
        if err > .0015:
            rank, k = 0, len(active)
            active.append([])
        _, height, delay = options[rank]
        active[k].append(Hit(i, now, delay, height))

    def merit(h):
        return h.height + .25*amp[h.index]

    for chain in closed + active:
        tr = []
        for h in chain:
            if not tr or h.time - tr[-1].time >= .015:
                tr.append(h)
            elif merit(h) > merit(tr[-1]):
                tr[-1] = h
        if len(tr) >= 4:
            yield tr


def rescue(tracks, channels, valid, t):
    used = {h.index for tr in tracks for h in tr}
    for tr in tracks:
        lo, hi = t.searchsorted([tr[0].time-.5, tr[-1].time+.5])
        extra = []
        for i in range(lo, hi):
            if i in used or not valid[i]:
                continue
            now = float(t[i])
            near = min(tr, key=lambda h: abs(h.time-now))
            if not .015 <= abs(near.time-now) <= 2.5:
                continue
            delays, heights = [], []
            for d, (y, center, scale) in zip(near.delay, channels):
                j = 2400 + round(RATE*d)
                left = max(0, j-48)
                peak = left + int(y[i, left:j+49].argmax())
                height = float(y[i, peak])
                if height < .05 or (height-float(center[i]))/float(scale[i]) < 3.5:
                    break
                delays.append((peak-2400)/RATE)
                heights.append(height)
            else:
                used.add(i)
                extra.append(Hit(i, now, tuple(delays), sum(heights)))
        if len(tr)+len(extra) >= 5:
            yield sorted(tr+extra)


def coherence(a, b, i, j):
    if i < 40 or i+40 >= len(a) or j < 52 or j+52 >= len(b):
        return 0.
    template = a[i-40:i+41]
    power = float(template @ template)
    if power <= 1e-18:
        return 0.
    windows = np.lib.stride_tricks.sliding_window_view(b[j-52:j+53], 81)
    norms = np.sqrt(power * np.einsum("ij,ij->i", windows, windows).clip(min=1e-18))
    return float((abs(windows @ template)/norms).max())


def rank(tr, amp, a, others):
    scores = []
    for i in np.linspace(0, len(tr)-1, min(len(tr), 16)).astype(int):
        h = tr[i]
        scores.append(sum(coherence(a, b, round(h.time*RATE), round((h.time+d)*RATE))
                          for b, d in zip(others, h.delay)))
    quality = (np.median([h.height for h in tr]) + .8*np.median(scores)
               + .25*np.median([amp[h.index] for h in tr]))
    return -quality, -len(tr), tr[0].time


def exclusive(ranked):
    accepted = []
    for tr in ranked:
        times = np.array([h.time for h in tr])
        arrivals = times[:, None] + [h.delay for h in tr]
        center = bearing(tr)
        bad = np.zeros(len(tr), bool)
        for prev, u, direction in accepted:
            if prev[-1]+.065 < times[0] or prev[0] > times[-1]+.065:
                continue
            dt = times[:, None] - prev
            a, b = np.where(abs(dt) <= .06)
            bad[a[(abs(arrivals[a]-u[b]) <= .0015).sum(axis=1) >= 2]] = True
            if max(abs(direction-center)) <= .002:
                bad |= ((dt >= .01) & (dt <= .06)).any(axis=1)
        if bad.sum() < math.ceil(.4*len(tr)) and (~bad).sum() >= 5:
            accepted.append((times[~bad], arrivals[~bad],
                             bearing([h for h, mark in zip(tr, bad) if not mark])))
            yield times[~bad]


def run(signals, detections):
    r = int(np.argmax([x[2] for x in detections]))
    samples, heights, _, _ = detections[r]
    veto = set.union(*(x[3] for x in detections))
    good = ~np.isin(samples // 80000, list(veto))
    samples, heights = samples[good], heights[good]
    if len(samples) < 10:
        return r, []
    amp = np.log1p(heights/(np.median(heights)+1e-9))
    t = samples/RATE
    valid = (samples >= 2440) & (samples+2520 < len(signals[r]))
    others = [x for j, x in enumerate(signals) if j != r]
    channels = [curves(signals[r], b, samples, valid) for b in others]
    initial = list(link(t, supported(t, valid, channels), amp))
    ranked = sorted(rescue(initial, channels, valid, t),
                    key=lambda tr: rank(tr, amp, signals[r], others))
    return r, list(exclusive(ranked))


def recount(args):
    directory, group, date, names = args
    data = [sf.read(directory / (name + ".flac"), dtype="float64", always_2d=True)[0]
            for name in names]
    n = min(map(len, data))
    audio = [filter_audio(x[:n, 0]*32768.) for x in data]
    del data
    offsets = {"O": 0, "S": round(RATE*23.137) % n, "L": round(RATE*47.319) % n}
    usable = np.ones(n, bool)
    for k in "SL":
        j = offsets[k]
        usable[max(0, j-84000):j+84000] = False
    exposure = int(usable.sum())
    if not exposure:
        raise ValueError(group)
    cached = {}
    rows = []
    for c, d in ("OO", "SS", "SL", "LS", "LL"):
        waves, detections = [], []
        for i, k in enumerate("OO"+c+d):
            j = offsets[k]
            x = np.concatenate((audio[i][-j:], audio[i][:-j])) if j else audio[i]
            if (i, k) not in cached:
                cached[i, k] = detect(x)
            waves.append(x)
            detections.append(cached[i, k])
        ref, tracks = run(waves, detections)
        selected = [tr for tr in tracks if usable[round(tr[0]*RATE):round(tr[-1]*RATE)+1].all()]
        rows.append([group, date, "O" if c == "O" else c+d, n, exposure, "ABCD"[ref],
                     len(tracks), len(selected), sum(map(len, tracks)), sum(map(len, selected))])
    print(f"Recounted {group}", file=sys.stderr, flush=True)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("audio", type=Path)
    parser.add_argument("--workers", type=int, default=2)
    args = parser.parse_args()
    pins = (ROOT/"inputs.sha256").read_bytes()
    cases = (ROOT/"groups.txt").read_bytes()
    if (hashlib.sha256(pins).hexdigest() != "38e826f0ff894423a8935c9da42daea3594882dfd2e05608baecaea07e92f2f5"
            or hashlib.sha256(cases).hexdigest() != "9b7e6ed76da046049daf10d0c7565f7d657af9bc24a6ad62a7764e62655545f8"):
        raise ValueError("Manifest changed")
    hashes = {filename: digest for digest, filename in map(str.split, pins.decode().splitlines())}
    tasks = []
    for line in cases.decode().splitlines():
        _, group, date, _, *names = line.split()
        for stem in names:
            name = stem + ".flac"
            if hashlib.sha256((args.audio/name).read_bytes()).hexdigest() != hashes.pop(name):
                raise ValueError(name)
        tasks.append((args.audio, group, date, names))
    if hashes or len(tasks) != 25:
        raise ValueError("Incomplete group list")
    with ProcessPoolExecutor(args.workers) as pool:
        rows = [r for batch in pool.map(recount, tasks) for r in batch]
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow("group date cell samples exposed ref raw kept raw_clicks clicks".split())
    writer.writerows(rows)


if __name__ == "__main__":
    main()
