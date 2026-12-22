"""I5 · Do pulse spacing and rhythm contribute distinct information across three label tasks? See pulse-and-rhythm-plan.md for the fixed comparison."""
import argparse
import csv
import hashlib
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path
from types import SimpleNamespace as NS

import numpy as np

F = {'break_s': 10, 'min_dates': 3, 'ridge': 0.05}
log, lp = math.log, math.log1p
CONTEXT = Path(__file__).resolve().parent / 'galapagos-ocean/extensions/dominica'
HASHES = (
    "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "dbd6385981db117d575a95a392780383fd48b57b8f88bed53fe865ec57a45eda",
    "17cb8518603603691ff54dde4b3505e41c79c8f2ef67a47d6b1da7baaf3b6304",
    "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
)


def inputs(args):
    paths = [args.retagged, CONTEXT/'retag_context.csv', CONTEXT/'deployments.csv']
    paths.append(args.pacific)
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
            motion = [float(c[k]) for k in ('depth_m','vertical_ms','pitch_deg',
                                           'roll_abs_deg','heading_change_deg','accel_norm_sd')]
            pulse = [float(x[f'IPI{j}'] or 0) for j in range(1,6)] if n == 5 else []
            pulse = [v for v in pulse if v > 0]
            seg.append(NS(t=t,end=t+sum(g),g=g,n=n,d=sum(g),role=int(x['Whale']),
                          focal=x['Focal']=='1.0',day=meta['date'],tag=tag,key=i,
                          unit=meta['unit'],wearer=meta['wearer_code'],motion=motion,
                          pulse=log(np.median(pulse)) if len(pulse)>=3 else None))
        if seg:
            yield seg


def record(x, y, base, key=None, **blocks):
    return dict(day=x.day, tag=x.tag, key=x.key if key is None else key,
                y=y, base=base, **blocks)


from datetime import date

def acoustic(x):
    return [log(x.d), *list(x.g/x.d)]


def layers(seg, candidates, data):
    prior = None
    for x in seg:
        if not x.focal:
            continue
        if x.pulse is not None:
            if x.wearer:
                candidates.append(x)
            if prior and prior.pulse is not None and x.t-prior.t<=10:
                m = np.subtract(x.motion,prior.motion)
                data['I5_speed'].append(record(x,m[1],[m[0],*m[2:],x.t-prior.t],
                    pulse=[x.pulse-prior.pulse],timing=np.subtract(acoustic(x),acoustic(prior))))
        prior = x


def labels(candidates, pacific, data, audit):
    days = defaultdict(set)
    units = defaultdict(set)
    for x in candidates:
        days[x.wearer].add(x.day)
        units[x.unit].add(x.wearer)
    ids = sorted(k for k,v in days.items() if len(v)>=2)
    audit['repeated_codes'] = ids
    audit['same_unit'] = {}
    for unit, members in units.items():
        sub = sorted(set(ids)&members)
        if unit and len(sub)>=2:
            audit['same_unit'][unit] = sub
    for x in candidates:
        if x.wearer in ids:
            for name, pool in [('I5_wearer',ids),('I5_unit_'+x.unit,audit['same_unit'].get(x.unit,[]))]:
                if x.wearer in pool:
                    data[name].append(record(x,[int(z==x.wearer) for z in pool],x.motion,
                                             pulse=[x.pulse],timing=acoustic(x)))
    rows = []
    for i,x in enumerate(pacific,2):
        if x['loc']!='GAL' or x['nclicks']!='5' or x['clan_name'] in ('','#N/A'):
            continue
        d = x['date']
        if len(d)!=10 or date.fromisoformat(d).year!=int(x['year']):
            continue
        g = np.array([float(x[f'ICI{j}']) for j in range(1,5)])
        if np.all(g>0):
            rows.append((d,i,x['grpvar'],x['clan_name'],g))
    assert len({(d,z) for d,i,z,k,g in rows})==len({d for d,*_ in rows})==len({z for d,i,z,k,g in rows})
    clans = sorted({k for d,i,z,k,g in rows})
    audit['clans'] = clans
    for d,i,z,k,g in rows:
        year = int(d[:4])-2000
        data['I5_clan'].append(dict(day=d,key=i,tag=z,y=[int(k==c) for c in clans],
                                  base=[year,year**2,log(sum(g))],timing=g/sum(g)))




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
    if task=='I5_clan':
        return 'class', {'timing':['timing']}, []
    a,b = 'pulse','timing'
    mode = 'reg' if task=='I5_speed' else 'class'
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
    parser.add_argument("pacific", type=Path)
    parser.add_argument("--table", choices=("summary","daily","support"), default="summary")
    args = parser.parse_args()
    raw, ctx, tags, pacific = inputs(args)
    audit = Counter()
    data = defaultdict(list)
    scores = Scores()
    candidates = []
    for seg in segments(raw, ctx, tags, audit):
        layers(seg, candidates, data)
    assert audit["kept"] == 3581
    labels(candidates, pacific, data, dict(audit))
    for task, rows in sorted(data.items()):
        scores.model(task, 'all', rows)
    scores.model('I5_clan', 'years', data['I5_clan'])
    result = getattr(scores, args.table)
    writer = csv.DictWriter(sys.stdout, fieldnames=list(result[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(result)


if __name__ == "__main__":
    main()
