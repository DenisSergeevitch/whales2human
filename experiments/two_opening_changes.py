"""T-850. Does the intervening opening beat a donor with the same P?"""
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from itertools import combinations
from math import log
from pathlib import Path
import csv
import sys

import numpy as np
import xlrd


@dataclass
class Call:
    key: int
    tag: str
    rec: str
    start: int
    gaps: tuple
    role: int
    identity: int

    @property
    def end(self):
        return self.start + sum(self.gaps)


def read(retag, may):
    if sha256(retag.read_bytes()).hexdigest() != '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856':
        raise ValueError(retag)
    by_tag = defaultdict(list)
    with retag.open(encoding='utf-8-sig') as f:
        for i,r in enumerate(csv.DictReader(f),2):
            a,n,t = int(r['IDN']),int(r['nClicks']),r['Tag']
            gaps = tuple(round(float(r[f'ICI{k}'] or 0)*10**7) for k in range(1,min(n,41)))
            if not 3<=n<=41 or min(gaps)<=0:
                gaps = ()
            role = 1 if a > 0 and r['Focal']=='1.0' and r['Whale']=='1' else (
                0 if not a and r['Focal']=='0.0' and r['Whale']=='2' else -1)
            by_tag[t].append(Call(i,t,r['REC'],round(float(r['TsTo'])*10**7),gaps,role,a))
    # Each Julian-day prefix in this pinned table identifies one date.
    for day in sorted({t[:5] for t in by_tag}):
        tags = sorted(t for t in by_tag if t[:5]==day)
        def known(tag):
            return sum(c.role == 1 and c.identity != 9999 and '_' in c.rec and bool(c.gaps)
                       for c in by_tag[tag])
        selected = max(tags, key=known)
        yield day,10**7,[c for t in tags for c in by_tag[t]],selected
    days = defaultdict(list)
    pins = Path(__file__).with_name('inputs.sha256')
    for line in pins.read_text().splitlines():
        h,name = line.split()
        if not name.startswith('S04/') or not name.endswith('.xls'):
            continue
        path = may/name
        if sha256(path.read_bytes()).hexdigest()!=h:
            raise ValueError(name)
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        for i in range(1,sheet.nrows):
            r = sheet.row_values(i)
            marks = [round(t*60000) for t in r[4:] if t!='']
            assert len(marks)==r[0] and marks==sorted(set(marks))
            gaps = tuple(y-x for x,y in zip(marks,marks[1:]))
            role = int(r[1]) if r[1] in (0,1) else -1
            days[path.stem[:5]].append(Call(i+1,path.stem[:6],path.stem,marks[0],gaps,role,1))
    assert len({x.rec for day in days.values() for x in day})==27
    for day,rows in sorted(days.items()):
        yield day,60000,rows,None


def series(day,sec,rows,selected):
    veto = set()
    for x,y in combinations(rows,2):
        if x.tag==y.tag or not x.gaps or len(x.gaps)!=len(y.gaps):
            continue
        if selected and not x.role==y.role==1:
            continue
        if max(abs(a-b) for a,b in zip(x.gaps,y.gaps))<sec*.002:
            veto.update([(x.rec,x.key),(y.rec,y.key)])
    counts = Counter()
    groups = defaultdict(list)
    for r in rows:
        if selected and (r.tag!=selected or '_' not in r.rec):
            continue
        groups[r.rec].append(r)
    for rec,seq in sorted(groups.items()):
        seq.sort(key=lambda r:(r.start,r.key))
        starts = Counter(r.start for r in seq)
        for p,a,b in zip(seq,seq[1:],seq[2:]):
            if rec in ('sw140b_Coda_27','sw143a_Coda_8'):
                counts['disputed']+=1
            elif any((rec,x.key) in veto or len(x.gaps)<2 or starts[x.start]>1 for x in (p,a,b)):
                counts['invalid or duplicate']+=1
            elif (p.role,a.role,b.role)!=(1,0,1) or p.identity!=b.identity or p.identity==9999:
                counts['labels']+=1
            elif p.end>=a.start or b.start-a.end<.05*sec or max(a.start-p.start,b.start-a.start)>30*sec:
                counts['times']+=1
            else:
                counts['kept']+=1
                def summary(c):
                    return [log(v/sec) for v in (*c.gaps[:2],c.gaps[-1],sum(c.gaps))]+[log(len(c.gaps)+1)]
                base = summary(p)+summary(a)[3:]+[log((a.start-p.start)/sec),log((a.end-p.end)/sec)]
                yield day,rec,(p.key,a.key,b.key),base,summary(a)[:2],summary(b)[:2]
    print(day,len(groups),dict(counts))


