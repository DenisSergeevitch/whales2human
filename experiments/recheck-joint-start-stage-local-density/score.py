"""Frozen T-2821 local-density reanalysis. See plan.md for definitions."""
import argparse
import csv
import hashlib
import json
import math
import random
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date
from decimal import Decimal as D, ROUND_FLOOR
from itertools import groupby
from pathlib import Path

PINS = (
    '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
    'faf61709c988ef26cd5a9019e7b5c36bb6b00c11999d3c6b68fd3c67c4316ae7',
    'a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee',
)
DATES = dict(zip('sw061b sw085a sw090a sw091a sw100b sw103a sw134a'.split(),
                 '2015-03-02 2015-03-26 2015-03-31 2015-04-01 2015-04-10 2016-04-12 2016-05-13'.split()))
PHASES = {'descent', 'surface', 'shallow', 'ascent'}
W = D('.15')
ZERO = D(0)


@dataclass(frozen=True)
class Mark:
    row: int
    start: D
    voice: str
    rec: str
    n: int
    gaps: tuple
    clicks: tuple

    @property
    def end(self):
        return self.clicks[-1]


def rows(path, pin):
    if hashlib.sha256(path.read_bytes()).hexdigest() != pin:
        raise ValueError(f'wrong SHA-256 for {path.name}')
    with path.open(encoding='utf-8-sig', newline='') as source:
        return list(csv.DictReader(source))


def parse(records):
    by_tag = defaultdict(list)
    for i, record in enumerate(records, 2):
        tag = record['Tag']
        if tag not in DATES or not record['Focal'].strip():
            continue
        start = D(record['TsTo'])
        voice = 'w' if D(record['Focal']) == 1 else 'o' + record['Whale']
        n = int(D(record['nClicks']))
        gaps, clicks = [], [start]
        for k in range(1, min(n - 1, 40) + 1):
            gap = D(record[f'ICI{k}'] or '0')
            if gap <= 0:
                break
            gaps.append(gap)
            clicks.append(clicks[-1] + gap)
        by_tag[tag].append(Mark(i, start, voice, record['REC'], n, tuple(gaps), tuple(clicks)))
    return by_tag


def screened(marks):
    from bisect import bisect_left
    wear = [mark for mark in marks if mark.voice == 'w']
    wear_clicks = sorted(click for mark in wear for click in mark.clicks)
    by_shape = defaultdict(list)
    for mark in wear:
        by_shape[mark.n, len(mark.gaps)].append(mark)
    out = []
    for mark in marks:
        if mark.voice != 'w':
            shared = False
            for click in mark.clicks:
                i = bisect_left(wear_clicks, click - D('.001'))
                if i < len(wear_clicks) and wear_clicks[i] <= click + D('.001'):
                    shared = True
                    break
            copied = any(abs(mark.start - w.start) <= 2 and
                         all(abs(a - b) <= D('.01') for a, b in zip(mark.gaps, w.gaps))
                         for w in by_shape[mark.n, len(mark.gaps)])
            if shared or copied:
                continue
        out.append(mark)
    return sorted(out, key=lambda mark: (mark.start, mark.voice, mark.row))


def stretches(marks):
    groups = []
    for mark in marks:
        if groups and mark.start <= groups[-1][1] + 30:
            groups[-1][0].append(mark)
            groups[-1][1] = max(groups[-1][1], mark.end)
        else:
            groups.append([[mark], mark.end])
    for group, end in groups:
        wearer_count = sum(mark.voice == 'w' for mark in group)
        if end - group[0].start >= 25 and wearer_count >= 2 and len(group) - wearer_count >= 2:
            yield group


def short_tag(long_tag):
    return 'sw' + long_tag.split('_')[1]


def phase_runs(records):
    by_tag = defaultdict(list)
    for record in records:
        by_tag[short_tag(record['tag'])].append((D(record['start_s']), D(record['end_s']), record['phase']))
    for tag, intervals in by_tag.items():
        merged = []
        for start, end, phase in sorted(intervals):
            if merged and merged[-1][1:] == (start, phase):
                merged[-1] = (merged[-1][0], end, phase)
            else:
                merged.append((start, end, phase))
        by_tag[tag] = merged
    return by_tag


def attachment(records):
    return {short_tag(r['tag']): (D(r['on_whale_s']), D(r['off_whale_s'])) for r in records
            if r['on_whale_s'] and r['off_whale_s']}


def floor(number):
    return int(number.to_integral_value(rounding=ROUND_FLOOR))


def overlap(a, b, c, d):
    return max(ZERO, min(b, d) - max(a, c))


def shifted_mass(wearer, other, span, lower=-W, upper=W):
    start = wearer - other + lower
    stop = wearer - other + upper
    first = -floor((stop + 10) / span)
    last = floor((10 - start) / span)
    return sum(overlap(start + k * span, stop + k * span, D(a), D(b))
               for k in range(first, last + 1) for a, b in ((-10, -2), (2, 10))) / D(16)


