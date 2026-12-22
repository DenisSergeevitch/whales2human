"""Offline DTAG QC. Only tag-frame A and M enter the two blind scores."""
import argparse
import csv
from datetime import datetime
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.io import loadmat, whosmat
from scipy.spatial.transform import Rotation

HERE = Path(__file__).resolve().parent
RELEASE = dict(zip("061b 078a 085a 090b 106a 106b 114b 119a 119b".split(),
                   (26830, 35600, 34260, 32485, 30655, 32175, 23390, 33470, 31620)))
K = np.arange(10, 31)
CUTS = [5, 10, 15, 20, 25, 30]


def norm(x):
    return np.linalg.norm(x, axis=-1)


def unit(x):
    return x / np.maximum(norm(x)[..., None], 1e-15)


def tr(a):
    return a.swapaxes(-1, -2)


def frame(pair):
    a, m = pair[..., 0, :], pair[..., 1, :]
    x = unit(a)
    c = np.cross(x, unit(m))
    y = unit(c)
    ok = (norm(a) > 1e-8) & (norm(m) > 1e-8) & (norm(c) >= .1)
    return np.stack([x, y, np.cross(x, y)], axis=-1), ok


def acos(dot):
    return np.degrees(np.arccos(np.clip(dot, -1, 1)))


def angle(a, b):
    return acos((np.sum(a*b, axis=(-1, -2))-1)/2)


def scores(tag):
    """tag is tile x 40 seconds x 2 channels x 3 components."""
    def block(lo, hi):
        data = sum(tag[:, K+i] for i in range(lo, hi))/(hi-lo)
        return frame(data)

    left, vl = block(-2, 0)
    right, vr = block(0, 2)
    jump = np.where(vl & vr, angle(left, right), 0.)
    (a, va), (b, vb), (c, vc), (d, vd) = [
        block(*s) for s in [(-9, -5), (-5, -1), (1, 5), (5, 9)]]
    ok = va & vb & vc & vd & (angle(a, b) <= 6) & (angle(c, d) <= 6)
    durable = np.minimum.reduce([jump, angle(a, c), angle(a, d), angle(b, c), angle(b, d)])
    return jump, np.where(ok, durable, 0.)


def mapping(tag, body):
    t, vt = frame(tag)
    b, vb = frame(body)
    C = b @ tr(t)
    err = (norm(tag @ tr(C)-body)/np.maximum(norm(body), 1e-15)).max(axis=-1)
    return C, vt & vb, err


def plateaux(C, valid, fs, stop, name, info):
    # First sample of each complete second. No filtering on motion or depth.
    ix = np.ceil(np.arange(int(stop/fs))*fs).astype(int)
    c, ok = C[ix], valid[ix]
    step = angle(c[1:], c[:-1])
    good = ok[1:] & ok[:-1]
    changes = []
    ix0 = np.flatnonzero(ok)
    info.update(seconds=len(ix), invalid_seconds=int(sum(~ok)),
                max_step=step[good].max(initial=0),
                max_from_first=angle(c[ok], c[ix0[0]]).max() if len(ix0) else np.nan,
                steps_ge1=int(sum(good & (step >= 1))))
    for k in np.flatnonzero(good & (step >= 1))+1:
        if k < 10 or k+10 > len(c) or not ok[k-10:k+10].all():
            continue
        if angle(c[k-10:k], c[k-1]).max() <= .5 and angle(c[k:k+10], c[k]).max() <= .5:
            changes.append(dict(file=name, second=k, degrees=step[k-1]))
    info['plateaux'] = len(changes)
    return changes


