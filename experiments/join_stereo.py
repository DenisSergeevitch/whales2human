"""T-552. Inspect the frozen starts in #2's stereo placements, once per PCM group."""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from runpy import run_path
from statistics import median

import numpy as np
from scipy.io.wavfile import read
from scipy.signal import butter, sosfiltfilt

HERE = Path(__file__).resolve().parent
study = run_path(str(HERE / "before_joining.py"))
SEC, MS = study["SEC"], study["MS"]
RATE = 120000
INDEX = "174da5e37dd2e53d43c804602d2522ee46a1c7b1fb1aa88a8c4013bc96cdf3a0"


def frame(t):
    return round(F(t*RATE, SEC))


def groups(root):
    pins = {path: h for h, path in (s.split() for s in
            (HERE / "lead-runs/clips.sha256").read_text().splitlines() if s.strip())}
    clips = defaultdict(list)
    for r in study["checked"](HERE / "recipient/wham.csv", INDEX):
        if r["tag"] == "061b":
            clips[r["group"]].append((study["ticks"](r["start_s"]), "S07/"+r["file"]))
    print("clips, groups", sum(map(len, clips.values())), len(clips))
    sos = butter(4, (2000, 30000), fs=RATE, btype="bandpass", output="sos")
    for key, rows in clips.items():
        t0 = min(rows)[0]
        audio = np.empty((0, 2), dtype=np.int16)
        for t, name in sorted(rows):
            if sha256((root/name).read_bytes()).hexdigest() != pins[name]:
                raise ValueError(name)
            fs, x = read(root/name)
            i = frame(t-t0)
            n = min(len(audio)-i, len(x))
            if (fs != RATE or x.shape[1:] != (2,) or n < 0
                    or not np.array_equal(audio[i:i+n], x[:n])):
                raise ValueError(f"Check group {key} at {name}")
            audio = np.vstack((audio, x[n:]))
        y = sosfiltfilt(sos, audio.astype(float), axis=0)
        yield key, (t0, y, np.median(np.abs(y), axis=0))


def covers(data, call):
    start, y, _ = data
    return (call.complete and frame(call.start-start) >= 4800
            and frame(call.end-start) <= len(y)-4800)


def delays(data, marks, shift, peaks=None):
    start, y, floor = data
    result = []
    for t in marks:
        k = frame(t-start)+shift
        i, j = k-120 + np.argmax(np.abs(y[k-120:k+121]), axis=0)
        if abs(y[i, 0]) < 10*floor[0] or abs(y[j, 1]) < 10*floor[1]:
            continue
        first = y[i-60:i+60, 0]
        # Signed, uncentered correlations against 25 channel-two windows.
        other = np.lib.stride_tricks.sliding_window_view(y[i-72:i+72, 1], 120)
        denom = np.linalg.norm(first)*np.linalg.norm(other, axis=1)
        score = np.divide(other @ first, denom, out=np.full(25, -np.inf), where=denom > 0)
        peak = int(np.argmax(score))
        lag = peak-12
        if score[peak] >= .70 and abs(lag) < 12 and abs(j-i-lag) <= 2:
            result.append(lag)
            if peaks is not None:
                peaks.append(i)
    return result


def test(u, v):
    if any(len(x) < 3 or median(abs(y-median(x)) for y in x) > 1 for x in (u, v)):
        return "abstain"
    return "separate" if abs(median(u)-median(v)) >= 3 else "close"


