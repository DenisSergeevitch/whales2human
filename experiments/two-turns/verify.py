"""Substitute candidate coordinates and times. No search or third-party packages."""
import json
from math import dist, cos, sin, radians
import sys
from pathlib import Path
from itertools import combinations, product
sys.path.insert(0,str(Path(__file__).resolve().parent))
from kinematics import DATA, SIGNS, bounds, clock_range

ROOT = Path(__file__).resolve().parent
BASE = [(0.,0.,0.),(281.,0.,0.)]
ORDER = [(n,j) for n in ("1","3") for j in (0,1)]


def dot(x,y):
    return sum(a*b for a,b in zip(x,y,strict=True))


def minus(x,y):
    return tuple(a-b for a,b in zip(x,y,strict=True))


def nearest(p,q,b):
    # Parameter of the nearest point on the segment. The farthest
    # point is always an endpoint. Height is affine along the segment.
    d = minus(q,p)
    z = max(0.,min(1.,dot(minus(b,p),d)/dot(d,d))) if dot(d,d) else 0.
    return dist(b,[x+z*y for x,y in zip(p,d)])


def devices(i,yaw):
    assert abs(yaw)<=10
    inst = DATA["instruments"][i]
    a,b = [q/1000 for q in inst["mm"]]
    s,c = sin(radians(yaw)),cos(radians(yaw))
    def point(x,y):
        r,t,u = [dot(row,(x,y,0.)) for row in inst["matrix"]]
        return (281*i+c*r-s*t,s*r+c*t,u)
    return point(a,0.),BASE[i],point(0.,b)


def inspect(group,world,limit,*,spacing=.25,margin=50.,drift=1000):
    p = world["points"]
    t = world["times"]
    C = group["clock"]
    assert len(t)==len(p)==4 and all(40<=v[2]<=828 for v in p)
    lo,hi = clock_range()
    assert lo<=C<=hi and not lo<=C+drift<=hi and not lo<=C-drift<=hi
    gaps = [t[1]-t[0], t[3]-t[2]]
    sign = world["pattern"]
    for w,u in zip(sign,gaps,strict=True):
        assert (u if w=="+" else -u)>=margin
    speeds,near = [],[]
    for i,j in ((0,3),(1,2)):
        assert t[j]>t[i]
        speeds.append(dist(p[i],p[j])*1000/(t[j]-t[i]))
        near.extend(nearest(p[i],p[j],base) for base in BASE)
    far = max(dist(v,b) for v,b in product(p,BASE))
    assert min(near)>=100 and far<=2500 and max(speeds)<=limit
    plane,sphere,marks = [],[],[]
    for i,base in enumerate(BASE):
        dev = devices(i,group["yaw"][i])
        for k,(n,j) in enumerate(ORDER):
            obs = DATA[n][i][j]
            r = dist(base,p[k])
            expected = t[k]+r/1.5+i*C
            for tick in obs["mark"]:
                stamp = (tick-DATA["1"][0][0]["mark"][0])/16+i*DATA["epoch"]*1000
                marks.append(abs(expected-stamp))
            for triple in obs["peaks"]:
                for (s,u),lag in zip(combinations(dev,2),triple,strict=True):
                    theory = dot(minus(u,s),minus(p[k],base))/r
                    exact = dist(s,p[k])-dist(u,p[k])
                    plane.append(abs(theory*16/1.5-lag/16))
                    sphere.append(abs(exact*16/1.5-lag/16))
    assert len(marks)==16 and len(plane)==len(sphere)==72
    assert max(marks)<2 and max(plane+sphere)<spacing
    return (*gaps,*speeds,max(plane),max(sphere),max(marks),min(near),far)


def fmt(values):
    return " ".join(f"{v:.6f}" for v in values)


def test():
    assert abs(nearest((-2,0,0),(3,0,0),(0,1,0))-1)<1e-10
    assert nearest((0,0,0),(0,0,0),(1,0,0))==1
    assert nearest((1,0,0),(3,0,0),(0,0,0))==1
    assert nearest((1,0,0),(3,0,0),(4,0,0))==1


if __name__ == "__main__":
    test()
    groups = json.loads((ROOT/"worlds.json").read_text())
    print("sign g1_ms g3_ms vX vY plane_samples sphere_samples mark_ms min_m max_m")
    for limit in (4,2,6,10):
        group = groups[str(limit)]
        print("limit",limit,"yaw384 yaw705 C_ms",fmt([*group["yaw"],group["clock"]]))
        signs = [w["pattern"] for w in group["worlds"]]
        assert signs == [s for s,ok in zip(SIGNS,bounds(limit)[2]) if ok]
        for world in group["worlds"]:
            print(world["pattern"],fmt(inspect(group,world,limit)))
