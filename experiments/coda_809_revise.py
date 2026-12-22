"""22 Dec 2026, after scoring. Recheck H1 interference, H3 resolution and small dates."""
import csv
import math
import runpy
import sys
from collections import defaultdict
from fractions import Fraction as F
from itertools import pairwise
from pathlib import Path
from statistics import mean

import numpy as np

path = Path(__file__).resolve()
public = path.stem.startswith("coda_")
primary = runpy.run_path(str(path.with_name("coda_809.py" if public else "main.py")))
check = runpy.run_path(str(path.with_name("coda_809_check.py" if public else "check.py")))
table = Path(sys.argv[1])
primary["verify"](table,primary["TABLE"])


def intervals(tag):
    # Screen even long marks and disputed annotations, never use them as target labels.
    with table.open(newline='') as f:
        for r in csv.DictReader(f):
            if r["Tag"]!="sw"+tag or r["Focal"]!="1.0":
                continue
            t = F(r["TsTo"])
            g = [F(r.get("ICI"+str(j)) or 0) for j in range(1,int(r["nClicks"]))]
            yield t,t+sum(g)


def cases(tag):
    rows = [r for r in primary['calls'](table,tag) if r.own]
    independent = [r for r in check['calls'](table,tag) if r.own]
    assert rows==independent
    fs,acc,m = primary["sensors"](tag)
    ref = {k:(n,s) for k,n,s in check["evaluate"](independent,fs,acc,m)}
    control = list(intervals(tag))
    pool = defaultdict(list)
    def win(x,y):
        return (1+int(x>y)-int(x<y))/2

    for r in rows:
        u,v = r.t,r.end
        times = r.clicks[1:-1]
        regular = [u+j*(v-u)/(r.n-1) for j in range(1,r.n-1)]
        reflected = [u+v-t for t in reversed(times)]
        delta = [mean(abs(p-q) for p,q in zip(times,other)) for other in [regular,reflected]]
        overlap = any(x<=u-F(37,10) and y>=u-F(43,10) for x,y in control)
        # Post hoc split by the entire shifted target span, including both shoulders.
        busy = any(x <= v-F(37,10) and y >= u-F(43,10) for x,y in control)
        durations = [q.end-q.t for q in rows if q.n==r.n and abs(q.end-q.t-(v-u))>=F(1,5)]

        def score(shift):
            def at(t):
                s = (t-shift)*fs-F(1,2)
                i = math.floor(s)
                j = math.ceil(s)
                assert 0<=i<=j<len(acc)-1
                x,y = [np.linalg.norm(acc[k+1]-acc[k]) for k in (i,j)]
                assert np.isfinite([x,y]).all()
                return x+float(s-i)*(y-x)
            h1 = int(at(u)>max(at(u-F(3,10)),at(u+F(3,10))))
            out = {"1":h1,"1overlap" if overlap else "1clear":h1}
            if durations:
                final = at(v)
                out["2"] = mean(win(final,at(u+d)) for d in durations)
            if r.n>=4:
                observed = mean(map(at,times))
                for suffix,template,d in zip(("e","r"),(regular,reflected),delta):
                    code = "3"+suffix
                    out[code] = win(observed,mean(map(at,template)))
                    if d>=F(1,20):
                        out[code+"50"] = out[code]
                    if min(delta)>=F(1,20):
                        out[code+"both"] = out[code]
                gaps = [b-a for a,b in pairwise(r.clicks)]
                if max(gaps)-min(gaps)>=F(1,10) and gaps.count(max(gaps))==1:
                    mid = [at((a+b)/2) for a,b in pairwise(r.clicks)]
                    low = mid.pop(gaps.index(max(gaps)))
                    out["4"] = win(mean(mid),low)
            return out
        now,early = score(0),score(4)
        for k in now:
            pool[k].append((now[k],early[k]))
            if k in ("2", "3e", "3r", "4"):
                pool[k+("overlap" if busy else "clear")].append((now[k], early[k]))
    for k in ("1","2","3e","3r","4"):
        n,s = ref.get("main"+k,(0,[]))
        assert n==len(pool[k])
        if n:
            np.testing.assert_allclose(np.mean(pool[k],0),s,rtol=0,atol=1e-10)
    return pool


for group,tags in [('dev',primary['DEV']),('later',primary['LATER'])]:
    data = {t:cases(t) for t in tags}
    for k in sorted(set().union(*data.values())):
        counts = [len(data[t][k]) for t in tags]
        print('counts',group,k,*counts)
        for minimum in [1,5]:
            days = [np.mean(data[t][k],0) for t in tags if len(data[t][k])>=minimum]
            if not days:
                continue
            x,y = np.array(days).T
            n = sum(c for c in counts if c>=minimum)
            z = x-y
            omit = [(z.sum()-g)/(len(z)-1) for g in z] if len(z)>1 else [float('nan')]
            print(group,k,minimum,n,len(days),f'{x.mean():.6f}',f'{y.mean():.6f}',
                  int((z>0).sum()),f'{min(omit):.6f}',f'{max(omit):.6f}')
print('Original same-role wearer scores verified against separate calculation.')
