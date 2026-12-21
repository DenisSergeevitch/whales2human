"""A chronological vs order-blind forecast of the next annotated turn. See context-plan.md."""
import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import file_digest
from itertools import accumulate, combinations, product
import json
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.optimize import minimize
from scipy.special import softmax, log_softmax

T = 1_000_000
DELAY = 750_000
PRIMARY = 'sw106a sw114b sw119a sw061b sw078a sw085a sw090a'.split()
DAYS = [tag[2:5] for tag in PRIMARY]
EXTRA = ['103', '140', '143']
VIEW = [*PRIMARY, 'sw103a', 'sw140b', 'sw143a']
LIMIT = {'106':30625, '114':23360, '119':33440, '061':26800, '078':35570, '085':34230}
PINS = {p:h for h,p in (line.split() for line in Path(__file__).with_name(
    'inputs.sha256').read_text().splitlines())}
S19A = 'dswp-2014-2016-retagged-maor-2025.csv'
PINS[S19A] = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
COLUMNS = {'clock':16, 'current':24, 'bag':32, 'order':40}


def checked(folder, key):
    path = folder / key
    with path.open('rb') as f:
        if file_digest(f, 'sha256').hexdigest() != PINS[key]:
            raise ValueError(f'Unexpected version of {key}')
    return path


@dataclass
class Call:
    key: str
    rec: str
    role: int
    us: tuple
    good: bool

    @property
    def start(self):
        return self.us[0]

    @property
    def b(self):
        return int(self.role == 1)

    @property
    def gaps(self):
        return tuple(b-a for a,b in zip(self.us, self.us[1:]))

    def vector(self):
        gaps = [b-a for a,b in zip(self.us, self.us[1:]) if b <= self.start + DELAY]
        first, second = (gaps + [0, 0])[:2]
        return np.array([min(6, 1+len(gaps)), first/T, second/T, sum(gaps)/T])


def read_csv(folder, key, tags, source, cap):
    with checked(folder, key).open(encoding='utf-8-sig', newline='') as stream:
        for i, r in enumerate(csv.DictReader(stream), 2):
            tag = r.get('Tag', r['REC'][:6])
            if tag[2:5] not in tags:
                continue
            role = int(float(r['Whale']))
            n = int(r['nClicks'])
            ds = [round(T*float(r['ICI'+str(j)])) for j in range(1,min(n,cap+1))]
            ts = tuple(accumulate(ds, initial=round(float(r['TsTo'])*T)))
            good = role>0 and min(ds, default=1)>0
            if 'Focal' in r:
                good &= float(r['Focal']) == int(role == 1)
            yield Call(f'{source}:{i}', r['REC'], role, ts, good)


def match(a, b, n, tol):
    return len(a.us)>n and len(b.us)>n and all(
        abs(x-y)<=tol for x,y in zip(a.gaps[:n], b.gaps[:n]))


def screen(views):
    """Retrospective assignment checks. Keep questionable rows as barriers."""
    disputed = {'S01:2100','S01:2152'}
    drop = set(disputed)
    for tag, other in combinations(views, 2):
        if tag[:5] != other[:5]:
            continue
        for a,b in product(views[tag],views[other]):
            if not ((a.b and b.b) or a.key in disputed or b.key in disputed):
                continue
            if match(a,b,3,1000) or (len(a.us)==len(b.us)>=4 and match(a,b,len(a.us)-1,2000)):
                drop.update([a.key,b.key])
    for tag, calls in views.items():
        for a in calls:
            if a.key in drop:
                a.good = False
        print('view', tag, len(calls), 'cross/disputed', sum(a.key in drop for a in calls),
              'invalid total', sum(not a.good for a in calls))


def data(folder, transfer):
    views = defaultdict(list)
    retag = defaultdict(list)
    for a in read_csv(folder, S19A, DAYS,'retag',2):
        retag[a.rec[:6]].append(a)
    for a in read_csv(folder,'S01/sperm-whale-dialogues.csv',DAYS,'S01',28):
        tag = a.rec[:6]
        hits = [b for b in retag[tag] if abs(a.start-b.start)<=1000 and match(a,b,2,1000)]
        a.good &= len(hits)==1 and hits[0].good and hits[0].role==a.role
        views[tag].append(a)
    if transfer:
        import xlrd
        views['sw103a'].extend(read_csv(folder, S19A, ['103'],'sw103a',40))
        for key in sorted(k for k in PINS if k.startswith('S04/')):
            file = checked(folder,key)
            sheet = xlrd.open_workbook(str(file)).sheet_by_index(0)
            rows = []
            for j in range(1, sheet.nrows):
                v = sheet.row_values(j)
                ts = tuple(round(x*T) for x in v[4:4+int(v[0])])
                role = {1:1,0:2}.get(v[1],0)
                rows.append(Call(f'{file.stem}:{j+1}',file.stem,role,ts,role!=0))
            if not any(c.good for c in rows) or file.stem in ('sw140b_Coda_27','sw143a_Coda_8'):
                print('skipped',file.stem,len(rows))
            else:
                views[file.stem[:6]].extend(rows)
    screen(views)
    return views


