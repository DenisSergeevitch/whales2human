#!/usr/bin/env python3
"""Independent recount of the frozen T-949 catch-up forecast.
Usage: python3 -I catch_up_forecast_check.py DATA_DIR [--test | --gate]
Cohort reconstruction and Newton fit adapted from T-929’s blind recount.
"""

import argparse
import csv
from bisect import bisect_left as left, bisect_right as right
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from math import exp, fsum, log, log1p
from pathlib import Path
from random import Random

S = 10**22
S19 = 'S19A/dswp-2014-2016-retagged-maor-2025.csv'
S01 = 'S01/DominicaCodas.csv'
CLIPS = {'sw140a': (2, 3, 15, 16), 'sw140b': (11, 12, 13, 14, 25, 27),
         'sw143a': tuple(range(1, 10))}
EXTRA = (7, 8, 19, 21, 26, 28, 30, 31, 33, 36, 38)
DATE = {'sw140a': '2018-05-20', 'sw140b': '2018-05-20', 'sw143a': '2018-05-23'}
EDGES = (S//4, 2*S, 4*S, 8*S)


@dataclass(slots=True)
class Row:
    tag: str
    line: int
    focal: int | None
    start: int
    reach: int
    n: int
    gaps: tuple
    complete: bool
    clip: int = 0
    flagged: bool = False
    cluster: int = -1


@dataclass(frozen=True, slots=True)
class Interval:
    row: Row
    duration: int
    event: bool


@dataclass(slots=True)
class Tag:
    date: str
    other: list
    worn: list


def ticks(x):
    scaled = x * S
    if scaled.denominator != 1:
        raise ValueError(f'Time outside exact grid: {x}')
    return int(scaled)


def manifest(name):
    return {path: digest for digest, path in
            (line.split() for line in Path(__file__).with_name(name).read_text().splitlines())}


def inputs(root):
    hashes = manifest('catch-up-forecast.sha256')
    standard = manifest('inputs.sha256')
    overlaps = manifest('sensor-shape.sha256')
    books = {}
    for tag, clips in CLIPS.items():
        for clip in sorted((*clips, *EXTRA) if tag == 'sw140b' else clips):
            name = f'{tag}_Coda_{clip}.xls'
            path = f'S04/{name}'
            hashes[path] = overlaps[name] if tag == 'sw140b' and clip in (19, 21, 26) else standard[path]
            books[tag, clip] = path
    payload = {}
    for path in (S19, S01, *books.values()):
        data = (root / path).read_bytes()
        if sha256(data).hexdigest() != hashes[path]:
            raise ValueError(f'Input hash mismatch: {path}')
        payload[path] = data
    return payload, books


def csv_rows(data):
    return csv.DictReader(data.decode('utf-8-sig').splitlines())


def load_s19(payload):
    dates = {}
    for d in csv_rows(payload[S01]):
        day, month, year = map(int, d['Date'].strip().replace('-', '/').split('/'))
        dates[d['codaNUM2018'].strip()] = f'{year:04d}-{month:02d}-{day:02d}'
    votes = defaultdict(Counter)
    rows = []
    for line, d in enumerate(csv_rows(payload[S19]), 2):
        tag = d['Tag'].strip()
        key = d['codaNUM2018'].strip()
        if key in dates:
            votes[tag][dates[key]] += 1
        start = ticks(Fraction(d['TsTo']))
        n = int(d['nClicks'])
        gaps = tuple(ticks(Fraction(d[f'ICI{i}'].strip() or '0')) for i in range(1, 41))
        reach, known = start, 1
        for g in gaps[:min(n, 41) - 1]:
            if g <= 0:
                break
            known += 1
            reach += g
        focal = int(Fraction(d['Focal'])) if d['Focal'].strip() else None
        rows.append(Row(tag, line, focal, start, reach, n, gaps, n <= 40 and known == n))
    dates = {tag: min(votes[tag], key=lambda date: (-votes[tag][date], date))
             for tag in {r.tag for r in rows}}
    assert all(dates[tag].startswith('2016-') for tag in ('sw115b', 'sw133b', 'sw134a'))
    return rows, dates


def load_s04(payload, books):
    import xlrd

    rows = []
    for (tag, clip), path in sorted(books.items()):
        sheet = xlrd.open_workbook(file_contents=payload[path]).sheet_by_index(0)
        for cells in sheet.get_rows():
            clicks = [ticks(round(Fraction(repr(c.value)), 12)) + clip * 10000 * S
                      for c in cells[4:] if c.ctype == xlrd.XL_CELL_NUMBER]
            if len(clicks) < 2:
                continue
            gaps = tuple(b-a for a, b in zip(clicks, clicks[1:]))
            known = next((i + 1 for i, g in enumerate(gaps) if g <= 0), len(clicks))
            focal = cells[1].value
            focal = int(focal) if focal in (0, 1, '0', '1') else None
            rows.append(Row(tag, len(rows) + 1, focal, clicks[0], clicks[known-1], len(clicks),
                            gaps, len(clicks) <= 40 and known == len(clicks), clip))
    return rows


def duplicate_flags(rows, dates):
    groups = defaultdict(list)
    for r in rows:
        groups[dates[r.tag], r.n].append(r)
    for group in groups.values():
        for r in group:
            if r.focal == 1:
                for other in group:
                    if other.tag != r.tag and all(abs(x-y) <= S//500 for x, y in zip(r.gaps, other.gaps)):
                        r.flagged = other.flagged = True


def cohort(rows, dates, *, s04=False):
    duplicate_flags(rows, dates)
    by_tag = defaultdict(list)
    for r in rows:
        if not s04 or r.clip in CLIPS[r.tag]:
            by_tag[r.tag].append(r)
    tags, intervals, reasons = {}, [], Counter()
    for tag, rs in sorted(by_tag.items()):
        rs.sort(key=lambda r: (r.start, r.line))
        clusters = []
        for r in rs:
            if not clusters or r.start > clusters[-1][1] + 30*S:
                clusters.append([r.start, r.reach])
            else:
                clusters[-1][1] = max(clusters[-1][1], r.reach)
            r.cluster = len(clusters) - 1
        wear = [r for r in rs if r.focal == 1]
        other = [r for r in rs if r.focal == 0 and r.complete]
        blocked = sorted(r.reach for r in rs if r.focal == 0 and not r.complete)
        flags = [r for r in rs if r.flagged]
        tags[tag] = Tag(dates[tag], other,
                        sorted(r.reach for r in wear if r.complete and not r.flagged))
        reasons['focal unknown'] += sum(r.focal is None for r in rs)
        for r, target in zip(wear, [*wear[1:], None]):
            e = r.reach
            if not r.complete:
                reason = 'unknown end'
            elif r.flagged or any(f.start <= e and f.reach >= e - 60*S for f in flags):
                reason = 'duplicate flag'
            elif target and target.start <= e:
                reason = 'own overlap'
            elif any(b <= e <= b+7*S for b in blocked):
                reason = 'origin blocked'
            else:
                stop = min(clusters[r.cluster][1], e+60*S)
                event = bool(target and target.cluster == r.cluster and target.start <= stop)
                if event:
                    stop = target.start
                b = right(blocked, e)
                if b < len(blocked) and (blocked[b] < stop or (s04 and blocked[b] == stop)):
                    stop, event = blocked[b], False
                f = next((f.start for f in flags if f.start > e), None)
                if f is not None and f <= stop:
                    stop, event = f, False
                reason = 'retained' if stop > e else 'no follow-up'
                if stop > e:
                    intervals.append(Interval(r, stop-e, event))
            reasons[reason] += 1
    assert sum(reasons.values()) == sum(r.focal != 0 for rs in by_tag.values() for r in rs)
    return tags, intervals, reasons


def solve(matrix, rhs):
    augmented = [row + [value] for row, value in zip(matrix, rhs)]
    for i, row in enumerate(augmented):
        pivot = row[i]
        for j in range(i, len(row)):
            row[j] /= pivot
        for k, other in enumerate(augmented):
            if k != i:
                scale = other[i]
                for j in range(i, len(row)):
                    other[j] -= scale * row[j]
    return [row[-1] for row in augmented]


def fit(data):
    columns = len(next(iter(data[0][1])))
    positions = [(i, j) for i in range(columns) for j in range(i+1)]
    totals = [0.] * columns
    unique = {}
    prepared = []
    for _, events, risk in data:
        if len(risk) == 1:
            continue
        for x, count in events.items():
            for j, v in enumerate(x):
                totals[j] += count*v
        for x in risk:
            if x not in unique:
                values = x + tuple(x[i]*x[j] for i, j in positions)
                unique[x] = len(unique), tuple((k, v) for k, v in enumerate(values) if v)
        prepared.append((sum(events.values()), [(unique[x][0], count) for x, count in risk.items()]))
    beta = [0.] * columns
    for _ in range(100):
        weighted = []
        for x, (_, sparse) in unique.items():
            weight = exp(sum(v*b for v, b in zip(x, beta)))
            weighted.append((weight, tuple((k, weight*v) for k, v in sparse)))
        grad = [n-b for n, b in zip(totals, beta)]
        info = [[float(i == j) for j in range(columns)] for i in range(columns)]
        for failures, risk in prepared:
            sums = [0.] * (columns + len(positions))
            total = 0.
            for idx, count in risk:
                weight, sparse = weighted[idx]
                total += weight*count
                for k, value in sparse:
                    sums[k] += value*count
            means = [v/total for v in sums[:columns]]
            for i, m in enumerate(means):
                grad[i] -= failures*m
            for k, (i, j) in enumerate(positions, columns):
                v = failures*(sums[k]/total - means[i]*means[j])
                info[i][j] += v
                if i != j:
                    info[j][i] += v
        step = solve(info, grad)
        beta = [b+d for b, d in zip(beta, step)]
        if max(map(abs, step)) < 1e-10:
            return beta
    raise RuntimeError('Newton fit did not converge in 100 iterations')


# The full design is ordered B, bands, zb. W uses the union of b0, b1 and zb.
MODELS = {'B': lambda x: x[:4], 'W': lambda x: x[:4] + (max(x[4], x[5], x[8]),),
          'K': lambda x: x}
PAIRS = (('K', 'B'), ('K', 'W'), ('W', 'B'))


def risk_sets(intervals, local):
    strata = defaultdict(list)
    for i, iv in enumerate(intervals):
        strata[iv.row.tag, iv.row.cluster if local else -1].append((i, iv))
    for (tag, _), members in sorted(strata.items()):
        failures = defaultdict(set)
        for i, iv in members:
            if iv.event:
                failures[iv.duration].add(i)
        for elapsed, failed in sorted(failures.items()):
            yield tag, elapsed, failed, [(i, iv) for i, iv in members if iv.duration >= elapsed]


def design(intervals, tags, local):
    history = {}
    for tag, ctx in tags.items():
        history[tag] = (sorted(r.reach for r in ctx.other), sorted(r.start for r in ctx.other),
                        sorted(r.start for r in ctx.other if r.reach > r.start),
                        sorted(r.reach for r in ctx.other if r.reach > r.start))
    indicators = [tuple(int(i == j) for j in range(4)) for i in range(5)]
    dates = defaultdict(list)
    for tag, elapsed, failed, risk in risk_sets(intervals, local):
        ends, starts, running_starts, running_ends = history[tag]
        worn = tags[tag].worn
        vectors, events = Counter(), Counter()
        for i, iv in risk:
            e = iv.row.reach
            t = e + elapsed
            high = right(ends, t)
            low = right(ends, t-2*S, hi=high)
            a = log1p(low-right(ends, t-60*S, hi=low))
            w = log1p(right(worn, t)-right(worn, t-60*S))
            run = int(right(running_starts, t) > right(running_ends, t))
            on = int(right(starts, t) > right(starts, t-S))
            band = left(EDGES, t-ends[high-1]) if high and ends[high-1] > e else 4
            zb = int(right(ends, e, hi=high) > low)
            x = (a, w, run, on) + indicators[band] + (zb,)
            vectors[x] += 1
            if i in failed:
                events[x] += 1
        dates[tags[tag].date].append((tag, events, vectors))
    return dates


def project(data, select):
    def collapse(counts):
        merged = Counter()
        for x, count in counts.items():
            merged[select(x)] += count
        return merged
    return [(tag, collapse(events), collapse(risk)) for tag, events, risk in data]


def log_probabilities(events, risk, eta):
    if len(risk) == 1:
        return dict.fromkeys(events, -log(next(iter(risk.values()))))
    peak = max(eta[x] for x in risk)
    log_total = log(fsum(n*exp(eta[x]-peak) for x, n in risk.items()))
    return {x: (eta[x]-peak)-log_total for x in events}


def gains(train, held, pairs=PAIRS):
    predictions = {}
    for model in dict.fromkeys(m for pair in pairs for m in pair):
        select = MODELS[model]
        beta = fit(project(train, select) if model != 'K' else train)
        eta = {}
        for _, _, risk in held:
            for x in risk:
                if x not in eta:
                    eta[x] = sum(v*b for v, b in zip(select(x), beta))
        predictions[model] = eta
    parts = {p: [] for p in pairs}
    for _, events, risk in held:
        probs = {m: log_probabilities(events, risk, eta) for m, eta in predictions.items()}
        for pair in pairs:
            m, n = pair
            parts[pair].extend(count*(probs[m][x]-probs[n][x]) for x, count in events.items())
    return {p: fsum(values) for p, values in parts.items()}


def lodo(dates, pairs=PAIRS):
    return {day: gains([row for d in sorted(dates) if d != day for row in dates[d]], dates[day], pairs)
            for day in sorted(dates)}


def bootstrap(sums, counts):
    days = sorted(counts)
    rng = Random(929)
    samples = []
    for _ in range(2000):
        draw = [rng.choice(days) for _ in days]
        samples.append(fsum(sums[d] for d in draw)/sum(counts[d] for d in draw))
    samples.sort()
    return samples[50], samples[1949]


def decision(pooled, lo, positive, scored, omit, local):
    if pooled <= 0:
        return 'No forecast value'
    if lo > 0 and positive*2 > scored and omit > 0 and local > 0:
        return 'Forecast value'
    return 'Weak or mixed'


def gate(groups, tags, intervals, counts):
    for name, members in (*groups.items(), ('pooled', intervals)):
        starts = [iv for iv in members if iv.event]
        clusters = {(iv.row.tag, iv.row.cluster) for iv in starts}
        print(f'{name}: {len(members)} intervals / {len(starts)} starts / '
              f'{len({tags[iv.row.tag].date for iv in starts})} dates / {len(clusters)} activity clusters with starts')
    for day, count in sorted(counts.items()):
        print(f'{day}: {count} starts; {"scored" if count >= 10 else "not scored by date"}')
    singleton = sum(len(failed) for _, _, failed, risk in risk_sets(intervals, True) if len(risk) == 1)
    print(f'Same-cluster singleton starts: {singleton}')


def report(groups, tags, intervals, counts):
    designs = {label: design(intervals, tags, local) for label, local in [('tag', False), ('same-cluster', True)]}
    folds = {label: lodo(data) for label, data in designs.items()}
    cohort_dates = {name: sorted({tags[iv.row.tag].date for iv in members if iv.event})
                    for name, members in groups.items()}
    scored = [day for day in sorted(counts) if counts[day] >= 10]
    dominant = min(counts, key=lambda day: (-counts[day], day))
    print('Gains in nats per start')
    for pair in PAIRS:
        print(' vs '.join(pair))
        sums = {label: {day: gain[pair] for day, gain in values.items()} for label, values in folds.items()}

        def mean(label, days):
            return fsum(sums[label][d] for d in days)/sum(counts[d] for d in days)

        pooled, local = (mean(label, counts) for label in sums)
        print(f'  Pooled: tag={pooled:+.6f}; same-cluster={local:+.6f}')
        intervals95 = {label: bootstrap(daily, counts) for label, daily in sums.items()}
        for label, (lo, hi) in intervals95.items():
            print(f'  {label} bootstrap 95% interval: [{lo:+.6f}, {hi:+.6f}]')
        for name, days in cohort_dates.items():
            print(f'  {name}: tag={mean("tag", days):+.6f}; same-cluster={mean("same-cluster", days):+.6f}')
        for day in scored:
            print(f'  {day}: tag={mean("tag", [day]):+.6f}; same-cluster={mean("same-cluster", [day]):+.6f}')
        if pair[0] == 'K':
            lo, _ = intervals95['tag']
            omit = mean('tag', [day for day in counts if day != dominant])
            positive = sum(sums['tag'][day] > 0 for day in scored)
            print(f'  Tag positive dates: {positive}/{len(scored)}; without {dominant}: {omit:+.6f}')
            print(f'  Decision: {decision(pooled, lo, positive, len(scored), omit, local)}')
    for source, target in [('S19A', 'S04'), ('S04', 'S19A')]:
        train, held = ([row for d in cohort_dates[c] for row in designs['tag'][d]] for c in (source, target))
        result = gains(train, held, PAIRS[:2])
        n = sum(counts[d] for d in cohort_dates[target])
        print(f'Transfer {source} -> {target}: ' + '; '.join(
              f'{" vs ".join(pair)}={value/n:+.6f}' for pair, value in result.items()))


def synthetic(postpone):
    rhythm, others, delay = Random(229), Random(144), Random(318)
    tags, intervals = {}, []
    own_length, other_length = 3*S//10, 9*S//20
    for day in range(4):
        tag = f'test{day}'
        end = own_length
        stream = []
        t = 0
        while t < 1800*S:
            t += int(others.expovariate(1/7)*S)
            stream.append(t)
        worn = []
        for i in range(90):
            t = end + S + int(rhythm.expovariate(1/3)*S)
            latest = right(stream, t)-1
            if postpone and latest >= 0 and stream[latest] > end and S//4 < t-stream[latest] <= 2*S:
                while True:
                    t = stream[latest] + delay.randrange(2*S, 4*S+1)
                    next_latest = right(stream, t)-1
                    if next_latest == latest:
                        break
                    latest = next_latest
            row = Row(tag, i, 1, end-own_length, end, 4, (own_length//3,)*3, True, cluster=0)
            intervals.append(Interval(row, t-end, True))
            worn.append(end)
            end = t+own_length
        assert end < stream[-1]
        blocks = [Row(tag, i, 0, t-other_length, t, 4, (other_length//3,)*3, True)
                  for i, t in enumerate(stream)]
        tags[tag] = Tag(str(day), blocks, worn)
    dates = design(intervals, tags, False)
    pair = ('K', 'B')
    return fsum(gain[pair] for gain in lodo(dates, (pair,)).values())/len(intervals)


def self_test():
    zeros = (0,)*9
    different = (1,) + zeros[1:]
    events, risk = Counter({zeros: 1}), Counter({zeros: 2, different: 3})
    assert log_probabilities(events, risk, {zeros: 3., different: 3.})[zeros] == -log(5)
    sample = [('test', events, risk)]
    assert gains(sample, sample, (('K', 'K'),)) == {('K', 'K'): 0.}
    print(f'Equal predictors: {-log(5):.6f}; self gain: {0.:.6f}')
    for postpone in (False, True):
        gain = synthetic(postpone)
        print(f'{"postponement" if postpone else "null"}: K vs B LODO gain {gain:+.6f}')
        assert (gain > 0 if postpone else gain < .005), gain


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--test', action='store_true')
    modes.add_argument('--gate', action='store_true')
    args = parser.parse_args()
    if args.test:
        self_test()
        return
    payload, books = inputs(args.root)
    a, ai, _ = cohort(*load_s19(payload))
    b, bi, _ = cohort(load_s04(payload, books), DATE, s04=True)
    for cohort_tags, members, expected in [(a, ai, (1002, 959, 14)), (b, bi, (244, 234, 2))]:
        dates = {cohort_tags[iv.row.tag].date for iv in members if iv.event}
        assert (len(members), sum(iv.event for iv in members), len(dates)) == expected
    assert not a.keys() & b.keys()
    tags, intervals = a | b, ai + bi
    groups = {'S19A': ai, 'S04': bi}
    counts = Counter(tags[iv.row.tag].date for iv in intervals if iv.event)
    assert len(counts) == 16
    if args.gate:
        gate(groups, tags, intervals, counts)
    else:
        report(groups, tags, intervals, counts)


if __name__ == '__main__':
    main()
