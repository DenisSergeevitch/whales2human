"""T-1005. T-983 panel, donor and clock methods with T-994 omissions."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import date, datetime
from xml.etree import ElementTree as ET
from zipfile import ZipFile
from fractions import Fraction
from hashlib import sha256
from itertools import permutations, pairwise, accumulate
from math import lcm, log
from pathlib import Path

import numpy as np

FILES = {
    "S01": ("%d/%m/%Y", "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"),
    "S02": ("%Y-%m-%d", "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"),
    "S782M": ("%m/%d/%Y", "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"),
    "S03": ("%Y%m%d", "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"),
}


def encode(gaps):
    a, b, c = gaps[:3]
    s = a + b + c
    u, v, w = a / s, b / s, c / s
    shares = [u, v, w, *sorted((u, v, w))]
    features = [log(z) for z in (a, b, c, s)] + list(map(float, shares))
    features += [(p > q) - (p < q) for p, q in ((a, b), (b, c), (c, a))]
    distances = list(map(float, (abs(u-v), abs(v-w), abs(w-u))))
    features += [z*z for z in features] + distances
    unit = lcm(*(p.denominator for p in gaps))
    ticks = [int(p * unit) for p in gaps]
    x, y = ticks[:3], ticks[3:]
    costs = [sum(abs(i * sum(y) - j * sum(x)) for i, j in zip(order, y))
             for order in permutations(x)]
    def flags(a,b,c):
        ratio = lambda v,w: Fraction(max(v,w),min(v,w))
        worst = max(ratio(a+b,c),ratio(a,b+c))
        p,q = sorted([ratio(a,b),ratio(b,c)])
        return [int(worst<p),int(worst<q)]
    return (features+[min(distances),*flags(*x)],
            [int(costs.count(min(costs))==1),*flags(*y)],gaps[:3],gaps[3:])


def read(key, path, calendar, full_dates):
    fmt, digest = FILES[key]
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(path.name)
    counts, blocked, table = Counter(), set(), []
    with path.open(encoding="utf-8-sig", newline="") as source:
        for i, r in enumerate(csv.DictReader(source), 2):
            counts['total'] += 1
            try:
                stamp = r['Date'].replace('-', '/') if key == 'S01' else r['date']
                day = datetime.strptime(stamp.strip(), fmt).date().isoformat()
            except ValueError:
                counts['invalid'] += 1
                continue
            full_dates.add(day)
            if key in ('S01', 'S02'):
                calendar.add(day)
            elif day in calendar:
                counts['overlap'] += 1
                continue
            if key == 'S02' and r['loc'].strip() in ('', 'GAL'):
                blocked.add(day)
            table.append((day, i, r))

    def panel(label, excluded):
        tally = counts.copy()
        raw = []
        for day, line, r in table:
            if day in excluded:
                tally['excluded-date'] += 1
                continue
            if key != 'S03' and int(r['nClicks' if key == 'S01' else 'nclicks']) < 7:
                tally['short'] += 1
                continue
            try:
                g = [Fraction(r[f'ICI{j}']) for j in range(1, 7)]
                if min(g) <= 0:
                    raise ValueError
            except (ValueError, ZeroDivisionError):
                tally['bad'] += 1
                continue
            raw.append((day, line, *encode(g)))
        n = Counter(r[0] for r in raw)
        kept = [r for r in raw if n[r[0]] > 1]
        tally['singleton'] = len(raw) - len(kept)
        tally['kept'] = len(kept)
        dates, lines, x, t, before, after = zip(*kept)
        print('panel', label, dict(tally), 'dates', len(set(dates)),
              'events', np.sum(t,axis=0), 'excluded dates', len(excluded))
        return dates, lines, np.asarray(x), np.asarray(t), before, after

    result = {key: panel(key, set())}
    if key == 'S02':
        result['noGAL'] = panel('noGAL', blocked)
    return result


def full(path):
    with ZipFile(path) as z:
        book = ET.fromstring(z.read('xl/workbook.xml'))
        assert book.find('{*}sheets')[1].get('name') == 'FULL'
        strings = [''.join(e.itertext()) for e in ET.fromstring(z.read('xl/sharedStrings.xml'))]
        for _,row in ET.iterparse(z.open('xl/worksheets/sheet2.xml')):
            if not row.tag.endswith('}row'):
                continue
            i = int(row.get('r'))
            fields = {}
            for c in row:
                value = c.findtext('{*}v')
                if value:
                    fields[c.get('r').rstrip('0123456789')] = (
                        strings[int(value)] if c.get('t')=='s' else value)
            row.clear()
            if i==1:
                names = fields
                continue
            yield i,{names[k]:v for k,v in fields.items()}
        assert i==18064



V_HASH = "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8"


def caribbean(path,calendar,all_days):
    if sha256(path.read_bytes()).hexdigest()!=V_HASH:
        raise ValueError(path)
    kept = []
    counts = Counter()
    for i,r in full(path):
        counts["total"]+=1
        try:
            day = date(*(int(r[k]) for k in ("Year","Month","Day"))).isoformat()
            n = int(r["NumClicks"])
        except (KeyError,ValueError):
            counts["invalid"]+=1
            continue
        all_days.add(day)
        if day in calendar:
            counts["overlap"]+=1
            continue
        if n<7:
            counts["short"]+=1
            continue
        try:
            gaps = [Fraction(r["ICI"+str(k)]) for k in range(1,7)]
            if min(gaps)<=0:
                raise ValueError
        except (KeyError,ValueError,ZeroDivisionError):
            counts["invalid gaps"]+=1
            continue
        kept.append((day,i,*encode(gaps)))
    freq = Counter(r[0] for r in kept)
    rows = [r for r in kept if freq[r[0]]>1]
    print("selection S28V",dict(counts),"singleton",len(kept)-len(rows),"kept",len(rows))
    return rows


TASKS = ('single','both','tolerance')


def panels(paths):
    training,calendar,data = set(),set(),{}
    for key,path in zip(FILES,paths[:4],strict=True):
        data.update(read(key,path,training,calendar))
    all_days = calendar.copy()
    d,l,x,y,a,b = zip(*caribbean(paths[4],calendar,all_days))
    data['S28V'] = d,l,np.asarray(x),np.asarray(y),a,b
    return data,all_days


def donors(train,test):
    """One nearest per training day, first file row wins a tie."""
    day,_,x,y,_,after = train
    z = test[2]
    groups = defaultdict(list)
    for i,d in enumerate(day):
        groups[d].append(i)
    # Each day contributes equally, including days with tied endings.
    weights = np.array([1/len(groups)/len(groups[d]) for d in day])
    banks = [np.array(v) for v in groups.values()]
    endings = np.array([sorted(Fraction(p,sum(r)) for p in r) for r in after],object)
    # Use integer ranks shared across all opening and ending proportions.
    starts = [sorted(Fraction(p,sum(r)) for p in r) for r in test[4]]
    ranks = {v:i for i,v in enumerate(sorted(set(endings.flat)|{v for s in starts for v in s}))}
    u,v,w = np.array([[ranks[p] for p in r] for r in endings]).T
    valid = (u<v)&(v<w)
    records = []
    for row,s in zip(z,starts):
        lo,mid,hi = [ranks[t] for t in s]
        single = valid & (lo<mid) & (mid<hi) & (u<mid)&(mid<w)&(lo<v)&(v<hi)
        flags = np.c_[single,y[:,1:]]
        values = []
        for delta in (((x[:,:3]-row[:3])**2).sum(1),abs(x[:,3]-row[3])):
            picks = [g[np.argmin(delta[g])] for g in banks]
            values.append(flags[picks].mean(0))
        records.append([*values,weights@flags])
    return np.array(records)


def fit(x,t,z):
    mu,sd = x.mean(0),x.std(0)
    sd[sd<1e-12] = 1
    w = (x-mu)/sd
    beta = np.linalg.solve(w.T@w+10*np.eye(w.shape[1]),w.T@(t-t.mean()))
    return (t.mean()+((z-mu)/sd)@beta).clip(0,1),beta[-1]


def model(train,test,j):
    def design(data):
        x = data[2]
        return np.c_[x[:,:(29 if j==0 else 13)],x[:,29+j]]
    x,z = design(train),design(test)
    t = train[3][:,j]
    base,_ = fit(x[:,:-1],t,z[:,:-1])
    pred,b = fit(x,t,z)
    return np.c_[base,pred,np.full(len(z),t.mean())],b


def support(panel,j):
    d,_,x,y,*_ = panel
    def coverage(v):
        groups = defaultdict(set)
        for stamp,z in zip(d,v):
            groups[stamp].add(z)
        return len(v)-max(Counter(v).values()),sum(len(g)>1 for g in groups.values())
    counts = coverage(x[:,29+j]),coverage(y[:,j])
    return len(d)>=30 and all(n>=8 and k>=5 for n,k in counts),counts


def compare(src,dst,data,details):
    train,test = data[src],data[dst]
    d,lines,x,y,*_ = test
    assert set(train[0]).isdisjoint(d)
    other = donors(train,test)
    for j,key in enumerate(TASKS):
        f,beta = model(train,test,j)
        p = np.c_[f,other[:,:,j]]
        loss = (p-y[:,j,None])**2
        days = []
        for stamp in sorted(set(d)):
            ix = np.flatnonzero(np.asarray(d)==stamp)
            days.append(loss[ix].mean(0))
            if details:
                print('day',src,dst,key,stamp,len(ix),*np.round(days[-1],9))
        scores = np.array(days)
        means = scores.mean(0)
        gain = scores[:,[0,2,3]]-scores[:,[1]]
        ix = np.random.default_rng(45963).integers(len(days),size=(9999,len(days)))
        bounds = np.quantile(gain[ix].mean(1),[.025,.975],axis=0)
        omit = ((gain.sum(0)-gain)/(len(days)-1) if len(days)>1
                else np.full_like(gain,np.nan))
        status = 'open'
        if not (support(train,j)[0] and support(test,j)[0]):
            status = 'sparse'
        elif beta<=0 or min(gain.mean(0))<=0:
            status = 'fail'
        elif bounds.min()>0 and omit.min()>0 and means[1]<=.99*min(means[[0,2,3]]):
            status = 'pass'
        print('loss',src,dst,key,status,round(beta,9),*np.round(means,9))
        for k,rival in enumerate(('history','rate','similar')):
            print('gain',src,dst,key,rival,*np.round(
                [gain[:,k].mean(),*bounds[:,k],min(omit[:,k]),max(omit[:,k])],9),
                  int(sum(gain[:,k]>0)))
        i = np.argmax(loss[:,1]-loss[:,3])
        print('miss',src,dst,key,d[i],lines[i],y[i,j],*np.round(p[i,[1,3]],9))
def change(g):
    def labels(v):
        return tuple(i for i,x in enumerate(v) if x==max(v)),sum(
            a<b>c for a,b,c in zip(v,v[1:],v[2:]))
    def diff(v):
        return [int(a!=b) for a,b in zip(native,labels(v))]
    scale = lcm(2,*(x.denominator for x in g))
    ticks = [int(x*scale) for x in g]
    native = labels(ticks)
    direct = diff([(v+scale//2)//scale for v in ticks])
    times = list(accumulate(ticks,initial=0))
    cuts = sorted({0,scale,*((-v-scale//2)%scale for v in times)})
    length = [0,0]
    for u,v in pairwise(cuts):
        t = [(x+scale//2+u)//scale for x in times]
        for j,z in enumerate(diff([b-a for a,b in pairwise(t)])):
            length[j] += z*(v-u)
    return [(flag,Fraction(x,scale)) for flag,x in zip(direct,length)]


def rounding(name,panel,details):
    usable = [(d,l,[v*1000 for v in a+b]) for d,l,a,b in zip(*panel[:2],*panel[4:])
              if min(a+b)>=Fraction(1,1000)]
    freq = Counter(d for d,l,g in usable)
    rows = [(d,l,g) for d,l,g in usable if freq[d]>1]
    print('measurement',name,'sub-ms',len(panel[0])-len(usable),'singleton',len(usable)-len(rows),
          'all whole ms',sum(all(v.denominator==1 for v in g) for d,l,g in rows))
    cases = [(d,l,change(g)) for d,l,g in rows]
    days = sorted({d for d,l,g in cases})
    values = np.array([np.mean(np.array([g for d,l,g in cases if d==day],float),0) for day in days])
    n = len(days)
    draws = np.random.default_rng(45962).integers(n,size=(9999,n))
    bounds = np.quantile(values[draws].mean(1),[.025,.975],axis=0)
    omitted = (values.sum(0)-values)/(n-1) if n>1 else np.full_like(values,np.nan)
    for j,task in enumerate(('longest','maxima')):
        mean = values.mean(0)[j]
        status = 'open'
        if len(rows)>=30 and n>=5:
            if min(mean)<.01:
                status = 'fail'
            elif min(bounds[0,j].min(),omitted[:,j].min())>.01:
                status = 'pass'
        print('measurement-score',name,task,status,len(rows),n,*np.round(
            [*mean,*bounds[0,j],*bounds[1,j],*omitted[:,j].min(0)],9))
        print('changed',name,task,*np.sum([g[j] for d,l,g in cases],axis=0).astype(float))
        print('example',name,task,max((abs(a-b),d,l,a,float(b)) for d,l,g in cases for a,b in [g[j]]))
        if details:
            for day,x in zip(days,values):
                print('clock-day',name,task,day,freq[day],*x[j])
    return cases


S19A = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
KEYS = ['hide-share-bend-abs','hide-share-bend-max',
        'hide-log-bend-abs','hide-log-bend-sq','hide-log-bend-max']


def tagged(paths):
    excluded = set()
    with paths[1].open(encoding='utf-8-sig',newline='') as f:
        for r in csv.DictReader(f):
            try:
                excluded.add(date.fromisoformat(r['date']))
            except ValueError:
                pass
    def day(s):
        return datetime.strptime(s.replace('-','/').replace('מרץ','03')
                                 .replace('מאי','05'),'%d/%m/%Y').date()
    with paths[0].open(encoding='utf-8-sig',newline='') as f:
        s01 = {r['codaNUM2018']:day(r['Date']) for r in csv.DictReader(f)}
    path = paths[-1]
    assert sha256(path.read_bytes()).hexdigest()==S19A
    kept, seen, tally = [], defaultdict(list), Counter()
    days = set()
    with path.open(encoding='utf-8-sig',newline='') as f:
        for i,r in enumerate(csv.DictReader(f),2):
            k = day(r['Date'])
            days.add(k)
            tally['total']+=1
            new = r['codaNUM2018'] not in s01
            tally['outside S01 IDs']+=new
            if k in excluded:
                tally['date']+=1
                continue
            n = int(r['nClicks'])
            if n<7:
                tally['short']+=1
                continue
            if n>41:
                tally['truncated']+=1
                continue
            g = [Fraction(r[f'ICI{j}']) for j in range(1,n)]
            if min(g[:6])<=0:
                tally['bad']+=1
                continue
            t = list(accumulate(g[:6],initial=Fraction(r['TsTo'])))
            tag = r['Tag']
            if any(tag!=other and len(g)==len(z) and all(abs(a-b)<Fraction(1,500)
                   for a,b in zip(g,z)) for other,z,_ in seen[k]):
                tally['second tag']+=1
                continue
            if any(tag==other and any(abs(a-b)<=Fraction(1,500) for a in u for b in t)
                   for other,_,u in seen[k]):
                tally['same tag']+=1
                continue
            kept.append((new,(k.isoformat(),i,*encode(g[:6]))))
            seen[k].append((tag,g,t))
    print('S19A',dict(tally),'dates',len(days),'outside S01',sorted(days-set(s01.values())))
    out = {}
    for key,sub in [('tag',False),('unseen-ID',True)]:
        raw = [r for new,r in kept if new or not sub]
        count = Counter(r[0] for r in raw)
        rows = [r for r in raw if count[r[0]]>=2]
        print('rows',key,len(raw),len(rows),dict(sorted(count.items())))
        if rows:
            d,i,x,y,a,b = zip(*rows)
            out[key] = d,i,np.array(x),np.array(y),a,b
    return out


def choose(visible):
    v = visible/visible.sum(1,keepdims=True)
    possibilities = []
    for j in range(5):
        half = v[:,j]*.5
        candidate = np.c_[v[:,:j],half,half,v[:,j+1:]]
        s = np.diff(candidate,n=2)
        q = np.diff(np.log(candidate),n=2)
        possibilities.append(np.c_[-v[:,j],abs(s).sum(1),abs(s).max(1),
                                    abs(q).sum(1),(q*q).sum(1),abs(q).max(1)])
    cost = np.stack(possibilities,axis=1)
    best = cost.min(1,keepdims=True)
    winners = abs(cost-best)<=np.maximum(1e-14,1e-12*abs(best))
    return winners/winners.sum(1,keepdims=True)


def omissions(g):
    return np.stack([choose(np.c_[g[:,:j],g[:,j]+g[:,j+1],g[:,j+2:]])[:,j,:]
                     for j in range(5)],axis=1)


def tests(d,raw,collapse):
    seen,idx = set(),[]
    for i,(day,v) in enumerate(zip(d,raw)):
        key = day,tuple(v)
        if not collapse or key not in seen:
            idx.append(i)
        seen.add(key)
    counts = Counter(d[i] for i in idx)
    return np.array([i for i in idx if counts[d[i]]>1])


def summarize(key,d,i,correct,details):
    days = sorted(set(d))
    assert len(d)>=30 and len(days)>=5
    values = np.stack([correct[d==day].mean(0) for day in days])
    mean = values.mean(0).mean(0)
    gains = values[:,:,1:]-values[:,:,:1]
    paired = gains.mean(1)
    full = paired.mean(0)
    omit = (paired.sum(0)-paired)/(len(days)-1)
    central = gains[:,1:4].mean((0,1))
    draws = np.random.default_rng(4751).integers(len(days),size=(19999,len(days)))
    boot = np.vstack([paired[batch].mean(1) for batch in np.array_split(draws,40)])
    lower = np.quantile(boot,.05/34,axis=0)
    print('baseline',key,len(d),len(days),round(mean[0],9))
    for j,name in enumerate(KEYS):
        print('test',key,name,*np.round([mean[j+1],full[j],lower[j],omit[:,j].min(),
              omit[:,j].max(),central[j],*gains[:,:,j].mean(0)],9))
        delta = correct[:,:,j+1]-correct[:,:,0]
        if delta.min()<0:
            row,slot = np.unravel_index(delta.argmin(),delta.shape)
            print('miss',key,name,int(i[row]),int(slot+2),*correct[row,slot,[0,j+1]])
    if details:
        for day,ds in zip(days,paired):
            print('date',key,day,*np.round(ds,9))
    return full,lower


def arguments():
    parser = argparse.ArgumentParser()
    parser.add_argument('paths',type=Path,nargs=6)
    parser.add_argument('--dates',action='store_true')
    return parser.parse_args()


if __name__=='__main__':
    args = arguments()
    data,_ = panels(args.paths)
    for panel in ('S782M','S03','S28V'):
        d,i,_,_,a,b = data[panel]
        raw = [x+y for x,y in zip(a,b)]
        for collapse in (True,False):
            keep = tests(d,raw,collapse)
            correct = omissions(np.asarray(raw,float)[keep])
            summarize(panel+('' if collapse else '-all'),np.array(d)[keep],
                      np.array(i)[keep],correct,args.dates)
    extra = tagged(args.paths)
    data.update(extra)
    for panel in ('S02','noGAL',*extra):
        for j,name in enumerate(TASKS):
            print('support',panel,name,*support(data[panel],j))
    for key,v in extra.items():
        rounding(key,v,args.dates)
        for src in ('S02','noGAL'):
            compare(src,key,data,args.dates)
