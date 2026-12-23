"""Recount opportunities by UTC masks and verify losses by weighted least squares."""
from contextlib import redirect_stdout
import io
from itertools import combinations, product
from pathlib import Path
import runpy
import sys

import numpy as np
import rdata


api = runpy.run_path(str(Path(__file__).with_name('restart.py')))
teams = api['read_tables'](*map(Path, sys.argv[1:]))
minute = 600


def all_matches():
    """Rebuild candidate sessions from every recording in the pinned archives."""
    matches = {}
    classes = {**rdata.conversion.DEFAULT_CLASS_MAP, 'POSIXct': lambda x, attrs: x}
    for year, path in zip((2017, 2019), sys.argv[1:]):
        data = rdata.read_rda(path, constructor_dict=classes)
        sessions = {}
        for tag, rows in data['mtab'].groupby('Tag_ID' if year == 2017 else 'ind', observed=True):
            if year == 2017:
                sessions[tag] = [(round(r.Start_UTC*10), round(r.End_UTC*10), r.Session)
                                 for r in data['etab'].itertuples()
                                 if r.Tag_ID == tag and r.Session in {'MPAS', 'HPAS', 'CAS'}]
            else:
                time = np.sort(rows.loc[rows.SEL_max_incr > 0, 'datetime'].to_numpy(float))
                ticks = np.rint(10*time).astype(np.int64)
                chunks = np.split(ticks, np.flatnonzero(np.diff(ticks) != minute)+1)
                sessions[tag] = [(r[0], r[-1]+minute, 'PAS') for r in chunks if 35 <= len(r) <= 45]
        print('Archive ending in', year, 'recordings', len(sessions))
        for a, b in combinations(sorted(sessions), 2):
            ends = [max(u, v) for (s, u, x), (t, v, y) in product(sessions[a], sessions[b])
                    if x == y and abs(s-t) <= 2*minute and abs(u-v) <= 2*minute]
            if ends:
                print(a, b, 'matched intervals', len(ends))
                matches[a[2:], b[2:]] = ends
    # S164F documents two instruments on each of these single wearers.
    for pair in [('19_248a', '19_248b'), ('19_250a', '19_250b')]:
        assert len(matches.pop(pair)) == 1
    assert sum(map(len, matches.values())) == 11
    return matches


def post(a, end):
    lag = a.time - end
    pre = (lag > -6*minute) & (lag <= -minute)
    later = np.flatnonzero((lag >= 0) & (lag < 20*minute))
    edge = (lag > -minute) & (lag < 0)
    history = (lag > -11*minute) & (lag <= -minute)
    if sum(history) != 10 or not np.isfinite(a.flag[history]).all():
        return
    if sum(pre) != 5 or len(later) != 20 or any(a.flag[pre | edge] != 0):
        return
    if np.isfinite(a.flag[later]).all():
        start = next((a.time[i] for i in later if a.flag[i]), np.inf)
        return a, later[:18], start


def recount(shift):
    tags = {a.name: a for team in teams for a in team}
    for (a, b), ends in matches.items():
        for end in ends:
            wa, wb = (post(tags[tag], end+shift*minute) for tag in (a, b))
            if wa and wb:
                for (_, _, ta), (recipient, idx, tb) in [(wa, wb), (wb, wa)]:
                    choices = idx[recipient.time[idx] <= tb]
                    first = next((i for i in choices if recipient.time[i] >= ta+minute), None)
                    for i in choices:
                        t = recipient.time[i]
                        yield (recipient.name, i), (int(first == i), int(tb < t+3*minute))


def check_loss(rows):
    # Reuse the feature matrix. Independently refit by iteratively reweighted
    # least squares with augmented rows for the slope penalty.
    X = np.asarray([r['x'] for r in rows])
    y = np.asarray([r['y'] for r in rows])
    ids = np.asarray([r['group'] for r in rows])
    for g in set(ids):
        train = ids != g
        sd = X[train].std(axis=0)
        cols = sd > 1e-10
        x = (X[:, cols]-X[train][:, cols].mean(axis=0))/sd[cols]
        z = np.c_[x, np.ones(len(x))]
        w = np.zeros(z.shape[1])
        penalty = np.sqrt(2)*np.eye(len(w))[:-1]
        for _ in range(100):
            u = z[train]@w
            p = 1/(1+np.exp(-u))
            v = np.sqrt(p*(1-p))
            a = np.vstack([v[:, None]*z[train], penalty])
            b = np.r_[v*u+(y[train]-p)/v, np.zeros(len(w)-1)]
            old = w
            w = np.linalg.lstsq(a, b, rcond=None)[0]
            if np.linalg.norm(old-w) < 1e-10:
                break
        else:
            raise RuntimeError('No convergence')
        for i in np.flatnonzero(~train):
            r = rows[i]
            for k, h in [('base', 0), ('update', r['cue']), ('always', 1), ('placebo', r['future'])]:
                pred = 1/(1+np.exp(-z[i]@w)/2**h)
                assert abs((pred-r['y'])**2-r[k]) < 1e-8


matches = all_matches()
for shift, n in [(0, 108), (-1, 116), (1, 100)]:
    with redirect_stdout(io.StringIO()):
        main = api['score'](teams, shift=shift)
    expected = dict(recount(shift))
    assert len(main) == len(expected) == n
    for r in main:
        assert expected.pop((r['name'], r['i'])) == (r['cue'], r['y'])
    assert sum(r['cue'] for r in main) == 4 and sum(r['cue']*r['y'] for r in main) == 1
    check_loss(main)
    print('Matched all', n, 'windows and losses, four cues and one hit at shift', shift)
    if shift == 0:
        delayed = [r.copy() for r in main if r['x'][0] >= 1]
        api['held_out'](delayed)
        check_loss(delayed)
        print('Checked delayed fit on', len(delayed), 'windows')
for params in [{'pause': False}, {'pseudo': True}]:
    with redirect_stdout(io.StringIO()):
        rows = api['score'](teams, **params)
    check_loss(rows)
    print('Checked losses on', len(rows), 'windows', params)
