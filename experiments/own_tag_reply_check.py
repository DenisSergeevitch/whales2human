#!/usr/bin/env python3
"""Independent implementation of own-tag-reply-plan.md and own-tag-reply-run.md."""

import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from functools import cache
from hashlib import file_digest
from itertools import combinations
import math
from pathlib import Path
from random import Random
from statistics import median, quantiles


DATA = None                       # data directory, set from the command line
MANIFEST = Path(__file__).with_name('own-tag-reply-run.sha256')
RETAGGED = 'S19A/dswp-2014-2016-retagged-maor-2025.csv'
DIALOGUES = 'S01/sperm-whale-dialogues.csv'
DEV = (
    ('2014-04-16', 'sw106a', 'sw106b'), ('2014-04-24', 'sw114a', 'sw114b'),
    ('2014-04-29', 'sw119a', 'sw119b'), ('2015-03-19', 'sw078a', 'sw078b'),
    ('2015-03-19', 'sw078a', 'sw078c'), ('2015-03-19', 'sw078b', 'sw078c'),
    ('2015-03-31', 'sw090a', 'sw090b'),
)
F04 = (
    ('2015-04-01', 'sw091a', 'sw091b'), ('2015-04-10', 'sw100a', 'sw100b'),
    ('2016-05-12', 'sw133a', 'sw133b'),
)
SPEED = 1536
LABELS = {(1, 0): 'A', (0, 1): 'B', (0, 0): 'third', (1, 1): 'conflict'}
SHIFTS = (
    tuple(sign * dt for sign in (-1, 1) for dt in range(8, 21)),
    tuple(sign * dt / 4 for sign in (-1, 1) for dt in range(20, 121)),
)
WINDOWS = ('[0,0.25]', '(0.25,2]', '(2,5]')


def number(x):
    return 'n/a' if x is None else f'{x:.6f}'


def share(n, d):
    return n / d if d else None


def distribution(values):
    if not values:
        return 'n=0'
    q = quantiles(values, n=4, method='inclusive') if len(values) > 1 else values * 3
    return f'n={len(values)} min/q25/median/q75/max=' + '/'.join(
        map(number, [min(values), *q, max(values)])
    )


def verified_inputs():
    paths = {}
    for line in MANIFEST.read_text().splitlines():
        digest, rel = line.split()
        path = DATA / rel
        with path.open('rb') as src:
            if file_digest(src, 'sha256').hexdigest() != digest:
                raise ValueError(f'checksum mismatch: {rel}')
        paths[rel] = path
    print(f'checksums: {len(paths)} verified')
    return paths


@dataclass(frozen=True, eq=False)
class Row:
    rec: str
    t: float
    n: int
    gaps: tuple
    focal: int | None

    @property
    def end(self):
        return self.t + math.fsum(g for g in self.gaps if g is not None)

    @property
    def complete(self):
        return 4 <= self.n <= 41 and None not in self.gaps


def csv_rows(path, tags=None):
    result = defaultdict(list)
    origins = defaultdict(set)
    with path.open(newline='', encoding='utf-8-sig') as source:
        for raw in csv.DictReader(source):
            tag = raw['Tag'] if tags is not None else raw['REC']
            if tags is not None and tag not in tags:
                continue
            n = int(raw['nClicks'])
            gaps = tuple(float(g) if g else None for i in range(1, min(n, 41))
                         for g in [raw.get(f'ICI{i}', '')])
            focal = raw.get('Focal', '')
            result[tag].append(Row(raw['REC'], float(raw['TsTo']), n, gaps,
                                   int(float(focal)) if focal else None))
            if tags is not None:
                origins[tag].add(raw['TagOnTime'])
    onset = {}
    for tag, values in origins.items():
        value, = values
        if value:
            h, m, s = map(int, value.split(':'))
            onset[tag] = h * 3600 + m * 60 + s
    return {tag: sorted(rows, key=lambda row: row.t) for tag, rows in result.items()}, onset


