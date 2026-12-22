"""Recover two unlabeled five-click prefixes on a single May recording."""
import argparse
import subprocess
from collections import Counter
from hashlib import file_digest
from itertools import combinations
from pathlib import Path

import numpy as np
import xlrd

HERE = Path(__file__).resolve().parent
MS = 60  # 60 kHz
SHAPE, LEVEL = 0, 1
PARTS = np.array([(0, *q) for q in combinations(range(1, 10), 4)])
MASK = np.zeros((len(PARTS), 10), dtype=bool)
MASK[np.arange(len(PARTS))[:, None], PARTS] = True
REST = np.where(~MASK)[1].reshape(-1, 5)
LEFT, RIGHT = np.triu_indices(10, 1)
WITHIN = (MASK[:, LEFT] == MASK[:, RIGHT])
assert WITHIN.shape == (126, 45) and (WITHIN.sum(axis=1) == 20).all()
# Zero-based sample picks from #558, kept apart from the sheet benchmark.
CANDIDATE = [1472851, 1484376, 1489097, 1501179, 1503297,
             1512466, 1516074, 1520107, 1526858, 1536154]


def manifest(file):
    rows = [line.split() for line in (HERE / file).read_text().splitlines()]
    return {Path(name).stem: (key, name) for key, name in rows if name.startswith('S04/')}


def checked(root, entry):
    digest, name = entry
    path = root / name
    with path.open('rb') as stream:
        if file_digest(stream, 'sha256').hexdigest() != digest:
            raise ValueError(f'Unexpected bytes for {name}')
    return path


def worksheets(root):
    rows, all_marks, total = {}, {}, 0
    for name, entry in manifest('inputs.sha256').items():
        sheet = xlrd.open_workbook(str(checked(root, entry))).sheet_by_index(0)
        total += sheet.nrows-1
        rows[name], all_marks[name] = {}, []
        for i in range(1, sheet.nrows):
            raw = [v for v in sheet.row_values(i)[4:] if v != '']
            all_marks[name].extend(round(t*60000) for t in raw)
            if len(raw) >= 5:
                times = np.rint(np.array(raw[:5])*60000).astype(int)
                if np.any(np.diff(times) <= 0):
                    raise ValueError(f'Unordered marks in {name} row {i+1}')
                rows[name][i+1] = (times, len(raw))
    print('worksheets, rows, rows with >=5', len(rows), total, sum(map(len, rows.values())))
    return rows, all_marks


def duplicates(rows):
    """Withhold both rows if opening gaps match across files on that day."""
    repeated = set()
    for a, b in combinations(rows, 2):
        if a[:5] != b[:5]:
            continue
        ia, ib = list(rows[a]), list(rows[b])
        if not ia or not ib:
            continue
        da = np.diff([rows[a][i][0] for i in ia], axis=1)
        db = np.diff([rows[b][i][0] for i in ib], axis=1)
        u, v = np.where(abs(da[:, None]-db).max(axis=2) <= 2*MS)
        repeated.update((a, ia[i]) for i in u)
        repeated.update((b, ib[j]) for j in v)
    return repeated


def snippets(audio, marks):
    windows = audio[marks[:, None] + np.arange(-120, 121)]
    deviation = abs(windows - windows.mean(axis=1, keepdims=True))
    centers = marks + deviation.argmax(axis=1) - 120
    shape = audio[centers[:, None] + np.arange(-60, 61)]
    shape -= shape.mean(axis=1, keepdims=True)
    norm = np.linalg.norm(shape, axis=1)
    peaks = deviation.max(axis=1)
    if min(norm) == 0 or min(peaks) == 0 or len(set(centers)) != 10:
        return None
    return shape / norm[:, None], peaks


def extract(audio, marks):
    if marks[0] < 1200 or marks[-1]+33*MS >= len(audio):
        return 'edge'
    original = snippets(audio, marks)
    displaced = snippets(audio, marks+30*MS)
    if original is None or displaced is None:
        return 'snippets'
    shape, peaks = original
    clipped = abs(audio[marks[:, None] + np.arange(-180, 181)]).max() >= .999*32768
    noise = audio[marks[:, None] + np.arange(-1200, -300)].std(axis=1)
    weak = np.any(peaks < 5*noise)
    quality = ('C' if clipped else '') + ('W' if weak else '')
    return shape, peaks, displaced[0], quality or '-'


