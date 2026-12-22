"""Check proposed cross-year links against workbook identities."""
import hashlib
import re
import sys
from collections import Counter, defaultdict
from datetime import date, timedelta
from itertools import permutations
from math import fsum, isfinite
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import numpy as np

S82R = "eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29"


def grid(x):
    return round(float(x) * 10000)


def number(x):
    try:
        return float(x)
    except ValueError:
        return float("nan")


def worksheet(path):
    # Cached values only. The pinned workbook uses Excel's 1900 date system.
    with ZipFile(path) as book:
        strings = [''.join(s.itertext()) for s in ET.fromstring(book.read('xl/sharedStrings.xml'))]
        rows = ET.fromstring(book.read('xl/worksheets/sheet1.xml')).find('{*}sheetData')

    def cells(row):
        for cell in row:
            value = cell.findtext('{*}v', '')
            if value:
                col = cell.get('r').rstrip('0123456789')
                yield col, strings[int(value)] if cell.get('t') == 's' else value

    header = dict(cells(rows[0]))
    for row in rows[1:]:
        r = defaultdict(str, {header[k]: v for k, v in cells(row) if k in header})
        if r['codaNUM2018']:
            yield r


# Fixed study design. Each line links an earlier ID and date to a later ID and date.
# The first four pairs calibrate the rule. The other seven test it.
ROSTER = """
5719 2009-02-05 5719 2014-04-16
5560 2005-02-17 5560 2015-03-31
5125 2010-02-03 6052 2014-04-29
5126 2010-01-26 5586 2015-03-02
5151 2009-02-16 5151 2015-03-26
5979 2008-05-04 5979 2015-04-10
5981 2009-01-31 5981 2016-05-13
5987 2010-02-06 5987 2014-04-24
5563 2010-02-02 6070 2015-03-19
5562 2008-02-13 5726 2015-04-01
5973 2010-02-26 5759 2015-04-07
"""
PAIRS = [row.split() for row in ROSTER.strip().splitlines()]


def select(book):
    if hashlib.sha256(book.read_bytes()).hexdigest() != S82R:
        raise ValueError('Expected S82R Results.xlsx')
    data = list(worksheet(book))
    times, tags, credits = Counter(), defaultdict(set), defaultdict(set)
    for r in data:
        r['day'] = (date(1899, 12, 30) + timedelta(days=int(r['Date']))).isoformat()
        r['g'] = tuple(number(r[f'ICI{i}']) for i in range(1, 5))
        credits[r['REC']].add(r['IDN'])
        if r['Tag']:
            if isfinite(number(r['TsTo'])):
                times[r['day'], r['Tag'], grid(r['TsTo'])] += 1
            if int(r['nClicks']) >= 5 and all(x > 0 for x in r['g']):
                tags[r['day'], tuple(map(grid, r['g']))].add(r['Tag'])

    # Rebuild the six-caller cohort solely to preserve the original shared
    # shuffle stream. It supplies no additional observations to the fit.
    common = {a for a, d, b, e in PAIRS if a == b}
    ids = {x for a, d, b, e in PAIRS for x in (a, b)}
    assert len(ids) == sum(1 + (a != b) for a, d, b, e in PAIRS)
    union, pool = {}, defaultdict(list)
    conflict, incomplete = Counter(), Counter()
    for r in data:
        day, tag, code, rec = r['day'], r['Tag'], r['IDN'], r['REC']
        if code not in ids or r['nClicks'] != '5' or not all(x > 0 for x in r['g']):
            continue
        if '2005' <= day[:4] <= '2010':
            if 'NOISE' in r['ELKI2name'].upper():
                continue
        elif '2014' <= day[:4] <= '2016' and r['Focal'] == '1':
            assert r['Whale'] == '1' and tag
            if (times[day, tag, grid(r['TsTo'])] > 1 or
                    len(tags[day, tuple(map(grid, r['g']))]) > 1):
                conflict[code, day] += 1
                continue
        else:
            continue
        assert abs(fsum(r['g']) - float(r['Duration'])) <= 1e-7
        if code in common:
            union[r['codaNUM2018']] = r['g']
        if tag and not re.fullmatch(re.escape(tag) + r'[0-9]{3}_[0-9]+', rec):
            incomplete[code, day] += 1
            continue
        pool[code, day].append(r)

    blocks, dates, recordings, selected, removed = [], set(), set(), set(), Counter()
    for a, d, b, e in PAIRS:
        for code, day in ((a, d), (b, e)):
            group = defaultdict(list)
            for r in pool[code, day]:
                group[r['REC']].append(r)
            options = []
            for rec, rows in group.items():
                other = credits[rec] - {'', '0', code}
                if len(rows) >= 5 and not (ids & other):
                    options.append((len(other) if day == d else 0, -len(rows), rec))
            rec = min(options)[2]
            assert day not in dates and rec not in recordings
            dates.add(day)
            recordings.add(rec)
            removed['conflict'] += conflict[code, day]
            removed['abbreviated'] += incomplete[code, day]
            removed['other recording'] += len(pool[code, day]) - len(group[rec])
            block = [r['codaNUM2018'] for r in group[rec]]
            assert selected.isdisjoint(block)
            selected.update(block)
            blocks.append(block)
            union.update((r['codaNUM2018'], r['g']) for r in group[rec])
    assert len(union) == 993 and len(selected) == 255 and len(dates) == 22
    print('Excluded', dict(removed), 'selected', len(selected))
    order = sorted(union, key=int)
    index = {key: i for i, key in enumerate(order)}
    return np.array([union[k] for k in order]), [[index[k] for k in block] for block in blocks]


