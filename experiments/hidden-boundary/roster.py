"""T-4557. Build the original and corrected lists from two pinned CSVs."""
from collections import Counter, defaultdict
from datetime import date
from fractions import Fraction as F
from pathlib import Path
from hashlib import sha256
from io import StringIO
from csv import DictReader

PINS=('17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
      '16a38e8f5d8e0ef949f0e34f414115845ad055e6be3b91fde8ac12c2fe9fea21')


def csv(path,key):
    b=Path(path).read_bytes()
    if key:
        b=b.replace(b'\r\n',b'\n')
    if sha256(b).hexdigest()!=PINS[key]:
        raise ValueError('wrong input version')
    return DictReader(StringIO(b.decode('utf-8-sig')))


def episodes(run):
    a=[]
    for t,v in run:
        if not a or t-a[-1][-1][0]>10:
            a.append([])
        a[-1].append((t,v))
    return a


def load(raw,register,extra=()):
    tags=defaultdict(list)
    for r in csv(raw,0):
        b=F(r['Focal']) if r['Focal'] else None
        tags[r['Tag']].append((F(r['TsTo']),r['REC'],int(b) if b in (0,1) else None))
    # Identify the deployment from the unmodified table in both analyses.
    cut,=[name for name,seq in tags.items() if sum(b==1 for t,r,b in seq)==50
          and Counter(b for t,r,b in seq if t>=30625)=={1:25,0:34}]
    assert cut=='sw106a'
    for r in extra:
        b=F(r['Focal']) if r['Focal'] else None
        tags[r['Tag']].append((F(r['TsTo']),r['REC'],int(b) if b in (0,1) else None))
    panels=[]
    for r in csv(register,1):
        names=[x.split(':')[1] for x in r['views'].split() if x.startswith('S19A:')]
        if not names:
            continue
        tag,=[k for k in tags if k.endswith(names[0])]
        panels.append((date.fromisoformat(r['date']),tag))
    panels.sort()
    assert len(panels)==len(set(d for d,s in panels))==14
    out={};stats=Counter();skip=set()
    for rank,(d,tag) in enumerate(panels,1):
        seq=tags[tag]
        if d.year==2015 and d.timetuple().tm_yday in (78,91):
            skip.add(rank)
        times=Counter(t for t,r,b in seq)
        tail=tag==cut
        stats['chosen rows']+=len(seq)
        stats['cut deployments']+=int(tail)
        runs=[];prev=None
        for t,r,b in sorted(seq,key=lambda x:x[0]):
            if times[t]>1 or b is None:
                stats['tied or invalid']+=1
                prev=None
                continue
            if prev is None or prev!=r:
                runs.append([])
            runs[-1].append((t,b))
            prev=r
        for run in runs:
            for ep in episodes(run):
                stats['original blocks']+=1
                stats['original starts']+=len(ep)
                stats['original changes']+=sum(x!=y for (_,x),(_,y) in zip(ep,ep[1:]))
        if tail:
            runs=[[pair for pair in run if pair[0]<30625] for run in runs]
        out[rank]=[run for run in runs if run]
    assert stats['cut deployments']==1 and len(skip)==2
    if not extra:
        assert [stats['original '+k] for k in ('starts','blocks','changes')]==[2888,221,1278]
        sizes=[sum(map(len,runs)) for runs in out.values()]
        assert sum(sizes)==2829 and max(sizes)==1266
    return out,skip,stats


def chains(runs):
    """Separate the subproblems that cannot be rejoined with one insertion."""
    for run in runs:
        a=[]
        for b in episodes(run):
            if a and b[0][0]-a[-1][-1][0]>20:
                yield a
                a=[]
            a.append(b)
        if a:
            yield a


if __name__=='__main__':
    import sys
    data, skip, stats=load(*sys.argv[1:])
    print(dict(stats))
    print('rank starts chains blocks bridges max connected blocks')
    for day,runs in data.items():
        z=list(chains(runs))
        print(day,sum(map(len,runs)),len(z),sum(map(len,z)),sum(len(s)-1 for s in z),
              max(map(len,z),default=0))
    print('clock-break ranks',sorted(skip))
