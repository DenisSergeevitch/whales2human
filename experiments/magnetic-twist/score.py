"""How much net turning is determined by two vectors? See plan.md."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np

BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE/"tools"))
import s06

EXP = BASE/"experiments"
EPS = 1.e-9
PI = np.pi


def verify(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"unexpected input {path.name}")


def read(folder):
    manifest = EXP/"heard-call.sha256"
    verify(manifest,"04588b69b4dbf1d97138bc87ae0659b9fa3cd0aaf76a6f2285dad32ffb6f58e3")
    attach = EXP/"behaviour-labels"/"deployments.csv"
    verify(attach,"a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee")
    verify(s06.TURNS,"3a80c4d90513ccc16642bdf53dbbd928e5ab0654a81cfce4dc4714d8a4655c82")
    files = {}
    for line in manifest.read_text().splitlines():
        digest,name = line.split()
        file = folder/("s.csv" if name.startswith("S19A") else name)
        verify(file,digest)
        if name.startswith("S06"):
            files[file.name.split("prh")[0]] = file
    with attach.open() as f:
        limits = {r["tag"]:(int(r["on_whale_s"])+30,int(r["off_whale_s"])-30)
                  for r in csv.DictReader(f)}
    calls,names = defaultdict(list), defaultdict(Counter)
    with (folder/"s.csv").open() as f:
        for line,r in enumerate(csv.DictReader(f),2):
            code = r["Tag"][2:]
            calls[code].append((Fraction(r["TsTo"]),line,r["Focal"],int(r["nClicks"])))
            if r["Focal"]=="1.0":
                names[code][r["Name"]]+=1
    groups = {}
    for tag in files:
        short = tag[-4:]
        date = short[:3]
        groups.setdefault(date,{date})
    byname = defaultdict(set)
    for tag in files:
        short = tag[-4:]
        name = names[short].most_common(1)[0][0] if names[short] else short
        byname[name].add(short[:3])
    for days in byname.values():
        connected = set.union(*(groups[d] for d in days))
        for d in connected:
            groups[d]=connected
    for tag,path in files.items():
        if tag.endswith("115b"):
            continue
        day = tag[-4:-1]
        yield tag,path,limits[tag],sorted(calls[tag[-4:]]),day,min(groups[day])


@dataclass
class Block:
    lo: int
    hi: int
    t: Fraction
    depth: float
    way: int
    own: bool
    prior: float
    points: list


def body(p):
    m,n,_ = p
    return np.column_stack([n,np.cross(m,n),m])


def angle(T):
    return np.arccos(np.clip((np.trace(T)-1)/2,-1,1))


def sample(tag,path,limits,calls,stats):
    rec = s06.loadmat(path,repair=s06.KNOWN,blame="acc")
    fs = Fraction(str(rec["fs"].item()))
    p = np.ravel(rec["p"]).astype(float)
    A,M = (rec[k].astype(float) for k in ("A","M"))
    size = min(len(p),len(A),len(M))
    p,A,M = p[:size],A[:size],M[:size]
    mnorm,anorm = (np.linalg.norm(x,axis=1) for x in (M,A))
    m = M/np.maximum(mnorm[:,None],1.e-12)
    along = (m*A).sum(axis=1)
    P = A-m*along[:,None]
    hnorm = np.linalg.norm(P,axis=1)
    ok = np.isfinite(p+anorm+mnorm+hnorm) & (anorm>1.e-10) & (mnorm>1.e-10) & (hnorm>1.e-10)
    t = np.arange(size)/float(fs)
    ok &= (t>=limits[0]) & (t<=limits[1])
    if not ok.any():
        raise ValueError(tag)
    dip = np.median(along[ok]/anorm[ok])
    scale = np.median(anorm[ok])
    radius = np.sqrt(1-dip**2)
    if radius<.1:
        raise ValueError("unusable dip")
    skips = {"sw15_091a":[6432], "sw15_078c":[16346]}
    bad = [(float(j),float(j)) for j in s06.jumps(tag)+skips.get(tag,[])]
    bad.extend((x-1,y+1) for x,y in s06.FAULTS.get(tag,[]))
    reserved = np.zeros(size,bool)
    a = [s for s,_,role,_ in calls if role=="0.0"]
    b = [s for s,_,role,_ in calls if role=="1.0"]

    def stamp(j):
        return m[j], P[j]/hnorm[j], A[j]/scale

    def block(u, count_cue=False):
        lo,v,z,x,y,hi = (int(((u+i)*fs)//1) for i in (-4,-2,0,2,4,5))
        if lo<0 or hi>=size or not ok[lo:hi+1].all():
            if count_cue:
                stats["coverage or values"] += 1
            return
        if any(start<=t[hi] and end>=t[lo] for start,end in bad):
            if count_cue:
                stats["clock, depth or posture"] += 1
            return
        if reserved[lo:hi+1].any():
            if count_cue:
                stats["already reserved"] += 1
            return
        current = p[z]
        way = int(current-p[lo]>1.2)-int(current-p[lo]<-1.2)
        own = bisect_left(b,u-4)!=bisect_left(b,u)
        prior = np.log1p(np.degrees(angle(body(stamp(v)).T@body(stamp(z))))/2)
        return Block(lo,hi,u,current,way,own,prior,[stamp(j) for j in (lo,v,x,y)])

    pairs = []
    for u,line,role,count in calls:
        if role!="0.0":
            continue
        if count<3:
            stats["short"] += 1
            continue
        cue = block(u,True)
        if cue is None:
            continue
        for offset in [sgn*i for i in range(10,61,2) for sgn in (-1,1)]:
            if bisect_left(a,u+offset-2)!=bisect_right(a,u+offset+2):
                continue
            ref = block(u+offset)
            if ref is None or ref.own!=cue.own or ref.way!=cue.way:
                continue
            if abs(ref.depth-cue.depth)>max(5,.25*cue.depth) or abs(ref.prior-cue.prior)>.5:
                continue
            for item in (cue,ref):
                assert not reserved[item.lo:item.hi+1].any()
                reserved[item.lo:item.hi+1]=True
            pairs.append((line,offset,dip,cue.points,ref.points))
            stats["used"]+=1
            break
        else:
            stats["no match"]+=1
    print(tag,len(a),len(pairs),f"dip {np.degrees(np.arcsin(dip)):.3f} scale {scale:.5f}")
    return pairs


def rank(d):
    return np.where(d < -EPS, 1., np.where(d > EPS, 0., .5))


class Test:
    """Each pair has independent endpoints. Axis 1 indexes call and comparison."""
    def __init__(self,data,early=False,fix=False):
        self.line,self.offset,self.day,self.group,h,x = zip(*data)
        self.day,self.group = map(np.array,(self.day,self.group))
        self.h = np.array(h) if not fix else np.full(len(data),-np.sin(np.radians(38)))
        self.rad = np.sqrt(1-self.h**2)
        section = slice(0,2) if early else slice(2,4)
        self.x = np.asarray(x)[:,:,section]
        mat = np.array([body(p) for p in self.x.reshape(-1,3,3)]).reshape(-1,2,2,3,3)
        R = np.swapaxes(mat[:,:,0],2,3) @ mat[:,:,1]
        self.a = R[:,:,2,2]
        self.b = R[:,:,0,0]+R[:,:,1,1]
        self.c = R[:,:,0,1]-R[:,:,1,0]
        self.tau = np.arctan2(self.c,self.b)
        self.base = self.signed(0.)
        self.want = rank(self.base)

    def angles(self,d):
        trace = self.a+self.b*np.cos(d)+self.c*np.sin(d)
        return np.arccos(np.clip((trace-1)/2,-1,1))

    def signed(self,d):
        a,b = self.angles(d).T
        return a-b

    def limits(self,cost):
        span = 4*np.arcsin(np.minimum(1,cost/(2*self.rad[:,None])))
        # Stationary points nearest zero. Clipping gives the corresponding endpoint.
        least = np.clip(self.tau,-span,span)
        most = np.clip(self.tau-np.where(self.tau>=0,PI,-PI),-span,span)
        return np.column_stack([most[:,0],least[:,1]]),np.column_stack([least[:,0],most[:,1]])

    def bounds(self,cost):
        lo,hi = self.limits(cost)
        return rank(self.signed(lo)),rank(self.signed(hi))

    def weights(self,mask):
        w = np.zeros(len(self.day))
        for g in set(self.group[mask]):
            ix = (self.group==g)&mask
            days = set(self.day[ix])
            for day in days:
                hit = (self.day==day)&ix
                w[hit]=1/(len(days)*sum(hit))
        if w.sum()==0:
            raise ValueError("empty subset")
        return w/w.sum()

    def describe(self,label,mask,cost=.01):
        w = self.weights(mask)
        low,high = self.bounds(cost)
        both = (low==0)&(high==1)
        print(label,sum(mask),sum(mask&both),*(f"{w@x:.6f}" for x in (both,low,self.want,high)))
        return (w@both>=.25 and w@low<.5<w@high)

    def witnesses(self,cost):
        low,high = self.bounds(cost)
        both = (low==0)&(high==1)
        x,y = self.limits(cost)
        # Sign +1 seeks a larger turn at the call. Sign -1 seeks a smaller one.
        sign = np.where(self.base<-EPS,1.,-1.)
        dest = np.where(sign[:,None]>0,x,y)
        left,right = np.zeros(len(sign)),np.ones(len(sign))
        for _ in range(60):
            mid = (left+right)/2
            ok = sign*self.signed(dest*mid[:,None])>0
            left,right = np.where(ok,left,mid),np.where(ok,mid,right)
        trial = np.ones(len(sign))
        for _ in range(51):
            trial = (trial+right)/2
            turn = dest*trial[:,None]
            valid = (sign*self.signed(turn)>EPS)&(sign*self.signed(-turn)<-EPS)
            if np.all(valid[both]):
                break
            dest[valid] = turn[valid]
            right[valid] = trial[valid] = 1.
        delta = np.where((valid&both)[:,None],-sign[:,None]*turn,0.)
        smaller,larger = self.signed(delta),self.signed(-delta)
        passed = valid&both
        assert np.all(smaller[passed]<-EPS) and np.all(larger[passed]>EPS)
        print("two-world witnesses",sum(passed),"failures",sum(both&~passed))
        self.check_worlds(delta,cost)
        weights = self.weights(np.ones(len(sign),bool))
        print(f"strict worlds {weights@rank(larger):.6f} {weights@rank(smaller):.6f}")
        for mask,label in ((passed,"ambiguous"), (~both,"stable")):
            if mask.any():
                i = np.flatnonzero(mask)[0]
                out = np.r_[self.angles(0.)[i],self.angles(delta)[i],self.angles(-delta)[i]]
                print(label,"line",self.line[i],"control offset",self.offset[i],
                      "nominal and opposite angles",*(f"{x:.4f}" for x in np.degrees(out)))
                lo,hi = self.limits(cost)
                print("extreme differences deg",*(f"{np.degrees(self.signed(d)[i]):.4f}" for d in (lo,hi)))

    def check_worlds(self,d,cost):
        m,n,a = np.moveaxis(self.x,3,0)
        v0 = self.h[:,None,None,None]*m+self.rad[:,None,None,None]*n
        spin = d[:,:,None,None]*np.array([-.5,.5])[None,None,:,None]
        def version(phi):
            v = self.h[:,None,None,None]*m+self.rad[:,None,None,None]*(
                n*np.cos(phi)+np.cross(m,n)*np.sin(phi))
            assert np.max(np.linalg.norm(v-v0,axis=-1))<=cost+1.e-10
            return np.linalg.norm(a-v,axis=-1),((a-v)*v).sum(axis=-1)
        assert np.max(np.abs(np.subtract(version(spin),version(-spin))))<1.e-10
        print("reference residual g p50,p90,max",
              *(f"{x:.5f}" for x in np.quantile(np.linalg.norm(a-v0,axis=-1),[.5,.9,1])))


def run(folder):
    data,stats,views = [],Counter(),Counter()
    for tag,file,bounds,calls,day,group in read(folder):
        pairs = sample(tag,file,bounds,calls,stats)
        views[day]+=int(bool(pairs))
        data.extend((line,lag,day,group,h,[cue,ref]) for line,lag,h,cue,ref in pairs)
    print(dict(stats))
    print("sum of cue line numbers",sum(r[0] for r in data),"offset sum",sum(r[1] for r in data))
    panel = Test(data)
    print("label n reversible weighted_fraction lower nominal upper")
    allrows = np.ones(len(data),bool)
    passed = panel.describe("all",allrows)
    for date in sorted(set(panel.day)):
        panel.describe(date,panel.day==date)
    for g in sorted(set(panel.group)):
        result = panel.describe("omit_"+g,panel.group!=g)
        passed = passed and result
    groups = Counter(panel.group)
    if len(data)<100 or sum(x>=5 for x in groups.values())<5:
        print("undecided")
    else:
        print("passed" if passed else "failed")
    for cost in (0,.005,.02):
        panel.describe(str(cost),allrows,cost)
    panel.describe("drop_three",~np.isin(panel.day,["061","078","091"]))
    panel.describe("one_view",np.array([views[d]==1 for d in panel.day]))
    Test(data,early=True).describe("before",allrows)
    Test(data,fix=True).describe("fixed_dip",allrows)
    weights = panel.weights(allrows)
    lo,hi = 0.,.2
    for _ in range(50):
        mid = (lo+hi)/2
        a,b = panel.bounds(mid)
        if weights@a<.5<weights@b:
            hi=mid
        else:
            lo=mid
    print("threshold g", f"{hi:.9f}" if hi<.2 else ">0.2")
    panel.witnesses(.01)


if __name__=="__main__":
    run(Path(sys.argv[1]))
