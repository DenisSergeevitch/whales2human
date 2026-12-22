"""Packet 04: does a rising rate of nonwearer codas predict a 10 m rise within 60 s?"""
import json
import os
import sys

import numpy as np
import pandas as pd
import scipy.io as sio

ROOT = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
TAGS = {'sw061b': ('sw15_061bprh10.mat', 'S01'), 'sw097a': ('sw15_097aprh10.mat', 'S01'),
        'sw115b': ('sw16_115bprh10.mat', 'S01'), 'sw134a': ('sw16_134aprh13.mat', 'S01'),
        'sw103a': ('sw16_103aprh10.mat', 'S19A')}
OTHERS = ['sw097a', 'sw115b', 'sw134a', 'sw103a']
RELEASE_STOP = {'sw061b': 26800.0}
INC = 0.15


def load_codas(source, tag):
    if source == 'S01':
        d = pd.read_csv(f'{ROOT}/S01/sperm-whale-dialogues.csv')
        d = d[d.REC.str[:6] == tag]
        wearer, ngap = (d.Whale == 1).values, 28
    else:
        d = pd.read_csv(f'{ROOT}/S19A/dswp-2014-2016-retagged-maor-2025.csv', low_memory=False)
        d = d[d.Tag == tag]
        wearer, ngap = (d.Focal == 1).values, 40
    gaps = d[[f'ICI{i}' for i in range(1, ngap + 1)]].to_numpy(float)
    rows, dropped = [], []
    for g, n, on, w, line in zip(gaps, d.nClicks, d.TsTo, wearer, d.index + 2):
        need = g[:n - 1]
        if len(need) < n - 1 or not np.all(need > 0):
            dropped.append(int(line))
            continue
        clicks = on + np.concatenate([[0], np.cumsum(need)])
        rows.append((clicks, bool(w)))
    return rows, dropped


def trailing_median(x, k=5):
    out = np.full(len(x), np.nan)
    out[k - 1:] = np.median(np.lib.stride_tricks.sliding_window_view(x, k), axis=1)
    return out


def count(ends, lo, hi):
    return int(np.sum((ends > lo) & (ends <= hi)))


def build(tag, source):
    m = sio.loadmat(f'{ROOT}/S06/{TAGS[tag][0]}')
    fs = float(m['fs'].ravel()[0])
    z = trailing_median(m['p'].ravel().astype(float))
    pitch = trailing_median(np.degrees(m['pitch'].ravel().astype(float)))
    end = min(np.where(z > 10)[0][-1] / fs, RELEASE_STOP.get(tag, np.inf))
    rows, dropped = load_codas(source, tag)
    ends = np.array([c[-1] for c, _ in rows])
    wear = np.array([w for _, w in rows])
    nw, we = ends[~wear], ends[wear]
    pts = {}
    for t in range(40, int(end) - 59, 10):
        if t + 60 > end:
            break
        i, i10, i30 = (int(round((t - b) * fs)) for b in (0, 10, 30))
        fut = z[i + 1:int(round((t + 60) * fs)) + 1]
        vals = [z[i], z[i10], z[i30], pitch[i], pitch[i10]]
        if not (np.all(np.isfinite(vals)) and np.all(np.isfinite(fut))):
            continue
        pts[t] = dict(t=t, z=z[i], v10=(z[i] - z[i10]) / 10, v30=(z[i] - z[i30]) / 30,
                      p=pitch[i], dp=pitch[i] - pitch[i10], rise=int(fut.min() <= z[i] - 10),
                      nw=count(nw, t - 30, t), we=count(we, t - 30, t),
                      diff=count(nw, t - 15, t) - count(nw, t - 30, t - 15),
                      gdiff=count(nw, t - 16, t - 1) - count(nw, t - 31, t - 16))
    return pts, rows, dropped, end


def forecast(pts, t, context):
    q = pts[t]
    pool = []
    for s, c in pts.items():
        if s + 60 > t - 120 or c['z'] < 50:
            continue
        d = ((c['z'] - q['z']) / 100) ** 2 + ((c['v10'] - q['v10']) / .3) ** 2 + ((c['v30'] - q['v30']) / .3) ** 2 \
            + ((c['p'] - q['p']) / 15) ** 2 + ((c['dp'] - q['dp']) / 15) ** 2
        if context:
            d += ((c['we'] - q['we']) / 3) ** 2 + ((c['nw'] - q['nw']) / 5) ** 2
        pool.append((d, s))
    chosen = []
    for _, s in sorted(pool):
        if all(abs(s - u) >= 60 for u in chosen):
            chosen.append(s)
            if len(chosen) == 12:
                break
    if len(chosen) < 4:
        return None
    return (sum(pts[s]['rise'] for s in chosen) + 1) / (len(chosen) + 2)


def collides(rows, t):
    for i, (c, w) in enumerate(rows):
        if w or not (t - 30 < c[-1] <= t):
            continue
        for j, (o, _) in enumerate(rows):
            if i != j:
                o = o[o <= t]
                if len(o) and np.min(np.abs(c[:, None] - o[None, :])) <= .002:
                    return True
    return False


