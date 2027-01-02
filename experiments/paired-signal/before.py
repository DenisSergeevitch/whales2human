"""Separate post-score audit of movement history strictly before the cue."""
from pathlib import Path
import math
from bisect import bisect_right
import json
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import events
import forecast
import gate
import source
import verify


def previous(ends,h):
    earlier=bisect_right(ends,h)
    count=earlier-bisect_right(ends,h-240000)
    age=min(1800.,(h-ends[earlier-1])/1000) if earlier else 1800.
    return [count,math.log1p(age)]


def calculate():
    tables=gate.tables()
    rows=[]
    separation=[]
    for group,(a,b) in zip(forecast.TAG,source.PAIRS):
        for A,B in ((a,b),(b,a)):
            ta,ya,aa,_=forecast.inputs(*tables,A,'primary')
            tb,yb,bb,_=forecast.inputs(*tables,B,'primary')
            sa,_=events.signal(tables[1],A)
            sb,_=events.signal(tables[1],B)
            ea=[u for u,d in aa]
            eb=[u for u,d in bb]
            for i in range(8,len(tb)-1):
                t=int(tb[i])
                h=t-180000
                q=t-20000
                if q-120000<max(sa[0],sb[0]) or q>min(sa[1],sb[1]):continue
                j=bisect_right(ta,h)-1
                if j<5 or h-ta[j]>=60000:continue
                assert tb[i-3]==h and ta[j]<=h
                xa=ya[j-5:j+1]
                xb=yb[i-8:i-2]
                if not np.all(np.isfinite(np.r_[xa,xb,yb[i:i+2]])):continue
                if min(min(xa),min(xb))<0 or min(xa[-1],xb[-1])<100:continue
                frame=events.vector(xa,xb,ea,eb,q)
                frame[21:25]=previous(eb,h)+previous(ea,h)
                for seq,ends in ((aa,ea),(bb,eb)):
                    for u,d in seq[bisect_right(ends,q-60000):bisect_right(ends,q)]:
                        assert (u-h)/1000-d>0.001
                        separation.append((u-h)/1000-d)
                rows.append((group,A,B,t,frame,abs(yb[i+1]-yb[i]-frame[5])))
    print("Minimum history-to-labeled-onset difference in seconds",round(min(separation),3))
    return rows


def recount():
    depths,spans,codas,buzz=verify.raw_data()
    check=[]
    for group,pr in verify.PAIRS.items():
        a,b=["sw"+name for name in pr.split()]
        for A,B in ((a,b),(b,a)):
            u,v=depths[A],depths[B]
            for t in sorted(v):
                q=t-20000
                h=t-180000
                p=h-((h-min(u))%60000)
                if q<max(min(spans[A]),min(spans[B]))+120000 or q>min(max(spans[A]),max(spans[B])):continue
                if p not in u or p-300000 not in u or t-480000 not in v or t+60000 not in v:continue
                am,bm=verify.motion(u,p),verify.motion(v,h)
                if am is None or bm is None or min(am[0],bm[0])<100:continue
                if not math.isfinite(v[t]+v[t+60000]):continue
                gap=u[p]-v[h]
                row=bm+am+[gap,abs(gap),bm[5]*am[5]]
                for tag in [B,A]:
                    hist=sorted((x,d) for x,d in buzz[tag] if x<=h)
                    row.extend(verify.activity(hist,h,240000))
                for tag,cut in [(B,q),(A,q),(A,q-60000)]:
                    row.append(int(any(cut-60000<x<=cut for x,d in buzz[tag])))
                answer=abs((v[t+60000]-v[t])-(v[h]-v[h-60000]))
                check.append((group,B,t,row,answer,None))
    return check


def main():
    if not __debug__:raise RuntimeError("Enable assertions")
    rows=calculate()
    second=recount()
    for x,y in zip(rows,second,strict=True):
        assert (x[0],x[2],x[3])==y[:3]
        assert np.allclose(x[4],y[3],rtol=0,atol=1e-10) and abs(x[5]-y[4])<1e-10
    cols=lambda n:list(range(n))
    ec=[cols(21),cols(21)+[26],cols(25),cols(25)+[26],cols(26),cols(27),cols(26)+[27]]
    result={}
    for forward in [False,True]:
        s=events.run(rows,forward)
        result["chronological" if forward else "primary"]=s
        if s['status']!='scored':
            print(s)
            continue
        verify.check(second,s,ec,4,forward)
        print("Forward only",forward,"rows",s["n"],"groups",len(s["folds"]))
        for key,d in s["comparisons"].items():
            print(key,"gain %",round(100*d["gain"],4),"wins",d["wins"])
        for label,d in s["folds"].items():
            print(label,d["n"],"gain %",round(100*(1-d['loss'][5]/d['loss'][4]),4))
    (source.HERE/"before.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")


if __name__=="__main__":
    main()
