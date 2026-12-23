"""Transfer a fixed forecast of a wearer's post-buzz pause. See tempo-pause-plan.md."""
import argparse
import csv
from collections import Counter
from dataclasses import dataclass
import hashlib
import math
from pathlib import Path

import numpy as np

TRAIN = ('dswp/buzz_events.csv',
         '69c6d1d6d615d947f16f199446d461ea818a8e12ec5cb0d04243f8f450e9bf2a')
TEST = ('ceti2024/buzz_features.csv',
        '1092f1b5675224e77d856a7d792e79bb1123b18736805dc034972a4c23945d27')
BASE = ('duration', 'depth', 'velocity', 'order')
MODELS = {'primary': BASE, 'prior': BASE+('prior',), 'ramp': BASE+('ramp',),
          'acoustic': ('duration', 'order'), 'mean': BASE+('average',)}
NAMES = ('constant', 'rate', 'base', 'full')


def number(value):
    return float(value) if value else math.nan


def read(root, source):
    name, digest = source
    f = root / 'data' / name
    if hashlib.sha256(f.read_bytes()).hexdigest() != digest:
        raise ValueError(f'Wrong input {name}')
    old = source == TRAIN
    data, pauses, last = [], {}, Counter()
    with f.open(newline='', encoding='utf8') as stream:
        for index, r in enumerate(csv.DictReader(stream), 2):
            unit = r['deployment_id' if old else 'unit_id']
            dive = (unit, r['dive_id'])
            k = int(r['buzz_order_in_dive'])
            if k < 1 or (dive, k) in pauses:
                raise ValueError((name, index))
            y = number(r['post_buzz_pause_s'])
            pauses[dive, k] = y
            last[dive] = max(last[dive], k)
            duration, rate = map(number, (r['buzz_duration_s'], r['median_click_rate_hz']))
            if min(duration, rate) <= 0 or y < 0:
                raise ValueError((name, index, 'unexpected range'))
            data.append(dict(row=index, event=r.get('event_id'), unit=unit, dive=dive, k=k,
                             group=r['individual_id'] if old else unit, pause=y,
                             rate=math.log(rate), duration=math.log(duration), order=math.log1p(k),
                             depth=number(r['avg_depth_m' if old else 'depth_mean_m']),
                             velocity=number(r['pre_buzz_vertical_velocity_m_s' if old else
                                               'pre_buzz_vertical_speed_mps']),
                             ramp=math.log1p(number(r['ramp_up_duration_s'])),
                             speed=math.log(number(r['avg_speed_3d_m_s' if old else 'speed_3d_mps'])),
                             adaptive=math.log(number(r['pitch_adaptive_speed_3d_m_s' if old
                                                        else 'speed_3d_mps'])),
                             average=math.log((int(r['n_clicks'])-1)/duration)))
    for r in data:
        dive, k = r['dive'], r['k']
        r['prior'] = math.log1p(pauses.get((dive, k-1), math.nan))
        r['last'] = k == last[dive]  # exclusion diagnostic only
    print(name, len(data), 'missing pause', sum(not math.isfinite(x['pause']) for x in data),
          'missing and final', sum(x['last'] and not math.isfinite(x['pause']) for x in data))
    return data


def eligible(data, features):
    return [r for r in data if all(math.isfinite(r[k]) for k in features+('pause', 'rate'))]


def weights(rows, key='group'):
    counts = Counter(r[key] for r in rows)
    return np.array([1/(len(counts)*counts[r[key]]) for r in rows])


def column(rows, key):
    return np.array([r[key] for r in rows])


def indices(rows, key):
    out = {}
    for i, r in enumerate(rows):
        out.setdefault(r[key], []).append(i)
    return out


@dataclass
class Fit:
    features: tuple
    center: np.ndarray
    slope: np.ndarray
    intercept: np.ndarray

    def predict(self, rows):
        x = np.array([[r[k] for k in self.features] for r in rows])
        result = (x-self.center) @ self.slope + self.intercept
        return np.clip(result, 0, [np.inf, 1])


