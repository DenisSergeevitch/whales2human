"""I2 · Can another start add timing information while own history predicts form? See onset-and-form-plan.md for the fixed comparison."""
import argparse
import csv
import hashlib
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path
from types import SimpleNamespace as NS

import numpy as np

F = {'break_s': 10, 'min_dates': 3, 'ridge': 0.05, 'edge_s': 2}
log, lp = math.log, math.log1p
CONTEXT = Path(__file__).resolve().parent / 'galapagos-ocean/extensions/dominica'
HASHES = (
    "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "dbd6385981db117d575a95a392780383fd48b57b8f88bed53fe865ec57a45eda",
    "17cb8518603603691ff54dde4b3505e41c79c8f2ef67a47d6b1da7baaf3b6304",
)


def inputs(args):
    paths = [args.retagged, CONTEXT/'retag_context.csv', CONTEXT/'deployments.csv']
    tables = []
    for path, expected in zip(paths, HASHES, strict=True):
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f'Unexpected input version for {path.name}')
        with path.open(encoding='utf-8-sig') as stream:
            tables.append(list(csv.DictReader(stream)))
    calls, ctx, tags = tables[:3]
    assert len(calls) == len(ctx) == 3933 and len(tags) == 23
    assert len({t['tag'] for t in tags}) == 23
    for i, (x, c) in enumerate(zip(calls, ctx, strict=True), 2):
        assert int(c['row']) == i and x['Tag'] == c['tag']
        assert (x['Focal'] == '1.0') == (x['Whale'] == '1')
    return calls, ctx, {t['tag']:t for t in tags}, tables[-1] if len(tables)==4 else None


def segments(raw, ctx, tags, audit):
    groups = defaultdict(list)
    for i, (x, c) in enumerate(zip(raw, ctx, strict=True), 2):
        groups[x['Tag'], x['REC']].append((float(x['TsTo']), i, x, c))
    assert len(groups) == 233
    for (tag, rec), rows in groups.items():
        meta = tags[tag]
        counts = Counter(r[0] for r in rows)
        seg = []
        for t, i, x, c in sorted(rows):
            n = int(x['nClicks'])
            g = np.array([float(x[f'ICI{j}'] or 0) for j in range(1, min(n,41))])
            bad = next((k for k,b in [
                ('tie', counts[t] > 1), ('role', x['Focal'] not in ('0.0','1.0')),
                ('release', c['motion'] != 'ok'), ('dual', c['dual_credit'] != '0'),
                ('gap', not (2 <= n <= 41 and np.all(g > 0))),
                ('duration', abs(sum(g)-float(x['Duration'])) > .0001)] if b), None)
            if bad or (seg and t-seg[-1].t > F['break_s']):
                if seg:
                    yield seg
                seg = []
            if bad:
                audit[bad] += 1
                continue
            audit['kept'] += 1
            seg.append(NS(t=t,end=t+sum(g),g=g,n=n,d=sum(g),role=int(x['Whale']),
                          focal=x['Focal']=='1.0',day=meta['date'],tag=tag,key=i))
        if seg:
            yield seg


def shape(x):
    return [x.n, log(x.d), log(x.g[0]), int(x.n==5)] + (
        list(x.g / x.d) if x.n==5 else [0.]*4)


def record(x, y, base, key=None, **blocks):
    return dict(day=x.day, tag=x.tag, key=x.key if key is None else key,
                y=y, base=base, **blocks)


def history(seg, t):
    before = [x for x in seg if x.t < t]
    own = [x for x in before if x.focal]
    other = [x for x in before if not x.focal]
    if len(own)<2 or not other or any(x.end>t for x in own):
        return None
    age = t-own[-1].end
    base = [lp(age)] + [age<=cut for cut in (.5,1,2,4)] + [
        lp(own[-1].t-own[-2].t), sum(t-x.t<=10 for x in own),
        sum(1<t-x.t<=10 for x in other), lp(t-seg[0].t), any(t-x.t>1 for x in other)]
    return own, other, base, [other[-1].t>=t-1]


def clocks(seg, data):
    for j in range(1, math.floor(seg[-1].t-seg[0].t)):
        t = seg[0].t+j
        edge = seg[-1].t-(t+1)
        if edge < F['edge_s']:
            continue
        hist = history(seg,t)
        if hist is None:
            continue
        own, other, b, cue = hist
        key = f'{seg[0].key}_{j}'
        events = [x for x in seg if t<=x.t<t+1]
        first = next((x for x in events if x.focal),None)
        future = any(t+1<=x.t<t+2 and not x.focal for x in seg)
        r = record(seg[0], int(first is not None), b, key, past=cue, future=[future])
        data['I2_when'].append(r)
        if edge>=5:
            data['I2_inside'].append(r)
        done = [x for x in other if x.end<=t]
        if first and done:
            for name, y in [('count', first.n), ('duration', log(first.d)),
                            ('shares', first.g/first.d if first.n==5 else None)]:
                if y is not None:
                    data['I2_'+name].append(record(first,y,b+cue,own=shape(own[-1]),
                                                   other=shape(done[-1])))


