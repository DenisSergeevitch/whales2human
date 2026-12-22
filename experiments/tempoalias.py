"""T-790. Within-coda grid agreement and the exact product-marginal null."""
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

def evaluate(calls,label,width=None,shifted=False,stratify=False,details=False):
    groups = defaultdict(list)
    grid,total = 0,0
    for d,c,line,g in calls:
        key = int(sum(g)*20) if stratify else 0
        v = [x*1000 for x in g]
        groups[d,c,key].append(v)
    days = defaultdict(list)
    used = 0
    for (d,c,key),values in groups.items():
        if len(values)<5:
            continue
        used += len(values)
        grid += sum(x==int(x) for row in values for x in row)
        total += 4*len(values)
        if width is None:
            mat = np.array([[int(q+(0 if shifted else D('.5'))) for q in row] for row in values])
        else:
            mat = np.array(values,float)
        shared = defaultdict(list)
        for i in range(3):
            for j in range(i+1,4):
                a,b = mat[:,i],mat[:,j]
                if width is None:
                    v = a[:,None]==b
                else:
                    v = np.maximum(0.,1.-abs(a[:,None]-b)/width)
                shared[j-i==1].append((np.diagonal(v).mean(),v.mean()))
        near,n0 = np.mean(shared[True],axis=0)
        far,f0 = np.mean(shared[False],axis=0)
        days[d].append([near,n0,near-n0,far,far-f0,near-n0-far+f0,near-far])
    panel = []
    for d,v in sorted(days.items()):
        panel.append(np.mean(v,axis=0))
        if details:
            print('day',label,width,shifted,stratify,d,len(v),*np.round(panel[-1],7))
    print(label,width,'shift',shifted,'span groups',stratify,'rows groups dates grid',
          used,sum(map(len,days.values())),len(days),grid,total)
    if not panel:
        return
    data = np.array(panel)
    print(' near, null, E, far, far excess, D, raw difference',*np.round(data.mean(0),9))
    if len(data)>1:
        x = data[:,[2,5]]
        omit = (x.sum(0)-x)/(len(x)-1)
        ids = np.random.default_rng(35).integers(len(x),size=(10000,len(x)))
        ci = np.quantile(x[ids].mean(1),[.025,.975],axis=0)
        print(' E D positive dates, omission min max, 95% min max', (x>0).sum(0),
              *np.round([omit.min(0),omit.max(0),*ci],7))


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('original',type=Path)
    p.add_argument('pacific',type=Path)
    p.add_argument('--details',action='store_true')
    args = p.parse_args()
    records = releases(args.original,args.pacific)
    for source in ('S02','S03','S01','S19A'):
        for width,shift,bins in [(None,False,False),(None,True,False),(1,False,False),
                                 (.5,False,False),(2,False,False),(1,False,True)]:
            evaluate(records[source],source,width,shift,bins,args.details)
