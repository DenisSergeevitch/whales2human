"""The pace test of whales-or-instruments with and without likely double clicks at Virginia Canyons. Needs numpy, scipy and pandas.

    python3 experiments/pace-caller/score.py

A row is matched to the nearest pace among the source tracks of its recording, at most 15% away. Whale numbers cannot be used: the two tables
number the whales of a recording separately. Several rows can take the same source track, so a match is a screen and names no species."""
import csv, os, sys, tempfile
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
F = str(Path(__file__).resolve().parents[2]); sys.path[:0] = [F, F + '/experiments/instruments']
import numpy as np, forecast as fc
from tools import whale_minutes as wm
D = F + '/experiments/instruments/'
A = list(csv.DictReader(open(D + 'pace-other.csv')))
pace = lambda r: float(r['pace'])
vac = lambda r: r['season'].startswith('vac')
ID = lambda r: (r['recording'], r['whale'])
FIRST = 'AMAR510.20200402T042211Z'
TOLERANCE = .15                     # of the natural logarithm of the pace


def matches():
    """{row: (source track, distance in pace, double click?, direction)} of the Virginia rows with a source track near enough"""
    w = wm.whales(); w = w[w.recorder.str.startswith('VAC')]; out = {}
    for r in filter(vac, A):
        k = w[w.recording == r['recording'].split('.')[1]]
        if len(k):
            d = abs(np.log(k.interval.to_numpy(float) / pace(r))); i = np.nanargmin(d)
            if d[i] < TOLERANCE: out[ID(r)] = k.index[i], d[i], bool(k.double.to_numpy()[i]), float(k.bearing.to_numpy()[i])
    return out


def scored(rows, H):
    """Rows that get a score, in the order of fc.table, each with its earlier whales"""
    out = []
    for s in sorted({r['season'] for r in rows}):
        R = [r for r in rows if r['season'] == s]; h, b = (np.array([float(r[k]) for r in R]) for k in ('hour', 'bearing')); e = H['hour'][H['season'] == s]
        for i, r in enumerate(R):
            g = h[i] - h; m = (g >= fc.LO) & (g <= fc.HI) & (abs((b[i] - b + 180) % 360 - 180) >= fc.APART)
            if m.any() and abs(e - h[i]).min() < 1.5: out.append((r, [R[j] for j in np.flatnonzero(m)]))
    return out


def score(job):
    rows, kind, drop = job
    with tempfile.TemporaryDirectory() as folder:
        f = os.path.join(folder, 'rows.csv')
        with open(f, 'w', newline='') as g: c = csv.DictWriter(g, A[0].keys()); c.writeheader(); c.writerows(rows)
        T, X = fc.table(f, H, 'pace', **kind)
    if drop:
        k = np.array([ID(r) != drop for r, _ in scored(rows, H)]); assert len(k) == len(T['y']) and (~k).sum() == 1
        T = {a: v[k] for a, v in T.items()}; X = {a: v[k] for a, v in X.items()}
    e = fc.errors(T, X); level = 95 if kind else 97.5
    show = lambda a, b, **k: '{:+.1f} ({:+.1f} to {:+.1f})'.format(*(100 * x for x in fc.against(e, a, b, T['week'], level, **k)))
    t = f"{len(rows)} rows, {len(T['y'])} scored | earlier whales beyond instruments {show('both', 'all instruments')} | instruments {show('all instruments', 'usual')}"
    if not kind and not drop: t += ' | Hatteras ' + show('both', 'all instruments', keep=T['season'] != 'vac19') + ' | Virginia ' + show('both', 'all instruments', keep=T['season'] == 'vac19')
    return t


def far(n, sel):
    mean = {s: np.mean([np.log(pace(q)) for q in A if q['season'] == s]) for s in {r['season'] for r in A}}
    d = {ID(r) for r in sorted(filter(sel, A), key=lambda r: abs(np.log(pace(r)) - mean[r['season']]))[-n:]}
    return [r for r in A if ID(r) not in d]