def run_tag(tag, source):
    pts, rows, dropped, end = build(tag, source)
    deep = [p for p in pts.values() if p['z'] >= 50]
    level = [p for p in deep if -.1 <= p['v30'] <= .3]
    elig = [p for p in level if p['nw'] >= 1]
    trials = []
    for p in elig:
        m, c = forecast(pts, p['t'], False), forecast(pts, p['t'], True)
        if m is None or c is None:
            continue
        trials.append(dict(p, tag=tag, M=m, C=c, hit=collides(rows, p['t'])))
    info = dict(source=source, codas=len(rows), dropped_lines=dropped, usable_end=end, grid=len(pts), deep=len(deep),
                deep_with_nonwearer=sum(p['nw'] >= 1 for p in deep), level=len(level), eligible=len(elig),
                eligible_rises=sum(p['rise'] for p in elig), eligible_cued=sum(p['diff'] >= 2 for p in elig),
                abstained=len(elig) - len(trials), scored=len(trials))
    return info, trials


def score(tr, flag=lambda x: x['diff'] >= 2):
    if not tr:
        return dict(n=0)
    y = np.array([x['rise'] for x in tr], float)
    f = np.array([bool(flag(x)) for x in tr])
    out = dict(n=len(tr), cued=int(f.sum()), rises=int(y.sum()), cued_rises=int(y[f].sum()))
    for k in 'MC':
        p = np.array([x[k] for x in tr])
        out[k] = float(np.mean((p - y) ** 2))
        out[k + '+'] = float(np.mean((np.minimum(1, p + INC * f) - y) ** 2))
        out['save_' + k] = out[k] - out[k + '+']
    return out


def runs_of(tr):
    runs = []
    for i, x in enumerate(tr):
        if runs and x['t'] - tr[runs[-1][-1]]['t'] == 10:
            runs[-1].append(i)
        else:
            runs.append([i])
    return runs


def rotation(tr, draws=9999, seed=370):
    rng = np.random.default_rng(seed)
    y = np.array([x['rise'] for x in tr], float)
    f = np.array([x['diff'] >= 2 for x in tr])
    gain = {}
    for k in 'MC':
        p = np.array([x[k] for x in tr])
        gain[k] = ((p - y) ** 2 - (np.minimum(1, p + INC) - y) ** 2) / len(tr)
    runs = [np.array(r) for r in runs_of(tr)]
    ge = dict(M=0, C=0)
    for _ in range(draws):
        g = np.zeros(len(tr), bool)
        for r in runs:
            g[r] = np.roll(f[r], rng.integers(len(r)))
        for k in 'MC':
            ge[k] += gain[k][g].sum() >= gain[k][f].sum() - 1e-12
    return {k: (v + 1) / (draws + 1) for k, v in ge.items()}


def thin(tr):
    kept = []
    for x in tr:
        if not kept or x['t'] - kept[-1]['t'] >= 60:
            kept.append(x)
    return kept


res, trials, counts = {}, {}, {}
for tag, (_, src) in TAGS.items():
    counts[tag], trials[tag] = run_tag(tag, src)
    res[tag] = score(trials[tag])
    print(tag, counts[tag])
    print('   ', res[tag])

alive = [t for t in OTHERS if res[t]['n']]
other = {k: float(np.mean([res[t][k] for t in alive])) if alive else None for k in ('save_M', 'save_C')}
supporting = [t for t in alive if res[t]['n'] >= 10 and 0 < res[t]['cued'] < res[t]['n'] and res[t]['rises'] > 0
              and res[t]['save_M'] > 0 and res[t]['save_C'] > 0]
print('other dates', alive, other, 'supporting', supporting)

tr = trials['sw061b']
checks = {}
for name, sub, flag in [('increase_all', tr, lambda x: True), ('earlier_higher', tr, lambda x: x['diff'] <= -2),
                        ('guard_1s', tr, lambda x: x['gdiff'] >= 2),
                        ('no_recent_rise', [x for x in tr if x['v10'] >= 0], None), ('thin_60s', thin(tr), None),
                        ('no_collisions', [x for x in tr if not x['hit']], None)]:
    checks[name] = score(sub, flag) if flag else score(sub)
    print('061b', name, checks[name])
if tr:
    checks['rotation_p'] = rotation(tr)
    print('061b rotation p', checks['rotation_p'])
    runs = runs_of(tr)
    print('061b runs', len(runs))
    for r in runs:
        rest = [x for i, x in enumerate(tr) if i not in r]
        s = score(rest)
        print('   omit', tr[r[0]]['t'], tr[r[-1]]['t'], 'n', len(r), 'rises', sum(tr[i]['rise'] for i in r),
              'cued', sum(tr[i]['diff'] >= 2 for i in r), 'left', s.get('save_M'), s.get('save_C'))
    print('   t  z  v30  nw  diff  M  C  rise')
    for x in tr:
        print('  ', x['t'], round(x['z'], 1), round(x['v30'], 3), x['nw'], x['diff'], round(x['M'], 4), round(x['C'], 4), x['rise'])
info, alt = run_tag('sw061b', 'S19A')
checks['s19a_061b'] = score(alt)
print('061b S19A labels', info, checks['s19a_061b'])
json.dump(dict(counts=counts, scores=res, other_mean=other, supporting=supporting, checks=checks),
          open('raw.json', 'w'), indent=1, default=float)
