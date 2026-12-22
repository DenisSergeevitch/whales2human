"""Time-blind fifth-click spectrum comparison. See fifth-spectrum-plan.md."""
import argparse
import hashlib
from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path
from statistics import median
from typing import NamedTuple

import numpy as np
import soundfile as sf
import xlrd

RATE = 60_000
PROPOSED = 8_113_520  # B19 disputed mark in #485, zero based


class Row(NamedTuple):
    file: str
    number: int
    marks: tuple


def sample(sheet, row, col):
    if col >= sheet.ncols:
        return None
    value = sheet.cell_value(row-1, col)
    return round(RATE*value) if isinstance(value, (int, float)) else None


def inputs(root):
    sheets, audio = {}, {}
    manifest = Path(__file__).with_name('sensor-shape.sha256')
    for line in manifest.read_text().splitlines():
        digest, name = line.split()
        path = root/name
        with path.open('rb') as f:
            if hashlib.file_digest(f, 'sha256').hexdigest() != digest:
                raise ValueError(name)
        if path.suffix == '.xls':
            sheets[path.stem] = xlrd.open_workbook(str(path)).sheet_by_index(0)
        else:
            audio[path.stem], rate = sf.read(path)
            if rate != RATE or audio[path.stem].ndim != 1:
                raise ValueError(name)
    return sheets, audio


def freeze(sheets):
    tags = defaultdict(list)
    for name, sheet in sheets.items():
        n = 0
        for i in range(2, sheet.nrows+1):
            marks = tuple(sample(sheet, i, col) for col in range(4, 8))
            if None not in marks and min(np.diff(marks)) > 0:
                tags[name[5]].append(Row(name, i, marks))
                n += 1
        print(name, 'four / all', n, sheet.nrows-1)
    matches = [(a, b) for a, b in product(tags['a'], tags['b'])
               if max(abs(np.diff(a.marks)-np.diff(b.marks))) <= 120]
    degree = Counter(r for m in matches for r in m)
    groups = defaultdict(list)
    for a, b in matches:
        if degree[a] == degree[b] == 1:
            groups[a.file, b.file].append((a, b))
    print('matches / unique', len(matches), sum(map(len, groups.values())))
    frozen = {}
    for key, group in groups.items():
        if len(group) < 4:
            print(key, 'too few links', len(group))
            continue
        offsets = [b.marks[0]-a.marks[0] for a, b in group]
        links = [p for i, p in enumerate(group)
                 if abs(offsets[i]-median(offsets[:i]+offsets[i+1:])) <= 900]
        frozen[key] = sorted(links, key=lambda p: (p[0].marks[0], p[0].number))
        print(key, 'unique', len(group), 'locked', [(a.number, b.number) for a, b in frozen[key]])
    return frozen


def pulse(x, t):
    # T-202 peak and shape, including its fixed 240-point transform.
    if t < 1200 or t+300 > len(x):
        return None
    noise = x[t-1200:t-300].std()
    y = x[t-120:t+121]
    delta = abs(y-y.mean())
    if not noise or delta.max() < 3*noise:
        print("below threshold at sample", t, "ratio", delta.max()/noise if noise else None)
        return None
    j = t-120+int(delta.argmax())
    shapes = []
    for half in (105, 60):
        z = x[j-half:j+half]
        window = (z-z.mean())*np.hanning(len(z))
        power = abs(np.fft.rfft(window, 240)[4:40])**2
        spectrum = np.log(np.maximum(power, 1e-20))
        shapes.append(spectrum-spectrum.mean())
    return np.stack(shapes), max(abs(x[j-105:j+105])) >= .999


def measure(links, sheets, audio, replace=False):
    kept, shapes, clipped = [], [], set()
    for pair in links:
        complete = []
        for r in pair:
            assert len(r.marks) == 4
            fifth = sample(sheets[r.file], r.number, 8)
            if replace and r.file == 'sw140b_Coda_19' and r.number == 11:
                fifth = PROPOSED
            if fifth is None or fifth <= r.marks[-1]:
                print('no fifth', r.file, r.number)
                continue
            complete.append(r._replace(marks=r.marks+(fifth,)))
        if len(complete) < 2:
            continue
        views = [[pulse(audio[r.file], t) for t in r.marks] for r in complete]
        invalid = [(r.file, r.number, i) for r, view in zip(complete, views)
                   for i, v in enumerate(view, 1) if v is None]
        if invalid:
            print('signal or edge failure', invalid)
            continue
        if any(v[1] for view in views for v in view):
            clipped.add(len(kept))
        kept.append(tuple(complete))
        shapes.append([[v[0] for v in view] for view in views])
    return kept, np.asarray(shapes), clipped


