"""Stress the paired April row of #454 under the clock family in #488."""
import argparse
import csv
import hashlib
from collections import Counter
from decimal import Decimal
from pathlib import Path
from typing import NamedTuple

import numpy as np
from scipy.io import loadmat
from scipy.spatial.transform import Rotation

S = 10**9
T = S // 10
SHIFT = 11_270_000_000
LAGS = np.r_[0, 120:1201:60]  # current origin and prior anchors, in ticks


def checked(path):
    pins = Path(__file__).with_name('recipient-pace.sha256').read_text().splitlines()
    wanted, = [r.split()[0] for r in pins if r.endswith('/' + path.name)]
    with path.open('rb') as src:
        if hashlib.file_digest(src, 'sha256').hexdigest() != wanted:
            raise ValueError(f'Wrong version of {path.name}')
    return path


class Mark(NamedTuple):
    line: int
    t: int
    gaps: tuple
    focal: str
    role: int


def records(root):
    tags = {'sw091a': [], 'sw091b': []}
    with checked(root / 'S19A/dswp-2014-2016-retagged-maor-2025.csv').open(newline='') as src:
        for i, row in enumerate(csv.DictReader(src), 2):
            if row['Tag'] not in tags:
                continue

            def ns(key):
                return round(Decimal(row[key]) * S)

            n = int(row['nClicks'])
            gaps = tuple(ns(f'ICI{j}') for j in range(1, n)) if 3 <= n <= 41 else ()
            f, w = row['Focal'], row['Whale']
            role = 1 if f == '1.0' and w == '1' else 0 if f == '0.0' and w not in ('1', '') else -1
            tags[row['Tag']].append(Mark(i, ns('TsTo'), gaps, f, role))
    return tuple(tags.values())


def panel(tags):
    # Apply #454's acoustic screens before changing either join to the sensors.
    claims, hits = set(), []
    for u in tags[0]:
        for v in tags[1]:
            if not u.gaps or len(u.gaps) != len(v.gaps) or min(u.gaps + v.gaps) <= 0:
                continue
            if max(abs(i-j) for i, j in zip(u.gaps, v.gaps)) > 2_000_000:
                continue
            if u.role == v.role == 1:
                claims.update((u, v))
            d = v.t - u.t + 2_000_202_000_000
            if max(abs(d), abs(d + sum(v.gaps) - sum(u.gaps))) <= S // 2:
                hits.append((u, v))
    counts = Counter(m for pair in hits for m in pair)
    pairs, spaced, last = [], [], None
    issues = Counter()
    for pair in sorted(hits, key=lambda p: p[0].t):
        if {m.role for m in pair} != {0, 1} or any(m in claims or counts[m] != 1 for m in pair):
            continue
        i = pair[0].role  # B is at index 1 if the left tag credits its wearer
        b = pair[i]
        if any(m != b and m.t == b.t for m in tags[i]):
            issues['ties'] += 1
        elif any(m.focal == '0.0' and b.t - 4*S <= m.t < b.t for m in tags[i]):
            issues['recent'] += 1
        else:
            pairs.append(pair)
            spaced.append(last is None or all(m.t >= old.t + 12*S for m, old in zip(pair, last)))
            if spaced[-1]:
                last = pair
    print('links', len(pairs) + sum(issues.values()), 'excluded', dict(issues), 'kept', len(pairs))
    if len(pairs) != 41 or issues != {'recent': 7}:
        raise ValueError('Different panel')
    return pairs, np.array(spaced)


def boundaries(times):
    # A floor changes at equality. The half-open activity flags do too.
    residues = np.unique([-t % T for t in times])
    grid = np.arange(0, SHIFT+1, T)[:, None] + residues
    return np.unique(np.r_[0, grid[grid <= SHIFT], SHIFT])


def predictor(root, side, marks):
    path = checked(root / f'S06/sw15_091{side}prh10.mat')
    data = loadmat(path, variable_names=['fs', 'p', 'head', 'pitch', 'roll'], squeeze_me=True)
    p = data['p']
    angles = np.c_[data['head'], -data['pitch'], data['roll']]
    if data['fs'] != 10:
        raise ValueError('Expected 10 Hz')
    missing = np.r_[0, np.cumsum(~(np.isfinite(p) & np.isfinite(angles).all(1)))]
    starts = [np.sort([m.t for m in marks if m.focal == f]) for f in ('0.0', '1.0')]

    def forecast(start, shifts):
        # Reduce repeated sensor lookups, but recompute each flag on the shifted timebase.
        origins = (start + shifts) // T
        ticks = origins[:, None] - LAGS
        t, index = np.unique(ticks.ravel(), return_inverse=True)
        if t.min() < 40 or t.max() + 40 >= len(p) or np.any(missing[t+41] != missing[t-40]):
            raise ValueError('Incomplete target or anchor grid')

        def rates(begin):
            ix = t[:, None] + begin + np.arange(0, 21, 5)
            r = Rotation.from_euler('ZYX', angles[ix.ravel()])
            m = r.as_matrix().reshape(len(t), 5, 3, 3)

            def arc(a, b):
                cos = ((a*b).sum(axis=(-2, -1)) - 1) / 2
                return np.degrees(np.arccos(cos.clip(-1, 1))) / 2

            return arc(m[:, :-1], m[:, 1:]).sum(axis=1), arc(m[:, 0], m[:, -1])

        first, second = rates(-40), rates(-20)
        features = np.column_stack([p[t]/10, (p[t]-p[t-40])/2, *np.log1p(first), *np.log1p(second)])
        index = index.reshape(ticks.shape)
        distance = np.abs(features[index[:, 1:]] - features[index[:, :1]]).sum(axis=2)
        end = ticks*T - shifts[:, None]
        for group in starts:
            flag = np.searchsorted(group, end) > np.searchsorted(group, end-40*T)
            distance += flag[:, 1:] != flag[:, :1]
        best = np.argsort(distance.round(8), axis=1, kind='stable')[:, :5] + 1
        y = rates(20)[0][index]
        return np.column_stack((second[0][index[:, 0]], y[:, 0],
                                np.median(np.take_along_axis(y, best, axis=1), axis=1)))

    return forecast