def fit(rows, features):
    w = weights(rows)
    x = np.array([[r[k] for k in features] for r in rows], dtype=float)
    y = column(rows, 'pause')
    targets = np.column_stack([np.log1p(y), y > 6])
    center, intercept = w @ x, w @ targets
    sd = np.sqrt(w @ ((x-center)**2))
    if np.any(sd == 0):
        raise ValueError('Constant input')
    z = (x-center)/sd
    a = z.T * w
    coef = np.linalg.solve(a @ z + .01*np.eye(len(features)), a @ (targets-intercept))
    return Fit(features, center, coef/sd[:,None], intercept)


def errors(y, pred):
    return np.column_stack(((np.log1p(y)-pred[:,0])**2,
                            abs(y-np.expm1(pred[:,0])), ((y > 6)-pred[:,1])**2))


def fmt(values):
    return ' '.join(f'{x:.10f}' for x in values)


def alignment(test, full, observed):
    # Reuse the fitted model. Change only the rate term at prediction.
    w = weights(test)
    rate = column(test, 'rate')
    features = np.array([[r[k] for k in full.features] for r in test])
    fixed = (features-full.center) @ full.slope[:,0]+full.intercept[0]
    y = np.log1p(column(test, 'pause'))
    rng = np.random.default_rng(20261221)
    null = np.zeros(9999)
    for dive, ix in sorted(indices(test, 'dive').items()):
        order = sorted(ix, key=lambda i: test[i]['k'])
        v = rate[order]
        costs = []
        for j in range(len(ix)):
            z = fixed[order]+(np.roll(v, j)-v)*full.slope[-1,0]
            costs.append(w[order] @ (np.maximum(0,z)-y[order])**2)
        null += np.array(costs)[rng.integers(len(ix), size=len(null))]
    print('rotation', 1+int(np.sum(null <= observed+1e-12)), '/', len(null)+1,
          'mean loss', f'{null.mean():.10f}')


def audit(test, losses, full):
    gain = losses['base']-losses['full']
    groups = indices(test,'unit')
    means = []
    for u, ix in sorted(groups.items()):
        means.append(gain[ix,0].mean())
        print(u, len(ix), 'base', fmt(losses['base'][ix].mean(0)),
              'full', fmt(losses['full'][ix].mean(0)), 'gain', fmt(gain[ix].mean(0)))
    means = np.array(means)
    print('unit wins', int(sum(means > 0)), 'of', len(means))
    print('drop one unit in sorted order', fmt((means.sum()-means)/(len(means)-1)))
    rng = np.random.default_rng(577)
    boot = rng.choice(means, size=(10000,len(means)), replace=True).mean(axis=1)
    print('unit bootstrap', fmt(np.quantile(boot,[.025,.975])))
    for name, mask in [('omit singleton', [len(groups[r['unit']]) > 1 for r in test]),
                       ('omit last', [not r['last'] for r in test])]:
        subset = [r for r, keep in zip(test,mask) if keep]
        print(name, len(subset), 'gain', fmt(weights(subset) @ gain[mask]))
    alignment(test, full, weights(test) @ losses['full'][:,0])


def diagnostics(train, test, pred, losses):
    # Follow-up only. No residual or later sample enters the predictors.
    gain = (losses['base']-losses['full'])[:,0]
    w = weights(test)
    print('event wins, losses, ties', int(sum(gain > 0)), int(sum(gain < 0)), int(sum(gain == 0)))
    print('equal dives', fmt([weights(test,'dive') @ gain]))
    y = column(train, 'pause')
    s = np.argsort(y)
    median = y[s[np.searchsorted(np.cumsum(weights(train)[s]),.5)]]
    obs = column(test,'pause')
    print('training median and MAE', fmt([median, w @ abs(median-obs)]))
    for i in (np.argmax(w*gain), np.argmin(w*gain)):
        keep = np.arange(len(test)) != i
        left = [r for j,r in enumerate(test) if j != i]
        print('influence', test[i]['row'], test[i]['unit'], 'seconds actual, base, full',
              fmt([obs[i],np.expm1(pred['base'][i,0]),np.expm1(pred['full'][i,0])]),
              'weighted gain, gain after deletion',fmt([w[i]*gain[i],weights(left) @ gain[keep]]))
    centered = {}
    for name in ('base','full'):
        err = pred[name][:,0] - np.log1p(obs)
        for ix in indices(test,'dive').values():
            err[ix] -= err[ix].mean()
        centered[name] = w @ (err**2)
    within = centered['base']-centered['full']
    print('within and between', fmt([within, w @ gain - within]))


