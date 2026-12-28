"""T-3377. A warning about detectable returns on a single channel."""
import argparse
import csv
import hashlib
from collections import Counter
from datetime import date
from pathlib import Path
from typing import NamedTuple

import numpy as np

HERE = Path(__file__).resolve().parent
N = 60000


class History(NamedTuple):
    d: int
    gap: int
    regular: bool
    level: float
    noise: float
    fade: bool


def detect(x):
    from scipy.ndimage import maximum_filter1d

    frames = x.reshape(-1, 16)
    power = np.sum(abs(np.fft.rfft(frames, axis=1)[:, 4:8])**2, axis=1)
    db = 10 * np.log10(np.maximum(power, 1e-24))
    blocks = db.reshape(-1, 500)
    previous = np.hstack((blocks[:-2], blocks[1:-1]))
    background = np.repeat(np.median(previous, axis=1), 500)
    rel = db[1000:] - background
    top = maximum_filter1d(db[1000:], 101)
    candidates = np.flatnonzero((db[1000:] == top) & (rel >= 6)) + 1000
    peaks = [int(i) for i in candidates if 1050 <= i < len(db) - 50
             and np.count_nonzero(db[i-50:i+51] == db[i]) == 1]
    strong = [i for i in peaks if rel[i-1000] >= 9]
    levels = {i: (float(rel[i-1000]), float(background[i-1000])) for i in strong}
    return strong, peaks, levels, (np.abs(frames) >= .98).any(axis=1)


def histories(strong, levels, clipped, counts):
    counts['marks'] += len(strong)
    for a, b, c, d in zip(strong, strong[1:], strong[2:], strong[3:]):
        counts['quartets'] += 1
        if clipped[a:d+51].any():
            counts['clipped'] += 1
            continue
        lo, m, hi = sorted((b-a, c-b, d-c))
        if lo < 175 or hi > 500 or 4*hi > 5*lo:
            counts['irregular'] += 1
            continue
        if d + (23*m + 19)//20 + 50 >= N:
            counts['edge'] += 1
            continue
        level, noise = levels[d]
        fade = sum(levels[t][0] for t in (a, b, c))/3 - level >= 3
        counts['fade' if fade else 'control'] += 1
        yield History(d, m, 10*hi <= 11*lo, level, noise, fade)


def matches(rows):
    available = {r.d: r for r in rows if not r.fade}
    for a in rows:
        if not a.fade:
            continue
        options = [b for b in available.values()
                   if abs(a.d-b.d) >= 2500 and abs(a.level-b.level) <= 1.5
                   and abs(a.noise-b.noise) <= 3 and a.regular == b.regular
                   and 20*max(a.gap, b.gap) <= 23*min(a.gap, b.gap)]
        if options:
            b = min(options, key=lambda r: (abs(a.level-r.level), abs(a.gap-r.gap),
                                            abs(a.d-r.d), r.d))
            del available[b.d]
            yield a, b


def empty(row, peaks):
    return int(not any(17*row.gap <= 20*(t-row.d) <= 23*row.gap for t in peaks))


def write(path, rows):
    with path.open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def daily_row(day, counts, pairs):
    data = dict(day=day, week=date.fromisoformat(day).strftime('%G-W%V'))
    for field in 'files marks quartets clipped irregular edge fade control'.split():
        data[field] = counts[field]
    for view in ('main', 'weak', 'tight'):
        sample = [r for r in pairs if view != 'tight' or abs(r['a_level']-r['b_level']) <= .5]
        data[view] = len(sample)
        for side in 'ab':
            key = side + ('6' if view == 'weak' else '9')
            data[view + '_' + side] = sum(r[key] for r in sample)
    return data


