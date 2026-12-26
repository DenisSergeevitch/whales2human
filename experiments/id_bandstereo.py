"""Cross-channel disjoint-click retrieval using the frozen six-band spectrum."""
import csv
import sys
import wave
from hashlib import sha256
from itertools import product
from pathlib import Path
from statistics import mean

import numpy as np
from scipy.signal import resample_poly

here = Path(__file__).resolve().parent
root = Path(sys.argv[1])


def read(key, digest):
    path = here / ('id-' + key + '.csv')
    assert sha256(path.read_bytes()).hexdigest() == digest
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def write(key, rows):
    with (here / f'id-bandstereo-{key}.csv').open('w', newline='') as f:
        out = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


members = read('audiopauses-members', 'e5c1a42662e96ff8bad2c1e6f5718a8db616ec4bab9665c391b0fe4849edb79f')
inventory = read('audiochannel-inventory', 'f6db221f3b334321a44255f4ce21cddf93c45e72bc9466733e59657ed2f91e69')
prior = read('audiobackground-pairs', '2bc531619492b50f95225119734e7c1f348c4eb38352417021db26974d8b6781')
manifest_path = here / 'stereo-caller-label.sha256'
assert sha256(manifest_path.read_bytes()).hexdigest() == '1511145cda657fe198c5b96239d6ff5cba6b3770441ed182686dc362dab8f383'
manifest = dict(reversed(s.split()) for s in manifest_path.read_text().splitlines())
crop = {r['clip']: r['group'] for r in members if r['mode']=='possible'}
episode = {r['clip']: r['group'] for r in members if r['mode']=='episode'}
centers = {r['clip']: sorted(set(map(int, r['positions'].split()))) for r in inventory
           if r['reason']=='used' and r['day']=='2015-03-02'}
matched = [r for r in prior if r['panel']=='matched']
limited = {(r['a'],r['b']):r for r in prior if r['panel']=='level'}
assert len(matched)==231 and len(limited)==68
clips = sorted({r[k] for r in matched for k in ('a','b')})
lags = np.arange(89,221)
bins = np.flatnonzero(np.diff(lags*10000//44100,prepend=-1))
freq = np.fft.rfftfreq(88,1/44100)
edges = np.arange(2000,20001,3000)
taper = np.hanning(88)
# Cross-check spectral features by direct Fourier sums and explicit masks.
matrix = np.exp(-2j*np.pi*np.outer(np.arange(45),np.arange(88))/88)
masks = np.array([(freq>=lo)&(freq<lo+3000) for lo in edges[:-1]])
assert not np.any(freq==20000)


checks = []

def features(x, times):
    levels, curves, bands, direct = [], [], [], []
    for t in times:
        y = x[t-88:t+353]
        assert len(y)==441
        u = y-y.mean()
        ac = np.correlate(u,u,'full')[440:]
        assert ac[0]>0
        levels.append(10*np.log10(ac[0]/441))
        curves.append(abs(ac[lags])/ac[0])
        v = x[t-44:t+44]*taper
        power = np.histogram(freq,bins=edges,weights=abs(np.fft.rfft(v))**2)[0]
        assert power.sum()>0
        check = masks @ (abs(matrix @ v)**2)
        checks.append(max(abs(check/check.sum()-power/power.sum())))
        direct.append(np.log(check/check.sum()+1e-12))
        bands.append(np.log(power/power.sum()+1e-12))
    profile = np.maximum.reduceat(np.mean(curves,axis=0),bins)
    return np.median(bands,axis=0), profile/np.linalg.norm(profile), mean(levels), np.median(direct,axis=0)


views = {'pulse':0, 'early':1323}
data = {}
for i in clips:
    path = f'S07/{i}.wav'
    assert sha256((root/path).read_bytes()).hexdigest()==manifest[path]
    with wave.open(str(root/path)) as w:
        assert (w.getframerate(),w.getnchannels(),w.getsampwidth())==(120000,2,2)
        pcm = np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').reshape(-1,2)
    waves = resample_poly(pcm.astype(float),147,400,axis=0).T
    assert len(centers[i])>=4 and min(np.diff(centers[i]))>=486
    for ch,p,view in product(range(2), range(2), views):
        data[i,ch,p,view] = features(waves[ch],[t-views[view] for t in centers[i][p::2]])


print("maximum absolute band share discrepancy",max(checks))

def score(i,j,ch,p,view):
    (x,u,h,r),(y,v,m,s),(z,w,n,t) = (data[key] for key in
        ((i,ch,p,view),(i,1-ch,1-p,view),(j,1-ch,1-p,view)))
    assert win(np.linalg.norm(r-t)-np.linalg.norm(r-s))==win(np.linalg.norm(x-z)-np.linalg.norm(x-y))
    return (np.linalg.norm(x-z)-np.linalg.norm(x-y),u@v-u@w,abs(h-n)-abs(h-m),abs(m-n))


def win(x):
    return 1 if x>0 else 0 if x<0 else .5


metrics = ('spectrum','profile','level')
rows = []
for r in matched:
    a,b = r['a'],r['b']
    assert episode[a]==episode[b]==r['episode'] and crop[a]!=crop[b]
    assert len(centers[a])==len(centers[b])
    scores = [{v:score(i,j,ch,p,v) for v in views}
              for (i,j),ch,p in product(((a,b),(b,a)),range(2),range(2))]
    for panel in ('matched','level'):
        keep = [s for s in scores if panel=='matched' or max(s[v][3] for v in views)<=3]
        if not keep:
            assert (a,b) not in limited
            continue
        old = r if panel=='matched' else limited[a,b]
        assert int(old['n'])==len(keep)
        rec = dict(panel=panel,episode=episode[a],a=a,b=b,greedy=int(r['greedy']),n=len(keep))
        for v in views:
            for k,metric in enumerate(metrics):
                key = v+'_'+metric
                rec[key] = mean(win(s[v][k]) for s in keep)
                if k:
                    assert rec[key]==float(old[key])
            rec[v+'_ties'] = sum(int(s[v][0]==0) for s in keep)
        rows.append(rec)
write('pairs',rows)

summary = []
for panel,greedy in product(('matched','level'),range(2)):
    pool = [r for r in rows if r['panel']==panel and r['greedy']>=greedy]
    ids = {r[c] for r in pool for c in ('a','b')}
    if greedy:
        assert len({crop[i] for i in ids})==2*len(pool)
    episodes = sorted({r['episode'] for r in pool})
    for cut,d in [('all',''),*product(('episode','omit'),episodes)]:
        groups = [e for e in episodes if not d or (e==d)==(cut=='episode')]
        sample = [r for r in pool if r['episode'] in groups]
        ids = {r[c] for r in sample for c in ('a','b')}
        rec = dict(panel=panel,greedy=greedy,cut=cut,episode=d,groups=len(groups),pairs=len(sample),
                   clips=len(ids),components=len({crop[i] for i in ids}),directions=sum(r['n'] for r in sample))
        for v in views:
            for metric in metrics:
                key = v+'_'+metric
                rec[key] = mean(mean(r[key] for r in sample if r['episode']==e) for e in groups)
            rec[v+'_ties'] = sum(r[v+'_ties'] for r in sample)
        for k in ('early_spectrum','pulse_level','pulse_profile'):
            rec['minus_'+k] = rec['pulse_spectrum']-rec[k]
        summary.append(rec)
        if cut=='all':
            print(panel,greedy,len(sample),rec['pulse_spectrum'],rec['early_spectrum'])
write('summary',summary)