def similarities(shape):
    """Only ten unit-length snippets enter, with no timestamps, gains or labels."""
    mid = shape.shape[1] - 1
    return np.array([abs(np.correlate(shape[i], shape[j], 'full')[mid-15:mid+16]).max()
                     for i, j in zip(LEFT, RIGHT)])


def scores(marks, shape, peaks, shifted):
    similarity = similarities(shape)
    level_delta = abs(np.log(peaks[LEFT])-np.log(peaks[RIGHT]))
    irregularity = sum(np.log(np.diff(marks[g], axis=1)).var(axis=1)
                       for g in (PARTS, REST))
    scores = np.column_stack([WITHIN @ similarity, -(WITHIN @ level_delta),
                              -irregularity, WITHIN @ similarities(shifted)])
    return scores, similarity


def rank(scores, index):
    # Worst rank among ties. Exact means first with no tied partition.
    return (scores >= scores[index]-1e-9).sum(axis=0)


def label(index):
    return ''.join('A' if x else 'B' for x in MASK[index])


def target(first):
    group = np.array([i in first for i in range(10)])
    if not group[0]:
        group = ~group
    return np.flatnonzero((MASK == group).all(axis=1)).item()


def templates(rows, name):
    return np.log([np.diff(ts) for file, sheet in rows.items()
                   if file[:5] != name[:5] for ts, _ in sheet.values()])


def more_scores(marks, shapes, bank):
    signs = np.sign(shapes)
    signs = signs / np.linalg.norm(signs, axis=1, keepdims=True)
    timing = np.zeros(126)
    for slots in (PARTS, REST):
        gaps = np.log(np.diff(marks[slots], axis=1))
        timing -= ((gaps[:, None, :]-bank)**2).sum(axis=2).min(axis=1)
    return np.column_stack((WITHIN @ similarities(signs), timing))


def echo_width(marks, ref):
    # A constant delay with independent +/- 2 ms errors per arrival
    # allows a total range of 8 ms across the five lag differences.
    return np.ptp(marks[REST[ref]]-marks[PARTS[ref]]) / MS


def controls(audio, marks, all_marks, ref):
    result = []
    for offset in (-60, -30, 30, 60):
        where = marks + offset*MS
        if (where[0] < 180 or where[-1]+180 >= len(audio)
                or np.min(abs(where[:, None]-all_marks)) < 10*MS):
            result.append(0)  # zero means the displaced set was excluded
            continue
        item = snippets(audio, where)
        result.append(0 if item is None else rank(WITHIN @ similarities(item[0]), ref))
    return result


def challenges(ref, table, marks, peaks, all_marks, audio):
    a, b = peaks[PARTS[ref]], peaks[REST[ref]]
    overlap = max(min(a), min(b)) <= min(max(a), max(b))
    tied = ((table >= table.max(axis=0)-1e-9).sum(axis=0) > 1)
    agree = (not tied[SHAPE] and not tied[LEVEL]
             and table[:, SHAPE].argmax() == table[:, LEVEL].argmax())
    shifted = controls(audio, marks, all_marks, ref)
    return overlap, agree, echo_width(marks, ref), shifted


def sensitivity(records, extras):
    print('post hoc: columns shape level rhythm shifted signs templates')
    hits = np.array([r[-1] == 1 for r in records])
    files = np.array([r[0] for r in records])
    quality = np.array([r[1] for r in records])
    clean = quality == '-'
    overlap, agree, widths, shifted = map(np.array, zip(*extras))
    print('quality counts', dict(Counter(map(str, quality))))
    print('echo-compatible, smallest span in ms', sum(widths <= 8), widths.min())
    for kind, keep in [('unclipped', np.char.find(quality, 'C') < 0),
                       ('clean with level overlap', clean & overlap),
                       ('shape-level agree', agree), ('disagree', ~agree)]:
        print(kind, keep.sum(), *hits[keep].sum(axis=0))
    print('within-pair distant shifts: retained, original hits, displaced hits')
    for offset, ranks in zip((-60, -30, 30, 60), shifted.T):
        for tag, keep in [('eligible', ranks > 0), ('clean', clean & (ranks > 0))]:
            print(offset, tag, keep.sum(), hits[keep, SHAPE].sum(), sum(ranks[keep] == 1))
    for n, title in [(5, 'date'), (6, 'recorder'), (None, 'file')]:
        codes = np.array([file[:n] for file in files])
        rate = []
        unique, first = np.unique(codes, return_index=True)
        for code in unique:
            here = codes == code
            rate.append(hits[here].mean(axis=0))
            if n:
                print('drop', code, sum(~here), *hits[~here].sum(axis=0))
        print('equal', title, *np.mean(rate, axis=0).round(5))
        if not n:
            print('first per file', len(first), *hits[first].sum(axis=0))


