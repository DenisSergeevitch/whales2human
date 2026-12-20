"""Independent selection and augmented least-squares check of split_switch.py.

Uses Decimal timestamps, searches backwards from each annotated wearer start,
and solves the ridge problem via an augmented design matrix. No imports from
the primary implementation. Run with the same pinned S01 CSV.
"""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from decimal import Decimal as D
from fractions import Fraction
from itertools import combinations
from pathlib import Path

import numpy as np


TAG_GROUPS = ["sw106a sw106b", "sw114b sw114a", "sw119a sw119b", "sw061b",
              "sw078a sw078b sw078c", "sw085a", "sw090b sw090a"]
GROUP = {tag: i for i, tags in enumerate(TAG_GROUPS) for tag in tags.split()}
PRIMARY = {tags.split()[0] for tags in TAG_GROUPS}


def opening(g):
    if len(g) < 4 or min(g[:4]) <= 0:
        return None
    a, b, c, d = g[:4]
    if D('.36') <= a+b+c+d <= D('.60') and 2*max(a,b,c,d) <= 3*min(a,b,c,d):
        return 'regular'
    if (D('.20') <= min(a,b) <= max(a,b) <= D('.32')
            and D('.10') <= min(c,d) <= max(c,d) <= D('.20') and 5*(a+b) >= 7*(c+d)):
        return 'split'
    return 'other'


def check_alignments(blocks):
    """Shift the returns, then combine frequency tables across mixed blocks."""
    totals = Counter({0: 1})
    expected = Fraction()
    observed = 0
    for (rec, role, start), block in sorted(blocks.items()):
        _, _, cues, returns = zip(*sorted(block))
        if len(set(cues)) < 2:
            continue
        n = len(block)
        expected += Fraction(sum(cues) * sum(returns), n)
        hits = [sum(a and b for a, b in zip(cues, returns[k:] + returns[:k]))
                for k in range(n)]
        observed += hits[0]
        frequency = Counter(hits)
        print(f'  {rec} role {role} bin {start}s observed {hits[0]}, '
              f'offsets by match count {dict(sorted(frequency.items()))}')
        combined = Counter()
        for count, ways in totals.items():
            for extra, shifts in frequency.items():
                combined[count + extra] += ways * shifts
        totals = combined
    mean = Fraction(sum(k * v for k, v in totals.items()), totals.total())
    if mean != expected:
        raise ValueError('Rotation mean disagrees with the marginal split counts')
    tail = sum(v for k, v in totals.items() if k >= observed)
    print(f'Post hoc: {observed} observed, {expected} expected, {tail}/{totals.total()} tied or higher')


def marks(row):
    return [row[4] + sum(row[8][:k]) for k in range(len(row[8]) + 1)]


def disputed(c, records):
    for other in records[c[1]]:
        if c == other or other[4] > c[5]+D('.002') or c[4] > other[5]+D('.002'):
            continue
        if c[3] == other[3] and max(c[4], other[4]) < min(c[5], other[5]):
            return True
        if min(abs(x-y) for x in marks(c)[:5] for y in marks(other)) <= D('.002'):
            return True
    return False


def check_order(pairs, records):
    """Rebuild each click from the onset plus the corresponding prefix sum."""
    screened = []
    for prior, a, b in pairs:
        conflict = disputed(a, records) or disputed(b, records)
        x, y = marks(a), marks(b)
        margins = [1000*(t-x[4]) for t in y[1:5]] + [1000*(y[2]-x[3])]
        print('order', prior[0], a[0], b[0], *margins, 'flagged' if conflict else 'kept')
        if not conflict:
            screened.append(margins)
    print('Screened', len(screened), 'earlier by >2 ms:',
          [sum(v < -2 for v in column) for column in zip(*screened)])


