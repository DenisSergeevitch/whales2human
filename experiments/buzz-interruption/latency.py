"""Subtract the same interval across overlapping outcomes and later histories."""
import os
for key in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[key] = "1"
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import numpy as np
from records import load, decisions, DIR, Coverage, spans
from score import fit


def erase(rc, starts):
    remaining = []
    windows = spans((t,t+20000) for t in starts)
    for a,b in rc.edges.reshape(-1,2):
        for l,r in windows:
            if l>=b:
                break
            if r<=a:
                continue
            if l>a:
                remaining.append((a,l))
            a = max(a,r)
            if a>=b:
                break
        if a<b:
            remaining.append((a,b))
    return Coverage(remaining)


def altered(data, tags, lag):
    out = data.copy()
    reach = np.zeros(len(data),bool)
    for d,(a,b) in enumerate(DIR):
        rows = data[:,0]==d
        t = data[rows,1].astype("i8")
        marks = tags[a].buzz
        durations = erase(tags[b].rc,marks+lag)
        out[rows,2] = durations.seconds(t,t+120000)
        out[rows,4] = durations.seconds(t-60000,t)/60
        out[rows,5] = durations.seconds(t-120000,t-60000)/60
        out[rows,6] = durations.seconds(t-300000,t-120000)/180
        out[rows,17] = out[rows,4]*out[rows,11]
        # Only the cues actually used at that decision, irrespective of B's activity.
        reach[rows] = [
            any(s+lag<v+120000 and s+lag+20000>v
                for s in marks[marks.searchsorted(v-80000):marks.searchsorted(v-20000)])
            for v in t]
    assert (out[:,2]<=data[:,2]).all()
    return out,reach


def independently(tags,base,out,reach,lag):
    # Integrate at every transition in either series, using state after each boundary.
    for d,(a,b) in enumerate(DIR):
        marks = tags[a].buzz
        edges = tags[b].rc.edges
        times = np.unique(np.r_[edges,marks+lag,marks+lag+20000])
        clicked = edges.searchsorted(times,side="right")%2==1
        gone = marks.searchsorted(times-lag,side="right")>marks.searchsorted(times-lag-20000,side="right")
        cum = np.r_[0,np.cumsum(np.diff(times)*(clicked & ~gone)[:-1])]
        rows = base[:,0]==d
        t = base[rows,1]
        levels = np.interp(t[:,None]+[-300000,-120000,-60000,0,120000],times,cum)
        actual = np.diff(levels,axis=1)/[180000,60000,60000,1000]
        np.testing.assert_allclose(actual,out[rows][:,[6,5,4,2]],rtol=0,atol=1e-10)
        lo = np.maximum(t-80000,t-lag-19999)
        hi = np.minimum(t-20000,t+120000-lag)
        possible = marks.searchsorted(hi)>marks.searchsorted(lo)
        assert np.array_equal(possible,reach[rows])


def summary(rows):
    results = fit(rows)
    return int(sum(results[:,3]<0)), np.mean(results[:,5]-results[:,6])


if __name__=="__main__":
    tags = load(sys.argv[1])
    base = decisions(tags)
    flag = base[:,-3]==1
    print("base n",len(base),"flagged",sum(flag))
    print("delay reachAll nKept flaggedKept reachKept anyLoss meanLoss neg C-F originalNeg originalC-F")
    for s in (0,20,50,80,140):
        out,reach = altered(base,tags,s*1000)
        independently(tags,base,out,reach,s*1000)
        keep = out[:,4]>=.5
        lost = (base[:,2]-out[:,2])[flag&keep]
        neg,dif = summary(out[keep])
        was,before = summary(base[keep])
        print(s,sum(reach),sum(keep),sum(keep&flag),sum(keep&reach),sum(lost>0),
              f"{lost.mean():.5f}",neg,f"{dif:+.6f}",was,f"{before:+.6f}")
    print("All modified RC features, outcomes and reach checks agree.")
