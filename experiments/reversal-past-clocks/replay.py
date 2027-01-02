"""T-3329. Reproduce the past-clock sensitivity check without network access."""
from argparse import ArgumentParser
from bisect import bisect_left, bisect_right
from collections import Counter
import csv
from decimal import Decimal
from fractions import Fraction as F
from functools import lru_cache
import hashlib
import io
from itertools import pairwise
from math import ceil, floor, gcd, isfinite, lcm
from pathlib import Path
import struct
import sys

N = 10**9  # click ticks per second
Q = 10**16  # coda ticks per second
MS = Q // 1000
TAGS = "119a 119b 078a 078c 090a 090b 091a 091b".split()
DAYS = [b[:3] for b in TAGS[::2]]
ENDS = [33440, 31580, 35570, 36143, 36851, 32480, 31520, 29540]
STOP = dict(zip(TAGS, ENDS))
STOP["078c"] = 16346
FAULTS = {0: [(0,120)], 1: [(0,120),(102120,102130),(281980,281980)],
          2: [(0,120),(399910,399910)], 5: [(0,100)], 7: [(0,110)]}  # centiseconds
MODES = ((100,20), (500,20), (100,0), (500,0))


# Only the eight hash-pinned MATLAB v5 files with uncompressed p and fs.
MAT = {
    "119a": (52965760, "1b7cfcc18195c63bcd6e800f76269859ed84606be88e7f3a7a2a66c3b5648f48"),
    "119b": (52236160, "782295a97a144402a26f8b107704b21247c3b68ade1e96912a7e33f5c5942c4e"),
    "078a": (55828864, "d5ddb1935a153bfd8e9d95d2ba59e22f3a9465989e3c7f15a3b68f5ace7a011c"),
    "078c": (56072576, "88f7fb43f9a8c70a68f669f66cdd297755e5afd86631bfeb2da7005da54e9704"),
    "090a": (50939264, "3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371"),
    "090b": (46236544, "277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8"),
    "091a": (51589888, "f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e"),
    "091b": (45639808, "b7baa5cc481c90b2492d3cb0ade81c56fd33735ef0a8d885e965e5388c059853"),
}

def require(ok, label):
    if not ok:
        raise ValueError(label)


def pressure(tag,root):
    size,digest = MAT[tag]
    year = "14" if tag.startswith("119") else "15"
    raw = (root/f"sw{year}_{tag}prh10.mat").read_bytes()
    require(len(raw)==size and hashlib.sha256(raw).hexdigest()==digest, "MAT version "+tag)
    require(sys.byteorder=="little" and raw[:19]==b"MATLAB 5.0 MAT-file" and
            raw[124:128]==b"\x00\x01IM", "MAT v5")
    at, fields = 128, {}
    while at<size:
        kind,length = struct.unpack_from("<II",raw,at)
        start = at+8
        require(kind==14 and length>=40 and start+length<=size, "MAT matrix")
        small = raw[start+32:start+40]
        if small in (b"\x01\x00\x01\x00p\x00\x00\x00", b"\x01\x00\x02\x00fs\x00\x00"):
            key = small[4:6].rstrip(b"\0")
            require(key not in fields,"duplicate")
            header = struct.unpack_from("<8I",raw,start)
            require(header[:6]==(6,8,6,0,5,8) and header[7]==1,"matrix type")
            n = header[6]
            if key==b"p":
                require(n>=295400 and length==48+8*n and
                        struct.unpack_from("<II",raw,start+40)==(9,n*8),"p shape")
                fields[key] = memoryview(raw)[start+48:start+length].cast("d")
            else:
                require(n==1 and length==48 and
                        struct.unpack_from("<HHB",raw,start+40)==(2,1,10),"fs 10 Hz")
                fields[key] = 10
        at = start+(length+7)//8*8
    require(at==size and set(fields)=={b"p",b"fs"},"missing p or fs")
    return memoryview(bytes(fields[b"p"])).cast("d")


def clicks(path):
    lookup = {f'"sw{14 if i < 2 else 15}_{b}"'.encode(): i for i,b in enumerate(TAGS)}
    selected = hashlib.sha256()
    whole = hashlib.sha256()
    series = [set() for _ in TAGS]
    with path.open("rb") as stream:
        for line in stream:
            whole.update(line)
            fields = line.split()
            if len(fields) == 4 and fields[2] in lookup:
                selected.update(line)
                series[lookup[fields[2]]].add(round(Decimal(fields[1].decode())*N))
    subset = "67c53d850e775ef1b0c1bff77d2eb1320693550059e60744b0c4e3e79a385526"
    full = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
    require(whole.hexdigest() in (full,subset) and selected.hexdigest()==subset, "click file")
    return [sorted(x) for x in series]


