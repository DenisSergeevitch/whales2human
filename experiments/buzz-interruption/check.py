"""Re-read both R sources with pyreadr and check by interval scans and augmented QR."""
import os
for key in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[key] = "1"
from bisect import bisect_left, bisect_right
from collections import defaultdict
import csv
import gzip
from pathlib import Path
import sys
import calendar
import numpy as np
import pandas as pd
import pyreadr

sys.path.insert(0,str(Path(__file__).resolve().parent))
import records
import score
import density


def listed(starts, lo, hi):
    return int(bisect_left(starts,lo)<bisect_left(starts,hi))


def duration(events,lo,hi,all_marks=False):
    # Clip rows before merging, one range at a time.
    seen, end = 0, lo
    for a,b,k in events:
        if a>=hi:
            break
        if b<=end or (k!="RC" and not all_marks):
            continue
        seen += max(0,min(hi,b)-max(a,end))
        end = min(hi,b)
    return seen/1000


class Series:
    def __init__(self,frame,clock,ok,flag,events):
        self.events = sorted(events)
        self.starts = sorted(a for a,b,k in events if k=="BUZZ")
        self.first = self.events[0][0]
        self.last = max(b for a,b,k in events)
        self.ts = [round(stamp.value/1000000) for stamp in frame[clock]]
        self.z = list(frame.depth_first)
        self.bad = set()
        self.disputed = set()
        for i,v in enumerate(frame[flag]):
            a = self.ts[i]
            if not (ok[i] and np.isfinite(v) and np.isfinite(self.z[i])):
                self.bad.add(i)
            if np.isfinite(v) and listed(self.starts,a,a+60000)!=(v>0):
                self.disputed.add(i)
        self.remove = {5:set(),1:set(self.disputed)}
        for i in self.disputed:
            if not self.z[i]>=15:
                continue
            l,r = i,i
            while l and self.z[l-1]>=15:
                l -= 1
            while r+1<len(self.ts) and self.z[r+1]>=15:
                r += 1
            dive = set(range(l,r+1))
            for n in self.remove:
                if len(dive & self.disputed)>=n:
                    self.remove[n].update(dive)

    def supports(self,l,r,mode):
        if l<self.first or r>self.last:
            return False
        i = bisect_right(self.ts,l)-1
        if i<0:
            return False
        bad = self.remove.get(int(mode[-1]),set()) if mode.startswith("drop") else ()
        while l<r:
            if i>=len(self.ts) or not self.ts[i]<=l<self.ts[i]+60000 or i in self.bad or i in bad:
                return False
            l = self.ts[i]+60000
            i += 1
        return True

    def profile(self,t,union=False):
        i = bisect_right(self.ts,t)-1
        frac = [duration(self.events,t-right*1000,t-left*1000,union)/(right-left)
                for left,right in ((0,60),(60,120),(120,300))]
        return frac+[self.z[i]/1000,(self.z[i]-self.z[i-2])/100]


def sources(folder):
    audit,heads,old,new = records.files(folder)
    events = defaultdict(list)
    with gzip.open(audit,"rt") as f:
        for row in csv.DictReader(f):
            t = float(row["GMTtime"])
            events[row["ind"]].append((round(t*1000),round((t+max(0,float(row["duration"])))*1000),row["label"]))
    before = pyreadr.read_r(old)["mtab"]
    later = pyreadr.read_r(new)
    after = later["mtab"]
    after["okay"] = later["fitBool_baseline"].values.ravel()
    cut = defaultdict(lambda:10**15)
    with gzip.open(heads,"rt") as f:
        for row in csv.DictReader(f):
            if row["session"]!="Baseline" or row["sonar"]=="yes":
                name = row["tag"]
                cut[name] = min(cut[name],round(pd.Timestamp(row["start_utc"]).value/1000000))
    tags = {}
    for name,_ in records.DIR:
        if name.startswith("sw19_"):
            g = after[after.ind==name].sort_values("datetime")
            tags[name] = Series(g,"datetime",list(g.okay),"BUZZ_pres",events[name])
            for row in g.itertuples():
                if max(row.SEL_max_incr,row.NS,row.TS,row.UPAS_2h)>0:
                    cut[name] = min(cut[name],round(row.datetime.value/1000000))
        else:
            g = before[before.Tag_ID==name].sort_values("Start_UTC")
            tags[name] = Series(g,"Start_UTC",list(g.Session=="Baseline"),"nBUZZ",events[name])
    return tags,cut,events


