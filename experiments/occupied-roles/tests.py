"""Synthetic convex mixtures, support changes and independent product LPs."""
from math import expm1, hypot
from pathlib import Path
from random import Random
import runpy


geo=runpy.run_path(str(Path(__file__).with_name('geometry.py')))
lp=runpy.run_path(str(Path(__file__).with_name('second.py')))
rng=Random(3493)


def within(poly,t):
    if len(poly)==1:
        assert hypot(t[0]-poly[0][0],t[1]-poly[0][1])<1e-9
    else:
        assert min(geo['turn'](p,q,t) for p,q in zip(poly,poly[1:]+poly[:1]))>=-1e-9
        for j in (0,1):
            assert min(v[j] for v in poly)-1e-9<=t[j]<=max(v[j] for v in poly)+1e-9


def draw(a,b,k):
    x,y=-expm1(-k*a),-expm1(-k*b)
    z=rng.uniform(max(x,y),min(1,x+y))
    return x/z,y/z


def mix(u,v):
    s=rng.random()
    return tuple(s*x+(1-s)*y for x,y in zip(u,v))


def main():
    pairs=[(0,1),(1,0),(1,1),(1e-8,1),(1,1e-8),(7,2),(2,7)]
    pairs+=[(10**rng.uniform(-4,3),10**rng.uniform(-4,3)) for i in range(249)]
    # Disjoint-positive pieces can jointly saturate both sides.
    assert geo['varying']([(1,0),(0,1)])==[(0,1),(1,0),(1,1)]
    assert geo['varying']([(1,0),(0,0)])==[(1.,0.)]
    stored=[]
    for a,b in pairs:
        region=geo['region'](a,b)
        swapped=geo['region'](b,a)
        for p in region:
            within(swapped,p[::-1])
        for p in lp['patch'](a,b,'shared'):
            within(region,p)
        for _ in range(40):
            p=draw(a,b,10**rng.uniform(-6,5))
            q=draw(a,b,10**rng.uniform(-6,5))
            for x in (p,q,mix(p,q)):
                within(region,x)
        stored.append(region)
    for _ in range(256):
        rate=[rng.choice(pairs) for _ in range(rng.randint(2,8))]
        u=geo['varying'](rate)
        for _ in range(12):
            a,b=mix(*rng.sample(rate,2))
            for q in geo['region'](a,b):
                within(u,q)
    for _ in range(120):
        count=rng.randint(1,11)
        polys=rng.choices(stored,k=count)
        target=[rng.uniform(0,count) for j in range(2)]
        high=[rng.uniform(x,count) for x in target]
        for box in (target,high):
            d=geo['separation'](polys,target,box)[0]
            other=lp['distance'](polys,target,box)
            assert abs(d-other)<1e-6
    print('Opposite zero rates and one-sided support checked')
    print('256 rate pairs, 30720 conditional points and mixtures, both axes')
    print('256 varying-rate sets, 3072 intermediate polygons')
    print('120 products with point and box targets, 240 LP agreements')


if __name__=='__main__':
    main()
