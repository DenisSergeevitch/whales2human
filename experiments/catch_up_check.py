#!/usr/bin/env python3
"""Usage: python3 -I experiments/catch_up_check.py DATA_DIR [--test | --gate]

Independent recount of the frozen catch-up plan (T-929), written by a separate agent from catch-up-plan.md and
the plans it cites, without seeing catch_up.py. Cohorts adapted from #901's blind recount. Requires xlrd for the
S04 worksheets; otherwise the standard library. Nothing is written.
"""

import argparse
import csv
from bisect import bisect_left as left, bisect_right as right
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from math import exp, fsum, log1p, sqrt
from pathlib import Path
from random import Random
from statistics import median

S = 10**22
N = 499
S19 = 'S19A/dswp-2014-2016-retagged-maor-2025.csv'
S01 = 'S01/DominicaCodas.csv'
CLIPS = {'sw140a': (2, 3, 15, 16), 'sw140b': (11, 12, 13, 14, 25, 27),
         'sw143a': tuple(range(1, 10))}
EXTRA = (7, 8, 19, 21, 26, 28, 30, 31, 33, 36, 38)
DATE = {'sw140a': '2018-05-20', 'sw140b': '2018-05-20', 'sw143a': '2018-05-23'}
REASONS = ('focal unknown', 'unknown end', 'duplicate flag', 'own overlap',
           'origin blocked', 'no follow-up', 'retained')
