"""Can similar outer intervals predict repeated changes? Train on the other archive."""
from collections import Counter
import csv
from datetime import datetime
from hashlib import sha256
from math import isfinite, log
from pathlib import Path
import sys
import numpy as np

PINS = {
    'S01': '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45',
    'S02': '96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf'
}


def read(name, path, mode):
    if sha256(path.read_bytes()).hexdigest() != PINS[name]:
        raise ValueError(path)
    dom = name=='S01'
    cases = []
    counts = Counter()
    with path.open(encoding='utf-8-sig',newline='') as f:
        for i,r in enumerate(csv.DictReader(f),2):
            counts['rows']+=1
            if int(r['nClicks' if dom else 'nclicks'])<6:
                counts['short']+=1
                continue
            try:
                raw_date = r['Date' if dom else 'date'].strip()
                if dom and mode!='legacy':
                    raw_date = raw_date.replace('-', '/')
                date = datetime.strptime(raw_date,
                                         '%d/%m/%Y' if dom else '%Y-%m-%d').date()
                gaps = [float(r[f'ICI{j}']) for j in range(1,6)]
                if not all(isfinite(z) and z>0 for z in gaps):
                    raise ValueError('gap')
            except ValueError:
                counts['invalid']+=1
                continue
            if mode=='floor' and min(gaps)<.010:
                counts['floor']+=1
                continue
            cases.append((date.isoformat(),i,[*map(log,gaps),log(sum(gaps[:4]))]))
    per_day = Counter(q[0] for q in cases)
    days,lines,data = zip(*(q for q in cases if per_day[q[0]]>=2))
    print(name,dict(counts),'singletons',len(cases)-len(data),'kept',len(data),len(set(days)))
    return np.array(days),np.array(lines),np.array(data)


def model(x, y, q):
    avg, sd = x.mean(0), x.std(0)
    sd[sd<1e-12]=1
    z = (x-avg)/sd
    beta = np.linalg.solve(z.T@z+10*np.eye(z.shape[1]),z.T@(y-y.mean()))
    return y.mean()+((q-avg)/sd)@beta


def design(data, strong, cue):
    a,b,c,d,e,t = data.T
    x = [a,b,c,d,t]
    if strong:
        x.extend([abs(a-b),abs(c-d),abs(b-c)])
    if cue:
        x.append(-abs(a-d))
    return np.column_stack(x)


def response(data):
    a,b,_,d,e,_ = data.T
    return -abs(abs(a-b)-abs(d-e))


def surrogates(train, test):
    # Small batches keep the memory cost independent of the test sample.
    sd = train[:,[3,5]].std(0)
    refs = train[:,[3,5]]
    for start in range(0,len(test),128):
        batch = test[start:start+128]
        dist = (((batch[:,None,[3,5]]-refs)/sd)**2).sum(axis=2)
        closest = np.argsort(dist,axis=1,kind='stable')[:,:25]
        width = abs(batch[:,0]-batch[:,1])
        yield -abs(width[:,None]-abs(batch[:,3,None]-train[closest,4]))


def report(source, training, test):
    day,line,x=test
    tr=training[2]
    y=response(x)
    p,q,h,k = [model(design(tr,st,cu),response(tr),design(x,st,cu))
               for st in (False,True) for cu in (False,True)]
    fake=np.vstack(list(surrogates(tr,x)))
    donor=np.median(fake,axis=1)
    losses=np.column_stack([abs(y-u) for u in (p,q,h,k,donor)]+
                           [abs(fake-u[:,None]).mean(axis=1) for u in (h,k)])
    calendar=sorted(set(day))
    daily=np.array([losses[day==d].mean(0) for d in calendar])
    gains=np.column_stack((daily[:,2]-daily[:,3],daily[:,4]-daily[:,3],
                           daily[:,2]-daily[:,3]-daily[:,5]+daily[:,6]))
    print(source, 'mean', *np.round(daily.mean(0),9))
    for z in range(3):
        print('relative',z,1-daily[:,(1,3,3)[z]].mean()/daily[:,(0,2,4)[z]].mean())
    omit=(gains.sum(0)-gains)/(len(gains)-1)
    rng=np.random.default_rng(885)
    picks=rng.integers(len(gains),size=(10000,len(gains)))
    boot=gains[picks].mean(1)
    for i,label in enumerate(('strong','median','specificity')):
        a,b=np.quantile(boot[:,i],[.025,.975])
        print(label,'gain, interval, omissions, wins',*np.round(
            [gains[:,i].mean(),a,b,min(omit[:,i]),max(omit[:,i])],9),sum(gains[:,i]>0))
    j=np.argmax(losses[:,3]-losses[:,4])
    print('largest excess over donor median',line[j],day[j],*np.round(losses[j],8))
    for date,row in zip(calendar,daily):
        print(source,date,int((day==date).sum()),*np.round(row,9))


if __name__=='__main__':
    mode = sys.argv[3] if len(sys.argv)>3 else 'full'
    if mode not in ('full','floor','legacy'):
        raise ValueError(mode)
    d,p = [read(k,Path(path),mode) for k,path in zip(PINS,sys.argv[1:3])]
    report('S01',p,d)
    report('S02',d,p)
