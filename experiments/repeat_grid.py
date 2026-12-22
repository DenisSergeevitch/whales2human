"""Does a repeated opening interval predict a later match?"""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import date, datetime
from fractions import Fraction
from hashlib import sha256
from math import log
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET

import numpy as np

FILES = {
    "S01":"53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "S02":"96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
    "S28V":"0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8",
}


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


def rows(path,key):
    assert sha256(path.read_bytes()).hexdigest()==FILES[key]
    if key=='S28V':
        yield from full(path)
    else:
        with path.open(encoding='utf-8-sig',newline='') as f:
            yield from enumerate(csv.DictReader(f),2)


def read(path,key,calendar):
    pool = []
    exclusions = Counter()
    for line,row in rows(path,key):
        exclusions['all'] += 1
        try:
            if key=='S28V':
                d = date(*(int(row[k]) for k in ('Year','Month','Day')))
                count = int(row['NumClicks'])
            elif key=='S01':
                d = datetime.strptime(row['Date'].strip().replace('-','/'),'%d/%m/%Y').date()
                count = int(row['nClicks'])
            else:
                d = date.fromisoformat(row['date'])
                count = int(row['nclicks'])
        except (KeyError,ValueError):
            exclusions['invalid'] += 1
            continue
        if key!='S28V':
            calendar.add(d)
        elif d in calendar:
            exclusions['overlap'] += 1
            continue
        if count<5:
            exclusions['short'] += 1
            continue
        pool.append((d.isoformat(),line,[row.get('ICI'+str(i),'') for i in range(1,min(8,count))]))
    print('input',key,dict(exclusions),'eligible before gaps',len(pool))
    return pool


def features(g):
    a,b,c = v = g[:3]
    s = sum(v)
    base = [log(z) for z in (a,b,c,s)]+[float(z/s) for z in sorted(v)]
    pairs = [(a,b),(b,c),(c,a)]
    x = base+[z*z for z in base]+[(p>q)-(p<q) for p,q in pairs]
    x += [sum((k*z).denominator==1 for z in v) for k in (100,1000,10000)]
    x.append(log(1+1000*min(abs(p-q) for p,q in pairs)))
    return x,int(len(set(v))!=3),int(bool(set(v)&set(g[3:])))


def panel(pool,key,mode):
    values = []
    for day,line,fields in pool:
        try:
            selected = fields[:4] if mode=='next' else fields
            if key in ('S28V', 'late'):
                # Post hoc correction. XML digits can exceed binary64 precision.
                g = [Fraction(repr(float(t))) for t in selected]
            else:
                g = list(map(Fraction, selected))
        except (ValueError,ZeroDivisionError):
            continue
        if mode=='grid':
            g = [Fraction(int(t*1000+Fraction(1,2)),1000) for t in g]
        if min(g)>0:
            values.append((day,line,*features(g)))
    n = Counter(r[0] for r in values)
    kept = [r for r in values if n[r[0]]>=2]
    print('selection',mode,key,'gap exclusions',len(pool)-len(values),
          'singletons',len(values)-len(kept),'kept',len(kept))
    return tuple(map(np.asarray,zip(*kept)))


def fit(x,t,z):
    mu,sd = x.mean(0),x.std(0)
    sd[sd<1e-12]=1
    v = (x-mu)/sd
    b = np.linalg.solve(v.T@v+10*np.eye(x.shape[1]),v.T@(t-t.mean()))
    return (t.mean()+((z-mu)/sd)@b).clip(0,1),b[-1]


def supported(data):
    d,_,_,cue,y = data
    return (len(d)>=30 and len(set(d))>=5 and
            min(sum(cue),sum(y),len(d)-sum(cue),len(d)-sum(y))>=8)


def forecasts(train,test):
    _,_,x,u,t = train
    d,_,z,v,y = test
    group = defaultdict(list)
    for i,k in enumerate(d):
        group[k].append(i)
    moved = v.copy()
    for ix in group.values():
        moved[ix] = np.roll(v[ix],-(len(ix)//2))
    old = fit(x[:,:17],t,z[:,:17])[0]
    early = fit(np.c_[x[:,:17],u],t,np.c_[z[:,:17],v])[0]
    history = fit(x,t,z)[0]
    current,slope = fit(np.c_[x,u],t,np.c_[z,v])
    rotated = fit(np.c_[x,u],t,np.c_[z,moved])[0]
    return np.c_[old,early,history,current,np.full(len(y),t.mean()),rotated],slope,group


def compare(mode,src,dst,train,test,details):
    pred,b,groups = forecasts(train,test)
    days,lines,_,v,y = test
    loss = (pred-y[:,None])**2
    tag = (mode,src,dst)
    scores = []
    for day,ix in sorted(groups.items()):
        scores.append(loss[ix].mean(0))
        if details:
            print('day',*tag,day,len(ix),sum(v[ix]),sum(y[ix]),*np.round(scores[-1],10))
    print("variation",*tag,"cue dates",sum(0<sum(v[ix])<len(ix) for ix in groups.values()),
          "event dates",sum(sum(y[ix])>0 for ix in groups.values()),
          "largest cue count",max(sum(v[ix]) for ix in groups.values()),
          "largest event count",max(sum(y[ix]) for ix in groups.values()))
    daily = np.asarray(scores)
    print('mean',*tag,len(y),len(groups),sum(v),sum(y),sum(v*y),
          'supported' if supported(train) and supported(test) else 'sparse',
          round(b,9),*np.round(daily.mean(0),10))
    gain = daily[:,[2,4,5]]-daily[:,[3]]
    omit = (gain.sum(0)-gain)/(len(daily)-1)
    draws = np.random.default_rng(43942).integers(len(daily),size=(9999,len(daily)))
    for j,(name,k) in enumerate(zip(('history','constant','rotation'),(2,4,5))):
        lo,hi = np.quantile(gain[:,j][draws].mean(1),[.025,.975])
        print('gain',*tag,name,*np.round([gain[:,j].mean(),lo,hi,min(omit[:,j]),
              max(omit[:,j])],10),sum(gain[:,j]>0))
        i = np.argmax(loss[:,3]-loss[:,k])
        print('miss',*tag,name,days[i],lines[i],v[i],y[i],*np.round(pred[i],9))


def panels(paths):
    calendar = set()
    raw = {k:read(p,k,calendar) for k,p in zip(FILES,paths,strict=True)}
    raw['late'] = [r for r in raw['S28V'] if r[0][:4] in ('2019','2020')]
    for mode in ('native','next','grid'):
        data = {k:panel(pool,k,mode) for k,pool in raw.items()}
        if mode=='native':
            original = data
        if mode=='grid':
            for k,view in data.items():
                _,a,b = np.intersect1d(original[k][1],view[1],return_indices=True)
                for col in (3,4):
                    u,v = original[k][col][a],view[col][b]
                    print('changed',k,('cue' if col==3 else 'event'),len(u),
                          'added',sum(v>u),'lost',sum(v<u))
        yield mode,data


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('files',nargs=3,type=Path)
    p.add_argument('--dates',action='store_true')
    args = p.parse_args()
    for mode,data in panels(args.files):
        for src in ('S01','S02'):
            for dst in data:
                if src!=dst:
                    compare(mode,src,dst,data[src],data[dst],args.dates)
