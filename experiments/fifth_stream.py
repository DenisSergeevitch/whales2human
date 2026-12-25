"""Assign one newly marked click after two clicks per known track."""
import argparse
import subprocess
from collections import Counter, namedtuple
from hashlib import file_digest
from itertools import combinations
from pathlib import Path

import numpy as np
import xlrd

HERE = Path(__file__).resolve().parent
MS = 60  # samples per ms
NAMES = 'level rhythm shape arbitration earlier'.split()
Event = namedtuple('Event', 'clip k t past ref pred quality check')
Check = namedtuple('Check', 'margins isolated clear varied alt')


def manifest(name):
    entries = (line.split() for line in (HERE / name).read_text().splitlines())
    return {Path(f).stem: (f, sha) for sha, f in entries if f.startswith('S04/')}


def checked(root, entry):
    name, sha = entry
    path = root / name
    with path.open('rb') as stream:
        if file_digest(stream, 'sha256').hexdigest() != sha:
            raise ValueError(f'Input mismatch: {name}')
    return path


def pulses(audio, t):
    marks = audio[t[:, None] + np.arange(-120, 121)]
    heights = abs(marks - marks.mean(axis=1, keepdims=True))
    centers = t + heights.argmax(axis=1) - 120
    shapes = audio[centers[:, None] + np.arange(-60, 61)]
    shapes -= shapes.mean(axis=1, keepdims=True)
    norms = np.linalg.norm(shapes, axis=1)
    peaks = heights.max(axis=1)
    if min(norms) == 0 or min(peaks) == 0:
        return None
    return shapes / norms[:, None], peaks


def preference(a, b):
    if abs(a - b) <= 1e-9:
        return '-'
    return 'A' if a > b else 'B'


def correlation(shapes):
    # Zero lag for two 121-sample signals is index 120. Shift by up to 15 samples.
    return np.array([max(abs(np.correlate(s, shapes[-1], 'full')[105:136]))
                     for s in shapes[:-1]])


def classify(t, past, present, earlier):
    """No target track, future mark or eventual track length enters."""
    shapes, peaks = present
    cues = np.column_stack((-abs(np.log(peaks[:-1] / peaks[-1])),
                            correlation(shapes), correlation(earlier[0])))
    scores = []
    for row in past[:2]:
        i, j = np.flatnonzero(np.array(past) == row)
        rhythm = -abs(np.log((t[-1] - t[j]) / (t[j] - t[i])))
        scores.append([rhythm, *cues[[i, j]].mean(axis=0)])
    rhythm, level, shape, before = [preference(*pair) for pair in zip(*scores)]
    margins = np.subtract(*scores)[:2]  # rhythm and level, A minus B

    def decide(vote):
        if '-' in (level, rhythm):
            return '-'
        return level if level == rhythm else vote

    return level + rhythm + shape + decide(shape) + decide(before), margins


def replay(root, counts):
    audio = manifest('may-audio.sha256')
    books = manifest('inputs.sha256')
    assert books.keys() == audio.keys() and len(books) == 27
    for clip, entry in books.items():
        sheet = xlrd.open_workbook(str(checked(root, entry))).sheet_by_index(0)
        counts['rows'] += sheet.nrows - 1
        marks = sorted((round(x * 60000), i + 1)
                       for i in range(1, sheet.nrows)
                       for x in sheet.row_values(i)[4:] if x != '')
        counts['marks'] += len(marks)
        path = checked(root, audio[clip])
        raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(path),
                                       '-f', 's16le', '-'])
        signal = np.frombuffer(raw, '<i2').astype(float)
        used = set()
        for k in range(4, len(marks)):
            counts['windows'] += 1
            past = [row for _, row in marks[k-4:k]]
            if len(set(past[:2])) != 2 or set(past[:2]) != set(past[2:]):
                counts['history'] += 1
                continue
            t = np.array([x for x, _ in marks[k-4:k+1]])
            if max(t[3] - t[0], t[4] - t[3]) > 600 * MS:
                counts['span'] += 1
                continue
            if min(np.diff(t)) <= 6 * MS:
                counts['close'] += 1
                continue
            if t[0] < 33 * MS or t[-1] + 3 * MS >= len(signal):
                counts['edge'] += 1
                continue
            current = pulses(signal, t)
            previous = pulses(signal, t - 30 * MS)
            if current is None or previous is None:
                counts['energy'] += 1
                continue
            if used.intersection(past):
                counts['reuse'] += 1
                continue
            used.update(past)
            answers, margins = classify(t, past, current, previous)
            noise = signal[t[:, None] + np.arange(-1200, -300)].std(axis=1)
            clip_flag = abs(signal[t[:, None] + np.arange(-180, 181)]).max() >= .999 * 32768
            weak = np.any(current[1] < 5 * noise)
            key = dict(zip(past[:2], 'AB'))
            ref = key.get(marks[k][1], 'X')
            counts['kept'] += 1
            quality = ('C' if clip_flag else '') + ('W' if weak else '') or '.'
            # Retrospective sensitivity checks. No feedback to the classifier.
            isolated = all(abs(x - 30 * MS - y) > 6 * MS for x in t for y, _ in marks)
            clear = k + 1 == len(marks) or marks[k+1][0] - t[4] > 6 * MS
            lag2 = t[3] - t[2] if past[2] == past[0] else t[2] - t[3]
            varied = abs(lag2 - (t[1] - t[0])) > 8 * MS
            alt = 'A' if past[3] == past[1] else 'B'
            check = Check(margins, isolated, clear, varied, alt)
            yield Event(clip, k, t, past, ref, answers, quality, check)


