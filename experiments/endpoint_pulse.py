"""Order the two outer marked pulses by normalized waveform roughness."""
import argparse
import subprocess
from collections import Counter, defaultdict, namedtuple
from hashlib import file_digest
from itertools import combinations, permutations
from pathlib import Path

import numpy as np
import xlrd

HERE = Path(__file__).resolve().parent
MS = 60
Pair = namedtuple('Pair', 'shape level interior clean equal_level isolated five')


def inventory(root, auxiliary, day):
    entries = {}
    files = ['sensor-shape.sha256'] if auxiliary else ['inputs.sha256', 'may-audio.sha256']
    for manifest in files:
        for line in (HERE / manifest).read_text().splitlines():
            sha, name = line.split()
            if auxiliary:
                name = 'S04/' + name
            if name.startswith('S04/' + day):
                path = root / name
                with path.open('rb') as f:
                    if file_digest(f, 'sha256').hexdigest() != sha:
                        raise ValueError(name)
                entries.setdefault(path.stem, {})[path.suffix] = path
    assert len(entries) == (7 if auxiliary else 18 if day == 'sw140' else 9)
    assert all(set(files) == {'.xls', '.flac'} for files in entries.values())
    return entries


def score(audio, t):
    region = audio[t-120:t+121]
    heights = abs(region - region.mean())
    center = t + heights.argmax() - 120
    y = audio[center-60:center+61]
    y = y - y.mean()
    if not y.any() or max(heights) == 0:
        return None
    diff = np.diff(y)
    roughness = (diff @ diff) / (y @ y)
    clean = (max(abs(audio[t-180:t+181])) < .999 * 32768 and
             max(heights) >= 5 * audio[t-1200:t-300].std())
    return roughness, max(heights), clean


def read(root, day, auxiliary=False):
    items = inventory(root, auxiliary, day)
    counts = Counter(files=len(items))
    rows = {}
    for name, paths in items.items():
        sheet = xlrd.open_workbook(str(paths['.xls'])).sheet_by_index(0)
        for i in range(1, sheet.nrows):
            marks = [round(t*60000) for t in sheet.row_values(i)[4:] if t != '']
            if not marks or any(t <= s for s, t in zip(marks, marks[1:])):
                raise ValueError(f'Check {name} row {i+1}')
            rows[name, i+1] = marks
            counts['rows'] += 1
            counts['marks'] += len(marks)
    gaps = {key: np.diff(t) for key, t in rows.items() if len(t) >= 5}
    counts['short'] = len(rows) - len(gaps)
    matches = {key: [] for key in gaps}
    for a, b in combinations(gaps, 2):
        if a[0] == b[0] or (auxiliary and a[0][:6] == b[0][:6]):
            continue
        if len(gaps[a]) == len(gaps[b]) and max(abs(gaps[a] - gaps[b])) <= 2*MS:
            matches[a].append(b)
            matches[b].append(a)
    result = {}
    for name, paths in items.items():
        raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(paths['.flac']),
                                       '-f', 's16le', '-'])
        audio = np.frombuffer(raw, '<i2').astype(float)
        local = {k: t for k, t in rows.items() if k[0] == name}
        all_marks = np.array([x for t in local.values() for x in t])
        for k, t in local.items():
            if len(t) < 5:
                continue
            if not auxiliary and matches[k]:
                counts['duplicate'] += 1
                continue
            selected = [t[0], t[1], t[-2], t[-1]]
            if any(sum(abs(all_marks - x) <= 6*MS) > 1 for x in selected):
                counts['close'] += 1
                continue
            if t[0] < 20*MS or t[-1]+3*MS >= len(audio):
                counts['edge'] += 1
                continue
            features = [score(audio, x) for x in selected]
            if any(f is None for f in features):
                counts['energy'] += 1
                continue
            shape, peaks, quality = zip(*features)
            isolated = not any(max(t[0], other[0]) <= min(t[-1], other[-1])
                               for key, other in local.items() if k != key)
            result[k] = Pair(shape[0]-shape[3], peaks[0]-peaks[3], shape[1]-shape[2],
                             all(quality), abs(20*np.log10(peaks[0]/peaks[3])) <= 3,
                             isolated, len(t) == 5)
    counts['kept'] = len(result)
    print(day, 'auxiliary' if auxiliary else 'launch', dict(counts))
    return result, matches


