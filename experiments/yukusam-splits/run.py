"""Audit rhythm-based splits on the Orcasound Yukusam encounter. See plan.md."""
import hashlib
import itertools
import sys
from bisect import bisect_left, bisect_right
from collections import Counter
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, find_peaks, sosfiltfilt

BANDS = {"S": (2800, 4700, 4), "R": (650, 1350, 7), "B": (40, 200, 10)}
CONTRASTS = ("SR", "RB")
PHASES = (0, 125, 250, 375)


def manifest(folder):
    paths, seen = [], set()
    for line in Path(__file__).with_name("inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        path = folder / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest or digest in seen:
            raise ValueError(f"Changed or duplicated input {name}")
        seen.add(digest)
        paths.append(path)
    return paths


def marks(raw, rate):
    sos = butter(3, [1000, 9000], btype="bandpass", fs=rate, output="sos")
    x = sosfiltfilt(sos, raw)
    index = np.arange(len(x) // rate * 1000) * rate // 1000
    energy = np.add.reduceat(x*x, index).reshape(-1, 1000)
    ratio = energy / np.maximum(1e-16, np.median(energy, axis=1, keepdims=True))
    return find_peaks(ratio.ravel(), height=10, distance=35)[0].tolist()


def chain(times, band):
    low, high, need = BANDS[band]
    if len(times) < need:
        return []
    lengths, prev = [], []
    for time in times:
        first = bisect_left(times, time - high)
        end = bisect_right(times, time - low)
        j = max(range(first, end), key=lengths.__getitem__, default=-1)
        prev.append(j)
        lengths.append(1 + (lengths[j] if j >= 0 else 0))
    i = lengths.index(max(lengths))
    if lengths[i] < need:
        return []
    best = []
    while i >= 0:
        best.append(times[i])
        i = prev[i]
    return best[::-1]


def labels(x):
    return "".join(b for b in BANDS if chain(x, b)) or "-"


def flags(times, bands):
    """Output loose and concurrent indicators in fast-first then slow-first order."""
    out = []
    for first, second in (bands[::-1], bands):
        a = chain(times, first)
        used = set(a)
        b = chain([t for t in times if t not in used], second)
        if not a or not b:
            out.extend([0, 0])
            continue
        start, end = max(a[0], b[0]), min(a[-1], b[-1])
        both = all(sum(start <= t <= end for t in path) >= 2 for path in (a, b))
        out.extend([1, int(both)])
    return tuple(out)


def joint(a, b, lag):
    return sorted(set(a).union(t + lag for t in b))


def benchmark(pairs, bands):
    return [flags(joint(a, b, shift), bands)
            for a, b in pairs for shift in (20000, 0)]


def synthetic():
    def train(b, phase, span):
        return list(range(phase, span, {"S":3700, "R":970, "B":83}[b]))

    for c in CONTRASTS:
        pairs = [(train(c[0], s, 20000), train(c[1], f, 20000))
                 for s, f in itertools.product(PHASES, repeat=2)]
        z = benchmark(pairs, c)
        print("ideal", c, "serial", counts(z[::2]), "overlay", counts(z[1::2]))
        for b in c:
            print("ideal", c, "single", b, counts([flags(train(b, p, 40000), c)
                                                  for p in PHASES]))


def counts(rows):
    return "n=" + str(len(rows)) + " " + ",".join(str(sum(x[i] for x in rows))
                                                  for i in range(4))


def diagnostics(paths):
    for path, start, length in zip(paths[6:], (0, 0, 0, 14), (40, 20, 40, 40)):
        data, fs = sf.read(path, always_2d=True)
        x = data[:, 0]
        part = x[start * fs:(start + length) * fs]
        t = marks(part, fs)
        bins = [labels([v for v in t if a <= v < a+20000])
                for a in range(0, length*1000, 20000)]
        print(path.name, "marks", len(t), "clipped", int(np.sum(np.abs(part) >= 1)),
              "halves", "/".join(bins))
        if length == 40:
            for c in CONTRASTS:
                print(" ", c, *flags(t, c))
        if path.suffix == ".flac":
            print("first 59 s", len(marks(x[:59*fs], fs)), "reported 15")
            with sf.SoundFile(paths[2]) as parent:
                assert fs == parent.samplerate == 44100
                # Read from zero rather than rely on MP3 seek offsets.
                y = parent.read(830 * fs)[710 * fs:]
            rms = lambda w: np.sqrt(np.mean(w.reshape(-1, 441)**2, axis=1))
            ref, long = rms(part), rms(y)
            for first in (0, 6000):
                r = [np.corrcoef(long[t:t+4000], ref)[0, 1]
                     for t in range(first, first+2001)]
                print("overlap start", f"{710+(first+np.argmax(r))/100:.2f}",
                      "r", f"{max(r):.6f}")


def scan(paths):
    seen, allrows = set(), {}
    for path in paths[:6]:
        name = path.name[13:18]
        rows = {}
        allrows[name] = rows
        n = lost = repeated = clipping = 0
        with sf.SoundFile(path) as f:
            fs = f.samplerate
            tail = 0
            for ix, samples in enumerate(f.blocks(blocksize=fs*40, always_2d=True)):
                raw = samples[:, 0]
                if len(raw) < fs*40:
                    tail = len(raw)
                    break
                n += 1
                key = hashlib.sha256(raw.tobytes()).digest()
                if key in seen:
                    repeated += 1
                    continue
                seen.add(key)
                if not np.isfinite(raw).all() or not np.all(raw.reshape(40, fs).any(axis=1)):
                    lost += 1
                    continue
                clipping += int(np.sum(np.abs(raw) >= 1))
                t = marks(raw, fs)
                rows[ix] = (t, [v for v in t if v < 20000],
                            [v-20000 for v in t if v >= 20000])
        print(name, "complete", n, "tail_samples", tail, "duplicates", repeated,
              "invalid", lost, "clipped_samples", clipping,
              "marks", sum(len(t) for t, _, _ in rows.values()))
    return allrows


def span(groups):
    # For paired rows with two concurrent counts, use the mean difference.
    drops = []
    for key in groups:
        kept = [a[0]-a[1] for k in groups if key != k for a in groups[k]]
        if kept:
            drops.append(sum(kept)/len(kept))
    return f"{min(drops):.6f}..{max(drops):.6f}" if drops else "NA"


def summarize(allrows):
    natural = {c: {} for c in CONTRASTS}
    constructed = {c: {} for c in CONTRASTS}
    steady = {c: [] for c in CONTRASTS}
    totals = Counter()
    for file, rows in allrows.items():
        tags = {i:(labels(a),labels(b)) for i, (_, a, b) in rows.items()}
        pools = {b: [row[j+1] for i, row in rows.items()
                     for j, label in enumerate(tags[i]) if label == b] for b in BANDS}
        totals.update(t for pair in tags.values() for t in pair)
        print(file, "sole halves S,R,B", *(len(pools[b]) for b in BANDS))
        used, switches = set(), Counter()
        for c in CONTRASTS:
            natural[c][file] = []
        for i, (a, b) in tags.items():
            c = next((v for v in CONTRASTS if a+b in (v, v[::-1])), None)
            if c is None:
                continue
            switches[c] += 1
            near = [j for j in tags if j not in used and tags[j] == (a, a)]
            if near:
                win = min(near, key=lambda j:(abs(i-j), j))
                used.add(win)
                natural[c][file].append((flags(rows[i][0], c)[1],
                                         flags(rows[win][0], c)[1]))
        for c in CONTRASTS:
            whole = [flags(t, c) for t, _, _ in rows.values()]
            print(file, c, "whole", counts(whole))
            n = switches[c]
            paired = natural[c][file]
            print(file, c, "switches", n, "matched", len(paired),
                  "switch,steady", sum(a for a,b in paired), sum(b for a,b in paired))
            z = benchmark(zip(pools[c[0]], pools[c[1]]), c)
            constructed[c][file] = z
            print(file, c, "serial", counts(z[::2]), "overlay", counts(z[1::2]))
            for b in c:
                steady[c].extend(flags(joint(a, v, 20000), c)
                                 for a, v in zip(pools[b][::2], pools[b][1::2]))
    print("half labels", sorted(totals.items()))
    for c in CONTRASTS:
        files = constructed[c]
        z = [x for group in files.values() for x in group]
        diff = {k:[(o[1], s[1]) for s, o in zip(v[::2],v[1::2])] for k, v in files.items()}
        print("total", c, "contributing files", sum(bool(v) for v in files.values()),
              "serial", counts(z[::2]), "overlay", counts(z[1::2]),
              "same", counts(steady[c]))
        print("leave-file-out", c, "overlay minus serial", span(diff),
              "switch minus steady", span(natural[c]))


if __name__ == "__main__":
    paths = manifest(Path(sys.argv[1]))
    print("Counts are loose,concurrent fast-first then loose,concurrent slow-first")
    synthetic()
    diagnostics(paths)
    summarize(scan(paths))
