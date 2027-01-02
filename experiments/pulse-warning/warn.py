"""Side-only, one warning per target anchor. No Top data enter this file."""
from argparse import ArgumentParser
from collections import Counter
import hashlib
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from fixed import HERE, load, read, roster

FS = 16000
LENGTH = 120
FIELDS = ('day target anchor a1 a2 a3 x y median last mode nominated beyond ambiguous '
          'station w4 w3 rhythm fifth state issue forecast previous reflection').split()
STATES = ('unlinked','absent','short','irregular','issued')


def pins(data,part):
    path = data/(part+'.csv')
    stored = HERE/path.name
    if stored.is_file() and stored.read_bytes()!=path.read_bytes():
        raise ValueError('Unexpected array listing')
    rows = read(path)
    keys = {(r['file_date'],r['buoy'],r['channel']):r['array_sha256'] for r in rows}
    expected = {(r['file'][:10],b,c) for r in roster()
                for b in r['sides' if part=='sides' else 'targets']
                for c in (('A','B','C','positions') if part=='sides' else ('Top',))}
    if len(rows)!=len(keys) or set(keys)!=expected:
        raise ValueError('Check the channel list')
    return keys


def array(data,hashes,day,b,c):
    x = np.load(data/day/(b+'-'+c+'.npy'),allow_pickle=False)
    shape,dtype = ((LENGTH,3),'<f8') if c=='positions' else ((FS*LENGTH,),'<f4')
    if (x.shape!=shape or x.dtype.str!=dtype or not np.isfinite(x).all()
            or hashlib.sha256(x.tobytes()).hexdigest()!=hashes[day,b,c]):
        raise ValueError(('Changed array',day,b,c))
    return x


def side_data(data,hashes,r):
    day = r['file'][:10]
    sound = {b:np.stack([array(data,hashes,day,b,c) for c in 'ABC']) for b in r['sides']}
    tracks = {b:array(data,hashes,day,b,'positions') for b in r['sides']}
    return sound,tracks


def possible(t,w,tracks):
    for i,j in zip(t.t,w.t,strict=True):
        if abs(i-j)>2*FS:
            return False
        if tracks is not None:
            a = tracks[t.station][i//FS]
            b = tracks[w.station][j//FS]
            if abs(i-j)*1468>(np.linalg.norm(a-b)+20)*FS:
                return False
    return True


def choose(t,views,tracks):
    """Every competing history ends by t minus 60 ms."""
    winners = []
    total = veto = ties = 0
    for b,items in views.items():
        if b==t.station:
            continue
        available = []
        for w in items:
            lead = t.end-w.end
            if not 960<=lead<=32000 or any(abs(i-j-lead)>96 for i,j in zip(t.t,w.t,strict=True)):
                continue
            total+=1
            if possible(t,w,tracks):
                available.append(w)
            else:
                veto+=1
        if len(available)==1:
            winners.extend(available)
        elif len(available)>1:
            ties+=1
    return min(winners,key=lambda w:(w.end,w.station),default=None),(total,veto,ties)


def offer(t,w,marks,p):
    u = p.first_after(marks,w.uv,w.end)
    if u is None:
        return dict(state='absent')
    delta = u-w.end
    if delta<5600:
        return dict(fifth=u,state='short')
    if 5*abs(delta-w.m)>w.m:
        return dict(fifth=u,state='irregular')
    issued = max(t.end,u)+160
    predictor = t.end+delta
    if predictor-issued<800:
        raise ValueError('Late proposed time')
    return dict(fifth=u,state='issued',issue=issued,forecast=predictor,
                reflection=2*(t.end+t.m)-predictor)


def prediction(day,t,views,tracks,marks,p):
    w,(n,v,j) = choose(t,views,tracks)
    a,b,c,end = t.t
    row = dict(day=day,target=t.station,anchor=end,a1=a,a2=b,a3=c,
               x=f'{t.uv[0]:.15f}',y=f'{t.uv[1]:.15f}',median=end+t.m,last=2*end-c,
               mode='positions' if tracks is not None else 'time',nominated=n,beyond=v,ambiguous=j)
    if w is None:
        return dict(row,state='unlinked')
    return dict(row,station=w.station,w3=w.t[-2],w4=w.end,rhythm=w.m,
                previous=end+w.end-w.t[-2],**offer(t,w,marks[w.station],p))


def forecasts(data,r,hashes,d,p):
    day = r['file'][:10]
    wave,tracks = side_data(data,hashes,r)
    marks = {b:d.detect(raw) for b,raw in wave.items()}
    views = {b:p.trains(b,m) for b,m in marks.items()}
    out = []
    counts = []
    for b in r['targets']:
        goals = [t for t in views[b] if 8*FS<=t.end<(LENGTH-8)*FS]
        for mode,track in [('positions',tracks),('time',None)]:
            trials = [prediction(day,t,views,track,marks,p) for t in goals]
            by = Counter(z['state'] for z in trials)
            counts.append(dict(day=day,target=b,mode=mode,marks=len(marks[b]),goals=len(goals),
                               **{k:sum(z[k] for z in trials) for k in ['nominated','beyond','ambiguous']},
                               **{k:by[k] for k in STATES}))
            out.extend(trials)
    return out,counts


def main():
    a = ArgumentParser(description=__doc__)
    a.add_argument('reader',type=Path)
    a.add_argument('data',type=Path)
    a.add_argument('output',type=Path)
    args = a.parse_args()
    d,p = load(args.reader,['detect','predict'])
    hashes = pins(args.data,'sides')
    rows,counts = [],[]
    for r in roster():
        data,coverage = forecasts(args.data,r,hashes,d,p)
        print(r['file'][:10],dict(Counter(x['state'] for x in data if x['mode']=='positions')),
              flush=True)
        rows+=data
        counts+=coverage
    args.output.mkdir(parents=True,exist_ok=True)
    p.write(args.output/'warnings.csv',FIELDS,rows)
    p.write(args.output/'coverage.csv',list(counts[0]),counts)


if __name__=='__main__':
    main()