def apply_to_candidate(audio, bank):
    marks = np.array(CANDIDATE)
    shape, peaks, shifted, quality = extract(audio, marks)
    table, similarity = scores(marks, shape, peaks, shifted)
    table = np.column_stack((table, more_scores(marks, shape, bank)))
    a, b = target([0, 2, 4, 5, 7]), target([0, 2, 3, 5, 7])
    print('candidate quality', quality, 'columns shape level rhythm shifted signs templates')
    for i in dict.fromkeys([a, b, *table.argmax(axis=0)]):
        print('partition', label(i), 'scores', *table[i].round(6), 'ranks', *rank(table, i),
              'delay span in ms', round(echo_width(marks, i), 3))
    delta = (WITHIN[a].astype(int)-WITHIN[b].astype(int))*similarity
    for i in np.flatnonzero(MASK[a] == MASK[b]):
        print('shape difference without', marks[i],
              round(delta[(LEFT != i) & (RIGHT != i)].sum(), 6))


def collect(root):
    rows, all_marks = worksheets(root)
    repeated = duplicates(rows)
    print('cross-file flags among all qualifying rows', len(repeated))
    audio_files = manifest('may-audio.sha256')
    retained, extras = [], []
    counts = Counter()
    print('file rows quality exact-fives reference shape-choice ranks(shape level rhythm shifted signs templates)')
    for name, prefixes in rows.items():
        overlaps = []
        for i, j in combinations(prefixes, 2):
            x, y = prefixes[i][0], prefixes[j][0]
            if max(x[0], y[0]) < min(x[-1], y[-1]):
                overlaps.append((min(x[0], y[0]), i, j))
        if not overlaps:
            continue
        path = checked(root, audio_files[name])
        raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(path), '-f', 's16le', '-'])
        audio = np.frombuffer(raw, '<i2').astype(float)
        bank = templates(rows, name)
        used = set()
        for _, i, j in sorted(overlaps):
            counts['candidate'] += 1
            if any((name, row) in repeated for row in (i, j)):
                counts['other-file'] += 1
                continue
            marks = np.sort(np.concatenate([prefixes[k][0] for k in (i, j)]))
            if min(np.diff(marks)) < 6*MS:
                counts['close'] += 1
                continue
            pair = extract(audio, marks)
            if isinstance(pair, str):
                counts[pair] += 1
                continue
            if used.intersection([i, j]):
                counts['reuse'] += 1
                continue
            used.update([i, j])
            shape, peaks, shifted, quality = pair
            table, _ = scores(marks, shape, peaks, shifted)
            table = np.column_stack((table, more_scores(marks, shape, bank)))
            ref = target(np.flatnonzero(np.isin(marks, prefixes[i][0])))
            extras.append(challenges(ref, table, marks, peaks, all_marks[name], audio))
            if extras[-1][2] <= 8:
                print('constant delay compatible', name, i, j, 'lags in ms',
                      *((marks[REST[ref]]-marks[PARTS[ref]]) / MS).round(3))
            ranks = rank(table, ref)
            both_five = all(prefixes[k][1] == 5 for k in (i, j))
            print(name, i, j, quality, int(both_five), label(ref),
                  label(table[:, SHAPE].argmax()), *ranks)
            retained.append((name, quality, both_five, ranks))
            counts['retained'] += 1
        if name == 'sw140b_Coda_27':
            apply_to_candidate(audio, bank)
    print('screen', dict(counts))
    sensitivity(retained, extras)
    return retained


def summary(records):
    def show(label, subset):
        if not subset:
            print(label, 0)
            return
        r = np.array([row[-1] for row in subset])
        print(label, len(r), 'hits', *(r == 1).sum(axis=0),
              'median rank', *np.median(r, axis=0))

    for title, keep in [('all', lambda r: True), ('clean', lambda r: r[1] == '-'),
                        ('fives', lambda r: r[2])]:
        selected = [r for r in records if keep(r)]
        show(title, selected)
        for day in ['sw140', 'sw143']:
            show(title+' '+day, [r for r in selected if r[0].startswith(day)])
    for name in sorted({r[0] for r in records}):
        show(name, [r for r in records if r[0] == name])
        show('without '+name, [r for r in records if r[0] != name])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    summary(collect(parser.parse_args().root))