EDGES = (S//4, 2*S, 4*S, 8*S)
PROFILE = tuple(i*S//2 for i in range(1, 17))
BANDS = ('b0', 'b1', 'b2', 'b3')
ADJUST = ('zb', 'a', 'w', 'run', 'on')
IPI_NEAR = Fraction(1, 10)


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
    ipi: Fraction | None
    clip: int = 0
    flagged: bool = False
    cluster: int = -1


@dataclass(frozen=True, slots=True)
class Interval:
    row: Row
    duration: int
    event: bool
    previous_gap: int | None = None


@dataclass(slots=True)
class Tag:
    date: str
    clusters: list
    other: list
    worn: list
    signatures: dict


def ticks(x):
    scaled = x * S
    if scaled.denominator != 1:
        raise ValueError(f'Time outside exact grid: {x}')
    return int(scaled)


def manifest(name):
    return {path: digest for digest, path in
            (line.split() for line in Path(__file__).with_name(name).read_text().splitlines())}


def inputs(root):
    hashes = manifest('catch-up.sha256')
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


def s19_ipi(d):
    values = [Fraction(d[f'IPI{i}']) for i in range(1, 41) if d[f'IPI{i}'].strip()]
    valid = [v for v in values if 0 < v != 65535]
    return median(valid) if valid else None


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
        rows.append(Row(tag, line, focal, start, reach, n, gaps, n <= 40 and known == n, s19_ipi(d)))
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
            ipi = cells[3].value
            rows.append(Row(tag, len(rows) + 1, focal, clicks[0], clicks[known-1], len(clicks),
                            gaps, len(clicks) <= 40 and known == len(clicks),
                            Fraction(str(ipi)) if ipi != '' else None, clip))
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


def signature_key(r):
    return r.clip or r.cluster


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
        signatures = {}
        for home in {signature_key(r) for r in wear}:
            values = [r.ipi for r in wear if r.ipi is not None and signature_key(r) != home]
            if len(values) >= 10:
                signatures[home] = median(values)
        tags[tag] = Tag(dates[tag], clusters, other,
                        sorted(r.reach for r in wear if r.complete and not r.flagged), signatures)
        reasons['focal unknown'] += sum(r.focal is None for r in rs)
        for prev, r, target in zip([None, *wear], wear, [*wear[1:], None]):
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
                    gap = r.start-prev.reach if prev and prev.complete and r.start > prev.reach else None
                    intervals.append(Interval(r, stop-e, event, gap))
            reasons[reason] += 1
    assert sum(reasons.values()) == sum(r.focal != 0 for rs in by_tag.values() for r in rs)
    return tags, intervals, reasons


class History:
    def __init__(self, blocks, *, full):
        ordered = sorted(((end, start, ipi) for start, end, ipi in blocks), key=lambda row: row[:2])
        self.ends = [end for end, _, _ in ordered]
        self.ipi = [ipi for _, _, ipi in ordered]
        if full:
            self.starts = sorted(start for start, end, _ in blocks)
            self.running_starts = sorted(start for start, end, _ in blocks if end > start)
            self.running_ends = sorted(end for start, end, _ in blocks if end > start)

    def age(self, e, t):
        high = right(self.ends, t)
        return t-self.ends[high-1] if high and self.ends[high-1] > e else None

    def band(self, e, t):
        age = self.age(e, t)
        return left(EDGES, age) if age is not None else len(EDGES)

    def frame(self, e, t, w, sig, edges, indicators, mode):
        ends = self.ends
        high = right(ends, t)
        low = right(ends, t-2*S, hi=high)
        a = log1p(low-right(ends, t-60*S, hi=low))
        if mode == 'unsplit':
            return int(high > low), a, w
        bottom = right(ends, e, hi=high)
        if sig is None:
            recent = ends[high-1] if high > bottom else None
            zb = int(bottom > low)
        else:
            def eligible(i):
                return self.ipi[i] is None or abs(self.ipi[i]-sig) > IPI_NEAR

            recent = next((ends[i] for i in range(high-1, bottom-1, -1) if eligible(i)), None)
            zb = int(any(eligible(i) for i in range(low, bottom)))
        band = len(edges)
        if recent is not None and (mode != 'quiet' or right(self.starts, t) == right(self.starts, recent)):
            band = left(edges, t-recent)
        x = indicators[band] + (zb, a, w)
        if mode == 'no-run-on':
            return x
        run = right(self.running_starts, t) > right(self.running_ends, t)
        onset = right(self.starts, t) > right(self.starts, t-S)
        return x + (int(run), int(onset))


def histories(tags, rng=None, *, full=True):
    result = {}
    for name, tag in sorted(tags.items()):
        blocks = []
        if rng is not None:
            shifts = []
            for first, last in tag.clusters:
                length = last-first
                assert length % 1000000 == 0
                shifts.append(rng.randrange(1000000) * (length//1000000) if length else 0)
        for r in tag.other:
            shift = 0
            if rng is not None:
                first, last = tag.clusters[r.cluster]
                shift = shifts[r.cluster]
                if r.start+shift >= last:
                    shift -= last-first
            blocks.append((r.start+shift, r.reach+shift, r.ipi))
        result[name] = History(blocks, full=full)
    return result


def risk_sets(intervals, tags, cuts=None):
    strata = defaultdict(list)
    for iv in intervals:
        level = 0 if cuts is None else (3 if iv.previous_gap is None else left(cuts, iv.previous_gap))
        strata[iv.row.tag, level].append(iv)
    groups = []
    for (tag, _), members in sorted(strata.items()):
        ctx = tags[tag]
        events = defaultdict(set)
        for i, iv in enumerate(members):
            if iv.event:
                events[iv.duration].add(i)
        for elapsed, failed in sorted(events.items()):
            risk = []
            for i, iv in enumerate(members):
                if iv.duration >= elapsed:
                    e = iv.row.reach
                    t = e + elapsed
                    w = log1p(right(ctx.worn, t) - right(ctx.worn, t-60*S))
                    risk.append((e, t, w, ctx.signatures.get(signature_key(iv.row)), i in failed))
            groups.append((tag, len(failed), risk))
    return groups


def one_hot(n):
    return tuple(tuple(int(i == j) for j in range(n)) for i in range(n+1))


def design(risks, history, mode='primary'):
    edges = PROFILE if mode == 'profile' else EDGES
    indicators = one_hot(len(edges))
    result = []
    for tag, _, risk in risks:
        frame = history[tag].frame
        vectors, events = Counter(), Counter()
        for e, t, w, sig, event in risk:
            x = frame(e, t, w, sig if mode == 'caller' else None, edges, indicators, mode)
            vectors[x] += 1
            if event:
                events[x] += 1
        result.append((tag, events, vectors))
    return result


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


def counts(data, beta):
    o = [0]*4
    e = [0.]*4
    weights = {}
    for _, events, risk in data:
        for x, count in events.items():
            for k in range(4):
                o[k] += count*x[k]
        local = [0.]*4
        total = 0.
        for x, count in risk.items():
            other = x[4:]
            if other not in weights:
                weights[other] = exp(sum(v*b for v, b in zip(other, beta[4:])))
            weight = count*weights[other]
            total += weight
            for k in range(4):
                local[k] += weight*x[k]
        d = sum(events.values())
        for k in range(4):
            e[k] += d*local[k]/total
    deficit = e[1]-o[1]
    excess = o[2]-e[2]
    return (o, e, excess/deficit, (excess+o[3]-e[3])/deficit) if deficit > 0 else (o, e, None, None)


def interval(value, omitted, *, hazard=False):
    if value is None or any(x is None for x in omitted):
        return None
    n = len(omitted)
    mean = fsum(omitted)/n
    delta = 1.96*sqrt((n-1)/n * fsum((x-mean)**2 for x in omitted))
    lo, hi = value-delta, value+delta
    return (exp(lo), exp(hi)) if hazard else (lo, hi)


def date_samples(data, tags):
    dates = Counter()
    for tag, events, _ in data:
        dates[tags[tag].date] += sum(events.values())
    leaves = {day: [row for row in data if tags[row[0]].date != day] for day in sorted(dates)}
    return leaves, min(dates, key=lambda day: (-dates[day], day))


def rotation_pass(tags, events, risks=None):
    rng = Random(20261221)
    cohort_hits = defaultdict(lambda: [0]*5)
    fits = []
    for _ in range(N):
        h = histories(tags, rng, full=risks is not None)
        for iv in events:
            e = iv.row.reach
            hits = cohort_hits[iv.row.tag]
            hits[h[iv.row.tag].band(e, e + iv.duration)] += 1
        if risks is not None:
            fits.append(fit(design(risks, h))[1:3])
    return cohort_hits, fits


def expected_rot(tags, hits):
    return tuple(sum(hits[tag][k] for tag in tags if tag in hits)/N for k in range(4))


def floor(n, er):
    return n >= 100 and er[1] >= 40 and er[2] >= 40


def verdict(n, er, beta, p1, p2, c, ci, without, s04_er, s04):
    if not floor(n, er):
        return 'Evidence gap'
    if not (beta[1] < 0 and p1 <= .05):
        return 'No shortage to recover in this model'
    if (beta[2] > 0 and p2 <= .05 and c is not None and c >= .5 and without[2] > 0
            and (s04_er[2] < 10 or s04[2] > 0)):
        return 'Withheld starts return'
    if p2 > .05 and c is not None and c <= .25 and ci is not None and ci[1] < .5:
        return 'Withheld starts are lost'
    return 'inconclusive'


def fmt(value):
    return 'undefined' if value is None else f'{value:.6f}'


def bounds(ci):
    return 'undefined' if ci is None else f'[{fmt(ci[0])}, {fmt(ci[1])}]'


def show_gate(groups, tags, risks, hits):
    observed = histories(tags, full=False)
    risk_bands = defaultdict(lambda: [0]*5)
    z_diff = Counter()
    for tag, failures, risk in risks:
        tally = risk_bands[tag]
        age_at = observed[tag].age
        for e, t, _, _, _ in risk:
            age = age_at(e, t)
            tally[left(EDGES, age) if age is not None else len(EDGES)] += failures
            if age == 2*S:
                z_diff[tag] += failures
    for name, (ctx, ivs, reasons) in groups.items():
        n = sum(iv.event for iv in ivs)
        er = expected_rot(ctx, hits)
        used = {iv.row.tag for iv in ivs}
        clips = {(iv.row.tag, iv.row.clip) for iv in ivs if iv.row.clip}
        print(f'{name}: {len(ivs)} intervals; {n} events; {len(used)} tags; '
              f'{len({tags[tag].date for tag in used})} dates', end='')
        print(f'; {sum(map(len, CLIPS.values()))} sampled clips ({len(clips)} with cases)' if clips else '')
        print('  ' + '; '.join(f'{r}={reasons[r]}' for r in REASONS))
        print('  E_rot: ' + '; '.join(f'{b}={fmt(v)}' for b, v in zip(BANDS, er)))
        totals = [sum(risk_bands[tag][i] for tag in used if tag in risk_bands) for i in range(5)]
        print('  risk-set rows: ' + '; '.join(f'{b}={v}' for b, v in zip((*BANDS, 'no band'), totals))
              + f'; total={sum(totals)}')
        print(f'  T-465 z vs max(b0,b1,zb) disagreements: {sum(z_diff[tag] for tag in used)} risk-set rows')
        if name == 'pooled':
            print(f'  evidence floor (events >= 100; E_rot b1 and b2 >= 40): {"passes" if floor(n, er) else "fails"}')
        elif name == 'S04':
            print(f'  sign-check floor (E_rot b2 >= 10): {"passes" if er[2] >= 10 else "fails"}')


def show_fit(label, names, beta, leaves=None):
    print(label)
    for i, (name, b) in enumerate(zip(names, beta)):
        suffix = '' if leaves is None else f'; HR jackknife 95% CI={bounds(interval(b, [v[i] for v in leaves], hazard=True))}'
        print(f'  {name}: beta={fmt(b)}; HR={fmt(exp(b))}{suffix}')


def score(groups, tags, intervals, events, risks):
    observed = histories(tags)
    primary = design(risks, observed)
    hits, rotations = rotation_pass(tags, events, risks)
    fits = {}
    for name, (ctx, ivs, _) in groups.items():
        d = [row for row in primary if row[0] in ctx]
        b = fit(d)
        o, e, c, c8 = counts(d, b)
        if name == 'S04':
            clips = sorted({(iv.row.tag, iv.row.clip) for iv in ivs if iv.event})
            samples = {clip: design(risk_sets([iv for iv in ivs if (iv.row.tag, iv.row.clip) != clip], ctx), observed)
                       for clip in clips}
        else:
            samples, cut = date_samples(d, ctx)
            if name == 'pooled':
                dominant = cut
        leaves = {key: fit(sample) for key, sample in samples.items()}
        ci = interval(c, [counts(samples[key], v)[2] for key, v in leaves.items()])
        er = expected_rot(ctx, hits)
        fits[name] = b, c, ci, er
        show_fit(f'{name} primary', BANDS+ADJUST, b, list(leaves.values()))
        for label, obs, expct, rot in zip(BANDS, o, e, er):
            print(f'  {label}: O={obs}; E*={fmt(expct)}; E_rot={fmt(rot)}')
        print(f'  C={fmt(c)}; C jackknife 95% CI={bounds(ci)}; C_8={fmt(c8)}')
        if name == 'pooled':
            without = leaves[dominant]
            show_fit(f'pooled without {dominant}', BANDS+ADJUST, without)
        else:
            base = fit(design([r for r in risks if r[0] in ctx], observed, 'unsplit'))
            show_fit(f'{name} T-465 reproduction', ('z', 'a', 'w'), base)
            assert round(exp(base[0]), 3) == (0.776 if name == 'S19A' else 0.676)
    b, c, ci, er = fits['pooled']
    p1 = (1 + sum(b1 <= b[1] for b1, _ in rotations))/(N+1)
    p2 = (1 + sum(b2 >= b[2] for _, b2 in rotations))/(N+1)
    print(f'p_lower(b1)={fmt(p1)}; p_upper(b2)={fmt(p2)}')
    s04, _, _, s04_er = fits['S04']
    print('Verdict: ' + verdict(len(events), er, b, p1, p2, c, ci, without, s04_er, s04))
    gaps = sorted(iv.previous_gap for iv in intervals if iv.previous_gap is not None)
    cuts = gaps[len(gaps)//3], gaps[2*len(gaps)//3]
    print(f'Previous-gap cuts: {fmt(cuts[0]/S)}, {fmt(cuts[1]/S)} s')
    for label, mode, r in [('without run and on', 'no-run-on', risks), ('quiet-since', 'quiet', risks),
                           ('previous-gap strata', 'primary', risk_sets(intervals, tags, cuts)),
                           ('caller check', 'caller', risks)]:
        d = design(r, observed, mode)
        b = fit(d)
        if mode == 'no-run-on':
            show_fit(label, BANDS+ADJUST[:3], b)
        else:
            show_fit(label, BANDS[1:3], b[1:3])
        _, _, c, c8 = counts(d, b)
        print(f'  C={fmt(c)}; C_8={fmt(c8)}')
    profile = design(risks, observed, 'profile')
    samples, _ = date_samples(profile, tags)
    names = tuple(f'{"[" if i == 0 else "("}{i/2:.1f}, {(i+1)/2:.1f}]' for i in range(16))
    show_fit('16-bin profile', names, fit(profile), [fit(sample) for sample in samples.values()])


def synthetic(world):
    rhythm, others_rng, intervention = Random(229), Random(144), Random(318)
    intervals, tags = [], {}
    own_length, other_length = 3*S//10, 9*S//20
    for j in range(60):
        tag = f'test{j:02}'
        e = own_length
        stream = []
        next_end = 0
        if world != 'caller-timing':
            while next_end < 1200*S:
                next_end += int(others_rng.expovariate(1/7)*S)
                stream.append(next_end)
        worn = []
        placed = []
        for i in range(45):
            d = S + int(rhythm.expovariate(1/3)*S)
            t = e+d
            if world == 'postponement':
                last = right(stream, t)-1
                if last >= 0 and stream[last] > e and S//4 < t-stream[last] <= 2*S:
                    while True:
                        t = stream[last] + intervention.randrange(2*S, 4*S+1)
                        newest = right(stream, t)-1
                        if newest == last:
                            break
                        last = newest
            elif world == 'caller-timing' and d > 6*S and intervention.random() < .7:
                placed.append(e + intervention.randrange(S//2, 2*S+1))
            row = Row(tag, i, 1, e-own_length, e, 4, (own_length//3,)*3, True, None)
            worn.append(e)
            intervals.append(Interval(row, t-e, True))
            e = t+own_length
        assert not stream or e < stream[-1]
        blocks = [Row(tag, i, 0, end-other_length, end, 4, (other_length//3,)*3, True, None)
                  for i, end in enumerate(stream or placed) if end-other_length <= e]
        tags[tag] = Tag('', [], blocks, worn, {})
    data = design(risk_sets(intervals, tags), histories(tags))
    beta = fit(data)
    return beta[1], beta[2], counts(data, beta)[2]


def self_test():
    indicators = one_hot(4)
    h = History([(-S, 0, None)], full=True)
    for e in (0, S):
        assert h.band(e, S) == 4
        assert h.frame(e, S, 0., None, EDGES, indicators, 'primary')[:5] == (0, 0, 0, 0, 1)
    assert h.frame(0, 2*S, 0., None, EDGES, indicators, 'primary')[4] == 0
    h = History([(0, S, None), (2*S, 3*S, None)], full=True)
    assert h.band(0, S-1) == 4
    for i, edge in enumerate(EDGES):
        assert h.band(2*S, 3*S+edge) == i
        assert h.band(2*S, 3*S+edge+1) == i+1
    assert h.band(0, 3*S) == 0 and h.band(0, 3*S-1) == 1
    # A new onset invalidates quiet-since even before its end enters the history.
    assert h.frame(0, 2*S, 0., None, EDGES, indicators, 'quiet')[:4] == (0, 0, 0, 0)
    row = Row('test', 1, 0, 8*S, 9*S, 2, (S,), True, None, cluster=0)
    rng = Random(0)
    shift = rng.randrange(1000000)*10*S//1000000
    shifted = histories({'test': Tag('', [(0, 10*S)], [row], [], {})}, Random(0))['test']
    assert shifted.starts == [8*S+shift-10*S] and shifted.ends == [9*S+shift-10*S]
    print('Edge tests passed (bands, zb, latest end, quiet-since, block rotation).')
    for world in ('null', 'postponement', 'caller-timing'):
        b1, b2, c = synthetic(world)
        print(f'{world}: beta_b1={fmt(b1)}; beta_b2={fmt(b2)}; C={fmt(c)}')
        if world == 'null':
            assert abs(b1) < .25 and abs(b2) < .25
        elif world == 'postponement':
            assert b1 < 0 and b2 > 0 and c is not None and c >= .5
        else:
            assert b1 < 0 and c is not None and c <= .25


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('root', type=Path, help='data directory (S19A/, S01/, S04/), as for catch_up.py')
    modes = p.add_mutually_exclusive_group()
    modes.add_argument('--test', action='store_true')
    modes.add_argument('--gate', action='store_true')
    args = p.parse_args()
    if args.test:
        self_test()
        return
    payload, books = inputs(args.root)
    a, ai, ar = cohort(*load_s19(payload))
    b, bi, br = cohort(load_s04(payload, books), DATE, s04=True)
    assert (len(ai), sum(iv.event for iv in ai), len({a[iv.row.tag].date for iv in ai}),
            len({iv.row.tag for iv in ai})) == (1002, 959, 14, 20)
    assert (len(bi), sum(iv.event for iv in bi), len({b[iv.row.tag].date for iv in bi}),
            sum(map(len, CLIPS.values()))) == (244, 234, 2, 19)
    assert not a.keys() & b.keys()
    tags, intervals = a | b, ai + bi
    groups = {'S19A': (a, ai, ar), 'S04': (b, bi, br), 'pooled': (tags, intervals, ar+br)}
    events = [iv for iv in intervals if iv.event]
    risks = risk_sets(intervals, tags)
    if args.gate:
        hits, _ = rotation_pass(tags, events)
        show_gate(groups, tags, risks, hits)
    else:
        score(groups, tags, intervals, events, risks)


if __name__ == '__main__':
    main()
