"""T-1023. Orient a fifth waveform against its exact time reversal.

Eligibility and peak selection follow T-1009 by @weals-theater."""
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


KEYS = ('absdiff diffpower curvature bendpower volts voltage energy sign '
        'positive negative root cube block4 block12 block60 low high').split()


def features(block):
    x = block.astype(float)
    x -= x.mean(1,keepdims=True)
    if np.any(np.ptp(x,axis=1)==0):
        return None
    d = np.diff(x,axis=1)
    g = np.diff(d,axis=1)
    power = x**2
    bins = [power.reshape(5,-1,k).sum(2) for k in (4,12,60)]
    bands = []
    spectrum = np.fft.rfft(x,axis=1)
    for lo,hi in ((8,32),(32,72)):
        z = np.zeros_like(spectrum)
        z[:,lo:hi] = spectrum[:,lo:hi]
        bands.append(np.fft.irfft(z,axis=1)**2)

    def unit(v):
        n = np.linalg.norm(v,axis=1,keepdims=True)
        return v/np.where(n==0,1,n)
    features = [abs(d),d*d,abs(g),g*g,x,abs(x),power,np.sign(x),
                np.maximum(0,x),np.maximum(0,-x),np.sqrt(abs(x)),abs(x)**3,
                *bins,*bands]
    return [unit(v) for v in features]


def decisions(x,y):
    # For these descriptors the reversed vector represents the reversed signal.
    # Recompute on reversed PCM in the independent implementation.
    def orient(u,v):
        diff = u[4]-u[4,::-1]
        return [u[:4].mean(0)@diff,u[3]@diff,v[:4].mean(0)@diff]
    margins = np.array([orient(u,v) for u,v in zip(x,y)])
    t = x[6][4]
    scores = np.column_stack((margins,np.full(17,t[120:].sum()-t[:120].sum())))
    return np.where(abs(scores)<=1e-12,.5,(scores>0).astype(float))


def pairs(root,manifests):
    counts = defaultdict(Counter)
    for day,name,x,rows,exclude in read(root,manifests):
        c = counts[day]
        c.update(exclude)
        book = xlrd.open_workbook(str(root/'S04'/(name+'.xls'))).sheet_by_index(0)
        groups = defaultdict(list)
        for i,marks in rows.items():
            flag = book.cell_value(i-1,1)
            if flag not in (0,1):
                c['unassigned']+=1
                continue
            raw = x[np.array(marks)[:,None]+np.arange(-120,120)]
            data = features(raw)
            if data is None:
                c['flat']+=1
                continue
            rail = bool(np.isin(raw,[-32768,32767]).any())
            groups[int(flag)].append((marks[0],i,marks,data,rail))
        for flag,cases in sorted(groups.items()):
            cases.sort()
            c['unpaired']+=len(cases)%2
            for u,v in zip(cases[::2],cases[1::2]):
                if min(abs(a-b) for a,b in product(u[2],v[2]))<240:
                    c['overlap']+=2
                    continue
                rail = u[-1] or v[-1]
                c['rail' if rail else 'clean']+=2
                for a,b in ((u,v),(v,u)):
                    yield (day,name,flag,a[1],b[1]),rail,decisions(a[3],b[3])
    print('counts',dict(counts))


def file_stats(pairs,clean):
    groups = defaultdict(list)
    for (_,name,*_),rail,score in pairs:
        if not (clean and rail):
            groups[name].append(score)
    return np.array([np.mean(groups[k],axis=0) for k in sorted(groups)])


def stats(pairs,rng):
    y = file_stats(pairs,False)
    z = file_stats(pairs,True)
    assert len(y)>1 and len(z)>0
    def gains(a):
        return a[:,:,0:1]-np.concatenate([a[:,:,1:],np.full(a[:,:,0:1].shape,.5)],axis=2)
    g = gains(y)
    omit = (g.sum(0)-g)/(len(y)-1)
    draws = rng.integers(len(y),size=(19999,len(y)))
    low = np.quantile(g[draws].mean(1),.05/136,axis=0)
    return y.mean(0),g.mean(0),omit.min(0),low,gains(z).mean(0)


def main(root,manifests):
    panel = defaultdict(list)
    for key,rail,x in pairs(root,manifests):
        panel[key[0]].append((key,rail,x))
        print('row',*key,int(rail),*(''.join(str(int(k*2)) for k in col) for col in x.T))
    rng = np.random.default_rng(49017)
    for day,data in sorted(panel.items()):
        print('day',day,len(data),len(file_stats(data,False)),len(file_stats(data,True)))
        for name in sorted({r[0][1] for r in data}):
            a = np.array([x for key,_,x in data if key[1]==name])
            print('file',day,name,len(a),*a[:,0].mean(0))
        for key,parts in zip(KEYS,zip(*stats(data,rng))):
            print('test',day,key,*np.round(np.concatenate(parts),10))


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('root',type=Path)
    parser.add_argument('--manifests',type=Path,default=HERE)
    args = parser.parse_args()
    main(args.root,args.manifests)
