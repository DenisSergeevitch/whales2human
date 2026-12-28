"""Independent eligibility, gap and matching recount from shared raw track indices."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
import math
from pathlib import Path
from statistics import median
import subprocess
import sys
import tempfile

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"recurring-tracks"))
from records import load, send


def histories(raw, time, delay):
    seconds = defaultdict(list)
    for indices in raw:
        kept = [indices[0]] + [i for i,j in zip(indices[1:],indices) if time[i]-time[j]>.03]
        if len(kept)<9:
            continue
        x = [time[i] for i in kept]
        z = [delay[i] for i in kept]
        gaps = [b-a for a,b in zip(x,x[1:])]
        for second in range(int(x[0])+14,int(x[-1])+6):
            seconds[second].append((indices[0],x,z,gaps))
    return seconds


def lookup(t, direction, seconds, time):
    group = []
    for key,x,z,gaps in seconds[int(t)]:
        lo,hi = bisect_left(x,t-15),bisect_left(x,t)
        if x[0]>t-15 or hi-lo<9:
            continue
        bearing = median(z[lo:hi])
        if abs(bearing-direction)<1:
            continue
        regular = []
        for j in range(lo,hi-1):
            center = median(gaps[max(0,j-5):min(j+6,hi-1)])
            if .3<center<2 and abs(gaps[j]/center-1)<.25:
                regular.append(gaps[j])
        if len(regular)<8:
            continue
        pace = median(regular)
        age = t-x[hi-1]
        bound = max(4,3*pace)
        if age>2*pace or max(gaps[lo:hi-1])>=bound:
            continue
        state = "none"
        left = right = 0
        for j in range(hi-1,bisect_right(x,t+4)):
            if j+1==len(x):
                state = "loss"
                break
            if gaps[j]>=bound:
                state = "prior" if x[j]<t else "pause"
                left,right = x[j:j+2]
                break
        group.append((bearing,key,x[lo:hi],math.log(pace),age/pace,state,left,right,x))
    group.sort()
    if len(group)<2 or group[-1][0]-group[0][0]<1:
        return
    b,c = group[0],group[-1]
    lags = sorted(a-d for a in b[2] for d in c[2] if abs(a-d)<2)
    if any(bisect_right(lags,v+.003)-j >= .8*min(len(b[2]),len(c[2]))
           for j,v in enumerate(lags)):
        return
    left,right = max(b[6],c[6]),min(b[7],c[7])
    pad = (right-left)/4
    states = [item[5] for item in group]
    joint = states[0]==states[-1]=="pause" and right-left>=2
    witnesses = bisect_left(time,right-pad)-bisect_right(time,left+pad) if joint else 0
    values = (len(group),states[0]=="pause",states[-1]=="pause",joint,witnesses>0,
              states[0]==states[-1]=="loss",set(states)=={"pause"},"prior" in (states[0],states[-1]))
    inside = [bisect_left(h[8],right-pad)-bisect_right(h[8],left+pad)
              for h in group] if joint else []
    return (b[3],b[4],c[3],c[4]),tuple(map(int,values)),(states,round(right-left,5),witnesses,inside)


def verify(rows, chains, directions, expected):
    counts = Counter()
    prior = Counter()
    for name,field,marks,calls in rows:
        if not calls:
            continue
        time = [i/100000 for i in marks[:,0].tolist()]
        seconds = histories(chains[name],time,[i/10000 for i in marks[:,1].tolist()])
        for row,a,b,_ in calls:
            for early in (0,1):
                def at(shift):
                    t = b/100000-20*early+shift+1
                    if a/100000-20*early+shift>=0 and t+16<=time[-1]:
                        return lookup(t,directions[row],seconds,time)
                focal = at(0)
                if not focal:
                    continue
                x,values,detail = focal
                controls = []
                for distance in range(60,601,30):
                    for step in (-distance,distance):
                        q = at(step)
                        if q and q[1][0]==values[0]:
                            diff = [abs(h-j) for h,j in zip(q[0],x)]
                            controls.append(((diff[0]+diff[1])+(diff[2]+diff[3]),q[1]))
                selected = [q for _,q in sorted(controls,key=lambda r:r[0])[:5]]
                k = len(selected)
                result = values+(k,sum(q[4] for q in selected),sum(q[5] for q in selected),
                                 sum(h[1]*j[2] for i,h in enumerate(selected)
                                     for l,j in enumerate(selected) if i!=l))
                record = expected.pop((early,row))
                assert result==tuple(map(int,record[4:])),(row,early,result,record)
                assert field==record[0] and record[3]==("ok" if k>=3 else "unmatched")
                counts[early,k>=3]+=1
                if k>=3 and not early:
                    prior["outer"] += values[7]
                    prior["any"] += "prior" in detail[0]
                if values[3]:
                    print("joint",early,row,record[3],detail)
    assert not expected
    print("verified (early, matched)",sorted(counts.items()))
    print("prior gaps",dict(prior))


def main():
    directory = Path(sys.argv[1]).resolve()
    rows,_ = load(Path.cwd())
    chains, directions = defaultdict(list),{}
    with tempfile.TemporaryFile() as raw:
        send(raw,rows)
        raw.seek(0)
        data = subprocess.check_output([directory/"chains"],stdin=raw,text=True)
    for line in data.splitlines():
        kind, rest = line.split(" ",1)
        if kind=="table":
            name = rest
        elif kind=="cue":
            row,z = rest.split()
            directions[int(row)] = float(z)
        else:
            assert kind=="track"
            chains[name].append(list(map(int,rest.split())))
    with (directory/"cases.tsv").open() as stream:
        table = csv.reader(stream,delimiter="\t")
        next(table)
        verify(rows,chains,directions,{(int(r[1]),int(r[2])):r for r in table})


if __name__=="__main__":
    main()
