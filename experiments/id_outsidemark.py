"""Look for spectral corroboration beyond a proposed singleton's context."""
from collections import defaultdict
import csv
from hashlib import sha256
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.signal import butter, find_peaks, sosfiltfilt
import soundfile as sf
import xlrd

here = Path(__file__).resolve().parent
root = Path(sys.argv[1])
paths = runpy.run_path(str(here/'id_bootstrap.py'))['paths']
methods = ('spectrum','level','activity','nearest')


def isolated(file,remote,fs):
    sheet = xlrd.open_workbook(str(file)).sheet_by_index(0)
    rows = {}
    for j in range(0 if remote else 1,sheet.nrows):
        t = tuple(round(v*fs) for v in sheet.row_values(j)[0 if remote else 4:]
                  if isinstance(v,(int,float)))
        if t:
            rows.setdefault(t,j+1)
    raw = sorted((t,j) for row,j in rows.items() for t in row)
    return [(v,j) for k,(v,j) in enumerate(raw)
            if (k==0 or v-raw[k-1][0]>fs//100)
            and (k==len(raw)-1 or raw[k+1][0]-v>fs//100)]


def external(x,fs,a,b):
    lo,hi = a-round(.62*fs),b+round(.62*fs)
    assert lo>=0 and hi<len(x)
    z = abs(sosfiltfilt(butter(4,[3000,20000],fs=fs,btype='bandpass',output='sos'),x[lo:hi+1]))
    p = find_peaks(z)[0]+lo
    picks = []
    for gap in (a-p,p-b):
        eligible = p[(gap>fs//100)&(gap<=round(.6*fs))]
        selected = []
        for v in eligible[np.argsort(-z[eligible-lo],kind='stable')]:
            if all(abs(v-w)>fs//100 for w in selected):
                selected.append(v)
                if len(selected)==7:
                    break
        if len(selected)!=7:
            return np.array([],dtype=int)
        picks.extend(selected)
    return np.array(picks,dtype=int)


def features(x):
    z = x-x.mean(1,keepdims=True)
    spec = abs(np.fft.rfft(z*np.hanning(x.shape[1]),axis=1))[:,30:201]
    norm = np.linalg.norm(spec,axis=1,keepdims=True)
    level = np.log(np.maximum(1e-12,np.sqrt((z*z).mean(1,keepdims=True))))
    return spec/np.where(norm==0,1,norm),level


def proximity(v):
    # First input is the proposed singleton, followed by its six alternatives.
    d = np.linalg.norm(v[:,None]-v[None,:7],axis=2)
    np.fill_diagonal(d,np.inf)
    radius = np.median(d[1:7,1:7].min(1))
    near = d[7:,0]<d[7:,1:].min(1)
    within = d[7:].min(1)<=radius
    return near&within,within,near,radius


def search(audio,fs,a,b,stamp,others):
    picked = external(audio,fs,a,b)
    idx = np.r_[stamp,others,picked][:,None]+np.arange(-fs//500,fs//125)
    cuts = audio[idx]
    spec,level = features(cuts)
    hit,active,near,radius = proximity(spec)
    result = dict(spectrum=hit,activity=active,nearest=near,level=proximity(level)[0])
    return picked,result,radius,int(np.any(abs(cuts[7:])>=.999))


def collect():
    file = here/'id-outsidemark-support.csv'
    if sha256(file.read_bytes()).hexdigest()!='d743d91203b8518773809209ab01ffecf1a68ed1205b74fd4b043aa3fe1c30da':
        raise ValueError('Unexpected timing audit')
    folder = Path(sys.argv[2]) if len(sys.argv)>2 else here
    table = folder/'id-intruder-decisions.csv'
    if sha256(table.read_bytes()).hexdigest()!='d6454c1e2ae771639e3f0e109b6847aae3229eeaa03a0c63e12ec67a180dafc3':
        raise ValueError('Unexpected substitution table')
    with table.open() as f:
        peaks = {(r['panel'],r['stem'],int(r['start'])):int(r['peak'])
                 for r in csv.DictReader(f) if r['rank']=='1' and r['position']=='4'}
    groups = defaultdict(list)
    with file.open() as f:
        for r in csv.DictReader(f):
            if r['issued']=='1':
                groups[r['panel'],r['stem']].append(r)
    for panel in ('Remote','S04'):
        remote = panel=='Remote'
        for name,files in sorted(paths(root,remote).items()):
            if (panel,name) not in groups:
                continue
            x,fs = sf.read(files['.wav' if remote else '.flac'],always_2d=True)
            marks = isolated(files['.xls'],remote,fs)
            for meta in groups[panel,name]:
                start = int(meta['start'])
                t,ids = zip(*marks[start:start+7])
                a,b = t[0],t[-1]
                if meta['kind']=='natural':
                    pos, = [i for i,j in enumerate(ids) if ids.count(j)==1]
                    stamp = t[pos]
                else:
                    assert meta['kind']=='replacement' and len(set(ids))==1
                    pos = 3
                    stamp = peaks[panel,name,start]
                    assert a < stamp < b
                others = np.delete(t,pos)
                picked,result,radius,clip = search(x[:,0],fs,a,b,stamp,others)
                # Evaluation only. No exterior annotations enter search.
                outside = [(v,j) for v,j in marks if fs//100<max(a-v,v-b)<=round(.6*fs)]
                true_row = ids[pos] if meta['kind']=='natural' else None
                true = [v for v,j in outside if j==true_row]
                assert len(true)==int(meta['same_before'])+int(meta['same_after'])
                witness = np.array([any(abs(p-v)<=round(.002*fs) for v in true) for p in picked],dtype=bool)
                # Export ordinal IDs only, preserving the flank and height order.
                ranks = np.arange(1, len(picked)+1)
                row = dict(panel=panel,stem=name,block=meta['block'],start=start,kind=meta['kind'],
                           internal=int(a<stamp<b),active=int(bool(outside)),radius=radius,
                           clipped=clip,picked=' '.join(map(str,ranks)),witness=int(witness.any()),
                           linked=' '.join(map(str,ranks[witness])))
                for method,match in result.items():
                    row[method] = int(match.any())
                    row[method+'_verified'] = int((match&witness).any())
                    row[method+'_picks'] = ' '.join(map(str,ranks[match]))
                yield row


def summary(label,rows):
    natural = [r for r in rows if r['kind']=='natural']
    changes = [r for r in rows if r['kind']=='replacement']
    values = []
    for key in methods:
        values.extend([sum(r[key] for r in natural),sum(r[key+'_verified'] for r in natural),
                       sum(r[key] for r in changes)])
    print(label,len(natural),len(changes),sum(r['witness'] for r in natural),*values)


data = list(collect())
print('subset natural substitutions witnessed [retained verified substitutes] for',*methods)
for panel in ('Remote','S04'):
    rows = [r for r in data if r['panel']==panel]
    print(panel,'missing flanks',sum(not r['picked'] for r in rows),'clipped',sum(r['clipped'] for r in rows))
    summary('all',rows)
    summary('active',[r for r in rows if r['active']])
    summary('internal',[r for r in rows if r['internal']])
    summary('internal_active',[r for r in rows if r['internal'] and r['active']])
    summary('unclipped',[r for r in rows if not r['clipped']])
    for key in ('stem','block'):
        for name in sorted({r[key] for r in rows}):
            summary(key+' '+name,[r for r in rows if r[key]==name])
            summary('omit '+key+' '+name,[r for r in rows if r[key]!=name])
with (here/'id-outsidemark-decisions.csv').open('w') as f:
    out = csv.DictWriter(f,fieldnames=list(data[0]),lineterminator='\n')
    out.writeheader()
    out.writerows(data)
