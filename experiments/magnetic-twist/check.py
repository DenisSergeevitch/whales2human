"""A second match builder and quaternion check of T-3799. No score.py imports."""
from bisect import bisect_left, bisect_right
from collections import defaultdict
import csv
from decimal import Decimal
from hashlib import sha256
from math import atan2, ceil, degrees, floor, hypot, log1p, pi
from pathlib import Path
import sys

import numpy as np
from scipy.spatial.transform import Rotation

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"tools"))
import s06

GROUPS = "061 078/085/090 091/097/119 100/114/133/134 103 106".split()
GROUP = {d:g[:3] for g in GROUPS for d in g.split("/")}


def index_files(directory):
    supplied = {}
    meta = ROOT/"experiments"
    for line in (meta/"heard-call.sha256").read_text().splitlines():
        value,name = line.split()
        f = directory/name if name.endswith(".mat") else directory/"s.csv"
        with f.open("rb") as stream:
            assert sha256(stream.read()).hexdigest()==value
        if f.suffix==".mat":
            supplied[f.name[:9]]=f
    with (meta/"behaviour-labels"/"deployments.csv").open() as stream:
        edges = {a["tag"]:(int(a["on_whale_s"]),int(a["off_whale_s"]))
                 for a in csv.DictReader(stream)}
    with (directory/"s.csv").open() as stream:
        rows = defaultdict(list)
        for i,x in enumerate(csv.DictReader(stream),2):
            rows[x["Tag"][-4:]].append((Decimal(x["TsTo"]),i,x["Focal"],int(x["nClicks"])))
    for tag,path in supplied.items():
        if tag!="sw16_115b":
            yield tag,path,edges[tag],sorted(rows[tag[-4:]])


def normalize(x):
    return x / np.linalg.norm(x,axis=-1,keepdims=True)


def match(tag,path,attached,events):
    d = s06.loadmat(path,repair=("faults","end","compass","posture"),blame="acc")
    hz = Decimal(str(d["fs"].item()))
    x,y,z = d["A"].astype(float),d["M"].astype(float),d["p"].flatten().astype(float)
    size = min(map(len,[x,y,z]))
    x,y,z = x[:size],y[:size],z[:size]
    min_i = ceil((attached[0]+30)*hz)
    max_i = min(size-1,floor((attached[1]-30)*hz))
    good = np.isfinite(np.column_stack([x,y,z])).all(axis=1)
    norms = lambda a: np.sqrt((a**2).sum(axis=1))
    xm,ym = norms(x),norms(y)
    good &= (xm>1.e-10) & (ym>1.e-10) & (norms(np.cross(x,y))>1.e-10*ym)
    good[:min_i] = False
    good[max_i+1:] = False
    h = np.median((normalize(x[good])*normalize(y[good])).sum(axis=1))
    rho = np.sqrt(1-h*h)
    if rho<.1:
        return
    quality = np.r_[0,np.cumsum(~good)]
    blackout = [(Decimal(str(a))-1,Decimal(str(b))+1) for a,b in s06.FAULTS.get(tag,[])]
    jumps = s06.jumps(tag)
    if tag=="sw15_091a":
        jumps.append(6432)
    if tag=="sw15_078c":
        jumps.append(16346)
    blackout.extend((Decimal(str(a)),Decimal(str(a))) for a in jumps)
    src = [s for s,_,f,_ in events if f=="0.0"]
    own = [s for s,_,f,_ in events if f=="1.0"]
    used = []

    def frame(k):
        m = normalize(y[k])
        u = normalize(np.cross(y[k],x[k]))
        return Rotation.from_matrix(np.stack((np.cross(u,m),u,m),axis=-1))

    def relative(k,l):
        return frame(k).inv()*frame(l)

    def info(t):
        first,start,k,last = [floor((t+s)*hz) for s in (-4,-2,0,5)]
        if first<0 or last>=size or quality[first]!=quality[last+1]:
            return
        if any(first<=b*hz and last>=a*hz for a,b in blackout):
            return
        if any(first<=b and last>=a for a,b in used):
            return
        code = -1 if z[k]-z[first]<-1.2 else int(z[k]-z[first]>1.2)
        recent = bisect_left(own,t)!=bisect_left(own,t-4)
        prev = log1p(degrees(relative(start,k).magnitude())/2)
        return (code,recent),z[k],prev,(first,last),k

    def motion(k):
        turn = relative(k+int(2*hz),k+int(4*hz))
        u,v,w,r = turn.as_quat()
        # The scalar quaternion component after a twist has max size hypot(r,w).
        return hypot(r,w),2*atan2(abs(w),abs(r))

    for t,i,role,n in events:
        if role!="0.0" or n<3 or not (a:=info(t)):
            continue
        for s in sorted((k for k in range(-60,61,2) if abs(k)>=10),key=abs):
            if bisect_right(src,t+s+2)>bisect_left(src,t+s-2) or not (b:=info(t+s)):
                continue
            if a[0]!=b[0] or abs(a[1]-b[1])>max(5,.25*a[1]) or abs(a[2]-b[2])>.5:
                continue
            used.extend([a[3],b[3]])
            yield tag[5:8],i,s,rho,motion(a[4]),motion(b[4])
            break


def report(rows):
    # Quaternion angle = 2 acos(amp cos(phi/2)), phi folded into [0,pi].
    d,l,s,r,u,v = zip(*rows)
    d,l,s,r,u,v = map(np.asarray,(d,l,s,r,u,v))
    def curve(q,e):
        return 2*np.arccos(np.clip(q[:,0]*np.cos(np.clip(q[:,1]+e,0,pi)/2),-1,1))

    def outcome(diff):
        return (1.-np.sign(np.where(abs(diff)<=1.e-9,0,diff)))/2

    def compare(cost):
        e = 4*np.arcsin(np.minimum(cost/(2*r),1.))
        first = outcome(curve(u,e)-curve(v,-e))
        last = outcome(curve(u,-e)-curve(v,e))
        return np.column_stack(((first==0)&(last==1),first,last))

    def aggregate(m,exclude=None):
        means = defaultdict(list)
        for day in set(d):
            g = GROUP[day]
            if g!=exclude:
                means[g].append(m[d==day].mean(axis=0))
        return np.mean([np.mean(a,axis=0) for a in means.values()],axis=0)

    z = compare(.01)
    base = compare(0)
    print(len(rows),int(z[:,0].sum()),"nominal", f"{aggregate(base)[1]:.6f}")
    print("sum of cue line numbers",sum(l),"offset sum",sum(s))
    for group in [None]+[g[:3] for g in GROUPS]:
        print(group or "all",*(f"{x:.6f}" for x in aggregate(z,group)))
    lower,upper = 0.,.2
    for _ in range(50):
        t = (lower+upper)/2
        _,x,y = aggregate(compare(t))
        if x<.5<y:
            upper=t
        else:
            lower=t
    print(f"first budget {upper:.9f}")
    print("per day: pairs and reversible")
    for day in sorted(set(d)):
        print(day,sum(d==day),int(z[d==day,0].sum()))


if __name__=="__main__":
    panel=[]
    for args in index_files(Path(sys.argv[1])):
        panel.extend(match(*args))
    report(panel)
