"""Test cross-tag order using timing-only links. No need for original pilot audio."""
import sys
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import permutations, product
from pathlib import Path
from statistics import median

import numpy as np
import soundfile as sf
import xlrd

RATE = 60000
ORDERS = list(permutations(range(3)))
MANIFEST = 'bf967176bb164c1a0a5417f8783483c2d13f7b7dca2a13dedde3c06201a6baac'


def inputs(root, manifest):
    if sha256(manifest.read_bytes()).hexdigest() != MANIFEST:
        raise ValueError('check S04 file list')
    marks, audio = {}, {}
    for line in manifest.read_text().splitlines():
        pin, file = line.split()
        path = root/file
        if sha256(path.read_bytes()).hexdigest() != pin:
            raise ValueError(file)
        if file.endswith('.flac'):
            a, fs = sf.read(path)
            if fs != RATE or a.ndim != 1:
                raise ValueError(file)
            audio[path.stem] = a
        else:
            sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
            for i in range(1, sheet.nrows):
                row = sheet.row_values(i)
                t = np.array([round(v*RATE) for v in row[4:] if v != ''])
                if len(t) == row[0] and row[1] in (0, 1) and (np.diff(t) > 0).all():
                    marks[path.stem, i+1] = t
    return marks, audio


def links(marks):
    left, right = [[k for k in marks if k[0].startswith(t)] for t in ('sw140a', 'sw140b')]
    matches, count = defaultdict(list), Counter()
    for a, b in product(left, right):
        u, v = marks[a], marks[b]
        if len(u) == len(v) >= 4 and max(abs(np.diff(v)-np.diff(u))) <= 120:
            matches[a[0], b[0]].append((a, b))
            count.update([a, b])
    print('valid rows, >=4 marks', len(marks), sum(len(t)>=4 for t in marks.values()))
    for pair, group in sorted(matches.items()):
        unique = [(a, b) for a, b in group if count[a] == count[b] == 1]
        print('candidates, unique', *pair, len(group), len(unique))
        if len(unique) < 4:
            continue
        offset = [int(marks[b][0] - marks[a][0]) for a, b in unique]
        for i, (a, b) in enumerate(unique):
            if abs(offset[i]-median(offset[:i]+offset[i+1:])) <= 900:
                yield a, b


def shapes(x, t, shift):
    clips = np.stack([x[j+shift:j+shift+240] for j in t[:3]])
    power = abs(np.fft.rfft(clips, n=256, axis=1))**2
    freq = np.fft.rfftfreq(256, 1/RATE)
    return power[:, (freq >= 2000) & (freq <= 16000)]


def preference(a, b):
    # Maximize cosine similarity, or match ascending energy ranks.
    x = a/np.linalg.norm(a, axis=1, keepdims=True)
    y = b/np.linalg.norm(b, axis=1, keepdims=True)
    shape = np.array([np.sum(x*y[list(order)]) for order in ORDERS])
    energy = np.array([a.sum(1)@b[list(order)].sum(1) for order in ORDERS])
    def fraction(v):
        return float(v[0] == v.max())/np.sum(v == v.max())
    return fraction(shape), fraction(energy), ''.join(str(j+1) for j in ORDERS[shape.argmax()])


def run(root, manifest):
    marks, data = inputs(root, manifest)
    scores = defaultdict(list)
    clean, unclipped = [], []
    def clear(key):
        return not any(abs(u-v) <= 300 for v in marks[key][:3]
                       for k, seq in marks.items() if k != key and k[0] == key[0] for u in seq)
    for a, b in links(marks):
        if any(marks[k][0] < 0 or marks[k][2]+960 > len(data[k[0]]) for k in (a, b)):
            print('incomplete', *a, *b)
            continue
        def compare(shift):
            return preference(*(shapes(data[k[0]], marks[k], shift) for k in (a,b)))
        hit, level, order = compare(0)
        late, _, _ = compare(720)
        entry = [hit, level, late, 1/6]
        scores[a[0], b[0]].append(entry)
        isolated = clear(a) and clear(b)
        # Post hoc sensitivity to near-full-scale samples in any scored window.
        clipped = any(np.max(abs(data[k[0]][j+h:j+h+240])) >= .999
                      for k in (a, b) for j in marks[k][:3] for h in (0, 720))
        if not clipped:
            unclipped.append(entry)
        if isolated:
            clean.append(entry)
        print('case', *a, *b, 'order', order, 'shape energy late clean', hit, level, late, int(isolated), 'clip', int(clipped))
    print('group size, sums for shape energy late chance')
    for pair, vals in sorted(scores.items()):
        print(*pair, len(vals), *np.sum(vals, axis=0))
    for label, vals in [('all', sum(scores.values(), [])), ('clean', clean), ('post-hoc below .999', unclipped)]:
        if vals:
            print(label, len(vals), *np.sum(vals, axis=0))
        else:
            print(label, 0)


if __name__ == '__main__':
    run(Path(sys.argv[1]), Path(__file__).with_name('sensor-shape.sha256'))
