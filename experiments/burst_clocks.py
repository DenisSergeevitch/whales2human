"""Threshold learning, elapsed-only flags and the timing design of PR 794."""
from bisect import bisect_right as after
from collections import Counter, defaultdict
from pathlib import Path
from typing import NamedTuple
import json
import runpy
import sys

S = 10**6
D = S//5
BIG = 10**20


def train(streams,stops,names):
    # At g=1 each distinct mark gives one opening, regardless of ties.
    # Losing a true opening at g=gap+1 raises errors by one, and losing a
    # false positive lowers them by one. Counts at a tied time share one vote.
    steps = Counter()
    initial = 0
    for name in names:
        calls = [r[3] for r in streams[name] if not r[2] and r[3][0]<=stops[name]]
        starts = Counter(c[0] for c in calls)
        marks = sorted({m for c in calls for m in c if m<=stops[name]})
        initial += sum(abs(1-starts[m]) for m in marks)
        for u,v in zip(marks,marks[1:]):
            steps[v-u+1] += 1 if starts[v] else -1
    pieces = []
    cost = initial
    lo = 1
    for boundary in sorted(steps):
        pieces.append((cost,lo,boundary-1))
        cost += steps[boundary]
        lo = boundary
    pieces.append((cost,lo,lo))
    best = min(r[0] for r in pieces)
    winners = []
    for c,low,high in pieces:
        if c!=best:
            continue
        if winners and winners[-1][1]+1==low:
            winners[-1][1] = high
        else:
            winners.append([low,high])
    return best,winners


def detect(pool,g):
    return [v for j,v in enumerate(pool) if not j or v-pool[j-1]>=g]


class Tape(NamedTuple):
    own: list
    own_clicks: list
    other: list
    other_clicks: list
    guess: list
    reports: list
    proxy: list
    stop: int
    sections: list


def tape(rows,stop,g):
    ow,ot = [],[]
    first = {}
    for _,rec,role,c in rows:
        first[rec] = min(first.get(rec,BIG),c[0])
        (ow if role else ot).append(c)
    marks = sorted(t for c in ot for t in c)
    reports,proxy = [],[]
    for c in ot:
        if len(c)>=3:
            h = c[2]+S//10
            reports.append((c[0],h))
            proxy.append((marks[after(marks,c[2])-3],h))
    return Tape(sorted(c[0] for c in ow),sorted(m for c in ow for m in c),
                sorted(c[0] for c in ot),marks,detect(marks,g),
                sorted(reports),sorted(proxy),stop,sorted(first.values()))


def mark_errors(t):
    x = Counter(v for v in t.other if v<=t.stop)
    y = Counter(v for v in t.guess if v<=t.stop)
    return dict(openings=x.total(),miss=(x-y).total(),extra=(y-x).total())


def clocks(b,offset=0):
    for i,m in enumerate(b.own):
        start = m+S
        finish = min(m+8*S,b.stop-D)
        if i+1<len(b.own):
            finish = min(finish,b.own[i+1]-1)
        for t in range(start+(offset-start)%D,finish+1,D):
            yield t,i


class Tick(NamedTuple):
    t: int
    hit: int
    x: tuple
    guess: tuple
    delayed: int
    proxy: int
    stale: int


def report_on(seq,t):
    j = after(seq,(t-4*D,BIG))
    while j<len(seq) and seq[j][0]<=t-D:
        if seq[j][1]<=t:
            return 1
        j += 1
    return 0


def inputs(b,t,i,horizon=8*S):
    a = b.own
    age = t-a[i]
    assert S<=age<=8*S and i+1==after(a,t) and t+D<=b.stop
    gap = a[i]-a[i-1] if i>0 else 10*S
    def times(v,lo,hi):
        return min(5,after(v,t-lo)-after(v,t-hi))
    feats = [1]+[0]*14
    feats[1+min(13,int(2*(age-S)//S))] = 1
    feats += [min(10*S,gap)/(10*S),int(i>0 and abs(age-gap)<=S//2),times(a,0,8*S)]
    mid = times(b.other_clicks,D,4*D)
    clicks = [times(b.own_clicks,0,D),times(b.own_clicks,D,4*D),
              times(b.other_clicks,0,D),mid,int(mid>0)]
    def full(ot):
        return tuple(feats+[times(ot,4*D,horizon),int(times(ot,0,D)>0)]+clicks+
                     [int(times(ot,D,4*D)>0)])
    return Tick(t,int(i+1<len(a) and a[i+1]<=t+D),full(b.other),full(b.guess),
                report_on(b.reports,t),report_on(b.proxy,t),int(times(b.other,6*D,9*D)>0))


def bands(rows):
    x = Counter()
    for r in rows:
        for name,value in (("all",1),("flag",r.x[-1]),("guess",r.guess[-1]),
                           ("extra",r.guess[-1]>r.x[-1]),("miss",r.x[-1]>r.guess[-1]),
                           ("young",r.x[19]!=r.guess[19]),("older",r.x[18]!=r.guess[18]),
                           ("changed",r.x!=r.guess),("delayed",r.delayed),("proxy",r.proxy),
                           ("reconstruct",r.delayed!=r.proxy)):
            if value:
                x[name] += 1
                x[name+"_yes"] += r.hit
    return dict(x)


def read(data):
    lib = runpy.run_path(str(Path(__file__).with_name("burst_input.py")))
    streams,ends = lib["read"](data)
    dev = lib["DEV"]
    cuts = {}
    for omit in ["none",*dev]:
        cuts[omit] = train(streams,ends,[n for n in dev if n!=omit])
    return lib,streams,ends,cuts


def support(data):
    lib,streams,ends,cuts = read(data)
    # Endpoint agreement is sufficient for every interior threshold by monotonicity.
    assert len(cuts["none"][1])==1
    low,high = cuts["none"][1][0]
    for n,rows in streams.items():
        b = tape(rows,ends.get(n,BIG),low)
        assert b.guess==detect(b.other_clicks,high)
    yield dict(training=cuts,all_minimizers_agree=True)
    err = 0
    for n,rows in sorted(streams.items()):
        tape0 = tape(rows,ends.get(n,BIG),cuts["none"][1][0][0])
        z = mark_errors(tape0)
        if n in lib["DEV"]:
            err += z["miss"]+z["extra"]
        yield dict(key=n,labels=z,**bands(inputs(tape0,t,i) for t,i in clocks(tape0)))
    assert err==cuts["none"][0]


def test():
    toy = [(1,"a",1,(0,)),(2,"a",0,(S,2*S,3*S)),(3,"a",0,(S,4*S)),(4,"a",1,(2*S,))]
    stream = tape(toy,4*S,S)
    assert stream.guess==[S,2*S,3*S,4*S]
    best,winners = train({"r":toy},{"r":4*S},["r"])
    assert best==1 and winners==[[S+1,S+1]]
    rows = [inputs(stream,t,i) for t,i in clocks(stream)]
    assert rows[0].x[-1]==0 and rows[1].x[-1]==1 and rows[4].hit
    assert rows[4].t==S+4*D and rows[4].x[-1]==0
    assert not report_on([(0,D+1)],D) and report_on([(0,D)],D)
    assert not report_on([(0,D)],4*D)
    print("Gap ties, availability, cue and target checks passed")


if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Require assertions and DATA or --test")
    if sys.argv[1]=="--test":
        test()
    else:
        for z in support(sys.argv[1]):
            print(json.dumps(z),flush=True)
