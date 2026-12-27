"""Replay frozen #1441 IPI matching against strictly earlier sessions."""
from collections import Counter, defaultdict
from datetime import date
from hashlib import sha256
from pathlib import Path
import csv
import sys

here = Path(__file__).resolve().parent
base,ledger = map(Path,sys.argv[1:3])
def write(tag,rows):
    with (here/f'id-sourceunitnull-{tag}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f, fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)

def check(path,h):
    if sha256(path.read_bytes()).hexdigest()!=h:
        raise ValueError(path)
check(ledger,'0fc30b4a84691db3a32da20c1462c7affb83ef487e707706e47fffb4b18de094')
with ledger.open() as f:
    sessions = list(csv.DictReader(f))
from decimal import Decimal as D
from statistics import median
from fractions import Fraction
sys.path.insert(0,str(here))
from shortlist import select
_,tracks,sources,_=select(base)
panel = [r for r in sessions if int(r['catalogue'])>0 and len(tracks[r['tag']])>=16]
assert len(panel)==19
with (base/'S19A/retagged.csv').open() as f:
    events=dict(enumerate(csv.DictReader(f),2))
timings=defaultdict(list)
units={}
def shape(r):
    n=int(r['nClicks'])
    if not 3<=n<=41:
        return None
    v=[Fraction(r[f'ICI{i}']) for i in range(1,n)]
    if min(v)<=0:
        return None
    length=sum(v)
    return tuple(x/length for x in v)
for i,r in events.items():
    tag=r['Tag']
    assert units.setdefault(tag,r['Unit'])==r['Unit']
    timings[tag].append((D(r['TsTo']),i,shape(r)))

frozen=Path(sys.argv[3])
check(frozen,'76183c35fabe86550f35579a4804dc193ca8fd92d7c4757e2338e4b5fca3e1ff')
with frozen.open() as f:
    control={(r['tag'],r['mode']):r for r in csv.DictReader(f) if r['batch']=='later'}
ids={r['tag']:r['idn'] for r in panel}
F=Fraction
methods=['nearest','coda','session']
prob={}
lengths={}
details=[]
for t,n in ids.items():
    orig=control[t,'nearest']
    d=orig['date']
    prior=[k for k in ids if control[k,'nearest']['date']<d]
    hist={ids[k]:units[k] for k in prior}
    assert all(hist[ids[k]]==units[k] for k in prior)
    post=set(filter(None,control[t,'full']['result'].split('|')))
    _,i,x=min(timings[t])
    assert x and events[i]['Tag']==t
    lengths[t]=len(x)+1
    pool=[(sum((a-b)**2 for a,b in zip(x,y)),k) for k in prior
          for _,j,y in timings[k] if y and len(x)==len(y)]
    assert len(pool)==int(orig['same_length'])
    best=min(pool)[0] if pool else None
    nearest=Counter(k for cost,k in pool if cost==best)
    assert {units[k] for k in nearest}==set(filter(None,[orig['cue']]))
    coda=Counter(k for cost,k in pool)
    for method,w in zip(methods,[nearest,coda,Counter(coda.keys())]):
        w=w or Counter({'':1})
        prob[t,method]={}
        for k,m in w.items():
            u=units.get(k,'')
            selected={z for z in post if hist[z]==u}
            good=int(u==units[t])
            z=(good,int(selected=={n}),int(len(selected)==1 and n not in selected),
               int(len(selected)>1),int(not selected),int(good and ids[k]!=n),
               int(bool(u) and not good))
            if method=='nearest':
                assert z[:5]==tuple(int(orig[a]) for a in ('unit_hit','hit','wrong','multi','empty'))
            prob[t,method][k]=(F(m,sum(w.values())),z)
            details.append(dict(date=d,query=t,method=method,donor=k,weight=str(F(m,sum(w.values()))),
                                cue=u,unit_hit=good,hit=z[1],wrong=z[2],different_id=z[5]))
write('donors',details)

def distribution(tags,method,shared=False):
    groups=defaultdict(list)
    for t in tags:
        r=control[t,'nearest']
        key=(r['date'],lengths[t]) if shared else t
        groups[key].append(t)
    state={(0,0,0):F(1)}
    for g in groups.values():
        p=Counter()
        for k,(w,z) in prob[g[0],method].items():
            assert all(prob[t,method][k][0]==w for t in g)
            p[tuple(sum(prob[t,method][k][1][i] for t in g) for i in range(3))]+=w
        new=Counter()
        for a,v in state.items():
            for b,w in p.items():
                new[tuple(x+y for x,y in zip(a,b))]+=v*w
        state=new
    assert sum(state.values())==1
    return state

summary=[]
pmf=[]
for cut in (128,16):
    keep=[t for t in ids if int(control[t,'nearest']['valid'])>=cut]
    days=sorted({control[t,'nearest']['date'] for t in keep})
    subsets={'all':keep}
    for key in ('known','unit_seen'):
        for val in '01':
            subsets[key+val]=[t for t in keep if control[t,'nearest'][key]==val]
    for d in days:
        subsets['date'+d]=[t for t in keep if control[t,'nearest']['date']==d]
        subsets['omit'+d]=[t for t in keep if control[t,'nearest']['date']!=d]
    for subset,tags in subsets.items():
        for method in methods:
            ex=[sum(w*z[i] for t in tags for w,z in prob[t,method].values()) for i in range(7)]
            if method=='nearest':
                obs=ex[:3]
            for shared in ([False,True] if method!='nearest' and subset=='all' else [False]):
                p=distribution(tags,method,shared)
                match=sum(v for (u,h,e),v in p.items() if h>=obs[1] and e<=obs[2])
                unit=sum(v for (u,h,e),v in p.items() if u>=obs[0])
                def sd(i):
                    return float(sum(v*(key[i]-ex[i])**2 for key,v in p.items()))**.5
                summary.append(dict(cut=cut,subset=subset,n=len(tags),method=method,shared=int(shared),
                      **dict(zip(('unit','hit','wrong','multi','empty','other_ID_unit','unit_wrong'),
                                 [round(float(v),5) for v in ex])),
                      sd_hit=round(sd(1),5),sd_wrong=round(sd(2),5),
                      match=round(float(match),6),unit_match=round(float(unit),6)))
                if subset=='all':
                    for (u,h,e),v in sorted(p.items()):
                        pmf.append(dict(cut=cut,method=method,shared=int(shared),unit=u,hit=h,
                                        wrong=e,prob=str(v)))
write('summary',summary)
write('distribution',pmf)
