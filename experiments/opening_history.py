"""Rebuild the T-540 runs and fit five fixed forecasts from training runs only."""
import csv
import hashlib
from collections import Counter, defaultdict, namedtuple
from datetime import date, timedelta
from itertools import pairwise
from math import fsum, isfinite
from statistics import fmean
from xml.etree import ElementTree as ET
from zipfile import ZipFile

S82R = "eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29"
S01 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"


Call = namedtuple("Call", "key onset order span")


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
        if r['codaNUM2018'] and r['Tag'] and r['Date']:
            yield r


def cohort(book, dialogues):
    for path, expected in [(book, S82R), (dialogues, S01)]:
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f"Wrong release for {path.name}. See SOURCES.md")
    recs = defaultdict(list)
    with dialogues.open(encoding='utf-8-sig', newline='') as f:
        for s in csv.DictReader(f):
            if s['REC'].startswith('sw061b') and s['Whale'] == '1':
                recs[grid(s['TsTo'])].append(s)

    # Index all roles before applying any focal filters.
    streams, patterns = defaultdict(list), defaultdict(set)
    times = Counter()
    for r in worksheet(book):
        day, tag = r['Date'], r['Tag']
        on = number(r['TsTo'])
        if isfinite(on):
            times[day, tag, grid(on)] += 1
        gaps = [number(r[f'ICI{i}']) for i in range(1, 41)]
        n = int(float(r['nClicks']))
        first = gaps[:min(4, n - 1)]
        if len(first) == 4 and all(x > 0 and isfinite(x) for x in first):
            patterns[day, tuple(map(grid, first))].add(tag)
        if r['Whale'] == '1':
            streams[day, tag].append((on, r, gaps, n))

    runs = []
    for (day, tag), stream in sorted(streams.items()):
        previous = None
        for on, r, gaps, n in sorted(stream, key=lambda row: row[0]):
            rec = r['REC']
            if rec == 'sw061b00' and r['Focal'] == '1':
                match, = recs[grid(on)]
                for i in range(min(4, n - 1)):
                    assert grid(gaps[i]) == grid(match[f'ICI{i+1}'])
                rec = match['REC']
            # A failed row always interrupts the chain, including a tied opening.
            last, previous = previous, None
            ids = (r['Name'], r['IDN'], r['Bout'], rec)
            if (r['Focal'] != '1' or r['URN'] not in ('0', '1') or n < 5
                    or any(v in ('', '-', '-1', 'NA', 'N/A', 'UNKNOWN', 'UNID', '9999')
                           or '*' in v for v in ids)
                    or not all(x > 0 for x in gaps[:4])
                    or times[day, tag, grid(on)] != 1
                    or len(patterns[day, tuple(map(grid, gaps[:4]))]) > 1
                    or not rec.startswith(tag) or not 0 <= number(r['TagOnTime']) < 1):
                continue
            sec = (round(float(r['TagOnTime']) * 86400) + int(on)) % 86400
            if r['Tag on + TsTo'] != f'{sec//3600:02d}:{sec//60%60:02d}:{sec%60:02d}':
                continue
            ticks = tuple(round(x * 10_000_000) for x in gaps[:4])
            if len(set(ticks)) < 4:
                continue
            key = (date(1899, 12, 30) + timedelta(days=int(day)), r['Name'], tag, r['Bout'])
            call = Call(key, on, tuple(sorted(range(4), key=ticks.__getitem__)), sum(ticks))
            duration = number(r['Duration'])
            whole = (all(x > 0 for x in gaps[:n-1]) and not any(x > 0 for x in gaps[n-1:])
                     and round(fsum(gaps[:n-1]), 7) == round(duration, 7))
            previous = call, ids, duration if whole else float('inf')
            if last:
                a, old_ids, length = last
                if old_ids == ids and length <= on - a.onset <= 60:
                    if not runs or runs[-1][-1] != a:
                        runs.append([a])
                    runs[-1].append(call)
    assert sum(map(len, streams.values())) == 1430 and len(streams) == 23
    assert len(runs) == 161 and sum(map(len, runs)) == 1169
    return [(run[0].key, tuple(c.order for c in run)) for run in runs]


def fit(train):
    pairs = Counter(pair for _, run in train for pair in pairwise(run))
    triples = Counter(t for _, run in train for t in zip(run, run[1:], run[2:]))
    starts, ends, contexts = Counter(), Counter(), Counter()
    for (a, b), count in pairs.items():
        starts[a] += count
        ends[b] += count
    for (a, b, c), count in triples.items():
        contexts[a, b] += count
    n = pairs.total()
    rate = (sum(v for (a, b), v in pairs.items() if a == b) + .5) / (n + 1)

    def probability(prefix, y):
        w, x = prefix[-2:]
        q0 = (ends[y] + .5) / (n + 12)
        q1 = (pairs[x, y] + 24*q0) / (starts[x] + 24)
        q2 = (triples[w, x, y] + 24*q1) / (contexts[w, x] + 24)
        other = 1 - (ends[x] + .5) / (n + 12)
        repeat = rate if x == y else (1-rate)*q0/other
        local = (prefix.count(y) + 24*q0) / (len(prefix) + 24)
        return q0, q1, q2, repeat, local

    return probability


def mean(rows):
    return tuple(map(fmean, zip(*rows)))