def forecast_input(history, a):
    before = [c for c in history if not c.b]
    wear = [c for c in history if c.b]
    ages = [(a.start-c.start)/T for group in (before,wear)
            for c in reversed(group[-2:])]
    counts = [sum(a.start-c.start<=s*T for c in group)
              for s in (5,30) for group in (before,wear)]
    roles = [c.b for c in history]
    changes = sum(l!=r for l,r in zip(roles,roles[1:]+[0]))
    clock = [*np.log1p((ages+[30])[:4]),*counts,*roles[-3:],changes]
    w,c,o,r = (call.vector() for call in (wear[-1],a,before[-2],before[-1]))
    x = np.concatenate((clock,w,c,abs(c-w),(r+o)/2,abs(r-o),r-o,abs(c-r)-abs(c-o)))
    assert len(x)==COLUMNS['order']
    return x, wear[-1], all(z.role==a.role for z in before[-2:])


def eligible(seq, i, a, h):
    if not a.good:
        return 'credit'
    if any(c.start<=a.start+DELAY for c in seq[i+1:i+2]):
        return 'intervening'
    if len(a.us)<3 or a.us[2]>a.start+DELAY or min(a.gaps[:2])<15000:
        return 'opening'
    if any(not c.good for c in h):
        return 'history_credit'
    if sum(c.b for c in h)<1 or sum(not c.b for c in h)<2:
        return 'history_size'
    if any(b.start-c.start<=2000 for c,b in zip(h,h[1:]+[a])):
        return 'ties'
    if any(a.start-2000<=u<=a.start+DELAY for c in seq[:i] for u in c.us):
        return 'ongoing'
    if any(a.start-c.start<=T and c.us[2]<=a.start+DELAY and match(a,c,2,2000)
           for c in h if len(c.us)>2):
        return 'echo'
    return 'issued'


def span(c):
    if c.b and len(c.us)>=3 and min(c.gaps[:2])>=15000:
        return (c.us[2]-c.start)/T


def opportunities(views):
    rows = []
    for tag in VIEW:
        segments = defaultdict(list)
        for c in views.get(tag,[]):
            segments[c.rec].append(c)
        if not segments:
            continue
        count = Counter()
        for rec, calls in sorted(segments.items()):
            seq = sorted(calls,key=lambda c:(c.start,int(c.key.split(':')[-1])))
            for i,a in enumerate(seq):
                if a.b or not a.role:
                    continue
                count['A'] += 1
                h = [c for c in seq[:i] if c.start>=a.start-30*T]
                why = eligible(seq,i,a,h)
                count[why] += 1
                if why!='issued':
                    continue
                x,w,same = forecast_input(h,a)
                t = a.start+DELAY
                row = dict(id=a.key, rec=rec, day=tag[2:5], tick=t//100000,
                           x=x.tolist(), same=same if tag[2:5] not in EXTRA[1:] else None,
                           prior=span(w) if len(w.us)>=3 and w.us[2]<=t else None, target=None, next=None, span=None, wait=None,
                           clean=False, move=None, tempo=None)
                rows.append(row)
                if i+1==len(seq) or seq[i+1].start>t+8*T:
                    count['unknown'] += 1
                    continue
                b = seq[i+1]
                if not b.good or (i+2<len(seq) and seq[i+2].start-b.start<=2000):
                    count['uncertain_next'] += 1
                    continue
                dt = b.start-t
                clear = dt>250000 and all(c.us[-1]<b.start for c in seq[:i+1])
                row.update(target=2*(1-b.b)+int(dt>T),next=b.key,span=span(b),
                           wait=dt/T,clean=clear)
                count['scored'] += 1
        print('selection',tag,dict(count))
    return rows


