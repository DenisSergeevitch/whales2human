"""Structural limits for #3292. Readers and Ward implementation adapted from that study."""
from collections import Counter
import csv
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
import numpy as np
from scipy.cluster.hierarchy import linkage,cut_tree
from scipy.spatial.distance import pdist,squareform
from scipy.signal import butter,sosfiltfilt,resample_poly
import soundfile as sf
import xlrd
def split(t,y,peaks,feature):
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
        peaks.append(p)
        if p<48 or p+144>len(y):
            return 'incomplete',None
        if feature == "level":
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


from collections import defaultdict

root = Path(sys.argv[1])
sos = butter(4,[2000,24000],fs=96000,btype='bandpass',output='sos')


def inventory(dataset):
    files = defaultdict(dict)
    for key in (('paired-opening',) if dataset=='Remote' else ('inputs','may-audio')):
        raw = subprocess.check_output(['git','show',f'134c8a46e:experiments/{key}.sha256'])
        for line in raw.decode().splitlines():
            if dataset+'/' in line:
                digest,rel = line.split()
                p = root/dataset/Path(rel).name
                assert sha256(p.read_bytes()).hexdigest()==digest
                files[p.stem][p.suffix]=p
    if dataset=='S04':
        assert len(files)==27
        for n in sorted(files):
            yield {'sw140':'May20','sw143':'May23'}[n[:5]],files[n]
        return
    assert len(files)==33
    def number(n):
        return int(n.split('-')[1].rstrip('bc'))
    batches = []
    for n in sorted(files,key=lambda n:(n[:6],number(n),n)):
        if not batches or prev[:6]!=n[:6] or number(n)-number(prev)>3:
            batches.append([])
        batches[-1].append(n)
        prev=n
    assert len(batches)==18
    for batch in batches[1::2]:
        for n in batch:
            yield '+'.join(v.split('-')[1] for v in batch),files[n]


def optimum(key,w):
    """Enumerate disjoint listed subsets. Remaining points may form a single filler."""
    rows = list(w)
    best = [0,w[key],w[key]]
    def search(start,available,value,count,legal):
        best[0]=max(best[0],value)
        if len(key)>=8 and legal and (not available or len(available)>=3):
            best[1]=max(best[1],value)
            if count+bool(available)<=2:
                best[2]=max(best[2],value)
        for i in range(start,len(rows)):
            r = rows[i]
            if r<=available:
                search(i+1,available-r,value+w[r],count+1,legal and len(r)>=3)
    search(0,key,0,0,True)
    forced = max((w[r]+w[key-r] for r in rows if 3<=len(r)<=len(key)-3
                  and len(key)>=8),default=0)
    assert best[2]==max(w[key],forced)
    assert sum(w.values())>=best[0]>=best[1]>=best[2]>=w[key]
    return best,forced


def classify(ix,t,x,y,may):
    decisions = {}
    peaks = []
    for method in ('spectrum','level'):
        marks = []
        reason,a = split(t[ix],y,marks,method)
        if a is None:
            decisions[method] = None
        else:
            assert not peaks or peaks==marks
            peaks = marks
            decisions[method] = frozenset(frozenset(ix[z]) for z in (a,~a))
    decisions['agreement'] = decisions['level'] if decisions['level']==decisions['spectrum'] else None
    if may:
        native = [round(p*5/8) for p in peaks]
        assert all(30<=i<=len(x)-90 for i in native)
        clipped = any(np.max(abs(x[i-30:i+90]))>=.999 for i in native)
        decisions.update({m+'_veto':None if clipped else v for m,v in decisions.items()})
    return decisions


