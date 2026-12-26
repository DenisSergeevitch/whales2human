"""Complete-group comparison adapted from #3292 id-bandnull-remotesplit.py."""
import csv
from collections import Counter
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
import numpy as np
from scipy.cluster.hierarchy import linkage,cut_tree
from scipy.spatial.distance import pdist,squareform
from scipy.signal import butter,sosfiltfilt
import soundfile as sf
import xlrd

folder = Path(sys.argv[1])
manifest = subprocess.check_output(['git','show','134c8a46e:experiments/paired-opening.sha256']).decode()
checks = {v:k for k,v in (line.split() for line in manifest.splitlines() if 'Remote/' in line)}
assert len(checks)==66
for path,h in checks.items():
    assert sha256((folder/Path(path).name).read_bytes()).hexdigest()==h

def number(name):
    return int(name.split('-')[1].rstrip('bc'))

def sheet(name):
    s = xlrd.open_workbook(str(folder/(name+'.xls'))).sheet_by_index(0)
    rows = []
    for i in range(s.nrows):
        v = [x for x in s.row_values(i) if isinstance(x,float)]
        if len(v)>=2:
            rows.append(v)
    # Pool without ownership. Row keys are used only for scoring.
    times,key = [],{}
    for t in sorted(set(x for r in rows for x in r)):
        if not times or t-times[-1]>=.0005:
            times.append(t)
        key[t] = len(times)-1
    truth = Counter(frozenset(key[x] for x in r) for r in rows)
    cuts = np.flatnonzero(np.diff(times)>.55)+1
    return np.array(times),np.split(np.arange(len(times)),cuts),truth

names = sorted((Path(p).stem for p in checks if p.endswith('.xls')),key=lambda s:(s[:6],number(s),s))
groups = {}
g = -1
for i,name in enumerate(names):
    if not i or names[i-1][:6]!=name[:6] or number(name)-number(names[i-1])>3:
        g+=1
    groups[name]=g
test = {n:sheet(n) for n in names if groups[n]%2}
assert g==17
assert sum(sum(y.values()) for _,_,y in test.values())==925
assert sum(y[frozenset(ix)] for _,gg,y in test.values() for ix in gg)==444
print('Gap rule 444/925',flush=True)

def split(t,y,method):
    if len(t)<8:
        return 'small',None
    spec,used = [],set()
    for c in np.rint(t*96000).astype(int):
        left,right = max(0,c-144),min(len(y),c+145)
        if left>=right:
            return 'incomplete',None
        p = left+int(np.argmax(np.abs(y[left:right])))
        if p in used:
            return 'repeat',None
        used.add(p)
        if p<48 or p+144>len(y):
            return 'incomplete',None
        if method == "level":
            rms = np.sqrt(np.mean(y[p-48:p+144]**2))
            if not rms:
                return "zero",None
            spec.append(np.array([np.log(rms)]))
            continue
        s = np.abs(np.fft.rfft(y[p-48:p+144]*np.hanning(192)))[4:49]
        norm = np.linalg.norm(s)
        if not norm:
            return 'zero',None
        spec.append(s/norm)
    d = pdist(spec)
    a = cut_tree(linkage(d,method='ward'),n_clusters=2).ravel()==0
    if min(a.sum(),(~a).sum())<3:
        return 'size',None
    matrix = squareform(d)
    own = a[:,None]==a
    within = (matrix*own).sum(axis=1)/(own.sum(axis=1)-1)
    between = (matrix*~own).sum(axis=1)/(~own).sum(axis=1)
    denom = np.maximum(within,between)
    sil = np.divide(between-within,denom,out=np.zeros_like(within),where=denom>0)
    # Independent pointwise check of the mean silhouette.
    direct = []
    for j in range(len(a)):
        v = np.linalg.norm(np.asarray(spec)-spec[j],axis=1)
        w = v[(a==a[j]) & (np.arange(len(a))!=j)].mean()
        b = v[a!=a[j]].mean()
        direct.append((b-w)/max(b,w) if max(b,w) else 0.)
    assert abs(np.mean(direct)-sil.mean())<1e-10
    return ('split',a) if sil.mean()>=.5 else ('weak',None)