def matches(rows_a, rows_b, nominal, hour=False):
    bands = {k: [] for k in ((0, -1, 1) if hour else (0,))}
    by_clicks = defaultdict(list)
    for row in rows_b:
        if row.complete:
            by_clicks[row.n].append(row)
    for a in rows_a:
        if not a.complete:
            continue
        for b in by_clicks[a.n]:
            dt = b.t - a.t
            for k, band in bands.items():
                v = dt - (nominal + k * 3600)
                if abs(v) <= 60:
                    if all(abs(x - y) <= .001 for x, y in zip(a.gaps, b.gaps)):
                        band.append((v, a, b))
                    break
    k = max(bands, key=lambda k: len(bands[k]))
    candidates = bands[k]
    candidates.sort(key=lambda hit: hit[0])
    if not candidates:
        return k, 0, None, [], 0
    right = best_start = best_end = 0
    for left, (v, _, _) in enumerate(candidates):
        while right < len(candidates) and candidates[right][0] <= v + 3:
            right += 1
        if right - left > best_end - best_start:
            best_start, best_end = left, right
    window = candidates[best_start:best_end]
    counts_a = Counter(a for _, a, _ in window)
    counts_b = Counter(b for _, _, b in window)
    unique = [(a, b, LABELS.get((a.focal, b.focal), 'unknown')) for _, a, b in window
              if counts_a[a] == counts_b[b] == 1]
    return k, len(candidates), window[0][0], unique, len(window)


def nearest_index(times, t):
    i = bisect_left(times, t)
    if i == 0:
        return 0
    if i == len(times) or t - times[i-1] <= times[i] - t:
        return bisect_left(times, times[i-1])
    return i


def make_anchors(hits):
    a_side, b_side = (sorted(((a, b) for a, b, label in hits if label == side),
                            key=lambda pair: pair[0].t) for side in ('A', 'B'))
    if not a_side or not b_side:
        return []
    at, bt = ([a.t for a, _ in side] for side in (a_side, b_side))
    idx = {(i, nearest_index(bt, t)) for i, t in enumerate(at)}
    idx.update((nearest_index(at, t), i) for i, t in enumerate(bt))
    anchors = []
    for i, j in sorted(idx):
        a, b = a_side[i]
        c, d = b_side[j]
        if abs(a.t - c.t) <= 10:
            da, db = b.t - a.t, d.t - c.t
            rec = a.rec if a.rec == c.rec else None
            anchors.append(((a.t + c.t) / 2, (da + db) / 2, (da - db) / 2, rec))
    return anchors


def theil_sen(anchors):
    slopes = [(y2 - y1) / (t2 - t1)
              for (t1, y1, _, _), (t2, y2, _, _) in combinations(anchors, 2) if t1 != t2]
    if not slopes:
        return None
    b = median(slopes)
    return median(y - b * t for t, y, _, _ in anchors), b


def offset(clock, t):
    a, b = clock
    return a + b * t


def emission(t, clock, from_a):
    a, b = clock
    return t + offset(clock, t) if from_a else (t - a) / (1 + b)


def spans(rows):
    bounds = {}
    for row in rows:
        lo, hi = bounds.get(row.rec, (row.t, row.t))
        bounds[row.rec] = min(lo, row.t), max(hi, row.end)
    return sorted(((lo, hi, rec) for rec, (lo, hi) in bounds.items()),
                  key=lambda span: (span[0], span[2]))


def local_clock(t, base, file_spans, from_a):
    for lo, hi, clock in file_spans:
        t_a = t if from_a else emission(t, clock, False)
        if lo <= t_a <= hi:
            return clock
    return base


def travel_at(fixes, times, t):
    if not times:
        return None
    i = bisect_left(times, t)
    if i < len(times) and times[i] == t:
        return fixes[i][1]
    if 0 < i < len(times) and times[i] - times[i-1] <= 120:
        lo, hi = fixes[i-1][1], fixes[i][1]
        return lo + (hi - lo) * (t - times[i-1]) / (times[i] - times[i-1])
    j = nearest_index(times, t)
    return fixes[j][1] if abs(times[j] - t) <= 120 else None


