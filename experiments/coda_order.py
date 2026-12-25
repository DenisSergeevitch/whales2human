"""T-540. Rebuild same-wearer runs and compare next-order forecasts."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict, namedtuple
from datetime import date, timedelta
from itertools import pairwise
from math import fsum, isfinite, log2
from pathlib import Path
from random import Random
from statistics import fmean, quantiles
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
    streams, patterns, openings = defaultdict(list), defaultdict(set), defaultdict(list)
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
            openings[day].append((tag, first))
        if r['Whale'] == '1':
            streams[day, tag].append((on, r, gaps, n))

    runs, strict = [], set()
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
            if any(t != tag and all(abs(x-y) < .002 for x, y in zip(gaps[:4], other))
                   for t, other in openings[day]):
                strict.add(call)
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
    return runs, strict


def weights(edges):
    counts = Counter(a.key for a, b in edges)
    bouts = Counter(key[:2] for key in counts)
    callers = Counter(day for day, name in bouts)
    # Each date sums to one. Average the resulting date scores equally.
    result = []
    for a, _ in edges:
        day, name, _, _ = a.key
        denominator = counts[a.key] * bouts[day, name] * callers[day]
        result.append((day, 1 / denominator))
    return result


def score(edges, w, symbols, counts=None):
    # Subtract the entire test date from the pooled counts.
    pairs = [(symbols[a], symbols[b]) for a, b in edges]
    joint = Counter(pairs)
    start = Counter(x for x, y in pairs)
    end = Counter(y for x, y in pairs)
    by_day = defaultdict(list)
    for (x, y), (day, weight) in zip(pairs, w):
        by_day[day].append((x, y, weight))

    daily = {}
    for day, group in by_day.items():
        xy = Counter((x, y) for x, y, _ in group)
        xs = Counter(x for x, y, _ in group)
        ys = Counter(y for x, y, _ in group)

        def base(z):
            return (end[z] - ys[z] + .5) / (len(edges) - len(group) + 12)

        def updated(x, z):
            return (joint[x, z] - xy[x, z] + 24 * base(z)) / (start[x] - xs[x] + 24)

        total = decision = repeats = 0.0
        for x, y, weight in group:
            gain = log2(updated(x, y) / base(y))
            event = gain if x == y else log2((1 - updated(x, x)) / (1 - base(x)))
            if counts is not None:
                counts['better' if gain > 1e-12 else 'worse' if gain < -1e-12 else 'equal'] += 1
            total += weight * gain
            decision += weight * event
            repeats += weight * (x == y)
        daily[day] = (decision, total - decision, total, repeats)
    return daily


def average(rows):
    return tuple(map(fmean, zip(*rows)))


def simulate(runs, kind, draw):
    rng = Random(5_000_000 + 10 * draw + kind)
    symbols = {}
    for run in runs:
        pool = list(run)
        if kind == 2:
            rng.shuffle(pool)
        elif kind == 3:
            order = sorted(range(len(run)), key=lambda i: run[i].span)
            for i, j in zip(order[::2], order[1::2]):
                if rng.random() < .5:
                    pool[i], pool[j] = pool[j], pool[i]
        else:
            pool = [rng.choice(run) for _ in run]
        symbols.update((a, b.order) for a, b in zip(run, pool))
    return symbols


def main(book, dialogues):
    runs, strict = cohort(book, dialogues)
    edges = [edge for run in runs for edge in pairwise(run)]
    symbols = {a: a.order for run in runs for a in run}
    assert len(symbols) == sum(map(len, runs))
    assert all(a.key == b.key and a.onset < b.onset for a, b in edges)
    assert (len(runs), len(symbols), len(edges)) == (161, 1169, 1008)
    w = weights(edges)
    counts = Counter()
    actual = score(edges, w, symbols, counts)
    print("runs, calls, links, bouts, callers, dates, repeats")
    print(len(runs), len(symbols), len(edges), len({a.key for a in symbols}),
          len({a.key[1] for a in symbols}), len(actual), sum(a.order == b.order for a, b in edges))
    print("better, worse, equal", counts['better'], counts['worse'], counts['equal'])
    pairs = []
    for run in runs:
        ordered = sorted(run, key=lambda a: a.span)
        pairs.extend(zip(ordered[::2], ordered[1::2]))
    print("duration pairs, changeable", len(pairs), sum(a.order != b.order for a, b in pairs))
    print("case, links, repeat/change bits, new order bits, total bits, repeat fraction")
    print("observed", len(edges), *average(actual.values()))
    for day in actual:
        subset = [e for e in edges if e[0].key[0] != day]
        print(day, len(edges) - len(subset), *actual[day])
        print("omit", day, len(subset), *average(score(subset, weights(subset), symbols).values()))
    disjoint = [edge for run in runs for edge in zip(run[::2], run[1::2])]
    clean = [(a, b) for a, b in edges if a not in strict and b not in strict]
    for label, subset in [('disjoint', disjoint), ('2ms', clean)]:
        print(label, len(subset), *average(score(subset, weights(subset), symbols).values()))

    # Never bridge a dropped endpoint in the stricter duplicate check.
    clean_runs = []
    for a, b in clean:
        if not clean_runs or clean_runs[-1][-1] != a:
            clean_runs.append([a])
        clean_runs[-1].append(b)
    controls = [(2, 'shuffle', runs, edges), (3, 'duration', runs, edges),
                (4, 'replacement', runs, edges), (2, '2ms-shuffle', clean_runs, clean)]
    for kind, name, chains, links in controls:
        link_weights = weights(links)
        draws = [score(links, link_weights, simulate(chains, kind, i)) for i in range(1, 1000)]
        overall = [average(d.values()) for d in draws]
        print(name, len(links), *average(overall))
        intervals = [quantiles(col, n=40, method='inclusive') for col in zip(*overall)]
        print(name, 2.5, *(q[0] for q in intervals))
        print(name, 97.5, *(q[-1] for q in intervals))
        if name == 'shuffle':
            for day in actual:
                print("shuffle", day, *average(d[day] for d in draws))


if __name__ == '__main__':
    if len(sys.argv) != 3 or not __debug__:
        sys.exit("Use python3 -I experiments/coda_order.py Results.xlsx sperm-whale-dialogues.csv")
    main(*map(Path, sys.argv[1:]))
