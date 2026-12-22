"""How does millisecond rounding change repeats on May waveforms?"""

import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import pairwise, product
from pathlib import Path

import numpy as np
from scipy.ndimage import maximum_filter1d
import soundfile as sf
import xlrd


HERE = Path(__file__).resolve().parent
SHIFTS = (0, -1020, 1020)
FLANK = np.array([s*i*60 for i in range(5, 13) for s in (-1, 1)])


def may_rows(manifest, suffix='xls'):
    # Only these 27 named recordings belong to the study.
    clips = {
        'sw140a': (2, 3, 15, 16),
        'sw140b': (7, 8, 11, 12, 13, 14, 25, 27, 28, 30, 31, 33, 36, 38),
        'sw143a': range(1, 10),
    }
    wanted = {f'S04/{tag}_Coda_{i}.{suffix}' for tag in clips for i in clips[tag]}
    expected = {
        'xls': '95773d4471f83667d20babb1b9ce86c4fd0092492261ef60872dd8bbdd0ee47c',
        'flac': '79b905ad4ea01a7eb9f2bc1d3777592b3ef12242848f2f08089458058c8f8a86',
    }[suffix]
    rows = []
    for line in manifest.read_text(encoding='utf-8').splitlines():
        parts = line.split()
        if len(parts) == 2 and parts[1] in wanted:
            rows.append((parts[1], parts[0]))
    rows.sort()
    canonical = ''.join(f'{h}  {path}\n' for path, h in rows)
    if sha256(canonical.encode()).hexdigest() != expected:
        raise ValueError(f'Changed or missing entries in {manifest.name}')
    return [(h, path) for path, h in rows]


def files(root, manifests):
    groups = []
    for name, suffix in [('inputs.sha256', 'xls'), ('may-audio.sha256', 'flac')]:
        paths = {}
        for digest, filename in may_rows(manifests/name, suffix):
            path = root/filename
            if sha256(path.read_bytes()).hexdigest() != digest:
                raise ValueError('Check '+filename)
            paths[path.stem] = path
        groups.append(paths)
    sheets, sounds = groups
    assert len(sheets)==27 and sheets.keys()==sounds.keys()
    for stem in sorted(sheets):
        yield sheets[stem], sounds[stem]


def detect(x):
    """Whole-file detector. Integer PCM. Blocks overlap by all necessary context."""
    out = [[], []]
    n = len(x)
    for a in range(0, n, 500_000):
        b = min(a+500_000,n)
        start = max(a-727,0)
        v = x[start:b+726].astype(np.int64)
        delta = np.diff(v,prepend=v[0])
        power = np.convolve(delta**2,np.ones(13,dtype=np.int64),'same')
        for keep,signal in zip(out,(power,abs(delta))):
            # Each side has 120 samples. Checking both strictly excludes all ties.
            mx = maximum_filter1d(signal,120)
            j = np.flatnonzero((signal[120:-120]>mx[60:-180]) &
                               (signal[120:-120]>mx[181:-59]))+120
            j = j[(j+start>=max(a,727)) & (j+start<min(n-726,b))]
            floor = np.median(signal[j[:,None]+FLANK],axis=1)
            keep.extend((j[signal[j]>=4*floor]+start).tolist())
    return out


def train(times,peaks,shift):
    picks = []
    for t in times:
        k = bisect_left(peaks,t+shift-60)
        if bisect_right(peaks,t+shift+60)!=k+1:
            return ()
        picks.append(peaks[k])
    return tuple(picks) if min(b-a for a,b in pairwise(picks))>=60 else ()


def differences(t):
    return [b-a for a,b in pairwise(t)]



OFFSETS = [n for n in range(-25,26) if abs(n)>=3]


