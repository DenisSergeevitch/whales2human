"""Re-read minutes with pyreadr. Check every primary row and refit with QR."""
import csv
import gzip
from bisect import bisect_left as left, bisect_right as right
from collections import defaultdict
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import forecast as f
import numpy as np
import pyreadr
from sources import files


class Audit:
    def __init__(self, rows, g, clock, valid):
        self.lo = min(a for a,b,k in rows)
        self.hi = max(b for a,b,k in rows)
        self.buzz = sorted(a for a,b,k in rows if k=="BUZZ")
        changes = defaultdict(int)
        for a,b,k in rows:
            if k=="RC":
                changes[a] += 1
                changes[b] -= 1
        self.opens, self.ends = [], []
        active = 0
        for t in sorted(changes):
            if not active and changes[t]>0:
                self.opens.append(t)
            active += changes[t]
            if not active and changes[t]<0:
                self.ends.append(t)
        self.ts = [round(stamp.value/1000000) for stamp in g[clock]]
        self.depth = list(g.depth_first)
        self.ok = list(valid & np.isfinite(g.depth_first))

    def covered(self,s):
        a,b = s-300000,s+22000
        if a<self.lo or b>self.hi:
            return False
        i = right(self.ts,a)-1
        while a<b:
            if i<0 or i>=len(self.ts) or not self.ok[i] or not self.ts[i]<=a<self.ts[i]+60000:
                return False
            a = self.ts[i]+60000
            i += 1
        return True

    def ms(self,a,b):
        n = 0
        for j in range(right(self.ends,a),left(self.opens,b)):
            n += min(self.ends[j],b)-max(self.opens[j],a)
        return n

    def cue(self,a,b):
        return left(self.buzz,b)>left(self.buzz,a)

    def past(self,s):
        z = right(self.ts,s)-1
        k = left(self.opens,s)-1
        age = s-self.opens[k] if k>=0 and self.ends[k]>=s else 0
        return [self.ms(s-10000,s)/10000,self.ms(s-60000,s-10000)/50000,
                self.ms(s-300000,s-60000)/240000,self.cue(s-60000,s),
                self.cue(s-300000,s-60000),self.depth[z]/1000,
                (self.depth[z]-self.depth[z-2])/100,min(120000,age)/120000]


def read(folder):
    events,_,path1,path2,_ = files(folder)
    by = defaultdict(list)
    with gzip.open(events,"rt") as file:
        for r in csv.DictReader(file):
            x = float(r["GMTtime"])
            by[r["ind"]].append((round(x*1000),round((x+float(r["duration"]))*1000),r["label"]))
    old = pyreadr.read_r(path1)["mtab"]
    bundle = pyreadr.read_r(path2)
    new = bundle["mtab"]
    new["valid"] = bundle["fitBool_baseline"].values.ravel()
    tags = {}
    for name,_ in f.DIR:
        if name.startswith("sw19_"):
            g = new[new.ind==name].sort_values("datetime")
            tags[name] = Audit(by[name],g,"datetime",g.valid & np.isfinite(g.BUZZ_pres))
        else:
            g = old[old.Tag_ID==name].sort_values("Start_UTC")
            tags[name] = Audit(by[name],g,"Start_UTC",(g.Session=="Baseline") & np.isfinite(g.nBUZZ))
    return tags


def rows(tags):
    out = []
    for d,(a,b) in enumerate(f.DIR):
        A,B = tags[a],tags[b]
        for s in range((max(A.lo,B.lo)+300999)//1000*1000,min(A.hi,B.hi)-21999,1000):
            if not A.covered(s) or not B.covered(s):
                continue
            if B.ms(s-5000,s)!=5000 or A.ms(s-10000,s)<5000:
                continue
            t = s+1000
            hb,ha = B.past(s),A.past(s)
            gap = 0 if A.ms(t-1,t) else t-A.ends[right(A.ends,t)-1]
            out.append([d,s,B.ms(t,t+20000)/1000,1,*hb,B.ms(s,t)/1000,B.ms(t-1,t),
                        B.cue(s,t),*ha,abs(hb[5]-ha[5]),A.ms(s,t)/1000,A.ms(t-1,t),
                        min(10000,gap)/10000,A.cue(s,t),A.cue(s-21000,s-20000),
                        A.cue(s+21000,s+22000)])
    return np.array(out)


def check_fit(data,name):
    d,s,y = data[:,:3].T
    x = data[:,3:]
    fits = []
    for block in range(7):
        test = d//2==block
        parts = []
        for n in (12,24,25):
            z = x[:,:n]
            reg = np.diag([0]+[np.sqrt(10)]*(n-1))
            q,r = np.linalg.qr(np.vstack([z[~test],reg]),mode="reduced")
            beta = np.linalg.solve(r,q.T@np.r_[y[~test],np.zeros(n)])
            loss = (y[test]-np.clip(z[test]@beta,0,20))**2
            parts.extend(np.mean([loss[m & (d[test]==j)].mean() for j in set(d[test][m])])
                         for m in [np.ones(len(loss),bool),x[test,24]==1])
        fits.append(parts)
    expected = f.Folds(data).score(name,quiet=True)[:,[1,8,4,11,5,12]]
    np.testing.assert_allclose(fits,expected,rtol=0,atol=1e-8)
    print(name,len(data),"QR H Hcue C Ccue F Fcue",*(f"{v:.6f}" for v in np.mean(fits,axis=0)))


def main(folder):
    tags,clean = f.load(folder)
    truth = read(folder)
    data = rows(truth)
    np.testing.assert_allclose(data,f.build(tags,clean),rtol=0,atol=1e-12)
    print("verified complete rows",len(data))
    check_fit(data,"main")
    subset = []
    for row in data:
        d,s = map(int,row[:2])
        A = truth[f.DIR[d][0]]
        stop = A.ends[right(A.ends,s+1000)-1]
        subset.append(s<=stop<s+1000 and not A.ms(s+999,s+1000))
    assert np.array_equal(subset,(data[:,25]==0)&(data[:,26]<=.1))
    check_fit(data[subset],"same")
    # At every one-second bin verify the holes and all exposure before re-selection.
    for length in (2,5):
        for d,(a,b) in enumerate(f.DIR):
            B = tags[b]
            starts = data[(data[:,0]==d)&(data[:,27]>0),1].astype(int)+1000
            alt = f.erase(B.rc,starts,length)
            grid = np.arange(B.lo//1000*1000,B.hi,1000)
            target = B.rc.seconds(grid,grid+1000)
            for x in starts:
                i = (x-grid[0])//1000
                target[i:i+length] = 0
            assert np.array_equal(target,alt.seconds(grid,grid+1000))
        print("verified all erased one-second bins",length)


if __name__=="__main__":
    main(sys.argv[1])
