"""T-982. Select the marked train among near-synchronous waveform rivals."""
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


# Reuse T-972 eligibility and integer energy detection.
HERE = Path(__file__).resolve().parent
MANIFESTS = {
    'may-audio': '79b905ad4ea01a7eb9f2bc1d3777592b3ef12242848f2f08089458058c8f8a86',
}

FLANK = np.array([s*i*60 for i in range(5, 13) for s in (-1, 1)])


def worksheet_rows(path):
    """Pin only S04 worksheet digests and names, independent of row order."""
    rows = []
    for line in path.read_text(encoding='utf-8').splitlines():
        fields = line.split(maxsplit=1)
        if len(fields) == 2 and fields[1].startswith('S04/') and fields[1].endswith('.xls'):
            rows.append(tuple(fields))
    payload = ''.join(f'{digest} {name}\n' for digest, name in sorted(rows))
    if sha256(payload.encode()).hexdigest() != 'cf634e3466f079769b46773121ed27d02d9109a48bef70333670b24839554ad1':
        raise ValueError('Check the 27 S04 worksheet entries')
    return rows


def files(root, manifests):
    audio = manifests / 'may-audio.sha256'
    if sha256(audio.read_bytes()).hexdigest() != MANIFESTS['may-audio']:
        raise ValueError('Check manifest version for may-audio')

    def checked(rows):
        paths = {}
        for digest, filename in rows:
            if filename.startswith('S04/'):
                path = root / filename
                if sha256(path.read_bytes()).hexdigest() != digest:
                    raise ValueError('Check '+filename)
                paths[path.stem] = path
        return paths

    sheets = checked(worksheet_rows(manifests / 'inputs.sha256'))
    sounds = checked(line.split() for line in audio.read_text().splitlines())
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



OFFSETS = [n for n in range(-25,26) if abs(n)>=3]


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
            t = all_times[:8]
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
            choices = {train(sample,peaks,s*60) for s in OFFSETS} - {(),matched}
            if not choices:
                exclude['alone']+=1
                continue
            candidates[i] = [matched,*sorted(choices)]
        assert len(rows)==sum(exclude.values())+len(candidates)
        yield day,loc,x,candidates,exclude


KEYS = ["random","earliest","detector","centre","peak","energy","crest","fourth",
        "moment","variation","prior","next","asymmetry","difference","balance",
        "sign","floor","spread","cosine","jumps"]


def features(x,train):
    # x[n] - x[n-1] is the sample assigned to tick n.
    raw = x[np.array(train)[:,None]+np.arange(-55,55)]
    rail = (raw==32767).any() or (raw==-32768).any()
    y = np.diff(raw.astype(float),axis=1)
    z = y[:,24:85]
    sq = z*z
    e = sq.sum(1)
    assert np.all(e>0)
    middle = sq[:,24:37].sum(1)
    step = abs(z).sum(1)
    lo,hi = np.square(y[:,:48]).sum(1),np.square(y[:,-48:]).sum(1)
    unit = abs(z)/np.sqrt(e[:,None])
    le = np.log(e)
    values = [middle,middle/e,np.max(abs(z),axis=1),e,sq.max(1)/e,
              np.square(sq/e[:,None]).sum(1),-(sq*np.arange(-30,31)**2).sum(1)/e,
              step,middle/(1+lo),middle/(1+hi),
              (sq[:,37:].sum(1)-sq[:,:24].sum(1))/e,
              np.square(np.diff(z,axis=1)).sum(1)/e,-abs(z.sum(1))/step,
              (z[:,:-1]*z[:,1:]<0).mean(1)]
    return [ -train[0],*np.median(values,axis=1), min(e), -np.ptp(le),
            (unit[1:]*unit[:-1]).sum(1).mean(),-abs(np.diff(le)).mean()],bool(rail)


def score(x,trains):
    vectors,rail = zip(*(features(x,v) for v in trains))
    wins = vectors[0]>np.max(vectors[1:],axis=0)
    return np.r_[1/len(trains),wins],any(rail),int(np.argmax(np.array(vectors)[:,2]))


def display(rows,label,gen):
    files = sorted({r[0] for r in rows})
    selected = [v[-1] for v in rows]
    if not selected:
        print("empty",label)
        return
    means = np.array([np.mean([r[-1] for r in rows if r[0]==f],axis=0) for f in files])
    av = means.mean(0)
    print('panel',label,len(files),len(rows),sum(r[2] for r in rows),
          'min/max choices',min(r[2] for r in rows),max(r[2] for r in rows))
    print("mean",label,*av)
    print("row wins",label,*np.sum(selected,axis=0))
    if not label.startswith("full"):
        return
    for f,v in zip(files,means):
        print("file",label,f,sum(r[0]==f for r in rows),*v)
    for key in ("centre","detector","earliest"):
        j=KEYS.index(key)
        misses = [(f,n) for f,n,*_,v in rows if not v[j]]
        print("misses",label,key,len(misses),misses[:4])
    if len(files)<2 or len(rows)<30:
        print("insufficient",label)
        return
    idx = gen.integers(0,len(files),size=(9999,len(files)))
    draws = means[idx].mean(1)
    omitted = (means.sum(0)-means)/(len(files)-1)
    for j,key in enumerate(KEYS[3:],3):
        p = av[j]-av[:3]
        low,high=np.quantile(draws[:,j,None]-draws[:,:3],[.025,.975],axis=0)
        worst = (omitted[:,j,None]-omitted[:,:3]).min(0)
        verdict = "fail" if p.min()<=0 else "advance" if min(low.min(),worst.min())>0 else "open"
        print("result",label,key,verdict,*p,*low,*high,*worst)


def main(root,manifests):
    gen = np.random.default_rng(46972)
    counters,rows = defaultdict(Counter),defaultdict(list)
    for day,file,x,trials,exclude in read(root,manifests):
        counters[day].update(exclude)
        for i,trains in sorted(trials.items()):
            values,clipped,j = score(x,trains)
            if not values[3] and not any(not r[-1][3] for r in rows[day]):
                print("example",day,file,i,len(trains),"first frames",trains[0][0],trains[j][0],
                      "centre",features(x,trains[0])[0][2],features(x,trains[j])[0][2])
            rows[day].append((file,i,len(trains),clipped,min(t[0] for t in trains)<trains[0][0],values))
    for day,records in sorted(rows.items()):
        print('excluded',day,counters[day])
        for panel,part in (("full",records),("clean",[r for r in records if not r[3]]),
                           ("earlier",[r for r in records if r[4]])):
            display(part,panel+str(day),gen)


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('root',type=Path)
    p.add_argument('--manifests',type=Path,default=HERE)
    args = p.parse_args()
    main(args.root,args.manifests)