def accumulate(groups, phases, attached, offset=ZERO, under=False, omit=None, detail=False, bands=None):
    totals = defaultdict(lambda: [0, ZERO, ZERO, 0, 0, 0, 0, 0, 0])
    exclusions = defaultdict(Counter)
    locations = []
    for tag, tag_stretches in groups.items():
        if tag == omit or tag not in attached:
            continue
        day = DATES[tag]
        on, off = attached[tag]
        for number, stretch in enumerate(tag_stretches):
            if omit == (tag, number):
                continue
            for rec, mark_stream in groupby(stretch, lambda mark: mark.rec):
                marks = list(mark_stream)
                if not rec.strip():
                    exclusions[tag]['blank_rec_rows'] += len(marks)
                    continue
                retained = set()
                first, last = marks[0].start, max(mark.end for mark in marks)
                for phase_start, phase_end, phase in phases[tag]:
                    if phase not in PHASES or (under and phase == 'surface'):
                        continue
                    left = max(first, on, phase_start)
                    right = min(last, off, phase_end)
                    if right <= left:
                        continue
                    left = offset - floor(offset - left)
                    right = offset + floor(right - offset)
                    if right <= left:
                        continue
                    wear = [m for m in marks if m.voice == 'w' and left <= m.start - W and m.start + W <= right]
                    other = [m for m in marks if m.voice != 'w' and left <= m.start < right]
                    if not wear or not other:
                        continue
                    retained.update(m.row for m in wear + other)
                    key = day, phase == 'descent'
                    cell_counts = Counter(floor(mark.start - offset) for mark in other)
                    group = totals[key]
                    group[3] += len(wear)
                    group[4] += len(other)
                    group[5] += 1
                    group[6] += int(right - left)
                    for w in wear:
                        start, stop = w.start - W, w.start + W
                        count = 0
                        for o in other:
                            if start <= o.start < stop:
                                group[7 if o.start < w.start else 8] += 1
                                count += 1
                                if detail:
                                    locations.append((day, number, phase, w.row, o.row, 'pair'))
                            if bands is not None:
                                for low, high in BANDS:
                                    observed, expected = 0, ZERO
                                    for a, b in ((-high, -low), (low, high)) if low else ((-high, high),):
                                        lower, upper = max(a, left - w.start), min(b, right - w.start)
                                        if upper > lower:
                                            observed += lower <= o.start - w.start < upper
                                            expected += shifted_mass(w.start, o.start, right - left, lower, upper)
                                    bucket = bands[low, high][key]
                                    bucket[0] += observed
                                    bucket[1] += expected
                            group[2] += shifted_mass(w.start, o.start, right - left)
                        group[0] += count
                        if detail and count == 0:
                            locations.append((day, number, phase, w.row, None, 'zero_near_marks'))
                        for k in range(floor(start - offset), floor(stop - offset) + 1):
                            group[1] += cell_counts[k] * overlap(start, stop, offset + k, offset + k + 1)
                exclusions[tag]['outside_paired_cell_support'] += len(set(m.row for m in marks) - retained)
    return totals, exclusions, locations


def fit(panels, comparator):
    obs = sum(down[0] for down, _ in panels)
    total = sum(down[0] + rest[0] for down, rest in panels)
    if not total:
        return math.nan
    if obs == 0 or obs == total:
        return 0.0 if obs == 0 else math.inf
    records = [(down[0] + rest[0], float(rest[comparator] / down[comparator])) for down, rest in panels]
    low, high = -40., 40.
    for _ in range(45):
        middle = (high + low) / 2
        expected = sum(n / (1 + ratio * math.exp(-middle)) for n, ratio in records)
        if expected < obs:
            low = middle
        else:
            high = middle
    return math.exp((low + high) / 2)


def blocks(dates):
    out = []
    for day in sorted(dates):
        if not out or (date.fromisoformat(day) - date.fromisoformat(out[-1][-1])).days > 3:
            out.append([])
        out[-1].append(day)
    return out


def log_difference(local, wide):
    if not (0 < local < math.inf and 0 < wide < math.inf):
        return math.nan
    return math.log(local) - math.log(wide)


def bootstrap(panels, grouped):
    rng = random.Random(2821063)
    draws = [[], [], []]
    for _ in range(10_000):
        sample = [panels[day] for block in rng.choices(grouped, k=len(grouped)) for day in block]
        local, wide = fit(sample, 1), fit(sample, 2)
        for values, value in zip(draws, (local, wide, log_difference(local, wide))):
            if not math.isnan(value):
                values.append(value)
    intervals = []
    for values in draws:
        values.sort()
        n = len(values)
        ends = (values[math.ceil(.025 * n) - 1], values[math.ceil(.975 * n) - 1]) if n >= 9500 else (math.nan,) * 2
        intervals.append((*ends, 10000 - n))
    return intervals