def report(events, details):
    flagged = set()
    for (i, a), (j, b) in combinations(enumerate(events), 2):
        if a.clip != b.clip and a.clip[:5] == b.clip[:5]:
            if max(abs(np.diff(a.t) - np.diff(b.t))) <= 2 * MS:
                flagged.update((i, j))
    print('cross-file flags', len(flagged))
    print('clip, target rank (1-based), sample (0-based), rows, ref, choices, flags')
    for clip, k, t, past, ref, pred, quality, _ in events:
        if details or pred[3] != ref:
            print(clip, k + 1, t[-1], *past, ref, pred, quality)

    def show(label, subset):
        hits = Counter()
        for _, _, _, _, ref, pred, _, _ in subset:
            hits.update(name for name, choice in zip(NAMES, pred) if choice == ref)
        print(label, len(subset), *(hits[name] for name in NAMES))

    def conflict(e):
        return e.pred[0] != e.pred[1] and '-' not in e.pred[:2]

    print('group N correct:', *NAMES)
    show('all', events)
    show('disagree', [e for e in events if conflict(e)])
    show('clean', [e for e in events if e.quality == '.'])
    show('unique', [e for i, e in enumerate(events) if i not in flagged])
    print('targets', dict(Counter(e.ref for e in events)), 'abstentions',
          [sum(e.pred[i] == '-' for e in events) for i in range(len(NAMES))])
    print('quality flags', dict(Counter(e.quality for e in events)))
    for size in (5, 6, None):
        for group in sorted({e.clip[:size] for e in events}):
            show(group, [e for e in events if e.clip[:size] == group])
            if size:
                show('without_' + group, [e for e in events if e.clip[:size] != group])

    print('post hoc')
    used = {(e.clip, j) for e in events for j in range(e.k-4, e.k+1)}
    print('distinct marks', len(used))
    show('within two rows', [e for e in events if e.ref != 'X'])
    first = {}
    for event in events:
        first.setdefault(event.clip, event)
    show('first per file', list(first.values()))
    show('isolated control', [e for e in events if e.check.isolated])
    show('isolated target', [e for e in events if e.check.clear])
    show('variable lag', [e for e in events if e.check.varied])
    print('level comparison (+win, -loss), and disagreements (N, arbitration, level)')
    for size in (0, 5, None):
        for group in sorted({e.clip[:size] for e in events}):
            rows = [e for e in events if e.clip[:size] == group]
            diffs = [(e.pred[3] == e.ref) - (e.pred[0] == e.ref) for e in rows]
            disagreements = [e for e in rows if conflict(e)]
            print(group or 'all', diffs.count(1), diffs.count(-1), len(disagreements),
                  *(sum(e.pred[i] == e.ref for e in disagreements) for i in (3, 0)))

    for name, rows in [('all', events), ('conflicts', [e for e in events if conflict(e)]),
                       ('isolated conflicts', [e for e in events if e.check.isolated and conflict(e)])]:
        print(name, len(rows), 'alternate, earlier, shape, sum',
              sum(e.check.alt == e.ref for e in rows), sum(e.pred[4] == e.ref for e in rows),
              sum(e.pred[2] == e.ref for e in rows), sum(preference(sum(e.check.margins), 0) == e.ref for e in rows))

    # Sweep level weight from 0 to 1. A tie cannot increase the hit count.
    rhythm, level = np.array([e.check.margins for e in events]).T
    sign = np.array([{'A': 1, 'B': -1, 'X': 0}[e.ref] for e in events])
    cuts = [0.] + sorted(a / (a-b) for a, b in zip(rhythm, level) if a*b < 0) + [1.]
    weights = [0., 1.] + [(a+b)/2 for a, b in zip(cuts, cuts[1:])]
    print('best level + rhythm with hindsight',
          max(sum(sign * (w*level + (1-w)*rhythm) > 0) for w in weights))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('--details', action='store_true')
    args = parser.parse_args()
    counter = Counter()
    records = list(replay(args.root, counter))
    print('selection', dict(counter))
    report(records, args.details)
