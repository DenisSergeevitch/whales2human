"""Small exhaustive checks independent of recordings. Python 3.12."""
from fractions import Fraction as F
from pathlib import Path
from random import Random
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import route as r
import geometry as g
import verify as v


def exhaustive(points,rng,k):
    tol = rng.choice([0,5,50,140])
    rate = F(rng.choice([0,7,28,40]),rng.choice([1,1,3]))
    span = rng.choice([0,30,30])
    weights = [F(rng.randint(-3,6),rng.randint(1,13)) for _ in points]
    signs = [int(p[2]>=3)-int(p[2]<=-3) for p in points]
    H = rng.choice([430,800])
    mode = rng.choice([-1,0,1])
    speed = rng.choice([F(1,9),F(2),F(31,20)])
    if k==0:
        terms=r.constraints(points,span,tol)
        cfg=v.configuration(span,tol,rate,rate)
        limit=rate
    elif k==1:
        terms=g.speed_table(points,H,mode,0)
        cfg=v.configuration(30,140,g.rate(speed,mode),g.rate(speed,-mode),F(20000*H,g.C))
        limit=speed
    else:
        terms=g.band_table(points,H)
        cfg=v.configuration(30,tol,g.rate(g.V,1),g.rate(g.V,-1),F(20000*H,g.C))
        limit=tol
    live,adj=r.graph(points,terms,limit)
    best,worst=0,F(1)
    for mask in range(1<<len(points)):
        ids=list(r.bits(mask))
        possible=not (mask & ~live) and not any(mask & adj[i] for i in ids)
        assert possible==v.reaches([points[i] for i in ids],cfg)
        if possible:
            best=max(best,sum(weights[i] for i in ids))
            worst=min(worst,F(sum(signs)-sum(signs[i] for i in ids),3+len(points)-len(ids)))
    assert best==r.optimum(live,adj,weights)[0]==v.search(points,weights,cfg)
    assert worst==r.ratio(points,live,adj)[0]==v.search(points,signs,cfg,True)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    rng=Random(4404)
    for i in range(180):
        # Include overlaps, repeated centers, simultaneous touching edges,
        # cap violations and close conflicts at nominally low speeds.
        base=rng.choice([0,400,3100,5920])
        pts=sorted((5*rng.randint(-20,25),base+rng.randint(-200,280),
                    rng.randint(-24,24)) for j in range(7))
        exhaustive(pts,rng,i%3)
    print('180 synthetic problems, 23040 subsets, 360 exact optima checked')
