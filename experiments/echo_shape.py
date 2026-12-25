"""T-991. Predict the shape of delayed sound after the fifth marked click."""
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


# Reuse T-972 and T-982 eligibility and integer energy detection.
HERE = Path(__file__).resolve().parent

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
    out = []
    n = len(x)
    for a in range(0, n, 500_000):
        b = min(a+500_000,n)
        start = max(a-727,0)
        v = x[start:b+726].astype(np.int64)
        delta = np.diff(v,prepend=v[0])
        power = np.convolve(delta**2,np.ones(13,dtype=np.int64),'same')
        signal = power
        # Each side has 120 samples. Checking both strictly excludes all ties.
        mx = maximum_filter1d(signal,120)
        j = np.flatnonzero((signal[120:-120]>mx[60:-180]) &
                           (signal[120:-120]>mx[181:-59]))+120
        j = j[(j+start>=max(a,727)) & (j+start<min(n-726,b))]
        floor = np.median(signal[j[:,None]+FLANK],axis=1)
        out.extend((j[signal[j]>=4*floor]+start).tolist())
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





def read(root, manifests):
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
            t = all_times[:5]
            sample = tuple(int(v+F(1,2)) for v in t)
            if any(abs(a-b)<=120 for k,v in rows.items() if i!=k for a,b in product(t,v)):
                exclude['competitor']+=1
                continue
            if min(sample)<1807 or max(sample)>=len(x)-1806:
                exclude['edge']+=1
                continue
            if sample[0]<2287 or sample[-1]>=len(x)-2286:
                exclude['extended']+=1
                continue
            matched = train(sample,peaks,0)
            if not matched:
                exclude['unlinked']+=1
                continue
            if min(differences(matched)) < 2400:
                exclude['close']+=1
                continue
            candidates[i] = matched
        assert len(rows)==sum(exclude.values())+len(candidates)
        yield day,loc,x,candidates,exclude


KEYS = ('peak centre spread median iqr top margin separation above entropy '
        'concentration variation turns late third mirror neighbour').split()


def features(x,marks):
    pcm = x[np.array(marks)[:,None]+np.arange(179,1200)]
    rail = np.isin(pcm,[-32768,32767]).any()
    delta = np.diff(pcm.astype(np.int64),axis=1)
    e = (delta**2).reshape(5,17,60).sum(2)
    total = e.sum(1,keepdims=True)
    if total.min()==0:
        return None,rail
    p = e/total
    t = np.arange(3,20)
    top,next_ = np.argsort(-e,axis=1,kind='stable')[:,:2].T
    i = np.arange(5)
    centre = p@t
    dev = t-centre[:,None]
    q1,q2,q3 = [np.argmax(4*e.cumsum(1)>=a*total,axis=1)+3 for a in (1,2,3)]
    maxima = (e[:,1:-1]>e[:,:-2]) & (e[:,1:-1]>e[:,2:])
    h = np.log(p,out=np.zeros_like(p),where=p>0)
    return np.column_stack([
        t[top], centre, np.sqrt((p*dev**2).sum(1)), q2, q3-q1, p[i,top],
        p[i,top]-p[i,next_], abs(top-next_), (17*e>total).sum(1),
        -(p*h).sum(1), (p*p).sum(1), abs(np.diff(p,axis=1)).sum(1),
        maxima.sum(1), p[:,9:].sum(1), (p*dev**3).sum(1),
        abs(p[:,:8]-p[:,:8:-1]).sum(1), (p[:,1:]*p[:,:-1]).sum(1)
    ]),rail


def errors(shapes):
    past = shapes[:,:4]
    med = np.median(past,axis=1)
    predictions = np.stack([med,past[:,3],past.mean(1),np.roll(med,1,axis=0)],axis=1)
    return abs(predictions-shapes[:,4,None,:])


def evaluate(day,name,records,rng):
    files = []
    diagnostic = []
    total = 0
    for loc,items in records.items():
        if len(items)<2:
            continue
        shapes = np.stack([v for _,_,v in items])
        e = errors(shapes)
        files.append(e.mean(0))
        total += len(e)
        if name=='full':
            # Post hoc. Is the first bin sufficient even with no history?
            first = shapes[:,4,0]-3
            diagnostic.append([sum(first==0),first.mean()])
            missed = e[:,0,0]-e[:,1,0]
            j = np.argmax(missed)
            print("file",day,loc,len(e),np.sum(missed<0),np.sum(missed>0),
                  "max excess",items[j][1],missed[j],shapes[j,:,0])
    if diagnostic:
        print("boundary",day,sum(n for n,_ in diagnostic),np.mean([v for _,v in diagnostic]))
    values = np.stack(files)
    f = len(files)
    index = rng.integers(f,size=(9999,f))
    # weight files by their draw counts, retaining all paired comparisons
    weights = np.array([np.bincount(j,minlength=f) for j in index])/f
    gains = values[:,1:]-values[:,:1]
    draws = (weights @ gains.reshape(f,-1)).reshape(len(index),3,-1)
    low,high = np.quantile(draws,[.025,.975],axis=0)
    leave = (gains.sum(0)-gains.max(0))/(f-1)
    point = gains.mean(0)
    print('sample',day,name,f,total)
    for i,key in enumerate(KEYS):
        decision = ('open' if total<30 or f<2 else 'retire' if min(point[:,i])<=0
                    else 'advance' if min(low[:,i])>0 and min(leave[:,i])>0 else 'open')
        print('result',day,name,key,decision,*values.mean(0)[:,i],*point[:,i],
              *low[:,i],*high[:,i],*leave[:,i])


def main(root,manifests):
    counts = defaultdict(Counter)
    data = defaultdict(lambda:defaultdict(list))
    for day,loc,x,cases,exclude in read(root,manifests):
        counts[day].update(exclude)
        for i,marks in cases.items():
            profile,rail = features(x,marks)
            if profile is None:
                counts[day]['silent']+=1
                continue
            counts[day]['rail' if rail else 'clean']+=1
            data[day,'full'][loc].append((marks[0],i,profile))
            if not rail:
                data[day,'clean'][loc].append((marks[0],i,profile))
    print(dict(counts))
    rng = np.random.default_rng(47017)
    for name in ['full','clean']:
        for day in [20,23]:
            records = data[day,name]
            for items in records.values():
                items.sort()
            evaluate(day,name,records,rng)


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('root',type=Path)
    p.add_argument('--manifests',type=Path,default=HERE)
    args=p.parse_args()
    main(args.root,args.manifests)