def sample(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"SHA-256 mismatch {path.name}")
    fields = {v[0] for v in whosmat(path)}
    if fields != set('A M Aw Mw p fs head pitch roll'.split()):
        raise ValueError(f"check release fields in {path.name}")
    data = loadmat(path, squeeze_me=True)
    name = path.name[:9]
    day = datetime.strptime(name[2:8], '%y_%j').date().isoformat()
    fs = float(data['fs'])
    if fs not in (10., 12.5):
        raise ValueError(fs)
    n = len(data['p'])
    stop = min(n, int((RELEASE.get(name[5:], 999999)-30)*fs))
    info = dict(file=name, date=day, fs=fs, samples=n, cut_samples=n-stop,
                fields=' '.join(sorted(fields)))
    tag = np.stack([data['A'], data['M']], axis=1)[:stop]
    body = np.stack([data['Aw'], data['Mw']], axis=1)[:stop]
    C, good, err = mapping(tag, body)
    consistent = err <= 1e-4
    info.update(bad_pair=int(sum(~good)), bad_fit=int(sum(good & ~consistent)),
                max_fit_error=err[good].max(initial=0))
    changes = plateaux(C, good & consistent, fs, stop, name, info)
    size = int(fs*40)
    tiles = np.arange(1, stop//size)
    info.update(tiles=len(tiles), tail_samples=stop % size)

    def span(x):
        return x[size:(len(tiles)+1)*size].reshape(len(tiles), size, *x.shape[1:])

    active = np.ones(len(tiles), bool)

    def require(key, rule):
        info[key] = int((active & ~rule).sum())
        active[~rule] = False

    require('missing', np.logical_and.reduce(
        [np.isfinite(span(data[f])).reshape(len(tiles), -1).all(axis=1)
         for f in fields-{'fs'}]))
    require('shallow', (span(data['p']) >= 10).all(axis=1))
    require('geometry', span(good).all(axis=1))
    require('bad_map', span(consistent).all(axis=1))
    require('map_varies', (angle(span(C), span(C)[:, :1]) <= .5).all(axis=1))
    ix = np.ceil(np.arange(40)*fs).astype(int)

    def seconds(x):
        total = np.add.reduceat(span(x), ix, axis=1)
        return total/np.diff(np.r_[ix, size]).reshape(1, 40, *([1]*(x.ndim-1)))

    t = seconds(tag)
    f, valid = frame(t)
    h, p = data['head'], data['pitch']
    forward = seconds(np.stack([np.cos(p)*np.cos(h), np.cos(p)*np.sin(h), np.sin(p)], axis=1))
    require('bad_bin', (valid & (norm(forward) > 1e-8)).all(axis=1))
    info['eligible'] = int(active.sum())
    assert info['eligible'] + sum(info[j] for j in
        'missing shallow geometry bad_map map_varies bad_bin'.split()) == len(tiles)
    return (info, changes, tiles[active], t[active], unit(forward[active]),
            seconds(data['p'])[active], seconds(body)[active], f[active])


def controls(v, depth):
    degrees = acos((v[:, K-3]*v[:, K+3]).sum(axis=-1))
    sharp = degrees >= 30
    before = depth[:, K] - depth[:, K-5]
    after = depth[:, K+5] - depth[:, K]
    steps = np.diff(depth, axis=1)

    def consistent(x, lo):
        return sum(steps[:, K+i]*x > 0 for i in range(lo, lo+5)) >= 3

    rev = (before*after < 0) & (abs(before) >= 2) & (abs(after) >= 2)
    rev &= consistent(before, -5) & consistent(after, 0)
    return degrees, sharp, sharp & rev, before, after


def inject(tag, body, k, sign, axis, amount, ramp, info):
    # Q is constant within each bin. Q mean(v) = mean(Q v).
    s = np.arange(40)[None, :]-k[:, None]
    fraction = np.clip((s+2.5)/4, 0, 1) if ramp else (s >= 0)
    theta = sign[:, None]*amount*fraction
    Q = Rotation.from_euler(axis, theta.reshape(-1, 1), degrees=True).as_matrix().reshape(*s.shape, 3, 3)
    changed = tag @ tr(Q)
    old, ok, _ = mapping(tag, body)
    correct, ok2, _ = mapping(changed, body)
    stale, ok3, _ = mapping(changed, changed @ tr(old))
    assert (ok & ok2 & ok3).all()
    # Neither converted channel goes to the detector. Pressure, forward
    # direction, clock and original body vectors are never rewritten.
    check = dict(gram=np.abs(changed @ tr(changed)-tag @ tr(tag)).max(),
                 inverse=np.abs(changed @ Q-tag).max(),
                 map_corrected=np.abs(correct-old @ tr(Q)).max(),
                 map_stale=np.abs(stale-old).max(),
                 det=np.abs(np.linalg.det(Q)-1).max())
    for field, value in check.items():
        if not value < 1e-8:
            raise ArithmeticError((field, value))
        info[field] = max(info.get(field, 0.), value)
    return changed


def original(info, tiles, t, v, depth, body, f):
    deg, sharp_at, rev_at, before, after = controls(v, depth)
    sharp, rev = sharp_at.any(axis=1), rev_at.any(axis=1)
    spread = angle(f, f[:, :1]).max(axis=1)
    stable = (spread <= 8) & ~sharp
    kind = np.select([rev, sharp, stable], ['reversal', 'sharp', 'stable'], 'other')
    info.update(sharp=sharp.sum(), reversal=rev.sum(), stable=stable.sum(),
                other=(kind == 'other').sum())
    i = np.arange(len(t))
    # Give priority to a reversal for the example locator, else largest turn.
    anchor = (deg + 200*rev_at).argmax(axis=1)
    cases = pd.DataFrame(dict(file=info['file'], date=info['date'], start=40*tiles,
                              kind=kind, centre=40*tiles+K[anchor], turn=deg[i, anchor],
                              prior_m=before[i, anchor], next_m=after[i, anchor], spread=spread))
    for method, val in zip(('J', 'P'), scores(t)):
        cases[method] = val.max(axis=1)
        cases[method+'_at'] = K[val.argmax(axis=1)] + 40*tiles
        cases.loc[cases[method] == 0, method+'_at'] = -1
        for key, mask in [('turn', sharp_at), ('rev', rev_at)]:
            near = np.logical_or.reduce([np.pad(mask, ((0, 0), (2, 2)))[:, j:j+len(K)]
                                         for j in range(5)])
            cases[method+'_'+key] = np.where(near, val, 0).max(axis=1)
    trials = []
    for base, mask in [('stable', stable), ('sharp', sharp)]:
        if not mask.any():
            continue
        ix = tiles[mask]
        k = 12+(7*ix + int(info['file'][5:8])) % 17
        sign = np.where(ix % 2 == 0, 1, -1)
        levels = [(20, False)]
        if base == 'stable':
            levels += [(a, False) for a in (5, 10, 30, 45)] + [(20, True)]
        for amount, ramp in levels:
            for axis in 'xyz':
                copy = inject(t[mask], body[mask], k, sign, axis, amount, ramp, info)
                test = pd.DataFrame(dict(file=info['file'], date=info['date'], start=40*ix,
                                         base=base, axis=axis, sign=sign, angle=amount,
                                         form='ramp' if ramp else 'step', boundary=40*ix+k))
                for method, val in zip(('J', 'P'), scores(copy)):
                    local = np.where(abs(K[None, :]-k[:, None]) <= 2, val, 0)
                    test[method] = local.max(axis=1)
                    test[method+'_any'] = val.max(axis=1)
                trials.append(test)
    return cases, trials


def summarize(raw, trials):
    groups = dict(eligible=raw, stable=raw[raw.kind == 'stable'],
                  sharp=raw[raw.kind.isin(['sharp', 'reversal'])],
                  reversal=raw[raw.kind == 'reversal'], other=raw[raw.kind == 'other'])
    for base, suffix in [('sharp', 'turn'), ('reversal', 'rev')]:
        groups[base+'_near'] = groups[base].assign(
            J=groups[base]['J_'+suffix], P=groups[base]['P_'+suffix])
    for (base, form, a), df in trials.groupby(['base', 'form', 'angle']):
        label = f'{base}_{form}{a}'
        groups[label] = df
        if a == 20 and form == 'step':
            for axis in 'xyz':
                groups[label+'_'+axis] = df[df.axis == axis]
    rows, by_file, by_day = [], [], []
    for label, df in groups.items():
        if not len(df):
            continue
        for cut in CUTS:
            events = df[['date', 'file']].assign(n=1, J=df.J >= cut, P=df.P >= cut)
            for key, result in [('file', by_file), ('date', by_day)]:
                counts = events.groupby(key)[['n', 'J', 'P']].sum()
                result.append(counts.reset_index().assign(group=label, cut=cut))
            rates = counts[['J', 'P']].to_numpy()/counts.n.to_numpy()[:, None]
            rates = np.column_stack([rates, rates[:, 0]-rates[:, 1]])
            rng = np.random.default_rng(8262)
            means = rates.mean(axis=0)
            boot = rates[rng.integers(0, len(rates), (10000, len(rates)))].mean(axis=1)
            loo = (rates.sum(axis=0)-rates)/max(1, len(rates)-1)
            row = dict(group=label, cut=cut, dates=len(counts), **counts.sum().to_dict())
            for j, metric in enumerate(['jump', 'persistent', 'difference']):
                row[metric] = means[j]
                if len(counts) > 1:
                    row[metric+'_lo'], row[metric+'_hi'] = np.quantile(boot[:, j], [.025, .975])
                    row[metric+'_drop_min'] = loo[:, j].min()
                    row[metric+'_drop_max'] = loo[:, j].max()
            rows.append(row)
    return pd.DataFrame(rows), pd.concat(by_file), pd.concat(by_day)


def run(src, out, panel):
    out = out/panel
    out.mkdir(parents=True, exist_ok=True)
    inventory, transitions, controls_list, tests = [], [], [], []
    with (HERE/'files.tsv').open() as fp:
        for filename, digest, *_ in csv.reader(fp, delimiter='\t'):
            if (filename[:8] <= 'sw15_090') != (panel == 'early'):
                continue
            info, changes, *args = sample(src/filename, digest)
            cases, trials = original(info, *args)
            inventory.append(info)
            transitions.extend(changes)
            controls_list.append(cases)
            tests.extend(trials)
            print(filename, info['eligible'], info['sharp'], info['stable'], flush=True)
    cases = pd.concat(controls_list, ignore_index=True)
    trials = pd.concat(tests, ignore_index=True)
    summary, files, days = summarize(cases, trials)
    for name, table in [('inventory', pd.DataFrame(inventory)),
                        ('map_steps', pd.DataFrame(transitions, columns=['file', 'second', 'degrees'])),
                        ('tiles', cases), ('copies', trials), ('thresholds', summary),
                        ('files', files), ('dates', days)]:
        table.to_csv(out/(name+'.csv'), index=False, float_format='%.12g')
    print(summary.loc[summary.cut == 15, ['group','n','J','P','dates','jump','persistent']].to_string(index=False))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('src', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('panel', choices=['early', 'later'])
    args = parser.parse_args()
    run(args.src, args.out, args.panel)
