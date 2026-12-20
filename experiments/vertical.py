"""Audit arrival order in Jacobs et al. deployment 1. See vertical-plan.md."""
import argparse
import hashlib
from collections import Counter
from dataclasses import dataclass
from itertools import permutations
from pathlib import Path

import numpy as np
from scipy import ndimage, signal
from scipy.io.wavfile import read

MS = 72  # analysis samples per millisecond
RATE = 1000*MS
SEARCH = 65*MS
HALF = 45
ARRAY = np.array(list(permutations(range(5), 4)))
LIMITS = 20*np.abs(ARRAY[:, None, :]-ARRAY[:, :, None])*RATE/1536 + MS


@dataclass
class Pulse:
    t: int
    lags: np.ndarray
    polarity: tuple
    strength: float
    rival: float
    fits: np.ndarray


def match(samples, energies, i, counts):
    ref = samples[1][i-HALF:i+HALF]
    energy = ref @ ref
    lags = np.zeros(4, dtype=int)
    signed, rivals = [], []
    for k in (0, 2, 3):
        start, stop = i-SEARCH-HALF, i+SEARCH+HALF
        norm = energies[k][start+2*HALF:stop+1]-energies[k][start:stop-2*HALF+1]
        cc = np.correlate(samples[k][start:stop], ref)
        cc /= np.sqrt(energy*np.maximum(norm, 1e-12))
        cc[norm < .04*energy] = 0
        mag = np.abs(cc)
        j = mag.argmax()
        if mag[j] < .75:
            counts["weak"] += 1
            return
        signed.append(cc[j])
        lags[k] = j-SEARCH
        mag[max(0, j-MS):j+MS+1] = 0
        rivals.append(mag.max())
    if max(rivals) >= .70:
        counts["rival"] += 1
        return
    diffs = np.abs(lags[:, None]-lags[None, :])
    allowed = (diffs <= LIMITS).all(axis=(1, 2))
    span = np.ptp(lags)
    counts["matched"] += 1
    counts["above nominal"] += int(span > 80*RATE/1536)
    counts["above slow+slack"] += int(span > 80*RATE/1400+MS)
    counts["geometry veto"] += int(not allowed.any())
    return Pulse(int(i), lags, tuple(np.sign(signed).astype(int).tolist()),
                 min(map(abs, signed)), max(rivals), allowed)


