"""T-791. Forced ordering versus optional repair at low swap rates."""
from collections import defaultdict
from datetime import date,datetime
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path
import argparse
import csv

import numpy as np


FILES = {
    'S01/DominicaCodas.csv':'53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45',
    'S19A/retag.csv':'17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
    'S02/pacific_coda_data.csv':'96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf',
    'S03/codasp.galapagos.20260423.csv':'7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d',
}
TAGS = '106a 114a 119a 061b 078a 085a 090a 091a 097a 100a 103a 115b'.split()


def releases(original,pacific):
    seen_keys,seen_dates = set(),set()
    out = defaultdict(list)
    claims = defaultdict(list)
    for name,pin in FILES.items():
        code = name.split('/')[0]
        path = (original if code in ('S01','S19A') else pacific)/name
        if sha256(path.read_bytes()).hexdigest()!=pin:
            raise ValueError(name)
        keys = set()
        with path.open(encoding='utf-8-sig',newline='') as f:
            for line,r in enumerate(csv.DictReader(f),1):
                if code in ('S02','S03'):
                    try:
                        d = date.fromisoformat(r['date'])
                    except ValueError:
                        continue
                    key = (d,r['grpvar'],r['coda_number']) if code=='S02' else (d,r['codanum'])
                    if key in keys:
                        raise ValueError((name,line))
                    keys.add(key)
                    g = tuple(D(r[f'ICI{i}'] or 0) for i in range(1,5))
                    if min(g)>0 and (code=='S03' or int(r['nclicks'])>=5):
                        out[code].append((d,r.get('clan_name',''),line,g))
                    continue
                d = datetime.strptime(r['Date'].replace('-','/').replace('מרץ','03').replace('מאי','05'),
                                      '%d/%m/%Y').date()
                key = r['codaNUM2018']
                if not key or key in keys:
                    raise ValueError((name,line))
                keys.add(key)
                n = int(r['nClicks'])
                if code=='S01':
                    if not 2005<=d.year<=2012:
                        continue
                    seen_dates.add(d)
                    seen_keys.add(key)
                    g = tuple(D(r[f'ICI{i}'] or 0) for i in range(1,5))
                    if n>=5 and min(g)>=D('.01'):
                        out[code].append((d,r['Clan'],line,g))
                else:
                    assert d.year in (2014,2015,2016) and d not in seen_dates and key not in seen_keys
                    if r['Focal']=='1.0' and 5<=n<=41:
                        g = tuple(D(r[f'ICI{i}'] or 0) for i in range(1,n))
                        if min(g)>=D('.01'):
                            claims[d,n].append((r['Tag'][2:],r['Whale'],line,g))
    for (d,n),group in claims.items():
        for tag,role,line,g in group:
            if tag not in TAGS or role!='1':
                continue
            if any(other!=tag and all(abs(x-y)<=D('.002') for x,y in zip(g,v)) for other,_,_,v in group):
                continue
            out['S19A'].append((d,'',line,g[:4]))
    assert len(out['S01'])==4374 and len(out['S19A'])==980
    return out


def may(path):
    manifest = Path(__file__).with_name('sensor-shape.sha256')
    return sheets(path,manifest)


def sheets(path,manifest):
    if sha256(manifest.read_bytes()).hexdigest()!='bf967176bb164c1a0a5417f8783483c2d13f7b7dca2a13dedde3c06201a6baac':
        raise ValueError('S04 pins')
    out = []
    for line in manifest.read_text().splitlines():
        pin,name=line.split()
        if not name.startswith('sw140a') or not name.endswith('.xls'):
            continue
        import xlrd
        file = path/name
        if sha256(file.read_bytes()).hexdigest()!=pin:
            raise ValueError(file)
        sheet = xlrd.open_workbook(str(file)).sheet_by_index(0)
        for i in range(1,sheet.nrows):
            n,role,_,_,*values = sheet.row_values(i)
            t = [round(q*60000) for q in values if q!='']
            if role not in (0,1) or len(t)!=n or n<5 or any(a>=b for a,b in zip(t,t[1:])):
                continue
            g = tuple(D(y-x)/60000 for x,y in zip(t,t[1:5]))
            if min(g)>=D('.010'):
                out.append((date(2018,5,20),name,i+1,g))
    return out


