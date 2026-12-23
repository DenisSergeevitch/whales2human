"""Packet 20: does the depth gap between two tags confirm which wearer made a coda?"""
import json
import os
import sys

import numpy as np
import pandas as pd
import scipy.io as sio
from scipy.ndimage import median_filter

ROOT = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
PAIRS = [('sw119a', 'sw119b'), ('sw078a', 'sw078c'), ('sw090a', 'sw090b'), ('sw091a', 'sw091b')]
YEAR = {'sw119': '14', 'sw078': '15', 'sw090': '15', 'sw091': '15'}
STOP = {'sw078a': 35570.0, 'sw119a': 33440.0, 'sw119b': 31590.0}
DECOYS = (-20, -10, 10, 20)

table = pd.read_csv(f'{ROOT}/S19A/dswp-2014-2016-retagged-maor-2025.csv', low_memory=False)
GAPS = table[[f'ICI{i}' for i in range(1, 10)]].to_numpy(float)


class Tag:
    def __init__(self, name):
        self.name = name
        m = sio.loadmat(f'{ROOT}/S06/sw{YEAR[name[:5]]}_{name[2:]}prh10.mat')
        self.fs = float(m['fs'].ravel()[0])
        self.z = median_filter(m['p'].ravel().astype(float), 5)
        k = (table.Tag == name).values
        self.t, self.n = table.TsTo.values[k], table.nClicks.values[k]
        self.focal, self.g = table.Focal.values[k] == 1, GAPS[k]
        self.line = table.index.values[k] + 2

    def depth(self, t):
        i = int(np.floor(t * self.fs))
        if t > STOP.get(self.name, np.inf) or not 0 <= i < len(self.z):
            return np.nan
        return self.z[i]


def similar(x, i, y, tol):
    """Indices of rows on y with the same click count and gaps as row i on x."""
    k = min(x.n[i] - 1, 9)
    a = x.g[i, :k]
    if x.n[i] < 4 or not np.all(a > 0):
        return np.array([], int)
    b = y.g[:, :k]
    ok = (y.n == x.n[i]) & np.all(b > 0, axis=1) & np.all(np.abs(b - a) <= tol, axis=1)
    return np.where(ok)[0]


def clock(x, y, tol):
    views = [(x.t[i], y.t[j]) for i in range(len(x.t)) for j in similar(x, i, y, tol)]
    v = np.array(views)
    off = v[:, 1] - v[:, 0]
    bins, cnt = np.unique(np.floor(off / 2), return_counts=True)
    m = bins[np.argmax(cnt)] * 2
    v = v[(off >= m - 1) & (off <= m + 3)]
    dz = np.array([abs(x.depth(a) - y.depth(b)) for a, b in v])
    cal = v[dz < 15]
    tx, o = cal[:, 0], cal[:, 1] - cal[:, 0]
    b, a = np.polyfit(tx, o, 1)
    keep = np.abs(o - a - b * tx) <= .020
    b, a = np.polyfit(tx[keep], o[keep], 1)
    res = o[keep] - a - b * tx[keep]
    line = dict(a=a, b=b, s=float(np.sqrt(np.mean(res ** 2))), modal=float(m), modal_n=int(cnt.max()), pairs=len(views),
                modal_views=len(v), cal_first=len(cal), cal=int(keep.sum()))
    return line, cal[keep], v