def movement(folder, rows):
    for tag in PRIMARY:
        day = tag[2:5]
        key, = [k for k in PINS if k.startswith('S06/') and tag[2:]+'prh10' in k]
        v = loadmat(checked(folder,key),squeeze_me=True,variable_names=['p','fs'])
        if v['fs']!=10:
            raise ValueError('Require 10 Hz depth')
        p = v['p'][:10*LIMIT[day] if day in LIMIT else None].astype(float)
        p[0] = p[1]
        end = -1
        for r in sorted([r for r in rows if r['day']==day],key=lambda r:r['tick']):
            tick = r['tick']
            if tick<max(104,end) or tick+50>=len(p):
                continue
            a,b,c,d = [np.median(p[i-4:i+1]) for i in (tick-100,tick-50,tick,tick+50)]
            if np.isfinite([a,b,c,d]).all():
                r['move'] = dict(actual=d-c, repeat=c-b, context=[c,c-b,b-a])
                end = tick+50


def design(x, test):
    mean = x.mean(axis=0)
    sd = x.std(axis=0)
    sd[sd<1e-12] = 1.
    def transform(v):
        return np.column_stack((np.ones(len(v)),np.clip((v-mean)/sd,-5,5)))
    return transform(x), transform(test)


def classify(x,y,test):
    x,z = design(x,test)
    label = np.eye(4)[y]
    def objective(w):
        logits = x @ w.reshape(-1,4)
        probs = log_softmax(logits,axis=1)
        loss = -np.sum(label*probs)/len(y) + .05*(w@w)
        gradient = (x.T@(np.exp(probs)-label)).ravel()/len(y) + .1*w
        return loss, gradient
    fit = minimize(objective,np.zeros(x.shape[1]*4),method='L-BFGS-B',jac=True,
                   options={'ftol':1e-14,'gtol':1e-10,'maxiter':1000})
    if np.max(abs(fit.jac))>1e-6:
        raise RuntimeError(fit.message)
    return softmax(z @ fit.x.reshape(-1,4),axis=1)


def regress(x,y,test):
    x,z = design(x,test)
    penalty = np.eye(x.shape[1])*.10*len(y)
    penalty[0,0] = 0
    return z @ np.linalg.solve(x.T@x+penalty,x.T@y)


def run_fold(train, test, mode='target'):
    tr = [r for r in train if r[mode] is not None]
    te = [r for r in test if mode=='target' or r[mode] is not None]
    if not te:
        return
    assert tr and not set(r['day'] for r in tr).intersection(r['day'] for r in te)
    y = np.array([r['move']['actual'] if mode=='move' else r[mode] for r in tr])
    if mode=='target':
        freq = (np.bincount(y,minlength=4)+1)/(len(y)+4)
        for r in te:
            r['freq'] = freq.tolist()
    if mode=='span':
        for r in te:
            r['tempo'] = {}
    for model,n in COLUMNS.items():
        def matrix(items):
            return np.array([r['x'][:n]+(r['move']['context'] if mode=='move' else [])
                             for r in items])
        x,z = matrix(tr),matrix(te)
        if mode=='target':
            if model=='order':
                reverse = z.copy()
                reverse[:,-8:] *= -1
                z = np.vstack((z,reverse))
            p = classify(x,y,z)
            for i,r in enumerate(te):
                r[model] = p[i].tolist()
                if model=='order':
                    r['reverse'] = p[i+len(te)].tolist()
                    r['sym'] = ((p[i]+p[i+len(te)])/2).tolist()
        elif mode=='span':
            for r,p in zip(te,np.exp(regress(x,np.log(y),z))):
                r['tempo'][model] = float(p)
        else:
            for r,p in zip(te,regress(x,y,z)):
                r['move'][model] = float(p)


def predict(rows, grouped=False):
    groups = ([['078','085','090']]+[[d] for d in DAYS[:4]] if grouped
              else [[d] for d in DAYS]+[EXTRA])
    for days in groups:
        tr = [r for r in rows if r['day'] in DAYS and r['day'] not in days]
        te = [r for r in rows if r['day'] in days]
        for mode in (['target'] if grouped else ['target','span','move']):
            run_fold(tr,te,mode)


def by_day(rows, fn):
    dates = sorted(set(r['day'] for r in rows))
    return np.array([np.mean([fn(r) for r in rows if r['day']==d],axis=0) for d in dates])


def balanced(rows, fn):
    return by_day(rows,fn).mean(0) if rows else np.nan


def loss(r, name):
    return -np.log2(r[name][r['target']])


def gain(r):
    return loss(r,'bag')-loss(r,'order')


def stats(r,name):
    p = r[name]
    k = r['target']
    role = sum(p[:2]) if k<2 else sum(p[2:])
    total = loss(r,name)
    return [total,-np.log2(role),total+np.log2(role),int(np.argmax(p)==k),
            (1-role)**2,(p[0]-int(k==0))**2]