def sign(delta):
    return 0 if abs(delta) <= 1e-9 else (1 if delta > 0 else -1)


def fit(rows):
    return tuple(1 if sum(sign(p[j]) for p in rows.values()) >= 0 else -1
                 for j in (0, 1))


def vote(p, directions):
    rougher, louder = directions
    return sign(p.shape)*rougher, sign(p.level)*louder, sign(p.interior)*rougher


def report(rows, directions, details):
    def show(label, group):
        scores = [vote(p, directions) for p in group]
        print(label, len(scores), *(sum((r[i]+1)/2 for r in scores) for i in range(3)))

    print('group N hits: shape, level, interior')
    show('all', rows.values())
    for attr in ('five', 'isolated', 'equal_level', 'clean'):
        show(attr, [p for p in rows.values() if getattr(p, attr)])
    for n in (6, None):
        for prefix in sorted(set(k[:n] for k, _ in rows)):
            show(prefix, [p for (k, _), p in rows.items() if k[:n] == prefix])
            if any(k[:n] != prefix for k, _ in rows):
                show('without_' + prefix, [p for (k, _), p in rows.items() if k[:n] != prefix])
    print('file, first-sheet row, signs (shape, level, interior), clean, equal-level, isolated, five')
    for k, p in rows.items():
        result = vote(p, directions)
        if details or result[0] != 1:
            print('row', *k, *result, *(int(x) for x in p[3:]))


def alternatives(blocks, j):
    """Post hoc comparison. Keep sign margins within each pair of files."""
    distribution = Counter({0: 1})
    observed = 0
    for block in blocks.values():
        left = [a[j] for a, b in block]
        right = [b[j] for a, b in block]
        observed += sum(x*y < 0 for x, y in zip(left, right))
        changes = Counter(sum(x*y < 0 for x, y in zip(left, order))
                          for order in permutations(right))
        updated = Counter()
        for x, nx in distribution.items():
            for y, ny in changes.items():
                updated[x+y] += nx * ny
        distribution = updated
    total = sum(distribution.values())
    mean = sum(k*n for k, n in distribution.items()) / total
    print(('shape', 'level')[j], 'observed', observed, 'reorders', total, 'mean', mean,
          'at most', sum(n for k, n in distribution.items() if k <= observed),
          'at least', sum(n for k, n in distribution.items() if k >= observed))


def cross_tag(root, directions):
    rows, matches = read(root, 'sw140', auxiliary=True)
    pairs = [(k, v[0]) for k, v in matches.items()
             if len(v) == 1 and k < v[0] and matches[v[0]] == [k]]
    print('mutual pairs before screening', len(pairs))
    blocks = defaultdict(list)
    flips = Counter()
    for a, b in pairs:
        if a not in rows or b not in rows:
            flips['excluded'] += 1
            continue
        u, v = vote(rows[a], directions), vote(rows[b], directions)
        print('pair', *a, *b, *u, *v)
        blocks[a[0], b[0]].append((u, v))
        if rows[a].clean and rows[b].clean:
            print('clean pair', *a, *b, *u, *v)
        flips['kept'] += 1
        for i, name in enumerate(['shape', 'level', 'interior']):
            flips[name + ' flip'] += int(u[i]*v[i] == -1)
            flips[name + ' tie'] += int(u[i]*v[i] == 0)
    print('pairs', dict(flips))
    for j in (0, 1):
        alternatives(blocks, j)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('--details', action='store_true')
    parser.add_argument('--paired', action='store_true')
    args = parser.parse_args()
    training, _ = read(args.root, 'sw140')
    print('training votes', [dict(Counter(sign(p[i]) for p in training.values()))
                             for i in (0, 1)])
    directions = fit(training)
    print('20 May shape and level directions', *directions)
    assert directions == (1, 1)
    report(training, directions, args.details)
    testing, _ = read(args.root, 'sw143')
    report(testing, directions, args.details)
    if args.paired:
        cross_tag(args.root, directions)