@cache
def pressure(path):
    from scipy.io import loadmat

    values = loadmat(path, variable_names=['p', 'fs'], squeeze_me=True)
    fs = float(values['fs'])
    if fs != 10:
        raise ValueError(f'expected 10 Hz in {path.name}, got {fs}')
    return fs, values['p'].reshape(-1)


def depth_at(depth, t):
    fs, samples = depth
    index = math.floor(t * fs)
    if 0 <= index < len(samples):
        value = float(samples[index])
        if math.isfinite(value):
            return value
    return None


def agreement(tag, rows, dialogue):
    exact = paired = 0
    exceptions = []
    for row in rows:
        candidates = [r for r in dialogue.get(row.rec, ()) if r.n == row.n]
        if candidates:
            other = min(candidates, key=lambda r: (abs(r.t - row.t), r.t))
            dt = row.t - other.t
            if abs(dt) <= 1:
                paired += 1
                first = row.gaps[0] if row.gaps else None
                other_first = other.gaps[0] if other.gaps else None
                dg = first - other_first if first is not None and other_first is not None else None
                if abs(dt) <= .001 and dg is not None and abs(dg) <= .001:
                    exact += 1
                    continue
                exceptions.append((row, f'dt_s={number(dt)} dgap_s={number(dg)}'))
                continue
        exceptions.append((row, 'unpaired'))
    print(f'  table {tag}: agree={exact}/{paired} paired, unpaired={len(rows)-paired}')
    for row, note in exceptions:
        print(f'    {row.rec} TsTo={number(row.t)} nClicks={row.n}: {note}')


@dataclass(frozen=True)
class Instrument:
    key: tuple
    base: tuple
    files: dict
    hits: list
    fixes: list
    anchors: list


