"""Deletion, release-boundary, refit and date-omission sensitivities."""
from bisect import bisect_left,bisect_right
from itertools import product
from math import fsum,sumprod
from pathlib import Path
import runpy
import json
import sys

S = 10**6
D = S//5


def gap_gain(r,beta,loss):
    return loss(sumprod(r.guess[:-1],beta["base"]),r.hit)-loss(sumprod(r.guess,beta["full"]),r.hit)


def removed(b,c,cut,j):
    pool = b.other_clicks[:j]+b.other_clicks[j+1:]
    return b._replace(other_clicks=pool,guess=c["detect"](pool,cut))


def deletion(c,b,beta,cut,loss):
    schedule = list(c["clocks"](b))
    times = [t for t,i in schedule]
    base = [gap_gain(c["inputs"](b,t,i),beta,loss) for t,i in schedule]
    changes = []
    for j,m in enumerate(b.other_clicks):
        lo = bisect_left(times,m)
        end = b.other_clicks[j+1] if j+1<len(b.other_clicks) else m
        # The next mark is the only one whose preceding gap can change.
        hi = bisect_left(times,end+8*S)
        if lo==hi:
            changes.append(0.)
            continue
        new = removed(b,c,cut,j)
        def delta(k):
            return gap_gain(c["inputs"](new,*schedule[k]),beta,loss)-base[k]
        v = fsum(delta(k) for k in range(lo,hi))
        if j in (0,len(b.other_clicks)//2,len(b.other_clicks)-1):
            assert abs(v-fsum(map(delta,range(len(schedule)))))<1e-12
        changes.append(v)
    return dict(n=len(times),marks=len(changes),base=fsum(base),
                low=min(changes,default=0),high=max(changes,default=0))


def filtered(c,b):
    b = b._replace(guess=b.guess[1:])
    for t,i in c["clocks"](b):
        j = bisect_right(b.sections,t)
        if j and t-b.sections[j-1]>=8*S:
            yield c["inputs"](b,t,i)


def averages(groups,fit,c,beta):
    scored = [fit["summary"](z,beta,c["bands"]) for z in groups]
    assert all(scored)
    return {k:fsum(w["gain"][k] for w in scored)/len(groups) for k in fit["NAMES"]}


def boot(values):
    q = sorted(fsum(w)/7 for w in product(values,repeat=7))
    assert len(q)==7**7
    return dict(nonpositive=sum(x<=0 for x in q),low=q[len(q)//40],high=q[-1-len(q)//40],
                min_leave=min((fsum(values)-v)/6 for v in values),
                max_leave=max((fsum(values)-v)/6 for v in values))


def example(b,c):
    # Post hoc counterexample to a fixed threshold on the original clock.
    seq = b.other_clicks
    gaps = [c["BIG"]]+[v-u for u,v in zip(seq,seq[1:])]
    pairs = []
    witness = []
    lost = set()
    for t,i in c["clocks"](b):
        r = c["inputs"](b,t,i)
        lo,hi = bisect_right(seq,t-4*D),bisect_right(seq,t-D)
        m = max(gaps[lo:hi],default=0)
        pairs.append((m,r.x[-1]))
        if r.x[-1]!=r.guess[-1]:
            j = bisect_right(b.other,t-D)
            assert r.x[-1] and j and t-4*D<b.other[j-1]
            lost.add(j)
        if t in (128*S,128*S+D):
            witness.append((hi-lo,m,r.x[-1]))
    assert len(witness)==2 and witness[0][:2]==witness[1][:2] and witness[0][2]!=witness[1][2]
    choices = {1}|{m+1 for m,y in pairs if m<c["BIG"]}
    lower = min(sum((m>=g)!=y for m,y in pairs) for g in choices)
    return dict(n=len(pairs),openings=len(lost),minimum=lower,
                same_count=witness[0][0],same_maximum=True,assignments=[z[2] for z in witness])


def run(data,scores):
    folder = Path(__file__).parent
    c = runpy.run_path(str(folder/"burst_clocks.py"))
    fit = runpy.run_path(str(folder/"burst_fit.py"))
    lib,streams,ends,cuts = c["read"](data)
    g = cuts["none"][1][0][0]
    primary = json.loads(Path(scores).read_text().splitlines()[0])
    assert primary["mode"]=="primary" and primary["cut"]==g
    beta = primary["weights"]
    names = {p:ns for p,ns in fit["dates"](lib,streams) if p in ("later","140","143","alternate")}
    table = fit["build"](c,streams,ends,g)
    rows = [fit["summary"](table[n],beta,c["bands"]) for n in lib["LATER"]]
    for key in ("full","gf","gapfull","difference","retrained_difference"):
        def get(z):
            v = z["gain"]
            if key=="difference":
                return v["gf"]-v["full"]
            if key=="retrained_difference":
                return v["gapfull"]-v["gapbase"]
            return v[key]
        yield dict(check="date",key=key,**boot([get(z) for z in rows]))
    for n in sorted(set(streams)-set(lib["DEV"])):
        b = c["tape"](streams[n],ends.get(n,c["BIG"]),g)
        extra = {"witness":example(b,c)} if n=="sw140b_Coda_25" else {}
        yield dict(check="deletion",key=n,**deletion(c,b,beta,g,fit["loss"]),**extra)
    for label,seq in names.items():
        byfile = [list(filtered(c,c["tape"](streams[n],ends.get(n,c["BIG"]),g))) for n in seq]
        z = [v for rows in byfile for v in rows]
        groups = [z] if label.isdigit() else byfile
        yield dict(check="coverage",key=label,n=len(z),hits=sum(r.hit for r in z),
                   **averages(groups,fit,c,beta))
    for omitted in [*lib["DEV"],"one_second"]:
        cut = S if omitted=="one_second" else cuts[omitted][1][0][0]
        if cut!=g:
            grid = fit["build"](c,streams,ends,cut)
        else:
            grid = table
        training = [r for key in lib["DEV"] if key!=omitted for r in grid[key]]
        weights = fit["train"](training)
        for label,seq in names.items():
            groups = [[r for k in seq for r in grid[k]]] if label.isdigit() else [grid[k] for k in seq]
            yield dict(check="refit",omit=omitted,key=label,cut=cut,
                       **averages(groups,fit,c,weights))


if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=3:
        raise SystemExit("Require assertions and DATA SCORES")
    for record in run(*sys.argv[1:]):
        print(json.dumps(record,allow_nan=False),flush=True)