methods = ('spectrum','level')
sos = butter(4,[2000,24000],fs=96000,btype='bandpass',output='sos')
ids = sorted(set(groups[n] for n in test))
stats = {(g,m): Counter() for g in ids for m in methods}
for name,(t,gg,truth) in test.items():
    data,fs = sf.read(folder/(name+'.WAV'),always_2d=True)
    assert fs==96000
    y = sosfiltfilt(sos,data[:,0])
    emitted = {m:[] for m in methods}
    for ix in gg:
        key = frozenset(ix)
        choices = {m:split(t[ix],y,m) for m in methods}
        both = all(a is not None for _,a in choices.values())
        for m,(reason,a) in choices.items():
            c = stats[groups[name],m]
            c['groups'] += 1
            c['gap'] += truth[key]
            c['gap_distinct'] += int(key in truth)
            c[reason] += 1
            if a is None:
                emitted[m].append(key)
                continue
            children = [frozenset(ix[mask]) for mask in (a,~a)]
            emitted[m].extend(children)
            gain = sum(truth[z] for z in children)
            hits = sum(z in truth for z in children)
            c['lost'] += truth[key]
            c['lost_distinct'] += int(key in truth)
            c['gain'] += gain
            c['matched_children'] += hits
            c['unlisted_children'] += 2-hits
            c[['none','partial','complete'][hits]] += 1
            block = 'common' if both else 'exclusive'
            c[block] += 1
            c[block+'_complete'] += int(hits==2)
            c[block+'_net'] += gain-truth[key]
            if both:
                b = choices[methods[1-methods.index(m)]][1]
                c['same_partition'] += int(np.array_equal(a,b) or np.array_equal(a,~b))
    for m,parts in emitted.items():
        assert sorted(i for part in parts for i in part)==list(range(len(t)))
        c = stats[groups[name],m]
        found = set(parts).intersection(truth)
        c.update(files=1,rows=sum(truth.values()),distinct=len(truth),
                 score=sum(truth[k] for k in found),unique=len(found),
                 multi=sum(len(k)>=2 for k in parts),hits=sum(len(k)>=2 for k in found))
        assert c['score']==c['gap']+c['gain']-c['lost']
        assert c['unique']==c['gap_distinct']+c['matched_children']-c['lost_distinct']

for g in ids:
    budget = min(stats[g,m]['split'] for m in methods)
    for m in methods:
        c = stats[g,m]
        factor = budget/max(1,c['split'])
        c.update(budget=budget,expected_complete=factor*c['complete'],
                 expected_net=factor*(c['gain']-c['lost']))

fields = """files rows distinct groups small incomplete repeat zero size weak split
gap gain lost score gap_distinct lost_distinct unique multi hits matched_children
unlisted_children complete partial none common same_partition common_complete
common_net exclusive exclusive_complete exclusive_net budget expected_complete expected_net""".split()
out = []
def report(label,subset):
    for m in methods:
        c = Counter()
        for g in subset:
            c.update(stats[g,m])
        assert c['groups']==sum(c[k] for k in fields[4:11])
        assert c['split']==c['complete']+c['partial']+c['none']
        assert c['score']==c['gap']+c['common_net']+c['exclusive_net']
        out.append(dict(panel=label,method=m,**{k:round(c[k],6) for k in fields}))

report('test',ids)
for g in ids:
    label = '+'.join(sorted(n.split('-')[1] for n in test if groups[n]==g))
    report('only_'+label,[g])
    report('omit_'+label,[h for h in ids if h!=g])
banned = {groups[n] for n in test if number(n) in (205,221,225)}
report('omit_groups_March13',[h for h in ids if h not in banned])
assert out[0]['score']==614 and out[-2]['score']==144
with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
    writer = csv.DictWriter(f,fieldnames=out[0],lineterminator='\n')
    writer.writeheader()
    writer.writerows(out)
