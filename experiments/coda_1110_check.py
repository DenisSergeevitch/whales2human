"""Independent forward join on the sender grid, direct scalar neighbor calculation."""
import sys
from collections import defaultdict
from datetime import datetime,UTC
from hashlib import sha256
from itertools import pairwise
from math import isfinite
from pathlib import Path
from statistics import mean
from typing import NamedTuple

import rdata


class Minute(NamedTuple):
    row: int
    depth: float
    stroke: float
    cue: float
    valid: bool


class Trial(NamedTuple):
    key: tuple
    lead: int
    event: str
    cue: int
    decoy: int
    features: list
    time: int


def archive(folder,old):
    if old:
        name = 'S148M/Manuscript_mtab_etab.Rd'
        digest = '966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb'
        cols = ['Tag_ID','Start_UTC','depth_first','fl_rate','nBUZZ']
        groups = [('05_199a','05_199b','05_199c'),('17_182a','17_182b'),('17_186a','17_186b')]
    else:
        name = 'S160W/Supplementary_data.Rdata'
        digest = 'aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8'
        cols = ['ind','datetime','depth_first','fluken','BUZZ_pres']
        groups = [('19_241a','19_241b'),('19_244a','19_245a'),
                  ('19_255b','19_255c'),('19_259a','19_259b')]
    path = folder/name
    assert sha256(path.read_bytes()).hexdigest()==digest
    raw = rdata.read_rda(path)
    frame = raw['mtab']
    use = frame.Session.eq('Baseline') if old else raw['fitBool_baseline']
    all_tags = {k:{} for names in groups for k in names}
    def num(x):
        try:
            return float(x)
        except (TypeError,ValueError):
            return float('nan')
    for values,flag in zip(frame[cols].itertuples(name=None),use,strict=True):
        row,name,stamp,z,steps,buzz = values
        tag = name[2:]
        if tag not in all_tags:
            continue
        time = round(stamp*1000)
        assert time not in all_tags[tag]
        t = datetime.fromtimestamp(time/1000,UTC)
        ok = bool(flag)
        if tag.startswith('17_182'):
            ok &= t<datetime(2017,7,1,22,18,tzinfo=UTC)
        if tag.startswith('17_186'):
            ok &= t<datetime(2017,7,6,4,12,tzinfo=UTC)
        all_tags[tag][time] = Minute(int(row),num(z),num(steps),num(buzz),ok)
    for tag,d in all_tags.items():
        assert d and all(y-x==60000 for x,y in pairwise(sorted(d)))
    return {g[0][3:6]:{k:all_tags[k] for k in g} for g in groups}


def history(view,now,extra):
    stamps = [now+60000*i for i in range(-10,extra+1)]
    if any(t not in view for t in stamps):
        return None
    seq = [view[t] for t in stamps]
    if any(not r.valid or not isfinite(r.depth) for r in seq):
        return None
    if any(not isfinite(x.cue) or not isfinite(x.stroke) for x in seq[:10]):
        return None
    return seq


def windows(group,seconds):
    data = {n:{t+(1000*seconds if n==max(group) else 0):r for t,r in rows.items()}
            for n,rows in group.items()}
    result = []
    for a,A in data.items():
        for b,B in data.items():
            if a==b:
                continue
            for u in sorted(A):
                # First B boundary at least a minute after A's end. Confirm both grids.
                t = u+60000+(min(B)-u)%60000
                if t not in B or min(A[u].depth,B[t].depth)<100:
                    continue
                p,q = history(A,u,0),history(B,t,2)
                if p is None or q is None:
                    continue
                candidates = [j for j in range(10)
                              if q[j].cue>=1 and t-(9-j)*60000<=u-60000]
                if not candidates:
                    continue
                k = max(candidates)
                x,y = A[u].depth,B[t].depth
                home = (q[k].depth+q[k+1].depth)/2
                foreign = (x+p[9].depth)/2
                if home<=y-5 and foreign>=y+5:
                    sign = 1
                elif home>=y+5 and foreign<=y-5:
                    sign = -1
                else:
                    continue
                h = [y/500,sign,abs(y-home)/100,(9-k)*0.1]
                for tag,seq in [(b,q),(a,p)]:
                    if tag==a:
                        h.extend([x/500,abs(foreign-y)/100])
                    h.extend([sign*(seq[10].depth-seq[j].depth)/100 for j in (9,8,5)])
                    h.extend([seq[9].stroke/10,sum(v.stroke for v in seq[5:10])/50])
                    if tag==b:
                        h.extend([int(q[9].cue>=1),sum(r.cue>=1 for r in q[5:10])/5])
                    else:
                        h.extend([sum(r.cue>=1 for r in p[4:9])/5,(t-u)/120000])
                label = 'none'
                for mm in q[11:]:
                    if abs(mm.depth-y)>=5:
                        label = 'A' if (mm.depth-y)*sign>=5 else 'B'
                        break
                result.append(Trial((b,B[t].row,a,A[u].row),(t-u)//100,label,
                                    int(p[9].cue>=1),int(p[6].cue>=1),h,t))
    return sorted(result)


