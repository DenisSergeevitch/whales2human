"""Quick replay of every synchronized witness without fitting any positions."""
from collections import Counter
from decimal import Decimal as D
from math import dist
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clocks import panel, Test
from score import signed


def errors(marks, mm, locations, times, labels):
    result = []
    for i,(a,b) in enumerate(labels):
        assert a != b and a in range(4) and b in range(4)
        for j,k in enumerate((a,b)):
            x,y,h = mm[4*j+i]
            pt = locations[k//2]
            receiver = x,y,(-h if k%2 else h)
            assert pt[2]>0
            sq = sum((u-v)**2 for u,v in zip(pt,receiver))
            residual = D(sq).sqrt()*1000/D("1469.1") + times[k//2] - marks[i][j]
            assert abs(residual) <= 1000
            result.append(abs(residual))
    return max(result)


def order(marks, nominal, motion):
    # Independent one-pulse contradiction. Range units 0.1 micrometre.
    assert max(motion)==0
    w = 2001*10000+1001*14691
    gap = [abs(b-a)*14691 for a,b in marks]
    i = 2
    j = min((0,1),key=lambda k:(gap[k]+2*w)/nominal[k][2])
    mean2 = (sum(marks[i])-sum(marks[j]))*14691
    hi,hj = nominal[i][2],nominal[j][2]
    assert mean2>4*w and (gap[i]-2*w)*hj > (gap[j]+2*w)*hi
    limit = (gap[i]*hj-gap[j]*hi)/(2*(hi+hj))
    return min(mean2/4,limit)/1e7


def verify(folder):
    proofs = (folder/"proofs.tsv").read_text(encoding="utf8").splitlines()[1:]
    days, tracks = Counter(), set()
    totals = Counter()
    maxima = [0,0]
    limits = []
    for line,(p,marks,mm,nominal,motion) in zip(proofs,panel(folder),strict=True):
        prefix,a,b,key,one,two = line.split("\t")
        assert (prefix,int(a),int(b))==(p.group[0],*p.lines)
        totals[key] += 1
        if signed(p,1) or signed(p,-1):
            limits.append(order(marks,nominal,motion))
        if one != "-":
            assert key=="open"
            part = one.split()
            x,y,z,t,u = map(int,part[:5])
            labels = [tuple(map(int,k)) for k in part[5:]]
            assert len(labels)==4 and 1<=abs(u-t)<=2000000
            assert {k//2 for pair in labels for k in pair}=={0,1}
            error = errors(marks,mm,[(x,y,z)]*2,(t,u),labels)
            maxima[0] = max(maxima[0],error)
            totals["fixed"] += 1
        if two != "-":
            x,y,z,t,v,w,h,u = map(int,two.split())
            a,b = (x,y,z),(v,w,h)
            assert sum((j-k)**2 for j,k in zip(a,b))*10000 > (t-u)**2
            error = errors(marks,mm,[a,b],(t,u),[(0,2)]*4)
            maxima[1] = max(maxima[1],error)
            totals["distinct"] += 1
            totals["distinct and veto"] += key!="open"
            if one!="-":
                days[p.group[2]] += 1
                tracks.add((p.group,frozenset(p.tracks)))
    print("one-pulse order checks",len(limits),"minimum strict W limit m",min(limits))
    print("cases",sorted(totals.items()),"both",sorted(days.items()),"track pairs",len(tracks))
    print("maximum residual us, fixed and distinct",*(round(r,4) for r in maxima))


def linear(test,paths):
    """Check the affine veto independently in five variables X, Y, Z, R, Q.

    Same path intervals. Keep horizontal coordinates and Q free. Allow
    an extra 0.1 micrometre outward on each baseline for floating point.
    """
    from scipy.optimize import linprog

    base = min(b for group in paths for _,_,b in group)
    stations,rows = [],[]
    for group in paths:
        for i,low,high in group:
            a,b = (low-base)/1e7,(high-base)/1e7
            x,y,z = point = tuple(x/1e7 for x in test.rays[i])
            n = x*x+y*y+z*z
            rows.extend([(2*x,2*y,2*z,2*a,-1,n-max(0,a)**2),
                         (-2*x,-2*y,-2*z,-2*b,1,b*b-n),
                         (0,0,1,-1,0,z+b), (0,0,-1,-1,0,b-z)])
            for other,c,d in stations:
                length = dist(point,other)
                if max(a-d,c-b)>length+1e-7:
                    return False
                rows.append((0,0,0,-2,0,b+d-length+1e-7))
            stations.append((point,a,b))
    bounds = [(None,None)]*2+[(0,None)]*2+[(None,None)]
    r = linprog([0]*5,[x[:-1] for x in rows],[x[-1] for x in rows],bounds=bounds)
    if r.status not in (0,2):
        raise RuntimeError(r)
    return bool(r.success)


def compare(folder):
    seen = Counter()

    class Alternate(Test):
        def joint(self,paths):
            ok = super().joint(paths)
            if ok or self.exhaust:
                assert linear(self,paths)==ok
                seen[ok] += 1
            return ok

    for p,marks,_,nominal,motion in panel(folder):
        t = Alternate(nominal)
        t.exhaust = Test(nominal).solve(marks,motion)=="geometry"
        assert (t.solve(marks,motion)=="geometry")==t.exhaust
        if signed(p,1) or signed(p,-1):
            t.exhaust = True
            assert t.solve(marks,motion,single=True)=="geometry"
    print("LP comparisons",seen)


if __name__ == "__main__":
    directory = Path(sys.argv[1])
    verify(directory)
    if "--lp" in sys.argv:
        compare(directory)