def step1(key, rows, onsets, paths, hour):
    date, ta, tb = key
    print(f'{date} {ta}/{tb}')
    if ta not in onsets or tb not in onsets:
        prefix = '  k=n/a; ' if hour else '  '
        print(prefix + 'not built: missing TagOnTime; candidates/window/matches/labels/anchors/clock/order/depth/distance=n/a')
        return None
    nominal = onsets[ta] - onsets[tb]
    k, count, start, hits, in_window = matches(rows[ta], rows[tb], nominal, hour)
    nominal += k * 3600
    prefix = f'  k={k:+d} ' if hour else '  '
    window = 'n/a' if start is None else f'[{number(start)},{number(start + 3)}]'
    labels = Counter(label for _, _, label in hits)
    print(f'{prefix}nominal_s={number(nominal)} candidates={count} window_delta_minus_nominal_s={window}'
          f' in_window={in_window} matches={len(hits)} '
          + ' '.join(f'{label}={labels[label]}' for label in ('A', 'B', 'third', 'conflict', 'unknown')))
    if len(hits) < 5:
        print('  fail: fewer than five matches; anchors/clock/residual/step/order/depth/distance=n/a')
        return None
    anchors = make_anchors(hits)
    n_order = sum(travel > -.0005 for _, _, travel, _ in anchors)
    order = share(n_order, len(anchors))
    print(f'  anchors={len(anchors)} order={n_order}/{len(anchors)} ({number(order)})')
    base = theil_sen(anchors) if len(anchors) >= 10 else None
    if base is None:
        reason = 'fewer than ten anchors' if len(anchors) < 10 else 'no distinct anchor times'
        print(f'  fail: {reason}; clock/residual/step/depth/distance=n/a')
        return None
    print(f'  clock a_s={number(base[0])} b_s_per_s={number(base[1])} b_ppm={number(base[1]*1e6)}')
    residuals = [y - offset(base, t) for t, y, _, _ in anchors]
    center = median(residuals)
    print('  global residual_ms ' + distribution([r * 1000 for r in residuals])
          + f' MAD={number(median(abs(r - center) for r in residuals)*1000)}')
    per_rec = defaultdict(list)
    for anchor in anchors:
        if anchor[3] is not None:
            per_rec[anchor[3]].append(anchor)
    centers = [(rec, median(y - offset(base, t) for t, y, _, _ in per_rec[rec]))
               for _, _, rec in spans(rows[ta]) if len(per_rec[rec]) >= 3]
    steps = [(r, s, w-v) for (r, v), (s, w) in zip(centers, centers[1:]) if abs(w-v) > .002]
    files = {}
    if steps:
        for rec, _ in centers:
            if len(per_rec[rec]) >= 10 and (fit := theil_sen(per_rec[rec])) is not None:
                files[rec] = fit
    print(f'  steps={"yes" if steps else "no"} cross_REC_anchors={sum(a[3] is None for a in anchors)}'
          f' eligible_REC_median_residual_ms=' + (','.join(f'{r}:{len(per_rec[r])}:{number(v*1000)}'
                                                            for r, v in centers) or 'none'))
    for r, s, delta in steps:
        print(f'    step {r}->{s} residual_delta_ms={number(delta*1000)}')
    for rec, (a, b) in files.items():
        print(f'    refit {rec} a_s={number(a)} b_s_per_s={number(b)} b_ppm={number(b*1e6)}')
    if files:
        print('  final residual_ms ' + distribution(
            [(y - offset(files.get(rec, base), t))*1000 for t, y, _, rec in anchors]))
    depth_a = pressure(paths[f'S06/sw{date[2:4]}_{ta[2:]}prh10.mat'])
    depth_b = pressure(paths[f'S06/sw{date[2:4]}_{tb[2:]}prh10.mat'])
    depth_pass = checked = 0
    file_spans = [(lo, hi, files[rec]) for lo, hi, rec in spans(rows[ta]) if rec in files]
    fixes = []
    for a, b, label in sorted(hits, key=lambda hit: hit[0].t):
        if label not in ('A', 'B'):
            continue
        travel = b.t - a.t - offset(local_clock(a.t, base, file_spans, True), a.t)
        if label == 'B':
            travel = -travel
        fixes.append((a.t, travel))
        za, zb = depth_at(depth_a, a.t), depth_at(depth_b, b.t)
        distance = travel * SPEED
        if za is not None and zb is not None:
            checked += 1
            depth_pass += distance >= abs(za - zb) - 5 - .02 * distance
    depth_share = share(depth_pass, checked)
    print(f'  depth={depth_pass}/{checked} ({number(depth_share)}) unchecked={len(fixes)-checked}')
    print('  distance_m ' + distribution([travel*SPEED for _, travel in fixes]))
    times = [t for t, _ in fixes]
    third_bad = third_checked = 0
    for a, b, label in hits:
        if label != 'third':
            continue
        travel = travel_at(fixes, times, a.t)
        if travel is not None:
            third_checked += 1
            third_bad += abs(b.t - a.t - offset(local_clock(a.t, base, file_spans, True), a.t)) > travel
    print(f'  third outside_travel_bound={third_bad}/{third_checked} unchecked={labels["third"]-third_checked}')
    passed = order is not None and order >= .90 and depth_share is not None and depth_share >= .95
    print('  decision=' + ('pass' if passed else 'fail instrument'))
    return Instrument(key, base, files, hits, fixes, anchors) if passed else None


def held_out_errors(anchors):
    errors = []
    for i, (t, y, _, _) in enumerate(anchors):
        fit = theil_sen(anchors[:i] + anchors[i+1:])
        if fit is not None:
            errors.append(abs(y - offset(fit, t)))
    return errors


def review_checks(instruments):
    print('Maintainer review: held-out clock and conflict-copy sensitivity (not part of verdict)')
    withheld = set()
    for instrument in instruments:
        date, a, b = instrument.key
        errors = held_out_errors(instrument.anchors)
        summary = (f'{median(errors)*1000:.3f} max_ms={max(errors)*1000:.3f}'
                   if errors else 'n/a max_ms=n/a')
        print(f'  {date} {a}/{b} held-out clock: n={len(errors)}'
              f' undefined={len(instrument.anchors)-len(errors)} median_ms={summary}')
        conflicts = [(left, right) for left, right, label in instrument.hits if label == 'conflict']
        withheld.update(row for pair in conflicts for row in pair)
        print(f'  {date} {a}/{b} wearer copies removed: {a}={len(conflicts)} {b}={len(conflicts)}')
    return withheld


def contains(span, arrival):
    lo, hi, _ = span
    return lo <= arrival and arrival + 5 <= hi


