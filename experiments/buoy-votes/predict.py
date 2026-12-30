"""T-4710. Side channels only. Do not read Top or any outcomes here."""
from argparse import ArgumentParser
from collections import Counter
import csv
from itertools import combinations
from pathlib import Path
import sys
from typing import NamedTuple

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from detect import FS, SPEED, RADIUS, one_device, array

BUOYS = 'ABCD'
MIN, MAX = 5600, 19200  # .35, 1.2 s
RIVAL = 2*np.sin(np.radians(7.5))
COLUMNS = ('file_date group target anchor u v median last timing_links vetoes tied_buoys '
           'state w1 w2 anchor1 anchor2 next1 next2 first second both mirror policy '
           'alternative rival_anchor rival_offer skip1 skip2').split()


def load(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


def write(path, header, rows):
    with path.open('w', newline='') as f:
        out = csv.DictWriter(f,fieldnames=header,lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def hashes(folder, part):
    filename = part+'.csv'
    local = (folder/filename).read_bytes()
    expected = HERE/filename
    if expected.is_file() and expected.read_bytes()!=local:
        raise ValueError('Different digest set: '+filename)
    rows = load(folder/filename)
    records = {(r['file_date'],r['buoy'],r['channel']):r['array_sha256'] for r in rows}
    want = {(r['file'][:10],b,c) for r in load(HERE/'sections.csv') for b in BUOYS
            for c in (('A','B','C','positions') if part=='sides' else ('Top',))}
    if len(records)!=len(rows) or set(records)!=want:
        raise ValueError('Missing or repeated arrays')
    return records


class Train(NamedTuple):
    station: str
    t: tuple
    uv: np.ndarray
    m: int

    @property
    def end(self):
        return self.t[-1]


def close(p,q):
    return ((p-q)**2).sum(axis=-1)<=RADIUS**2


def trains(station,marks):
    """Only backward searches, relative to the fourth mark's projected direction."""
    result = []
    t = marks[:,0].astype(int)
    for i in np.flatnonzero((t>=6*FS)&(t<234*FS)):
        seen=[int(t[i])]
        g = marks[i,1:]
        for _ in range(3):
            left = t.searchsorted(seen[-1]-MAX)
            right = t.searchsorted(seen[-1]-2400,side='right')
            eligible = np.flatnonzero(close(marks[left:right,1:],g))
            if not len(eligible):
                break
            seen.append(int(t[left+eligible[-1]]))
        if len(seen)!=4:
            continue
        ordered = tuple(reversed(seen))
        gaps = np.diff(ordered)
        median = int(np.median(gaps))
        if gaps.min()>=MIN and 5*abs(gaps-median).max()<=median:
            result.append(Train(station,ordered,g,median))
    return result


def position(track,sample):
    i,j = divmod(int(sample),FS)
    return track[i]+(track[i+1]-track[i])*(j/FS)


def possible(a,ta,b,tb,tracks):
    if abs(ta-tb)>2*FS:
        return False
    metres = np.linalg.norm(position(tracks[a],ta)-position(tracks[b],tb))
    return abs(ta-tb)*SPEED <= (metres+20)*FS


def allowed(one, other, tracks):
    return all(possible(one.station,t,other.station,s,tracks) for t,s in zip(one.t,other.t))


def align(target,sequence,tracks):
    """Temporal nomination first. Enforce physical limits before resolving aliases."""
    stations = BUOYS[BUOYS.index(target.station)+1:]+BUOYS[:BUOYS.index(target.station)]
    winners = []
    nominations = vetoes = tied = 0
    for site in stations:
        valid = []
        for w in sequence[site]:
            dt = w.end-target.end
            if abs(dt)>2*FS or max(abs(y-x-dt) for x,y in zip(target.t,w.t))>96:
                continue
            nominations += 1
            if allowed(target,w,tracks):
                valid.append(w)
            else:
                vetoes += 1
        if len(valid)==1:
            winners.extend(valid)
        elif len(valid)>1:
            tied += 1
    accepted = next((v for v in combinations(winners,2) if allowed(*v,tracks)),None)
    return accepted, (nominations,vetoes,tied)


def first_after(marks,g,anchor):
    t = marks[:,0]
    first = t.searchsorted(anchor+2400)
    last = t.searchsorted(anchor+MAX,side='right')
    idx = np.flatnonzero(close(marks[first:last,1:],g))
    return int(t[first+idx[0]]) if len(idx) else None


def step(train,marks,anchor=None):
    start = train.end if anchor is None else anchor
    sample = first_after(marks[train.station],train.uv,start)
    if sample is None:
        return None
    gap = sample-start
    if gap<MIN or 5*abs(gap-train.m)>train.m:
        return None
    return sample


def competitor(train,period,sequence):
    eligible = [v for v in sequence[train.station] if abs(v.end-train.end)<=2*FS
                and 10*abs(v.m-period)<=period and np.linalg.norm(v.uv-train.uv)>=RIVAL]
    return min(eligible, key=lambda v:(abs(v.m-period),abs(v.end-train.end),v.end), default=None)


def pick(target,sequence,tracks,marks):
    link,(nom,veto,ties)=align(target,sequence,tracks)
    t=target.end
    median=t+target.m
    last=2*t-target.t[-2]
    row=dict(target=target.station,anchor=t,u=f'{target.uv[0]:.15f}',v=f'{target.uv[1]:.15f}',
             median=median,last=last,timing_links=nom,vetoes=veto,tied_buoys=ties)
    if link is None:
        return dict(row,state='unpaired',first=median,second=median,both=median,mirror=median,
                    skip1=median,skip2=median)
    one,two=link
    other=competitor(one,target.m,sequence)
    a,b = [step(w,marks) for w in link]
    x = t+a-one.end if a else median
    y = t+b-two.end if b else median
    if a and b:
        if abs(x-y)<=128 and possible(one.station,a,two.station,b,tracks):
            q,mode=round((x+y)/2),'agree'
        else:
            q,mode=median,'conflict'
    elif a or b:
        q,mode=(x,'first') if a else (y,'second')
    else:
        q,mode=median,'neither'
    if other is not None:
        alt=step(other,marks)
        row.update(alternative=t+alt-other.end if alt else median,rival_anchor=other.end,
                   rival_offer=alt or '')
    for col,w,next_time in zip(('skip1','skip2'),link,(a,b)):
        future = step(w,marks,next_time) if next_time else None
        row[col] = t+future-next_time if future else median
    return dict(row,state='pair',w1=one.station,w2=two.station,anchor1=one.end,anchor2=two.end,
                next1=a or '',next2=b or '',first=x,second=y,both=q,mirror=2*median-q,policy=mode)


def process(folder,day,group,pins):
    marks = {b:one_device(folder,day,b,pins) for b in BUOYS}
    tracks = {b:array(folder/day/(b+'-positions.npy'),pins[day,b,'positions'],True) for b in BUOYS}
    seq = {b:trains(b,marks[b]) for b in BUOYS}
    predictions = []
    coverage = []
    for b in BUOYS:
        valid = [v for v in seq[b] if 8*FS<=v.end<232*FS]
        rows = [dict(file_date=day,group=group,**pick(v,seq,tracks,marks)) for v in valid]
        counts=Counter(r.get('policy','unpaired') for r in rows)
        coverage.append(dict(file_date=day,buoy=b,marks=len(marks[b]),anchors=len(rows),
                             timing=sum(r['timing_links'] for r in rows),
                             vetoes=sum(r['vetoes'] for r in rows),
                             ties=sum(r['tied_buoys'] for r in rows),
                             **{k:counts[k] for k in ('unpaired','neither','first','second','conflict','agree')}))
        predictions.extend(rows)
    return predictions,coverage


def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path)
    p.add_argument('out',type=Path)
    a=p.parse_args()
    pins=hashes(a.folder,'sides')
    rows,coverage=[],[]
    for s in load(HERE/'sections.csv'):
        day=s['file'][:10]
        pred,count=process(a.folder,day,s['date_group'],pins)
        rows+=pred
        coverage+=count
        print(day,len(pred),sum(r['state']=='pair' for r in pred),flush=True)
    a.out.mkdir(exist_ok=True,parents=True)
    write(a.out/'predictions.csv',COLUMNS,rows)
    write(a.out/'coverage.csv',list(coverage[0]),coverage)


if __name__=='__main__':
    main()
