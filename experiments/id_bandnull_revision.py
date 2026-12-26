"""Reweight T-2239 and enumerate conditional circular phases exactly."""
import csv
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
from itertools import product
import sys


def load(file, digest):
    text = (Path(sys.argv[1])/file).read_text().strip()
    assert sha256(text.encode()).hexdigest() == digest
    return list(csv.DictReader(text.splitlines()))


days = load('days.csv','7a40706aeb37d98f87a3e8e8b6aeeac22936ba91e91339caa9192aa2c6b5ab99')
periods = load('verticals.csv','6bbe944358b67fd80d9b2f38a9ba76e91b0a967792a0403e7534f393cfbfc7cb')
bad = {(r['recorder'],r['day']) for r in days if r['kind']=='other'}
source = Path(__file__).with_name('id-trackoverlap-minutes.csv').read_bytes()
assert sha256(source).hexdigest() == '601f4a4cc73b2dfd00ed85084953252e95c2a227eb3a9a77d65710ea6d4e3f05'
minutes = defaultdict(list)
for r in csv.DictReader(source.decode().splitlines()):
    minutes[r['file']].append(r)

axis = {}
other = {}
day = {}
enc = {}
flags = {}
rot = {}
upper = {}
for f,rows in minutes.items():
    first = rows[0]
    day[f],enc[f] = first['day'],first['encounter']
    d = day[f][3:]
    rec = {'384':'BLE2018-384','705':'BLE2019-705','679':'SAV2019-679'}[f[4:7]]
    other[f] = (rec,d) in bad
    table = 'adeon/'+first['panel']+'-minutes.csv'
    period = max((r for r in periods if r['table']==table and r['recorder']==rec
                  and r['start']<=d),key=lambda r:r['start'])
    states = [period[k+'_status'] for k in ('depth_m','range_ratio','bearing_deg')]
    axis[f] = 'wrong' if 'wrong' in states else states[0]
    n = len(rows)
    assert [int(r['minute']) for r in rows]==list(range(n))
    a = [int(r['base'])>=2 for r in rows]
    b = [int(r['apart']) for r in rows]
    flags[f] = a,b
    counts = [sum(a[(i+j)%n]==b[i] for i in range(n)) for j in range(n)]
    rot[f] = [F(n*x-sum(counts),n*(n-1)) for x in counts]
    upper[f] = F(2*(n*min(sum(a),sum(b))-sum(a)*sum(b)),n*(n-1))
    assert sum(rot[f])==0 and max(rot[f])<=upper[f]


def weights(files):
    nf = Counter(day[f] for f in files)
    nd = Counter(e for e,d in {(enc[f],day[f]) for f in files})
    return {f:F(100,len(nd)*nd[enc[f]]*nf[day[f]]) for f in files}


def position(files):
    groups = defaultdict(list)
    for f in files:
        groups[day[f],len(rot[f])].append(f)
    pos = {}
    for (_,n),group in groups.items():
        if len(group)<2:
            continue
        for f in group:
            a,b = flags[f]
            pos[f] = F(sum((a[i]==b[i])-(flags[g][0][i]==b[i])
                           for g in group if f!=g for i in range(n)),n*(len(group)-1))
    return sum(w*pos[f] for f,w in weights(pos).items())


def phase(w, shared):
    groups = defaultdict(list)
    for f in w:
        if len(set(rot[f]))>1:
            groups[enc[f] if shared else f].append(f)
    dist = Counter({F(0):F(1)})
    for group in groups.values():
        breaks = sorted({F(i,len(rot[f])) for f in group for i in range(len(rot[f])+1)})
        local = Counter()
        for x,y in zip(breaks,breaks[1:]):
            effect = sum(w[f]*rot[f][int(x*len(rot[f]))] for f in group)
            local[effect] += y-x
        updated = Counter()
        for v,p in dist.items():
            for e,q in local.items():
                updated[v+e] += p*q
        dist = updated
    obs = total(w)
    assert sum(dist.values())==1 and sum(v*p for v,p in dist.items())==0 and obs in dist
    return sum(p for v,p in dist.items() if v>=obs),dist[obs]


def total(w):
    return sum(x*rot[f][0] for f,x in w.items())


report,removed = [],[]
for panel in ('first','vertical'):
    original = weights([f for f in minutes if minutes[f][0]['panel']==panel])
    for mask in ['original','days','directions','both']+(['known_depth'] if panel=='first' else []):
        drop = {f for f in original if (mask in ('days','both','known_depth') and other[f])
                or (mask in ('directions','both','known_depth') and axis[f]=='wrong')
                or (mask=='known_depth' and axis[f]=='unknown')}
        w = weights(original.keys()-drop)
        effects = {f:x*rot[f][0] for f,x in original.items()}
        for d in sorted({day[f] for f in drop}):
            excluded = sorted(f for f in drop if day[f]==d)
            removed.append(dict(panel=panel,mask=mask,day=d,files=len(excluded),
                status=axis[excluded[0]],other=int(other[excluded[0]]),
                original_pp=sum(effects[f] for f in excluded),
                contributor=' '.join(f for f in excluded if effects[f])))
        meetings = {enc[f] for f in w}
        deletions = [total(weights([f for f in w if enc[f]!=e])) for e in meetings]
        shared,stie = phase(w,True)
        separate,itie = phase(w,False)
        # Independent check on the remaining first-panel encounters.
        # All varying files tie their best rotation at phase zero.
        if panel=='first' and mask in ('both','known_depth'):
            valid = defaultdict(list)
            for f in w:
                if upper[f]>0:
                    a,b = flags[f]
                    assert len(a)==9
                    overlap = [sum(x*y for x,y in zip(a[i:]+a[:i],b)) for i in range(9)]
                    assert max(overlap)==overlap[0]
                    valid[enc[f]].append({i for i,x in enumerate(overlap) if x==overlap[0]})
            phases = [set.intersection(*sets) for sets in valid.values()]
            ties = sum(all(k in ok for k,ok in zip(ks,phases))
                       for ks in product(range(9),repeat=len(phases)))
            assert F(ties,9**len(phases))==shared==stie
        report.append(dict(panel=panel,mask=mask,files=len(w),encounters=len(meetings),
            variable=sum(upper[f]>0 for f in w),
            variable_encounters=len({enc[f] for f in w if upper[f]>0}),
            pp=total(w),removed_pp=sum(effects[f] for f in drop),
            reweight_pp=total(w)-sum(effects[f] for f in w),
            ceiling_pp=sum(w[f]*upper[f] for f in w),position_pp=position(w),
            min_drop_pp=min(deletions),max_drop_pp=max(deletions),
            shared_ge=str(shared),shared_eq=str(stie),independent_ge=str(separate),independent_eq=str(itie)))
for suffix,data in [('',report),('-removed',removed)]:
    path = Path(__file__).with_name('id-bandnull-revision'+suffix+'.csv')
    with path.open('w',newline='') as stream:
        writer = csv.DictWriter(stream,fieldnames=data[0],lineterminator='\n')
        writer.writeheader()
        for row in data:
            writer.writerow({k:round(float(v),8) if isinstance(v,F) else v for k,v in row.items()})
