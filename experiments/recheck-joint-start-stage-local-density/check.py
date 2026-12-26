"""Independent primary recount using integer times and a periodic integral."""
import csv
import hashlib
import math
import random
import sys
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

PIN = ('17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
       'faf61709c988ef26cd5a9019e7b5c36bb6b00c11999d3c6b68fd3c67c4316ae7',
       'a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee')
TAGS = {'sw061b': '2015-03-02', 'sw085a': '2015-03-26', 'sw090a': '2015-03-31',
        'sw091a': '2015-04-01', 'sw100b': '2015-04-10', 'sw103a': '2016-04-12', 'sw134a': '2016-05-13'}
CLOSE_DATES = {'2015-03-31', '2015-04-01'}
S = 10 ** 21
HALF = 15 * S // 100


def ticks(value):
    raw = Decimal(value) * S
    value = int(raw)
    if value != raw:
        raise ValueError('input time is finer than integer clock')
    return value


def read(file_name, digest):
    path = Path(file_name)
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f'checksum mismatch: {path.name}')
    with path.open(encoding='utf-8-sig', newline='') as source:
        return list(csv.DictReader(source))


def recode(tag):
    return tag[:2] + tag[5:]


def prep_marks(raw, tag):
    wear, other = [], []
    for index, r in enumerate(raw, 2):
        if r['Tag'] != tag or not r['Focal'].strip():
            continue
        n = int(float(r['nClicks']))
        start = ticks(r['TsTo'])
        train = [start]
        gaps = []
        for j in range(1, min(n, 41)):
            gap = ticks(r[f'ICI{j}'] or '0')
            if gap <= 0:
                break
            gaps.append(gap)
            train.append(train[-1] + gap)
        is_wear = Decimal(r['Focal']) == 1
        label = 'w' if is_wear else 'o' + r['Whale']
        (wear if is_wear else other).append((start, label, index, r['REC'], n, train, gaps))
    surviving = list(wear)
    for row in other:
        start, _, _, _, n, train, gaps = row
        for w in wear:
            if any(abs(a - b) <= S // 1000 for a in train for b in w[5]):
                break
            if abs(w[0] - start) <= 2 * S and w[4] == n and len(gaps) == len(w[6]):
                if all(abs(a - b) <= S // 100 for a, b in zip(gaps, w[6])):
                    break
        else:
            surviving.append(row)
    return sorted(surviving, key=lambda x: x[:3])


def same_rec(marked):
    runs = []
    for row in marked:
        if not runs or runs[-1][0][3] != row[3]:
            runs.append([])
        runs[-1].append(row)
    return runs


def make_stretches(marks):
    if not marks:
        return
    boundaries = [0]
    end = marks[0][5][-1]
    for i, row in enumerate(marks[1:], 1):
        if row[0] > end + 30 * S:
            boundaries.append(i)
            end = row[5][-1]
        else:
            end = max(end, row[5][-1])
    for i, j in zip(boundaries, boundaries[1:] + [len(marks)]):
        stretch = marks[i:j]
        wearers = sum(r[1] == 'w' for r in stretch)
        if wearers >= 2 and len(stretch) - wearers >= 2 and max(r[5][-1] for r in stretch) - stretch[0][0] >= 25 * S:
            yield stretch


def continuous(start_end):
    lo = hi = None
    for start, end in sorted(start_end):
        if hi is not None and start != hi:
            yield lo, hi
            lo = None
        if lo is None:
            lo = start
        hi = end
    if lo is not None:
        yield lo, hi


def first_order_integral(x, period, width):
    cycles, partial = divmod(x, period)
    return cycles * width + min(partial, width)


def expected_wide(w, o, span, lower=-HALF, upper=HALF):
    origin = w + lower - o
    width = upper - lower
    return sum(first_order_integral(end * S - origin, span, width) - first_order_integral(begin * S - origin, span, width)
               for begin, end in ((-10, -2), (2, 10)))


def integrate(wear, other, length):
    observed = local = wide = 0
    for w in wear:
        for o in other:
            observed += w - HALF <= o < w + HALF
            whole_second = o - o % S
            local += max(0, min(S, w + HALF - whole_second) - max(0, w - HALF - whole_second))
            wide += expected_wide(w, o, length)
    return observed, local, wide


def accumulate(raw, phase_records, dep_records, bands=None):
    results = defaultdict(lambda: [0, 0, 0, 0, 0, 0, 0])
    for tag, day in TAGS.items():
        p = next(r for r in dep_records if recode(r['tag']) == tag)
        on, off = ticks(p['on_whale_s']), ticks(p['off_whale_s'])
        marks = prep_marks(raw, tag)
        tag_phases = [r for r in phase_records if recode(r['tag']) == tag]
        for phase in ('descent', 'surface', 'shallow', 'ascent'):
            intervals = list(continuous((ticks(r['start_s']), ticks(r['end_s'])) for r in tag_phases if r['phase'] == phase))
            for stretch in make_stretches(marks):
                for rec in same_rec(stretch):
                    if not rec[0][3].strip():
                        continue
                    rec_end = max(r[5][-1] for r in rec)
                    for left, right in intervals:
                        first = max(on, rec[0][0], left)
                        last = min(off, rec_end, right)
                        first += (-first) % S
                        last -= last % S
                        if first >= last:
                            continue
                        w = [r[0] for r in rec if r[1] == 'w' and first + HALF <= r[0] <= last - HALF]
                        o = [r[0] for r in rec if r[1] != 'w' and first <= r[0] < last]
                        if not (w and o):
                            continue
                        observed, local, wide = integrate(w, o, last - first)
                        if bands is not None:
                            for lo, hi in bands:
                                collect_band(bands[lo, hi][day, phase == 'descent'], lo, hi, w, o, first, last)
                        bucket = results[day, phase == 'descent']
                        additions = (observed, local, wide, len(w), len(o), 1, (last - first) // S)
                        for i, value in enumerate(additions):
                            bucket[i] += value
    return results


def collect_band(bucket, lo, hi, wear, other, first, last):
    for w in wear:
        for a, b in ((-hi, -lo), (lo, hi)) if lo else ((-hi, hi),):
            left, right = max(first, w + a), min(last, w + b)
            if left >= right:
                continue
            for o in other:
                bucket[0] += left <= o < right
                bucket[1] += expected_wide(w, o, last - first, left - w, right - w)


def fit(rows, col):
    target = sum(d[0] for d, _ in rows)
    count = sum(d[0] + r[0] for d, r in rows)
    if not count:
        return math.nan
    if target in (0, count):
        return math.inf if target else 0.0
    denominators = [(d[0] + r[0], r[col] / d[col]) for d, r in rows]
    lo, hi = 0.0, 1.0
    while sum(total * hi / (rate + hi) for total, rate in denominators) < target:
        hi *= 2
    for _ in range(72):
        mid = (lo + hi) / 2
        if sum(total * mid / (rate + mid) for total, rate in denominators) < target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def bootstrapped(pairs, group):
    randomizer = random.Random(2821063)
    storage = [[], [], []]
    for _ in range(10000):
        data = [pairs[day] for group_id in randomizer.choices(range(len(group)), k=len(group)) for day in group[group_id]]
        l, w = fit(data, 1), fit(data, 2)
        log_change = math.log(l / w) if 0 < l < math.inf and 0 < w < math.inf else math.nan
        for target, value in zip(storage, (l, w, log_change)):
            if not math.isnan(value):
                target.append(value)
    for values in storage:
        n = len(values)
        values.sort()
        yield ((values[(n + 39) // 40 - 1], values[(39 * n + 39) // 40 - 1]) if n >= 9500 else (math.nan, math.nan), 10000 - n)


def main(paths):
    distance = '--distance-bands' in paths
    paths = [p for p in paths if p != '--distance-bands']
    if len(paths) != 3:
        raise SystemExit('usage: check.py RETAG BOUTS DEPLOYMENTS')
    limits = [('0', '.15'), ('.15', '.30'), ('.30', '.50'), ('.50', '1'), ('.15', '1')]
    bands = {(ticks(a), ticks(b)): defaultdict(lambda: [0, 0]) for a, b in limits} if distance else None
    panel = accumulate(*(read(path, pin) for path, pin in zip(paths, PIN)), bands=bands)
    dates = sorted({day for day, _ in panel})
    common = {day: (panel[day, True], panel[day, False]) for day in dates
              if all(panel[day, phase][col] for phase in (False, True) for col in (1, 2))}
    for (day, descent), (o, local, wide, w, other, n, sec) in sorted(panel.items()):
        if n:
            print(day, 'descent' if descent else 'rest', o, f'{local / S:.9f}', f'{wide / (16 * S):.9f}', w, other, n, sec)
    for j, phase in enumerate(('descent', 'rest')):
        o, local, wide, w, other, n, sec = (sum(r[j][k] for r in common.values()) for k in range(7))
        print('common', phase, o, f'{local / S:.9f}', f'{wide / (16 * S):.9f}', w, other, n, sec)
    groups = []
    for day in common:
        if day in CLOSE_DATES and groups and groups[-1][-1] in CLOSE_DATES:
            groups[-1].append(day)
        else:
            groups.append([day])
    if distance:
        print('distance band: descent observed / expected; rest observed / expected; within-date ratio [95%]')
        for (lo, hi), results in zip(limits, bands.values()):
            matched = {day: tuple([*results[day, phase], results[day, phase][1]] for phase in (True, False)) for day in common}
            data = list(matched.values())
            reported = [f'{sum(pair[j][0] for pair in data)} / {Decimal(sum(pair[j][1] for pair in data)) / (16 * S):.6f}' for j in (0, 1)]
            (low, high), undefined = next(bootstrapped(matched, groups))
            print(f'{lo}–{hi}: {reported[0]}; {reported[1]}; {fit(data, 1):.6f} [{low:.6f}, {high:.6f}] | undefined {undefined}')
        return
    data = list(common.values())
    local, wide = fit(data, 1), fit(data, 2)
    retained = math.log(local) / math.log(wide) if 0 < local < math.inf and 1 < wide < math.inf else math.nan
    intervals = list(bootstrapped(common, groups))
    leave_out = [fit([value for day, value in common.items() if day not in grouping], 1) for grouping in groups]
    by_phase = [sum(row[j][0] for row in data) for j in range(2)]
    verdict = 'UNRESOLVED'
    if len(groups) >= 4 and sum(by_phase) >= 20 and min(by_phase) >= 5 and wide >= 1.5:
        if local <= 1.25 and intervals[2][0][1] < 0:
            verdict = 'ATTENUATION_SUPPORTED'
        elif local >= 1.5 and retained >= 0.5 and intervals[0][0][0] > 1 and all(v > 1 for v in leave_out if not math.isnan(v)):
            verdict = 'ATTENUATION_PREDICTION_FAILS'
    print(f'local={local:.6f} wide={wide:.6f} log_delta={math.log(local / wide):.6f} retained={retained:.6f}')
    for name, ((left, right), undefined) in zip(('local', 'wide', 'log_delta'), intervals):
        print(f'bootstrap {name}: {left:.6f} {right:.6f} | undefined {undefined}')
    for group, value in zip(groups, leave_out):
        print(f"leave out {','.join(group)}: local={value:.6f}")
    print(f'primary | {verdict} | {len(common)} days | {len(groups)} blocks')


if __name__ == '__main__':
    main(sys.argv[1:])