def evaluate(gaps, blocks, normalized=False):
    span = gaps.sum(axis=1)
    positions = np.cumsum(gaps, axis=1)[:, :3] / span[:, None]
    features = positions if normalized else np.column_stack((np.log(span), positions))
    train = features[np.concatenate(blocks[:8:2])]
    assert len(train) == 47
    z = (features - train.mean(axis=0)) / train.std(axis=0)
    h = len(train)**(-1/8)

    def kernel(a, b):
        dist = np.sum((a[:, None, :] - b[None, :, :])**2, axis=2)
        return np.exp(-dist/(2*h*h)).mean()

    scores = []
    for x, y in zip(blocks[::2], blocks[1::2]):
        a, b = z[x], z[y]
        scores.append(float(kernel(a, b) / np.sqrt(kernel(a, a)*kernel(b, b))))
    cutoff = max(scores[2:4])
    return scores, [s > cutoff for s in scores]


def accuracy(accepted, omit=None):
    truth = [a == b for a, d, b, e in PAIRS]
    rates = [np.mean([accepted[i] == label for i in range(4, 11)
                      if i != omit and truth[i] == label]) for label in (True, False)]
    return float(np.mean(rates))


def main(book):
    gaps, blocks = select(book)
    scores, accepted = evaluate(gaps, blocks)
    print('Cutoff', max(scores[2:4]))
    for i, (s, decision) in enumerate(zip(scores, accepted)):
        print(PAIRS[i][3], len(blocks[2*i]), len(blocks[2*i+1]), s, decision)
    baseline = accuracy(accepted)
    print('Balanced accuracy, omit each pair', baseline, [accuracy(accepted, i) for i in range(4, 11)])
    print('Without duration', accuracy(evaluate(gaps, blocks, True)[1]))
    rng = np.random.Generator(np.random.PCG64(81204))
    orders = np.array(list(permutations(range(4))))
    results = []
    for _ in range(999):
        indices = rng.integers(0, 24, size=len(gaps), dtype=np.int64)
        shuffled = np.take_along_axis(gaps, orders[indices], axis=1)
        results.append(accuracy(evaluate(shuffled, blocks)[1]))
    print('Shuffled mean, at least as high', np.mean(results), sum(v >= baseline for v in results))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
