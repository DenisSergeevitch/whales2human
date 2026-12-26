"""Anchor-free channel agreement after strict detection and RMS screening."""
from hashlib import sha256
from pathlib import Path
from collections import Counter, defaultdict
from itertools import combinations
import csv
import sys
import numpy as np
import soundfile as sf

here = Path(__file__).resolve().parent
root = Path(sys.argv[1])
code = Path(sys.argv[2]).read_bytes()
assert sha256(code).hexdigest()=='4db0549fe2c6046b6d36512122398828ec721da251b170c6453508216248f9cb'
parent = {}
exec(compile(code.split(b'\ndef references(')[0],sys.argv[2],'exec'),parent)
manifest = (here/'stereo-caller-label.sha256').read_bytes()
assert sha256(manifest).hexdigest()=='1511145cda657fe198c5b96239d6ff5cba6b3770441ed182686dc362dab8f383'
digests = {k:v for v,k in (s.split() for s in manifest.decode().splitlines())}
clips = range(1204,1423)


support = defaultdict(Counter)

def outputs(x,n,view):
    y = parent['sosfiltfilt'](parent['sos'],parent['resample_poly'](x,4,5))
    t = parent['detect'](y,24,960)
    parts = parent['proposals'](y,t,None)[0]['inclusive','level']
    allsets = {tuple(t[ix]) for ix in parts}
    keep = {v for v in allsets if 4<=len(v)<=7 and v[-1]-v[0]<=192000
            and all(5760<=b-a<=43200 for a,b in zip(v,v[1:]))}
    # Post-score support audit after observing zero screened outputs.
    c = support[n,view]
    c.update(clips=1,peaks=len(t),proposals=len(parts))
    for ix in parts:
        v = t[ix]
        g = np.diff(v)
        count = len(v) in (4,5,6,7)
        short = count and min(g)<5760
        long = count and max(g)>43200
        duration = count and v[-1]-v[0]>192000
        c.update(multi=int(len(v)>1),count=int(count),short_gap=int(short),
                 long_gap=int(long),over_duration=int(duration),
                 count_spacing=int(count and not (short or long)),
                 kept=int(count and not (short or long or duration)))
    assert c['kept']==len(keep)
    return t,allsets,keep


def compare(a,b,s):
    t,parts,p = a
    u,other,q = b
    c = Counter(clips=1,a_peaks=len(t),b_peaks=len(u),a=len(p),b=len(q))
    i = u.searchsorted(t+s-192)
    match = {v:u[k] for v,k in zip(t,i) if k<len(u) and abs(u[k]-v-s)<=192}
    assert len(set(match.values()))==len(match)
    c['matched_peaks'] = len(match)
    def audit(side,keys,proposals,screened,links):
        hits = 0
        for key in keys:
            v = tuple(links.get(k) for k in key)
            if None in v:
                c[side+'_missing'] += 1
            elif v not in proposals:
                c[side+'_regrouped'] += 1
            elif v not in screened:
                c[side+'_filtered'] += 1
            else:
                hits += 1
        return hits
    h = audit('a',p,other,q,match)
    assert h==audit('b',q,parts,p,{v:k for k,v in match.items()})
    assert h==sum(len(v)==len(w) and all(abs(x+s-y)<=192 for x,y in zip(v,w))
                  for v in p for w in q)
    c.update(matches=h,union=len(p)+len(q)-h,a_only=len(p)-h,b_only=len(q)-h,
             silent=int(not p and not q),both_issue=int(bool(p and q)),
             equal_active=int(0<h==len(p)==len(q)),only_a=int(bool(p and not q)),
             only_b=int(bool(q and not p)),both_differ=int(bool(p and q and h<max(len(p),len(q)))),
             nonzero=int(s!=0))
    return c


def representatives(pcm):
    # A 1200-frame run necessarily contains an aligned 600-frame seed.
    seeds = defaultdict(list)
    keys = {}
    labels = {n:n for n in pcm}
    for n,z in pcm.items():
        # Rolling sums shortlist candidates. Exact comparison below rejects collisions.
        sums = np.empty(len(z)+1,dtype=np.uint64)
        sums[0] = 0
        np.cumsum(z,dtype=np.uint64,out=sums[1:])
        keys[n] = sums[600:]-sums[:-600]
        for i in range(0,len(z)-599,600):
            seeds[int(keys[n][i])].append((n,i))
    lookup = np.sort(np.array(list(seeds),dtype=np.uint64))
    for n,z in pcm.items():
        u = keys[n]
        hit = np.flatnonzero(lookup[np.minimum(lookup.searchsorted(u),len(lookup)-1)]==u)
        for j in hit:
            for m,i in seeds[int(u[j])]:
                if m>=n or labels[m]==labels[n]:
                    continue
                x = pcm[m]
                if not np.array_equal(x[i:i+600],z[j:j+600]):
                    continue
                l = min(600,i,j)
                r = min(600,len(z)-j-600,len(x)-i-600)
                left = np.flatnonzero(x[i-l:i]!=z[j-l:j])
                right = np.flatnonzero(x[i+600:i+600+r]!=z[j+600:j+600+r])
                if (l-1-left[-1] if len(left) else l)+(right[0] if len(right) else r)>=600:
                    a,b = sorted((labels[n],labels[m]))
                    labels = {k:a if v==b else v for k,v in labels.items()}
    return set(labels.values())


raw,per = {},{}
for n in clips:
    path = root/f'{n}.wav'
    assert sha256(path.read_bytes()).hexdigest()==digests[f'S07/{n}.wav']
    x,fs = sf.read(path,dtype='int16')
    assert fs==120000 and x.shape[1]==2 and sf.info(path).subtype=='PCM_16'
    raw[n] = x.view(np.uint32).ravel()
    x = x.astype(float)/32768
    views = {k:outputs(signal,n,k) for k,signal in zip(('left','right','mean'),(x[:,0],x[:,1],x.mean(axis=1)))}
    for a,b in combinations(views,2):
        c = {s:compare(views[a],views[b],s) for s in range(-10,11)}
        best = min(c,key=lambda s:(-c[s]['matches'],abs(s),s))
        per[n,a,b,'fixed_delay'] = c[best]
        per[n,a,b,'zero'] = c[0]
reps = representatives(raw)
summary = defaultdict(Counter)
for (n,a,b,mode),c in per.items():
    summary['all',a,b,mode].update(c)
    if n in reps:
        summary['one_per_component',a,b,mode].update(c)
columns = sorted(set().union(*summary.values()) | {s+'_'+k for s in 'ab' for k in ('missing','regrouped','filtered')})
with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
    w = csv.writer(f,lineterminator='\n')
    w.writerow(['panel','view_a','view_b','mode',*columns,'jaccard'])
    for k,c in sorted(summary.items()):
        assert c['clips']==sum(c[v] for v in ('silent','both_issue','only_a','only_b'))
        assert c['both_issue']==c['equal_active']+c['both_differ']
        for side in 'ab':
            assert c[side+'_only']==sum(c[side+'_'+v] for v in ('missing','regrouped','filtered'))
        w.writerow([*k,*[c[v] for v in columns],round(c['matches']/c['union'],6) if c['union'] else ''])

with Path(__file__).with_name('id-bandcopy-strictchannel-support.csv').open('w',newline='') as f:
    fields = list(next(iter(support.values())))
    w = csv.writer(f,lineterminator='\n')
    w.writerow(['panel','view',*fields])
    for label,subset in [('all',clips),('one_per_component',reps)]:
        for view in views:
            c = Counter()
            for n in subset:
                c.update(support[n,view])
            w.writerow([label,view,*[c[k] for k in fields]])
