"""Cross-check T-1010 gap results with raw PDF commands and integer sample indices."""
import csv
import math
import re
import runpy
import sys
from bisect import bisect_left
from collections import Counter, defaultdict
from itertools import permutations, product
from pathlib import Path

import numpy as np
import pypdf

HERE = Path(__file__).resolve().parent
M = runpy.run_path(str(HERE/'buzz_vertical_retreat.py'))
P = runpy.run_path(str(HERE/'buzz_retreat_pressure.py'))
C = runpy.run_path(str(HERE/'buzz_retreat_coverage.py'))


def read(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


def alt_panel(page, day):
    # The axes and trace share the same local transform, including on flipped pages.
    src = page.get_contents().get_data().decode('latin1')
    before, after = src.split(r'(Depth \(m\))', 1)
    panel = before.split(r'(Pitch \(deg\))')[1]
    if '0.873 G\n' in panel:
        # Page 303 positions the lines individually.
        units = r'([-.\d]+) 0 0 ([-.\d]+) ([-.\d]+) ([-.\d]+) cm\n'
        lines = re.findall(units + r'0.873 G\n.*\n0 0 m\n([-.\d]+) ([-.\d]+) l', panel)
        x_ticks = [float(x) for _, _, x, _, u, v in lines if float(u) == 0]
        y_ticks = [float(y) for _, _, _, y, u, v in lines if float(v) == 0]
        levels = list(map(int, re.findall(r'\((\d+)\)', before.rsplit('BT\n', 1)[1])))
        sx, sy, dx, dy = map(float, re.search(units, after).groups())
        curve = after.split('\nS', 1)[0]
    else:
        sx = sy = 1
        dx = dy = 0
        curve = after.split('\n0 G\n', 1)[1].split('\nS', 1)[0]
        grid = panel.split('0.873047 G\n')[1].split('0.148926 G\n')[0]
        x_ticks, y_ticks = [], []
        for line in re.findall(r'([-.\d]+) ([-.\d]+) m\n([-.\d]+) ([-.\d]+) l\nS', grid):
            x, y, u, v = map(float, line)
            if abs(x-u) > 2000 and y == v:
                y_ticks.append(y)
            elif abs(y-v) > 1100 and x == u:
                x_ticks.append(x)
        levels = sorted(map(int, re.findall(r'\((\d+)\)', before.rsplit('0.873047 G\n', 1)[1])))
    times = [3600*int(h)+60*int(m) for h, m in re.findall(r'\((\d\d):(\d\d)\)', after)]
    assert len(x_ticks) == len(times) >= 2 and len(y_ticks) == len(levels) >= 2, (
        len(x_ticks), len(times), len(y_ticks), len(levels))
    xy = re.findall(r'([-.\d]+) ([-.\d]+) [ml]\n', curve+'\n')
    assert len(xy) > 120
    x, y = np.array(xy, dtype=float).T
    keep = np.r_[True, (np.diff(x) != 0) | (np.diff(y) != 0)]
    x, y = x[keep]*sx + dx, y[keep]*sy + dy
    t = day*86400 + times[0] + (x-x_ticks[0])*((times[-1]-times[0])%86400)/(x_ticks[-1]-x_ticks[0])
    z = levels[0] + (y-y_ticks[0])*(levels[-1]-levels[0])/(y_ticks[-1]-y_ticks[0])
    return t, z


def interpolate(t, z, s):
    j = bisect_left(t, s)
    if j == len(t) or s < t[0]:
        return
    if t[j] == s:
        return z[j]
    if t[j]-t[j-1] <= 6.1:
        f = (s-t[j-1])/(t[j]-t[j-1])
        return (1-f)*z[j-1]+f*z[j]


def check_norway(d):
    doc = pypdf.PdfReader(C['checked'](d/'Appendix-B.pdf', P['SHA256']))
    tags = M['load_tags'](d, True)
    panels = defaultdict(list)
    for k, pages in P['DETAIL'].items():
        for pn in pages:
            day = tags[k][0].tick//864000 + P['DAY_OFFSET'].get(pn, 0)
            panels[k].append(alt_panel(doc.pages[pn-1], day))
    track = {(k, r.row): r.depth for k in tags for r in tags[k]}
    forecasts = read(d/'cases.csv')
    check = {(r['A'], r['decision']): r for r in read(d/'gap-norway.csv')}
    weights = Counter(v['group'] for v in forecasts)
    labels, unknown, flex, err = [], [], [], []
    for i, v in enumerate(forecasts):
        a, b = v['caller'], v['recipient']
        ref = check.pop((a, v['decision_row']))
        b0, b1 = [track[b, int(v[k])] for k in ('decision_row', 'followup_row')]
        r = (b1-b0)*int(v['side']) >= 10
        assert int(r) == int(ref['R'])
        choices = set()
        for dt, col in [(0, ''), (-3, '_early'), (3, '_late')]:
            for t, z in panels[a]:
                x, y = [interpolate(t, z, int(v['tick'])/10+dt+j) for j in (0, 60)]
                if x is None or y is None:
                    continue
                old, new, fixed = abs(x-b0), abs(y-b1), abs(y-b0)
                changes = [new-old, fixed-old]
                err.extend(abs(w-float(ref[k+col])) for k, w in zip('gh', changes))
                if not dt:
                    labels.append(int(r and fixed < old+10 <= new))
                    assert str(labels[-1]) == ref['strict']
                if not r or new < old or fixed >= old+20:
                    choices.add(0)
                elif new >= old+20 and fixed < old:
                    choices.add(1)
                else:
                    choices.update((0, 1))
                break
            else:
                assert math.isnan(float(ref['g'+col]))
                if r:
                    choices.update((0, 1))
                else:
                    choices.add(0)
                if not dt:
                    labels.append(0)
                    assert not ref['strict']
                    if r:
                        unknown.append(i)
        flex.append(choices)
    assert not check and len(labels) == 128 and len(unknown) == 9
    assert np.isfinite(err).all() and max(err) < .05 and sum(labels) == 2
    print('PDF max gap difference', max(err), 'strict', sum(labels), 'missing R', len(unknown))
    w = np.array([1/(len(weights)*weights[v['group']]) for v in forecasts])
    p, q, resid = [np.array([float(v[k]) for v in forecasts]) for k in ('p', 'updated_p', 'q')]
    resid = np.array([int(v['mark']) for v in forecasts])-resid
    # Independent normalization by probabilities of the observed event count.
    indices_by_day = {k: [j for j, v in enumerate(forecasts) if v['group'] == k] for k in weights}
    norms = {}
    for k, ids in indices_by_day.items():
        def distribution(prob):
            poly = [1.]
            for u in prob[ids]:
                poly = np.convolve(poly, [1-u, u])
            return np.log(poly)
        norms[k] = (distribution(q)-distribution(p))/(len(weights)*len(ids))
    for name, base, indices in [
            ('primary', labels, unknown),
            ('allowances', [min(x) for x in flex], [i for i, x in enumerate(flex) if len(x) > 1])]:
        gains, slopes, conditional = [], [], []
        for bits in product([0, 1], repeat=len(indices)):
            y = np.array(base)
            y[indices] = bits
            gains.append(w @ np.log(np.where(y, q/p, (1-q)/(1-p))))
            slopes.append(w @ ((y-p)*resid))
            conditional.append(gains[-1]-sum(norms[k][y[js].sum()]
                                             for k, js in indices_by_day.items()))
        print(name, len(gains), min(gains), max(gains), max(slopes))
        print('conditional on count', min(conditional), max(conditional))
        assert max(gains) < 0 and max(slopes) < 0 and min(conditional) < 0 < max(conditional)


def check_dominica(d):
    # Evaluate every integer second, then sort by its remainder modulo 60.
    census = {(r['A'], int(r['t'])): r for r in read(d/'gap-dominica.csv')}
    totals = np.zeros((3, 60, 3), dtype=int)
    for a, b, delta, anchors in C['clocks'](d):
        tracks = {k: C['track'](d, k) for k in (a, b)}
        for shift in (-1, 0, 1):
            z = {}
            for k, (hz, p) in tracks.items():
                off = 0 if k == a else round(delta*10000)+shift*10000
                start = math.ceil(C['START'].get(k, 0)+off/10000)
                stop = math.ceil(min(C['STOP'].get(k, np.inf), len(p)/hz)+off/10000)
                z[k] = {s: p[(10000*s-off)*round(2*hz)//20000] for s in range(start, stop)}
            for x, y in permutations(z):
                A, B = z[x], z[y]
                for t in range(max(min(A), min(B))+300, min(max(A), max(B))-59):
                    side = 1 if B[t] > A[t-60] else -1
                    if min(B[t], A[t-60]) < 20 or not 20 <= abs(B[t]-A[t-60]) <= 200:
                        continue
                    if side*(A[t-60]-A[t-120]) < 10 or side*(B[t]-B[t-60]) > 5:
                        continue
                    if side*(B[t]-B[t-120]) > 10:
                        continue
                    r = side*(B[t+60]-B[t]) >= 10
                    before = abs(A[t]-B[t])
                    after = abs(A[t+60]-B[t+60])
                    fixed = abs(A[t+60]-B[t])
                    strict = r and fixed < before+10 <= after
                    totals[1+shift, t%60] += [1, int(r), int(strict)]
                    if not shift and t%60 == 0:
                        v = census.pop((x, t))
                        assert (int(v['R']), int(v['strict'])) == (r, strict)
                        assert abs(float(v['g'])-(after-before)) < 1e-8
                        assert abs(float(v['h'])-(fixed-before)) < 1e-8
                        assert int(v['inside']) == (anchors[0] <= t-300 and t+60 <= anchors[1])
                        i, j = B[t], B[t-15]
                        assert int(v['prior_ok']) == (side*(i-j) < 3)
    assert not census
    rates = totals[:, :, 2]/totals[:, :, 1]
    print('Dominica, n/R/strict', totals[1, 0], 'all grids', rates.min(), rates.max(),
          'most strict events', totals[:, :, 2].max())
    assert list(totals[1, 0]) == [147, 33, 2] and totals[:, :, 2].max() == 12


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    check_dominica(Path(sys.argv[1]))
    check_norway(Path(sys.argv[1]))