def design(data):
    days = np.array([v[0] for v in data])
    base, incoming, ret = [np.asarray(q) for q in list(zip(*data))[3:]]
    x,y = base[:,:2].T
    hard = np.column_stack((base,x*x,x*y,y*y,abs(x-y)))
    a,b = (ret-base[:,:2]).T
    return days,base,hard,incoming,np.column_stack((abs(a)-abs(b),(a<0)&(b<0)))


def cue(new, prior, k):
    u,v = (new-prior).T
    return np.abs(u)-np.abs(v) if k==0 else -np.maximum(u,v)


def fit(x,y,train):
    u = x[train].mean(axis=0)
    s = x[train].std(axis=0)
    s[s<1e-12] = 1
    z = (x[train]-u)/s
    m = y[train].mean()
    b = np.linalg.solve(z.T@z+10*np.eye(len(u)),z.T@(y[train]-m))
    # Compare the fitted linear map to a dual solve on trials.
    dual = z.T@np.linalg.solve(z@z.T+10*np.eye(len(z)),y[train]-m)
    np.testing.assert_allclose(b,dual,atol=1e-9)
    # Also verify the held-out feature scaling with an intercept in
    # the original input units and a corresponding diagonal penalty.
    raw = np.c_[np.ones(train.sum()), x[train]]
    scale = np.diag(np.r_[0.,np.sqrt(10.)*s])
    check = np.linalg.lstsq(np.vstack((raw,scale)),np.r_[y[train],np.zeros(len(u)+1)],
                            rcond=None)[0]
    def predict(q):
        values = m+((q-u)/s)@b
        np.testing.assert_allclose(values,check[0]+q@check[1:],rtol=1e-7,atol=1e-8)
        return values
    return predict,b[-1]


def score(data,mode):
    days,base,hard,other,target=design(data)
    evaluation = ('sw140','sw143') if mode=='may' else sorted(set(days))
    for k in (0,1):
        out = []
        for d in evaluation:
            test = days==d
            n = test.sum()
            if n<2:
                print(mode,k,d,n,'no donor comparison')
                continue
            train = ~np.isin(days,evaluation) if mode=='may' else ~test
            x = base if mode=='screen' else hard
            z = np.c_[x,cue(other,base[:,:2],k)]
            y = target[:,k]
            def loss(p):
                return (np.clip(p,0,1)-y[test])**2 if k else abs(p-y[test])
            plain,_ = fit(x,y,train)
            model,beta = fit(z,y,train)
            first = loss(plain(x[test]))
            new = loss(model(z[test]))
            fake = []
            for j in range(1,n):
                alt = z[test].copy()
                alt[:,-1] = cue(np.roll(other[test],j,axis=0),base[test,:2],k)
                fake.append(loss(model(alt)))
            alt = np.mean(fake,axis=0)
            fixed = loss(y[train].mean() if k else 0.)
            values = [s.mean() for s in (first,new,alt,fixed)]+[beta]
            out.append(values)
            miss = np.argmax(new-first)
            case = data[np.flatnonzero(test)[miss]]
            print(mode,k,d,n,int(y[test].sum()) if k else '-',*np.round(values,7),
                  'worst',case[1],case[2],round(first[miss],5),round(new[miss],5))
        if len(out)>1:
            diff = np.array(out)[:,0]-np.array(out)[:,1]
            print('summary',mode,k,len(out),*np.round(np.mean(out,axis=0),8),
                  'wins',sum(diff>0),'min omission',min((sum(diff)-diff)/(len(out)-1)))


if __name__=='__main__':
    allrows = [v for g in read(*map(Path,sys.argv[1:])) for v in series(*g)]
    train = [r for r in allrows if r[0] not in ('sw140','sw143')]
    assert len(train)==81
    seen,thin = set(),[]
    for r in train:
        if seen.isdisjoint(r[2]):
            thin.append(r)
            seen.update(r[2])
    counts = Counter(r[0] for r in thin)
    thin = [r for r in thin if counts[r[0]]>=2]
    print('disjoint',len(thin))
    for mode,data in [('screen',train),('strong',train),('disjoint',thin),('may',allrows)]:
        score(data,mode)