def rebuild(tags,cut,mode):
    rows = []
    correction = {"sw17_182a":282000,"sw17_186b":-5000}
    for d,(a,b) in enumerate(records.DIR):
        if mode=="omit" and d in (8,9,10,11):
            continue
        A,B = tags[a],tags[b]
        dt = {"minus":-20000,"plus":20000,"attach":correction.get(a,0)-correction.get(b,0)}.get(mode,0)
        for t in B.ts:
            q = t-dt-20000
            u = q-60000 if mode=="earlier" else q
            if mode=="cut" and (t+180000>cut[b] or q+200000>cut[a]):
                continue
            if not B.supports(t-300000,t+120000,mode) or not A.supports(u-300000,q+200000,mode):
                continue
            hb = B.profile(t)
            if hb[0]<.5:
                continue
            ha = A.profile(u,mode=="history")
            recent = listed(A.starts,q-60000,q)
            y = duration(B.events,t,t+120000,mode=="union")
            if mode=="plant" and recent:
                y = max(y-20,0)
            rows.append([d,t,y,1,*hb,listed(B.starts,t-60000,t),listed(B.starts,t-300000,t-60000),
                         *ha,abs(ha[3]-hb[3]),ha[0]*hb[0],recent,
                         listed(A.starts,q-180000,q-120000),listed(A.starts,q+140000,q+200000)])
    return np.array(rows)