def cycle(starts, t):
    i = bisect_right(starts, t)
    return t - starts[i-1] if i and t - starts[i-1] <= 30 else None


def valid_shifts(starts, span, arrival, comp):
    candidates = [arrival + s for s in SHIFTS[comp] if contains(span, arrival + s)]
    if comp == 0:
        return candidates
    actual = cycle(starts, arrival)
    return [t for t in candidates if ((u := cycle(starts, t)) is None and actual is None)
            or (u is not None and actual is not None and abs(u-actual) <= .5)]


def response(starts, t):
    cuts = [bisect_left(starts, t)] + [bisect_right(starts, t + d) for d in (.25, 2, 5)]
    return tuple(int(a < b) for a, b in zip(cuts, cuts[1:]))


@dataclass(frozen=True)
class Cue:
    pair: tuple
    t_a: float
    direction: tuple
    row: Row
    observed: tuple
    expected: tuple
    travel: float | None
    conflict: bool
    copied: bool
    overlap: bool
    blind: tuple | None


def cues(instrument, rows, withheld=frozenset()):
    def focal_label(row):
        return 0 if row in withheld else row.focal

    key, base, files, hits, fixes = (instrument.key, instrument.base, instrument.files,
                                     instrument.hits, instrument.fixes)
    _, tag_a, tag_b = key
    fix_times = [t for t, _ in fixes]
    file_spans = [(lo, hi, files[rec]) for lo, hi, rec in spans(rows[tag_a]) if rec in files]
    scored = defaultdict(list)
    for sender, listener, from_a in ((tag_a, tag_b, True), (tag_b, tag_a, False)):
        receivers = spans(rows[listener])
        focal = [r for r in rows[listener] if focal_label(r) == 1]
        starts = [r.t for r in focal]
        copies = {a if from_a else b: b if from_a else a for a, b, _ in hits}
        for row in rows[sender]:
            if focal_label(row) != 1:
                continue
            copy = copies.get(row)
            copy_focal = focal_label(copy) if copy is not None else None
            predictions = []
            clock = local_clock(row.t, base, file_spans, from_a)
            when = emission(row.t, clock, from_a)
            t_a = row.t if from_a else when
            travel = travel_at(fixes, fix_times, t_a)
            if travel is not None:
                predictions.append((True, when + travel))
            if copy_focal == 0:
                predictions.append((False, copy.t))
            for own, arrival in predictions:
                span = next((span for span in receivers if contains(span, arrival)), None)
                if span is None:
                    continue
                observed = response(starts, arrival)
                overlap = any(r.t <= arrival <= r.end for r in focal) if own else False
                for comp, minimum in enumerate((8, 5)):
                    shifted = valid_shifts(starts, span, arrival, comp)
                    if len(shifted) < minimum:
                        continue
                    expected = tuple(sum(col) / len(shifted) for col in zip(*(response(starts, t) for t in shifted)))
                    blind = None
                    if own and comp == 0:
                        def blind_count(t, start):
                            return max(0, bisect_right(starts, t) - bisect_right(starts, start))

                        blind = (blind_count(arrival, when),
                                 sum(blind_count(t, when + (t-arrival)) for t in shifted) / len(shifted))
                    scored[own, comp].append(Cue(key, t_a, (sender, listener), row, observed, expected,
                                                  travel if own else None, copy_focal == 1,
                                                  copy is not None, overlap, blind))
    return scored


def exchanges(calls):
    groups = []
    prev = None
    for call in sorted(calls, key=lambda c: (c.pair, c.t_a)):
        if prev is None or prev.pair != call.pair or call.t_a - prev.t_a > 60:
            groups.append([])
        groups[-1].append(call)
        prev = call
    return groups


def aggregate(calls):
    return tuple(sum(col) for col in zip(*[c.observed + c.expected for c in calls])) if calls else (0,) * 6


