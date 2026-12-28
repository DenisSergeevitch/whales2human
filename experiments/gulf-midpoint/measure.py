"""T-2644. Compare energy inside gaps, with one vote per paired UTC date."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
RATE = 197368
FIELDS = 'file a b c d kind left middle right score miss'.split()


def frames(path, digest, seen=None):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f'Prefix checksum mismatch for {path.name}')
    x, rate = sf.read(path, frames=75 * RATE)
    if rate != RATE or x.shape != (75 * RATE,) or not np.all(np.isfinite(x)):
        raise ValueError(f'Incomplete or unexpected stream in {path.name}')
    if seen is not None:
        key = hashlib.sha256(x).digest()
        if key in seen:
            raise ValueError(f'Duplicate decoded samples in {path.name} and {seen[key]}')
        seen[key] = path.name
    return x[:len(x) // 197 * 197].reshape(-1, 197)


def levels(samples):
    power = np.empty(len(samples))
    for start in range(0, len(samples), 4096):
        batch = samples[start:start + 4096]
        spectrum = np.fft.rfft(batch, axis=1)[:, 4:16]
        power[start:start + len(batch)] = np.sum(abs(spectrum)**2, axis=1)
    db = 10 * np.log10(np.maximum(power, 1e-24))
    return db - np.median(db)


def marks(db):
    peaks = []
    for i in np.flatnonzero(db >= 13):
        if 100 <= i < len(db) - 100:
            if db[i] > db[i - 100:i].max() and db[i] > db[i + 1:i + 101].max():
                peaks.append(int(i))
    return peaks


def cases(name, db, clipped, counts):
    peaks = marks(db)
    counts['files'] += 1
    counts['marks'] += len(peaks)
    counts['quartets'] += max(0, len(peaks) - 3)
    for a, b, c, d in zip(peaks, peaks[1:], peaks[2:], peaks[3:]):
        lo, hi = sorted((b - a, d - c))
        if clipped[a:d + 1].any():
            counts['clipped'] += 1
            continue
        if lo < 350 or hi > 950 or 5 * hi > 6 * lo:
            counts['flanks'] += 1
            continue
        # Ten times the ratio to the mean flank, compared as integers.
        gap, span = 20 * (c - b), lo + hi
        if 18 * span <= gap <= 22 * span:
            kind = 'double'
        elif 9 * span <= gap <= 11 * span:
            kind = 'ordinary'
        else:
            counts['ratio'] += 1
            continue
        counts[kind] += 1
        mid = (b + c) // 2
        left, middle, right = (db[i - 25:i + 26].max()
                               for i in (mid - 120, mid, mid + 120))
        score = middle - (left + right) / 2
        yield dict(zip(FIELDS, (name, a, b, c, d, kind, left, middle, right,
                                score, int(score <= 0)), strict=True))


def contrast(rows):
    stats = {}
    for kind in ('double', 'ordinary'):
        group = [r for r in rows if r['kind'] == kind]
        stats[kind] = len(group)
        stats[kind + '_miss'] = sum(r['miss'] for r in group)
        for key in ('left', 'middle', 'right', 'score'):
            stats[kind + '_' + key] = np.mean([r[key] for r in group]) if group else None
    stats['excess'] = None
    if stats['double'] and stats['ordinary']:
        stats['excess'] = stats['double_score'] - stats['ordinary_score']
    return stats


def summary(days):
    paired = [s for s in days if s['excess'] is not None]
    n = len(paired)
    n_double = sum(s['double'] for s in paired)
    print('paired dates', n, 'doubles', n_double,
          'ordinary', sum(s['ordinary'] for s in paired))
    if n < 2:
        return False, False, False
    diff = np.array([s['excess'] for s in paired])
    for k in ('double', 'ordinary'):
        print(k, 'mean left/middle/right/score',
              *(round(np.mean([s[k + '_' + v] for s in paired]), 5)
                for v in ('left', 'middle', 'right', 'score')))
    boot = np.random.default_rng(672).choice(diff, (10000, n)).mean(axis=1)
    lower, upper = np.quantile(boot, (.025, .975))
    omit = (diff.sum() - diff) / (n - 1)
    print(f'excess {diff.mean():.5f} CI {lower:.5f} {upper:.5f}'
          f' omit {omit.min():.5f} {omit.max():.5f}')
    return n >= 8 and n_double >= 25, lower > 0 and diff.mean() >= 1 and omit.min() > 0, upper < 1


def write(path, rows, fields):
    with path.open('w', newline='') as f:
        writer = csv.DictWriter(f, fields, lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def main(folder):
    if folder.is_relative_to(HERE.parents[1]):
        sys.exit('Use an external folder')
    with (HERE / 'inputs.csv').open() as f:
        files = [row['file'] for row in csv.DictReader(f)]
    hashes = [line.split() for line in (HERE / 'prefix.sha256').read_text().splitlines()]
    if files != [name for digest, name in hashes] or len(set(files)) != 160:
        raise ValueError('Manifest mismatch')
    daily = defaultdict(list)
    counts = defaultdict(Counter)
    seen = {}
    for digest, name in hashes:
        sensor, day = name.split('_')[3:5]
        samples = frames(folder / name, digest, seen)
        clipped = (np.abs(samples) >= .98).any(axis=1)
        daily[sensor, day].extend(cases(name, levels(samples), clipped, counts[sensor]))
    print(len(seen), 'distinct decoded excerpts')
    fields = 'files marks quartets clipped flanks ratio ordinary double'.split()
    write(folder / 'exclusions.csv',
          [dict(sensor=s, **{k: totals[k] for k in fields}) for s, totals in counts.items()],
          ['sensor', *fields])
    write(folder / 'cases.csv', [r for rows in daily.values() for r in rows], FIELDS)
    table = []
    decisions = []
    for sensor, totals in counts.items():
        print(sensor, totals)
        for view in ('all', 'guard'):
            days = []
            for (device, date), rows in daily.items():
                if sensor != device:
                    continue
                if view == 'guard':
                    rows = [r for r in rows if max(r['left'], r['middle'], r['right']) < 13]
                days.append(dict(sensor=sensor, date=date, view=view, **contrast(rows)))
            table.extend(days)
            print(view, end=' ')
            coverage, passed, failed = summary(days)
            if view == 'all':
                main_result = coverage, passed, failed
            else:
                guarded = [s['excess'] for s in days if s['excess'] is not None]
                decisions.append((*main_result, coverage and np.mean(guarded) > 0))
    write(folder / 'dates.csv', table, list(table[0]))
    verdict = 'inconclusive'
    if len(decisions) == 2 and all(row[0] for row in decisions):
        if any(row[2] for row in decisions):
            verdict = 'retire'
        elif all(row[1] and row[3] for row in decisions):
            verdict = 'support'
    print(verdict)


if __name__ == '__main__':
    main(Path(sys.argv[1]).resolve())
