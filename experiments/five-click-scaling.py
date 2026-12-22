"""Rebuild H3 from two external inputs. Run with Python 3.11+."""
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


def rank(g):
    if len(set(g[:4])) == 4:
        return tuple(sorted(range(4), key=g.__getitem__))


def sample(streams, marks, strict):
    scores = defaultdict(list)
    for seq in streams:
        for u, v in zip(seq, seq[1:]):
            if strict and not (u['clear'] and v['clear']):
                continue
            a, b = u['g'], v['g']
            if len(a) != 4 or len(b) != 4:
                continue
            if a[0] > b[0]:
                a, b = b, a
            if 4 * b[0] < 5 * a[0]:
                continue
            eligible = rank(a) is not None and rank(b) is not None
            same = eligible and rank(a) == rank(b)
            distance = sum(abs(x/sum(a) - y/sum(b)) for x, y in zip(a, b)) / 2
            scaled = (same and distance <= .05 and 4 * sum(b) >= 5 * sum(a)
                      and 4 * sum(b[1:]) >= 5 * sum(a[1:]))
            scores[v['day']].append([eligible, same, scaled])
    for day, values in sorted(scores.items()):
        yield day, len(values), *map(sum, zip(*values))


def summarize(name, rows):
    total = sum(x[1] for x in rows)
    busiest = max(rows, key=lambda x: x[1])
    values = [x[4]/x[1] for x in rows]
    avg = statistics.mean(values)
    pooled = sum(v*r[1] for v, r in zip(values, rows)) / total
    reduced = [v for v, r in zip(values, rows) if r != busiest]
    print(f'{name}   n={total}   dates={len(rows)}   equal-date={avg:.6f}   pooled={pooled:.6f}')
    print(f'  date range [{min(values):.6f}, {max(values):.6f}]'
          f'   without {busiest[0]} scores {statistics.mean(reduced):.6f}')
    for field, values in zip('rankable,same_rank,scaled'.split(','), list(zip(*rows))[2:]):
        print(f'  {field} {sum(values):.0f}')


def main():
    if not __debug__:
        sys.exit('Run without optimization so all checks are enabled.')
    if len(sys.argv) not in (1, 3):
        sys.exit('Supply both Results.xlsx and sperm-whale-dialogues.csv or neither.')
    if len(sys.argv) == 3:
        streams, marks = read_sources()
    groups = defaultdict(list)
    path = checked(Path(__file__).with_suffix('.csv'), 'f46d70c4e2bbd6f6c3f4be67fb32c0f071113622cfa41fe694fc144e28a115d6')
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
