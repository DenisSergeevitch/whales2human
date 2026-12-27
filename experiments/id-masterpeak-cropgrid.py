"""Frozen full-file peaks, local grouping, midpoint selection and peak conflicts."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import sys
import numpy as np


source = Path(sys.argv[2]).read_bytes()
if sha256(source).hexdigest()!='4db0549fe2c6046b6d36512122398828ec721da251b170c6453508216248f9cb':
    raise ValueError('Expected the published T-3306 strictagree script')
m = {}
exec(compile(source.split(b'\nexpected = ')[0],sys.argv[2],'exec'),m)
FS = 96000


def screen(t,v):
    a = t[sorted(v)]
    return (4<=len(v)<=7 and a[-1]-a[0]<=192000 and
            all(5760<=z<=43200 for z in np.diff(a)))


def group(y,t,grid):
    out = []
    for center in (range(0,len(y),FS) if grid else [None]):
        lo,hi = ((0,len(t)) if center is None else
                 np.searchsorted(t,[center-FS,center+2*FS]))
        if hi-lo<2:
            continue
        calls,_ = m['proposals'](y,t[lo:hi],None)
        for ix in calls['inclusive','level']:
            if len(ix)<2:
                continue
            ids = ix+lo
            twice = int(t[ids[0]])+int(t[ids[-1]])
            if center is None or 2*center<=twice<2*(center+FS):
                out.append(frozenset(ids))
    assert len(out)==len(set(out))
    return set(out)


def conflicts(calls):
    owners = defaultdict(list)
    for i,call in enumerate(calls):
        for p in call:
            owners[p].append(i)
    shared = {p for p,ids in owners.items() if len(ids)>1}
    pairs = {pair for p in shared for pair in combinations(owners[p],2)}
    rejected = {v for v in calls if not v.isdisjoint(shared)}
    assert len(rejected)==len({i for pair in pairs for i in pair})
    return rejected,len(shared),len(pairs)


def process(files):
    x,fs = m['sf'].read(files['.flac'])
    assert fs==60000 and x.ndim==1 and m['sf'].info(files['.flac']).subtype=='PCM_16'
    y = m['sosfiltfilt'](m['sos'],m['resample_poly'](x,8,5))
    t = m['detect'](y,24,960)
    arms = {}
    for method in ('full','grid'):
        raw = group(y,t,method=='grid')
        gated = {v for v in raw if screen(t,v)}
        clean = raw-conflicts(raw)[0]
        arms[method,'rms','keep'] = raw
        arms[method,'rms','reject'] = clean
        arms[method,'screen','keep'] = gated
        arms[method,'screen','reject'] = gated-conflicts(gated)[0]
        arms[method,'screen','reject_before_screen'] = clean & gated
    marks,rows = m['references'](files['.xls'],True)
    match = m['align'](t,marks)
    truth = {i:frozenset(match[j] for j in v) for i,v in enumerate(rows)
             if v<=match.keys()}
    result = {}
    baseline = {}
    for key,calls in arms.items():
        method,stage,policy = key
        hits = {i for i,v in truth.items() if v in calls}
        if method=='full':
            baseline[stage] = hits
        rejected,shared,pairs = conflicts(calls)
        assert not rejected or (policy=='keep' and method=='grid')
        issued = arms[method,stage,'keep']
        result[key] = Counter(files=1,rows=len(rows),peaks=len(t),complete=len(truth),
                              proposals=len(calls),hits=len(calls.intersection(truth.values())),
                              exact=len(hits),gain=len(hits-baseline[stage]),
                              lost=len(baseline[stage]-hits),shared_peaks=shared,
                              conflicting=len(rejected),conflict_pairs=pairs,
                              conflicting_hits=len(rejected.intersection(truth.values())),
                              removed=len(issued-calls),
                              removed_hits=len((issued-calls).intersection(truth.values())))
    return result


totals = defaultdict(Counter)
for date,files in m['inventory']('S04'):
    for key,stats in process(files).items():
        for label in ('all',date):
            totals[label,*key].update(stats)
for label,expected in [('May20',(849,83,120,58)),('May23',(375,54,47,30))]:
    assert tuple(totals[label,'full',stage,'keep'][metric] for stage in ('rms','screen')
                 for metric in ('proposals','exact'))==expected
out = []
for (date,method,stage,policy),c in totals.items():
    assert c['exact']==totals[date,'full',stage,'keep']['exact']+c['gain']-c['lost']
    out.append(dict(date=date,method=method,stage=stage,policy=policy,**c,
                    precision=c['hits']/c['proposals'] if c['proposals'] else '',
                    recall=c['exact']/c['rows']))
with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
    w = csv.DictWriter(f,fieldnames=out[0],lineterminator='\n')
    w.writeheader()
    w.writerows(out)