def add_motion(rows, calls, folder):
    from scipy.io import loadmat
    from statistics import median

    limits = [30625, 23360, 33440, 26800, 35570, 34230, 32455]
    hashes = Path(__file__).with_name('inputs.sha256').read_text().splitlines()
    result = []
    for day in sorted({r[0] for r in rows}):
        tag = TAG_GROUPS[day].split()[0]
        file = folder / f"sw{14 if day < 3 else 15}_{tag[2:]}prh10.mat"
        if f"{hashlib.sha256(file.read_bytes()).hexdigest()}  S06/{file.name}" not in hashes:
            raise ValueError(f'Wrong bytes for {file.name}')
        data = loadmat(file, variable_names=['fs', 'p', 'pitch'])
        if data['fs'].item() != 10:
            raise ValueError('Expected 10 Hz')
        p, pitch = (data[k].ravel()[:limits[day]*10] for k in ('p', 'pitch'))
        for row in (r for r in rows if r[0] == day):
            i = int(calls[row[2]][4] * 10) - 10
            end = calls[row[3]][6] * 10
            if i < 55 or end > min(len(p), len(pitch))-1:
                continue
            if not all(np.isfinite(v[i-54:i+1]).all() for v in (p, pitch)):
                continue
            z, angle = median(p[i-4:i+1]), median(pitch[i-4:i+1])
            changes = [(z-median(p[i-54:i-49]))/5, angle-median(pitch[i-54:i-49])]
            result.append((*row[:6], row[6]+[z, changes[0], angle, changes[1]]))
    return result


def verify(rows, label):
    # Separate augmented-matrix least squares, rather than the normal equations.
    base = np.asarray([r[6] for r in rows], dtype=float)
    extra = np.column_stack((base, [r[4] for r in rows]))
    y = np.asarray([r[5] for r in rows], dtype=float)
    date = np.asarray([r[0] for r in rows])
    predictions = []
    for data in (base,extra):
        result = np.zeros(len(rows))
        errors = []
        for day in sorted(set(date)):
            test = date==day
            mu, sd = data[~test].mean(0), data[~test].std(0)
            sd[sd==0] = 1
            design = np.column_stack((np.ones(len(data)),(data-mu)/sd))
            penalty = np.column_stack((np.zeros(data.shape[1]),np.eye(data.shape[1])))
            coef = np.linalg.lstsq(np.vstack((design[~test],penalty)),
                                   np.r_[y[~test],np.zeros(len(penalty))],rcond=None)[0]
            result[test] = np.clip(design[test]@coef,0,1)
            errors.append(np.mean((result[test]-y[test])**2))
        predictions.append(result)
        print(f'  Brier {np.mean(errors):.8f}')
    for r,p,q in zip(rows,*predictions):
        print(f'{label} {r[1]} {r[2]} {r[3]} {int(r[4])} {int(r[5])} {p:.8f} {q:.8f}')


