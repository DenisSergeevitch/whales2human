"""T-789. Check concurrent marks on the same tag clock inside stereo cuts."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal, ROUND_HALF_DOWN
from fractions import Fraction
from itertools import accumulate
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from quietjoin_return import wham, templates, scores, slide


def seq(rows,line):
    return [Decimal(rows[line]['ICI'+str(j)]) for j in range(1,5)]


def times(g,delay):
    return list(accumulate(g,initial=delay))


def joint(data,fs,primary,lag,other,hits):
    strength,passing,r = data
    base = times(primary,Decimal(0))
    query = times(other,lag)
    def ticks(z):
        return int((z*fs).to_integral_value(ROUND_HALF_DOWN))
    positions = np.array([ticks(z) for z in query])
    # Verify independently with rational seconds and ties toward zero.
    def offset(z):
        v = Fraction(z)*fs
        return (1 if v>=0 else -1)*((2*abs(v.numerator)+v.denominator-1)//(2*v.denominator))
    check = [offset(lag+sum(other[:j])) for j in range(5)]
    assert check==list(positions)
    distinct = sum(min(abs(t-q) for q in base)>=Decimal('.001') for t in query)
    ix = hits[:,None]+positions-r
    covered = ((ix>=0)&(ix<len(strength))).all(1)
    usable = hits[covered]
    test = strength[ix[covered]]
    values = test.min(1) if len(test) else np.array([])
    passed = usable[values>=100]
    # Independent pass/fail via intersections of allowed start sets.
    available = set(map(int,passing))
    valid = [int(j) for j in hits if all(int(j)+z-r in available for z in check)]
    assert valid==passed.tolist()
    return distinct,len(usable),len(passed),float(max(values,default=0)),int(
        (test>=100).sum(1).max(initial=0))


def main(root):
    source,_ = templates(root)
    with (root/'S19A/retag.csv').open(encoding='utf-8-sig',newline='') as f:
        table = dict(enumerate(csv.DictReader(f),2))
    source.update(preA=seq(table,2032),preB=seq(table,2317))
    info = {'a5':(2033,6980,2034,6971),'b7':(2318,7270,2319,7257),
            'b5':(2318,7270,2319,7257),'preA':(2032,6970,2031,6979),
            'preB':(2317,7256,2316,7269),1392:(190,5119,189,5131),
            1404:(189,5131,190,5119)}
    patterns = {}
    for label,(i,a,j,b) in info.items():
        x,y = table[i],table[j]
        assert x['Tag']==y['Tag'] and x['REC']==y['REC']
        assert (int(x['codaNUM2018']),int(y['codaNUM2018']),y['nClicks'])==(a,b,'5')
        lag = Decimal(y['TsTo'])-Decimal(x['TsTo'])
        g = seq(table,j)
        patterns[label] = lag,[g,g[::-1]]+[g[k:]+g[:k] for k in range(1,4)]
    wav = root/'S07'
    wham.check(wav)
    groups = wham.components(wav)
    component = {i:min(z) for z in groups.values() for i in z}
    total = Counter()
    results = defaultdict(list)
    controls = []
    rates = defaultdict(set)
    for n in range(1,1502):
        fs,x = wham.pcm(wav,n)
        if x.shape[1]!=2:
            continue
        data = scores(x,fs)
        if data is None:
            continue
        for label,g in list(source.items())+([(n,seq(table,info[n][0]))] if n in info else []):
            scan = slide(g,fs,*data)
            if isinstance(label,int):
                assert scan is not None
                main_pass = fs//2 in scan[-1]
                print('fixed',n,'primary passes',main_pass)
                hits = np.array([fs//2])
            else:
                if scan is None or not len(scan[-1]):
                    continue
                hits = scan[-1]
                total[label]+=len(hits)
            rates[fs].add(n)
            lag,orders = patterns[label]
            for k,other in enumerate(orders):
                distinct,covered,match,best,count = joint(data,fs,g,lag,other,hits)
                print('case',label,k,n,len(hits),distinct,covered,match,round(best,5),count)
                if isinstance(label,int):
                    if not k:
                        controls.append(bool(match and main_pass and distinct>=4))
                else:
                    results[label,k].append((n,covered,match if distinct>=4 else 0,best,count))
    print('lead and control clips by Hz',[(f,sorted(ids)) for f,ids in sorted(rates.items())])
    print('trials',total,'controls',controls)
    assert total==Counter(a5=904,b5=1254,preA=1203,preB=1194)
    for label in source:
        outcomes = []
        for k in range(5):
            z = results[label,k]
            files = [n for n,_,v,_,_ in z if v]
            components = sorted({component[n] for n in files})
            outcomes.append(len(components))
            print('summary',label,k,len(z),sum(q[1] for q in z),sum(q[2] for q in z),
                  files,components,max(((q[3],q[0]) for q in z),default=None),
                  max((q[4] for q in z),default=0))
        print('specific',label,outcomes==[1,0,0,0,0] and controls==[True,True])


if __name__=='__main__':
    main(Path(sys.argv[1]))
