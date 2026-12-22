"""Alternate T-823 calculation on the same verified May audio."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from statistics import fmean
import sys

import numpy as np
import soundfile
import xlrd


def recordings(root, directory):
    expected = {}
    for manifest in ("may-audio.sha256", "inputs.sha256"):
        for line in (directory/manifest).read_text().splitlines():
            digest, name = line.split()
            if name.startswith("S04/"):
                expected[Path(name).name] = digest
    keys = sorted(k[:-5] for k in expected if k.endswith(".flac"))
    assert len(keys) == 27
    for file in keys:
        for ext in (".flac", ".xls"):
            with (root/(file+ext)).open("rb") as data:
                if sha256(data.read()).hexdigest() != expected[file+ext]:
                    raise ValueError("Digest mismatch")
        sheet = xlrd.open_workbook(str(root/(file+".xls"))).sheets()[0]
        labels = {}
        for r in range(1, sheet.nrows):
            vals = sheet.row_values(r, start_colx=4)
            if any(t != "" for t in vals):
                labels[r+1] = [int(np.rint(v*60000)) for v in vals if v != ""]
        signal, fs = soundfile.read(root/(file+".flac"), dtype="float64")
        assert fs == 60000 and signal.ndim == 1
        yield file, labels, signal*32768


def focus(x, t):
    v = x[t-120:t+121]
    return t-120+int(np.argmax(abs(v*len(v)-sum(v))))


def centered(x, i):
    v = x[i-60:i+61]
    centered = v*121-v.sum()
    magnitude = np.sqrt(centered@centered)
    return centered/magnitude if magnitude else np.zeros_like(v)


def rebuild(x, times):
    u, l, y, r, v = times[:5]
    start, stop = l+900, r-900
    if stop-start < 2400 or not start <= y <= stop or l < 180 or r+180 >= len(x):
        return
    reference = [centered(x, focus(x, t)) for t in (l, r)]
    if not all(np.any(w) for w in reference):
        return
    kernels = np.vstack([np.lib.stride_tricks.sliding_window_view(np.pad(w, 15), 121) for w in reference])
    bins = []
    for i in range(start, stop+1, 240):
        seg = x[i:min(stop+1, i+240)]
        size = len(seg)
        amp = np.abs(size*seg-seg.sum())
        j = int(amp.argmax())
        bins.append((amp[j]/size, i+j))
    ranked = sorted(bins, key=lambda kv: -kv[0])
    dead = np.zeros(stop-start+1, dtype=bool)
    chosen = []
    for height, i in ranked:
        if not dead[i-start]:
            chosen.append((i, height))
            dead[max(0, i-start-120):i-start+121] = True
    if len(chosen) < 2:
        return
    chosen.sort()
    pulses = np.stack([centered(x, i) for i, _ in chosen])
    strength = abs(pulses@kernels.T)
    flank = strength[:, :31].max(axis=1)
    similarity = np.minimum(flank, strength[:, 31:].max(axis=1))
    split = (l-u)/((l-u)+(v-r))
    expected = l+split*(r-l)
    residual = np.array([abs(i-expected)/(r-l) for i, _ in chosen])
    mid = np.array([abs(2*i-r-l)/(2*(r-l)) for i, _ in chosen])
    hits = [abs(i-y) <= 120 for i, _ in chosen]

    def success(values):
        return hits[max(range(len(values)), key=values.__getitem__)]

    grid = any(abs(i-y) <= 120 for i in range(start+240, stop+1, 480))
    ans = [any(hits), grid, success(similarity), success(flank), success([v for i, v in chosen]),
           success(similarity-residual), success(similarity-mid), success(-residual)]
    first, runner = sorted(similarity)[-2:]
    return runner-first, runner, ans


def run(root, directory):
    sums, totals = defaultdict(list), Counter()
    for file, rows, wave in recordings(root, directory):
        records = []
        for r, t in rows.items():
            if len(t) >= 5:
                result = rebuild(wave, t)
                if result is not None:
                    records.append((r, *result))
        if len(records) < 4:
            continue
        day = file[:5]
        total = len(records)
        totals[day] += total
        v = [fmean(x) for x in zip(*(record[-1] for record in records))]
        for k in (1, 2):
            top = sorted(records, key=lambda z: (-z[k], z[0]))[:total//2]
            v.append(fmean(row[-1][2] for row in top))
        sums[day].append(v)
    for day, table in sums.items():
        print(day, totals[day], len(table), *(f"{fmean(col):.7f}" for col in zip(*table)))


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).parent)
