"""Exploratory paired Brier comparisons with and without observed label history."""
import csv, sys
from pathlib import Path
import numpy as np
from scipy.special import expit
from scipy.io import loadmat
from collections import defaultdict
base = Path(__file__).resolve().parent
sys.path.insert(0, str(base.parent))
import caller_state_score as cs
from recipient_turn import PRIMARY, sensors
def load_labels(root):
    assert len(set(PRIMARY.values())) == len(PRIMARY)
    with (root/'Assayag/roles.csv').open() as f:
        return {r['codaNUM2018']: r for r in csv.DictReader(f)}


tables = defaultdict(list)


def emit(table, **row):
    tables[table].append(row)


def build(auto, root, labels):
    panel = cs.panel(root, auto)
    for tag, date in PRIMARY.items():
        subset = [r for r in panel if r['tag'] == tag]
        if not subset:
            continue
        assert len({labels[r['code']]['Name'] for r in subset}) == 1
        p, pitch, axis = sensors(root, tag, date)
        head = loadmat(root / 'S06' / f'sw{date[2:4]}_{tag}prh10.mat', variable_names=['head'], squeeze_me=True)['head']
        # All marked calls, irrespective of label availability, for activity features.
        times = sorted((float(r['TsTo']) for r in labels.values() if r['Tag'] == 'sw' + tag))
        # One block can contain multiple dives. Never split a deep excursion.
        shallow = np.flatnonzero(p <= 5)
        cuts = shallow[299:][shallow[299:] - shallow[:-299] == 299]
        block = 0
        last = None
        for r in subset:
            lab = labels[r['code']]
            t = float(lab['TsTo'])
            i = int(t * 10)
            if i < 600 or i + 600 >= len(p):
                continue
            if last is not None and t-last>=180 and np.searchsorted(cuts, i-600)>np.searchsorted(cuts, int(last*10)+900):
                block += 1
            last = t
            j = np.searchsorted(times, t)
            h = j
            while h and t - times[h - 1] <= 60 and (times[h] - times[h - 1] <= 10):
                h -= 1
            v = (p[i] - p[i - 100]) / 10
            w = (p[i - 100] - p[i - 300]) / 20
            phase = 'down' if v > 0.5 else 'up' if v < -0.5 else 'level'
            turn = np.linalg.norm(axis(i) - axis(i - 100))
            r.update(block=tag+'-'+str(block), time=t, phase=phase, animal=lab['Name'],
                elapsed=t/3600, clock=np.log1p(t-times[h]), recent=j-np.searchsorted(times, t-30),
                since=np.log1p(min(t-times[j-1], 60) if j else 60), v=v, w=w, speed=abs(v),
                change=v-w, tilt_sd=pitch[i-100:i].std(), turn=turn,
                sinhead=np.sin(head[i]), coshead=np.cos(head[i]), lead=p[i+600], past=p[i-600])
            assert abs(p[i] - r['depth']) < 1e-08
            yield r


