"""Alternate T-820 calculation on the same verified May audio."""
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


def compare(a, b):
    return .5 if a == b else float(a > b)


def sides(signal, center):
    win = .5 - .5*np.cos(2*np.pi*np.arange(330)/329)
    variances, ratios = [], []
    for sign in (-1, 1):
        w = signal[center+sign*np.arange(31, 361)]
        variances.append(330*(w@w)-w.sum()**2)
        power = np.abs(np.fft.fft((330*w-w.sum())*win/330, n=600))**2
        ratios.append(max(1e-12, sum(power[80:160]))/max(1e-12, sum(power[20:80])))
    return compare(variances[1], variances[0]), compare(*ratios)


def rows_by_file(root, directory):
    groups = defaultdict(list)
    for name, labels, x in recordings(root, directory):
        marks = sorted(t for row in labels.values() for t in row)
        isolated = {z for a, z, b in zip([-10000]+marks, marks, marks[1:]+[len(x)+10000])
                    if min(z-a, b-z) > 1800 and min(z, len(x)-1-z) >= 1920}
        for r, times in labels.items():
            if len(times) < 4:
                continue
            for j, t in enumerate(times):
                if t not in isolated:
                    continue
                peak = focus(x, t)
                cut = x[peak-30:peak+31]
                w = 61*cut-cut.sum()
                if not w.any():
                    continue
                score = compare(w[31:]@w[31:], w[:30]@w[:30])
                core = w/np.sqrt(w@w)*(-1 if w[30] < 0 else 1)
                va, shape = sides(x, peak)
                bg, bgshape = sides(x, focus(x, t-1080))
                loud = max(abs(x[t-180:t+181])) >= .999*32768
                low = abs(x[peak]-fmean(x[t-120:t+121])) < 5*np.std(x[t-1200:t-300])
                groups[name].append((r, j, va, bg, shape, bgshape, core, score, loud or low))
    return groups


def verify(all_marks, strict):
    marks = {name:[z for z in rows if not (strict and z[-1])] for name, rows in all_marks.items()}
    proto = {}
    for name, rows in marks.items():
        if name.startswith("sw140") and rows:
            counts = Counter(r[0] for r in rows)
            proto[name] = sum(r[6]/counts[r[0]] for r in rows)/len(counts)
    output = defaultdict(list)
    for name, rows in marks.items():
        if not rows:
            continue
        day = name[:5]
        template = sum(v for k, v in proto.items() if k != name)
        counts = Counter(r[0] for r in rows)
        total = np.zeros(6)
        early, late = [], []
        lookup = {(v[0], v[1]):v[2] for v in rows}
        for r, j, va, bg, spec, ref, core, energy, _ in rows:
            pred = compare((core-core[::-1])@template, 0)
            total += np.array([va, bg, spec, ref, pred, energy])/(len(counts)*counts[r])
            if (r, j-1) in lookup:
                early.append(lookup[r, j-1])
                late.append(va)
        output[day, "H1-3"].append(total)
        if len(early) > 1:
            a, b = np.array(early), np.array(late)

            def match(offset):
                y = np.roll(b, offset)
                return np.mean(np.where((a == .5) | (y == .5), .5, a == y))

            output[day, "H4"].append([match(0), fmean(b), fmean(map(match, range(1, len(b))))])
    for k, group in sorted(output.items()):
        print(strict, *k, len(group), *(f"{v:.7f}" for v in np.mean(group, axis=0)))


if __name__ == "__main__":
    data = rows_by_file(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).parent)
    for strict in (False, True):
        verify(data, strict)
