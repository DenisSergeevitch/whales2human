#!/usr/bin/env python3
"""Usage: python3 -I experiments/matched_wearer_check.py DATA_DIR [--gate] | --test

Independent recount of matched-wearer-plan.md (T-959), written by a separate agent from the plan and the plans it
cites, without seeing matched_wearer.py. Cohorts and covariates adapted from T-929's blind recount. Requires xlrd for
the S04 worksheets; otherwise the standard library. Nothing is written.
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


@dataclass(slots=True)
class Tag:
    date: str
    past: list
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
    hashes = manifest('matched-wearer.sha256')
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
        past = sorted((r for r in wear if r.complete), key=lambda r: (r.reach, r.start, r.line))
        tags[tag] = Tag(dates[tag], past, other, [r.reach for r in past if not r.flagged], signatures)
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



MATCHED, UNMATCHED, UNKNOWN = range(3)
CLASSES = ('3–4', '5', '6–40', '1–2')


def click_class(row):
    n = row.n
    return 0 if 3 <= n <= 4 else 1 if n == 5 else 2 if 6 <= n <= 40 else 3


def match(q, w, *, count_only=False):
    if w is None or min(q.n, w.n) < 3 or not (q.complete and w.complete):
        return UNKNOWN
    if q.n != w.n:
        return UNMATCHED
    if count_only:
        return MATCHED
    dq, dw = q.reach-q.start, w.reach-w.start
    return MATCHED if all(10*abs(g*dw-h*dq) <= dq*dw
                          for g, h in zip(q.gaps[:q.n-1], w.gaps[:w.n-1])) else UNMATCHED


class History:
    def __init__(self, ctx):
        self.other = sorted(ctx.other, key=lambda row: (row.reach, row.start, row.line))
        self.ends = [row.reach for row in self.other]
        self.starts = sorted(row.start for row in self.other)
        self.running_starts = sorted(row.start for row in self.other if row.start < row.reach)
        self.running_ends = [row.reach for row in self.other if row.start < row.reach]
        self.worn = ctx.worn
        self.signatures = ctx.signatures
        older = [row.reach for row in ctx.past]
        self.placebo = []
        for q in self.other:
            index = right(older, q.reach-60*S)-1
            self.placebo.append(match(q, ctx.past[index] if index >= 0 else None))

    def frame(self, t, high, bottom):
        low = right(self.ends, t-2*S, hi=high)
        return (int(bottom > low),
                log1p(low-right(self.ends, t-60*S, hi=low)),
                log1p(right(self.worn, t)-right(self.worn, t-60*S)),
                int(right(self.running_starts, t) > right(self.running_ends, t)),
                int(right(self.starts, t) > right(self.starts, t-S)))


def cue_labels(intervals, histories):
    labels, secondary, caller = [], [], []
    counts = defaultdict(Counter)
    units = defaultdict(list)
    cue_ids = {}
    for i, iv in enumerate(intervals):
        w = iv.row
        h = histories[w.tag]
        sig = h.signatures.get(signature_key(w))
        low, high = right(h.ends, w.reach), right(h.ends, w.reach + iv.duration)
        for k in range(low, high):
            q = h.other[k]
            status = match(q, w)
            cue_id = len(labels)
            cue_ids[i, k] = cue_id
            labels.append(status)
            secondary.append(match(q, w, count_only=True))
            caller.append(UNKNOWN if sig is not None and q.ipi is not None
                          and abs(q.ipi-sig) <= IPI_NEAR else status)
            counts[w.tag, click_class(w)][status] += 1
            if status != UNKNOWN:
                units[w.tag, w.cluster].append((q.reach, q.line, cue_id))
    return (labels, secondary, caller, counts, cue_ids,
            [[item[2] for item in sorted(units[key])] for key in sorted(units)])


def risk_sets(intervals, histories, cue_ids, *, by_click=False):
    strata = defaultdict(list)
    for i, iv in enumerate(intervals):
        cls = click_class(iv.row) if by_click else 0
        strata[iv.row.tag, cls].append((i, iv))
    groups = []
    for (tag, _), members in sorted(strata.items()):
        h = histories[tag]
        events = defaultdict(set)
        for i, iv in members:
            if iv.event:
                events[iv.duration].add(i)
        for elapsed, failed in sorted(events.items()):
            risk = []
            for i, iv in members:
                if iv.duration < elapsed:
                    continue
                e = iv.row.reach
                t = e + elapsed
                high = right(h.ends, t)
                bottom = right(h.ends, e, hi=high)
                band, cue, placebo = 4, -1, UNKNOWN
                if high > bottom:
                    band = left(EDGES, t-h.ends[high-1])
                    if 1 <= band <= 3:
                        cue = cue_ids[i, high-1]
                        placebo = h.placebo[high-1]
                base = (int(band == 0), *h.frame(t, high, bottom))
                risk.append((band, cue, placebo, base, i in failed))
            groups.append((tag, risk))
    return groups


def design(risks, labels, *, split=False, placebo=False):
    n = 7 if split else 3
    hot = [tuple(int(i == j) for j in range(n)) for i in range(n+1)]
    result = []
    for tag, risk in risks:
        vectors, events = Counter(), Counter()
        for band, cue, past, base, event in risk:
            if cue < 0:
                k = n
            else:
                k = past if placebo else labels[cue]
                if split:
                    k = 6 if k == UNKNOWN else 3*k+band-1
            x = hot[k]+base
            vectors[x] += 1
            if event:
                events[x] += 1
        result.append((tag, events, vectors))
    return result


def delta(data):
    beta = fit(data)
    return beta[MATCHED] - beta[UNMATCHED]


def permutations(risks, labels, units, observed):
    rng = Random(131)
    originals = [(indices, [labels[i] for i in indices]) for indices in units]
    upper = lower = 0
    shuffled = labels.copy()
    for _ in range(N):
        for indices, values in originals:
            sample = values.copy()
            rng.shuffle(sample)
            for i, label in zip(indices, sample):
                shuffled[i] = label
        value = delta(design(risks, shuffled))
        upper += value >= observed
        lower += value <= observed
    hi, lo = (1+upper)/(N+1), (1+lower)/(N+1)
    return hi, lo, min(1., 2*min(hi, lo))


def totals(counts, tags, cls=None):
    out = Counter()
    for (tag, level), counts_by_label in counts.items():
        if tag in tags and (cls is None or level == cls):
            out.update(counts_by_label)
    return out


def floor(counts):
    return counts[MATCHED] >= 50 and counts[UNMATCHED] >= 50


def verdict(counts, observed, two, without, s04_count, s04):
    if not floor(counts):
        return 'Evidence gap'
    if two <= .05:
        for direction, outcome in ((1, 'brings the wearer’s next coda sooner'),
                                   (-1, 'delays the wearer’s next coda')):
            if direction*observed > 0 and direction*without > 0 and (
                    s04_count < 15 or direction*s04 > 0):
                return f'A matched coda {outcome}'
    return 'No difference detected'


def gate(groups, histories, counts, units):
    def line(label, tally):
        print(f'  {label}: matched={tally[MATCHED]}; unmatched={tally[UNMATCHED]}; unknown={tally[UNKNOWN]}')

    for name, (tags, intervals) in groups.items():
        used = {iv.row.tag for iv in intervals}
        clips = {(iv.row.tag, iv.row.clip) for iv in intervals if iv.row.clip}
        print(f'{name}: {len(intervals)} intervals; {sum(iv.event for iv in intervals)} starts; '
              f'{len(used)} tags; {len({tags[tag].date for tag in used})} dates', end='')
        print(f'; {sum(map(len, CLIPS.values()))} sampled clips ({len(clips)} with cases)' if clips else '')
        line('all W', totals(counts, tags))
        for cls, label in enumerate(CLASSES):
            line(f'W {label}', totals(counts, tags, cls))
    pooled = totals(counts, groups['pooled'][0])
    print(f'Evidence floor (matched >= 50; unmatched >= 50): {"passes" if floor(pooled) else "fails"}')
    print(f'Permutation groups: {len(units)}; known cue codas: {sum(map(len, units))}')
    tied = sum(len(h.ends) - len(set(h.ends)) for h in histories.values())
    print(f'Complete other codas sharing the previous end in tag order: {tied}')


def show_null(label, observed, probs):
    print(f'{label}: Delta={observed:.6f}; p_upper={probs[0]:.6f}; '
          f'p_lower={probs[1]:.6f}; p_two={probs[2]:.6f}')


def score(groups, histories, labels, secondary, caller, counts, cue_ids, units):
    tags, intervals = groups['pooled']
    risks = risk_sets(intervals, histories, cue_ids)
    observed = design(risks, labels)
    primary = delta(observed)
    dates = Counter()
    for iv in intervals:
        if iv.event:
            dates[tags[iv.row.tag].date] += 1
    dominant = min(dates, key=lambda date: (-dates[date], date))
    leaves = {date: delta([r for r in observed if tags[r[0]].date != date]) for date in sorted(dates)}
    n = len(leaves)
    mean = fsum(leaves.values())/n
    se = sqrt((n-1)/n * fsum((v-mean)**2 for v in leaves.values()))
    p = permutations(risks, labels, units, primary)
    show_null('Primary', primary, p)
    print(f'Date jackknife: SE={se:.6f}; 95% CI=[{primary-1.96*se:.6f}, {primary+1.96*se:.6f}]')
    print(f'Without {dominant} ({dates[dominant]} starts): Delta={leaves[dominant]:.6f}')
    cohort_delta = {name: delta([r for r in observed if r[0] in ctx])
                    for name, (ctx, _) in groups.items() if name != 'pooled'}
    for name, value in cohort_delta.items():
        print(f'{name} alone: Delta={value:.6f}')
    print('Decision: ' + verdict(totals(counts, tags), primary, p[2], leaves[dominant],
                                 totals(counts, groups['S04'][0])[MATCHED], cohort_delta['S04']))
    count_delta = delta(design(risks, secondary))
    show_null('Click count only', count_delta, permutations(risks, secondary, units, count_delta))
    beta = fit(design(risks, labels, split=True))
    for i, band in enumerate(('(0.25, 2]', '(2, 4]', '(4, 8]')):
        print(f'Band {band}: beta_m={beta[i]:.6f}; beta_u={beta[3+i]:.6f}; Delta={beta[i]-beta[3+i]:.6f}')
    stratified = risk_sets(intervals, histories, cue_ids, by_click=True)
    print(f'Tag × W click count strata: Delta={delta(design(stratified, labels)):.6f}')
    print(f'Placebo: Delta={delta(design(risks, labels, placebo=True)):.6f}')
    print(f'Caller check: Delta={delta(design(risks, caller)):.6f}')


def make_row(tag, line, focal, start, gaps):
    return Row(tag, line, focal, start, start+sum(gaps), len(gaps)+1, gaps, True, None, cluster=0)


def synthetic(world):
    wearer, other, move = Random(913), Random(579), Random(673)
    intervals, tags = [], {}
    for j in range(4):
        tag = f'test{j}'
        worn, others = [], []
        start = 0
        next_other = other.randint(S, 10*S)
        for i in range(220):
            w = make_row(tag, i, 1, start, (S//10,)*3)
            worn.append(w)
            planned = w.reach + S + int(wearer.expovariate(1/3)*S)
            while next_other <= planned + 2*S:
                gaps = (S//10,)*3 if other.random() < .5 else (3*S//20,)*2
                others.append(make_row(tag, len(others), 0, next_other, gaps))
                next_other += other.randint(S, 10*S)
            start = planned
            if world == 'match':
                latest = next((q.reach for q in reversed(others)
                               if w.reach < q.reach <= planned and q.n == 4), None)
                if latest is not None and planned-latest > S//4 and move.random() < .5:
                    start = latest + move.randint(S//4, 2*S)
            intervals.append(Interval(w, start-w.reach, True))
        tags[tag] = Tag(tag, worn, others, [row.reach for row in worn], {})
    histories = {tag: History(ctx) for tag, ctx in tags.items()}
    labels, _, _, _, cue_ids, _ = cue_labels(intervals, histories)
    return delta(design(risk_sets(intervals, histories, cue_ids), labels))


def self_test():
    def coda(*gaps):
        return make_row('test', 0, 0, 0, gaps)

    w = coda(25, 25, 50)
    assert match(coda(50, 50, 100), w) == MATCHED
    assert match(coda(35, 15, 50), w) == MATCHED
    assert match(coda(36, 14, 50), w) == UNMATCHED
    assert match(coda(36, 14, 50), w, count_only=True) == MATCHED
    assert match(coda(50, 50), w) == UNMATCHED
    assert match(coda(100), w) == UNKNOWN
    assert match(Row('test', 0, 0, 0, 25, 3, (25, 0), False, None), w) == UNKNOWN
    print('Match-rule checks passed (scaled identical rhythms, exact 0.10 boundary, 0.11 difference, '
          'click-count rule, different counts, two clicks, incomplete).')
    null, matched = synthetic('null'), synthetic('match')
    print(f'null world: Delta={null:.6f}; |Delta| < 0.25: {abs(null) < .25}')
    print(f'match world: Delta={matched:.6f}; Delta > 0: {matched > 0}')
    assert abs(null) < .25 and matched > 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', nargs='?', type=Path, help='data directory containing S19A/, S01/, S04/')
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--test', action='store_true')
    modes.add_argument('--gate', action='store_true')
    args = parser.parse_args()
    if args.test:
        self_test()
        return
    if args.root is None:
        parser.error('DATA_DIR is required unless using --test')
    payload, books = inputs(args.root)
    a, ai, _ = cohort(*load_s19(payload))
    b, bi, _ = cohort(load_s04(payload, books), DATE, s04=True)
    assert (len(ai), sum(iv.event for iv in ai)) == (1002, 959)
    assert (len(bi), sum(iv.event for iv in bi)) == (244, 234)
    assert not a.keys() & b.keys()
    tags, intervals = a | b, ai + bi
    groups = {'S19A': (a, ai), 'S04': (b, bi), 'pooled': (tags, intervals)}
    histories = {tag: History(ctx) for tag, ctx in tags.items()}
    data = cue_labels(intervals, histories)
    if args.gate:
        gate(groups, histories, data[3], data[5])
    else:
        score(groups, histories, *data)


if __name__ == '__main__':
    main()
