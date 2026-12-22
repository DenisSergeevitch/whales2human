"""Exact observed and risk-weighted comparisons of a future onset shortage."""
from bisect import bisect_left as left,bisect_right as right
from collections import Counter,defaultdict
from fractions import Fraction as F
from pathlib import Path
import runpy
import json
import sys

S = 10**22
HALF = S//2
R = (5,10)


def part(a,b,t,lo,hi,r=HALF,first=False,priority=False,reverse=False):
    marks = a[right(a,t+lo*S//10):right(a,t+hi*S//10)]
    if not marks:
        return 0
    if reverse:
        j = left(b,t)
        def aligned(x):
            if first:
                return j>0 and abs(b[j-1]-x)<=r
            return left(b,x-r,0,j)<right(b,x+r,0,j)
    else:
        j = right(b,t)
        def aligned(x):
            if first:
                return j<len(b) and abs(b[j]-x)<=r
            return left(b,x-r,j)<right(b,x+r,j)
    return 1 if (any if priority else all)(aligned(x) for x in marks) else 2


def controls(a,b,good,t):
    near = part(a,b,t,*R)
    early = right(a,t)<right(a,t+HALF)
    return dict(radius20=part(a,b,t,*R,r=S//5),radius35=part(a,b,t,*R,r=35*S//100),
                first=part(a,b,t,*R,first=True),priority=part(a,b,t,*R,priority=True),
                unflagged=part(a,good,t,*R),early=0 if not near else 1 if early else 2,
                previous=part(a,b,t,-10,-5,reverse=True))


def add(counts,weights,key,which,event,den):
    counts[key,which,den] += 1
    if event:
        weights[key,which] += 1


def split(m,streams,days,roster):
    counts,weights = Counter(),Counter()
    for tag,waits in roster.items():
        a = [r.start for r in streams[tag] if r.role==0]
        b = [r.start for r in streams[tag] if r.role==1]
        good = [r.start for r in streams[tag] if r.role==1 and not r.flag]
        for u,peers in m["compare"](waits):
            den = len(peers)
            for w in peers:
                t = w.origin+u.length
                hit = w==u
                def score(key,which):
                    add(counts,weights,key,which,hit,den)
                for lo,hi,_,_ in m["TARGETS"]:
                    v = part(a,b,t,lo,hi)
                    score(f"band/{lo}/{hi}",v)
                    if (lo,hi)==R:
                        late = v
                score("tag/"+tag,late)
                score("date/"+days[tag],late)
                score("duration/"+m["duration"](u),late)
                if tag!="sw061b":
                    score("without_061b",late)
                for k,v in controls(a,b,good,t).items():
                    score(k,v)
    total = Counter()
    for (key,v,den),freq in counts.items():
        total[key,v] += F(freq,den)
    for k in sorted({k for k,v in total}):
        rows = []
        for j in (0,1,2):
            o,e = weights[k,j],total[k,j]
            rows.append(dict(o=o,e=float(e),difference=float(o-e),exact=str(o-e)))
        assert sum(total[k,v] for v in (0,1,2))==sum(w["o"] for w in rows)
        yield dict(key=k,n=sum(w["o"] for w in rows),absent=rows[0],near=rows[1],far=rows[2])


def reach(m,streams,roster,horizon):
    # Combine repeated occurrences before bounding gaps in coverage.
    labels = {}
    weights = defaultdict(lambda:[0,F()])
    complete = []
    observed,expected = 0,F()
    total = 0
    for tag,waits in roster.items():
        a = [r.start for r in streams[tag] if r.role==0]
        for u,peers in m["compare"](waits):
            available = []
            n = len(peers)
            for w in peers:
                t = w.origin+u.length
                ok = t+horizon<=w.coverage
                v = m["present"](a,t,*R)
                key = (tag,t)
                assert labels.setdefault(key,(v,ok))==(v,ok)
                weights[key][0] += int(u==w)
                weights[key][1] += F(1,n)
                if ok:
                    available.append(v)
            total += 1
            if u.origin+u.length+horizon<=u.coverage:
                observed += m["present"](a,u.origin+u.length,*R)
                expected += F(sum(available),len(available))
                complete.append(len(available))
    diff = lower = upper = F()
    no = ne = F()
    for k,(o,e) in weights.items():
        flag,ok = labels[k]
        diff += (o-e)*flag
        if not ok:
            no += o
            ne += e
            if not flag:
                lower += min(0,o-e)
                upper += max(0,o-e)
    return dict(horizon=horizon/S,events=total,obs_lack=float(no),ref_lack=float(ne),
                distinct=len(labels),difference=float(diff),low=float(diff+lower),high=float(diff+upper),
                selected_n=len(complete),selected_o=observed,selected_e=float(expected))


def test():
    # Durations of two waits are 2 s and 2.75 s. Future A is .1 s later than B.
    b = [2*S,102*S+3*S//4]
    a = [v+S//10 for v in b]
    assert [part(a,b,t,*R) for t in (b[0],102*S,b[1])]==[0,1,0]
    a.append(1002*S)
    assert part(a,b,1001*S,*R)==2
    assert part([HALF],[],0,*R)==0 and part([S],[],0,*R)==2
    assert part([S],[S+HALF],0,*R)==1
    assert part([S],[S+HALF+1],0,*R)==2
    assert part([HALF+1,S],[1],0,*R)==2
    assert part([HALF+1,S],[1],0,*R,priority=True)==1
    assert part([-S+1],[-S],0,-10,-5,reverse=True)==1
    print("Toy reference, exact boundaries and multiple-onset checks passed")


if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Require assertions and DATA or --test")
    if sys.argv[1]=="--test":
        test()
    else:
        readers = runpy.run_path(str(Path(__file__).with_name("mirror_data.py")))
        streams,days,roster,gate = readers["prepare"](sys.argv[1])
        print(json.dumps(gate))
        for row in split(readers,streams,days,roster):
            print(json.dumps(row),flush=True)
        for h in (S,3*HALF):
            print(json.dumps(reach(readers,streams,roster,h)),flush=True)