def detect(path, digest, counts):
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
            raise ValueError(f"Check release of {path.name}")
    rate, raw = read(path, mmap=True)
    if rate != 288000 or raw.shape not in ((rate*60, 5), (rate*48, 5)) or raw.dtype != np.int16:
        raise ValueError(path.name)
    nonzero = [int(np.count_nonzero(c)) for c in raw.T]
    sos = signal.butter(4, (3000, 20000), "bandpass", fs=rate, output="sos")
    samples = [signal.sosfilt(sos, raw[:, k])[::4].copy() for k in (0, 2, 3, 4)]
    energies = [np.r_[0., np.cumsum(y*y)] for y in samples]
    rms = np.sqrt(np.maximum(ndimage.uniform_filter1d(samples[1]**2, 22), 0))
    floor = np.median(rms.reshape(-1, RATE//2), axis=1)
    peaks = signal.find_peaks(rms, distance=4*MS, height=10*np.repeat(floor, RATE//2))[0]
    hits = []
    for i in peaks:
        counts["peaks"] += 1
        if i < SEARCH+HALF or i+SEARCH+HALF > len(rms) or rms[i] == 0:
            counts["edge peak"] += 1
            continue
        pulse = match(samples, energies, i, counts)
        if pulse:
            hits.append(pulse)
    return nonzero, hits, len(raw)//rate


def disjoint(hits, counts):
    used = set()
    for channel in range(4):
        times = sorted((p.t+p.lags[channel], p.t) for p in hits)
        for (u, a), (v, b) in zip(times, times[1:]):
            if v-u <= MS:
                used.update((a, b))
    keep = [p for p in hits if p.fits.any() and p.t not in used]
    counts["shared peak"] += sum(1 for p in hits if p.fits.any() and p.t in used)
    counts["usable pulses"] += len(keep)
    return keep


def same(a, b):
    return a.polarity == b.polarity and np.max(np.abs(a.lags-b.lags)) <= MS


def trains(hits, counts, duration):
    # Reject the entire connected component of any ambiguous link.
    events = disjoint(hits, counts)
    prev, nxt = [set() for _ in events], [set() for _ in events]
    for j, p in enumerate(events):
        for i in range(j-1, -1, -1):
            gap = p.t-events[i].t
            if gap > 350*MS:
                break
            if gap >= 50*MS and same(p, events[i]):
                prev[j].add(i)
                nxt[i].add(j)
    # A later pulse beyond the next one is not a competing continuation.
    # Preserve close alternatives (<50 ms apart), which cannot form a gap.
    for i, children in enumerate(nxt):
        if children:
            first = events[min(children)].t
            for j in list(children):
                if events[j].t-first >= 50*MS:
                    children.remove(j)
                    prev[j].remove(i)
    seen, groups = set(), []
    for i in range(len(events)):
        if i in seen:
            continue
        stack, group = [i], set()
        while stack:
            j = stack.pop()
            if j not in group:
                group.add(j)
                stack.extend(prev[j] | nxt[j])
        seen.update(group)
        chain = [events[j] for j in sorted(group)]
        p = chain[0]
        if len(chain) < 3:
            counts["short components"] += 1
        elif any(len(nxt[j]) > 1 or len(prev[j]) > 1 for j in group):
            counts["branch"] += 1
        elif not RATE <= p.t < (duration-2)*RATE:
            counts["edge train"] += 1
        elif any(0 < p.t-q.t <= 350*MS and same(p, q) for q in hits):
            counts["earlier pulse"] += 1
        elif not np.logical_and.reduce([q.fits for q in chain]).any():
            counts["train geometry"] += 1
        else:
            counts["series"] += 1
            groups.append(chain)
    return groups


def contrasts(a, b):
    if np.max(np.abs(a[0].lags-b[0].lags)) < 3*MS:
        return "similar paths"
    offsets = sorted(x.t-y.t for x in a for y in b)
    if any(v-u <= 2*MS for u, v in zip(offsets, offsets[2:])):
        return "possible copy"
    if not np.logical_and.reduce([q.fits for q in a+b]).any():
        return "pair geometry"
    return "eligible"


def score(chains, counts, rng, index, details, duration):
    def pairs(starts, observed):
        num = 0
        ordered = sorted(zip(starts, range(len(chains))))
        for (u, i), (v, j) in zip(ordered, ordered[1:]):
            gap = v-u
            if not 0 < gap <= 1500*MS:
                if observed:
                    counts["outside"] += 1
                continue
            a, b = chains[i], chains[j]
            reason = contrasts(a, b)
            if reason != "eligible":
                if observed:
                    counts[reason] += 1
                continue
            near = gap <= 250*MS
            m1 = (gap+b[0].lags-a[0].lags)/MS
            m2 = (gap+b[0].lags-a[1].lags-(a[1].t-a[0].t))/MS
            num += int(near and max(m2) < -10)
            if observed:
                key = "near" if near else "far"
                counts[key] += 1
                counts[key+" before 2"] += int(max(m2) < -10)
                counts[key+" before 2 strict"] += int(max(m2) < -20)
                counts[key+" reverse"] += int(min(m1) < -10)
                if details:
                    print("pair", index, u, v, "B1-A1", m1.round(3), "B1-A2", m2.round(3))
        return num

    pairs([c[0].t for c in chains], True)
    if len(chains) < 2:
        return 0
    return sum(pairs(rng.integers(RATE, (duration-2)*RATE, len(chains)), False)
               for _ in range(999))/999


def run(root, details, number, without_geometry):
    manifest = Path(__file__).with_name("vertical.sha256")
    totals, strongest, widest = Counter(), [], []
    null, zero, rng = 0, 0, np.random.default_rng(43)
    for index, row in enumerate(manifest.read_text().splitlines(), 1):
        if number and index != number:
            continue
        digest, name = row.split()
        counts = Counter()
        nonzero, hits, duration = detect(root/name, digest, counts)
        zero += int(nonzero[1] == 0)
        if without_geometry:
            for p in hits:
                p.fits[:] = True
        series = trains(hits, counts, duration)
        if details:
            for c in series:
                print("train", index, [(p.t, p.lags.tolist()) for p in c])
        null += score(series, counts, rng, index, details, duration)
        for p in hits:
            item = (index, p.t, p.lags.tolist(), p.polarity, round(float(p.strength), 4),
                    round(float(p.rival), 4), round(float(np.ptp(p.lags)/MS), 4))
            widest.append(item)
            if np.ptp(p.lags) > 80*RATE/1400+MS:
                strongest.append(item)
        totals.update(counts)
        print("file", index, "nonzero", nonzero, dict(counts), flush=True)
    print("channel 2 all zero files", zero)
    if without_geometry:
        print("diagnostic only: geometry veto counted but NOT applied")
    print("totals", dict(totals), "rotated near before 2", null)
    for key, items, col in (("wide", widest, -1), ("strong", strongest, 4)):
        for row in sorted(items, key=lambda x: -x[col])[:5]:
            print(key, *row)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--file", type=int, choices=range(1, 31))
    parser.add_argument("--without-geometry", action="store_true")
    args = parser.parse_args()
    run(args.root, args.details, args.file, args.without_geometry)
