"""One recording, two false alternatives, frozen T-2535 eligibility."""
import csv
import sys
import wave
from collections import defaultdict
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
from statistics import mean

import numpy as np
from scipy.signal import resample_poly

here = Path(__file__).parent
root = Path(sys.argv[1])


def read(path, digest):
    assert sha256(path.read_bytes()).hexdigest() == digest
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def write(key, rows):
    with (here / f'id-bandnull-{key}.csv').open('w', newline='') as f:
        out = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


members = read(here/'id-audiopauses-members.csv','e5c1a42662e96ff8bad2c1e6f5718a8db616ec4bab9665c391b0fe4849edb79f')
inventory = read(here/'id-audiochannel-inventory.csv','f6db221f3b334321a44255f4ce21cddf93c45e72bc9466733e59657ed2f91e69')
source = read(root/'S19A/retagged.csv','17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
base = read(here/'id-audiobackground-pairs.csv','2bc531619492b50f95225119734e7c1f348c4eb38352417021db26974d8b6781')
edges = {(int(r['a']), int(r['b'])):r for r in base if r['panel']=='matched'}
assert len(edges)==231 and all(a<b for a,b in edges)
clips = sorted({i for edge in edges for i in edge})
crop = {int(r['clip']): r['group'] for r in members if r['mode']=='possible'}
src = {int(r['clip']):source[int(r['s19a_line'])-2] for r in members}
marks = {int(r['clip']):sorted(set(map(int,r['positions'].split()))) for r in inventory if int(r['clip']) in clips}
manifest = dict(reversed(s.split()) for s in (here/'stereo-caller-label.sha256').read_text().splitlines())
origin, end, clock, spec = {}, {}, {}, {}
for i in clips:
    path = root/f'S07/{i}.wav'
    assert sha256(path.read_bytes()).hexdigest()==manifest[f'S07/{i}.wav']
    assert src[i]['Tag']=='sw061b'
    origin[i] = float(src[i]['TsTo'])-.5
    with wave.open(str(path)) as f:
        assert (f.getframerate(),f.getsampwidth(),f.getnchannels())==(120000,2,2)
        end[i] = origin[i]+f.getnframes()/120000
        x = np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').reshape(-1,2).astype(float)
    y = resample_poly(x,147,400,axis=0)
    t = np.array(marks[i])
    assert len(t)>=4 and min(np.diff(t))>=486
    for p in (0,1):
        clock[i,p] = origin[i]+mean(map(float,t[p::2]))/44100
    for shift in (0,1323):
        windows = t[:,None]-shift+np.arange(-44,44)
        assert windows.min()>=11 and windows.max()<len(y)-11
        power = abs(np.fft.rfft(y[windows]*np.hanning(88)[None,:,None],axis=1))**2
        # The six bands include exactly bins 4 through 39 in groups of six.
        bands = power[:,4:40,:].reshape(len(t),6,6,2).sum(axis=2)
        norm = bands.sum(axis=1,keepdims=True)
        assert np.all(norm>0)
        z = np.log(bands/norm+1e-12)
        for p,ch in product(range(2),repeat=2):
            spec[i,p,ch,shift] = np.median(z[p::2,:,ch],axis=0)
    assert min(abs(u-v+1323) for u in t for v in t)>=110

geometry = []
for (a,b),r in edges.items():
    first,last = sorted((a,b),key=origin.get)
    gap = origin[last]-end[first]
    assert gap>.010 and crop[a]!=crop[b]
    margin = [abs(clock[q,p]-clock[rival,1-p])-abs(clock[q,p]-clock[q,1-p])
              for q,rival in [(a,b),(b,a)] for p in (0,1)]
    geometry.append(dict(a=a,b=b,episode=r['episode'],greedy=r['greedy'],gap_s=round(gap,6),
                         minimum_advantage_s=round(min(margin),6),
                         clock_wins=2*sum(bool(m>.010) for m in margin)))
write('geometry',geometry)

used, triangles = set(), []
for tri in combinations(clips,3):
    links = list(combinations(tri,2))
    if not all(e in edges for e in links):
        continue
    groups = {crop[i] for i in tri}
    episodes = {edges[e]['episode'] for e in links}
    assert len(groups)==3 and len(episodes)==1
    greedy = used.isdisjoint(groups)
    if greedy:
        used.update(groups)
    scores = defaultdict(list)
    for q in tri:
        a,b = [i for i in tri if i!=q]
        for p,ch in product(range(2),repeat=2):
            da,db = [abs(clock[q,p]-clock[i,1-p]) for i in (a,b)]
            if abs(da-db)<=.020:
                continue
            near,far = (a,b) if da<db else (b,a)
            for view,shift in [('pulse',0),('early',1323)]:
                x = spec[q,p,ch,shift]
                u,v = [np.linalg.norm(x-spec[i,1-p,1-ch,shift]) for i in (near,far)]
                scores[view].append(1 if u<v else 0 if u>v else .5)
    assert scores['pulse']
    triangles.append(dict(clips=' '.join(map(str,tri)),episode=episodes.pop(),greedy=int(greedy),
                          n=len(scores['pulse']),**{k:mean(v) for k,v in scores.items()}))
write('triangles',triangles)
summary = []
for flag in (0,1):
    pool = [r for r in triangles if r['greedy']>=flag]
    episodes = sorted({r['episode'] for r in pool})
    for mode,key in [('all','')]+list(product(('episode','omit'),episodes)):
        keep = [e for e in episodes if mode=='all' or (mode=='episode')==(e==key)]
        if not keep:
            continue
        rows = [r for r in pool if r['episode'] in keep]
        rates = {k:mean(mean(r[k] for r in rows if r['episode']==e) for e in keep)
                 for k in ('pulse','early')}
        summary.append(dict(greedy=flag,mode=mode,key=key,episodes=len(keep),triangles=len(rows),
                            n=sum(r['n'] for r in rows),**rates))
write('summary',summary)