def bootstrap(values, stats):
    if not values:
        return [(None, None, 2000) for _ in stats]
    rng = Random(20261220)
    results = [[] for _ in stats]
    for _ in range(2000):
        sample = tuple(sum(col) for col in zip(*(values[rng.randrange(len(values))] for _ in values)))
        for f, column in zip(stats, results):
            if (value := f(sample)) is not None:
                column.append(value)
    intervals = []
    for column in results:
        if len(column) == 2000:
            column.sort()
            intervals.append((column[50], column[1949], 0))
        else:
            intervals.append((None, None, 2000 - len(column)))
    return intervals


def interval_text(interval):
    lo, hi, missing = interval
    return f'[{number(lo)},{number(hi)}] undefined_draws={missing}'


def score(calls, title, pooled=False):
    totals = aggregate(calls)
    groups = exchanges(calls) if pooled else []
    intervals = bootstrap([aggregate(g) for g in groups],
                          [lambda v, i=i: share(v[i], v[i+3]) for i in range(3)]) if pooled else None
    n_exchanges = f' exchanges={len(groups)}' if pooled else ''
    print(f'  {title}: eligible={len(calls)}{n_exchanges} conflicts={sum(c.conflict for c in calls)}')
    for i, label in enumerate(WINDOWS):
        o, e = totals[i], totals[i+3]
        ci = f' CI={interval_text(intervals[i])}' if intervals is not None else ''
        print(f'    {label} O={o} E={number(e)} O/E={number(share(o,e))}{ci}')
    return totals[4], share(totals[1], totals[4]), intervals[1] if intervals is not None else None


def mask_counts(calls):
    return (sum(c.overlap and c.copied for c in calls), sum(c.overlap for c in calls),
            sum(not c.overlap and c.copied for c in calls), sum(not c.overlap for c in calls))


def mask_deficit(v):
    x, n, y, m = v
    return y / m - x / n if n and m else None


def masking(calls):
    v = mask_counts(calls)
    interval, = bootstrap([mask_counts(g) for g in exchanges(calls)], [mask_deficit])
    deficit = mask_deficit(v)
    lo, hi, _ = interval
    status = ('undetermined' if deficit is None or lo is None else
              'yes' if deficit >= .15 and (lo > 0 or hi < 0) else 'no')
    print(f'masking: overlap={v[0]}/{v[1]} ({number(share(v[0],v[1]))})'
          f' no_overlap={v[2]}/{v[3]} ({number(share(v[2],v[3]))})'
          f' deficit={number(deficit)} CI={interval_text(interval)} present={status}')


def poisson_tail(k, rate):
    if k <= 0:
        return 1.0
    if rate == 0:
        return 0.0
    if k <= rate:
        logs = [i * math.log(rate) - rate - math.lgamma(i+1) for i in range(k)]
        top = max(logs)
        return -math.expm1(top + math.log(math.fsum(math.exp(x-top) for x in logs)))
    i = k
    relative = total = 1.0
    while relative > 1e-16 * total:
        i += 1
        relative *= rate / i
        total += relative
    return math.exp(k * math.log(rate) - rate - math.lgamma(k+1)) * total


def secondary(instruments, shifted, primary):
    calls = {(c.pair, c.row, c.direction): c for c in shifted + primary}
    dates = sorted({i.key[0] for i in instruments})
    for date in [None, *dates]:
        fixes = [d*SPEED for i in instruments if date is None or i.key[0] == date for _, d in i.fixes]
        usable = [c.travel for c in calls.values() if date is None or c.pair[0] == date]
        long = sum(t > .1 for t in usable)
        print(f'secondary {date or "pooled"}: fix_distance_m {distribution(fixes)};'
              f' eligible_distance_m {distribution([t*SPEED for t in usable])};'
              f' travel_gt_100ms={long}/{len(usable)} ({number(share(long,len(usable)))})')
    o = sum(c.blind[0] for c in shifted)
    e = sum(c.blind[1] for c in shifted)
    p = poisson_tail(o, e) if shifted else None
    print(f'mutually blind: O={o} E={number(e)} poisson_tail={number(p)}'
          f' anticipation={"yes" if o >= 5 and p < .01 else "no"}')
    if primary:
        middle = median(c.travel for c in primary)
        print(f'near/far cutoff_m={number(middle*SPEED)} equal={sum(c.travel == middle for c in primary)}')
        for name, subset in (('near', [c for c in primary if c.travel < middle]),
                             ('far', [c for c in primary if c.travel > middle])):
            totals = aggregate(subset)
            print(f'  {name}: n={len(subset)} O={totals[1]} E={number(totals[4])}'
                  f' O/E={number(share(totals[1],totals[4]))}')
    else:
        print('near/far: no own-tag comparison-2 eligible calls')