def supplement(x,sample,peaks):
    if sample[0]<2287 or sample[-1]>=len(x)-2286:
        return None
    picks = {k:train(sample,peaks,60*k) for k in [0,*OFFSETS]}
    clipped = any(((x[n-7:n+8]==32767)|(x[n-7:n+8]==-32768)).any() for n in picks[0])
    def power(t):
        return int((np.diff(x[t-7:t+7].astype(np.int64))**2).sum())
    def strength(ts):
        return np.median([power(n) for n in ts])
    strong = int(np.sign(strength(picks[0])-strength(picks[17]))) if picks[0] and picks[17] else None
    return picks,clipped,strong


def rivals(extra,records):
    for day in (20,23):
        eligible = [t for (d,file,i),t in extra.items() if d==day and t is not None]
        print('extended',day,len(eligible),'offset/count',
              *(f'{k}/{sum(bool(t[k]) for t,_,_ in eligible)}' for k in [0,*OFFSETS]))
        joint = [t for t,_,s in eligible if s is not None]
        print('joint',day,len(joint),'stronger 0/tie/17',
              *(sum(1 for _,_,s in eligible if s==sign) for sign in (1,0,-1)))
        for k in (0,17):
            print('joint labels',day,k,*[float(sum(q)) for q in zip(*(metric(t[k])[1] for t in joint))])
        for clean in (False,True):
            survivors = [(f,i,v[0]) for (d,f,i),z in extra.items() if d==day and z is not None
                         for v,c,s in [z] if v[0] and not any(v[k] for k in OFFSETS) and not (clean and c)]
            for which in ('energy','common-energy','common-step'):
                vals = []
                for file,i,t in survivors:
                    step = records[file][i][2][0][1]
                    if which=='energy' or step:
                        vals.append(metric(step if which=='common-step' else t)[1])
                print('retained',day,clean,which,len(vals),
                      *[float(sum(q)) for q in zip(*vals)])


def read(root, manifests, audit=False, extra=None):
    retained = defaultdict(list)
    for table, audio in files(root, manifests):
        loc = table.stem
        day = 23 if loc.startswith('sw143') else 20
        assert sf.info(audio).subtype=='PCM_16'
        x,fs = sf.read(audio,dtype='int16')
        assert fs==60_000 and x.ndim==1
        peaks = detect(x)
        sheet = xlrd.open_workbook(str(table)).sheet_by_index(0)
        rows = {}
        for i in range(1,sheet.nrows):
            fields = sheet.row_values(i)
            t = tuple(F(str(z))*fs for z in fields[4:] if z!='')
            assert int(fields[0])==len(t)
            rows[i+1] = t
        exclude = Counter()
        candidates = {}
        for i,all_times in rows.items():
            g = differences(all_times)
            if len(g)<4 or min(g[:7])<60:
                exclude['short']+=1
                continue
            prior = retained[day,len(g)]
            if any(loc[:6]!=tag and all(abs(a-b)<120 for a,b in zip(g,z))
                   for tag,z in prior):
                exclude['duplicate']+=1
                continue
            prior.append((loc[:6],g))
            t = all_times[:8]
            sample = tuple(int(v+F(1,2)) for v in t)
            if any(abs(a-b)<=120 for k,v in rows.items() if i!=k for a,b in product(t,v)):
                exclude['competitor']+=1
                continue
            if min(sample)<1807 or max(sample)>=len(x)-1806:
                exclude['edge']+=1
                continue
            matched = [[train(sample,p,s) for p in peaks] for s in SHIFTS]
            candidates[i] = (t,sample,matched)
            if extra is not None:
                extra[day,loc,i] = supplement(x,sample,peaks[0])
        if audit:
            print('selection',day,loc,len(x),*[len(p) for p in peaks],len(rows),
                  *(exclude[k] for k in ('short','duplicate','competitor','edge')),len(candidates))
        yield day,loc,candidates


def repeat(g):
    return (int(len(set(g[:3]))<3),int(not set(g[:3]).isdisjoint(g[3:])))


