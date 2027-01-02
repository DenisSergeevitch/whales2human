"""Compare #2222's pulse readings with #1857's trains in the exact middle files."""
import csv
from collections import Counter, defaultdict
from datetime import date
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
CLOSE = F('0.15')
MODES = ('main', 'unclipped', 'no-long-Blake', 'no-near', 'two-brackets')


def numeric(x):
    return None if x.lower() in ('nan', '', 'na') else F(x)


def fmt(x):
    return 'NA' if x is None else f'{float(x):.6f}'


def load():
    hashes = [line.split('|')[1:3] for line in (HERE / 'plan.md').read_text().splitlines()
              if '.csv |' in line]
    assert len(hashes) == 5
    for name, digest in hashes:
        raw = (HERE.parent / name.strip()).read_bytes()
        assert sha256(raw).hexdigest() == digest.strip(), name
        yield list(csv.DictReader(raw.decode().splitlines()))


def keyed(rows, key):
    table = {key(row): row for row in rows}
    assert len(table) == len(rows)
    return table


def inputs():
    days, files, trains, spacings, flags = load()
    recordings = keyed(files, lambda row: Path(row['path']).name)
    keyed(days, lambda row: row['primary_recording'])
    key = lambda row: (row['file'], row['train'])
    values = keyed([row for row in spacings if row['train']], key)
    by_train = keyed(trains, key)
    assert values.keys() <= by_train.keys()
    candidates = defaultdict(list)
    for row in trains:
        candidates[row['file']].append(row)
    status = keyed(flags, lambda row: (row['recorder'].split('-')[-1], row['recorder'][:3].lower(), row['day']))
    shared = [row for row in days if row['primary_recording'] in recordings]
    last = {}
    grouping = {}
    counts = Counter()
    usable = []
    print('station-day group flags echo=no accepted target_ms | names follow #2222')
    for day in sorted(shared, key=lambda row: row['station_day']):
        site = day['site']
        when = date.fromisoformat(day['date'])
        if site not in last or (when - last[site]).days > 2:
            grouping[site] = day['station_day']
        last[site] = when
        unit = grouping[site]
        path = day['primary_recording']
        flag = status.get((day['amar'][4:], site, when.strftime('%Y%m%d')), {}).get('kind', 'missing')
        if flag == 'other':
            print(day['station_day'], unit, flag, 'excluded')
            continue
        accepted = []
        direct = 0
        for row in candidates[path.removesuffix('.flac')]:
            if row['echo'] != 'no':
                counts['echo=' + row['echo']] += 1
                continue
            direct += 1
            s = values.get(key(row))
            if s is None:
                counts['no_spacing_row'] += 1
            elif numeric(s['spacing_ms']) is None:
                counts['no_consensus'] += 1
            elif numeric(row['level_db']) is None:
                counts['no_level'] += 1
            else:
                counts['accepted'] += 1
                accepted.append((row, s))
        target = numeric(day['day_ipi_ms'])
        z = [numeric(day[tag + '_z_joint_h']) for tag in ('bef', 'aft')]
        assert (target is not None) == any(v is not None and v >= F('4.5') for v in z)
        print(day['station_day'], unit, flag or 'blank', direct, len(accepted), fmt(target))
        if target is not None and accepted:
            usable.append((unit, day, accepted))
        counts['days_with_train'] += bool(accepted)
        counts['days_with_target'] += target is not None
        counts['days_without_either'] += target is None and not accepted
    print('input days, files, trains, spacing rows, blank train IDs, shared, usable',
          len(days), len(files), len(trains), len(spacings), len(spacings)-len(values), len(shared), len(usable))
    print(dict(sorted(counts.items())))
    return usable


def measure(pairs, target):
    """Return file error and match fraction by relative level, or no contrast."""
    top = max(level for level, _ in pairs)
    high = [abs(x - target) for level, x in pairs if level == top]
    rest = [abs(x - target) for level, x in pairs if level < top]
    if not rest:
        return None
    gain = mean(rest) - mean(high)
    # Independent sum over all louder-choice and quieter-train pairs.
    contrasts = []
    for (a, p), (b, q) in product(pairs, repeat=2):
        if a > b and all(a >= other for other, _ in pairs):
            contrasts.append(abs(target-q) - abs(target-p))
    assert mean(contrasts) == gain
    return mean(high), mean(rest), gain, mean(F(x <= CLOSE) for x in high), mean(F(x <= CLOSE) for x in rest)


