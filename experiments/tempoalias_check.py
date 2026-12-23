"""Independent rank and prefix-sum replay on exact rational source intervals."""
from collections import defaultdict
from datetime import datetime
from fractions import Fraction as F
from statistics import fmean
from hashlib import sha256
from pathlib import Path
import csv
import sys

INPUTS = {
'S01':('DominicaCodas.csv','53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'),
'S19A':('retag.csv','17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'),
'S02':('pacific_coda_data.csv','96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf'),
'S03':('codasp.galapagos.20260423.csv','7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d'),
}


def independent(d,w):
    ids = set()
    keep = {'sw061b','sw078a','sw085a','sw090a','sw091a','sw097a','sw100a','sw103a',
            'sw106a','sw114a','sw115b','sw119a'}
    for src,(file,pin) in INPUTS.items():
        path = (w if src in ('S02','S03') else d)/src/file
        if sha256(path.read_bytes()).hexdigest()!=pin:
            raise ValueError(src)
        calls = []
        blocks = defaultdict(list)
        with path.open(encoding='utf-8-sig') as f:
            it = csv.reader(f)
            header = next(it)
            start = header.index('ICI1')
            for r in it:
                g = tuple(F(x or '0') for x in r[start:start+4])
                if src in ('S02','S03'):
                    try:
                        day = datetime.strptime(r[6] if src=='S02' else r[12],
                                                '%Y-%m-%d' if src=='S02' else '%Y%m%d').date()
                    except ValueError:
                        continue
                    if min(g)>0 and (src=='S03' or int(r[10])>=5):
                        calls.append((day,r[0] if src=='S02' else '',g))
                elif src=='S01':
                    if 2005<=int(r[1][-4:])<=2012:
                        ids.add(r[0])
                        if int(r[2])>=5 and min(g)>=F(1,100):
                            calls.append((datetime.strptime(r[1].replace('-','/'),'%d/%m/%Y').date(),
                                          r[header.index('Clan')],g))
                else:
                    assert r[header.index('codaNUM2018')] not in ids
                    n = int(r[header.index('nClicks')])
                    if r[4]=='1.0' and 5<=n<=41:
                        v = tuple(F(x or '0') for x in r[start:start+n-1])
                        if min(v)>=F(1,100):
                            blocks[r[0][:5],n].append((r[0],r[header.index('Whale')],v))
        for (day,n),rows in blocks.items():
            for tag,role,g in rows:
                if tag in keep and role=='1' and not any(q!=tag and
                   max(abs(a-b) for a,b in zip(g,h))<=F(1,500) for q,_,h in rows):
                    calls.append((day,'',g[:4]))
        yield src,calls
from bisect import bisect_left,bisect_right
from collections import Counter
from itertools import accumulate,combinations
from math import lcm


def scores(rows,width):
    den = lcm(2000,*(x.denominator for q in rows for x in q))
    vals = [[int(v*den) for v in seq] for seq in rows]
    count = len(vals)
    edges = defaultdict(list)
    for i,j in combinations(range(4),2):
        a,b = [list(col) for col in zip(*[(r[i],r[j]) for r in vals])]
        if width in ('nearest','floor'):
            offset = den//2000 if width=='nearest' else 0
            left,right = [[(v+offset)//(den//1000) for v in col] for col in (a,b)]
            hist = Counter(right)
            actual = sum(x==y for x,y in zip(left,right))/count
            fake = sum(hist[v] for v in left)/(count**2)
        else:
            k = int(width*F(den,1000))
            actual = sum(max(k-abs(x-y),0) for x,y in zip(a,b))/(k*count)
            ordered = sorted(b)
            prefix = [0,*accumulate(ordered)]
            num = 0
            for x in a:
                lo,mid,hi = bisect_left(ordered,x-k),bisect_left(ordered,x),bisect_right(ordered,x+k)
                num += (k-x)*(mid-lo)+prefix[mid]-prefix[lo]
                num += (k+x)*(hi-mid)-prefix[hi]+prefix[mid]
            fake = num/(count**2*k)
        edges[i+1==j].append(actual-fake)
    u = fmean(edges[True])
    return u,u-fmean(edges[False])


def sweep(src,calls):
    for width,binned in [('nearest',False),('floor',False),(F(1,2),False),(1,False),(2,False),(1,True)]:
        grouping = defaultdict(list)
        for day,clan,g in calls:
            grouping[day,clan,int(20*sum(g)) if binned else 0].append(g)
        byday = defaultdict(list)
        for (day,clan,bin_id),v in grouping.items():
            if len(v)>=5:
                byday[day].append(scores(v,width))
        pts = [list(map(fmean,zip(*v))) for v in byday.values()]
        means = list(map(fmean,zip(*pts)))
        print(src,width,binned,len(byday),*means)
        if width==1:
            expected = {
                'S01':[(.012100150,.008468695),(.000926865,.000883249)],
                'S19A':[(.009393809,.005726474),(.002930852,.001531570)],
                'S02':[(.022438835,.008420360),(.001409906,.000022138)],
                'S03':[(.009639409,.005899883),(.008124147,.011341105)]}
            assert all(abs(x-y)<1e-8 for x,y in zip(means,expected[src][binned]))


if __name__=='__main__':
    for name,rows in independent(*map(Path,sys.argv[1:])):
        sweep(name,rows)