def compute(files,may):
    sh = xlrd.open_workbook(str(files['.xls'])).sheet_by_index(0)
    rows = []
    for k in range(int(may),sh.nrows):
        v = [a for a in sh.row_values(k)[4 if may else 0:] if isinstance(a,float)]
        if len(v)>=2:
            rows.append(v)
    times,lookup = [],{}
    for t in sorted({s for row in rows for s in row}):
        if not times or t-times[-1]>=.0005:
            times.append(t)
        lookup[t]=len(times)-1
    truth = Counter(frozenset(lookup[t] for t in r) for r in rows)
    times = np.asarray(times)
    groups = np.split(np.arange(len(times)),np.flatnonzero(np.diff(times)>.55)+1)
    if may:
        x,fs = sf.read(files['.flac'])
        assert fs==60000 and x.ndim==1
        y = sosfiltfilt(sos,resample_poly(x,8,5))
    else:
        x,fs = sf.read(files['.WAV'],always_2d=True)
        assert fs==96000
        y = sosfiltfilt(sos,x[:,0])
    counts = defaultdict(Counter)
    repeated = set().union(*(r for r in truth if truth[r]>1))
    owners = Counter(i for r in truth for i in r)
    shared = {i for i in owners if owners[i]>1}
    for ix in groups:
        key = frozenset(ix)
        decisions = classify(ix,times,x,y,may)
        for mode in ('listed','distinct'):
            w = Counter({r:truth[r] if mode=='listed' else 1 for r in truth if r<=key})
            (free,sized,cap),forced = optimum(key,w)
            c = counts[mode]
            c.update(groups=1,contained=sum(w.values()),free=free,sized=sized,cap=cap,
                     gap=w[key],conflict=sum(w.values())-free,size_loss=free-sized,
                     cut_limit=sized-cap)
            for flag,mask in [('repeat',repeated),('shared',shared)]:
                if key & mask:
                    c[flag+'_groups']+=1
                    c[flag+'_contained']+=sum(w.values())
                    c[flag+'_cap']+=cap
            for m,children in decisions.items():
                actual = w[key] if children is None else sum(w[z] for z in children)
                d = counts[mode,m]
                d['score']+=actual
                d['accepted']+=int(children is not None)
                if children is None:
                    d['abstain']+=cap-actual
                else:
                    assert forced>=actual
                    d['force']+=cap-forced
                    d['choice']+=forced-actual
    for mode,n in [('listed',len(rows)),('distinct',len(truth))]:
        c = counts[mode]
        assignment = {i:j for j,a in enumerate(groups) for i in a}
        boundary = sum((truth[r] if mode=='listed' else 1) for r in truth
                       if len({assignment[i] for i in r})>1)
        assert n==boundary+c['contained']
        c.update(rows=n,boundary=boundary)
    return counts


def save(name,rows):
    with Path(__file__).with_name(Path(__file__).stem+'-'+name+'.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


bounds,methods=[],[]
for dataset in ('Remote','S04'):
    records = [(label,compute(files,dataset=='S04')) for label,files in inventory(dataset)]
    panels = {'all':records}
    for label in sorted(set(k for k,_ in records)):
        panels[label]=[(k,c) for k,c in records if k==label]
    if dataset=='Remote':
        panels['omit_March13']=[(k,c) for k,c in records if not {'205','221','225'} & set(k.split('+'))]
    for label,subset in panels.items():
        stats = defaultdict(Counter)
        for _,record in subset:
            for k,c in record.items():
                stats[k].update(c)
        for mode in ('listed','distinct'):
            info = dict(dataset=dataset,panel=label,weight=mode)
            c = stats[mode]
            keys = ('groups rows boundary contained conflict free size_loss sized cut_limit cap gap '
                    'repeat_groups repeat_contained repeat_cap shared_groups shared_contained shared_cap')
            bounds.append(dict(**info,**{k:c[k] for k in keys.split()}))
            for m in ('spectrum','level','agreement','spectrum_veto','level_veto','agreement_veto'):
                if (mode,m) not in stats:
                    continue
                d = stats[mode,m]
                assert c['cap']==d['score']+d['abstain']+d['force']+d['choice']
                methods.append(dict(**info,method=m,cap=c['cap'],
                                    **{k:d[k] for k in ('accepted','score','abstain','force','choice')}))
            if label=='all' and mode=='listed':
                observed = (c['rows'],c['gap'],*[stats[mode,m]['score'] for m in ('spectrum','level')])
                assert observed==((925,444,614,691) if dataset=='Remote' else (758,350,519,603))
                if dataset=='S04':
                    assert [stats[mode,m]['score'] for m in ('agreement','spectrum_veto','level_veto','agreement_veto')]==[483,415,423,389]
save('bounds',bounds)
save('methods',methods)