def reply(instruments, rows, keys, development, withheld):
    by_view = defaultdict(list)
    for instrument in instruments:
        for metric, calls in cues(instrument, rows, withheld).items():
            by_view[metric].extend(calls)
    dates = sorted({key[0] for key in keys})
    dirs = [(x, y) for _, a, b in keys for x, y in ((a, b), (b, a))]
    for own, comp in ((True, 1), (True, 0), (False, 1), (False, 0)):
        calls = by_view[own, comp]
        print(f'{"own-tag" if own else "single-tag"} comparison={comp+1}')
        pooled = score(calls, 'pooled', pooled=True)
        by_date = [score([c for c in calls if c.pair[0] == d], d) for d in dates]
        for x, y in dirs:
            score([c for c in calls if c.direction == (x,y)], f'{x}->{y}')
        for d in dates:
            score([c for c in calls if c.pair[0] != d], f'without {d}')
        if development and own and comp == 1:
            expected, oe, (lo, hi, _) = pooled
            enough = [value for e, value, _ in by_date if e >= 5]
            if not instruments:
                verdict = 'failed instrument'
            elif expected < 15 or len(enough) < 2:
                verdict = 'no verdict, too few cases'
            elif hi is not None and hi < 1 and all(r < 1 for r in enough):
                verdict = 'hold back supported on these pairs'
            elif oe >= 1 or (lo is not None and lo > .61):
                verdict = 'hold back fails on these pairs'
            else:
                verdict = 'inconclusive'
            print(f'development verdict: {verdict}')
    masking(by_view[True, 1])
    secondary(instruments, by_view[True, 0], by_view[True, 1])