def fmt(v):
    return np.round(v,7).tolist()


def acoustic(rows, stage):
    issued = len(rows)
    rows = [r for r in rows if r['target'] is not None]
    print(stage,'issued',issued,'scored',len(rows))
    if not rows:
        return
    days = sorted({r['day'] for r in rows})
    print('day n segments classes bag order delta_bits')
    for d in days:
        subset = [r for r in rows if r['day']==d]
        print(d,len(subset),len(set(r['rec'] for r in subset)),
              np.bincount([r['target'] for r in subset],minlength=4).tolist(),
              fmt(balanced(subset,lambda r:[loss(r,'bag'),loss(r,'order'),gain(r)])))
    print('model joint role delay accuracy B_Brier early_B_Brier')
    for m in ['freq',*COLUMNS,'reverse','sym']:
        print(m,fmt(balanced(rows,lambda r:stats(r,m))))
    for name,sub in [('no overlap',[r for r in rows if r['clean']]),
                     ('one A label',[r for r in rows if r['same']]),
                     ('B next',[r for r in rows if r['target']<2]),
                     ('other next',[r for r in rows if r['target']>=2])]:
        print(name,len(sub),len(set(r['day'] for r in sub)),fmt(balanced(sub,gain)))
    for field in ('day','rec'):
        counts = Counter(r[field] for r in rows)
        biggest = min(counts,key=lambda k:(-counts[k],k))
        print('without',biggest,counts[biggest],
              fmt(balanced([r for r in rows if r[field]!=biggest],gain)))
    if len(days)>1:
        print('leave out scores',[(d,fmt(balanced([r for r in rows if r['day']!=d],gain)))
                                  for d in days])
    values = by_day(rows,gain)
    rng = np.random.default_rng(20261221)
    boot = rng.choice(values,(10000,len(values))).mean(1)
    print('gain, bootstrap95',fmt(values.mean()),fmt(np.quantile(boot,[.025,.975])))
    # Swap both prior openings jointly for all test decisions in a segment.
    n = Counter(r['day'] for r in rows)
    changes = defaultdict(float)
    for r in rows:
        changes[r['rec']] += (loss(r,'order')-loss(r,'reverse'))/(len(n)*n[r['day']])
    rng = np.random.default_rng(20261220)
    draws = rng.integers(0,2,(1999,len(changes)))@np.array(list(changes.values()))
    print('sham segments',len(changes),'at least as good',sum(draws>=-1e-13),
          'plus one',fmt((1+sum(draws>=-1e-13))/2000))
    for fn in (min,max):
        r = fn(rows,key=gain)
        print('extreme',r['id'],r['next'],r['target'],fmt(gain(r)))


def secondary(rows):
    for name in ('tempo','move'):
        data = [r for r in rows if r[name] is not None]
        if not data:
            continue
        units = 1 if name=='move' else 1000
        def error(r,m):
            actual = r['span'] if name=='tempo' else r['move']['actual']
            forecast = r['prior'] if m=='prior' else r[name][m]
            return units*abs(actual-forecast)
        print(name,len(data),'mae', {m:fmt(balanced(data,lambda r:error(r,m))) for m in COLUMNS})
        paired = [r for r in data if name=='move' or r['prior'] is not None]
        alt = 'repeat' if name=='move' else 'prior'
        print('paired',len(paired),[alt,'bag','order'],
              fmt(balanced(paired,lambda r:[error(r,m) for m in (alt,'bag','order')])))
        for d in sorted({r['day'] for r in data}):
            ds = [r for r in data if r['day']==d]
            print(name,d,len(ds),fmt(balanced(ds,lambda r:[error(r,m) for m in COLUMNS])))


def main(args):
    rows = opportunities(data(args.folder,args.transfer))
    movement(args.folder,rows)
    predict(rows)
    dev = [r for r in rows if r['day'] in DAYS]
    acoustic(dev,'development')
    secondary(dev)
    group = [r.copy() for r in dev]
    predict(group,grouped=True)
    print('repeated wearer grouped',fmt(balanced([r for r in group if r['target'] is not None],gain)))
    if args.transfer:
        new = [r for r in rows if r['day'] in EXTRA]
        acoustic(new,'transfer')
        secondary(new)
    if args.details:
        for row in rows:
            print(json.dumps(row,allow_nan=False,sort_keys=True))


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--details',action='store_true')
    parser.add_argument('--transfer',action='store_true')
    main(parser.parse_args())
