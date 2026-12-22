"""T-789. Check dual-train sensitivity on other proposed 120 kHz cuts."""
from collections import Counter, defaultdict
from decimal import Decimal, ROUND_HALF_DOWN
from fractions import Fraction
from itertools import accumulate
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from quietjoin_order import SHA, catalogue, candidates, read, scan, wham
from quietjoin_return import scores


def marks(row):
    return [Decimal(row[f'ICI{i}']) for i in range(1,5)]


def sample(data, lag, gaps):
    strength, passing, r = data
    times = list(accumulate(gaps,initial=lag))
    idx = [60000+int((t*120000).to_integral_value(ROUND_HALF_DOWN))-r for t in times]
    # Independently recover the nearest samples, resolving half steps toward
    # zero. Use the pass list from the second power implementation.
    def point(j):
        f = Fraction(lag)+sum(map(Fraction,gaps[:j]))
        v = abs(f)*120000
        z = v.numerator//v.denominator
        return 60000-r+(1 if f>=0 else -1)*(z+(v-z>Fraction(1,2)))
    assert idx==[point(j) for j in range(5)]
    if idx[0]<0 or idx[-1]>=len(strength):
        return None
    mask = strength[idx]>=100
    assert mask.tolist()==[i in passing for i in idx]
    return ''.join(str(int(z)) for z in mask)


def main(root):
    tags = root/'S19A/retag.csv'
    wav = root/'S07'
    calls,_,_ = catalogue(root/'S01/DominicaCodas.csv', tags)
    rates,pairs = candidates(calls,wav)
    placed = scan(calls,rates,pairs,1)
    multiplicity = Counter(i for i,k in placed)
    groups = wham.components(wav)
    comp = {i:min(z) for z in groups.values() for i in z}
    assert comp[1392]==comp[1404]
    rows = read(tags,SHA)
    codes = defaultdict(list)
    by_rec = defaultdict(list)
    for row in rows:
        codes[int(row['codaNUM2018'])].append(row)
        by_rec[row['Tag'],row['REC']].append(row)
    excluded = Counter()
    stats = defaultdict(list)
    checks = []
    for i,k in sorted(placed):
        if rates[i]!=120000 or multiplicity[i]!=1:
            excluded['rate or assignment']+=1
            continue
        fs,x = wham.pcm(wav,i)
        if x.shape[1]!=2:
            excluded['mono']+=1
            continue
        held = comp[i]==comp[1392]
        if held:
            excluded['old component']+=1
        if len(codes[k])!=1 or int(codes[k][0]['nClicks'])<5:
            if not held:
                excluded['tag or count']+=1
            continue
        data = scores(x,fs)
        a = codes[k][0]
        g = marks(a)
        if data is None or sample(data,Decimal(0),g)!='11111':
            if not held:
                excluded['primary power']+=1
            continue
        if not held:
            excluded['primary passes']+=1
        first = list(accumulate(g,initial=Decimal(0)))
        day = calls[k][0]
        for b in by_rec[a['Tag'],a['REC']]:
            if b is a or int(b['nClicks'])<5:
                continue
            lag = Decimal(b['TsTo'])-Decimal(a['TsTo'])
            h = marks(b)
            other = list(accumulate(h,initial=lag))
            if lag>first[-1] or other[-1]<0:
                continue
            count = sum(min(abs(q-p) for p in first)>=Decimal('.001') for q in other)
            if count<4:
                if not held:
                    excluded['shared']+=1
                continue
            orders = [h,h[::-1]]+[h[j:]+h[:j] for j in range(1,4)]
            results = [sample(data,lag,order) for order in orders]
            if results[0] is None:
                if not held:
                    excluded['coverage']+=1
                continue
            assert all(z is not None for z in results)
            forward = results[0]=='11111'
            control = any(z=='11111' for z in results[1:])
            basic = a['nClicks']==b['nClicks']=='5'
            print('pair',day,i,comp[i],k,b['codaNUM2018'],a['Focal'],b['Focal'],
                  int(basic),int(held),*results)
            if control:
                for j,order in enumerate(orders[1:],1):
                    if results[j]=='11111':
                        moved = list(accumulate(order,initial=lag))[1:-1]
                        near = [min(abs(t-v) for v in first+other) for t in moved]
                        print('rival residuals ms',i,j,*[float(1000*v) for v in near])
            if held:
                if i in (1392,1404) and {k,int(b['codaNUM2018'])}=={5119,5131}:
                    checks.append((i,forward and not control))
                continue
            for subset in (['all','five'] if basic else ['all']):
                stats[subset,day].append((i,comp[i],forward,control))
    print('exclusions and primary',excluded,'old',checks)
    assert checks==[(1392,True),(1404,True)]
    for (subset,day),z in sorted(stats.items()):
        ids = {k for i,k,f,c in z}
        specific = [all(f and not c for i,k,f,c in z if k==j) for j in ids]
        omit = [(sum(specific)-v)/(len(ids)-1) for v in specific] if len(ids)>1 else []
        print('day',subset,day,len(z),len({i for i,k,f,c in z}),
              sum(f for i,k,f,c in z),sum(c for i,k,f,c in z),
              len(ids),sum(specific),min(omit,default=None),max(omit,default=None))


if __name__=='__main__':
    main(Path(sys.argv[1]))