def ticks(s):
    v = F(s)*Q
    if v.denominator != 1:
        raise ValueError("Unrepresentable input")
    return int(v)


def codas(raw, omit):
    groups = {b:[] for b in TAGS}
    starts, excluded = {}, Counter()
    for number, r in enumerate(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))), 2):
        if number in omit:
            continue
        if not r["Tag"].startswith("sw") or r["Tag"][2:] not in groups:
            continue
        tag = r["Tag"][2:]
        h,m,s = map(int,r["TagOnTime"].split(":"))
        origin = h*3600+m*60+s
        assert starts.setdefault(tag,origin) == origin
        n = int(r["nClicks"])
        if not 3 <= n <= 41:
            excluded["size"] += 1
            continue
        gaps = tuple(ticks(r[f"ICI{k}"]) for k in range(1,n))
        if min(gaps)<=0:
            excluded["interval"] += 1
            continue
        start = ticks(r["TsTo"])
        end = start+sum(gaps)
        if end >= STOP[tag]*Q:
            excluded["limit"] += 1
            continue
        if tag=="091a" and end>=6432*Q:
            if start<6432*Q:
                excluded["gap"] += 1
                continue
            start += 11230*MS
            end += 11230*MS
        groups[tag].append((end,number,start,gaps))
    centers = [(starts[b]-starts[a])%3600 for a,b in zip(TAGS[::2],TAGS[1::2])]
    print("eligible codas", [len(groups[t]) for t in TAGS], "excluded",dict(excluded))
    return centers,{b:sorted(v) for b,v in groups.items()}


def links(left,right,center):
    # The inputs are complete past prefixes. Never use full-day degrees.
    degree = Counter()
    edges = []
    for _,i,x,u in left:
        for _,j,y,v in right:
            if len(u)!=len(v) or abs(x-y-center)>2500*MS:
                continue
            if all(abs(a-b)<2*MS for a,b in zip(u,v)):
                degree[i] += 1
                degree[j] += 1
                edges.append((i,j,x,y))
    return [(x,y) for i,j,x,y in edges if degree[i]==degree[j]==1]


def primitive(x,y,w):
    if w<0:
        x,y,w = -x,-y,-w
    assert w>0
    k = gcd(x,y,w)
    return x//k,y//k,w//k


def clip(poly,a,b,c):
    """Closed half-plane aX+bY <= cW. Allow points and segments."""
    if not poly:
        return ()
    out = []
    u = poly[-1]
    left = a*u[0]+b*u[1]-c*u[2]
    for v in poly:
        right = a*v[0]+b*v[1]-c*v[2]
        if (left<0<right) or (right<0<left):
            out.append(primitive(*(left*y-right*x for x,y in zip(u,v))))
        if right<=0:
            out.append(v)
        u,left = v,right
    return tuple(dict.fromkeys(out))