def metric(t):
    """Exact offset integral. Integer picks have boundaries at integer samples."""
    g = differences(t)
    u = [(z-t[0]+30) for z in t]
    breaks = sorted({0,60,*((-z)%60 for z in u)})
    counts = [0,0]
    for a,b in pairwise(breaks):
        flags = repeat(differences([(z+a)//60 for z in u]))
        for i,f in enumerate(flags):
            counts[i]+=f*(b-a)
    return tuple(zip(repeat(g),repeat([(z+30)//60 for z in g]),[F(x,60) for x in counts]))


def labels(records,mode,show=False):
    out = []
    for day,file,calls in records:
        counts = [sum(all(bool(h[k][p]) for p in mode) for t,s,h in calls.values())
                  for k in range(3)]
        if show:
            print('picked',day,file,mode,len(calls),*counts)
        for i,(t,s,h) in calls.items():
            if all(h[0][p] for p in mode):
                data = {'decimal':metric(t),'samples':metric(s)}
                for p in mode:
                    data[('energy','step')[p]]=metric(h[0][p])
                out.append((day,file,i,data))
    return out

def totals(records,mode,details):
    rows = labels(records,mode,details)
    print('mode',mode,'rows',len(rows))
    for day in [20,23]:
        candidates = [h for d,f,calls in records if d==day for t,s,h in calls.values()]
        n,left,right = [sum(all(bool(h[k][p]) for p in mode) for h in candidates)
                        for k in range(3)]
        supported = n>=30 and n>=2*max(left,right) and n>=max(left,right)+10
        print('links',day,len(candidates),n,left,right,supported)
        sub = [(f,i,v) for d,f,i,v in rows if d==day]
        assert len(sub)==n
        if not n:
            continue
        names = list(sub[0][2])
        for key in names:
            for j in (0,1):
                values = [(file,i,*v[key][j]) for file,i,v in sub]
                native = sum(t[2] for t in values)
                gap = sum(t[3] for t in values)
                click = sum(t[4] for t in values)
                fresh = [x for *_,a,b,x in values if b and not a]
                lost = sum(a and not b for f,i,a,b,x in values)
                retention = sum(fresh)/len(fresh) if fresh else None
                print('labels',day,key,('early','later')[j],n,native,gap,float(click),
                      'new/lost',len(fresh),lost,'retain',float(retention) if fresh else '-',
                      'all',fresh.count(1),'click +/-',
                      float(sum(x for f,i,a,b,x in values if not a)),
                      float(sum(1-x for f,i,a,b,x in values if a)))
                if j==0:
                    continue
                files = sorted({r[0] for r in values})
                file_gain = []
                for f in files:
                    picked = [r for r in values if r[0]==f]
                    if details:
                        print('file',day,key,f,len(picked),*(float(sum(x)) for x in zip(
                            *(r[2:] for r in picked))))
                    if n>len(picked):
                        file_gain.append([(sum(r[k]-r[2] for r in values if r[0]!=f))/(n-len(picked))
                                          for k in (3,4)])
                print('gain',day,key,(gap-native)/n,float((click-native)/n),
                      'omit',len(files),*((float(min(x)),float(max(x))) for x in zip(*file_gain)))
                if details:
                    for f,i,a,b,x in values:
                        if a or b or x:
                            print('case',day,key,f,i,a,b,float(x))
        for a,b in [('decimal','energy'),('samples','energy'),('energy','step')]:
            if a in names and b in names:
                flags = [(v[a][1][:2],v[b][1][:2]) for f,i,v in sub]
                print('overlap',day,a,b,'rounded',
                      sum(x[1]*y[1] for x,y in flags),'new',
                      sum(x==(0,1) and y==(0,1) for x,y in flags))


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('root',type=Path)
    p.add_argument('--manifests',type=Path,default=HERE)
    p.add_argument('--details',action='store_true')
    args = p.parse_args()
    extra = {}
    records = list(read(args.root,args.manifests,True,extra))
    for mode in [(0,),(0,1)]:
        totals(records,mode,args.details)
    rivals(extra,{f:calls for _,f,calls in records})
