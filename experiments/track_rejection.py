"""Rank an outside mark against resumptions in the same age band."""
import argparse
import subprocess
from collections import Counter, namedtuple
from hashlib import file_digest
from pathlib import Path

import numpy as np
import xlrd

HERE = Path(__file__).resolve().parent
Pulse = namedtuple('Pulse', 'x level clean')


def files(root):
    paths = {}
    for manifest in ('inputs.sha256', 'may-audio.sha256'):
        for line in (HERE / manifest).read_text().splitlines():
            digest, name = line.split()
            if name.startswith('S04/'):
                path = root / name
                with path.open('rb') as f:
                    if file_digest(f, 'sha256').hexdigest() != digest:
                        raise ValueError(name)
                paths.setdefault(path.stem, {})[path.suffix] = path
    assert len(paths) == 27
    for name, pair in sorted(paths.items()):
        sheet = xlrd.open_workbook(str(pair['.xls'])).sheet_by_index(0)
        rows = {}
        for i in range(1, sheet.nrows):
            marks = [round(t*60000) for t in sheet.row_values(i)[4:] if t != '']
            if not marks or any(b <= a for a, b in zip(marks, marks[1:])):
                raise ValueError((name, i+1))
            rows[i+1] = marks
        raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(pair['.flac']),
                                       '-f', 's16le', '-'])
        yield name, rows, np.frombuffer(raw, '<i2').astype(float)


def pulse(audio, t):
    if t < 180 or t+180 >= len(audio):
        return None
    region = audio[t-120:t+121]
    dev = abs(region - region.mean())
    center = t - 120 + dev.argmax()
    x = audio[center-60:center+61]
    x = x - x.mean()
    if not x.any():
        return None
    clean = (t >= 1200 and abs(audio[t-180:t+181]).max() < .999 * 32768
             and dev.max() >= 5 * audio[t-1200:t-300].std())
    return Pulse(x/np.linalg.norm(x), 20*np.log10(dev.max()), clean)


def similarity(a, b):
    return max(abs(np.correlate(a.x, b.x, 'full')[105:136]))


Event = namedtuple('Event', 'row index t age refs score outside')


def events(rows, audio, counts):
    history = {i: [] for i in rows}
    stream = sorted((t, i, j) for i in rows for j, t in enumerate(rows[i], 1))
    marks = np.array([t for t, _, _ in stream])
    features = {t: pulse(audio, t) for t in marks if np.count_nonzero(abs(marks-t) <= 360) == 1}
    for t, i, j in stream:
        prior = [k for k in rows if len(history[k]) >= 2 and t-history[k][-1] <= 180000]
        top = sorted(prior, key=lambda k: (-history[k][-1], k))[:2]
        refs = [history[k][-2:] for k in top]
        history[i].append(t)
        if len(refs) < 2:
            counts['history'] += 1
            continue
        if not all(features.get(s) for s in [t]+refs[0]+refs[1]):
            counts['quality'] += 1
            continue
        shape, level, rhythm = [], [], []
        for a, b in refs:
            shape.append(1-sum(similarity(features[t], features[s]) for s in (a, b))/2)
            level.append(sum(abs(features[t].level-features[s].level) for s in (a, b))/2)
            rhythm.append(abs(np.log((t-b)/(b-a))))
        age = t-refs[0][-1]
        scores = np.array([min(shape), min(level), min(rhythm), age])
        counts['outside' if i not in top else 'inside'] += 1
        yield Event(i, j, t, age, frozenset(refs[0]+refs[1]), scores, i not in top)


def ranks(name, events, disjoint=False):
    for x in events:
        if not x.outside:
            continue
        wins = []
        for y in events:
            if y.outside or x.age//6000 != y.age//6000:
                continue
            if disjoint and (x.refs | {x.t}) & (y.refs | {y.t}):
                continue
            diff = x.score-y.score
            wins.append(np.where(abs(diff) <= 1e-9, .5, diff > 0))
        if wins:
            yield name, x, len(wins), np.mean(wins, axis=0)


def summary(label, rows):
    if rows:
        print(label, len(rows), sum(r[2] for r in rows),
              *np.round(np.mean([r[3] for r in rows], axis=0), 5))
    else:
        print(label, 0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('--details', action='store_true')
    args = parser.parse_args()
    full, disjoint = [], []
    print('outside matched, comparisons, mean wins for shape level rhythm age')
    for name, rows, audio in files(args.root):
        count = Counter()
        stream = list(events(rows, audio, count))
        batch = list(ranks(name, stream))
        print(name, dict(count))
        summary(name, batch)
        if args.details:
            for _, x, n, scores in batch:
                print('event', name, x.row, x.index, x.age, n, *np.round(scores, 5))
        full.extend(batch)
        disjoint.extend(ranks(name, stream, True))
    for day in ('sw140', 'sw143', ''):
        selected = [r for r in full if r[0].startswith(day)]
        summary(day or 'all', selected)
        summary('first', [r for r in selected if r[1].index == 1])
        summary('recent', [r for r in selected if r[1].age < 30000])
        summary('disjoint', [r for r in disjoint if r[0].startswith(day)])
    for tag in ('sw140a', 'sw140b', 'sw143a'):
        summary('omit '+tag, [r for r in full if not r[0].startswith(tag)])


if __name__ == '__main__':
    main()
