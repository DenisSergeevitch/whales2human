"""Independent integer disk recount. Report first/second family counts, in that order."""
from math import hypot, sqrt, dist
from bisect import bisect_left
from pathlib import Path
from hashlib import sha256

src = Path(__file__).resolve().parents[1] / 'fram-path/result.txt'
assert sha256(src.read_bytes()).hexdigest() == '4797b87d15ae5d28d5f9ce2f26903a72c7c1876f6450a4179a428104502852c5'
images = {-808,3392,-3392,5008}
windows = {}
for line in src.read_text().splitlines():
    f = line.split()
    if line.startswith('W'):
        group = windows[f[0], f[1]] = []
    elif line.startswith('  images'):
        group.append(((int(f[1]),int(f[2])),(float(f[4]),float(f[5]))))

def excess(img, point):
    r,z = point
    return hypot(r,z-img)-hypot(r,z-808)

def invert(pair,target):
    a,b = pair
    u,v = target
    x,y = a-808,b-808
    p,q = (a*a-808**2-u*u)/2,(b*b-808**2-v*v)/2
    det = u*y-v*x
    if not det or min(target)<=0:
        return
    d,z = (p*y-q*x)/det,(u*q-v*p)/det
    rr = d*d-(z-808)**2
    if d>0 and 50**2<=rr<=20000**2 and 20<=z<=2050:
        point = sqrt(rr),z
        assert dist(target,[excess(k,point) for k in pair]) < 1e-5
        return point

def blocked(pool,value,limit):
    k = bisect_left(pool,value)
    gap = min(abs(t-value) for t in pool[max(0,k-1):k+1])
    assert gap != limit
    return gap < limit

def count(group):
    pair,point = group[0]
    anchors = [round(excess(k,point)/1.475)*1.475 for k in pair]
    options = [{},{}]
    for pair,point in group:
        assert dist(anchors,[excess(k,point) for k in pair]) < 1e-5
        side = int(set(pair)!={-808,3392})
        for img in images.difference(pair):
            options[side][pair,img] = excess(img,point)
    keep = []
    for side in range(2):
        pool = sorted([0,*anchors,*options[1-side].values()])
        keep.append({key for key,v in options[side].items() if v <= 4200 and not blocked(pool,v,30.0000059)})
    counts = [*map(len,keep)]
    for radius in (7.5,15):
        values = [{key:[] for key in opt} for opt in options]
        for pair,_ in group:
            side = int(set(pair)!={-808,3392})
            for i in range(-14,15):
                for j in range(-14,15):
                    if i*i+j*j>=radius**2:
                        continue
                    pt = invert(pair,(anchors[0]+i,anchors[1]+j))
                    if pt is None:
                        assert (i,j)!=(0,0)
                        continue
                    assert dist(anchors,[excess(k,pt) for k in pair])<15
                    for img in images.difference(pair):
                        assert 0 < excess(img,pt) <= 4200
                        values[side][pair,img].append(excess(img,pt))
        for side in range(2):
            pool = sorted([0,*anchors]+[v for seq in values[1-side].values() for v in seq])
            counts.append(sum(all(not blocked(pool,v,30) for v in values[side][key]) for key in keep[side]))
    return counts

print('wave row fixed_A B 7.5_A B 15_A B')
for wave in ['W1','W2']:
    rows = []
    for (w,name),group in windows.items():
        if w==wave and {set(pair)=={-808,3392} for pair,_ in group}=={True,False}:
            rows.append(count(group))
            print(w,name,*rows[-1])
    print(wave,'options',*map(sum,zip(*rows)))
    print(wave,'windows',*[sum(bool(n) for n in col) for col in zip(*rows)])
    print(wave,'both',*[sum(bool(r[i] and r[i+1]) for r in rows) for i in (0,2,4)])