def qr(data):
    rows = []
    for block in np.unique(data[:,0]//2):
        test = data[:,0]//2==block
        y = data[:,2]
        losses = []
        for cols in (list(range(3,11)),*[list(range(3,18))+extra
                                        for extra in ([],[18],[19],[20],[19,18])]):
            x = data[:,cols]
            penalty = np.eye(len(cols))[1:]*np.sqrt(10)
            aug = np.vstack((x[~test],penalty))
            q,r = np.linalg.qr(aug,mode="reduced")
            beta = np.linalg.solve(r,q.T@np.r_[y[~test],np.zeros(len(cols)-1)])
            if cols[-1]==18 and len(cols)==16:
                slope = beta[-1]
            err = (y[test]-(x[test]@beta).clip(0,120))**2
            direction = data[test,0]
            losses.append(np.mean([err[direction==k].mean() for k in set(direction)]))
        rows.append([block,test.sum(),data[test,18].sum(),slope,*losses])
    return np.array(rows)


def hunts(events):
    out = []
    for a,b,_ in sorted(events):
        if out and a-out[-1][1]<=480000:
            out[-1][1] = max(out[-1][1],b)
        else:
            out.append([a,b])
    return [(a,b) for a,b in out if b-a>=600000]


def substitutions(data,tags,all_events,keep):
    candidates = []
    for name,e in sorted(all_events.items()):
        if name=="sw10_147a" and not keep:
            continue
        if name[5:8] in ("199","182","186","241","244","245","248","250","253","254","255","259") and (
                name[:8] in {a[:8] for a in tags} or name[:8] in ("sw19_248","sw19_250","sw19_253")):
            continue
        if sum(k=="BUZZ" for a,b,k in e)<50:
            continue
        start = min(a for a,b,k in e)
        stop = max(b for a,b,k in e)
        if all(abs(start-t.first)>43200000 and (stop<=t.first or t.last<=start) for t in tags.values()):
            candidates.append(name)
    return candidates


def verify_schedules(base,tags,events,primary,keep):
    candidates = substitutions(base,tags,events,keep)
    assert candidates==score.donors(primary)
    draws = np.random.default_rng(5740).integers(len(candidates),size=(2000,14))
    for locked in (False,True):
        z = score.schedules(base,primary,candidates,draws,locked)
        for k,(_,b) in enumerate(records.DIR):
            sub = base[:,0]==k
            times = base[sub,1]-20000
            for j,name in enumerate(candidates):
                e = events[name]
                marks = sorted(a for a,t,l in e if l=="BUZZ")
                if not locked:
                    offset = tags[b].first-min(e)[0]
                    use = [v+offset for v in marks]
                else:
                    use = []
                    for (l,r),(p,q) in zip(hunts(e),hunts(events[b])):
                        for m in marks[bisect_left(marks,l):bisect_right(marks,r)]:
                            use.append(round((p*(r-m)+q*(m-l))/(r-l)))
                selected = np.array([listed(use,t-60000,t) for t in times])
                assert (z[sub][:,draws[:,k]==j]==selected[:,None]).all()
        chosen = [0,1,499,999,1999]
        values = score.gains(base,z[:,chosen])
        for val,i in zip(values,chosen):
            alt = base.copy()
            alt[:,18] = z[:,i]
            ref = qr(alt)
            assert abs(val-np.mean(ref[:,5]-ref[:,6]))<1e-8
        print("donors",len(candidates),"locked",locked,"all 2000 flag vectors and 5 refits OK")


def extra(base):
    z,n,v = density.rotate(base)
    groups = defaultdict(list)
    for i,(k,t,*_) in enumerate(base):
        groups[int(k),int(t)//1800000].append(i)
    rng = np.random.default_rng(5745)
    for ids in groups.values():
        shift = rng.integers(len(ids),size=2000)
        for move in set(shift):
            assert (z[ids][:,shift==move]==np.roll(base[ids,18],move)[:,None]).all()
    print("rotations",n,"groups, 2000 schedules OK")
    masks = np.random.default_rng(5746).random((1000,int(base[:,18].sum())))<.2
    for amt in (5,10,20):
        draws = masks[[0,499,999]]
        dif,neg = density.artificial(base,amt,draws)
        for j,marks in enumerate(draws):
            sample = base.copy()
            ind = np.flatnonzero(base[:,18])[marks]
            sample[ind,2] = np.maximum(0,sample[ind,2]-amt)
            result = qr(sample)
            assert abs(dif[j]-np.mean(result[:,5]-result[:,6]))<1e-8
            assert neg[j]==sum(result[:,3]<0)
    print("intermittent losses, 9 refits OK")


def boundaries():
    e = [(1,4,"RC"),(3,5,"RC"),(5,9,"BUZZ"),(9,9,"RC"),(11,13,"RC")]
    c = records.Coverage([(a,b) for a,b,k in e if k=="RC"])
    for a in range(15):
        for b in range(a,16):
            assert duration(e,a,b)==c.seconds(a,b)
    assert listed([10],10,20)==1 and listed([20],10,20)==0
    assert records.spans([(0,2),(482,483),(964,965)],480)==[(0,483),(964,965)]
    print("coverage, gaps and onset boundaries OK")


if __name__=="__main__":
    boundaries()
    folder = sys.argv[1]
    tags,cut,events = sources(folder)
    primary = records.load(folder)
    base = records.decisions(primary)
    for mode in ("base","minus","plus","attach","omit","drop5","drop1","union","cut","plant",
                 "history","earlier"):
        got = density.history(base,primary,"union" if mode=="history" else mode)[0] if mode in (
            "history","earlier") else records.decisions(primary,mode)
        ref = rebuild(tags,cut,mode)
        np.testing.assert_allclose(ref,got,rtol=0,atol=1e-10)
        np.testing.assert_allclose(qr(ref),score.fit(got),rtol=0,atol=1e-8)
        print(mode,len(ref),"decisions and QR OK")
    for g in range(7):
        sub = base[base[:,0]//2!=g]
        np.testing.assert_allclose(qr(sub),score.fit(sub),rtol=0,atol=1e-8)
    print("7 deletion refits OK")
    verify_schedules(base,tags,events,primary,False)
    verify_schedules(base,tags,events,records.load(folder,True),True)
    extra(base)
