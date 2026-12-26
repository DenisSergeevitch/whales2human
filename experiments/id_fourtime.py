"""Cross-panel timing for two-level peak pairs."""
from collections import Counter, defaultdict
import csv
from hashlib import file_digest
from pathlib import Path
import sys

import numpy as np
import xlrd
from scipy.optimize import minimize
from scipy.special import expit
import soundfile as sf
from scipy.signal import butter, find_peaks, sosfiltfilt


here = Path(__file__).resolve().parent
root,table = map(Path,sys.argv[1:])
manifest = {}
for k in ('paired-opening','inputs','may-audio'):
    for line in (here/(k+'.sha256')).read_text().splitlines():
        if line.strip():
            digest,name = line.split(maxsplit=1)
            manifest[name] = digest


def checked(path,digest):
    with path.open('rb') as f:
        if file_digest(f,'sha256').hexdigest()!=digest:
            raise ValueError(path)
    return path


def rows_for_file(panel,name,fs):
    rel = f'{panel}/{name}.xls'
    sheet = xlrd.open_workbook(str(checked(root/rel,manifest[rel]))).sheet_by_index(0)
    by_second = defaultdict(list)
    seen = set()
    for i in range(int(panel=='S04'),sheet.nrows):
        times = tuple(round(v*fs) for v in sheet.row_values(i)[4*int(panel=='S04'):]
                      if isinstance(v,(int,float)))
        if times in seen:
            continue
        seen.add(times)
        for t in times:
            by_second[t//fs].append((t%fs,i+1))
    return by_second


def lookup(path,digest):
    with checked(path,digest).open() as f:
        return {(r['file'],r['second']):r for r in csv.DictReader(f)}







def offer(r,fs,data):
    b = int(r['raw_slots'])
    indices = [0,1,b-2,b-1]
    h = np.log(np.array(data['heights'].split(),float))[indices]
    picks = np.array(data['picks'].split(),int)[indices]
    a1,a2 = sorted(picks[:2])
    b1,b2 = sorted(picks[2:])
    overlap = max(0,min(a2,b2)-max(a1,b1))/(max(a2,b2)-min(a1,b1))
    return dict(panel=r['panel'],file=r['file'],day=r['day'],second=int(r['second']),
                slots=b,picks=' '.join(map(str,picks)),strong=h[0]-h[1],gap=h[1]-h[2],
                weak=h[2]-h[3],log_strong=np.log((a2-a1)/fs),
                log_weak=np.log((b2-b1)/fs),overlap=overlap)


def score(case,fs,marks):
    positions = list(map(int,case['picks'].split()))
    assert min(np.diff(sorted(positions)))>fs//100
    labels = []
    for p in positions:
        nearby = sorted((abs(p-t),label) for t,label in marks if abs(p-t)<=fs//500)
        labels.append(nearby[0][1] if nearby and (len(nearby)==1 or nearby[0][0]<nearby[1][0]) else None)
    rows = len({label for _,label in marks})
    if rows!=2:
        outcome = 'count'
    elif None in labels:
        outcome = 'unclean'
    elif sorted(Counter(labels).values())!=[2,2]:
        outcome = 'imbalance'
    elif labels[0]!=labels[1]:
        outcome = 'wrong'
    else:
        outcome = 'exact'
    return dict(**case,labels=' '.join(str(v) for v in labels),rows=rows,outcome=outcome)


def peaks(f,sos,j):
    fs = f.samplerate
    margin = fs//50
    start,end = j*fs-margin,(j+1)*fs+margin
    lo,hi = max(start,0),min(end,len(f))
    f.seek(lo)
    audio = f.read(hi-lo,always_2d=True)[:,0]
    x = np.pad(audio,(lo-start,end-hi),mode='reflect')
    z = abs(sosfiltfilt(sos,x))
    candidates = find_peaks(z)[0]
    candidates = candidates[(candidates>=margin)&(candidates<fs+margin)]
    picks = []
    for p in candidates[np.argsort(-z[candidates],kind='stable')]:
        if all(abs(p-q)>fs//100 for q in picks):
            picks.append(p)
            if len(picks)==13:
                break
    h = z[picks]
    assert len(h)==13 and min(h)>0
    gaps = np.log(h[:-1]/h[1:])
    return dict(picks=' '.join(map(str,np.array(picks)-margin)),
                heights=' '.join(map(str,h)),gap=int(gaps.argmax())+1,
                log_gap=float(gaps.max()))


def collect():
    groups = defaultdict(list)
    for r in lookup(table,'f1133b9a77113f6c3585f52cf85843851008f5b4621aaba29511818c865a4259').values():
        groups[r['panel'],r['file']].append(r)
    for (panel,name),rows in groups.items():

        fs = 96000 if panel=='Remote' else 60000
        ext = 'wav' if panel=='Remote' else 'flac'
        rel, = [k for k in manifest if k.lower()==f'{panel}/{name}.{ext}'.lower()]
        with sf.SoundFile(checked(root/rel,manifest[rel])) as f:
            assert fs==f.samplerate and f.subtype=='PCM_16'
            sos = butter(4,[3000,20000],fs=fs,btype='bandpass',output='sos')
            annotation = rows_for_file(panel,name,fs)
            for r in rows:
                if int(r['raw_slots'])>=4:
                    j = int(r['second'])
                    raw = peaks(f,sos,j)
                    assert int(r['k'])==raw['gap']
                    yield score(offer(r,fs,raw),fs,annotation[j])


def fit(source,test,features):
    X = np.array([[r[k] for k in features] for r in source])
    y = np.array([r['outcome']=='exact' for r in source],float)
    mean,sd = X.mean(axis=0),X.std(axis=0)
    sd[sd==0] = 1
    design = np.column_stack([np.ones(len(X)),(X-mean)/sd])

    def loss(b):
        z = design@b
        return (np.logaddexp(0,z).sum()-y@z+.5*b[1:]@b[1:],
                design.T@(expit(z)-y)+np.r_[0,b[1:]])

    result = minimize(loss,np.zeros(design.shape[1]),method='BFGS',jac=True,tol=1e-8)
    assert abs(result.jac).max()<1e-5
    T = np.array([[r[k] for k in features] for r in test])
    return expit(result.x[0]+((T-mean)/sd)@result.x[1:])


def predictions(data):
    for panel in ['Remote','S04']:
        test = [r for r in data if r['panel']==panel]
        source = [r for r in data if r['panel']!=panel]
        base = ['strong','gap','weak']
        p = fit(source,test,base)
        q = fit(source,test,base+['log_strong','log_weak','overlap'])
        prior = sum(r['outcome']=='exact' for r in source)/len(source)
        by_file = defaultdict(list)
        for r,u,v in zip(test,p,q,strict=True):
            r.update(prior=prior,levels=u,timing=v,exact=int(r['outcome']=='exact'))
            by_file[r['file']].append(r)
        for sub in by_file.values():
            for key in ['gap','levels','timing']:
                ranked = sorted(sub,key=lambda t:(-t[key],t['second']))
                for i,t in enumerate(ranked):
                    t[key+'_issue'] = int(i<(len(sub)+1)//2)
        yield from test


def summarize(rows):
    for panel in ['Remote','S04']:
        data = [r for r in rows if r['panel']==panel]
        subsets = [('all','',data)]
        for attr in ['file','day']:
            for key in sorted({r[attr] for r in data}):
                subsets.append((attr,key,[r for r in data if r[attr]==key]))
                if attr=='day':
                    subsets.append(('drop_day',key,[r for r in data if r[attr]!=key]))
        for scope,key,sub in subsets:
            ntrue = sum(r['exact'] for r in sub)
            out = dict(panel=panel,scope=scope,key=key,n=len(sub),positives=ntrue)
            for model in ['prior','levels','timing']:
                out[model+'_brier'] = np.mean([(r[model]-r['exact'])**2 for r in sub])
            for model in ['gap','levels','timing']:
                issued = [r for r in sub if r[model+'_issue']]
                exact = sum(r['exact'] for r in issued)
                out.update({model+'_issued':len(issued),model+'_refused':len(sub)-len(issued),
                            model+'_exact':exact,model+'_false':len(issued)-exact,
                            model+'_missed':ntrue-exact})
            yield out


def save(kind,rows):
    with (here/f'id-fourtime-{kind}.csv').open('w') as f:
        writer = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


rows = list(predictions(list(collect())))
assert len(rows)==419+444
save('seconds',rows)
save('summary',list(summarize(rows)))
