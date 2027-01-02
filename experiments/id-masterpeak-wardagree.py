"""S04 spectrum, RMS and exact split agreement. Adapted from id-bandnull-wards04.py."""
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

folder = Path(sys.argv[1])
files = {}
for key in ('inputs','may-audio'):
    data = subprocess.check_output(['git','show',f'134c8a46e:experiments/{key}.sha256']).decode()
    for line in data.splitlines():
        if 'S04/' in line:
            digest,rel = line.split()
            p = folder/Path(rel).name
            assert sha256(p.read_bytes()).hexdigest()==digest
            files.setdefault(p.stem,{})[p.suffix]=p
assert len(files)==27
assert not {'sw140b_Coda_'+i for i in ('19','21','26')}.intersection(files)

# Same split as id-bandnull-remotesplit.py, with a record of the peak indices.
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


def process(pair,method):
    x,fs = sf.read(pair['.flac'])
    assert fs==60000 and x.ndim==1 and sf.info(pair['.flac']).subtype=='PCM_16'
    y = sosfiltfilt(sos,resample_poly(x,8,5))
    sh = xlrd.open_workbook(str(pair['.xls'])).sheet_by_index(0)
    rows = []
    audit = Counter(files=1)
    for k in range(1,sh.nrows):
        v = sh.row_values(k)
        marks = [a for a in v[4:] if isinstance(a,float)]
        if len(marks)<2:
            audit['short_rows']+=1
            continue
        audit['size_mismatch']+=int(v[0]!=len(marks))
        audit['marks']+=len(marks)
        audit['outside']+=sum(not 0<=t<len(x)/fs for t in marks)
        rows.append(marks)
    times,lookup = [],{}
    for t in sorted({s for row in rows for s in row}):
        if not times or t-times[-1]>=.0005:
            times.append(t)
        lookup[t]=len(times)-1
    truth = Counter(frozenset(lookup[t] for t in r) for r in rows)
    times = np.asarray(times)
    groups = np.split(np.arange(len(times)),np.flatnonzero(np.diff(times)>.55)+1)
    audit.update(rows=len(rows),unique=len(truth),pooled=len(times),groups=len(groups))
    panels = {k:(Counter(),[],set(),np.zeros(999,dtype=int)) for k in ('inclusive','veto')}
    for ix in groups:
        if not len(ix):
            continue
        key = frozenset(ix)
        peaks = []
        if method == 'agreement':
            reason,labels = split(times[ix],y,peaks,'spectrum')
            other_peaks = []
            other,alternative = split(times[ix],y,other_peaks,'level')
            if labels is None or alternative is None:
                reason,labels = 'unpaired',None
            else:
                assert peaks == other_peaks
                if not (np.array_equal(labels,alternative) or np.array_equal(labels,~alternative)):
                    reason,labels = 'disagree',None
        else:
            reason,labels = split(times[ix],y,peaks,method)
        audit[reason]+=1
        clipped = False
        if labels is not None:
            native = [round(p*5/8) for p in peaks]
            assert min(native)>=30 and max(native)+90<=len(x)
            clipped = any(np.max(abs(x[c-30:c+90]))>=.999 for c in native)
            audit['clipped_proposals']+=int(clipped)
            children = [frozenset(ix[z]) for z in (labels,~labels)]
            shuffle = np.zeros(999,dtype=int)
            for j in range(999):
                mask = rng.permutation(labels)
                shuffle[j] = truth[frozenset(ix[mask])]+truth[frozenset(ix[~mask])]
        audit['gap']+=truth[key]
        audit['gap_unique']+=int(key in truth)
        audit['gap_multi']+=int(len(key)>1)
        audit['gap_hits']+=int(len(key)>1 and key in truth)
        for mode,(c,pred,torn,null) in panels.items():
            if labels is None or (mode=='veto' and clipped):
                pred.append(key)
                null+=truth[key]
                continue
            c['accepted']+=1
            c['broken_exact']+=int(key in truth)
            c['lost']+=truth[key]
            c['gain']+=sum(truth[a] for a in children)
            c['neither']+=int(all(a not in truth for a in children))
            c['both']+=int(all(a in truth for a in children))
            torn.update(row for row in truth if all(row & a for a in children))
            pred.extend(children)
            null+=shuffle
    result = {}
    for mode,(c,pred,torn,null) in panels.items():
        assert sorted(i for p in pred for i in p)==list(range(len(times)))
        # Recount damage from group assignments without using the child summaries.
        before = {i:j for j,ix in enumerate(groups) for i in ix}
        after = {i:j for j,ix in enumerate(pred) for i in ix}
        assert torn=={r for r in truth if len({after[i] for i in r})>len({before[i] for i in r})}
        originals = set(map(frozenset,groups))
        assert c['broken_exact']==len((originals & set(truth))-set(pred))
        c['torn_rows']=sum(truth[row] for row in torn)
        c['score']=sum(truth[p] for p in pred)
        assert c['score']==audit['gap']+c['gain']-c['lost']
        c['distinct_hits']=len(set(pred).intersection(truth))
        c['multi']=sum(len(p)>1 for p in pred)
        c['hits']=sum(len(p)>1 and p in truth for p in pred)
        result[mode]=(audit+c,null)
    return result


sos = butter(4,[2000,24000],fs=96000,btype='bandpass',output='sos')
days = {'sw140':'2018-05-20','sw143':'2018-05-23'}
out = []
for method in ('spectrum','level','agreement'):
    rng = np.random.default_rng(3276)
    records = [(days[n[:5]],process(pair,method)) for n,pair in sorted(files.items())]
    columns = ('files rows short_rows size_mismatch marks outside pooled unique groups small repeat incomplete zero size weak unpaired disagree split '
               'clipped_proposals accepted broken_exact neither both torn_rows gap gain lost score gap_unique distinct_hits '
               'gap_multi gap_hits multi hits').split()
    for mode in ('inclusive','veto'):
        for day in ['all',*days.values()]:
            counter = Counter()
            null = np.zeros(999,dtype=int)
            for d,r in records:
                if day=='all' or d==day:
                    counter.update(r[mode][0])
                    null+=r[mode][1]
            assert counter['groups']==sum(counter[k] for k in ('small','repeat','incomplete','zero','size','weak','unpaired','disagree','split'))
            n = counter['accepted']
            out.append(dict(method=method,abstained=counter['groups']-n,
                            both_precision=counter['both']/n if n else '',
                            output_precision=counter['hits']/counter['multi'],mode=mode,day=day,**{k:counter[k] for k in columns},
                            null_mean=null.mean(),null_min=null.min(),null_max=null.max(),
                            null_ge=int((null>=counter['score']).sum())))
with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
    writer = csv.DictWriter(f,fieldnames=out[0],lineterminator='\n')
    writer.writeheader()
    writer.writerows(out)
