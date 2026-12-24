"""CRPS for ending distributions. Readers and date gates adapted from T-973."""
import argparse
from collections import Counter
import csv
from datetime import date, datetime
from xml.etree import ElementTree as ET
from zipfile import ZipFile
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

import numpy as np

FILES = {
    "S01": ("%d/%m/%Y", "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"),
    "S02": ("%Y-%m-%d", "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"),
    "S782M": ("%m/%d/%Y", "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"),
    "S03": ("%Y%m%d", "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"),
}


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
            raw.append((day, line, list(map(float,g[:3])),list(map(float,g[3:]))))
        n = Counter(r[0] for r in raw)
        kept = [r for r in raw if n[r[0]] > 1]
        tally['singleton'] = len(raw) - len(kept)
        tally['kept'] = len(kept)
        dates, lines, x, t = zip(*kept)
        print('panel', label, dict(tally), 'dates', len(set(dates)),
              'excluded dates', len(excluded))
        return dates, lines, np.asarray(x), np.asarray(t)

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
        kept.append((day,i,list(map(float,gaps[:3])),list(map(float,gaps[3:]))))
    freq = Counter(r[0] for r in kept)
    rows = [r for r in kept if freq[r[0]]>1]
    print("selection S28V",dict(counts),"singleton",len(kept)-len(rows),"kept",len(rows))
    return rows




def panels(paths):
    training,calendar,data = set(),set(),{}
    for key,path in zip(FILES,paths[:4],strict=True):
        data.update(read(key,path,training,calendar))
    d,l,x,y = zip(*caribbean(paths[4],calendar))
    data['S28V'] = d,l,np.asarray(x),np.asarray(y)
    return data


TARGETS = ('duration first middle last shortest median longest front centre rear '
           'span change bend roughness entropy small-step large-step').split()
RIVALS = ('sorted','pace','all','copy')


def targets(parts):
    a,b,c = parts.T
    t = parts.sum(1)
    x,y,z = (parts/t[:,None]).T
    small,med,big = np.sort(parts,axis=1).T
    u,v = abs(x-y),abs(y-z)
    return np.column_stack([np.log(s) for s in (t,a,b,c,small,med,big)]+[
        x,y,z,(big-small)/t,np.log(c/a),np.log(b*b/(a*c)),u+v,
        -x*np.log(x)-y*np.log(y)-z*np.log(z),np.minimum(u,v),np.maximum(u,v)])


def features(x):
    return np.log(x),np.log(np.sort(x,axis=1)),np.log(x.sum(1,keepdims=True))


def choices(train,test):
    """First nearest opening of every training day. Chunk for memory."""
    d,_,x,_ = train
    days = np.asarray(d)
    groups = [np.flatnonzero(days==v) for v in sorted(set(days))]
    for donors,queries in zip(features(x),features(test[2])):
        chosen = []
        for group in groups:
            best = []
            for block in range(0,len(queries),256):
                delta = queries[block:block+256,None,:]-donors[group][None,:,:]
                best.extend(group[np.argmin((delta**2).sum(2),axis=1)])
            chosen.append(best)
        yield np.asarray(chosen).T


def uniform(samples,y):
    """CRPS = mean absolute error minus half the mean pair distance."""
    n = samples.shape[1]
    spread = np.sort(samples,axis=1)*(2*np.arange(n)+1-n)[None,:,None]
    return abs(samples-y[:,None,:]).mean(1)-spread.sum(1)/(n*n)


def unconditional(t,w,y):
    # Integrate absolute distances using weighted order statistics.
    scores = []
    for values,obs in zip(t.T,y.T):
        j = np.argsort(values)
        x,p = values[j],w[j]
        c = np.r_[0,np.cumsum(p)]
        m = np.r_[0,np.cumsum(x*p)]
        k = np.searchsorted(x,obs)
        distance = obs*(2*c[k]-1)+m[-1]-2*m[k]
        half = np.sum(p*x*(2*c[1:]-p-1))
        scores.append(distance-half)
    return np.array(scores).T


def losses(train,test):
    counts = Counter(train[0])
    w = np.array([1/len(counts)/counts[d] for d in train[0]])
    t,y = targets(train[3]),targets(test[3])
    scores = []
    for indices in choices(train,test):
        scores.append(np.vstack([uniform(t[indices[i:i+100]],y[i:i+100])
                                 for i in range(0,len(y),100)]))
    scores.extend([unconditional(t,w,y),abs(targets(test[2])-y)])
    return np.stack(scores,axis=2)


def support(panel):
    days = np.asarray(panel[0])
    t = targets(panel[3])
    variable = np.sum([np.ptp(t[days==d],axis=0)>0 for d in set(days)],axis=0)
    return (variable>=5)&(len(days)>=30)


def evaluate(src,dst,train,test,details):
    d,lines,*_ = test
    assert set(train[0]).isdisjoint(d)
    loss = losses(train,test)
    valid = support(train)&support(test)
    days = sorted(set(d))
    daily = []
    for day in days:
        ix = np.flatnonzero(np.asarray(d)==day)
        daily.append(loss[ix].mean(0))
        if details:
            for key,v in zip(TARGETS,daily[-1]):
                print('day',src,dst,key,day,len(ix),*np.round(v,9))
    daily = np.asarray(daily)
    mean = daily.mean(0)
    gain = daily[:,:,1:]-daily[:,:,:1]
    n = len(days)
    omitted = (gain.sum(0)-gain)/(n-1)
    draws = np.random.default_rng(46017).integers(n,size=(9999,n))
    weights = np.zeros((9999,n),dtype=int)
    np.add.at(weights,(np.arange(9999)[:,None],draws),1)
    boot = (weights@gain.reshape(n,-1)/n).reshape(9999,len(TARGETS),len(RIVALS))
    low,high = np.quantile(boot,[.025,.975],axis=0)
    verdicts = []
    for j,key in enumerate(TARGETS):
        score = mean[j]
        best = np.min(score[1:])
        state = 'open'
        if not valid[j]:
            state = 'sparse'
        elif score[0]>=best:
            state = 'fail'
        elif score[0]<=.99*best and low[j].min()>0 and omitted[:,j].min()>0:
            state = 'pass'
        verdicts.append(state)
        print('score',src,dst,key,state,*np.round(score,9))
        for h,rival in enumerate(RIVALS):
            g = gain[:,j,h]
            print('gain',src,dst,key,rival,*np.round(
                [g.mean(),low[j,h],high[j,h],min(omitted[:,j,h]),max(omitted[:,j,h])],9),
                int(sum(g>0)),n)
        h = int(np.argmin(score[1:]))+1
        i = np.argmax(loss[:,j,0]-loss[:,j,h])
        print('miss',src,dst,key,RIVALS[h-1],d[i],lines[i],*np.round(loss[i,j,[0,h]],9))
    return verdicts


def arguments():
    parser = argparse.ArgumentParser()
    parser.add_argument('paths',type=Path,nargs=5)
    parser.add_argument('--dates', action='store_true')
    return parser.parse_args()


if __name__=='__main__':
    args = arguments()
    data = panels(args.paths)
    results = [evaluate(a,b,data[a],data[b],args.dates)
               for a in ('S01','S02','noGAL') for b in ('S782M','S03','S28V')]
    for key,cases in zip(TARGETS,zip(*results)):
        status = ('fail' if 'fail' in cases else 'pass' if set(cases)=={'pass'} else 'open')
        print('decision',key,status,dict(Counter(cases)))
