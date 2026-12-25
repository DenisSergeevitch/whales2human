"""T-789. Pairwise crop displacements that do not require the crop origin."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from quietjoin_edges import SHA, read, wham
from quietjoin_march import ROWS

TAGS = ("sw061b","sw090a","sw090b")
US = 1_000_000


def shared(wav):
    wham.check(wav)
    groups = wham.components(wav)
    for group,offsets in groups.items():
        if len(offsets)<2:
            continue
        data = {i:wham.pcm(wav,i) for i in offsets}
        for i,j in combinations(sorted(offsets),2):
            rate,x = data[i]
            same,y = data[j]
            assert same==rate
            if x.shape[1]!=2:
                continue
            q = offsets[j]-offsets[i]
            start,end = max(q,0),min(len(x),len(y)+q)
            if 20*(end-start)<rate:
                continue
            frames = x[start:end]
            assert frames.tobytes()==y[start-q:end-q].tobytes()
            if len(set(frames[:,0]))<16:
                continue
            yield i,j,group,rate,q,q+len(y)-len(x),len(x),len(y)


def catalogue(table):
    groups = defaultdict(list)
    stats = Counter()
    for line,row in enumerate(read(table,SHA),2):
        tag,rec = row["Tag"],row["REC"]
        if tag not in TAGS:
            continue
        stats[tag,"rows"]+=1
        n = int(row["nClicks"])
        if "_" not in rec or not 3<=n<=41:
            continue
        gaps = [Fraction(row[f"ICI{k}"] or 0) for k in range(1,n)]
        if min(gaps)>0:
            stats[tag,"kept"]+=1
            groups[tag,rec].append((line,Fraction(row["TsTo"]),sum(gaps)))
    print("calls",sorted(stats.items()))
    for (tag,rec),rows in sorted(groups.items()):
        for (i,x,d),(j,y,e) in combinations(rows,2):
            yield tag,i,j,y-x,y+e-x-d,y+d-x-e,d,e


def scan(pairs,clips,tol):
    # Compare exact common-denominator integers and independent fractional search.
    den = 10**16
    assert all(den%v.denominator==0 for p in pairs for v in p[3:])
    assert all(US%p[3].denominator==0 for p in pairs)
    starts = np.array([int(p[3]*US) for p in pairs],dtype=np.int64)
    ends = [tuple(int(v*den) for v in p[4:6]) for p in pairs]
    order = sorted((p[3],k) for k,p in enumerate(pairs))
    keys = [v for v,k in order]
    eps = Fraction(tol,US)
    for i,j,component,rate,q,r,n,m in clips:
        for a,b,delta,tail,w,h in ((i,j,q,r,n,m),(j,i,-q,-r,m,n)):
            # Files a,b in that order correspond to CSV lines in increasing row order.
            assert int(abs(starts).max())*rate+abs(delta)*US<2**63
            idx = np.flatnonzero(abs(starts*rate-delta*US)<=tol*rate)
            start = Fraction(delta,rate)
            candidates = order[bisect_left(keys,start-eps):bisect_right(keys,start+eps)]
            assert set(idx)=={k for _,k in candidates}
            for k in idx:
                yes,wrong = (abs(v*rate-tail*den)<=tol*rate*(den//US) for v in ends[k])
                tag,u,v,g,f,s,d,e = pairs[k]
                # Recompute the second constraint from the implied pad difference.
                x,y = Fraction(w,rate),Fraction(h,rate)
                assert yes==(abs((start-g)+(y-e)-(x-d))<=eps)
                assert wrong==(abs((start-g)+(y-d)-(x-e))<=eps)
                if u in {r for pair in ROWS for r in pair} and v==u+1 or wrong:
                    print("window" if not wrong else "swapped",tol,tag,u,v,a,b,rate,
                          float(US*(start-g)),float(US*(Fraction(tail,rate)-f)))
                yield tag,u,v,a,b,component,yes,wrong,(x-d+y-e)/2,rate


def main(table,wav):
    pairs = list(catalogue(table))
    clips = list(shared(wav))
    views = {r for pair in ROWS for r in pair}
    assert len(views)==18 and views=={u for t,u,v,*_ in pairs if u in views and v==u+1}
    print("pairs",Counter(p[0] for p in pairs))
    print("stereo",len(clips),len({u[2] for u in clips}),Counter(u[3] for u in clips))
    print("493",[(i,j,q,r) for i,j,_,rate,q,r,*_ in clips if 493 in (i,j)])
    for tol in (150,1000):
        results = list(scan(pairs,clips,tol))
        calls = Counter((u,v) for t,u,v,a,b,c,ok,*_ in results if ok)
        files = Counter(tuple(sorted((a,b))) for t,u,v,a,b,c,ok,*_ in results if ok)
        leads = Counter()
        total = defaultdict(Counter)
        focus = defaultdict(Counter)
        for tag,u,v,a,b,group,ok,wrong,pad,rate in results:
            lead = ok and not wrong and calls[u,v]==files[tuple(sorted((a,b)))]==1
            for label,flag in zip(("start","both","swapped","lead"),(True,ok,wrong,lead)):
                total[tag][label]+=int(flag)
                if u in views and v==u+1:
                    focus[tag][label]+=int(flag)
            if lead:
                leads[tag,group]+=1
                print("lead",tol,tag,u,v,a,b,group,rate,round(float(pad),7))
        for tag in TAGS:
            print("summary",tol,tag,dict(total[tag]),"windows",dict(focus[tag]),
                  "components",sum(t==tag for t,k in leads))


if __name__ == "__main__":
    main(*map(Path,sys.argv[1:]))