def analyse(tol=.003, dzmin=150, c=1550.0, focal_rule='any', hourly=False):
    out, info = [], {}
    for na, nb in PAIRS:
        a, b = TAGS[na], TAGS[nb]
        L, cal, views = clock(a, b, tol)
        rec = info[na + '/' + nb[-1]] = dict(L, focal=0, no_depth_or_release=0, small_gap=0, focal_on_Y=0, candidates=0)
        lines = {}
        if hourly:
            for h in np.unique(np.floor(cal[:, 0] / 3600)):
                q = cal[np.floor(cal[:, 0] / 3600) == h]
                if len(q) >= 3:
                    lines[h] = np.polyfit(q[:, 0], q[:, 1] - q[:, 0], 1)[::-1]

        def coef(ta):
            return lines.get(np.floor(ta / 3600), (L['a'], L['b']))
        for x, y, fwd in ((a, b, True), (b, a, False)):
            for i in np.where(x.focal & (x.n >= 4))[0]:
                rec['focal'] += 1
                t = x.t[i]
                A, B = coef(t if fwd else t - L['a'])
                pred = t + A + B * t if fwd else (t - A) / (1 + B)
                zx, zy = x.depth(t), y.depth(pred)
                if not np.isfinite(zx + zy):
                    rec['no_depth_or_release'] += 1
                    continue
                gap = abs(zx - zy)
                if gap < dzmin:
                    rec['small_gap'] += 1
                    continue
                sim = similar(x, i, y, tol)
                hit = sim[np.abs(y.t[sim] - pred) <= 2]
                near = np.where(np.abs(y.t - pred) <= 2)[0]
                if y.focal[near if focal_rule == 'any' else hit].any():
                    rec['focal_on_Y'] += 1
                    continue
                rec['candidates'] += 1
                tau, eps = gap / c, .020 + 3 * L['s']
                r = dict(pair=na + '/' + nb[-1], X=x.name, Y=y.name, line=int(x.line[i]), t=t, n=int(x.n[i]), zx=zx, zy=zy, tau=tau, eps=eps,
                         near_cal=float(np.min(np.abs(cal[:, 0 if fwd else 1] - t))), rows_in_window=len(near),
                         status='matched' if len(hit) == 1 else 'ambiguous' if len(hit) else 'unmatched')
                dec = [int(np.sum(np.abs(y.t[sim] - pred - d) <= 2)) for d in DECOYS]
                r['decoy_exact1'], r['decoy_any'] = sum(k == 1 for k in dec), sum(k > 0 for k in dec)
                if len(hit) == 1:
                    D = y.t[hit[0]] - pred
                    r['lag'] = D
                    r['class'] = 'consistent' if D >= tau - eps else 'reversed' if D <= -tau + eps else 'neither'
                out.append(r)
    return out, info


def summary(out):
    m = [r for r in out if r['status'] == 'matched']
    s = dict(candidates=len(out), matched=len(m), pairs_contributing=len({r['pair'] for r in m}))
    for k in ('ambiguous', 'unmatched'):
        s[k] = sum(r['status'] == k for r in out)
    for k in ('consistent', 'reversed', 'neither'):
        s[k] = sum(r['class'] == k for r in m)
    n = max(len(out), 1)
    s['consistent_share'] = s['consistent'] / len(m) if m else None
    s['decoy_matches'] = sum(r['decoy_exact1'] for r in out)
    s['decoy_per_candidate'] = s['decoy_matches'] / n
    s['decoy_per_window'] = s['decoy_per_candidate'] / 4
    s['decoy_any_per_candidate'] = sum(r['decoy_any'] for r in out) / n
    s['by_pair'] = {p: dict(cand=sum(r['pair'] == p for r in out), matched=sum(r['pair'] == p for r in m),
                            consistent=sum(r['class'] == 'consistent' for r in m if r['pair'] == p))
                    for p in sorted({r['pair'] for r in out})}
    if len(m) < 10 or s['pairs_contributing'] < 2:
        s['decision'] = 'insufficient'
    elif s['reversed'] >= 2 or s['reversed'] >= .2 * len(m):
        s['decision'] = 'credits contradicted'
    elif s['neither'] >= .2 * len(m):
        s['decision'] = 'clock or matching problem'
    elif s['consistent'] >= .9 * len(m) and s['reversed'] == 0 and s['decoy_per_candidate'] < .2:
        s['decision'] = 'credits supported'
    else:
        s['decision'] = 'mixed'
    return s


TAGS = {t: Tag(t) for p in PAIRS for t in p}
out, info = analyse()
for k, v in info.items():
    print(k, v)
main = summary(out)
print('PRIMARY', main)
for r in out:
    print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()})
top = max(main['by_pair'], key=lambda p: main['by_pair'][p]['cand']) if out else None
checks = {'without_' + str(top): summary([r for r in out if r['pair'] != top])}
for name, kw in dict(dz75=dict(dzmin=75), dz300=dict(dzmin=300), c1500=dict(c=1500.0), tol2=dict(tol=.002), tol5=dict(tol=.005),
                     hourly=dict(hourly=True), focal_matching_view=dict(focal_rule='match')).items():
    checks[name] = summary(analyse(**kw)[0])
for k, v in checks.items():
    print(k, v)
json.dump(dict(info=info, primary=main, checks=checks, rows=out), open('raw.json', 'w'), indent=1, default=float)
