"""Opening-matched donor test. Reuse T-963 and T-952 checksummed readers."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import date, datetime
from xml.etree import ElementTree as ET
from zipfile import ZipFile
from fractions import Fraction
from hashlib import sha256
from itertools import permutations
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
            [int(costs.count(min(costs))==1),*flags(*y)],x,y)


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


def caribbean(path,calendar):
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
    d,l,x,y,a,b = zip(*caribbean(paths[4],calendar))
    data['S28V'] = d,l,np.asarray(x),np.asarray(y),a,b
    return data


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
        omit = (gain.sum(0)-gain)/(len(days)-1)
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


def arguments():
    parser = argparse.ArgumentParser()
    parser.add_argument('paths',type=Path,nargs=5)
    parser.add_argument('--dates',action='store_true')
    return parser.parse_args()


if __name__=='__main__':
    args = arguments()
    data = panels(args.paths)
    for name,panel in data.items():
        for j,key in enumerate(TASKS):
            print('support',name,key,len(panel[0]),len(set(panel[0])),panel[3][:,j].sum(),
                  *support(panel,j))
    for src in ('S01','S02','noGAL'):
        for dst in ('S782M','S03','S28V'):
            compare(src,dst,data,args.dates)