def estimate(rows):
    groups = defaultdict(list)
    for group, recorder, score in rows:
        groups[group].append(score)
    means = {name: tuple(map(mean, zip(*scores))) for name, scores in groups.items()}
    pooled = tuple(map(mean, zip(*means.values())))
    return pooled, means


def audit(inputs, mode):
    rows = []
    eligible = anyhit = everyhit = n = hits = aliases = 0
    print('\n' + mode)
    if mode == 'main':
        print('day matching/total nearest_ms rescued_by_scale | loud_error quiet_error gain loud_frac quiet_frac')
    for group, day, trains in inputs:
        target = F(day['day_ipi_ms'])
        if mode == 'two-brackets':
            if any((numeric(day[tag + '_z_joint_h']) or 0) < F('4.5') for tag in ('bef', 'aft')):
                continue
            if abs(F(day['bef_ipi_ms']) - F(day['aft_ipi_ms'])) > F('.50'):
                continue
        pairs = []
        for t, s in trains:
            pulse = numeric(s['unclipped_ms'] if mode == 'unclipped' else s['spacing_ms'])
            if (pulse is None or mode == 'no-near' and t['near_15'] == '1'
                    or mode == 'no-long-Blake' and day['site'] == 'ble' and pulse >= 5):
                continue
            pairs.append((F(t['level_db']), pulse))
        if not pairs:
            continue
        errors = [abs(x - target) for _, x in pairs]
        matching = sum(e <= CLOSE for e in errors)
        rescued = sum(e > CLOSE and min(abs(p-target*2), abs(p-target/2)) <= CLOSE
                      for e, (_, p) in zip(errors, pairs))
        eligible += 1
        n += len(pairs)
        hits += matching
        aliases += rescued
        anyhit += bool(matching)
        everyhit += matching == len(pairs)
        result = measure(pairs, target)
        if result:
            rows.append((group, day['amar'], result))
        if mode == 'main':
            print(day['station_day'], f'{matching}/{len(pairs)}', fmt(min(errors)), rescued,
                  '|', ' '.join(map(fmt, result)) if result else 'no contrast')
    print('files any all | trains matched scale-only | contrasts',
          eligible, anyhit, everyhit, '|', n, hits, aliases, '|', len(rows))
    if not rows:
        return
    pooled, groups = estimate(rows)
    print('groups', len(groups), 'loud_error quiet_error gain loud_frac quiet_frac', *map(fmt, pooled))
    if mode != 'main':
        return
    for key, vals in groups.items():
        print('group', key, *map(fmt, vals))
    for k, field in enumerate(('group', 'recorder')):
        for deleted in sorted({r[k] for r in rows}):
            kept = [r for r in rows if r[k] != deleted]
            print('omit', field, deleted, 'gain', fmt(estimate(kept)[0][2] if kept else None))
    gains = [r[2] for r in groups.values()]
    count = sum(sum(x * s for x, s in zip(gains, signs)) >= sum(gains)
                for signs in product((-1, 1), repeat=len(gains)))
    print('sign flips at least observed / all', count, 2**len(gains))


if __name__ == '__main__':
    assert measure([(1, F(4)), (1, F(5))], F(4)) is None
    assert measure([(1, F(4)), (3, F(5)), (3, F(4))], F(4))[2] == F('-.5')
    samples = inputs()
    for mode in MODES:
        audit(samples, mode)
    print('\nAfter scoring: long Blake trains in the planned omission')
    print('day spacing-row grade1 grade2 at_maximum_level absolute_error_ms')
    for _, day, trains in samples:
        if day['site'] != 'ble':
            continue
        top = max(F(t['level_db']) for t, s in trains)
        for t, s in trains:
            if F(s['spacing_ms']) >= 5:
                print(day['station_day'], s['row'], s['first_grade'], s['second_grade'],
                      F(t['level_db']) == top, fmt(abs(F(s['spacing_ms']) - F(day['day_ipi_ms']))))
