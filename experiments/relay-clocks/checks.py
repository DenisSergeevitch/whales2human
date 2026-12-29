"""Small independent metric and geometric tests. Performed by: @weals-theater with OpenAI Codex."""
from collections import Counter
from math import dist
from pathlib import Path
from random import Random
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import linear
import relay


def programs(rng):
    outcomes = Counter()
    for k in range(120):
        model = relay.Model(fixed=k%5==1, speed=(10,20,500)[k%3],reaction=k%9)
        stations = [(rng.randrange(100),rng.randrange(100)) for _ in range(12)]
        if k%4==0:
            stations = stations[:4]*3
        sources = [(rng.randrange(100),rng.randrange(100)) for _ in range(3)]
        if k%3==0:
            sources[1] = sources[0]
        if k%7==0:
            sources[2] = stations[4]
        def gap(a,b):
            return sum(abs(x-y) for x,y in zip(a,b))
        d = [[gap(i,j) for j in stations] for i in stations]
        clock = [rng.randrange(-30,31) for _ in range(4)]
        sent = [0,rng.randrange(-40,151),rng.randrange(0,301)]
        lo,hi = [],[]
        for i,p in enumerate(stations):
            t = sent[i//4]+gap(sources[i//4],p)+clock[i%4]
            if k%13==0 and i==0:
                t -= 95
            lo.append(t-rng.randrange(0,16))
            hi.append(t+rng.randrange(0,16))
        data = lo,hi,d
        subset = tuple(tuple(4*r+i for i in sorted(rng.sample(range(4),rng.randrange(2,5))))
                       for r in range(3))
        C = relay.coefficient(*data)
        for u,v in ((0,1),(1,0),(2,0)):
            a = relay.merge(subset,C,u,v,model)
            b = linear.possible(data,subset,model,motion=(u,v))
            assert a==b
            outcomes['merge',a] += 1
        r = model.reaction
        for arrows in [((0,1,r),),((0,1,r),(1,2,r)),((0,2,r),(1,2,r))]:
            closure = arrows+(((0,2,2*r),) if arrows==((0,1,r),(1,2,r)) else ())
            a = relay.link(subset,C,closure,model)
            b = linear.possible(data,subset,model,arrows=arrows)
            assert a==b
            outcomes['relay',a] += 1
    print('full linear programs',sum(outcomes.values()))
    print('LP agreement by test and outcome',sorted(outcomes.items()))


def planted(rng):
    for k in range(120):
        source = [(rng.randrange(-200000,200001),rng.randrange(-200000,200001),
                   rng.randrange(1000,500001)) for _ in range(3)]
        source[1] = (source[0][0]+900,source[0][1],source[0][2])
        clock = [rng.randrange(-30000,30001) for _ in range(4)]
        rows = []
        time = 0
        for u in range(3):
            if u:
                time += 100000+relay.separation(source[u-1],source[u])
            points = tuple((rng.randrange(-100000,100001),rng.randrange(-100000,100001),
                            rng.randrange(2000,30001)) for _ in range(4))
            stamps = [time+round(dist(source[u],pt)/1.4691)+clock[i]+rng.randrange(-998,999)
                      for i,pt in enumerate(points)]
            stamps[rng.randrange(4)] += 500000
            rows.append((tuple(stamps),points))
        m = relay.Model(image=False,radius=0,reaction=10000)
        # These deliberately corrupted rows need not meet the direct
        # positive control used to select the measured panel.
        C = relay.coefficient(*relay.measurements(rows,m))
        assert relay.can_merge(C,m)
        assert relay.responses(C,m)==(True,True,True,True)
    print('moving direct examples with a relay and arbitrary marks per row',120)


if __name__ == '__main__':
    rng = Random(4411)
    programs(rng)
    planted(rng)
