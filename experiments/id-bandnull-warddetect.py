"""Full released Remote files. Annotations enter only after grouping."""
from collections import Counter,defaultdict
import csv
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
import numpy as np
from scipy.cluster.hierarchy import linkage
from scipy.spatial.distance import cdist
from scipy.signal import butter,sosfiltfilt
import soundfile as sf
import xlrd

folder = Path(sys.argv[1])
manifest = subprocess.check_output(['git','show','134c8a46e:experiments/paired-opening.sha256']).decode()
checks = {Path(p).name:h for h,p in (s.split() for s in manifest.splitlines() if 'Remote/' in s)}
assert len(checks)==66

def number(n):
    return int(n.split('-')[1].rstrip('bc'))

names = sorted((Path(p).stem for p in checks if p.endswith('.xls')),key=lambda s:(s[:6],number(s),s))
groups = {}
g = -1
for i,n in enumerate(names):
    if not i or n[:6]!=names[i-1][:6] or number(n)-number(names[i-1])>3:
        g+=1
    if g%2:
        groups[n]=g
assert len(groups)==18 and len(set(groups.values()))==9
fs = 96000
sos = butter(4,[2000,24000],fs=fs,btype='bandpass',output='sos')


def detect(y):
    scales = []
    for i in range(0,len(y),9600):
        z = y[i:i+9600]
        scales.append(8*max(1e-12,np.median(abs(z-np.median(z)))/.67448975))
    a = abs(y)
    peaks = np.flatnonzero((a[1:-1]>a[:-2]) & (a[1:-1]>=a[2:]))+1
    peaks = peaks[a[peaks]>=np.asarray(scales)[peaks//9600]]
    blocked = np.zeros(len(y),bool)
    result = []
    for p in peaks[np.argsort(-a[peaks],kind='stable')]:
        if not blocked[p]:
            result.append(p)
            blocked[max(0,p-576):p+577]=True
    result = np.sort(np.array(result,dtype=int))
    assert np.all(np.diff(result)>576)
    return result


def partition(x):
    # The last Ward merge joins the two children. Compute silhouettes in chunks.
    n = len(x)
    tree = linkage(x,method='ward')
    take = np.zeros(n,dtype=bool)
    pending = [int(tree[-1,0])]
    while pending:
        j = pending.pop()
        if j<n:
            take[j] = True
        else:
            pending.extend(tree[j-n,:2].astype(int))
    if min(take.sum(),(~take).sum())<3:
        return None
    scores = []
    for k in range(0,n,256):
        s = slice(k,k+256)
        d = cdist(x[s],x)
        same = take[s,None]==take
        a = (d*same).sum(axis=1)/(same.sum(axis=1)-1)
        b = (d*~same).sum(axis=1)/(~same).sum(axis=1)
        scores.extend(np.divide(b-a,np.maximum(a,b),out=np.zeros_like(a),where=np.maximum(a,b)>0))
    return take if np.mean(scores)>=.5 else None


def proposals(y,t):
    gap = [v for v in np.split(np.arange(len(t)),np.flatnonzero(np.diff(t)>52800)+1) if len(v)]
    out = {'gap':gap,'spectrum':[],'level':[]}
    for ix in gap:
        features = {}
        if len(ix)>=8:
            loc = []
            for p in t[ix]:
                start = max(0,p-144)
                loc.append(start+np.argmax(abs(y[start:p+145])))
            if min(loc)>=48 and max(loc)+144<=len(y) and len(set(loc))==len(ix):
                w = y[np.array(loc)[:,None]+np.arange(-48,144)]
                f = abs(np.fft.rfft(w*np.hanning(192),axis=1))[:,4:49]
                norm = np.linalg.norm(f,axis=1,keepdims=True)
                rms = np.sqrt(np.mean(w*w,axis=1,keepdims=True))
                if (norm>0).all() and (rms>0).all():
                    features = dict(spectrum=f/norm,level=np.log(rms))
        for method in ('spectrum','level'):
            mask = partition(features[method]) if features else None
            out[method].extend([ix] if mask is None else [ix[mask],ix[~mask]])
    for calls in out.values():
        assert sorted(j for v in calls for j in v)==list(range(len(t)))
    return out


def references(path):
    sh = xlrd.open_workbook(str(path)).sheet_by_index(0)
    rows = []
    for i in range(sh.nrows):
        v = sorted(x for x in sh.row_values(i) if isinstance(x,float))
        if len(v)>=2:
            rows.append(v)
    times,look = [],{}
    for t in sorted({s for v in rows for s in v}):
        if not times or t-times[-1]>=.0005:
            times.append(t)
        look[t]=len(times)-1
    return (np.array(times),
            [frozenset(look[s] for s in v) for v in rows],
            [tuple(round(s*fs) for s in v) for v in rows])


def align(t,marks):
    links = []
    for j,u in enumerate(marks):
        left,right = np.searchsorted(t,[u-192,u+193])
        for k in range(left,right):
            links.append((abs(t[k]-u),k,j))
    match,used = {},set()
    for err,k,j in sorted(links):
        if j not in match and k not in used:
            match[j] = k
            used.add(k)
    # Detection neighborhoods cannot overlap. Independently find the nearest
    # pooled mark to each peak and check the deterministic order at ties.
    second = {}
    for k,j in enumerate(np.searchsorted(marks,t)):
        candidates = [i for i in (j-1,j) if 0<=i<len(marks)]
        if candidates:
            err,i = min((abs(marks[i]-t[k]),i) for i in candidates)
            if err<=192:
                second[i]=k
    assert match==second
    return match


def evaluate(t,calls,path):
    raw,rows,orig = references(path)
    marks = np.rint(raw*fs).astype(int)
    match = align(t,marks)
    complete = [frozenset(match[j] for j in v) for v in rows if v<=match.keys()]
    gapmark = {frozenset(v) for v in np.split(np.arange(len(marks)),np.flatnonzero(np.diff(raw)>.55)+1)}
    base = Counter(files=1,rows=len(rows),unique=len(set(rows)),marks=len(marks),detections=len(t),
                   matched=len(match),complete=len(complete),missed=len(rows)-len(complete),
                   supplied_gap=sum(v in gapmark for v in rows))
    result = {}
    for method,proposals in calls.items():
        c = base.copy()
        sets = {frozenset(v) for v in proposals}
        owner = {j:i for i,v in enumerate(proposals) for j in v}
        c['max_size']=max(map(len,sets),default=0)
        c['groups']=len(sets)
        c['multi']=sum(len(v)>=2 for v in sets)
        c['exact']=sum(v in sets for v in complete)
        c['hits']=sum(len(v)>=2 and v in sets for v in set(complete))
        c['extra']=sum(v not in sets and len({owner[j] for j in v})==1 for v in complete)
        c['fragmented']=len(complete)-c['exact']-c['extra']
        c['gain']=sum(v in sets and v not in gapsets for v in complete) if method!='gap' else 0
        c['lost']=sum(v not in sets and v in gapsets for v in complete) if method!='gap' else 0
        if method=='gap':
            gapsets = sets
        index = defaultdict(list)
        for i,v in enumerate(proposals):
            if len(v)>1:
                index[len(v)].append((i,t[v]))
        issued = set()
        c['local_exact']=0
        for row in orig:
            found = [i for i,v in index[len(row)] if abs(v[0]-row[0])<=192 and np.max(abs(v-row))<=192]
            c['local_exact']+=bool(found)
            issued.update(found)
        c['local_hits']=len(issued)
        result[method]=c
    return result


results = {}
for n in groups:
    for suffix in ('.WAV','.xls'):
        assert sha256((folder/(n+suffix)).read_bytes()).hexdigest()==checks[n+suffix]
    x,rate = sf.read(folder/(n+'.WAV'),always_2d=True)
    assert rate==fs
    y = sosfiltfilt(sos,np.ascontiguousarray(x[:,0]))
    t = detect(y)
    calls = proposals(y,t)
    results[n] = evaluate(t,calls,folder/(n+'.xls'))
    print(n,len(t),max(map(len,calls['gap']),default=0),flush=True)
    del x,y

out = []
def report(label,subset):
    for method in ('gap','spectrum','level'):
        c = Counter()
        for n in subset:
            c.update(results[n][method])
        c['max_size']=max(results[n][method]['max_size'] for n in subset)
        assert c['missed']+c['extra']+c['fragmented']+c['exact']==c['rows']
        out.append(dict(panel=label,method=method,**c))

report('all',groups)
assert out[0]['rows']==925 and out[0]['supplied_gap']==444
for g in sorted(set(groups.values())):
    sub = [n for n in groups if groups[n]==g]
    tag = '+'.join(n.split('-')[1] for n in sub)
    report('only_'+tag,sub)
    report('omit_'+tag,[n for n in groups if n not in sub])
for label,removed in [('March13',{205,221,225}),('shared',{116,184}),
                      ('shared_inferred',{116,184,205,221,225}),
                      ('shared_possible',{116,184,205,221,225,86,104})]:
    banned = {groups[n] for n in groups if number(n) in removed}
    report('omit_groups_'+label,[n for n in groups if groups[n] not in banned])
report('omit_files_three_days',[n for n in groups if number(n) not in (116,181,184,205,221,222,223,224,225)])
with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
    w = csv.DictWriter(f,fieldnames=out[0],lineterminator='\n')
    w.writeheader()
    w.writerows(out)
