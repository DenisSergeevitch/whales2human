"""Fixed-grid conditional worksheet counting with one peak-height rule."""
from collections import Counter
import csv
from hashlib import file_digest
from pathlib import Path
import re
import sys

import numpy as np
from scipy.signal import butter, find_peaks, sosfiltfilt
import soundfile as sf
import xlrd


root = Path(sys.argv[1])
here = Path(__file__).resolve().parent
manifest = {}
for k in ('paired-opening','inputs','may-audio'):
    for line in (here/(k+'.sha256')).read_text().splitlines():
        if line.strip():
            digest,name = line.split(maxsplit=1)
            if name.startswith(('S04/','Remote/')):
                manifest[name] = digest

march = {70:1,86:2,104:3,109:4,116:4,157:7,184:10,192:10,205:13,221:13,225:13,232:15}


def group(name):
    if name.startswith("sw"):
        return "2018-05-20" if name.startswith("sw140") else "2018-05-23"
    if name=="CETI22-027":
        return "2022-07-09"
    if name[-1].isdigit() and int(name[-3:]) in march:
        return f"2023-03-{march[int(name[-3:])]:02}"
    return re.sub("[a-z]$","",name)


def inputs(panel):
    remote = panel=='Remote'
    ext = 'wav' if remote else 'flac'
    seen = set()
    for name in sorted(manifest):
        if not name.startswith(panel+'/') or not name.endswith('.xls'):
            continue
        with (root/name).open('rb') as f:
            if file_digest(f,'sha256').hexdigest()!=manifest[name]:
                raise ValueError(name)
        stem = Path(name).stem
        path, = [k for k in manifest if k.lower()==f'{panel}/{stem}.{ext}'.lower()]
        assert manifest[path] not in seen
        seen.add(manifest[path])
        sheet = xlrd.open_workbook(str(root/name)).sheet_by_index(0)
        with sf.SoundFile(root/path) as f:
            fs = f.samplerate
            assert fs==(96000 if remote else 60000) and f.subtype=='PCM_16'
            rows = {tuple(round(v*fs) for v in sheet.row_values(i)[0 if remote else 4:]
                          if isinstance(v,(int,float))) for i in range(0 if remote else 1,sheet.nrows)}
            marks = np.array(sorted(q for row in rows for q in row),int)
            assert all((marks>=0)&(marks<len(f)))
            seconds = len(f)//fs
            ids = np.searchsorted(marks,np.arange(seconds+1)*fs)
            n = np.diff(ids)
            audit.append(dict(panel=panel,file=stem,day=group(stem),seconds=seconds,
                              empty=int((n==0).sum()),large=int((n>12).sum()),
                              large_marks=int(n[n>12].sum()),tail_samples=len(f)%fs,
                              tail_marks=len(marks)-ids[-1],eligible=int(((n>0)&(n<=12)).sum())))
            sos = butter(4,[3000,20000],fs=fs,btype='bandpass',output='sos')
            for j in np.flatnonzero((n>0)&(n<=12)):
                t = marks[ids[j]:ids[j+1]]-j*fs
                yield dict(panel=panel,file=stem,day=group(stem),second=j),t,f,sos
    assert len(seen)==(33 if remote else 27)


def detect(f,sos,j):
    fs = f.samplerate
    margin = fs//50
    start,end = j*fs-margin,(j+1)*fs+margin
    lo,hi = max(start,0),min(end,len(f))
    f.seek(int(lo))
    audio = f.read(int(hi-lo),always_2d=True)[:,0]
    x = np.pad(audio,(lo-start,end-hi),mode='reflect')
    assert len(x)==fs+2*margin
    z = abs(sosfiltfilt(sos,x))
    peaks = find_peaks(z)[0]
    peaks = peaks[(peaks>=margin)&(peaks<fs+margin)]
    picks = []
    for p in peaks[np.argsort(-z[peaks],kind='stable')]:
        if all(abs(p-q)>fs//100 for q in picks):
            picks.append(p)
            if len(picks)==13:
                break
    h = z[np.array(picks,int)]
    gaps = np.zeros(12)
    good = np.flatnonzero(h[1:]>0)
    gaps[good] = np.log(h[good]/h[good+1])
    flag = int(abs(x[margin:-margin]).max()>=.999)
    return int(gaps.argmax()+1),np.array(picks,int)-margin,h,flag


def string(a):
    return ' '.join(map(str,a))


def measure(meta,t,f,sos):
    k,p,h,clip = detect(f,sos,meta['second'])
    return dict(**meta,count=len(t),close=int(any(np.diff(t)<=f.samplerate//100)),
                tied=int(any(np.diff(t)==0)),clip=clip,short=int(len(p)<13),
                targets=string(t),picks=string(p),heights=string(h),gap=k)


def score(rows):
    for panel in ('Remote','S04'):
        train = [r['count'] for r in rows if r['panel']!=panel]
        hist = Counter(train)
        mode = min(hist,key=lambda k:-hist[k])
        median = np.median(train)
        assert median==int(median)
        for r in rows:
            if r['panel']!=panel:
                continue
            r.update(mode=mode,median=int(median))
            times = np.fromstring(r['targets'],sep=' ',dtype=int)
            picks = np.fromstring(r['picks'],sep=' ',dtype=int)
            tol = 192 if panel=='Remote' else 120
            for key in ('gap','mode','median'):
                k = r[key]
                exact = k==len(times)
                full = exact and k<=len(picks) and all(abs(np.sort(picks[:k])-times)<=tol)
                r[key+'_exact'] = int(exact)
                r[key+'_full'] = int(full)
                r[key+'_error'] = abs(k-len(times))


def summarize(rows):
    for panel in ('Remote','S04'):
        data = [r for r in rows if r['panel']==panel]
        subsets = [('all','',data)]
        for attr in ('file','day','count','close','tied','clip'):
            for value in sorted({r[attr] for r in data}):
                subsets.append((attr,value,[r for r in data if r[attr]==value]))
                if attr=='day':
                    subsets.append(('drop_day',value,[r for r in data if r[attr]!=value]))
        for scope,key,subset in subsets:
            for model in ('gap','mode','median'):
                n = len(subset)
                exact = sum(r[model+'_exact'] for r in subset)
                full = sum(r[model+'_full'] for r in subset)
                err = sum(r[model+'_error'] for r in subset)
                yield dict(panel=panel,scope=scope,key=key,model=model,n=n,exact=exact,
                           full=full,count_only=exact-full,absolute_error=err,accuracy=exact/n,mae=err/n)


def save(kind,rows):
    with (here/f'id-gapcount-{kind}.csv').open('w') as f:
        writer = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


audit = []
rows = [measure(*args) for panel in ('Remote','S04') for args in inputs(panel)]
assert Counter(r['panel'] for r in rows)=={'Remote':1510,'S04':1147}
score(rows)
save('coverage',audit)
save('decisions',rows)
save('summary',list(summarize(rows)))