def evaluate(auto, history):
    rows = list(build(auto, root, labels))
    panel = ('auto' if auto else 'manual') + ('_history' if history else '')
    tags = np.array([r['tag'] for r in rows])
    blocks = np.array([r['block'] for r in rows])
    y = np.array([r['y'] for r in rows])
    d = np.array([r['depth'] for r in rows])
    animals = np.array([r['animal'] for r in rows])
    basic = ['duration', 'clicks'] + (['history', 'previous'] if history else [])
    ctx = basic + 'elapsed clock recent since v w speed change down up pitch tilt_sd turn sinhead coshead'.split()
    variants={'rhythm':basic, 'rhythm_now':basic+['depth'], 'context':ctx, 'now':ctx+['depth'],
              'minus60':ctx+['past'], 'plus60':ctx+['lead'], 'both_lags':ctx+['past', 'lead'],
              'lags_now':ctx+['past', 'lead', 'depth']}
    # Post hoc ablation ladder on the same folds.
    for name, extra in [('time', 'elapsed clock recent since'), ('motion', 'elapsed clock recent since v w speed change down up')]:
        variants[name] = basic + extra.split()
        variants[name + '_now'] = variants[name] + ['depth']
    for split in ['day', 'within', 'animal']:
        pred = {k: np.full(len(y), np.nan) for k in variants}
        fold = tags if split == 'day' else blocks if split == 'within' else animals
        for key in sorted(set(fold)):
            test = fold == key
            train = ~test
            if split=='within':
                train &= tags == tags[test][0]
                if not train.any():
                    continue
                t = np.array([r['time'] for r in rows])
                assert min(abs(t[train, None] - t[test]).ravel()) >= 180
            assert not set(blocks[test]).intersection(blocks[train])
            if len(set(y[train])) < 2:
                continue
            types = sorted(set((r['kind'] for r, k in zip(rows, train) if k)))
            for name, features in variants.items():
                x = np.array([[r[k] for k in features] + [r['kind'] == q for q in types] for r in rows], float)
                if name in ('context', 'now'):
                    assert not {'lead', 'past'}.intersection(features)
                logits, _ = cs.fit(x[train], y[train], x[test])
                pred[name][test] = expit(logits)
        valid = np.isfinite(pred['context'])
        assert all((np.array_equal(np.isfinite(v), valid) for v in pred.values()))
        loss = {k: (v - y) ** 2 for k, v in pred.items()}
        for i in np.flatnonzero(valid):
            emit('predictions', phase=rows[i]['phase'], depth=d[i], panel=panel, split=split, tag=tags[i], code=rows[i]['code'], block=blocks[i], y=y[i], **{k:v[i] for k, v in pred.items()})

        def result(idx):
            # Score within-block variation separately. Centring uses outcomes
            # only to evaluate paired residuals, never to fit or predict.

            def centered(model):
                res = pred[model] - y
                return sum(np.sum((res[q]-res[q].mean())**2)
                           for key in set(blocks[idx]) for q in [idx & (blocks==key)])/idx.sum()
            err = {k: v[idx].mean() for k, v in loss.items()}
            return dict(**err, centered_gain=centered('context')-centered('now'), gain=err['context']-err['now'], gain_over_lags=err['both_lags']-err['lags_now'])
        daily = []
        for tag in sorted(set(tags)):
            mask = tags == tag
            idx = mask & valid
            if split=='day':
                for stage in ['up', 'level', 'down']:
                    sel = idx & np.array([r['phase'] == stage for r in rows])
                    if sel.any():
                        emit('phase', panel=panel, tag=tag, phase=stage, n=sum(sel), sd_m=d[sel].std(), **result(sel))
            meta=dict(panel=panel, split=split, tag=tag, date=PRIMARY[tag], animal=animals[mask][0], available=sum(mask), blocks=len(set(blocks[mask])), n=sum(idx), i=sum(y[idx]))
            if not idx.any():
                emit('excluded', **meta)
                continue
            err = result(idx)
            daily.append(err)
            emit('daily', **meta, **err)
        if daily:
            avg = {k: np.mean([z[k] for z in daily]) for k in daily[0]}
            gains = np.array([z['gain'] for z in daily])
            omit = (gains.sum() - gains) / (len(gains) - 1)
            emit('summary', panel=panel, split=split, n=sum(valid), dates=len(daily), wins=sum(gains>0), min_omit=omit.min(), max_omit=omit.max(), **avg)
    # Descriptive depth overlap and variation. No labels enter.
    for tag in sorted(set(tags)):
        idx = tags == tag
        group = defaultdict(list)
        for r in rows:
            if r['tag'] == tag:
                group[r['block'], r['phase']].append(r['depth'])
        emit('support', panel=panel, tag=tag, blocks=len(set(blocks[idx])), n=sum(idx), depth_sd=d[idx].std(),
             within_phase_block_sd=np.sqrt(sum(len(v)*np.var(v) for v in group.values())/sum(idx)),
             past_corr=np.corrcoef(d[idx], [r['past'] for r in rows if r['tag']==tag])[0, 1],
             future_corr=np.corrcoef(d[idx], [r['lead'] for r in rows if r['tag']==tag])[0, 1])

if __name__ == '__main__':
    root = Path(sys.argv[1])
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=False)
    labels = load_labels(root)
    for auto in (False, True):
        for history in (False, True):
            evaluate(auto, history)
    for name, data in tables.items():
        with (out/(name+'.csv')).open('w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=data[0])
            writer.writeheader()
            writer.writerows(data)