def test():
    def row(t, focal, i=0):
        return Row('test', t, 4, (.1 + i*.005, .2, .3), focal)

    a, b = [row(t, 1, i) for i, t in enumerate([0, 10, 20, 30, 40])], [
        row(t, 0, i) for i, t in enumerate([100, 113, 120, 139, 152])]
    k, count, v, hits, size = matches(a, b, 100)
    assert (k, count, v, size) == (0, 5, 0, 3) and [r.t for r, _, _ in hits] == [0, 20, 10]
    assert matches(a[:1], [b[0], row(103, 0)], 100)[3] == []
    assert matches(a[:1], [b[0], row(103.001, 0)], 100)[3] == [(a[0], b[0], 'A')]
    assert matches(a[:1], [row(t, 0) for t in (4000, 400, 7600)], 4000, hour=True)[0] == 0
    assert matches(a[:1], [row(t, 0) for t in (400, 7600)], 4000, hour=True)[0] == -1
    assert matches(a[:1], [row(t, 0) for t in (4000, 7600, 7608)], 4000, hour=True)[:3] == (1, 2, 0)
    slope, intercept, travel = .001, 10, .125
    left, right = [], []
    for i in range(12):
        t = i * 30 + 1
        for direction, start in ((1, t), (-1, t+2)):
            signature = int(direction == -1)
            left.append(row(start, int(direction == 1), signature))
            right.append(row(start + intercept + slope*start + direction*travel, signature, signature))
    _, _, _, hits, _ = matches(left, right, 10)
    anchors = make_anchors(hits)
    assert len(anchors) == 12 and all(math.isclose(anchor[2], .124) for anchor in anchors)
    a0, b0 = theil_sen(anchors)
    assert math.isclose(a0, intercept) and math.isclose(b0, slope)
    outlier = [(0, 0, 0, None), (1, 1, 0, None), (2, 2, 0, None), (3, 6, 0, None)]
    assert held_out_errors(outlier) == [1.5, 1, 2, 3]
    assert all(math.isclose(b.t-a.t-(a0+b0*a.t), travel if label == 'A' else -travel)
               for a, b, label in hits)
    assert math.isclose(emission(50, (a0,b0), True) + travel, 60.175)
    assert math.isclose(emission(60.05, (a0,b0), False) + travel, 50.125)
    file_spans = [(45, 55, (a0,b0))]
    assert local_clock(60.05, (0,0), file_spans, False) == (a0,b0)
    assert local_clock(55.01, (0,0), file_spans, True) == (0,0)
    fixes = [(0, .125), (120, .25), (400, .5)]
    assert travel_at(fixes, [0, 120, 400], 60) == .1875
    assert travel_at(fixes, [0, 120, 400], 240) == .25
    assert travel_at(fixes, [0, 120, 400], 241) is None
    span = (0, 100, 'test')
    assert valid_shifts([13], span, 10, 0) == [2, 1, 0, *range(18,31)]
    assert valid_shifts([13], span, 10, 1) == [10-s/4 for s in range(20,41)]
    assert valid_shifts([10, 20, 30], span, 11, 1) == [
        t/4 for lo in (82, 122) for t in range(lo, lo+5)
    ]
    assert 95 in valid_shifts([], span, 87, 0) and 96 not in valid_shifts([], span, 87, 0)
    assert response([1, 1.25, 3, 6], 1) == (1, 1, 1)
    assert response([1.25], 1) == (1, 0, 0)
    assert abs(poisson_tail(2, 1) - (1-2/math.e)) < 1e-15
    a_caller, a_conflict, b_conflict = row(40, 1), row(38, 1), row(41, 1)
    test_rows = {'A': [row(0, 0), a_conflict, a_caller, row(90, 0)],
                 'B': [row(0, 0), b_conflict, row(90, 0)]}
    instrument = Instrument(('test', 'A', 'B'), (0, 0), {},
                            [(a_conflict, b_conflict, 'conflict')], [(40, 0)], [])
    baseline = cues(instrument, test_rows)[True, 0]
    assert len(baseline) == 3 and next(c for c in baseline if c.row is a_caller).observed[1] == 1
    sensitivity = cues(instrument, test_rows, {a_conflict, b_conflict})[True, 0]
    assert len(sensitivity) == 1 and sensitivity[0].row is a_caller and sensitivity[0].observed[1] == 0
    print('synthetic checks: passed')


def main():
    global DATA
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data_dir', type=Path, nargs='?', help='directory with S19A/, S01/ and S06/ (not needed for --test)')
    mode = parser.add_mutually_exclusive_group(required=True)
    for name in ('test', 'step1', 'dev', 'f04'):
        mode.add_argument(f'--{name}', action='store_true')
    parser.add_argument('--hour', action='store_true',
                        help='Amendment A: choose the nominal from the 0, -1, or +1 hour offsets')
    parser.add_argument('--review', action='store_true',
                        help='report held-out clock accuracy and rerun replies without conflict copies')
    args = parser.parse_args()
    if args.review and (args.test or args.step1):
        parser.error('--review requires --dev or --f04')
    if args.test:
        if args.hour:
            parser.error('--hour requires --step1, --dev, or --f04')
        test()
        return
    if args.data_dir is None:
        parser.error('DATA_DIR is required unless using --test')
    DATA = args.data_dir
    paths = verified_inputs()
    if args.hour:
        print('Amendment A: nominal = TagOn(A) - TagOn(B) + k*3600 s')
    keys = DEV + F04 if args.step1 else F04 if args.f04 else DEV
    tags = {tag for _, a, b in keys for tag in (a,b)}
    rows, onsets = csv_rows(paths[RETAGGED], tags)
    dialogues, _ = csv_rows(paths[DIALOGUES])
    instruments = []
    for key in keys:
        instrument = step1(key, rows, onsets, paths, args.hour)
        for tag in key[1:]:
            agreement(tag, rows[tag], dialogues)
        if instrument is not None:
            instruments.append(instrument)
    if not args.step1:
        withheld = review_checks(instruments) if args.review else frozenset()
        reply(instruments, rows, keys, development=args.dev and not args.review, withheld=withheld)


if __name__ == '__main__':
    main()
