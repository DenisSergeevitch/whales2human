"""Recover click alignment within S04 candidate links. No caller labels."""
import hashlib
import sys
from collections import Counter
from itertools import product
from pathlib import Path
from statistics import median

import numpy as np
import soundfile as sf
import xlrd


def load(root, stem, hashes):
    for suffix in (".xls", ".flac"):
        path = root / (stem + suffix)
        if hashlib.sha256(path.read_bytes()).hexdigest() != hashes[path.name]:
            raise ValueError(path.name)
    audio, rate = sf.read(root / (stem + ".flac"))
    if rate != 60000 or audio.ndim != 1:
        raise ValueError(stem)
    sheet = xlrd.open_workbook(str(root / (stem + ".xls"))).sheet_by_index(0)
    series = {}
    for i in range(1, sheet.nrows):
        row = sheet.row_values(i)
        t = np.array([round(x * rate) for x in row[4:] if isinstance(x, float)])
        if (len(t) == row[0] and len(t) >= 4 and np.all(np.diff(t) > 0)
                and 0 <= t[0] and t[-1] < len(audio)):
            series[i + 1] = t
    print(stem, "frames", len(audio), "eligible rows", len(series), "/", sheet.nrows - 1)
    return audio, series


def link(a, b):
    candidates = [(i, j, y[0] - x[0]) for (i, x), (j, y) in product(a.items(), b.items())
                  if len(x) == len(y) and max(abs(np.diff(y - x))) <= 120]
    left = Counter(i for i, _, _ in candidates)
    right = Counter(j for _, j, _ in candidates)
    unique = [(i, j, d) for i, j, d in candidates if left[i] == right[j] == 1]
    if len(unique) < 4:
        raise ValueError("Insufficient clock anchors")
    residual = {(i, j): d - median(z for k, _, z in unique if k != i)
                for i, j, d in unique}
    print("candidate/unique", len(candidates), len(unique), "links at -1/0/+1 s",
          *[sum(abs(r + shift) <= 900 for r in residual.values())
            for shift in (-60000, 0, 60000)])
    return [key for key, r in residual.items() if abs(r) <= 900]


def feature(audio, t):
    if t < 900 or t + 480 > len(audio):
        return None
    peak = max(abs(audio[t-60:t+60]))
    noise = np.sqrt(np.mean(audio[t-900:t-300] ** 2))
    w = abs(audio[t-120:t+480])
    if not 0 < 8 * noise <= peak or max(w) >= .999:
        return None
    envelope = w.reshape(100, 6).mean(axis=1)
    envelope -= envelope.mean()
    ac = np.correlate(envelope, envelope, "full")[99:]
    if ac[0] == 0:
        return None
    return np.r_[np.log(peak), ac[20:61] / ac[0]]


def alignment(x, y):
    x = x - x.mean(axis=0)
    y = y - y.mean(axis=0)
    scores = [np.sum(x * np.roll(y, s, axis=0)) for s in range(len(x))]
    return int(scores[0] > max(scores[1:]))


def evaluate(root, hashes, first, second):
    x, a = load(root, "sw140a_Coda_" + first, hashes)
    y, b = load(root, "sw140b_Coda_" + second, hashes)
    results = []
    total = retained = 0
    print("rows, retained/total, pulse hit, level hit")
    for i, j in link(a, b):
        pairs = [(feature(x, u), feature(y, v)) for u, v in zip(a[i], b[j])]
        good = [(p, q) for p, q in pairs if p is not None and q is not None]
        total += len(pairs)
        retained += len(good)
        print(i, j, f"{len(good)}/{len(pairs)}", end=" ")
        if len(good) < 3:
            print("abstain")
            continue
        p, q = np.array(good).transpose(1, 0, 2)
        pulse = alignment(p[:, 1:], q[:, 1:])
        level = alignment(p[:, :1], q[:, :1])
        print(pulse, level)
        results.append((pulse, level, 1 / len(good)))
    print("positions", retained, "/", total, "series", len(results))
    if results:
        print("pulse, level, random", np.sum(results, axis=0))
        diff = [p - q for p, q, _ in results]
        print("delete-one range", sum(diff) - max(diff), sum(diff) - min(diff))


if __name__ == "__main__":
    manifest = Path(__file__).with_name("spectral-change.sha256")
    hashes = {name: h for h, name in map(str.split, manifest.read_text().splitlines())}
    for first, second in [("15", "19"), ("16", "21")]:
        evaluate(Path(sys.argv[1]), hashes, first, second)