def replay(root, details, curve):
    tags = records(root)
    pairs, spaced = panel(tags)
    # For each mark, tag index 0 or 1 identifies 091a or 091b.
    # Output role index 0 or 1 identifies A or B in that pair.
    # Row 0 is the original (0, 0). Other rows are the split-clock family.
    grid = boundaries(m.t-i*SHIFT for i, marks in enumerate(tags) for m in marks)
    ends = [0, 1, len(grid)]
    print('split evaluations including endpoints', len(grid))
    print('detail columns: join, A line, B line, prior/observed/median for A then B, delta')
    table = np.empty((len(grid)+1, len(pairs), 2, 3))
    early = np.empty_like(table)
    for i, side in enumerate('ab'):
        predict = predictor(root, side, tags[i])
        for j, pair in enumerate(pairs):
            mark = pair[i]
            # An anchor flag can only use a mark within [-130.1,+6] s of this start.
            local = boundaries(m.t-i*SHIFT for m in tags[i] if -131*S <= m.t-mark.t <= 6*S)
            where = np.r_[0, np.searchsorted(local, grid, side='right')]
            shifts = np.r_[0, local-i*SHIFT]
            for dt, dest in ((0, table), (-6, early), (6, None)):
                v = predict(mark.t + dt*S, shifts)
                if dest is not None:
                    dest[:, j, 1-mark.role] = v[where]

    def losses(v, col=2):
        obs, pred = v[..., 1], v[..., col]

        def loss(x):
            return (np.log1p(obs)-np.log1p(x))**2

        return loss(pred), loss(.9*pred)

    def gains(v):
        uncut, reduced = losses(v)
        g = uncut - reduced
        return g[..., 1], g[..., 1] - g[..., 0]

    gb, delta = gains(table)
    b, d = gb.mean(1), delta.mean(1)
    u, c = losses(table)
    if (not np.isfinite(table).all() or not np.isfinite(early).all() or
            not np.allclose([b[0], d[0], u[0, :, 1].mean(), c[0, :, 1].mean()],
                            [.010077, .006951, .179325, .169247], atol=5e-7, rtol=0)):
        raise ValueError('April reproduction failed')

    def label(k):
        return 'original' if k == 0 else f'x={grid[k-1]/S:.9f}'

    def line(k, j):
        a, r = sorted(pairs[j], key=lambda m: -m.role)
        print(label(k), a.line, r.line, *np.round(table[k, j].ravel(), 9), round(delta[k, j], 9))

    if details:
        for k in ends:
            for j in range(len(pairs)):
                line(k, j)
    print('Delta wins at original, x=0, x=11.27', *(delta[ends] > 1e-10).sum(1))
    print('metric: original, x=0, x=11.27, min at x, max at x')

    def report(name, v):
        lo, hi = np.argmin(v[1:])+1, np.argmax(v[1:])+1
        print(name, *v[ends].round(9), round(v[lo], 9), label(lo), round(v[hi], 9), label(hi))

    report('G_B', b)
    report('Delta', d)
    report('smaller', np.minimum(b, d))
    report('B uncut', u[:, :, 1].mean(1))
    report('B cut', c[:, :, 1].mean(1))
    prior = losses(table, 0)[0][:, :, 1].mean(1)
    report('B prior', prior)
    report('Delta -6', gains(early)[1].mean(1))
    left = np.array([a.role == 1 for a, _ in pairs])
    for name, mask in [('a to b', left), ('b to a', ~left), ('spaced', spaced)]:
        print(name, mask.sum())
        report('  G_B', gb[:, mask].mean(1))
        report('  Delta', delta[:, mask].mean(1))
    # Equal-date means excluding April from the #454 replay, rounded as published.
    for name, value, previous in [('G_B', b, -.084677), ('Delta', d, -.125086)]:
        print('omit April', name, previous)
        report('four dates approx ' + name, (value+3*previous)/4)
    print('largest endpoint change')
    k, j = np.unravel_index(abs(delta[ends[1:]]-delta[0]).argmax(), (2, len(pairs)))
    line(0, j)
    line(ends[k+1], j)
    print('April signs survive' if min(b.min(), d.min()) > 0 else 'April signs not robust')
    margin = np.stack([b, d, prior-c[:, :, 1].mean(1)])
    if curve:
        with curve.open('x') as out:
            np.savetxt(out, np.column_stack([grid/S, margin[:, 1:].T]),
                       fmt='%.12f', header='x_seconds G_B Delta gain_over_prior')
    witness = margin[:, 1:].min(0).argmax() + 1
    print('post hoc best minimum, G_B, Delta, gain vs prior', label(witness),
          round(margin[:, witness].min(), 9), *margin[:, witness].round(9))
    for k in ends[1:]:
        omitted = np.stack([gb[k], delta[k]])
        means = (omitted.sum(1, keepdims=True)-omitted)/(len(pairs)-1)
        print('omit one', label(k), 'G_B then Delta, min max',
              *np.stack([means.min(1), means.max(1)], axis=1).ravel().round(9))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data', type=Path)
    parser.add_argument('--details', action='store_true')
    parser.add_argument('--curve', type=Path, help='new file for the split-clock scores')
    args = parser.parse_args()
    replay(args.data, args.details, args.curve)
