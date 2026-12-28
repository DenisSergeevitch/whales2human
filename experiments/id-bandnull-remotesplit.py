"""One fixed spectral split per complete gap group, with aggregate-only output."""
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

def split(t,y):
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

rng = np.random.default_rng(3276)
sos = butter(4,[2000,24000],fs=96000,btype='bandpass',output='sos')
results = {}
for name,(t,gg,truth) in test.items():
    data,fs = sf.read(folder/(name+'.WAV'),always_2d=True)
    assert fs==96000
    y = sosfiltfilt(sos,data[:,0])
    c = Counter(rows=sum(truth.values()),distinct=len(truth),groups=len(gg))
    null = np.zeros(999,dtype=int)
    predicted = []
    for ix in gg:
        key = frozenset(ix)
        c['gap']+=truth[key]
        c['gap_unique']+=int(key in truth)
        c['gap_multi']+=int(len(ix)>=2)
        c['gap_hits']+=int(len(ix)>=2 and key in truth)
        reason,labels = split(t[ix],y)
        c[reason]+=1
        if labels is None:
            predicted.append(key)
            null+=truth[key]
            continue
        c['lost']+=truth[key]
        c['lost_unique']+=int(key in truth)
        for mask in (labels,~labels):
            child = frozenset(ix[mask])
            predicted.append(child)
            c['gain']+=truth[child]
            c['gain_unique']+=int(child in truth)
        for j in range(len(null)):
            z = rng.permutation(labels)
            null[j]+=truth[frozenset(ix[z])]+truth[frozenset(ix[~z])]
    # Count from the final output sets without gain/loss bookkeeping.
    assert sorted(j for v in predicted for j in v)==list(range(len(t)))
    emitted = set(predicted)
    assert sum(v in emitted for v in truth.elements())==c['gap']+c['gain']-c['lost']
    assert len(emitted.intersection(truth))==c['gap_unique']+c['gain_unique']-c['lost_unique']
    assert sum(len(v)>=2 for v in emitted)==c['gap_multi']+c['split']
    results[name] = c,null

out = []
def report(label,subset):
    c = Counter()
    null = np.zeros(999,dtype=int)
    for name in subset:
        v,x = results[name]
        c.update(v)
        null+=x
    row = dict(panel=label,files=len(subset))
    for k in ('rows','distinct','groups','small','incomplete','repeat','zero','size','weak','split',
              'gap','gain','lost','gap_unique','gain_unique','lost_unique','gap_multi','gap_hits'):
        row[k]=c[k]
    score = c['gap']+c['gain']-c['lost']
    row.update(score=score,unique=c['gap_unique']+c['gain_unique']-c['lost_unique'],
               multi=c['gap_multi']+c['split'],hits=c['gap_hits']+c['gain_unique']-c['lost_unique'],
               null_mean=null.mean(),null_min=null.min(),null_p025=np.quantile(null,.025),
               null_p975=np.quantile(null,.975),null_max=null.max(),null_ge=int((null>=score).sum()))
    assert sum(c[k] for k in ('small','incomplete','repeat','zero','size','weak','split'))==c['groups']
    out.append(row)

report('test',test)
for g in sorted(set(groups[n] for n in test)):
    ids = {n for n in test if groups[n]==g}
    label = '+'.join(sorted(n.split('-')[1] for n in ids))
    report('only_'+label,[n for n in test if n in ids])
    report('omit_'+label,[n for n in test if n not in ids])
for label,removed in [('March13',{205,221,225}),('shared',{116,184}),
                      ('shared_inferred',{116,184,205,221,225}),
                      ('shared_possible',{116,184,205,221,225,86,104})]:
    banned = {groups[n] for n in test if number(n) in removed}
    report('omit_groups_'+label,[n for n in test if groups[n] not in banned])
report('omit_files_three_days',[n for n in test if number(n) not in (116,181,184,205,221,222,223,224,225)])
assert (out[-1]['gap'],out[-1]['rows'])==(163,351)
with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
    writer = csv.DictWriter(f,fieldnames=out[0],lineterminator='\n')
    writer.writeheader()
    writer.writerows(out)
