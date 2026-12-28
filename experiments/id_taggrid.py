"""Frozen #2262 count rule on covered sw061b seconds."""
from pathlib import Path
from hashlib import sha256
import sys
import numpy as np
from scipy.signal import butter, sosfiltfilt, find_peaks
import soundfile as sf

sys.path.insert(0,str(Path(__file__).parent.resolve()))
from id_taggrid_support import fs, here, load, reconstruct, write

models = ('gap','mode','median')
sos = butter(4,(3000,20000),btype='bandpass',fs=fs,output='sos')


def detect(x):
    z = abs(sosfiltfilt(sos,x))
    peaks = find_peaks(z)[0]
    peaks = peaks[(peaks>=2400)&(peaks<fs+2400)]
    picks = []
    for p in peaks[np.argsort(-z[peaks],kind='stable')]:
        if all(abs(p-q)>1200 for q in picks):
            picks.append(p)
            if len(picks)==13:
                break
    h = z[np.array(picks,int)]
    gaps = np.zeros(12)
    good = np.flatnonzero(h[1:]>0)
    gaps[good] = np.log(h[good]/h[good+1])
    return int(gaps.argmax()+1),np.array(picks,int)-2400,h


def predict(root):
    _, crops, origins, marks, _ = reconstruct(root)
    path = here/'id-taggrid-support.csv'
    if sha256(path.read_bytes()).hexdigest()!='b58060914f43d4fba4f04777fdde086d34575e71aada884c1e144e49c8043db6':
        raise ValueError(path)
    support = load(path)
    assert sorted(crops)==[int(r['second']) for r in support]
    for row in support:
        sec,j = int(row['second']),int(row['clip'])
        assert min(crops[sec])==j
        t = np.array(sorted(offset for offset,_,_ in marks[sec]),dtype=int)
        assert len(t)==int(row['entries'])
        if not int(row['eligible']):
            continue
        x,rate = sf.read(root/'S07'/(row['clip']+'.wav'),start=sec*fs-origins[j]-2400,
                         frames=fs+4800,always_2d=True)
        assert rate==fs and x.shape==(fs+4800,2)
        for channel,y in enumerate(x.T,1):
            k,p,h = detect(y)
            r = dict(row,channel=channel,clipped=int(max(abs(y[2400:-2400]))>=.999),
                     short=int(len(p)<13),picks=' '.join(map(str,p)),heights=' '.join(map(str,h)),
                     gap=k,mode=1,median=3)
            for model in models:
                n = r[model]
                r[model+'_error'] = n-len(t)
                r[model+'_exact'] = int(n==len(t))
                r[model+'_full'] = int(n==len(t) and n<=len(p) and all(abs(np.sort(p[:n])-t)<=240))
            yield r


def summary(rows):
    clusters = sorted({r['cluster'] for r in rows})
    groups = {'all':rows,'complete':[r for r in rows if r['partial']=='0']}
    for field,levels in [('overlap','01'),('cluster',clusters),('entries',map(str,range(1,13)))]:
        for i in levels:
            groups[field+i] = [r for r in rows if r[field]==i]
    for i in clusters:
        groups['omit'+i] = [r for r in rows if r['cluster']!=i]
    for group,data in groups.items():
        for channel in (1,2):
            sub = [r for r in data if r['channel']==channel]
            if not sub:
                continue
            for key in models:
                errors = np.array([r[key+'_error'] for r in sub])
                full = sum(r[key+'_full'] for r in sub)
                exact = sum(errors==0)
                yield dict(group=group,channel=channel,model=key,n=len(sub),exact=exact,
                           full=full,count_only=exact-full,mae=abs(errors).mean(),
                           under=sum(errors<0),over=sum(errors>0),short=sum(r['short'] for r in sub),
                           clipped=sum(r['clipped'] for r in sub))


if __name__=='__main__':
    rows = list(predict(Path(sys.argv[1])))
    write('decisions',rows)
    table = list(summary(rows))
    write('summary',table)
    print(*table[0])
    for r in table:
        if not r['group'].startswith('entries'):
            print(*r.values())
    pairs = list(zip(rows[::2],rows[1::2],strict=True))
    assert len(pairs)==139 and all(a['second']==b['second'] for a,b in pairs)
    print('channel count agreement',sum(a['gap']==b['gap'] for a,b in pairs))
    for key in ('gap_exact','gap_full'):
        print(key,'both, first only, second only, neither',
              *(sum((a[key],b[key])==p for a,b in pairs) for p in [(1,1),(1,0),(0,1),(0,0)]))
