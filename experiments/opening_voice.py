"""T-684. Compare signed click waveforms within each tag, never across sensors."""
import hashlib
import sys
from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path
from statistics import median
from typing import NamedTuple

import numpy as np
import soundfile as sf
import xlrd


class Series(NamedTuple):
    file: str
    row: int
    times: tuple


def read(folder):
    waves, labels = {}, {}
    for entry in Path(__file__).with_name("sensor-shape.sha256").read_text().splitlines():
        digest, name = entry.split()
        path = folder / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(name)
        if path.suffix == ".flac":
            data, rate = sf.read(path)
            assert rate == 60000 and data.ndim == 1
            waves[path.stem] = data
            continue
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        for i in range(1, sheet.nrows):
            row = sheet.row_values(i)
            times = tuple(round(v*60000) for v in row[4:] if v != "")
            assert len(times) == row[0] and min(np.diff(times)) > 0
            assert row[1] in (0, 1)
            labels[Series(path.stem, i+1, times)] = int(row[1])
    return waves, labels


def linked(calls):
    sides = [[c for c in calls if c.file[5] == s and len(c.times) >= 4] for s in "ab"]
    edges, degree = [], Counter()
    for a, b in product(*sides):
        if len(a.times) != len(b.times):
            continue
        if max(abs(np.diff(a.times)-np.diff(b.times))) <= 120:
            edges.append((a, b))
            degree.update([a, b])
    windows = defaultdict(list)
    for a, b in edges:
        if degree[a] == degree[b] == 1:
            windows[a.file, b.file].append((a, b))
    pairs = []
    for files, links in sorted(windows.items()):
        shifts = [b.times[0]-a.times[0] for a, b in links]
        residuals = [x-median(shifts[:i]+shifts[i+1:]) for i, x in enumerate(shifts)]
        print(*files, "within 15 ms at shifts 0, -1, +1 s",
              [sum(abs(r+s) <= 900 for r in residuals) for s in (0, -60000, 60000)])
        pairs.extend(p for p, r in zip(links, residuals) if abs(r) <= 900)
    return sorted(pairs)


def snippets(c, waves, calls, mode, stats):
    signal = waves[c.file]
    others = [t for d in calls if d.file == c.file and c != d for t in d.times]
    left, right = (30, 90) if mode == "short" else (60, 300)
    clicks = []
    for i, t in enumerate(c.times):
        if mode == "first" and i >= len(c.times)//2:
            continue
        if mode == "last" and i < (len(c.times)+1)//2:
            continue
        t += 1800 if mode == "decoy" else 0
        if any(abs(t-u) <= 600 for u in others):
            stats["competing"] += 1
            continue
        if t < 1200 or t+60+right > len(signal):
            stats["edge"] += 1
            continue
        peak = t-60+int(np.argmax(abs(signal[t-60:t+61])))
        rms = np.sqrt(np.mean(signal[t-1200:t-300]**2))
        if abs(signal[peak]) < 5*rms or not signal[peak]:
            stats["weak"] += 1
            continue
        x = signal[peak-left:peak+right]
        if max(abs(x)) >= 0.99:
            stats["saturated"] += 1
            if mode == "clean":
                continue
        centered = x-x.mean()
        clicks.append(centered/np.linalg.norm(centered))
    stats["kept"] += len(clicks)
    return clicks


def matrix(xs, ys):
    # A finite (not circular) cross-correlation with both whole-window norms.
    return np.array([[np.correlate(x, y, "full")[len(x)-31:len(x)+30].max()
                      for y in ys] for x in xs])