H = fc.read(D + 'hours-other.csv')
if __name__ == '__main__':
    M = matches(); flag = {k for k, m in M.items() if m[2]}; uses = Counter(m[0] for m in M.values())
    shared = {k for k in flag if uses[M[k][0]] > 1}; clear = flag - shared; slow = {ID(r) for r in A if vac(r) and pace(r) >= 1.4}; without = lambda s: [r for r in A if ID(r) not in s]
    print(f'{len(flag)} rows flagged by the project, {len(slow)} at 1.4 s or slower, flagged but faster: {len(flag - slow)}')
    print(f'{len(flag)} flagged rows go back to {len({M[k][0] for k in flag})} source tracks, farthest match {max(M[k][1] for k in flag):.3f}. Of all {len(M)} matched rows, {sum(n for n in uses.values() if n > 1)} share a source track with another row')
    row = {ID(r): r for r in A}
    print('FLAGGED ROWS THAT SHARE ONE SOURCE TRACK')
    for k in sorted(shared): print('  ', *k, f"pace {row[k]['pace']}, bearing {row[k]['bearing']}", f'| source track {M[k][0]}, distance {M[k][1]:.3f}')
    turn = lambda x: (x + 180) % 360 - 180
    both = lambda k: turn(float(row[k]['bearing']) + M[k][3])           # one number for the whole recorder, its published directions are mirrored
    usual = [both(k) for k in M if k not in flag and uses[M[k][0]] == 1]; mid = np.degrees(np.angle(np.exp(1j * np.radians(usual)).mean()))
    off = {k: abs(turn(both(k) - mid)) for k in flag}; far_off = [k for k in flag if off[k] > 20]
    print(f'Directions: {np.mean([abs(turn(x - mid)) <= 20 for x in usual]):.0%} of {len(usual)} other matches with a track of their own agree within 20 degrees. Of the flagged, {len(flag) - len(far_off)} agree within {max(off[k] for k in flag if k not in far_off):.0f}, not:', *(f'{k[0]} {k[1]}, {off[k]:.0f} degrees off' for k in far_off))
    a, b = ({ID(r): (r, e) for r, e in scored(x, H)} for x in (A, without(flag)))
    gone = [k for k in a if k not in b]
    print('SCORED WHALES THAT GO WITH THE FLAGGED ROWS')
    for k in gone: print('  ', *k, a[k][0]['pace'], 'flagged' if k in flag else 'not flagged', '| earlier:', [(ID(r)[0], r['pace'], ID(r) in flag) for r in a[k][1]])
    near = dict(hi=.75, apart=60.)
    J = {'published': (A, {}, None), 'flagged out': (without(flag), {}, None), f'only the {len(clear)} with a source track of their own out': (without(clear), {}, None), 'all at 1.4 s or slower out': (without(slow), {}, None)}
    for n in (len(flag), len(slow)):
        J[f'placebo: {n} farthest at Hatteras out, flagged rows kept'] = (far(n, lambda r: not vac(r)), {}, None)
        J[f'placebo: {n} farthest others at Virginia out, flagged rows kept'] = (far(n, lambda r: vac(r) and ID(r) not in slow), {}, None)
    J[f'one flagged row out, {FIRST}'] = ([r for r in A if r['recording'] != FIRST], {}, None)
    for k in gone: J[f'one scored whale out, {k[0]} {k[1]}'] = (A, {}, k)
    J['60 degrees or more, 45 min or less (95%): published'] = (A, near, None)
    J['60 degrees or more, 45 min or less (95%): flagged out'] = (without(flag), near, None)
    J['60 degrees or more, 45 min or less (95%): all slow out'] = (without(slow), near, None)
    print('CHANGE OF THE ERROR IN %, 97.5% RANGE')
    with ProcessPoolExecutor(5) as ex:
        for k, v in zip(J, ex.map(score, J.values())): print(f'{k}: {v}', flush=True)
