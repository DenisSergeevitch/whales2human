"""Agreement on strict detections. Adapted from #3292 and #3306."""
from collections import Counter
import csv
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
import numpy as np
from scipy.cluster.hierarchy import linkage
from scipy.spatial.distance import cdist
from scipy.signal import butter,sosfiltfilt,resample_poly
import soundfile as sf
import xlrd
fs = 96000
sos = butter(4,[2000,24000],fs=fs,btype='bandpass',output='sos')


def detect(y,mult,radius):
    scales = []
    for i in range(0,len(y),9600):
        z = y[i:i+9600]
        scales.append(mult*max(1e-12,np.median(abs(z-np.median(z)))/.67448975))
    a = abs(y)
    peaks = np.flatnonzero((a[1:-1]>a[:-2]) & (a[1:-1]>=a[2:]))+1
    peaks = peaks[a[peaks]>=np.asarray(scales)[peaks//9600]]
    blocked = np.zeros(len(y),bool)
    result = []
    for p in peaks[np.argsort(-a[peaks],kind='stable')]:
        if not blocked[p]:
            result.append(p)
            blocked[max(0,p-radius):p+radius+1]=True
    result = np.sort(np.array(result,dtype=int))
    assert np.all(np.diff(result)>radius)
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


def proposals(y,t,x):
    gap = [v for v in np.split(np.arange(len(t)),np.flatnonzero(np.diff(t)>52800)+1) if len(v)]
    modes = ("inclusive","veto") if x is not None else ("inclusive",)
    out = {(mode,m):[] for mode in modes for m in ('gap','spectrum','level')}
    counts = {key:Counter() for key in out}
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
        for method in ('gap','spectrum','level'):
            mask = partition(features[method]) if method in features else None
            clipped = False
            if mask is not None and x is not None:
                native = [round(p*5/8) for p in loc]
                clipped = any(c<30 or c+90>len(x) or np.max(abs(x[c-30:c+90]))>=.999
                              for c in native)
            for mode in modes:
                key = mode,method
                accept = mask is not None and (mode=='inclusive' or not clipped)
                counts[key].update(proposals=int(mask is not None),clipped=int(clipped),
                                   accepted=int(accept))
                out[key].extend([ix[mask],ix[~mask]] if accept else [ix])
    for calls in out.values():
        assert sorted(j for v in calls for j in v)==list(range(len(t)))
    return out,counts


def references(path,may):
    sh = xlrd.open_workbook(str(path)).sheet_by_index(0)
    rows = []
    for i in range(int(may),sh.nrows):
        v = sorted(x for x in sh.row_values(i)[4 if may else 0:] if isinstance(x,float))
        if len(v)>=2:
            rows.append(v)
    times,look = [],{}
    for t in sorted({s for v in rows for s in v}):
        if not times or t-times[-1]>=.0005:
            times.append(t)
        look[t]=len(times)-1
    return np.rint(np.asarray(times)*fs).astype(int), [frozenset(look[s] for s in v) for v in rows]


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


def audit(outputs,truth):
    sets = {method:{frozenset(a) for a in calls} for method,calls in outputs.items()}
    multi = {m:{k for k in v if len(k)>=2} for m,v in sets.items()}
    parents = multi['level'] & multi['gap']
    children = multi['level'] - parents
    classes = {'all':multi['level'],'parent':parents,'child':children,
               'small_parent':{p for p in parents if len(p)<8},
               'large_parent':{p for p in parents if len(p)>=8}}
    # Reconstruct partitions from detection ownership, without proposal equality lookup.
    per_method = {}
    for method in ('level','spectrum'):
        owner = {j:i for i,a in enumerate(outputs[method]) for j in a}
        per_method[method] = owner
    confirmed = set()
    for ix in outputs['gap']:
        if len(ix)<2:
            continue
        parts = []
        for m in ('level','spectrum'):
            keys = defaultdict(set)
            for i in ix:
                keys[per_method[m][i]].add(i)
            parts.append({frozenset(v) for v in keys.values()})
        if parts[0]==parts[1]:
            confirmed.update(parts[0])
    assert confirmed==multi['level'] & multi['spectrum']
    assert classes['small_parent']<=confirmed

    result = {}
    for name,pool in classes.items():
        keep = pool & confirmed
        hits = pool & truth.keys()
        right = keep & hits
        result[name] = Counter(rms=len(pool),rms_hits=len(hits),kept=len(keep),
                               hits=len(right),lost_hits=len(hits-right),
                               rms_rows=sum(truth[k] for k in hits),
                               kept_rows=sum(truth[k] for k in right))
    for cut in children:
        host = next(p for p in sets['gap'] if cut<=p)
        other = host-cut
        assert other in children and (cut in confirmed)==(other in confirmed)
        if min(cut)<min(other):
            both = cut in truth and other in truth
            result['child']['cuts']+=1
            result['child']['both']+=int(both)
            if cut in confirmed:
                result['child']['kept_cuts']+=1
                result['child']['kept_both']+=int(both)
    for m in ('gap','spectrum'):
        result[m]=Counter(proposed=len(multi[m]),hits=len(multi[m]&truth.keys()))
    return result


def process(files,may):
    if may:
        x,rate = sf.read(files['.flac'])
        assert rate==60000 and x.ndim==1 and sf.info(files['.flac']).subtype=='PCM_16'
        y = sosfiltfilt(sos,resample_poly(x,8,5))
    else:
        audio,rate = sf.read(files['.WAV'],always_2d=True)
        assert rate==96000
        y = sosfiltfilt(sos,np.ascontiguousarray(audio[:,0]))
        x=None
        del audio
    peaks = detect(y,24,960)
    grouped,_ = proposals(y,peaks,x)
    marks,rows = references(files['.xls'],may)
    match = align(peaks,marks)
    truth = Counter(frozenset(match[j] for j in v) for v in rows if v<=match.keys())
    return {mode:audit({m:a for (kind,m),a in grouped.items() if mode==kind},truth)
            for mode in sorted({k for k,m in grouped})}


def ratio(a,b):
    return round(a/b,6) if b else ''


expected = {('Remote','inclusive'):(33,575,81,657,118,866),
            ('S04','inclusive'):(6,732,20,813,137,1224),
            ('S04','veto'):(6,732,15,789,79,1030)}
out=[]
for dataset in ('Remote','S04'):
    records = [(label,process(files,dataset=='S04')) for label,files in inventory(dataset)]
    panels = {'all':records}
    for label in sorted(set(k for k,_ in records)):
        panels[label]=[(k,c) for k,c in records if k==label]
    if dataset=='Remote':
        panels['omit_March13']=[(k,c) for k,c in records if not {'205','221','225'} & set(k.split('+'))]
    for label,subset in panels.items():
        for mode in records[0][1]:
            stats = defaultdict(Counter)
            for _,r in subset:
                for k,v in r[mode].items():
                    stats[k].update(v)
            if label=='all':
                gap,spec,total = [stats[m] for m in ('gap','spectrum','all')]
                assert (gap['hits'],gap['proposed'],spec['hits'],spec['proposed'],
                        total['rms_hits'],total['rms'])==expected[dataset,mode]
            for k in ('rms','rms_hits','kept','hits','lost_hits','rms_rows','kept_rows'):
                assert stats['all'][k]==stats['parent'][k]+stats['child'][k]
                assert stats['parent'][k]==stats['small_parent'][k]+stats['large_parent'][k]
            for part in ('all','parent','small_parent','large_parent','child'):
                c = stats[part]
                out.append(dict(dataset=dataset,panel=label,mode=mode,part=part,**c,
                    rms_precision=ratio(c['rms_hits'],c['rms']),
                    precision=ratio(c['hits'],c['kept']),
                    coverage=ratio(c['kept'],c['rms']),
                    hit_retention=ratio(c['hits'],c['rms_hits'])))
                for k in ('cuts','both','kept_cuts','kept_both'):
                    out[-1][k]=c[k] if part=='child' else ''
with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=out[0],lineterminator='\n')
    writer.writeheader()
    writer.writerows(out)