def quartet(calls, snippets_by_call, minimum):
    """Report each of the six comparisons and the two signed margins."""
    data = [snippets_by_call[c] for c in calls]
    print(calls[0].file, "usable", *map(len, data))
    for j, k in combinations(range(4), 2):
        if min(len(data[j]), len(data[k])) >= minimum:
            print(f"{j+1}:{k+1} {np.median(matrix(data[j], data[k])):.5f}", end=" ")
    print()
    for j in (0, 1):
        if min(len(data[z]) for z in (j, 2, 3)) < minimum:
            print(f"H{j+1} abstain")
            continue
        q, r = (matrix(data[j], data[k]) for k in (2, 3))
        # Remove the same history click from both comparisons, or one template click.
        leave = [np.median(np.delete(r, i, 0))-np.median(np.delete(q, i, 0))
                 for i in range(len(q))]
        leave += [np.median(r)-np.median(np.delete(q, i, 1)) for i in range(q.shape[1])]
        leave += [np.median(np.delete(r, i, 1))-np.median(q) for i in range(r.shape[1])]
        print(f"H{j+1} R-Q {np.median(r)-np.median(q):.5f} "
              f"delete one {min(leave):.5f} to {max(leave):.5f}")


def transfer(pairs, labels, clips):
    # Neither a sheet's IPI nor a receiver's level is a feature.
    windows = sorted({a.file for a, b in pairs})
    assert len(windows) == 2
    refs = {p: ("-", "b", "a", "+")[2*labels[p[0]]+labels[p[1]]] for p in pairs}
    singles = [[p for p in pairs if p[0].file == w and refs[p] in "ab"] for w in windows]
    similarities = {}
    for p, t in product(pairs, sum(singles, [])):
        if p[0].file != t[0].file and min(len(clips[c]) for c in p+t) >= 3:
            similarities[p, t] = [float(np.median(matrix(clips[c], clips[d])))
                                  for c, d in zip(p, t)]

    def classify(p, mapping):
        by_label = [[similarities[p, t] for t, label in mapping.items()
                     if label == s and (p, t) in similarities] for s in "ab"]
        if not all(by_label):
            return "?", []
        a, b = [np.median(sample, axis=0) for sample in by_label]
        gap = a-b
        result = "a" if min(gap) >= .10 else "b" if max(gap) <= -.10 else "?"
        return result, [round(float(x), 4) for x in gap]

    print("a row/b row, proxy (+ both, - neither), answer, a-b on each recorder")
    for p in pairs:
        print(p[0].file, p[0].row, p[1].row, refs[p], *classify(p, refs))
    for i, group in enumerate(singles):
        # Earlier output broke 2:2 in row order (b). Display both tied baselines.
        freq = Counter(refs[p] for p in singles[1-i])
        majority = {s: sum(refs[p] == s for p in group) for s in freq if freq[s] == max(freq.values())}
        print(windows[i], "proxies", dict(Counter(refs[p] for p in group)),
              "other-window majority hits", majority)

    def outcomes(mapping):
        result = Counter()
        for p in sum(singles, []):
            vote, _ = classify(p, mapping)
            result["abstain" if vote == "?" else "right" if vote == mapping[p] else "wrong"] += 1
        return result

    def net(counts):
        return counts["right"]-counts["wrong"]

    observed = outcomes(refs)
    histogram = Counter()
    choices = [list(combinations(g, sum(refs[p] == "a" for p in g))) for g in singles]
    for first, second in product(*choices):
        mapping = {p: "a" if p in first+second else "b" for p in sum(singles, [])}
        histogram[net(outcomes(mapping))] += 1
    print("proxies", dict(observed), "permutations at least as good",
          sum(n for k, n in histogram.items() if k >= net(observed)),
          "of", sum(histogram.values()), "net scores", dict(sorted(histogram.items())))


def main(folder):
    waves, labels = read(folder)
    pairs = linked(list(labels))
    print(len(labels), "series", sum(len(c.times) for c in labels), "marks",
          len(pairs), "links", sum(len(a.times) for a, b in pairs), "paired clicks")
    target = [p for p in pairs if p[0].file == "sw140a_Coda_16" and 17 <= p[0].row <= 20]
    assert [b.row for a, b in target] == [13, 14, 15, 16]
    for mode in ("primary", "short", "clean", "first", "last", "decoy"):
        stats = Counter()
        clips = {c: snippets(c, waves, labels, mode, stats) for p in pairs for c in p}
        print(mode, dict(stats))
        for side in zip(*target):
            quartet(side, clips, 2 if mode in ("first", "last") else 3)
        if mode == "primary":
            transfer(pairs, labels, clips)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