def run(train, test, label, features, details):
    train = eligible(train, features)
    test = eligible(test, features)
    w = weights(test)
    y = column(test,'pause')
    print(label, 'rows, units, dives, >6')
    for split in (train,test):
        print(len(split),len(indices(split,'group')),len(indices(split,'dive')),
              int(sum(column(split,'pause') > 6)))
    pred, losses = {}, {}
    for name, cols in zip(NAMES, ((), ('rate',), features, features+('rate',))):
        model = fit(train,cols)
        pred[name] = model.predict(test)
        losses[name] = errors(y,pred[name])
        print(name, fmt(w @ losses[name]), 'pooled', fmt(losses[name].mean(axis=0)))
    gain = w @ (losses['base']-losses['full'])
    print('gain', fmt(gain), 'relative',fmt(gain / (w @ losses['base'])))
    print('log rate slopes',fmt(model.slope[-1]))
    if label == 'primary':
        audit(test,losses,model)
        diagnostics(train,test,pred,losses)
    for i,r in enumerate(test):
        values = [pred[n][i,j] for j in (0,1) for n in NAMES]
        details.append([label,r['row'],r['unit'],r['dive'][1],r['k'],r['pause'],*values,
                        *losses['base'][i],*losses['full'][i]])


def rivals(train, test):
    # Post hoc. Keep all original forecasts fixed, add separate diagnostic fits.
    def compare(a, b, label, features):
        w = weights(b)
        y = np.log1p(column(b,'pause'))
        base = fit(a,features)
        full = fit(a,features+('rate',))
        pred = [model.predict(b)[:,0] for model in (base,full)]
        err = np.array([(v-y)**2 for v in pred])
        diff = err[0]-err[1]
        print('rival',label,len(a),len(b),'base, full, gain, pooled gain, slope',
              fmt([*(err @ w), w @ diff, diff.mean(),full.slope[-1,0]]))

    for speed in ('speed','adaptive'):
        cols = BASE+('ramp',speed)
        a,b = (eligible(rows,cols) for rows in (train,test))
        compare(a,b,speed+' subset',BASE)
        compare(a,b,speed+' context',cols)
    a,b = (eligible(rows,MODELS['prior']) for rows in (train,test))
    compare(a,b,'forward',BASE)
    def earlier(rows):
        return [dict(r,pause=math.expm1(r['prior'])) for r in rows]
    compare(earlier(a),earlier(b),'backward',BASE)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('--details',type=Path)
    parser.add_argument('--clicks',action='store_true',help='also check the DSWP detector file')
    args = parser.parse_args()
    train, test = read(args.root,TRAIN), read(args.root,TEST)
    print('errors in order: log MSE, seconds MAE, Brier >6 s')
    details = []
    for name, features in MODELS.items():
        run(train,test,name,features,details)
    if args.clicks:
        from runpy import run_path
        check = run_path(str(Path(__file__).with_name('tempo_pause_rate.py')))['check']
        bad = check(args.root / 'data' / TRAIN[0], args.root / 'data/dswp/buzz_clicks.csv')
        run([r for r in train if r['event'] not in bad],test,'short-gaps',BASE,details)
    rivals(train,test)
    if args.details:
        with args.details.open('x',newline='') as f:
            writer = csv.writer(f, delimiter='\t',lineterminator='\n')
            writer.writerow(['variant','row','unit','dive','order','pause',*NAMES,
                             'const6','rate6','base6','full6','base_mse','base_mae','base_brier',
                             'full_mse','full_mae','full_brier'])
            writer.writerows(details)


if __name__ == '__main__':
    main()
