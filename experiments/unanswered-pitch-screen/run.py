"""Audit how the T-1943 future pitch screen changes its comparison roster."""
import argparse
import csv
import hashlib
import importlib.util
import os
from collections import Counter, defaultdict
from pathlib import Path

for variable in ('OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'OMP_NUM_THREADS'):
    os.environ[variable] = '1'
import numpy as np
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent


def local_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


parent = local_module('parent', HERE.parent / 'unanswered_turn.py')
repair = local_module('repair', HERE.parent / 'compass-repair' / 'repair.py')
PAIRS = parent.PAIRS
TAGS = {tag for first, second, _, _ in PAIRS for tag in (first, second)}


def pinned(path, key):
    pins = dict(reversed(line.split()) for line in (HERE.parent / 'inputs.sha256').read_text().splitlines()
                if len(line.split()) == 2)
    if hashlib.sha256(path.read_bytes()).hexdigest() != pins[key]:
        raise ValueError(f'Unexpected hash for {key}')


def inputs(retag, folder):
    pinned(retag, 'retag.csv')
    paths = {tag: folder / f'{tag}prh10.mat' for tag in TAGS}
    for path in paths.values():
        pinned(path, f'S06/{path.name}')
    codas, tagon = parent.load_codas(retag, {f'sw{tag.split("_")[1]}': tag for tag in TAGS})
    for rows in codas.values():
        rows[:] = [row for row in rows if np.isfinite([row['start'], *row['ici']]).all()]
    assert {tag for tag, rows in codas.items() if rows} == TAGS
    legacy = {tag: parent.load_prh(folder, tag) for tag in sorted(TAGS)}
    motion = {tag: {key: legacy[tag][key] for key in ('p', 'pitch', 'head')} for tag in TAGS}
    broken = loadmat(paths['sw14_119b'], variable_names=['Aw', 'Mw', 'A', 'M', 'pitch', 'roll', 'head'],
                     squeeze_me=True)
    repair.repair(broken)
    motion['sw14_119b']['head'] = broken['head']
    with (HERE.parent / 'behaviour-labels' / 'deployments.csv').open(newline='') as stream:
        wear = {r['tag']: (int(r['on_whale_s']) + 30, int(r['off_whale_s']) - 30)
                for r in csv.DictReader(stream)}
    with (HERE.parent / 'behaviour-labels' / 'bouts.csv').open(newline='') as stream:
        moved = defaultdict(list)
        for r in csv.DictReader(stream):
            if r['tag_position'] == 'moved':
                moved[r['tag']].append((int(r['start_s']), int(r['end_s'])))
    offsets = {}
    for a, b, expected, _ in PAIRS:
        offset, _ = parent.estimate_offset(codas[a], codas[b], expected)
        if abs(offset - expected) > 1:
            raise ValueError(f'Offset disagrees with parent for {a}/{b}')
        offsets[a, b] = offset
    return codas, tagon, legacy, motion, wear, moved, offsets


def overlap(lo, hi, left, right):
    return lo <= right and hi >= left


def local_anchors(first, second, nominal):
    candidates = [(i, j) for i, row in enumerate(first) for j, other in enumerate(second)
                  if abs(other['start'] - row['start'] - nominal) <= 0.1
                  and parent.same_call(row, other)]
    left = Counter(i for i, _ in candidates)
    right = Counter(j for _, j in candidates)
    return [(first[i]['start'], second[j]['start'] - first[i]['start']) for i, j in candidates
            if left[i] == right[j] == 1]


def sample_windows(motion, t, include_future):
    relative = [(-30, -28), (-2, 0)]
    if include_future:
        relative += [(0, 2), (28, 30)]
    windows = [np.column_stack([motion[key][parent.idx(t + lo):parent.idx(t + hi) + 1]
                               for key in ('p', 'pitch', 'head')]) for lo, hi in relative]
    points = np.array([[motion[key][parent.idx(t + d)] for key in ('p', 'pitch')] for d in (0, -10, -30)])
    return windows, points


def unit_axis(window):
    _, pitch, head = window.T
    v = np.mean(np.column_stack((np.cos(pitch) * np.cos(head), np.cos(pitch) * np.sin(head), np.sin(pitch))), axis=0)
    norm = np.linalg.norm(v)
    return v / norm if norm else np.full(3, np.nan)


def turn(first, last):
    return float(np.degrees(np.arccos(np.clip(unit_axis(first) @ unit_axis(last), -1, 1))))


def motion_features(windows, points):
    return np.r_[turn(*windows[:2]), points[0], points[0] - points[1], points[0] - points[2]]


def roster(codas, motion, wear, moved, offsets, sensor_shifts=None, omitted=None, local=False, skip_pressure_fault=True):
    shifts = sensor_shifts or defaultdict(float)
    counts = Counter()
    eligible = []
    for a, b, _, date in PAIRS:
        if omitted in (a, b):
            continue
        nominal = offsets[a, b]
        anchors = local_anchors(codas[a], codas[b], nominal) if local else []
        for B, A, direction in ((a, b, 1), (b, a, -1)):
            cB, cA = codas[B], codas[A]
            ownA = [row for row in cA if row['focal']]
            for row in cB:
                if not row['focal']:
                    continue
                counts['wearer'] += 1
                s, t = row['start'], row['end'] + 3
                first_clock = t if direction == 1 else t - nominal
                if local:
                    around = [offset for start, offset in anchors if abs(start - first_clock) > 120]
                    if len(around) < 5:
                        counts['clock unavailable'] += 1
                        continue
                    shift = direction * np.median(around)
                else:
                    shift = direction * nominal
                if any(abs(other['start'] - s - shift) <= 2 and parent.same_call(row, other) for other in ownA):
                    counts['double credit'] += 1
                    continue
                if not any(not other['focal'] and s - 60 <= other['start'] < s for other in cB):
                    counts['no other in prior 60 s'] += 1
                    continue
                lookups = [(B, shifts.get(B, 0)), (A, shift + shifts.get(A, 0))]
                if any(not (codas[tag][0]['start'] <= s + acoustic and t + 30 + acoustic <= codas[tag][-1]['start'])
                       for tag, acoustic in ((B, 0), (A, shift))) or any(
                           s - 60 + delta < 0 or parent.idx(t + 30 + delta) >= len(motion[tag]['p'])
                           for tag, delta in lookups):
                    counts['outside span or sensor'] += 1
                    continue
                bd = shifts.get(B, 0)
                depths = motion[B]['p'][[parent.idx(s + bd), parent.idx(t + bd)]]
                if not np.isfinite(depths).all():
                    counts['nonfinite'] += 1
                    continue
                if min(depths) < 5:
                    counts['B depth <5 m'] += 1
                    continue
                if any(not (wear[tag][0] <= s - 60 + delta and t + 30 + delta <= wear[tag][1])
                       for tag, delta in lookups):
                    counts['wear margin'] += 1
                    continue
                if any((skip_pressure_fault and tag == 'sw14_119b' and overlap(s - 60 + delta, t + 30 + delta, 1020.2, 1022.2))
                       or (tag == 'sw15_078c' and t + 30 + delta >= 16346) for tag, delta in lookups):
                    counts['sensor fault interval'] += 1
                    continue
                (wb, pb), (wa, pa) = (sample_windows(motion[tag], t + delta, i == 0)
                                      for i, (tag, delta) in enumerate(lookups))
                if not all(np.isfinite(v).all() for v in (*wb, *wa, pb, pa)):
                    counts['nonfinite'] += 1
                    continue
                flags = tuple(any(np.any(np.abs(np.degrees(w[:, 1])) > 70) for w in group)
                              for group in (wb[:2], wa, wb[2:3], wb[3:]))
                u = int(not any(not other['focal'] and s < other['start'] <= t for other in cB))
                counts[f'flags {"".join(str(int(f)) for f in flags)} U={u}'] += 1
                if any(flags[:2]):
                    continue
                y = turn(*wb[2:])
                x = np.r_[motion_features(wb, pb), motion_features(wa, pa)]
                if not np.isfinite(np.r_[x, y]).all():
                    counts['undefined axis'] += 1
                    continue
                p, pitch = np.abs(wb[3].mean(axis=0)[:2] - wb[2].mean(axis=0)[:2])
                placement = any(overlap(s - 60 + delta, t + 30 + delta, lo, hi)
                                for tag, delta in lookups for lo, hi in moved[tag])
                eligible.append(dict(date=date, time=first_clock, tag=B, start=s, u=u, f=int(any(flags[2:])),
                                     moved=placement, x=x, y=y, pitch=np.degrees(pitch), depth=p))
    eligible.sort(key=lambda r: (r['date'], r['time'], r['tag'], r['start']))
    episode = 0
    last = None
    for row in eligible:
        if last is None or row['date'] != last['date'] or row['time'] - last['time'] > 120:
            episode += 1
        row['episode'] = episode
        last = row
    return eligible, counts


def residualize(rows):
    for date in sorted({r['date'] for r in rows}):
        training = [r for r in rows if r['date'] != date]
        testing = [r for r in rows if r['date'] == date]
        if not training:
            for r in testing:
                r['residual'] = np.nan
            continue
        x = np.stack([r['x'] for r in training])
        mu, sd = x.mean(axis=0), x.std(axis=0)
        sd[sd == 0] = 1
        x = (x - mu) / sd
        y = np.array([r['y'] for r in training])
        beta = np.linalg.solve(x.T @ x + np.eye(x.shape[1]), x.T @ (y - y.mean()))
        for r in testing:
            r['residual'] = r['y'] - (y.mean() + ((r['x'] - mu) / sd) @ beta)


def contrast(rows, key):
    cohorts = [[r[key] for r in rows if r['u'] == u] for u in (0, 1)]
    return float(np.mean(cohorts[1]) - np.mean(cohorts[0]))


def effects(rows):
    detail = defaultdict(list)
    episodes = defaultdict(list)
    for row in rows:
        episodes[row['date'], row['episode']].append(row)
    for (date, _), full in episodes.items():
        keep = [r for r in full if not r['f']]
        if len({r['u'] for r in full}) < 2:
            continue
        detail[date, 'F'].append(contrast(full, 'f'))
        if len({r['u'] for r in keep}) < 2:
            continue
        for label in ('residual', 'y', 'pitch', 'depth'):
            if not all(np.isfinite(r[label]) for r in full):
                continue
            a, b = contrast(full, label), contrast(keep, label)
            detail[date, f'{label} full'].append(a)
            detail[date, f'{label} retained'].append(b)
            detail[date, f'{label} change'].append(a - b)
    return detail


def stats(detail, key):
    cells = {d: values for (d, name), values in detail.items() if name == key}
    means = {date: float(np.mean(v)) for date, v in sorted(cells.items())}
    if not cells:
        return np.nan, means, (np.nan, np.nan), (np.nan, np.nan)
    rng = np.random.default_rng(1943)
    samples = [rng.choice(values, (2000, len(values))).mean(axis=1) for _, values in sorted(cells.items())]
    interval = tuple(np.percentile(np.mean(samples, axis=0), [2.5, 97.5]))
    omitted = [np.mean([mean for d, mean in means.items() if d != date]) for date in means] if len(means) > 1 else [np.nan]
    return float(np.mean(list(means.values()))), means, interval, (min(omitted), max(omitted))


def render(label, rows, counts, main=False, details=False):
    residualize(rows)
    detail = effects(rows)
    f, fd, fc, fo = stats(detail, 'F')
    g, gd, gc, go = stats(detail, 'residual change')
    support = sum(r['f'] for r in rows if r['date'] in fd)
    days_with_failures = {r['date'] for r in rows if r['f'] and r['date'] in fd}
    enough = support >= 10 and len(days_with_failures) >= 3 and len(gd) >= 3
    material = enough and f >= .10 and g >= 3 and fo[0] > 0 and go[0] > 0
    print(f'{label}: {len(rows)} eligible, {sum(r["f"] for r in rows)} future-only, '
          f'{len({r["episode"] for r in rows})} episodes, F {f:+.6f} ({len(fd)} dates), '
          f'G {g:+.6f} ({len(gd)} dates), support {enough}, material {material}')
    if counts['clock unavailable']:
        print(f'  Unavailable local clocks: {counts["clock unavailable"]}')
    if not main:
        return
    print('  Funnel and flag combinations (B prior, A prior, B start, B end):', sorted(counts.items()))
    print('  Dates U=0 total/future, U=1 total/future, F, G:')
    for date in sorted({pair[3] for pair in PAIRS}):
        groups = [[r for r in rows if r['date'] == date and r['u'] == u] for u in (0, 1)]
        print(f'    {date}', [(len(group), sum(r['f'] for r in group)) for group in groups],
              f'{fd.get(date, np.nan):+.6f}', f'{gd.get(date, np.nan):+.6f}')
    print(f'  F interval {fc}, deletion {fo}; G interval {gc}, deletion {go}')
    for key in ('residual', 'y', 'pitch', 'depth'):
        print(f'  {key} full / retained / change:', ' / '.join(
            f'{stats(detail, f"{key} {name}")[0]:+.6f}' for name in ('full', 'retained', 'change')))
    if details:
        for r in rows:
            if r['f']:
                print(f'  Future-only locator {r["date"]} {r["tag"]} {r["start"]:.8f} U={r["u"]}')


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--retag', type=Path, required=True)
    cli.add_argument('--s06', type=Path, required=True)
    cli.add_argument('--details', action='store_true')
    args = cli.parse_args()
    codas, tagon, legacy, motion, wear, moved, offsets = inputs(args.retag, args.s06)
    original = Counter()
    parent.build(codas, tagon, legacy, offsets, stats=original)
    print('Parent funnel:', dict(original))
    base = codas, motion, wear, moved, offsets
    rows, counts = roster(*base)
    render('Nominal', rows, counts, main=True, details=args.details)
    render('Moved placement window', [r.copy() for r in rows if r['moved']], Counter())
    render('No moved placement window', [r.copy() for r in rows if not r['moved']], Counter())
    for shift in (-.5, .5):
        render(f'All sensors {shift:+.2f} s', *roster(*base, sensor_shifts=dict.fromkeys(TAGS, shift)))
    for tag, shift in (('sw15_091a', 11.27), ('sw15_091b', -11.27)):
        render(f'{tag} {shift:+.2f} s', *roster(*base, sensor_shifts={tag: shift}))
    for tag in ('sw14_119b', 'sw15_090b'):
        render(f'Omit pair containing {tag}', *roster(*base, omitted=tag))
    render('Local offset', *roster(*base, local=True))
    render('Post hoc: retain windows touching 119b pressure fault', *roster(*base, skip_pressure_fault=False))


if __name__ == '__main__':
    main()