def score(d, shift=0):
    # Rows are A queries, columns B candidates. Each answer gets n-1 rivals.
    n = len(d)
    target = d[np.arange(n), (np.arange(n)+shift) % n, None]
    ranks = 1 + (d < target).sum(axis=1) + .5*((d == target).sum(axis=1)-1)
    return np.mean((n-ranks)/(n-1)), ranks


def comparisons(x):
    first = x[:, :, :4].mean(axis=2)
    last = x[:, :, 4]
    for v in (last-first, last, first):
        yield np.linalg.norm(v[:, None, 0]-v[None, :, 1], axis=-1)


def summary(name, matrices):
    if len(matrices[0]) < 5:
        print(name, 'below five', len(matrices[0]))
        return
    actual, raw, opening = [score(d)[0] for d in matrices]
    shifts = [score(matrices[0], k)[0] for k in range(1, len(matrices[0]))]
    cutoff = np.percentile(shifts, 95)
    passed = actual >= .60 and actual >= max(raw, opening)+.05 and actual > cutoff
    print(name, len(matrices[0]), 'change/fifth/opening/shift95',
          *(round(float(v), 6) for v in (actual, raw, opening, cutoff)), 'pass', bool(passed))


def study(links, x, clipped):
    labels = [(a.number, b.number) for a, b in links]
    n = len(links)
    if n < 5:
        print('abstain', labels)
        return
    ds = list(comparisons(x[:, :, :, 0]))
    summary('primary', ds)
    summary('reverse', [d.T for d in ds])
    summary('short', list(comparisons(x[:, :, :, 1])))
    ranks = [score(d)[1] for d in ds]
    print('unique top choices', *(int(np.sum(rank == 1)) for rank in ranks))
    for i, label in enumerate(labels):
        print('rows', label, 'ranks', *(float(r[i]) for r in ranks),
              'top B', [links[j][1].number for j in np.flatnonzero(ds[0][i] == ds[0][i].min())])
    overlap = {k for i, j in combinations(range(n), 2)
               for a, b in zip(links[i], links[j])
               if max(a.marks[0], b.marks[0]) <= min(a.marks[4], b.marks[4])
               for k in (i, j)}
    print('clipped', [labels[i] for i in sorted(clipped)], 'overlap', [labels[i] for i in sorted(overlap)])
    for omit in [{i} for i in range(n)] + [overlap | clipped]:
        keep = [i for i in range(n) if i not in omit]
        summary('omit '+str([labels[i] for i in sorted(omit)]), [d[np.ix_(keep, keep)] for d in ds])


def background(x, center):
    # Diagnostic only. Keep every original signal decision.
    other = round(135.2068333*RATE)
    start = center-1200
    z = x[start:center-300]
    y = x[center-120:center+121]
    peak = abs(y-y.mean()).max()
    energy = (z-z.mean())**2
    share = energy[abs(start+np.arange(len(z))-other) <= 60].sum()/energy.sum()
    blocks = np.lib.stride_tricks.sliding_window_view(energy, 121)
    fractions = blocks.sum(axis=1)/energy.sum()
    print('center', center, 'peak/background', peak/z.std(), 'other share', share,
          'max', fractions.max(), 'at least this share', np.sum(fractions >= share), '/', len(blocks))


def main(root):
    sheets, audio = inputs(root)
    frozen = freeze(sheets)
    for key, links in frozen.items():
        print(key)
        kept, shapes, clipped = measure(links, sheets, audio)
        study(kept, shapes, clipped)
        if key == ('sw140a_Coda_15', 'sw140b_Coda_19'):
            background(audio[key[1]], sample(sheets[key[1]], 11, 8))
            background(audio[key[1]], PROPOSED)
            print('diagnostic with #485 center only')
            alternative, x, _ = measure(links, sheets, audio, replace=True)
            labels = [(a.number, b.number) for a, b in kept]
            if [(a.number, b.number) for a, b in alternative] != labels or (12, 11) not in labels:
                print('abstain on replacement')
                continue
            for name, d in zip(('change', 'fifth', 'opening'), comparisons(x[:, :, :, 0])):
                value, rank = score(d)
                print(name, 'score', round(float(value), 6), 'rank for 12/11', rank[labels.index((12, 11))],
                      'top choices', np.sum(rank == 1))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('S04', type=Path)
    main(parser.parse_args().S04)
