"""Test additional timing information for predicting an annotation."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from datetime import date, timedelta
from math import isfinite, log, log1p
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import numpy as np

S82R = "eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29"
S01 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"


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
        if first and all(x > 0 and isfinite(x) for x in first):
            patterns[day, tuple(map(grid, first))].add(tag)
        if r['Whale'] == '1':
            streams[day, tag].append((on, r, gaps, n))

    history, candidates = defaultdict(list), defaultdict(list)
    for (day, tag), stream in sorted(streams.items()):
        for on, r, gaps, n in sorted(stream, key=lambda row: row[0]):
            rec = r['REC']
            if rec == 'sw061b00' and r['Focal'] == '1':
                match, = recs[grid(on)]
                for i in range(min(4, n - 1)):
                    assert grid(gaps[i]) == grid(match[f'ICI{i+1}'])
                rec = match['REC']
            ids = (r['Name'], r['IDN'], r['Bout'], rec)
            if (r['Focal'] != '1' or r['URN'] not in ('0', '1')
                    or any(v in ('', '-', '-1', 'NA', 'N/A', 'UNKNOWN', 'UNID', '9999')
                           or '*' in v for v in ids)
                    or times[day, tag, grid(on)] != 1
                    or len(patterns[day, tuple(map(grid, gaps[:min(4, n-1)]))]) > 1
                    or not rec.startswith(tag) or not 0 <= number(r['TagOnTime']) < 1):
                continue
            sec = (round(float(r['TagOnTime']) * 86400) + int(on)) % 86400
            if r['Tag on + TsTo'] != f'{sec//3600:02d}:{sec//60%60:02d}:{sec%60:02d}':
                continue
            when = (date(1899, 12, 30) + timedelta(days=int(day))).isoformat()
            stream_id = when, tag, r['Name'], rec
            history[stream_id].append(on)
            if n >= 5 and all(x > 0 for x in gaps[:4]):
                key = when, r['Name'], tag, r['Bout']
                candidates[key].append((stream_id, on, gaps[:4], int(r['URN'])))

    rows = []
    print('History pool and eligible openings', sum(map(len, history.values())),
          sum(map(len, candidates.values())))
    for key, calls in sorted(candidates.items()):
        if len({v[-1] for v in calls}) != 2:
            continue
        for stream_id, on, gaps, y in calls:
            times = history[stream_id]
            back = [on - t for t in times if on-60 <= t < on]
            span = sum(gaps)
            x = [log(span), log1p(len(back)), log1p(min(back, default=60))]
            x.extend(sum(gaps[:i])/span for i in (1, 2, 3))
            rows.append((key, x, y, min(times) <= on-60))
    assert len(rows) == 196 and sum(row[2] for row in rows) == 82
    return rows


def loss(train, test, y, target):
    # Mean negative log likelihood plus .05 times squared slopes.
    keep = np.ptp(train, axis=0) > 0
    mu, sd = train[:, keep].mean(axis=0), train[:, keep].std(axis=0)

    def design(a):
        return np.column_stack((np.ones(len(a)), (a[:, keep]-mu)/sd))

    x = design(train)
    b = np.zeros(x.shape[1])
    pen = np.full(len(b), .1)
    pen[0] = 0

    def objective(beta):
        z = x @ beta
        return np.mean(np.logaddexp(0, z)-y*z) + np.sum(pen*beta**2)/2

    for _ in range(100):
        p = 1/(1+np.exp(-(x @ b)))
        grad = x.T @ (p-y)/len(y) + pen*b
        if np.max(abs(grad)) < 1e-8:
            break
        h = (x.T * (p*(1-p))) @ x / len(y) + np.diag(pen)
        step = np.linalg.solve(h, grad)
        for _ in range(40):
            if objective(b-step) <= objective(b)+1e-15:
                break
            step *= .5
        b -= step
    else:
        raise ValueError('Fit did not converge')
    return np.logaddexp(0, (1-2*target)*(design(test) @ b))/log(2)


def evaluate(rows, label, group=0):
    keys, features, labels, _ = zip(*rows)
    x, y = np.array(features), np.array(labels)
    groups = np.array([k[group] for k in keys])
    scores = defaultdict(list)
    for held in sorted(set(groups)):
        test = groups == held
        assert len(set(y[~test])) == 2
        assert not {k[0] for k in keys if k[group] == held} & {k[0] for k in keys if k[group] != held}
        losses = [loss(m[~test], m[test], y[~test], y[test])
                  for m in (x[:, :3], x[:, [0, 1, 2, 4]], x)]
        for i, row in zip(np.flatnonzero(test), zip(*losses)):
            scores[keys[i]].append(row)
    callers, days = defaultdict(list), defaultdict(list)
    for key, values in scores.items():
        callers[key[:2]].append(np.mean(values, axis=0))
    for (day, caller), values in callers.items():
        days[day].append(np.mean(values, axis=0))
    averages = [np.mean(values, axis=0) for values in days.values()]
    if label == 'primary':
        for day, values in zip(days, averages):
            print(day, *values, values[0]-values[2])
    result = np.mean(averages, axis=0)
    print(label, len(rows), len(scores), *result, result[0]-result[2])


if __name__ == '__main__':
    rows = cohort(*map(Path, sys.argv[1:]))
    print('Losses in bits for baseline, midpoint, full and baseline minus full')
    evaluate(rows, 'primary')
    evaluate(rows, 'caller', 1)
    evaluate([r for r in rows if r[3]], 'edge')
    for day in sorted({r[0][0] for r in rows}):
        evaluate([r for r in rows if r[0][0] != day], 'omit-'+day)