@lru_cache(maxsize=2048)
def feasible(edges,D,a,R):
    # X/W = Q*(c-D), Y/W = r. The box degenerates to a segment at R=0.
    box = tuple(dict.fromkeys(primitive(x*2*Q*10**6,y*R,10**6)
                for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))))
    eps = (a+2)*(Q//1000)
    poly = box
    for p,q in edges:
        m = p-q-D*Q
        poly = clip(clip(poly,1,q,m+eps),-1,-q,eps-m)
        if not poly:
            break
    if not R:
        low = max([-2*Q]+[p-q-D*Q-eps for p,q in edges])
        high = min([2*Q]+[p-q-D*Q+eps for p,q in edges])
        assert set(poly)==({(low,0,1),(high,0,1)} if low<=high else set())
    for x,y,w in poly:
        assert abs(x)<=2*Q*w and abs(y)*10**6<=R*w
        assert all(abs((p-q-D*Q)*w-x-q*y)<=eps*w for p,q in edges)
    return poly


def project(poly,D,t,side):
    if not poly:
        return None
    if side==1:
        vals = [F(x+Q*t*y,Q*w) for x,y,w in poly]
    else:
        vals = [F(x+Q*(t-D)*y,Q*(w+y)) for x,y,w in poly]
    lo,hi = max(F(-2),min(vals)),min(F(2),max(vals))
    return (lo,hi) if lo<=hi else None


def windows(groups, centers, times):
    """Match only codas observable on both instruments by the past cutoff."""
    for i, D in enumerate(centers):
        a,b = TAGS[2*i:2*i+2]
        streams = groups[a],groups[b]
        ends = [[c[0] for c in seq] for seq in streams]
        ever = set()
        for side in (0,1):
            idx = 2*i+side
            prev = None
            for t in range(30,times[idx][-1]//N+1,30):
                cuts = (t-150,t-150-D-2) if side==0 else (t-150+D-2,t-150)
                size = tuple(bisect_right(e,v*Q) for e,v in zip(ends,cuts))
                if size != prev:
                    prev = size
                    past = [s[:j] for s,j in zip(streams,size)]
                    edges = tuple(links(*past,D*Q))
                if len(edges) >= 5:
                    ever.update(edges)
                    yield idx,t,D,edges
        # Diagnostic after both orientations. No feedback into the forecast.
        lags = [p-q-D*Q for p,q in ever]
        width = min(2*Q,min(lags)+102*MS)-max(-2*Q,max(lags)-102*MS)
        print("union",DAYS[i],len(ever),"constant offset width ms",width/MS)


def sensor(i, t, unit, recipient):
    lo, hi = t-120*unit, t+(30*unit if recipient else 0)
    if i == 6 and hi >= 6432*unit:
        if lo < 644323*(unit//100):
            return None
        shift = 1123*(unit//100)
        t,lo,hi = t-shift,lo-shift,hi-shift
    if lo < 0 or hi >= STOP[TAGS[i]]*unit:
        return None
    if recipient and any(lo <= (b+100)*(unit//100) and hi >= (a-100)*(unit//100)
                         for a,b in FAULTS.get(i,())):
        return None
    return t


def train(series, end, unit):
    pos = bisect_right(series,end)
    if pos < 11 or end-series[pos-1] > 2*unit:
        return None
    marks = series[pos-11:pos]
    gaps = [b-a for a,b in pairwise(marks)]
    if not all(unit <= 10*g <= 20*unit for g in gaps):
        return None
    return marks, 10*sorted(gaps[5:])[2] <= 9*sorted(gaps[:5])[2]


def history(i,t,ts,p):
    z = sensor(i,t*N,N,True)
    own = train(ts,t*N,N)
    if z is None or own is None:
        return None
    k = z//(N//10)
    x,y,f,r,end = [p[k+j] for j in (-600,-300,-50,0,300)]
    if not all(map(isfinite,(x,y,f,r,end))) or min(x,y,r)<100:
        return None
    direction = 1 if y>x else -1
    if min(direction*(y-x),direction*(r-y))<3:
        return None
    risk = 25 if own[1] or 2*abs(r-y)<=abs(y-x) else 10
    outcome = int(direction*(end-r)<=-3)
    return z, [u-t*N for u in own[0]], direction, risk, outcome


def evaluate(i,t,D,span,hist,marks,p):
    """Check all offsets in one interval. Scale once to keep midpoints exact."""
    lo,hi = span
    unit = 2*lcm(N,lo.denominator,hi.denominator)
    factor,step = unit//N,unit//10
    sign = 1 if i%2 else -1
    z,own,direction,risk,outcome = hist
    z *= factor
    own = [x*factor for x in own]
    k = z//step
    # Stronger than checking each j separately. All these short windows are
    # finite for B histories reaching this point in the pinned recording.
    assert all(map(isfinite,p[k-82:k+7]))
    base = (t+sign*D)*unit
    left,right = sorted(base+sign*int(x*unit) for x in (lo,hi))
    grid = [base+sign*h*step for h in range(ceil(10*lo),floor(10*hi)+1)]
    # Only the last 11 before the earliest old window and later marks matter.
    first = max(0,bisect_left(marks,left//factor-120*N)-11)
    series = [x*factor for x in marks[first:bisect_right(marks,right//factor)]]

    def at(w):
        if sensor(i^1,w,unit,False) is None:
            return None
        now = train(series,w,unit)
        old = train(series,w-120*unit,unit)
        if not now or not old:
            return None
        lags = sorted(a-w-b for a in now[0] for b in own if abs(a-w-b)<=3*unit)
        if any(250*(b-a)<=unit for a,b in zip(lags,lags[3:])):
            return None
        j = (z+now[0][-1]-w-1)//step
        assert k-21<=j<=k
        allow = direction*(p[j]-p[j-10])>=0
        # Gain in units of 1/10000. Use the same offset for both cues.
        term = (30*(100*outcome-risk)-225)*allow
        return int(now[1] and allow), term*now[1], term*(now[1]-old[1])

    def summary(values):
        if not values or None in values:
            return None
        add,g,diff = zip(*values)
        return outcome,min(add),1-max(add),min(g),max(g),min(diff),max(diff)

    sampled = summary([at(w) for w in grid])
    if grid and sampled is None:
        return None,None
    cuts = {left,right,120*unit,STOP[TAGS[i^1]]*unit}
    if i^1 == 6:
        cuts.update((6432*unit,656323*(unit//100),(ENDS[6]*100+1123)*(unit//100)))
    for age in (0,120*unit):
        start = bisect_left(series,left-age-2*unit)
        stop = bisect_right(series,right-age)
        for j in range(start,stop):
            m = series[j]
            cuts.update((m+age,m+age+2*unit))
            if age or j<10:
                continue
            # The differences all translate together. The veto changes only
            # when a train changes or a lag enters or exits [-3,3].
            for a in series[j-10:j+1]:
                for b in own:
                    cuts.update((a-b-3*unit,a-b+3*unit))
            cuts.update(z+m-r*step for r in range(k-22,k+2))
    knots = sorted(x for x in cuts if left<=x<=right)
    assert all(x%2==0 for x in knots)
    tests = knots+[(a+b)//2 for a,b in pairwise(knots)]
    full = summary({at(x) for x in tests})
    if full and sampled:
        assert all(full[j]<=sampled[j]<=sampled[j+1]<=full[j+1] for j in (3,5))
    return sampled,full


def show(label,rows):
    daily = []
    support = True
    for day in DAYS:
        seq = [row for (b,t),row in rows.items() if b[:3]==day]
        n = len(seq)
        if not n:
            raise ValueError("empty date")
        y,on,off,*sums = map(sum,zip(*seq))
        support &= 0<y<n and min(on,off)>=5
        print(label,day,"n/y/always/never",n,y,on,off)
        daily.append([F(x,10000*n) for x in sums])
    avg = [sum(col)/4 for col in zip(*daily)]
    print(label,len(rows),sum(r[0] for r in rows.values()),"support",support)
    print("G and G-H",*(f"{float(x):.12f}" for x in avg))
    for j in (0,1):
        print("omit G",j,*(f"{float((4*avg[j]-r[j])/3):.12f}" for r in daily))


def main(args):
    raw = args.codas.read_bytes()
    require(hashlib.sha256(raw).hexdigest()==
            "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856","codas")
    omit = set()
    if args.drop:
        with args.drop.open(encoding="utf-8-sig",newline="") as f:
            lines = [r["line"] for r in csv.DictReader(f)]
        require(hashlib.sha256((" ".join(lines)+"\n").encode()).hexdigest()==
                "030cdeda91a98c9f1c8757d895e07f321ea0028c7b27f7e9ea72249748ad4ffd","row list")
        omit = set(map(int,lines))
    centers,groups = codas(raw,omit)
    require(centers==[1870,2466,1450,2010],"setup")
    times = clicks(args.clicks)
    roots = args.pressure
    require(len(roots) in (1,3),"one folder or three for 119, 078+090 and 091")
    depth = [pressure(b, roots[0 if len(roots)==1 or i<2 else 1 if i<6 else 2])
             for i,b in enumerate(TAGS)]
    print("ticks",sum(ts[-1]//(30*N) for ts in times))
    panels = {m: ({},{}) for m in MODES}
    count = {m: Counter() for m in MODES}
    digest = hashlib.sha256()
    for i,t,D,edges in windows(groups,centers,times):
        hist = history(i,t,times[i],depth[i])
        for (a,r),tables in panels.items():
            n = count[a,r]
            n["eligible history"] += 1
            span = project(feasible(edges,D,a,r),D,t,i%2)
            if span is None:
                raise ValueError("empty continuous intersection")
            digest.update(f"{i} {t} {a} {r} {span[0]} {span[1]}\n".encode())
            miss = ceil(span[0]*10)>floor(span[1]*10)
            n["missed by grid"] += miss
            if hist is None:
                continue
            scores = evaluate(i,t,D,span,hist,times[i^1],depth[i])
            n["off-grid forecasts"] += int(miss and scores[1] is not None)
            for table,score in zip(tables,scores):
                if score is not None:
                    table[TAGS[i],t] = score
    print("interval digest",digest.hexdigest())
    common = set.intersection(*(set(tab[1]) for tab in panels.values()))
    for mode,(grid,full) in panels.items():
        print("arrival ms, ppm",mode,dict(count[mode]))
        show("grid",grid)
        show("continuous",full)
        show("same forecasts",{k:full[k] for k in common})


if __name__ == "__main__":
    require(__debug__ and sys.version_info[:2]==(3,12),"use unoptimized Python 3.12")
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("clicks",type=Path)
    parser.add_argument("codas",type=Path)
    parser.add_argument("pressure",type=Path,nargs="+")
    parser.add_argument("--drop",type=Path,help="path to s19a-rows/rows.csv")
    main(parser.parse_args())