def assess(totals):
    panels = {day: (totals[day, True], totals[day, False]) for day in DATES.values()
              if all(totals[day, phase][j] > 0 for phase in (False, True) for j in (1, 2))}
    if not panels:
        return panels, [], (math.nan,) * 4, [], [], 'UNRESOLVED'
    grouped = blocks(panels)
    values = list(panels.values())
    local, wide = fit(values, 1), fit(values, 2)
    difference = log_difference(local, wide)
    retention = math.log(local) / math.log(wide) if 0 < local < math.inf and 1 < wide < math.inf else math.nan
    intervals = bootstrap(panels, grouped)
    drops = [(group, fit([p for day, p in panels.items() if day not in group], 1)) for group in grouped]
    down, rest = (sum(p[j][0] for p in values) for j in (0, 1))
    verdict = 'UNRESOLVED'
    if len(grouped) >= 4 and down + rest >= 20 and min(down, rest) >= 5 and wide >= 1.5:
        if local <= 1.25 and intervals[2][1] < 0:
            verdict = 'ATTENUATION_SUPPORTED'
        elif local >= 1.5 and retention >= 0.5 and intervals[0][0] > 1 and all(est > 1 for _, est in drops if not math.isnan(est)):
            verdict = 'ATTENUATION_PREDICTION_FAILS'
    return panels, grouped, (local, wide, difference, retention), intervals, drops, verdict


def report(label, totals, exclude, assessment):
    panels, grouped, (local, wide, difference, retention), intervals, drops, verdict = assessment
    print(f'\n{label} | {verdict} | {len(panels)} days | {len(grouped)} blocks')
    print('date phase observed expected_local expected_wide wearer other segments seconds earlier later_or_tied')
    for (day, down), numbers in sorted(totals.items()):
        if numbers[5]:
            print(day, 'descent' if down else 'rest', numbers[0], *(f'{v:.9f}' for v in numbers[1:3]), *numbers[3:])
    for index, phase in enumerate(('descent', 'rest')):
        counts = [sum(pair[index][j] for pair in panels.values()) for j in range(9)]
        print('common', phase, counts[0], *(f'{v:.9f}' for v in counts[1:3]), *counts[3:])
    print('no shared expected support:', ', '.join(day for day in DATES.values() if day not in panels) or 'none')
    print(f'local={local:.6f} wide={wide:.6f} log_delta={difference:.6f} retained={retention:.6f}')
    for name, (low, high, undefined) in zip(('local', 'wide', 'log_delta'), intervals):
        print(f'bootstrap {name}: {low:.6f} {high:.6f} | undefined {undefined}')
    for days, estimate in drops:
        print(f"leave out {','.join(days)}: local={estimate:.6f}")
    for tag, reasons in sorted(exclude.items()):
        print('exclusions', tag, dict(reasons))


BANDS = [(D(a), D(b)) for a, b in (('0', '.15'), ('.15', '.30'), ('.30', '.50'), ('.50', '1'), ('.15', '1'))]


def report_bands(bands, common):
    print('distance band: descent observed / expected; rest observed / expected; within-date ratio [95%]')
    for (lo, hi), results in bands.items():
        panels = {day: (results[day, True], results[day, False]) for day in common}
        values = list(panels.values())
        summary = [' / '.join((str(sum(row[j][0] for row in values)),
                               f'{sum(row[j][1] for row in values):.6f}')) for j in (0, 1)]
        # The repeated column lets the frozen bootstrap compute the wide estimate here.
        paired = {day: tuple([*row, row[1]] for row in pair) for day, pair in panels.items()}
        low, high, undefined = bootstrap(paired, blocks(paired))[0]
        print(f'{lo}–{hi}: {summary[0]}; {summary[1]}; {fit(values, 1):.6f} [{low:.6f}, {high:.6f}] | undefined {undefined}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('retag', type=Path)
    parser.add_argument('bouts', type=Path)
    parser.add_argument('deployments', type=Path)
    parser.add_argument('--distance-bands', action='store_true')
    parser.add_argument('--private-locators', type=Path)
    args = parser.parse_args()
    data, phase_data, attachment_data = (rows(path, pin) for path, pin in zip((args.retag, args.bouts, args.deployments), PINS))
    original = parse(data)
    groups = {}
    for tag, values in original.items():
        kept = screened(values)
        groups[tag] = list(stretches(kept))
        print('input', tag, 'usable_rows', len(values), 'screened_rows', len(values) - len(kept),
              'stretches', len(groups[tag]), 'stretch_rows', sum(map(len, groups[tag])))
    phases, attached = phase_runs(phase_data), attachment(attachment_data)
    if args.distance_bands:
        bands = {band: defaultdict(lambda: [0, ZERO]) for band in BANDS}
        totals, _, _ = accumulate(groups, phases, attached, bands=bands)
        common, *_ = assess(totals)
        report_bands(bands, common)
        return
    for label, settings in (
        ('primary', {}), ('half-second origin', {'offset': D('.5')}), ('underwater', {'under': True}),
        ('omit sw091a', {'omit': 'sw091a'}), ('omit sw090a stretch 11', {'omit': ('sw090a', 11)}),
        ('omit 2015-03-02', {'omit': 'sw061b'}),
    ):
        totals, exclusions, locators = accumulate(groups, phases, attached, detail=label == 'primary' and bool(args.private_locators), **settings)
        report(label, totals, exclusions, assess(totals))
        if label == 'primary' and args.private_locators:
            args.private_locators.write_text(json.dumps(locators, indent=1) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
