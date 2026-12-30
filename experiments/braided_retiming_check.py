"""Stand-alone check on the two April events and the longer recording.
Read original rows directly. Test feasible lags by interval propagation.
"""
import csv
from fractions import Fraction as F
from hashlib import sha256
from io import StringIO
from itertools import combinations
from pathlib import Path
from statistics import median
import sys


def read(path,pin):
    if not __debug__ or path.is_symlink() or path.stat().st_size>5000000:
        raise ValueError('Check reader or input')
    raw = path.read_bytes()
    if sha256(raw).hexdigest()!=pin:
        raise ValueError('Unexpected release')
    return {i:d for i,d in enumerate(csv.DictReader(StringIO(raw.decode('utf-8-sig'))),2)
            if d['REC'][:5]=='sw091'}


def stamps(d):
    t = [F(d['TsTo'])*1000]
    for j in range(1,int(d['nClicks'])):
        t.append(t[-1]+F(d['ICI'+str(j)])*1000)
    return t


def forward(p,tolerance,speed=6):
    lo = hi = last = None
    for t,b in sorted(p):
        a,c = b-t-tolerance,b-t+tolerance
        if last is not None:
            move = speed*(t-last)/1000
            a,c = max(a,lo-move),min(c,hi+move)
            if c<a:
                return False
        lo,hi,last = a,c,t
    return True


def test(p,expected,speed=6):
    assert forward(p,expected,speed)
    assert not forward(p,expected-F(1,10**9),speed)


def marks(rows,links,a,b):
    return [(u-a*(rows[i]['Whale']!='1'),v-b*(rows[j]['Whale']!='1'))
            for i,j in links for u,v in zip(stamps(rows[i]),stamps(rows[j]),strict=True)]


def main(root):
    s = read(root/'S01/sperm-whale-dialogues.csv',
             '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2')
    q = read(root/'S19A/retagged.csv',
             '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
    pairs = []
    for i,x in s.items():
        if x['REC']!='sw091a003_15145':
            continue
        tx = stamps(x)
        for j,y in s.items():
            if y['REC']!='sw091b002_13142':
                continue
            ty = stamps(y)
            if len(tx)!=len(ty) or len(tx)<4 or abs(ty[0]-tx[0]+2000000)>1500:
                continue
            lags = [b-a for a,b in zip(tx,ty)]
            if max(abs(b-a) for a,b in zip(lags,lags[1:]))<1:
                pairs.append((i,j))
    assert len(pairs)==len({i for i,j in pairs})==len({j for i,j in pairs})==15
    for i in {v for pair in pairs for v in pair}:
        x = s[i]
        hits = [t for t in q.values() if t['REC']==x['REC'] and stamps(t)==stamps(x)]
        assert len(hits)==1 and hits[0]['Whale']==x['Whale']
    for d,expected in [(0,'2.1193645'),(F('2.75'),'0.5613145'),(F('2.94'),'0.7507445')]:
        p = marks(s,pairs,d,d)
        assert len(p)==75
        test(p,F(expected))
        first = [marks(s,[pair],d,d)[0] for pair in pairs]
        categories = []
        for i,j in combinations(range(15),2):
            u,v = first[i]
            w,z = first[j]
            if abs(stamps(s[pairs[i][0]])[0]-stamps(s[pairs[j][0]])[0])<=10000:
                different = all(s[m]['Whale']!=s[n]['Whale'] for m,n in zip(pairs[i],pairs[j]))
                categories.append((different,abs((v-u)-(z-w))>2))
        assert len(categories)==45 and sum(x for x,y in categories)==25
        assert all(y==(x and d==0) for x,y in categories)
    # Same 45 comparisons as above, including the 25 opposite credits.
    for d,want in [(0,(25,25,1,1)),(F('1.14'),(24,23,0,0))]:
        votes = []
        for a,b in combinations(pairs,2):
            if abs(stamps(s[a[0]])[0]-stamps(s[b[0]])[0])>10000:
                continue
            u,v = marks(s,[a],d,d)[0]
            w,z = marks(s,[b],d,d)[0]
            gap = abs((z-w)-(v-u))
            if s[a[0]]['Whale']==s[b[0]]['Whale']:
                assert gap<=2
                continue
            motion = F(6,1000)*abs(w-u)
            votes.append((gap>2,round(10*gap)>20,gap>2+motion,
                          round(10*gap)>20+round(10*motion)))
        got = tuple(map(sum,zip(*votes)))
        assert len(votes)==25 and got==want
        print('advance ms, exact, rounded, motion, rounded motion',float(d),*got)
    for i in (2675,2684):
        xy = [(i,i+70),(i+1,i+71)]
        assert forward(marks(q,xy,F('1.14'),F('1.14')),F(1))
        for d in (F('2.75'),F('2.94')):
            assert forward(marks(q,xy,d,d),F(1))==(i==2684)
        if i==2684:
            for j,expected in ((2685,'0.5558728501'),(2754,'0.67353115')):
                amount = median(F(q[j]['IPI'+str(k)]) for k in range(1,6))
                test(marks(q,xy,amount if j==2685 else 0,amount if j==2754 else 0),F(expected))
    print('April crosswalk, onset counts and forward bounds agree')


if __name__=='__main__':
    main(Path(sys.argv[1]))
