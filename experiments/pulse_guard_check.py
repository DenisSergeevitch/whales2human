"""Independent XML reader and augmented least-squares check on the S120 workbook."""
from collections import Counter, defaultdict
from decimal import Decimal as D
from hashlib import sha256
from math import log
from pathlib import Path
import sys
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import numpy as np


def recordings(path):
    if sha256(path.read_bytes()).hexdigest() != '8e54f3e28d422e004c0f9be8ede57bc4be7744584ef63f45cf6561229749927e':
        raise ValueError('Unexpected S120 workbook')
    xml = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
    groups, sheets = defaultdict(list), defaultdict(set)
    with ZipFile(path) as book:
        labels = [''.join(s.itertext()).strip() for s in ET.fromstring(book.read('xl/sharedStrings.xml'))]
        for sheet in range(1, 8):
            with book.open(f'xl/worksheets/sheet{sheet}.xml') as stream:
                for _, row in ET.iterparse(stream):
                    if row.tag != xml + 'row' or row.get('r') == '1':
                        continue
                    i = int(row.get('r'))
                    cells = {}
                    for cell in row:
                        col = cell.get('r', ' ')[0]
                        val = cell.findtext(xml + 'v')
                        if col in 'CDEFGH' and val:
                            cells[col] = labels[int(val)] if cell.get('t') == 's' else val.strip()
                    row.clear()
                    if not cells.get('C') or not cells.get('D'):
                        continue
                    key = int(D(cells['C'])), cells['D']
                    sheets[key].add(sheet)
                    if cells.get('E'):
                        values = tuple(D(cells[k]) if cells.get(k) not in (None, '', 'NA', 'Inf')
                                       else D(0) for k in 'EFGH')
                        groups[sheet, key[0], key[1]].append((*values, i))
    for key in sorted(groups):
        if len(sheets[key[1:]]) == 1:
            yield key, sorted(groups[key])


def discrepancy(mark):
    return float(abs(mark[2] - mark[3])) if min(mark[2:4]) > 0 else np.nan


def samples(path):
    for key, seq in recordings(path):
        mult = Counter(r[0] for r in seq)
        for pos, (a, b, c) in enumerate(zip(seq, seq[1:], seq[2:])):
            if any(m[1] <= 0 or mult[m[0]] != 1 for m in (a, b, c)):
                continue
            first, second = b[0] - a[0], c[0] - b[0]
            if not 0 < min(first, second) <= max(first, second) <= 2:
                continue
            if min(b[2:4]) <= 0:
                continue
            delta = abs(b[1] - a[1])
            jump = int(abs(c[1] - b[1]) > D('.10'))
            yield (key, b[4], pos, jump, int(delta > D('.10')), float(b[1]), float(delta),
                   log(first), discrepancy(b), discrepancy(a))


def weights(dates):
    count = Counter(dates)
    return np.array([1 / len(count) / count[d] for d in dates])


def verify(path):
    rows = list(samples(path))
    a = np.array([r[1:] for r in rows])
    dates = np.array([r[0][1] for r in rows])
    keys = [r[0] for r in rows]
    days = np.unique(dates)
    held = dates >= days[len(days) * 2 // 3]
    old = np.isfinite(a[:, -1])
    print('triples, days, first test day', len(rows), len(days), min(dates[held]))

    def score(common, previous=False):
        train = ~held & common
        test = held & common
        w, v = weights(dates[train]), weights(dates[test])
        y = a[:, 2]
        x = np.column_stack([np.ones(len(a)), a[:, 3:7], a[:, -1 if previous else -2]])

        def fit(design):
            u = design[train]
            scale = np.sqrt(np.average((u - np.average(u, weights=w, axis=0))**2,
                                       weights=w, axis=0))
            scale[0] = 0
            mat = np.vstack([np.sqrt(w[:, None]) * u, np.diag(.1 * scale)])
            rhs = np.r_[np.sqrt(w) * y[train], np.zeros(len(scale))]
            coef = np.linalg.lstsq(mat, rhs, rcond=None)[0]
            return design[test] @ coef, coef[-1], coef[-1] * scale[-1]

        base, _, _ = fit(x[:, :-1])
        full, slope, scaled = fit(x)
        pred = np.clip(np.column_stack([np.full(len(full), w @ y[train]),
                                        a[test, 3], base, full]), 0, 1)
        loss = (pred - y[test, None])**2
        gain = loss[:, 2] - loss[:, 3]
        print('train/test/positive, Brier constant repeat base full, gain, standardized slope',
              sum(train), sum(test), int(sum(y[test])), *(v @ loss), v @ gain, scaled)
        if not common.all():
            return
        d = dates[test]
        gains = np.array([gain[d == event].mean() for event in np.unique(d)])
        deletion = (gains.sum() - gains) / (len(gains) - 1)
        subset = a[test, 1] % 3 == 0
        print('pooled', *loss.mean(axis=0), 'deletions', min(deletion), max(deletion))
        print('nonoverlap', sum(subset), *(weights(d[subset]) @ loss[subset]))
        groups = defaultdict(list)
        for k, j in enumerate(np.flatnonzero(test)):
            groups[keys[j]].append(k)
            if '--cases' in sys.argv:
                print('case', keys[j][0], int(a[j, 0]), int(y[j]), *pred[k])
        sizes = [len(groups[k]) for k in sorted(groups)]
        draws = np.random.default_rng(120).integers(sizes, size=(1999, len(sizes)))
        null = np.zeros(len(draws))
        cue = x[test, -1]
        for key, offsets in zip(sorted(groups), draws.T):
            idx = groups[key]
            block = cue[idx]
            for start in range(0, len(draws), 128):
                part = offsets[start:start+128]
                changed = block[(np.arange(len(idx)) - part[:, None]) % len(idx)]
                p = np.clip(full[idx] + slope * (changed - block), 0, 1)
                null[start:start+128] += ((loss[idx, 2] - (p - y[test][idx])**2) @ v[idx])
        print('rotation add-one numerator', 1 + sum(null >= v @ gain - 1e-12), 'of 2000')

    print('primary')
    score(np.ones(len(rows), bool))
    print('same rows, current then older')
    score(old)
    score(old, True)


if __name__ == '__main__':
    verify(Path(sys.argv[1]) / 'S120' / 'IPI_dataset.xlsx')