def features(calls,rounded):
    cases = [c for c in calls if c[3][1]!=c[3][2]]
    intervals = [[int(x*1000+D('.5')) if rounded else x for x in c[3]] for c in cases]
    a,b,c,d = np.array(intervals,float).T
    assert min(np.min(x) for x in [a,b,c,d])>0
    # Cost(current) - cost(swapped), evaluated from the two uncancelled terms.
    gain = -2*(np.log(a)-np.log(d))*(np.log(b)-np.log(c))
    return cases,gain,np.sign(b-c)


def summarize(name,calls,rounded,cutoff,details):
    cases,gain,order = features(calls,rounded)
    days = np.array([q[0] for q in cases])
    # Probability of correct order if hidden. Ties split.
    v = [.5-.5*np.sign(gain),.5-.5*order]
    v.append(v[0]-v[1])
    if cutoff is not None:
        # R and F for the selective rule, smoothing every discrepancy and sorting.
        for recovery,false in [(-gain>cutoff,gain>cutoff), (gain<0,gain>0),(order<0,order>0)]:
            v.extend([recovery,false])
        if details:
            for j,(date_id,file,line,_) in enumerate(cases):
                if not v[3][j] or v[4][j]:
                    print(name,rounded,'case',date_id,file,line,'recovery and false',int(v[3][j]),int(v[4][j]))
    row = np.array(v,float).T
    daily=[]
    for day in np.unique(days):
        one = row[days==day]
        daily.append(one.mean(0))
        if details:
            print(name,rounded,'day',day,len(one),*np.round(daily[-1],6))
    daily = np.array(daily)
    print(name,rounded,'rows, days, rounded middle ties',len(cases),len(daily),sum(order==0))
    print('  daily means force, sort, diff, then R F by rule',*daily.mean(0))
    print('  pooled sums',*row.sum(0))
    if cutoff is not None:
        for p in [.01,.05]:
            methods = daily[:,3:].reshape(len(daily),3,2)
            hits = p*methods[:,:,0]
            fp = (1-p)*methods[:,:,1]
            flag = (hits+fp).mean(0)
            ppv = np.divide(hits.mean(0),flag,out=np.full(3,np.nan),where=flag>0)
            acc = (1-p)+hits-fp
            print('  prevalence',p,'accuracy',*acc.mean(0),'flags correct fraction',*ppv)
            if p==.01 and len(daily)>1:
                gain = acc[:,0]-(1-p)
                omit = (gain.sum()-gain)/(len(gain)-1)
                draws = np.random.default_rng(35).integers(len(gain),size=(10000,len(gain)))
                print('  vs intact mean omission range 95%',gain.mean(),omit.min(),omit.max(),
                      *np.quantile(gain[draws].mean(1),[.025,.975]))


def run(d,w,may_rows,details):
    data = releases(d,w)
    data['S04'] = may_rows
    for rounded in (False,True):
        # Median-free nearest rank, 1-based rank ceil(.995*n).
        _,g,_ = features(data['S01'],rounded)
        cutoff = max(0.,np.quantile(g,.995,method='inverted_cdf'))
        print('rounded, threshold',rounded,cutoff)
        for src in ('S02','S03','S01','S19A','S04'):
            summarize(src,data[src],rounded,None if src in ('S02','S03') else cutoff,details)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for k in ('dominica','pacific','may'):
        parser.add_argument(k,type=Path)
    parser.add_argument('--details',action='store_true')
    args=parser.parse_args()
    run(args.dominica,args.pacific,may(args.may),args.details)
