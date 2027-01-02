"""Independent source recount for the nominal audit, without the scorer or parent code."""
import argparse
import csv
import hashlib
import math
import os
from collections import Counter, defaultdict
from pathlib import Path

for variable in ('OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'OMP_NUM_THREADS'):
    os.environ[variable] = '1'
import numpy as np
from scipy.io import loadmat

ROOT = Path(__file__).resolve().parents[1]
PAIRS = [('sw14_119a', 'sw14_119b', '2014-04-29'), ('sw15_078a', 'sw15_078c', '2015-03-19'),
         ('sw15_090a', 'sw15_090b', '2015-03-31'), ('sw15_091a', 'sw15_091b', '2015-04-01')]


def read(retag, directory):
    limits = {}
    with (ROOT / 'behaviour-labels' / 'deployments.csv').open(newline='') as stream:
        for row in csv.DictReader(stream):
            limits[row['tag']] = (int(row['on_whale_s']) + 30, int(row['off_whale_s']) - 30)
    manifest = {line.split()[1]: line.split()[0] for line in (ROOT / 'inputs.sha256').read_text().splitlines()
                if len(line.split()) == 2}
    if hashlib.sha256(retag.read_bytes()).hexdigest() != manifest['retag.csv']:
        raise ValueError('retag pin mismatch')
    calls = defaultdict(list)
    take = {f'sw{tag[5:]}' for a, b, _ in PAIRS for tag in (a, b)}
    with retag.open(encoding='utf-8-sig', newline='') as stream:
        for row in csv.DictReader(stream):
            if row['Tag'] not in take:
                continue
            n = int(float(row['nClicks']))
            gaps = tuple(float(row[f'ICI{i}']) for i in range(1, n))
            start = float(row['TsTo'])
            if n >= 2 and all(math.isfinite(g) and g > 0 for g in gaps) and math.isfinite(start):
                calls[row['Tag']].append((start, gaps, row['Focal'] == '1.0'))
    motion = {}
    for tag in {t for a, b, _ in PAIRS for t in (a, b)}:
        path = directory / f'{tag}prh10.mat'
        if hashlib.sha256(path.read_bytes()).hexdigest() != manifest[f'S06/{path.name}']:
            raise ValueError(f'MAT pin mismatch for {tag}')
        is_broken = tag == 'sw14_119b'
        needs = ['fs', 'p', 'pitch', 'head'] + (['A', 'M', 'Aw', 'Mw'] if is_broken else [])
        record = loadmat(path, variable_names=needs, squeeze_me=True)
        assert record['fs'] == 10
        pitch = record['pitch']
        head = record['head'] if not is_broken else corrected_heading(record)
        axes = np.array([np.cos(pitch) * np.cos(head), np.cos(pitch) * np.sin(head), np.sin(pitch)]).T
        motion[tag] = (record['p'], pitch, axes)
    return calls, motion, limits


def corrected_heading(record):
    def basis(a, m):
        x = a / np.linalg.norm(a, axis=1)[:, None]
        y = np.cross(x, m)
        y /= np.linalg.norm(y, axis=1)[:, None]
        return np.array([x, y, np.cross(x, y)]).transpose(1, 0, 2)

    repaired = record['M'].copy()
    repaired[:, 0] *= -1
    coordinates = (basis(record['A'], record['M']) @ repaired[:, :, None])
    magnetic = (basis(record['Aw'], record['Mw']).transpose(0, 2, 1) @ coordinates)[:, :, 0]
    ax, ay, az = record['Aw'].T
    pitch = np.arctan2(ax, np.hypot(ay, az))
    roll = np.arctan2(ay, az)
    mx, my, mz = magnetic.T
    hori = my * np.sin(roll) + mz * np.cos(roll)
    return np.arctan2(mz * np.sin(roll) - my * np.cos(roll),
                      mx * np.cos(pitch) - hori * np.sin(pitch))


def equal(a, b):
    return len(a) == len(b) and all(abs(i - j) <= .002 for i, j in zip(a, b))


def at(seconds):
    return round(seconds * 10)


def window(array, x, y):
    return array[at(x):at(y) + 1]


def size(v, w):
    v, w = v.mean(axis=0), w.mean(axis=0)
    return math.degrees(math.atan2(np.linalg.norm(np.cross(v, w)), v @ w))


def reconstruct(calls, motion, limits):
    found, combinations, faults = [], Counter(), Counter()
    for a, b, date in PAIRS:
        aa, bb = (sorted(calls[f'sw{tag[5:]}']) for tag in (a, b))
        lags = [s2 - s1 for s1, g1, _ in aa for s2, g2, _ in bb if len(g1) >= 3 and equal(g1, g2)]
        bins = Counter(round(delta) for delta in lags)
        modal = min(bins, key=lambda second: (-bins[second], second))
        delta = float(np.median([lag for lag in lags if abs(lag - modal) <= 2]))
        for B, A, b_calls, a_calls, off in ((a, b, aa, bb, delta), (b, a, bb, aa, -delta)):
            for s, gaps, own in b_calls:
                if not own or not any(s - 60 <= v < s and not other_own for v, _, other_own in b_calls):
                    continue
                if any(abs(v - (s + off)) <= 2 and other_own and equal(gaps, g) for v, g, other_own in a_calls):
                    continue
                end = s + sum(gaps) + 3
                if not (b_calls[0][0] <= s <= end + 30 <= b_calls[-1][0] and
                        a_calls[0][0] <= s + off <= end + 30 + off <= a_calls[-1][0]):
                    continue
                if not (motion[B][0][at(s)] >= 5 and motion[B][0][at(end)] >= 5):
                    continue
                slots = [(B, s - 60, end + 30), (A, s - 60 + off, end + 30 + off)]
                if any(lo < limits[tag][0] or hi > limits[tag][1] or at(hi) >= len(motion[tag][0])
                       for tag, lo, hi in slots):
                    continue
                invalid = [tag for tag, lo, hi in slots if (tag == 'sw14_119b' and lo <= 1022.2 and hi >= 1020.2)
                           or (tag == 'sw15_078c' and hi >= 16346)]
                if invalid:
                    faults[date, B, tuple(invalid)] += 1
                    continue
                label = int(not any(s < v <= end and not other_own for v, _, other_own in b_calls))
                bounds = [(-30, -28), (-2, 0), (0, 2), (28, 30)]
                p, pitch, vectors = motion[B]
                a_p, a_pitch, a_vectors = motion[A]
                wb = [window(pitch, end + lo, end + hi) for lo, hi in bounds]
                wa = [window(a_pitch, end + off + lo, end + off + hi) for lo, hi in bounds[:2]]
                flags = tuple(max(abs(np.concatenate(parts))) > math.radians(70)
                              for parts in (wb[:2], wa, wb[2:3], wb[3:]))
                combinations[flags, label] += 1
                if any(flags[:2]):
                    continue
                v = [window(vectors, end + lo, end + hi) for lo, hi in bounds]
                other = [window(a_vectors, end + off + lo, end + off + hi) for lo, hi in bounds[:2]]
                x = []
                for now, pressure, pitch, angle in ((end, p, pitch, size(*v[:2])),
                                                    (end + off, a_p, a_pitch, size(*other))):
                    i = at(now)
                    x.extend([angle, pressure[i], pitch[i]])
                    for dt in (10, 30):
                        j = at(now - dt)
                        x.extend([pressure[i] - pressure[j], pitch[i] - pitch[j]])
                found.append((date, end if B == a else end - delta, label, int(any(flags[2:])), size(*v[2:]), x))
    return sorted(found, key=lambda row: row[:2]), combinations, faults


def recount(rows):
    residual = np.full(len(rows), np.nan)
    for date in sorted({r[0] for r in rows}):
        test = np.array([r[0] == date for r in rows])
        all_x, all_y = np.array([r[5] for r in rows]), np.array([r[4] for r in rows])
        x, y = all_x[~test], all_y[~test]
        scale = np.std(x, axis=0)
        scale[scale == 0] = 1
        x_centered = (x - x.mean(axis=0)) / scale
        # Solve the same penalized regression as augmented least squares.
        padded = np.vstack([x_centered, np.eye(x.shape[1])])
        coef = np.linalg.lstsq(padded, np.r_[y - y.mean(), np.zeros(x.shape[1])], rcond=None)[0]
        residual[test] = all_y[test] - y.mean() - ((all_x[test] - x.mean(axis=0)) / scale) @ coef
    episodes = []
    for row, value in zip(rows, residual):
        if not episodes or row[0] != episodes[-1][0][0] or row[1] - episodes[-1][-1][1] > 120:
            episodes.append([])
        episodes[-1].append((*row[:4], value))
    F, G = defaultdict(list), defaultdict(list)
    for episode in episodes:
        date = episode[0][0]
        full = [[row for row in episode if row[2] == label] for label in (0, 1)]
        remain = [[row for row in arm if row[3] == 0] for arm in full]
        if all(full):
            F[date].append(np.mean([r[3] for r in full[1]]) - np.mean([r[3] for r in full[0]]))
        if all(remain):
            G[date].append((np.mean([r[4] for r in full[1]]) - np.mean([r[4] for r in full[0]]))
                           - (np.mean([r[4] for r in remain[1]]) - np.mean([r[4] for r in remain[0]])))
    return len(episodes), F, G


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--retag', type=Path, required=True)
    cli.add_argument('--s06', type=Path, required=True)
    args = cli.parse_args()
    rows, combinations, faults = reconstruct(*read(args.retag, args.s06))
    episodes, by_f, by_g = recount(rows)
    tallies = Counter((r[0], r[2], r[3]) for r in rows)
    f, g = (np.mean([np.mean(values) for values in by_date.values()]) for by_date in (by_f, by_g))
    print(f'Independent recount: {len(rows)} eligible, {sum(r[3] for r in rows)} future-only, {episodes} episodes, '
          f'F {f:+.6f}, G {g:+.6f}')
    print('Date / cue / future counts:', sorted(tallies.items()))
    print('Gate combinations:', sorted(combinations.items()))
    print('Fault exclusions by date and role:', sorted(faults.items()))
    assert (len(rows), sum(r[3] for r in rows), episodes, sum(combinations.values())) == (65, 5, 8, 129)
    np.testing.assert_allclose((f, g), (.03, -.840897), atol=5e-7, rtol=0)


if __name__ == '__main__':
    main()
