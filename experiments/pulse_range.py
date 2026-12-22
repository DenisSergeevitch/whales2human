"""Four-pulse summaries and their built-in bounds, S19A."""
from collections import Counter, defaultdict
from decimal import Decimal
import csv
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np


def select_tag(group, tags):
    # Rank before the five-mark and IPI requirements. A focal annotation
    # with unknown identity can still veto a duplicate on another tag.
    def eligible_count(tag):
        return sum(bool(v) and w and int(r['IDN']) != 9999 and '_' in r['REC']
                   for _, r, v, w in tags[tag])
    return max(sorted(group), key=eligible_count)


def read(path):
    if sha256(path.read_bytes()).hexdigest() != '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856':
        raise ValueError(path)
    with path.open(encoding='utf-8-sig') as f:
        yield from select_rows(csv.DictReader(f))


def select_rows(records):
    tags = defaultdict(list)
    for i,r in enumerate(records,2):
        t = r['Tag']
        n = int(r['nClicks'])
        v = [round(float(r[f'ICI{j}'] or 0)*1e7) for j in range(1,min(41,n))]
        if not 3<=n<=41 or min(v)<=0:
            v = []
        focal = r['Focal']=='1.0' and r['Whale']=='1' and int(r['IDN'])>0
        tags[t].append((i,r,v,focal))

    for day in sorted({t[:5] for t in tags}):
        group = sorted(t for t in tags if t[:5]==day)
        tag = select_tag(group, tags)
        counts = Counter((r['REC'],r['TsTo']) for _,r,_,_ in tags[tag])
        others = [x for t in group if t!=tag for _,_,x,w in tags[t] if w and x]
        for i,r,v,w in tags[tag]:
            if not w or int(r['IDN'])==9999 or len(v)<4 or '_' not in r['REC']:
                continue
            if counts[r['REC'],r['TsTo']]!=1:
                continue
            if any(len(v)==len(q) and max(abs(a-b) for a,b in zip(v,q))<20000 for q in others):
                continue
            ipi=[Decimal(r[f'IPI{j}'] or 0) for j in range(1,6)]
            if min(ipi)<1 or max(ipi)>10:
                continue
            a,b,c,d,e=ipi
            m=sum(sorted(ipi[:4])[1:3])/2
            r=(min(ipi[:4])+max(ipi[:4]))/2
            g=abs(m-r)
            gain=abs(e-r)-abs(e-m)
            assert -g<=gain<=g
            cls = ('coincident' if g==0 else 'upper' if gain==g else
                   'lower' if gain==-g else 'interior')
            yield day,i,cls,[a,b,c,d,*np.log(np.asarray(v[:3])/1e7),g,gain,abs(d-c),abs(d-c)-abs(b-a),abs(e-d)]


def predict(x,y,train,test):
    m=x[train].mean(axis=0)
    sd=x[train].std(axis=0)
    sd[sd<1e-12]=1
    z=(x-m)/sd
    a=z[train]
    b=y[train].mean()
    return b+z[test]@np.linalg.solve(a.T@a+10*np.eye(len(sd)),a.T@(y[train]-b))


def run(path):
    data = list(read(path))
    print(len(data), Counter(v[2] for v in data))
    day,rows,_,x = zip(*data)
    day,rows,x = np.asarray(day),np.asarray(rows),np.asarray(x,float)
    for name in ('gain','change'):
        gain = name=='gain'
        y = x[:,8 if gain else 11]
        marker = x[:,7 if gain else 9]
        feature = x[:,7 if gain else 10]
        for small in (False,True):
            panel=[]
            for date in sorted(set(day)):
                train=day!=date
                bound=np.quantile(marker[train],.95,method='inverted_cdf') if small else np.inf
                test=(~train)&(marker<=bound)
                train=train&(marker<=bound)
                base=predict(x[:,:7],y,train,test)
                added=predict(np.c_[x[:,:7],feature],y,train,test)
                if gain:
                    simple=marker[test]
                    rival=np.clip(base,-simple,simple)
                else:
                    simple=np.full_like(added,np.median(y[train]))
                    rival=predict(np.c_[x[:,:7],marker],y,train,test)
                losses=abs(np.vstack((base,added,simple,rival))-y[test])
                k=np.argmax(losses[1]-losses[2])
                panel.append(losses.mean(axis=1))
                print(name,small,date,test.sum(),*np.round(panel[-1],7),
                      'worst vs simple',rows[test][k],*np.round(losses[:,k],7))
            print('summary',name,small,*np.round(np.mean(panel,axis=0),9))
            dif=np.asarray(panel)[:,2:]-np.asarray(panel)[:,1:2]
            omit=(dif.sum(axis=0)-dif)/(len(dif)-1)
            print('omit bounds',omit.min(axis=0),omit.max(axis=0))


if __name__=='__main__':
    run(Path(sys.argv[1]))