def predict(case,training):
    # Compute distances without sorting by target values.
    individual,context = [],[]
    for collection in training:
        base,full = [],[]
        for donor in collection:
            d = [abs(x-y) for x,y in zip(donor.features,case.features,strict=True)]
            base.append((sum(d[:11]),donor.key,donor))
            full.append((sum(d),donor.key,donor))
        individual.extend(v for _,_,v in sorted(base)[:10])
        context.extend(v for _,_,v in sorted(full)[:10])
    assert len(individual)==len(context)==30
    def risk(sample):
        return (1+sum(v.event=='A' for v in sample))/32
    p = risk(context)
    def adjustment(key):
        discrepancy = 32*getattr(case,key)-1-sum(getattr(r,key) for r in context)
        return min(1,max(0,p+discrepancy/640))
    return adjustment('cue'),p,risk(individual),adjustment('decoy')


def tally(records):
    return [mean((p[j]-int(r.event=='A'))**2 for r,p in records) for j in range(4)]


def run(root):
    train = []
    for group,tracks in archive(root,True).items():
        events = windows(tracks,0)
        counts('train',group,events)
        train.append(events)
    test = archive(root,False)
    sets = defaultdict(dict)
    for dt in [0,-20,20]:
        for group,tracks in test.items():
            items = [(e,predict(e,train)) for e in windows(tracks,dt)]
            if dt:
                sets['clock'+str(dt)][group] = items
                continue
            sets['main'][group] = items
            sets['not_toward'][group] = [(r,p) for r,p in items if r.features[4]<=0]
            retained = []
            for r,p in sorted(items,key=lambda t:t[0].time):
                if all(x.key[0]!=r.key[0] or x.time<=r.time-120000 for x,_ in retained):
                    retained.append((r,p))
            sets['spaced'][group] = retained
    for k,v in sets.items():
        summary(k,v)


def counts(mode,k,rows):
    print('counts',mode,k,len(rows),sum(r.cue for r in rows),
          *[sum(r.event==v for r in rows) for v in ('A','B','none')],
          min(r.lead for r in rows)/10,max(r.lead for r in rows)/10)


def fmt(v):
    return ' '.join(f'{x:.8f}' for x in v)


def summary(mode,groups):
    scores = {}
    for k,records in groups.items():
        counts(mode,k,[r for r,p in records])
        score = tally(records)
        scores[k] = score
        print('loss',mode,k,fmt(score))
        for r,p in sorted(records):
            if '--all' in sys.argv or ('--cases' in sys.argv and mode=='main'):
                print('case',mode,k,*r.key,r.lead,r.event,r.cue,r.decoy,fmt(p))
    pooled = [mean(v) for v in zip(*scores.values())]
    print('equal',mode,fmt(pooled))
    for group in scores:
        a,*rest = [mean(v) for v in zip(*(x for k,x in scores.items() if k!=group))]
        print('omit',mode,group,fmt([x-a for x in rest]))


if __name__=='__main__':
    run(Path(sys.argv[1]))
