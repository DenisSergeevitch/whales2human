"""Place the ten-second effort comparison and all its inputs relative to the cue."""
from collections import Counter
from datetime import date, timedelta
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from first import PARENT, START, calls, interval, verified_source

ACT = "swims harder"


def independent(p, a, fs, start):
    """Convolve each axis with an edge-adjusted rectangular kernel."""
    n = int(len(p)/fs)
    bounds = np.ceil(np.arange(n+1)*fs).astype(int)
    h = int(10*fs)//2
    taps = np.ones(2*h+1)
    size = np.convolve(np.ones(len(p)), taps, mode="same")
    dba = sum(np.abs(x-np.convolve(x, taps, mode="same")/size) for x in a.T)
    sec = lambda x: np.add.reduceat(x[:bounds[-1]], bounds[:-1])/np.diff(bounds)
    depth = sec(p)
    hard = np.convolve(sec(dba), np.ones(10)/10, mode="valid")
    band = np.searchsorted([2, 10, 100, 400], depth, side="right")
    times = np.arange(start+10, n-40)
    high = np.zeros(n, dtype=bool)
    for k in range(5):
        t = times[band[times] == k]
        if len(t)>200:
            high[t] = hard[t] > np.percentile(hard[t],95)
    times = np.flatnonzero(high)
    return times[np.diff(times, prepend=-1000)>10], bounds, h


def verified_marks(source, parent, rows):
    track, data = [], {}
    for tag, path in source.items():
        start = START.get(tag,0)
        m = parent.L.s06.loadmat(path, variable_names=["p", "fs", "Aw", "A"])
        fs = float(m["fs"].item())
        p = m["p"].ravel().astype(float)
        a = np.nan_to_num(np.asarray(m["Aw"] if "Aw" in m else m["A"], float))
        assert len(p)==len(a)
        if np.median(np.sqrt((a*a).sum(1)))>5:
            a /= 9.81
        marks, bounds, h = independent(p,a,fs,start)
        depth, axis, effort = parent.L.movement(path)
        n = len(depth)
        acts = parent.L.acts(depth,axis,effort,start)[ACT]
        assert n == len(bounds)-1
        assert np.array_equal(marks, np.flatnonzero(acts[0]&acts[1])), tag
        day = date(2000+int(tag[2:4]),1,1) + timedelta(days=int(tag[5:8])-1)
        track.append(dict(tag=tag, date=day, n=n, start=start, acts={ACT:acts}, codas=rows[tag]))
        data[tag] = day, marks, bounds, h, len(p)
    result = parent.around(track, ACT, 30)
    saved = next(line for line in (PARENT/"after.txt").read_text().splitlines()
                 if "swims harder, 30 s, another" in line)
    assert saved.endswith(result)
    print("tags", len(source), "effort marks agree", sum(len(d[1]) for d in data.values()))
    print("published routine", result)
    return data


def cues(data, rows):
    out = []
    for tag, group in rows.items():
        day, marks, bounds, h, nsample = data[tag]
        latest = -np.inf
        for a,b,own in sorted((a, a+dur, own) for a,dur,own in group):
            isolated = a-latest>=120
            latest = max(latest,b)
            l,r = int(a), int(b)+1
            if own or not isolated or l-30 < START.get(tag,0)+10 or r+30>=len(bounds)-1:
                continue
            pre = marks[(l-30<=marks)&(marks<l)]
            post = marks[(r<=marks)&(marks<r+30)]
            out.append((day, tag, l, r, post, pre))
    return out


def support(l, r, post, pre, bounds, h, n):
    # First and one past last directly used acceleration samples.
    left = lambda t: np.maximum(bounds[t]-h,0)
    right = lambda t: np.minimum(bounds[t+10]+h,n)
    def within(t, start):
        return (left(t)>=bounds[start]) & (right(t)<=bounds[start+30])
    return [
        sum(pre+9>=l), sum(pre+9>=r),
        sum(right(pre)>bounds[l]), sum(right(pre)>bounds[r]), sum(left(post)<bounds[r]),
        sum(post+9<r+30), sum(pre+9<l),
        sum(within(post,r)), sum(within(pre,l-30)),
    ]


def burst(parent, widths):
    fs,n,l = 10,1000,500
    for shift in (None,2):
        assigned = Counter()
        for width in sorted(set(widths)):
            r = l+width
            a = np.tile([0.,0.,1.],(n*fs,1))
            a[100*fs:200*fs,0] = np.tile([.01,-.01],50*fs)
            if shift is not None:
                j = (r+shift)*fs
                a[j:j+3*fs,0] = np.tile([.1,-.1],3*fs//2)
            e = np.abs(a-parent.L.smooth(a,10*fs)).sum(1).reshape(n,fs).mean(1)
            p = np.full(n,5.)
            risk,ev,_ = parent.L.acts(p,np.tile([1.,0.,0.],(n,1)),e,0)[ACT]
            mask = np.zeros(n,bool)
            mask[l-30:r+30] = True
            times = np.flatnonzero(risk & ev & mask)
            own = independent(np.repeat(p,fs),a,fs,0)[0]
            assert np.array_equal(times,own[mask[own]])
            if len(times):
                assigned[int(times[0]-r)] += widths.count(width)
        print("burst",shift, "first local mark relative to H and cases",sorted(assigned.items()))


def run(codas, folder):
    source,parent = verified_source(codas,folder)
    rows = calls(codas)
    assert set(source) == set(rows)
    data = verified_marks(source,parent,rows)
    pairs = cues(data,rows)
    days = sorted(set(p[0] for p in pairs))
    full = np.zeros((len(days),3),int)
    for day, _, _, _, post, pre in pairs:
        full[days.index(day)] += [1,len(post),len(pre)]
    assert (len(days),*full.sum(0)) == (11,57,14,16)
    assert np.allclose(np.round(interval(full[:,1:])[:3],2),[.88,.55,1.39])
    totals = np.zeros((len(days),9),int)
    for day,tag,l,r,post,pre in pairs:
        totals[days.index(day)] += support(l,r,post,pre,*data[tag][2:])
    table = np.column_stack((full,totals))
    print("date calls after before pre-effort-reaches-L pre-effort-reaches-H"
          " pre-samples-reach-L pre-samples-reach-H post-samples-before-H"
          " contained-effort-after before contained-samples-after before")
    for day, row in zip(days,table):
        print(day,*row)
    print("all",*table.sum(0))
    for idx,name in [(1,"published"),(8,"ten seconds"),(10,"sensor samples")]:
        ratio,lo,hi,drop = interval(table[:,idx:idx+2])
        print(name,"ratio %.5f [%.5f, %.5f] omit-date %.5f to %.5f" %
              (ratio,lo,hi,drop.min(),drop.max()))
    burst(parent,[r-l for _,_,l,r,_,_ in pairs])


if __name__=="__main__":
    run(*sys.argv[1:])