def phase_score(data, marks, peak_lists):
    """Fixed nine-click diagnostic. Compare all splits on the very same clicks."""
    y = data[1]
    if list(map(len, peak_lists)) != [5, 4]:
        raise ValueError("Different selection of accepted clicks")
    peaks = peak_lists[0] + peak_lists[1]
    temporal = np.argsort(peaks)
    print("phase check, number of marks", list(map(len, marks)), "time order", temporal+1)
    for n in (120, 60, 240):
        chunks = [y[i-n//2:i+n//2] for i in peaks]
        if any(len(z) != n for z in chunks):
            print("missing support")
            return
        # Integer bin limits avoid rounding at the upper boundary.
        use = [k for k in range(n//2+1) if 3000*n <= k*RATE <= 25000*n]
        z = np.fft.rfft(np.array(chunks)*np.hanning(n)[None, :, None], axis=1)[:, use]
        cross = z[:, :, 1] * z[:, :, 0].conj()
        if not np.all(np.abs(cross) > 0):
            print("undefined phase")
            return
        phase = cross / np.abs(cross)
        sim = (phase @ phase.conj().T).real / len(use)

        def between(a, b):
            return np.mean([sim[i, j] for i in a for j in b if i != j])

        def contrast(a, b):
            return (between(a, a)+between(b, b))/2-between(a, b)

        a, b = set(range(5)), set(range(5, 9))
        observed = contrast(a, b)
        partitions = list(combinations(range(9), 5))
        scores = [contrast(g, (a | b)-set(g)) for g in partitions]
        rank = sum(int(s >= observed-1e-12) for s in scores)
        cuts = [contrast(temporal[:k], temporal[k:]) for k in (4, 5)]
        omissions = [contrast(a-{i}, b-{i}) for i in range(9)]
        print("samples, bins, within A/B, across, score, inclusive rank, total",
              n, len(use), between(a, a), between(b, b), between(a, b),
              observed, rank, len(scores))
        print("best group of five (1-based), maximum",
              [i+1 for i in partitions[np.argmax(scores)]], max(scores))
        print("time cuts", *cuts, "omission range", min(omissions), max(omissions))
        if n == 120:
            print("per click margins", *(between([i], own)-between([i], other)
                  for own, other in ((a, b), (b, a)) for i in sorted(own)))
            print("drop each click", *omissions)


def main(root, phase):
    tags, days = study["load"](root)
    bad = study["duplicates"](tags, days)
    rows = tags["sw061b"]
    wear = [w for w in rows if w.role == "1.0"]
    ref = study["reference"]([w for w in wear if w.row not in bad])
    events = study["cohort"](rows, bad, Counter())
    pcm = dict(groups(root))
    marks = {a.row: [t for t in a.marks if not any(
             a.row != b.row and b.start-2*MS <= t <= b.end+2*MS
             and any(abs(u-t) <= 2*MS for u in b.marks) for b in rows)]
             for a in rows if any(covers(data, a) for data in pcm.values())}
    stats, positive = Counter(), []
    for e in events:
        for cue in e.cues:
            b = e.b
            band = study["band"](b, ref)
            if not cue.start < b.start <= cue.end:
                stats[band, "outside"] += 1
                continue
            places = [g for g, data in pcm.items() if covers(data, cue) and covers(data, b)]
            if len(places) != 1:
                stats[band, "multiple" if places else "uncovered"] += 1
                continue
            group, = places
            results = []
            print("group, cue, return, band, onset lag (ms)", group, cue.row, b.row, band,
                  float(F(b.start-cue.start, MS)))
            for both, extra in ((0, 0), (-30, 0), (30, 0), (0, -3600), (0, 3600)):
                u = delays(pcm[group], marks[cue.row], both)
                v = delays(pcm[group], marks[b.row], both+extra)
                results.append(test(u, v))
                print("frames both, extra, delays, decision", both, extra, u, v, results[-1])
            if phase and (cue.row, b.row) == (79, 80):
                pair = [marks[cue.row], marks[b.row]]
                peaks = [[], []]
                for train, picked in zip(pair, peaks):
                    delays(pcm[group], train, 0, picked)
                phase_score(pcm[group], pair, peaks)
            stats[band, results[0]] += 1
            if results[:3] == ["separate"]*3 and "separate" not in results[3:]:
                positive.append((cue.row, b.row, band))
    print("status", sorted(stats.items()), "robust", positive)
    splits = Counter()
    for w in wear:
        places = [k for k, data in pcm.items() if covers(data, w)]
        if len(places) == 1:
            v = delays(pcm[places[0]], marks[w.row], 0)
            if len(v) >= 6:
                n = len(v)//2
                splits[test(v[:n], v[n:])] += 1
                print("split", w.row, v[:n], v[n:])
    print("split status", splits)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--phase", action="store_true")
    args = parser.parse_args()
    main(args.data, args.phase)
