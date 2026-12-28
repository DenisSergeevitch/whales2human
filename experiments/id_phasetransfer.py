"""Frozen #2155 lookup against separately detected stereo peaks near S19A marks."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.signal import butter, find_peaks, resample_poly, sosfiltfilt
import soundfile as sf

here = Path(__file__).resolve().parent
root = None
m = runpy.run_path(str(here/'stereo_caller_label.py'))
joined = clock = None
fs = 48000
sos = butter(4,[3000,20000],fs=fs,btype='bandpass',output='sos')
cuts = {'wave':.2769037594651947,'spectrum':.20457400070136805}
methods = ('wave','spectrum','time')


def components():
    last = -np.inf
    first = []
    for i,r in sorted(joined,key=lambda p:(p[1]['start'],p[0])):
        if r['start']-.5>last:
            first.append((i,r))
        last = max(last,r['start']+r['duration']+.5)
    print('components, first complete',len(first),sum(r['complete'] for _,r in first))
    return [(i,r) for i,r in first if r['complete']]


def detect(z):
    threshold = 8*np.median(abs(z-np.median(z)))/.67448975
    idx = find_peaks(abs(z),height=threshold,distance=fs//20)[0]
    return idx[(idx>=240)&(idx+528<=len(z))]


def crop(i):
    x,f = sf.read(root/'S07'/f'{i}.wav',always_2d=True)
    assert f==120000 and x.shape[1]==2 and np.isfinite(x).all()
    return x


def channels(selected):
    shifts,cc,sds,copies = [],[],[],0
    for i,_ in selected:
        x = crop(i)
        sds.append(np.std(x,axis=0))
        copies += int(np.array_equal(x[:,0],x[:,1]))
        a = x[5:-5,0]-x[5:-5,0].mean()
        b = x[:,1]-x[:,1].mean()
        cross = np.correlate(b,a,'valid')
        shifts.append(int(np.argmax(abs(cross)))-5)
        cc.append(abs(np.corrcoef(x.T)[0,1]))
    print('minimum SD',np.round(np.min(sds,axis=0),7),'exact copies',copies,
          'absolute r min median max',np.round(np.quantile(cc,[0,.5,1]),6),
          'integer native lags',sorted(Counter(shifts).items()))
    if copies or np.min(sds)<=0 or not np.isfinite(cc).all() or np.median(cc)>=.99:
        raise SystemExit('Channel dependence screen failed')


def inputs(i):
    z = sosfiltfilt(sos,resample_poly(crop(i),2,5,axis=0),axis=0)
    return z[:,0],z[:,1],detect(z[:,0]),detect(z[:,1])


def duplicates(selected):
    seen = defaultdict(set)
    for i,_ in selected:
        a,b,ia,ib = inputs(i)
        for z,peaks in ((a,ia),(b,ib)):
            for t in peaks:
                window = z[t-96:t+384]
                if np.ptp(window):
                    seen[sha256(window.tobytes()).digest()].add(i)
    return {i for ids in seen.values() if len(ids)>1 for i in ids}


def unit(x):
    y = x-x.mean(1,keepdims=True)
    n = np.linalg.norm(y,axis=1,keepdims=True)
    return y/np.where(n==0,1,n)


def spectrum(x):
    a = abs(np.fft.rfft((x-x.mean(1,keepdims=True))*np.hanning(480),axis=1))[:,30:201]
    n = np.linalg.norm(a,axis=1,keepdims=True)
    return a/np.where(n==0,1,n)


def distance(a,b,ia,ib):
    x = a[ia[:,None]+np.arange(-96,384)]
    y = b[ib[:,None]+np.arange(-240,528)]
    spec = np.maximum(0,1-spectrum(x)@spectrum(y[:,144:-144]).T)
    q = unit(x)
    wave = np.zeros_like(spec)
    for j,z in enumerate(y):
        bank = unit(np.lib.stride_tricks.sliding_window_view(z,480))
        wave[:,j] = np.clip(1-abs(q@bank.T).max(1),0,1)
    return dict(wave=wave,spectrum=spec,time=abs(ia[:,None]-ib))


def issue(method,d):
    u,v = np.partition(d,1)[:2]
    gap = float((v-u)/v) if v else 0.
    return int(u<v and (u<=144 if method=='time' else gap>cuts[method])),gap


def process(i,row,reverse=False):
    a,b,ia,ib = inputs(i)
    if reverse:
        a,b,ia,ib = b,a,ib,ia
    anchors = [int(round(fs*(.5+t-row['start']))) for t in row['t']
               if np.count_nonzero(abs(clock-t)<=.016)==1]
    queries = []
    for mark in anchors:
        hits = ia[abs(ia-mark)<=96]
        if len(hits)==1:
            queries.append((hits[0],mark))
    support = dict(clip=i,cluster=row['cluster'],marks=len(row['t']),isolated=len(anchors),
                   queries=len(queries),candidates=len(ib),
                   linked=sum(any(abs(ib-mark)<=96) for _,mark in queries))
    if not queries or len(ib)<3:
        return support,[]
    scores = distance(a,b,np.array([q for q,_ in queries]),ib)
    out = []
    for j,(_,mark) in enumerate(queries):
        match = np.flatnonzero(abs(ib-mark)<=96)
        assert len(match)<=1
        target = int(match[0]) if len(match) else None
        for method in methods:
            d = scores[method][j]
            accepted,gap = issue(method,d)
            winner = int(np.argmin(d))
            score,masked = '',''
            if target is not None:
                score = int(d[target]==d.min())/int(sum(d==d.min()))
                if len(ib)>=4:
                    masked = issue(method,np.delete(d,target))[0]
            out.append(dict(clip=i,cluster=row['cluster'],query=j+1,candidates=len(ib),
                            method=method,target='' if target is None else target+1,
                            winner=winner+1,credit=score,gap=gap,issued=accepted,
                            agree=int(accepted and winner==target),masked=masked,
                            matched=float(accepted) if method=='wave' else ''))
    n = sum(r['issued'] for r in out if r['method']=='wave')
    spec = [r for r in out if r['method']=='spectrum']
    gaps = [r['gap'] for r in spec if r['gap']>0]
    k = min(n,len(gaps))
    if k<n:
        print('quota shortfall',i,n-k)
    cut = sorted(gaps,reverse=True)[k-1] if k else np.inf
    share = (k-sum(v>cut for v in gaps))/max(1,gaps.count(cut))
    for r in spec:
        r['matched'] = share if r['gap']==cut else float(r['gap']>cut)
    return support,out


def ratio(a,b):
    return a/b if b else np.nan


def rates(sub):
    linked = [r for r in sub if r['target']!='']
    masked = [r for r in sub if r['masked']!='']
    outside = [r for r in sub if r['target']=='']
    agrees = sum(r['agree'] for r in sub)
    issued = sum(r['issued'] for r in sub)
    false = sum(r['masked'] for r in masked)
    any_out = sum(r['issued'] for r in outside)
    weighted = sum(r['matched'] for r in linked
                   if r['matched']!='' and r['winner']==r['target'])
    counts = [len(sub),len(linked),sum(r['credit'] for r in linked),issued,agrees,
              len(masked),false,len(outside),any_out,weighted if sub[0]['method']!='time' else '-']
    return counts,[ratio(agrees,issued),ratio(agrees,len(linked)),
                   ratio(false,len(masked)),ratio(any_out,len(outside))]


def report(title,group):
    for method in methods:
        sub = [r for r in group if r['method']==method]
        if not sub:
            continue
        counts,pooled = rates(sub)
        clips = sorted({r['clip'] for r in sub})
        by_clip = [rates([r for r in sub if r['clip']==i])[1] for i in clips]
        macro = [np.mean([v for v in col if np.isfinite(v)]) if np.isfinite(col).any() else np.nan
                 for col in zip(*by_clip)]
        print(title,method,len(clips),*counts,np.round(pooled,5),np.round(macro,5))


def main():
    global root, joined, clock
    root = Path(sys.argv[1])
    m['verify'](root)
    rows = m['load_rows'](root/m['S19A_NAME'])
    m['clusters'](rows)
    joined = m['join_clips'](rows)
    clock = np.concatenate([r['t'] for r in rows])
    selected = components()
    channels(selected)
    excluded = duplicates(selected)
    print('shared detections excluded clips',sorted(excluded))
    support,data = [],[]
    for i,r in selected:
        if i not in excluded:
            summary,results = process(i,r)
            support.append(summary)
            data.extend(results)
    print('gallery sizes',sorted(Counter(s['candidates'] for s in support).items()))
    print('minimum candidates, crops, marks, isolated, queries, linked, linked_crops, clusters')
    for minimum in (0,3,4):
        sub = [s for s in support if s['candidates']>=minimum]
        print(minimum,len(sub),*(sum(s[key] for s in sub)
              for key in ('marks','isolated','queries','linked')),
              sum(s['linked']>0 for s in sub),len({s['cluster'] for s in sub if s['linked']}))
    print('method crops queries linked top issued agree maskable masked_issue unlinked outside',
          'matched_agree rates(agreement recovery masked outside) pooled then equal crop')
    report('all',data)
    for c in sorted({s['cluster'] for s in support}):
        report(f'cluster_{c}',[r for r in data if r['cluster']==c])
        report(f'omit_{c}',[r for r in data if r['cluster']!=c])
    for name,group in [('support',support),('decisions',data)]:
        if group:
            with (here/f'id-phasetransfer-{name}.csv').open('w') as f:
                out = csv.DictWriter(f,fieldnames=list(group[0]),lineterminator='\n')
                out.writeheader()
                out.writerows(group)


if __name__=='__main__':
    main()
