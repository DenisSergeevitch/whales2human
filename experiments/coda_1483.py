"""Recover the order of the first two S04 marks by power decay."""
from collections import Counter, defaultdict
from pathlib import Path
import runpy
from statistics import median, mean
import sys

import numpy as np
import xlrd


def features(x, t):
    def measure(left, right, peak=False):
        w = x[t+60*left:t+60*right]
        power = (w-w.mean())**2
        return power.max() if peak else power.mean()
    return np.array([measure(-1,1,True),measure(5,15),
                     measure(-15,-5),measure(-80,-70)])


def rows(path, base, disputed):
    source = runpy.run_path(str(base/'coda_1220.py'))['source']
    tally = defaultdict(Counter)
    vectors = defaultdict(list)
    for key,x,marks in source(path,base):
        tab = xlrd.open_workbook(str(path/(key+'.xls'))).sheet_by_index(0)
        times = np.sort(marks)
        counts = tally[key[:5]]
        for i in range(1,tab.nrows):
            marks = [t for t in tab.row_values(i)[4:] if t!='']
            q = np.array([round(t*60000) for t in marks[:2]],int)
            if len(marks)>1:
                vector = np.diff(marks)
                bucket = vectors[key[:5],len(vector)]
                for name,row,z in bucket:
                    if name[:6]!=key[:6] and max(abs(vector-z))<=.002:
                        disputed.update([(key,i+1),(name,row)])
                bucket.append((key,i+1,vector))
            if len(q)<2 or q[1]-q[0]<7200:
                counts['short'] += 1
            elif q[0]<5100 or q[1]+900>=len(x):
                counts['edge'] += 1
            elif np.any(np.searchsorted(times,q+901)-np.searchsorted(times,q-5100)!=1):
                counts['other'] += 1
            elif any(abs(x[t-5100:t+901]).max()>=32735 for t in q):
                counts['rail'] += 1
            else:
                f = np.stack([features(x,t) for t in q])
                if not f.min()>0:
                    counts['zero'] += 1
                    continue
                a,b = 10*np.log10(f)
                if abs(a[0]-b[0])>3:
                    counts['level'] += 1
                    continue
                counts['kept'] += 1
                yield key,i+1,(q[1]-q[0])/60,a,b
    for day,c in sorted(tally.items()):
        print('counts',day,sum(c.values()),dict(c))


def credit(margin):
    return 1 if margin>1e-9 else 0 if margin< -1e-9 else .5


def fit(train):
    coeff = median((a[1]-b[2])/np.log10((gap-10)/10)
                   for _,_,gap,a,b in train)
    louder = mean(credit(a[0]-b[0]) for _,_,_,a,b in train)
    return max(0,coeff),1 if louder>=.5 else -1


def decide(gap,a,b,coeff,direction):
    def margin(target,distance):
        drop = coeff*np.log10((gap-distance)/10)
        return abs(b[1]-drop-a[target])-abs(a[1]-drop-b[target])
    return (credit(margin(2,10)),credit(direction*(a[0]-b[0])),
            credit(margin(3,75)))


def summary(label,records):
    scores = [mean(col) for col in zip(*(r[2] for r in records))]
    print('summary',label,len(records),len({r[0] for r in records}),
          *[f'{v:.8f}' for v in scores])


if __name__=='__main__':
    grouped = defaultdict(list)
    disputed = set()
    for item in rows(*map(Path,sys.argv[1:]),disputed):
        grouped[item[0][:5]].append(item)
    print('potential cross-tag copies',sorted(disputed))
    for day,other in [('sw140','sw143'),('sw143','sw140')]:
        if not grouped[other]:
            print('no training',day)
            continue
        rule = fit(grouped[other])
        print('fit',day,'trained on',other,len(grouped[other]),*rule)
        records = []
        for key,row,gap,a,b in grouped[day]:
            decision = decide(gap,a,b,*rule)
            close = abs(a[0]-b[0])<=1
            records.append((key,close,decision))
            print('case',key,row,int(close),*[int(2*v) for v in decision])
        summary(day,records)
        summary(day+'-1dB',[r for r in records if r[1]])
        for key in sorted({r[0] for r in records}):
            summary('omit-'+key,[r for r in records if r[0]!=key])
        # Added after primary scores. Remove both sides and retrain.
        clean = [v for v in grouped[other] if v[:2] not in disputed]
        if clean:
            rule = fit(clean)
            summary(day+'-clean',[(k,None,decide(gap,a,b,*rule))
                                  for k,i,gap,a,b in grouped[day] if (k,i) not in disputed])