def summarize(days):
    print('totals', {k: sum(x[k] for x in days) for k in list(days[0])[2:]})
    decision = {}
    for view in ('main', 'weak', 'tight'):
        rows = []
        for week in sorted({x['week'] for x in days}):
            group = [x for x in days if x['week'] == week]
            n = sum(x[view] for x in group)
            if n:
                rows.append([100 * sum(x[view+'_'+s] for x in group)/n for s in 'ab'])
        if len(rows) < 2:
            print(view, 'insufficient weeks', len(rows))
            if view == 'tight':
                decision[view] = bool(rows and sum(x[view] for x in days) >= 30
                                      and rows[0][0] > rows[0][1])
            else:
                decision[view] = False, False, False
            continue
        a, b = np.array(rows).T
        delta = a - b
        draws = np.random.default_rng(2644).choice(delta, (10000, len(delta)))
        low, high = np.quantile(draws.mean(axis=1), [.025, .975])
        omit = (delta.sum()-delta)/(len(delta)-1)
        print(view, len(rows), 'weeks', 'fade control excess CI omit',
              *[round(float(x), 5) for x in (a.mean(), b.mean(), delta.mean(), low, high,
                                               min(omit), max(omit))])
        total = sum(x[view] for x in days)
        if view == 'tight':
            decision[view] = bool(total >= 30 and delta.mean() > 0)
        else:
            decision[view] = (total >= 100 and len(rows) >= 10,
                              delta.mean() >= 5 and low > 0 and min(omit) > 0, high < 5)
    enough, above, below = decision['main']
    return enough, above and decision['tight'], below


def run(folder, extra, seen):
    import soundfile as sf

    with (HERE / ('extra.csv' if extra else 'inputs.csv')).open() as f:
        names = [row['file'] for row in csv.DictReader(f)]
    manifest = [line.split() for line in (HERE / ('extra.sha256' if extra else 'audio.sha256')).read_text().splitlines()]
    if names != [name for _, name in manifest] or len(set(names)) != (2048 if extra else 640):
        raise ValueError('Input list mismatch')
    days, cases = {}, []
    for digest, name in manifest:
        path = folder / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(name)
        x, rate = sf.read(path, frames=16*N)
        key = hashlib.sha256(x.tobytes()).digest()
        if x.shape != (16*N,) or rate != 8000:
            raise ValueError(name)
        if key in seen:
            raise ValueError(f'Duplicate decoded samples in {name} and {seen[key]}')
        seen[key] = name
        day = name.split('.')[2][:8]
        counts, pairs = days.setdefault(day, (Counter(), []))
        counts['files'] += 1
        strong, weak, levels, clipped = detect(x)
        rows = list(histories(strong, levels, clipped, counts))
        for a, b in matches(rows):
            case = dict(file=name)
            for side, r in zip('ab', (a, b)):
                case.update({side+'_'+k: v for k, v in r._asdict().items()})
                case[side+'9'], case[side+'6'] = empty(r, strong), empty(r, weak)
            cases.append(case)
            pairs.append(case)
    table = [daily_row(day, *days[day]) for day in sorted(days)]
    write(folder / 'dates.csv', table)
    if cases:
        write(folder / 'pairs.csv', cases)
    return table


def report(extra, dates=None):
    if dates is None:
        with (HERE / ('winter.csv' if extra else 'dates.csv')).open() as f:
            dates = [{k: v if k in ('day', 'week') else int(v) for k, v in row.items()}
                     for row in csv.DictReader(f)]
    split = 128 if extra else 80
    if len(dates) != 2*split or any(d['files'] != (8 if extra else 4) for d in dates):
        raise ValueError('Bad split')
    scores = [summarize(dates[:split]), summarize(dates[split:])]
    verdict = 'inconclusive'
    if all(r[0] for r in scores):
        if all(r[1] for r in scores):
            verdict = 'support'
        elif any(r[2] for r in scores):
            verdict = 'retire'
    print(verdict)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', nargs='?', type=Path, help='Omit for published counts')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--extra', action='store_true', help='Winter repeat alone')
    mode.add_argument('--both', action='store_true', help='Check first/ and winter/ together')
    args = parser.parse_args()
    if args.both:
        if args.folder is None:
            parser.error('--both needs the parent folder containing first/ and winter/')
        seen = {}
        for extra, subdir in [(False, 'first'), (True, 'winter')]:
            report(extra, run(args.folder / subdir, extra, seen))
        print(len(seen), 'distinct decoded excerpts')
    elif args.folder is not None:
        report(args.extra, run(args.folder, args.extra, {}))
    else:
        report(args.extra)
