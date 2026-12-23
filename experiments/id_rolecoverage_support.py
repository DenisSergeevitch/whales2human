"""Audit support by Focal without opening saved peak choices."""
from pathlib import Path
from collections import Counter, defaultdict
from hashlib import sha256
import csv
import sys
import numpy as np
import soundfile as sf


def read(path):
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def cells(root,support):
    if sha256(support.read_bytes()).hexdigest()!='67a32d7b3a2214484f5777d298d831f28384aa675550330e1ce5368dc713f6c3':
        raise ValueError(support)
    marks = defaultdict(list)
    for i,r in enumerate(read(root/'S19A/dswp-2014-2016-retagged-maor-2025.csv'),2):
        if r['Tag']!='sw061b':
            continue
        role = int(float(r['Focal']))
        assert role in (0,1) and role==int(r['Whale']=='1')
        t = float(r['TsTo'])
        for j in range(min(41,int(float(r['nClicks'])))):
            if j:
                delta = float(r['ICI'+str(j)] or 0)
                if delta<=0:
                    break
                t += delta
            s,p = divmod(round(t*120000),120000)
            marks[s].append((p,i,role))
    for row in read(support):
        if row['eligible']!='1':
            continue
        seq = sorted(marks[int(row['second'])])
        assert [p for p,i,r in seq]==list(map(int,row['targets'].split()))
        if len(set(r for p,i,r in seq))!=2:
            continue
        wav,rate = sf.read(root/'S07'/(row['clip']+'.wav'),always_2d=True)
        assert rate==120000
        levels = []
        for p,i,r in seq:
            a = p+int(row['start'])
            x = wav[a-240:a+960]
            assert x.shape==(1200,2)
            levels.append(np.std(x,axis=0))
        yield row,seq,np.array(levels)


if __name__=='__main__':
    data = list(cells(*map(Path,sys.argv[1:])))
    print('mixed',len(data),'clusters',Counter(r['cluster'] for r,s,l in data))
    print('counts 1,0',Counter(tuple(sum(k==role for p,i,k in s) for role in [1,0]) for r,s,l in data))
    print('rows',Counter(len(set(i for p,i,k in s)) for r,s,l in data))
    print('cells with close times',[(cut,sum(any(np.diff([p for p,i,k in s])<=cut) for r,s,l in data))
                                     for cut in (0,480,1200)])
    for c in (0,1):
        diff = []
        for r,s,l in data:
            a,b = [l[[k==role for p,i,k in s],c] for role in [1,0]]
            diff.append((np.median(a)>np.median(b),min(a)>max(b),
                         min(abs(20*np.log10(x/y)) for x in a for y in b)<=3))
        print('channel, Focal 1 louder median, complete separation, within 3 dB',c+1,np.sum(diff,axis=0))
