"""Rebuild H4 from two external inputs. Run with Python 3.11+."""
import csv
import hashlib
import math
import statistics
import sys
from collections import Counter, defaultdict
from datetime import date, timedelta
from fractions import Fraction
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
DATA = HERE / 'galapagos-ocean/extensions/dominica'


def checked(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f'Unexpected input version of {path.name}')
    return path


def table(path, digest):
    with checked(path, digest).open(newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def number(value):
    return float(value or 'nan')


def workbook(path):
    """Read stored allcodas values from the pinned release. No formula execution."""
    checked(path, 'eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29')
    with ZipFile(path) as z:
        def xml(name):
            return ElementTree.fromstring(z.read('xl/' + name))
        strings = [''.join(t.itertext()) for t in xml('sharedStrings.xml')]
        sheet = xml('worksheets/sheet1.xml').find('{*}sheetData')

    def cells(row):
        for c in row:
            v = c.findtext('{*}v', '')
            if v:
                yield c.get('r').rstrip('0123456789'), strings[int(v)] if c.get('t') == 's' else v

    columns = dict(cells(sheet[0]))
    for row in sheet[1:]:
        v = defaultdict(str, {columns[k]: x for k, x in cells(row) if k in columns})
        if not v['codaNUM2018'] or not v['Date']:
            continue
        day = (date(1899, 12, 30) + timedelta(days=int(float(v['Date'])))).isoformat()
        n = int(float(v['nClicks'] or 0))
        gaps = [number(v[f'ICI{i}']) for i in range(1, 41)]
        yield day, v, n, gaps


def ticks(values):
    t = [round(values[0] * 10**7)]
    for g in values[1:]:
        t.append(t[-1] + round(g * 10**7))
    return t


def grid(times, unit=10000):
    return [round(Fraction(t, unit)) for t in times]


def read_sources():
    """Retain stream breaks at rejected role-1 or focal rows."""
    book, dialogue = map(Path, sys.argv[1:])
    raw = table(dialogue, '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2')
    context = table(DATA / 'dialogue_context.csv',
                    '1d70d983f9cd032b005e14b637cd9e280707da534426f22650cd7ff64368e930')
    tags = {v['tag'] for v in context} | {'sw090c', 'sw061a', 'sw061c', 'sw115a'}
    marks, lookup = defaultdict(list), {}
    for j, (v, z) in enumerate(zip(raw, context, strict=True), 2):
        rec, role, on = v['REC'], int(v['Whale']), float(v['TsTo'])
        assert z['tag'] == rec[:6] and int(z['row']) == j
        g = [float(v[f'ICI{i}']) for i in range(1, int(v['nClicks']))]
        mark = dict(row=j, rec=rec, on=on, end=on+sum(g), g=g, role=role, ctx=z)
        marks[rec].append(mark)
        if role == 1:
            lookup[rec, round(on, 4)] = mark

    short = {round(m['on'] * 10000): m for m in lookup.values() if m['rec'].startswith('sw061b')}
    starts, views, candidates = Counter(), defaultdict(set), defaultdict(list)
    for day, v, n, gaps in workbook(book):
        tag = v['Tag']
        if tag not in tags:
            continue
        on = number(v['TsTo'])
        stamp = round(on * 10000) if on > 0 else None
        starts[day, tag, stamp] += 1
        first = gaps[:max(0, min(4, n-1))]
        fingerprint = tuple(round(g * 10000) for g in first) if first and min(first) > 0 and all(map(math.isfinite, first)) else ()
        views[day, fingerprint].add(tag)
        if v['Focal'] != '1' and v['Whale'] != '1':
            continue
        rec = v['REC']
        if rec == 'sw061b00' and v['Focal'] == '1':
            ref = short[stamp]
            assert fingerprint == tuple(round(g * 10000) for g in ref['g'][:4])
            rec = ref['rec']
        valid_id = all(s.strip().upper() not in ('', '-', '-1', 'NA', 'N/A', 'UNKNOWN', 'UNID', '9999')
                       and '*' not in s for s in (v['IDN'], v['Name']))
        origin = number(v['TagOnTime'])
        clock = False
        if 0 <= origin < 1 and on >= 0:
            s = (round(origin * 86400) + int(on)) % 86400
            clock = v['Tag on + TsTo'] == f'{s//3600:02}:{s//60%60:02}:{s%60:02}'
        valid = (v['Focal'] == v['Whale'] == '1' and valid_id and clock and rec.startswith(tag)
                 and ('_' not in rec or number(rec.split('_')[-1]) <= on)
                 and 2 <= n <= 41 and all(g > 0 for g in gaps[:n-1])
                 and not any(g > 0 for g in gaps[n-1:])
                 and round(math.fsum(gaps[:n-1]), 7) == round(number(v['Duration']), 7))
        candidates[day, tag].append((on, rec, valid, stamp, fingerprint, gaps[:n-1]))

    streams, bad = [], set()
    for (day, tag), rows in sorted(candidates.items()):
        last = None
        for on, rec, valid, stamp, fp, gaps in sorted(rows, key=lambda r: r[0]):
            if not valid or starts[day, tag, stamp] > 1 or len(views[day, fp]) > 1:
                last = None
                continue
            if rec != last:
                streams.append([])
            last = rec
            t = ticks([on] + gaps)
            streams[-1].append(dict(day=day, rec=rec, t=t, raw=gaps))
    # A collision anywhere in an accepted segment removes its recording.
    for seq in streams:
        all_times = [t for r in seq for t in r['t']]
        if any(len(set(grid(all_times, unit))) < len(all_times) for unit in (1000, 10000, 20000)):
            bad.add(seq[0]['rec'])
    streams = [seq for seq in streams if seq[0]['rec'] not in bad]
    assert (len(streams), sum(map(len, streams))) == (159, 1177)
    for sid, seq in enumerate(streams):
        for j, x in enumerate(seq):
            t = grid(x['t'])
            x.update(g=[b-a for a, b in zip(t, t[1:])], pos=j, stream=sid, clear=False)
            if j:
                x['pause'] = (t[0] - grid(seq[j-1]['t'])[-1]) / 1000
            m = lookup.get((x['rec'], round(x['t'][0] / 1e7, 4)))
            if m and len(m['g']) == len(x['raw']) and all(abs(g-h) <= .0001 for g, h in zip(m['g'], x['raw'])):
                x.update(row=m['row'], clear=m['ctx']['dual_credit'] == '0')
                m['focal'] = x
    assert sum('row' in x for seq in streams for x in seq) == 1134
    for seq in marks.values():
        seq.sort(key=lambda x: x['on'])
    return streams, marks


def exchanges(marks):
    """Find the latest completed other-role call between consecutive target starts."""
    from math import log
    for seq in marks.values():
        by_role = {1: [], 2: []}
        count = Counter(x['on'] for x in seq)
        for j, x in enumerate(seq):
            role = x['role']
            if role not in by_role:
                continue
            own, other = by_role[role], by_role[3-role]
            own.append(j)
            if len(own) < 3 or len(other) < 2:
                continue
            a0, a = [seq[k] for k in other[-2:]]
            u, v = [seq[k] for k in own[-3:-1]]
            if not (v['on'] < a['on'] and 0 < x['on'] - a['end'] <= 10):
                continue
            if u['end'] >= v['on'] or v['end'] >= x['on'] or a0['end'] >= a['on'] or v['end'] == a['on']:
                continue
            block = seq[min(own[-3], other[-2]):j+1]
            if any(z['role'] not in by_role or not z['g'] or min(z['g']) <= 0 or
                   z['ctx']['duration_flag'] != '0' or z['ctx']['dual_credit'] != '0'
                   or count[z['on']] != 1 for z in block):
                continue
            focal = [z.get('focal') for z in block if z['role'] == 1]
            if not all(focal) or any(p['stream'] != q['stream'] or p['pos'] + 1 != q['pos']
                                     for p, q in zip(focal, focal[1:])):
                continue
            prior = log(v['g'][0] / u['g'][0])
            partner = log(a['g'][0] / a0['g'][0])
            outcome = log(x['g'][0] / v['g'][0])
            yield focal[0]['day'], role, prior, partner, outcome, v, a0, a, x


def evaluate(rows):
    """Train separately on the complement of each date. Never tune on test data."""
    from math import log
    import numpy as np

    days, features, targets, simple = zip(*rows)
    d, x, y = map(np.asarray, (days, features, targets))
    for day in sorted(set(days)):
        test = d == day
        train = ~test
        counts = Counter(d[train])
        assert len(counts) >= 2
        w = np.array([1 / len(counts) / counts[k] for k in d[train]])
        mu = w @ x[train]
        sd = np.sqrt(w @ ((x[train] - mu)**2))
        z = np.clip((x - mu) / np.where(sd < 1e-10, 1, sd), -5, 5)
        z[:, sd < 1e-10] = 0
        z = np.column_stack((np.ones(len(z)), z))
        scores = []
        for a in [z[:, :-2], z]:
            X = a[train]
            penalty = np.full(X.shape[1], .05)
            penalty[0] = 0
            normal = (X.T * w) @ X + np.diag(penalty)
            coef = np.linalg.solve(normal, X.T @ (w * y[train]))
            scores.append(float(np.mean(abs(y[test] - a[test] @ coef))))
        yield day, int(sum(test)), *scores, float(np.mean(abs(y[test] - np.asarray(simple)[test])))


def sample(streams, marks, strict):
    from math import log
    rows = []
    for day, role, prior, partner, outcome, v, a0, a, x in exchanges(marks):
        activity = int(x['ctx']['last5_marks'])
        features = [log(v['g'][0]), prior, log(x['on'] - v['end']), activity,
                    log(x['on'] - a['end']), partner, log(a['on'] - a0['end'])]
        rows.append((day, features, outcome, 0))
    return evaluate(rows)


def summarize(name, rows):
    total = sum(x[1] for x in rows)
    busiest = max(rows, key=lambda x: x[1])
    values = [x[2]-x[3] for x in rows]
    avg = statistics.mean(values)
    pooled = sum(v*r[1] for v, r in zip(values, rows)) / total
    reduced = [v for v, r in zip(values, rows) if r != busiest]
    print(f'{name}   n={total}   dates={len(rows)}   equal-date={avg:.6f}   pooled={pooled:.6f}')
    print(f'  date range [{min(values):.6f}, {max(values):.6f}]'
          f'   without {busiest[0]} scores {statistics.mean(reduced):.6f}')
    for field, values in zip('base_error,partner_error,copy_error'.split(','), list(zip(*rows))[2:]):
        print(f'  {field} {statistics.mean(values):.6f}')


def main():
    if not __debug__:
        sys.exit('Run without optimization so all checks are enabled.')
    if len(sys.argv) not in (1, 3):
        sys.exit('Supply both Results.xlsx and sperm-whale-dialogues.csv or neither.')
    if len(sys.argv) == 3:
        streams, marks = read_sources()
    groups = defaultdict(list)
    path = checked(Path(__file__).with_suffix('.csv'), '5430520a0b4737dde674f63d4312208265cf7de9ca84536338ef695c0afc0176')
    with path.open(newline='', encoding='utf-8') as f:
        for name, day, n, *scores in list(csv.reader(f))[1:]:
            date.fromisoformat(day)
            groups[name].append([day, int(n), *map(float, scores)])
    for name, rows in groups.items():
        assert len({r[0] for r in rows}) == len(rows) and min(r[1] for r in rows) > 0
        if len(sys.argv) == 3:
            rebuilt = sample(streams, marks, name == 'screened')
            for saved, actual in zip(rows, rebuilt, strict=True):
                assert list(actual[:2]) == saved[:2], saved[0]
                assert all(math.isclose(x, y, abs_tol=1e-5) for x, y in
                           zip(saved[2:], actual[2:], strict=True)), saved[0]
            print(f'{name} source replay passed')
        summarize(name, rows)


if __name__ == '__main__':
    main()