def check(path, folder):
    if hashlib.sha256(path.read_bytes()).hexdigest() != '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2':
        raise ValueError('S01 bytes do not match SOURCES.md')
    records, by_tag = defaultdict(list), defaultdict(list)
    with path.open(newline='', encoding='utf-8-sig') as f:
        for number, row in enumerate(csv.DictReader(f), 2):
            tag = row['REC'][:6]
            if tag not in GROUP:
                continue
            gaps = tuple(D(row[f'ICI{k}']) for k in range(1, int(row['nClicks'])))
            start = D(row['TsTo'])
            # index, recording, tag, role, start, end, fifth, opening, gaps
            item = (number, row['REC'], tag, row['Whale'], start, start+sum(gaps),
                    start+sum(gaps[:4]), opening(gaps), gaps)
            records[row['REC']].append(item)
            by_tag[tag].append(item)
    bad, same_tag_duplicates = set(), set()

    def similar(a, b):
        return len(a[8]) == len(b[8]) and all(abs(x-y) <= D('.002') for x,y in zip(a[8], b[8]))

    for tag_rows in by_tag.values():
        for a,b in combinations(tag_rows,2):
            dt = abs(a[4]-b[4])
            if (a[1] == b[1] and dt <= D('.002')) or (a[3] != b[3] and dt <= 1 and similar(a,b)):
                bad.update((a[0],b[0]))
            if a[1] != b[1] and dt <= D('.002') and similar(a,b):
                same_tag_duplicates.update((a[0],b[0]))
    for tags in TAG_GROUPS:
        for t,u in combinations(tags.split(),2):
            for a in by_tag[t]:
                if a[3] != '1' or a[7] is None:
                    continue
                for b in by_tag[u]:
                    if b[3] == '1' and b[7] is not None and similar(a,b):
                        bad.update((a[0],b[0]))
    print(f'Flagged {len(bad)}; cross-REC same-tag duplicate rows {len(same_tag_duplicates)}')
    calls_by_row = {c[0]: c for group in records.values() for c in group}
    pairs = []
    blocks = defaultdict(list)
    for broaden in (False, True):
        rows = []
        timing = defaultdict(Counter)
        for rec, calls in records.items():
            if rec[:6] not in PRIMARY:
                continue
            order = lambda c: (c[4], c[0])
            for target in (c for c in calls if c[3] == '1'):
                previous = [c for c in calls if c[3] == '1' and order(c) < order(target)]
                if not previous:
                    continue
                prior = max(previous, key=order)
                if prior[7] is None or (not broaden and prior[7] != 'regular') or min(prior[8]) <= 0:
                    continue
                candidates = [c for c in calls if c[3] != '1' and c[7] is not None
                              and prior[5] < c[4] < target[4] and c[4]-prior[4] <= 16]
                if not candidates:
                    continue
                cue = min(candidates, key=order)
                lag = target[4]-cue[6]
                if {prior[0],cue[0],target[0]} & bad or lag > 8:
                    continue
                window = 'underway' if lag <= 0 else 'within margin' if lag <= D('.25') else 'forecast window'
                timing[window, cue[7]=='split'][target[7]] += 1
                if lag <= D('.25'):
                    if broaden and lag <= 0 and cue[7] == target[7] == 'split':
                        pairs.append((prior, cue, target))
                    if not broaden and cue[7] == target[7] == 'split':
                        print('early match', prior[0], cue[0], target[0], 'lag ms', lag*1000)
                    continue
                if target[7] is None:
                    continue
                feature = [prior[6]-prior[4], cue[4]-prior[4]]
                counts, fractions = [], []
                for role in ('1','other'):
                    recent = [c for c in calls if (c[3]=='1') == (role=='1') and 0 < cue[4]-c[4] <= 16]
                    observed = [c for c in recent if c[7] is not None and c[6] <= cue[4]]
                    counts.append(len(recent))
                    fractions.append(sum(c[7]=='split' for c in observed)/len(observed) if observed else 0)
                feature += counts+fractions+[cue[6]-cue[4]]
                if broaden:
                    feature += [prior[7]=='regular',prior[7]=='split']
                    bin_start = ((cue[6] - cue[4]) // D('.2')) * D('.2')
                    blocks[rec, cue[3], bin_start].append(
                        (cue[4], cue[0], cue[7] == 'split', target[7] == 'split'))
                rows.append((GROUP[cue[2]],prior[0],cue[0],target[0],cue[7]=='split',target[7]=='split',feature))
        print(f'\n{"Broadened" if broaden else "Primary"}: {len(rows)} cases; duplicate rows used '
              f'{len({r[i] for r in rows for i in (1,2,3)} & same_tag_duplicates)}')
        for (window, split), counts in sorted(timing.items()):
            print(window, 'split cue', split, counts['split'], 'of', counts.total()-counts[None],
                  'valid, invalid', counts[None])
        for exposed in (True, False):
            outcomes = [r[5] for r in rows if r[4] == exposed]
            print('all', exposed, sum(outcomes), len(outcomes))
        verify(rows, 'case')
        if folder:
            adjusted = add_motion(rows, calls_by_row, folder)
            print(f'Motion check, {len(adjusted)} of {len(rows)}')
            verify(adjusted, 'motion')
            retained = []
            for row in adjusted:
                cue = calls_by_row[row[2]]
                flagged = any(c[0] in bad and 0 < cue[4]-c[4] <= 16 for c in records[cue[1]])
                if not flagged and not any(disputed(calls_by_row[i], records) for i in row[1:4]):
                    retained.append(row)
            ids = {r[2] for r in retained}
            print(f'Screened motion check, {len(retained)} of {len(adjusted)}')
            verify([r for r in rows if r[2] in ids], 'screened')
            verify(retained, 'adjusted-screened')
    check_order(pairs, records)
    check_alignments(blocks)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dialogues', type=Path)
    parser.add_argument('--tags', type=Path, help='Also check the S06 motion adjustment')
    args = parser.parse_args()
    check(args.dialogues, args.tags)
