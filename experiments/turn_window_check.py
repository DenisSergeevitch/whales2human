"""Rebuild paired controls from integer-indexed data, without importing the first analysis."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal as D
from functools import lru_cache
from math import log1p, degrees, acos, cos, sin
from statistics import median
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat


def read(directory):
    table = defaultdict(dict)
    name = 'dswp-2014-2016-retagged-maor-2025.csv'
    with (directory/name).open(newline='') as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            n, t = int(r['nClicks']), D(r['TsTo'])
            g = [D(r['ICI'+str(j)]) for j in range(1, n)] if 3 <= n <= 41 else []
            role = {'1.0': 1, '0.0': 0}.get(r['Focal'], -1)
            if not r['Whale'] or role != int(r['Whale'] == '1'):
                role = -1
            table[r['Tag'][2:]][i] = (t, g, role, t+sum(g), r['Focal'])
    return table


def matches(x, y, d):
    if any(not any(v[2] == 1 for v in rows.values()) for rows in (x, y)):
        return []
    adjacent, dual, found = Counter(), set(), []
    for i, (s, g, a, end, _) in x.items():
        for j, (t, h, b, finish, _) in y.items():
            if not g or len(g) != len(h) or max(abs(v-w) for v, w in zip(g, h)) > D('.002'):
                continue
            if min(g+h) <= 0:
                continue
            if a == b == 1:
                dual.update([i, j])
            if max(abs(t-s-d), abs(finish-end-d)) > D('.5'):
                continue
            adjacent.update([i, j])
            if a == 1 and b == 0:
                found.append((i, j, s, t))
    return sorted([row for row in found if row[0] not in dual and
                   adjacent[row[0]] == adjacent[row[1]] == 1], key=lambda v: v[3])


def sensor(root, tag, records, sign):
    path = next(root.glob(f'sw??_{tag}prh10.mat'))
    a = loadmat(path, variable_names=['head', 'p', 'pitch', 'roll'], squeeze_me=True)
    stop = dict(zip(['119a', '119b', '078a', '090b'], [33440, 31590, 35570, 32455]))
    p, v, h, r = [a[s][:10*stop.get(tag, 99999)] for s in ['p', 'pitch', 'head', 'roll']]
    grid = [(int(t*10), f) for t, _, _, _, f in records.values()]
    blocked = np.r_[0, np.cumsum(~np.isfinite(p+v+h+r))]

    @lru_cache(None)
    def q(t):
        yaw, pitch, roll = h[t]/2, sign*v[t]/2, r[t]/2
        a, b = cos(yaw), sin(yaw)
        c, d = cos(pitch), sin(pitch)
        e, f = cos(roll), sin(roll)
        return a*c*e+b*d*f, a*c*f-b*d*e, a*d*e+b*c*f, b*c*e-a*d*f

    @lru_cache(None)
    def rate(t, step=5):
        distance = 0.
        for i in range(t, t+20, step):
            dot = sum(x*y for x, y in zip(q(i), q(i+step)))
            distance += degrees(acos(min(1., abs(dot))))
        return distance

    @lru_cache(None)
    def desc(t):
        if t < 40 or t+40 >= len(p) or blocked[t+41] != blocked[t-40]:
            return
        flags = [int(any(t-40 <= k < t and f == role for k, f in grid))
                 for role in ['0.0', '1.0']]
        return [p[t]/10, (p[t]-p[t-40])/2, *flags,
                *(log1p(rate(i, j)) for i in (t-40, t-20) for j in (20, 5))]

    def forecast(t):
        x = desc(t)
        if x is None:
            return
        options = {}
        for step in range(2, 21):
            y = desc(t-60*step)
            if y is not None:
                options[step*60] = round(sum(float(abs(u-w)) for u, w in zip(x, y)), 8)
        if len(options) < 5:
            return
        chosen = sorted(options, key=options.get)[:5]
        return chosen, [rate(t-20), rate(t+20), median(rate(t-j+20) for j in chosen)]
    return forecast


def measure(rows, persist=False):
    data = np.array([r[-1] for r in rows])
    errors = np.log1p(data[..., 1])
    base = data[..., 0 if persist else 2]
    loss = (errors-np.log1p(base))**2
    save = loss-(errors-np.log1p(.9*base))**2
    gap = save[:, 1]-save[:, 0]
    return np.c_[save[:, 0, 0], save[:, 1, 0], gap[:, 0], gap[:, 1], gap[:, 2],
                 gap[:, 0]-(gap[:, 1]+gap[:, 2])/2, loss[:, 1, 0]]


def diagnose(block, rec):
    """Post-review bias and influence diagnostics for the primary rotation."""
    clocks = {i: (tag, row[0]) for tag, group in rec.items() for i, row in group.items()}
    daily, chunks = [], []
    for group in block:
        obs = np.array([v[2] for v in group])
        truth = np.log1p(obs[:, :, :, 1])
        pred = np.log1p(obs[:, :, :, 2])
        step = pred-np.log1p(.9*obs[:, :, :, 2])
        residual = truth-pred
        gain = -step*(2*residual+step)
        assert np.array_equal(gain > 0, truth < pred-step/2)
        daily.append((obs[:, :, 0, 0], residual[:, :, 0], step[:, :, 0], gain[:, :, 0],
                      residual[:, :, 1:].mean((0, 2))))
        delta = gain[:, 1, 0]-gain[:, 0, 0]
        print('bias', len(group), *residual[:, 1, [1, 0, 2]].mean(0),
              max(residual[:, 1, 0]**2)/sum(residual[:, 1, 0]**2))
        left = [next(t for tag, t in (clocks[i], clocks[j]) if tag.endswith('a')) for i, j, _ in group]
        order = np.argsort(left)
        cuts = np.flatnonzero(np.diff(np.array(left)[order]) > D('30'))+1
        chunks.extend(float(np.mean(g)) for g in np.split(delta[order], cuts))
    before, err, step, g = (np.vstack(v) for v in list(zip(*daily))[:4])
    delta = g[:, 1]-g[:, 0]
    print('association', np.corrcoef(err.ravel(), g.ravel())[0, 1],
          *(np.corrcoef(np.log1p(before[:, j]), err[:, j])[0, 1] for j in [0, 1]),
          *(np.corrcoef(before[:, j], err[:, j])[0, 1] for j in [0, 1]))
    base = np.array([v[2][1, 0, 2] for group in block for v in group])
    state = before[:, 1] > base
    for use in [state, ~state]:
        print('state', int(sum(use)), float(delta[use].mean()))
    mean_g = np.array([v[3].mean(0) for v in daily])
    print('small', *(mean_g[:2].sum(0)/4), np.diff(mean_g[:2], axis=1).sum()/4)
    print('large', *mean_g[2:].mean(0), np.diff(mean_g[2:], axis=1).mean())
    print('needed', -mean_g[:3, 1].sum(), -np.diff(mean_g[:3], axis=1).sum())
    y = np.array([v[2][1, 0, 2] for v in block[-1]])
    print('april_max_b', np.mean(np.log1p(y)**2-np.log1p(.9*y)**2))
    rng = np.random.default_rng(454)
    sample = rng.choice(chunks, (20000, len(chunks))).mean(1)
    print('bouts', len(chunks), sum(t > 0 for t in chunks), np.mean(chunks),
          *np.quantile(sample, [.025, .975]))
    # Add a common correction in log(1+rate) to both forecasts, using
    # only adjacent-origin residuals on the three other dates per role.
    other = np.stack([v[4] for v in daily])
    centered = []
    for j, (_, _, d, gain, _) in enumerate(daily):
        offset = np.delete(other, j, axis=0).mean(0)
        centered.append(np.diff(gain+2*d*offset, axis=1).ravel())
    print('calibration', np.mean([x.mean() for x in centered]), np.mean(np.concatenate(centered)),
          *[x.mean() for x in centered])


def clock_check(root, rec, block):
    """Keep the original acoustic links. Shift the join to posture by tag."""
    for tag in ('078c', '091a'):
        onsets = [rec[tag][k][0] for day in block for i, j, _ in day
                  for k in (i, j) if k in rec[tag]]
        print('span', tag, len(onsets), min(onsets), max(onsets))
    april = block[-1]
    assert len(april) == 41
    earlier = sum(measure(day)[:, 1:3].mean(0) for day in block[:-1])
    for left, right in [('0', '0'), ('0', '-11.27'), ('11.27', '0')]:
        lookup = {}
        for tag, shift in [('091a', left), ('091b', right)]:
            shifted = {k: (row[0]+D(shift), *row[1:]) for k, row in rec[tag].items()}
            forecast = sensor(root, tag, shifted, -1)
            for k, (t, *_) in shifted.items():
                lookup[k] = (forecast, int(t*10))
        rows = []
        for i, j, original in april:
            data = [fn(t+dt) for fn, t in (lookup[i], lookup[j]) for dt in (0, -60, 60)]
            assert all(item is not None for item in data)
            rates = np.array([v[1] for v in data]).reshape(2, 3, 3)
            if left == right == '0':
                assert np.array_equal(rates, original)
            rows.append((i, j, rates))
            if (i, j) == (2675, 2745):
                print('example', left, right, i, j, *rates[1, 0])
        result = measure(rows)
        gains = result[:, 1:3].mean(0)
        cut = result[:, -1].mean()-gains[0]
        persist = measure(rows, persist=True)[:, -1].mean()
        print('clock', left, right, len(rows), *gains, cut, persist, *((earlier+gains)/4))


def check(root, log, late, clocks=False):
    rec = read(root)
    cases, scores = {}, {}
    for line in log.read_text().splitlines():
        p = line.split()
        if p[0] == 'date' and p[1] in ('primary', 'positive'):
            scores[p[1], p[2]] = (int(p[3]), list(map(float, p[6:])))
        if p[0] == 'case':
            key = tuple(map(int, p[1:4]))
            assert key not in cases
            cases[key] = [list(map(int, v.split(','))) for v in p[7:13]], list(map(float, p[13:]))
    for sign in (-1, 1):
        block, balance = [], []
        for x, y, d in [('119a', '119b', '-1870.161'), ('078a', '078c', '-2466.838'),
                        ('090a', '090b', '-1449.715'), ('091a', '091b', '-2000.202')]:
            if x == '091a' and not late:
                continue
            fore = {z: sensor(root, z, rec[z], sign) for z in [x, y]}
            day, by_role = [], []
            for a, b, delta in [(x, y, D(d)), (y, x, -D(d))]:
                group = []
                for i, j, s, t in matches(rec[a], rec[b], delta):
                    if any((u == t and v != j) or (f == '0.0' and t-4 <= u < t)
                           for v, (u, _, _, _, f) in rec[b].items()):
                        continue
                    data = [fore[z](int(ts*10)+dt) for z, ts in ((a, s), (b, t))
                            for dt in (0, -60, 60)]
                    if None in data:
                        continue
                    lags, observed = cases.pop((sign, i, j))
                    assert lags == [l for l, _ in data]
                    rates = np.array([r for _, r in data])
                    assert np.allclose(observed, rates.flatten(), rtol=0, atol=1e-6)
                    group.append((i, j, rates.reshape(2, 3, 3)))
                if group:
                    by_role.append(measure(group).mean(0))
                    day.extend(group)
            if day:
                block.append(day)
                n, claimed = scores.pop(('primary' if sign < 0 else 'positive', x[:3]))
                assert n == len(day)
                obs = np.array([v[2] for v in day])
                base = obs[:, :, 0, 2]
                truth = np.log1p(obs[:, :, 0, 1])
                a = (truth-np.log1p(base))**2
                b = (truth-np.log1p(.9*base))**2
                result = measure(day).mean(0)
                centers = []
                for role in (0, 1):
                    change = []
                    for origin in range(3):
                        change.append(sum((log1p(v[role, origin, 1])-log1p(v[role, origin, 2]))**2
                                          -(log1p(v[role, origin, 1])-log1p(.9*v[role, origin, 2]))**2
                                          for v in obs)/n)
                    centers.append(change[0]-(change[1]+change[2])/2)
                recovered = np.r_[obs[:, :, 0].mean(0).flatten(), a.mean(0), b.mean(0),
                                  result[:3], *centers, result[5]]
                assert np.allclose(recovered, claimed, rtol=0, atol=1e-6)
                print('recount', sign, x, len(day), *result)
                if len(by_role) == 2:
                    balance.append(np.mean(by_role, axis=0))
        if sign < 0 and late:
            diagnose(block, rec)
            if clocks:
                clock_check(root, rec, block)
        data = sum(block, [])
        print('pooled', sign, len(data), *measure(data).mean(0))
        if balance:
            print('balanced', sign, len(balance), *np.mean(balance, axis=0))
        for mode in [False, True]:
            print('average', sign, mode, *np.mean([measure(v, mode).mean(0) for v in block], axis=0))
        worst = data[np.argmax(measure(data)[:, -1])]
        print('largest', sign, *worst[:2], *worst[-1][:, 0, :].flatten(), *measure([worst])[0])
        keep = [[v for v in g if v is not worst] for g in block]
        print('without', sign, *np.mean([measure(v).mean(0) for v in keep if v], axis=0))
    assert not cases and not scores


if __name__ == '__main__':
    check(Path(sys.argv[1]), Path(sys.argv[2]), '--april' in sys.argv, '--clocks' in sys.argv)