def multiclass(pred):
    # Euclidean projection onto the probability simplex
    s = np.sort(pred,axis=1)[:,::-1]
    costs = (np.cumsum(s,axis=1)-1)/np.arange(1,s.shape[1]+1)
    return np.maximum(pred-costs.max(axis=1,keepdims=True),0)


def fit(x,y,day,train,test,mode):
    assert not set(day[train]) & set(day[test])
    _,idx,n = np.unique(day[train],return_inverse=True,return_counts=True)
    w = 1/(len(n)*n[idx])
    assert np.isclose(w.sum(),1)
    mu = w@x[train]
    sd = np.sqrt(w@((x[train]-mu)**2))
    z = (x-mu)/np.where(sd>1e-10,sd,1)
    mean = w@y[train]
    lhs = z[train].T*w
    beta = np.linalg.solve(lhs@z[train]+F['ridge']*np.eye(z.shape[1]),lhs@(y[train]-mean))
    pred = mean+z[test]@beta
    return multiclass(pred) if mode=='class' else np.clip(pred,0,1) if mode=='bin' else pred


def design(task):
    if task in ('I2_when','I2_inside'):
        return 'bin', {'past':['past'],'future':['future']}, [('future','past')]
    a,b = 'own','other'
    mode = 'reg'
    return mode, {a:[a],b:[b],'both':[a,b]}, [(b,a),(a,'both'),(b,'both')]


class Scores:
    def __init__(self):
        self.daily,self.summary,self.support = [],[],[]
        self.details = []

    def compare(self,task,scope,label,rows):
        # rows are date, n, baseline loss, augmented loss (or expected/observed counts per trial).
        if len(rows)<F['min_dates']:
            return
        for d,n,a,b in rows:
            self.daily.append(dict(task=task,scope=scope,test=label,date=d,n=n,
                                   baseline=a,expanded=b,gain=a-b))
        a,b = np.array([r[2:] for r in rows]).T
        g = a-b
        n = len(g)
        deleted = (g.sum()-g)/(n-1)
        self.summary.append(dict(task=task,scope=scope,test=label,rows=sum(r[1] for r in rows),
            dates=n,baseline=a.mean(),expanded=b.mean(),gain=g.mean(),wins=int(sum(g>0)),
            delete_min=deleted.min(),delete_max=deleted.max(),
            consistent=bool(g.mean()>0 and sum(g>0)>n/2 and deleted.min()>0)))

    def model(self,task,scope,rows):
        mode,blocks,pairs = design(task)
        day = np.array([x['day'] for x in rows])
        y = np.array([x['y'] for x in rows],float).reshape(len(rows),-1)
        fold = np.array([d[:4] for d in day]) if scope=='years' else day
        loss = {}
        eligible = []
        for v in np.unique(fold):
            train,test = fold!=v,fold==v
            if mode=='class' and np.any((y[train].sum(axis=0)==0)&(y[test].sum(axis=0)>0)):
                continue
            eligible.append(v)
        keep = np.isin(fold,eligible)
        days = np.unique(day[keep])
        ok = len(days)>=F['min_dates'] and len(eligible)>=2
        self.support.append(dict(task=task,scope=scope,candidates=len(rows),eligible=int(sum(keep)),
            days=len(days),folds=len(eligible),positive=int(y[keep].sum()) if mode=='bin' else '',
            status='scored' if ok else 'blocked'))
        if not ok:
            return
        for name,keys in {'base':[],**blocks}.items():
            x = np.array([[v for k in ['base']+keys for v in r[k]] for r in rows],float)
            assert np.isfinite(x).all() and np.isfinite(y).all()
            pred = np.full_like(y,np.nan)
            for v in eligible:
                train,test = fold!=v,fold==v
                pred[test] = fit(x,y,day,train,test,mode)
            assert np.isfinite(pred[keep]).all()
            if mode=='class':
                assert np.allclose(pred[keep].sum(axis=1),1)
            err = (y-pred)**2
            loss[name] = err.sum(axis=1) if mode=='class' else err.mean(axis=1)
        for a,b in [('base',k) for k in blocks]+pairs:
            for st in (['','same','mixed'] if task=='I4' and a=='add' else ['']):
                mask = keep & np.array([not st or r['stratum']==st for r in rows])
                bydate = []
                for d in np.unique(day[mask]):
                    sel = mask & (day==d)
                    bydate.append((d,int(sum(sel)),loss[a][sel].mean(),loss[b][sel].mean()))
                self.compare(task,scope,b+'-'+a+('_'+st if st else ''),bydate)



def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("retagged", type=Path)
    parser.add_argument("--table", choices=("summary","daily","support"), default="summary")
    args = parser.parse_args()
    raw, ctx, tags, pacific = inputs(args)
    audit = Counter()
    data = defaultdict(list)
    scores = Scores()
    for seg in segments(raw, ctx, tags, audit):
        clocks(seg, data)
    assert audit["kept"] == 3581
    for task,rows in sorted(data.items()):
        scores.model(task, 'all', rows)
        scores.model(task, 'omit061', [r for r in rows if r['tag'] != 'sw061b'])
    result = getattr(scores, args.table)
    writer = csv.DictWriter(sys.stdout, fieldnames=list(result[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(result)


if __name__ == "__main__":
    main()
