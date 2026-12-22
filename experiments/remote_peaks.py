"""T-986. Lost timing detail on 2023 single-channel remote recordings."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import pairwise
from pathlib import Path
from statistics import median, mean
import io
import sys
import wave

import numpy as np
import xlrd

HERE = Path(__file__).resolve().parent
MANIFEST = HERE / "coda-sonar.sha256"
# March 2023, by trimmed name in S120. Cross-check using T-983 remote_days.
DAYS = dict(zip((86,104,109,116,157,184,192,205,221,225,232,70),
                (2,3,4,4,7,10,10,13,13,13,15,1)))
MS = 96
WIDTH = 3500


def select(root):
    assert sha256(MANIFEST.read_bytes()).hexdigest() == (
        "b8602b645191ec6ba4e144e53002d84f91c0eab565dc659f308a61a7a120b3ce")
    pins = {Path(p).name: h for h,p in (s.split() for s in MANIFEST.read_text().splitlines())}
    assert len(pins) == 24
    seen = defaultdict(list)
    rows = []
    total = short = copies = 0
    for name in sorted(p for p in pins if p.endswith('.xls')):
        sheet = root / name
        assert sha256(sheet.read_bytes()).hexdigest() == pins[name]
        day = DAYS[int(sheet.stem.split('-')[1])]
        book = xlrd.open_workbook(str(sheet)).sheet_by_index(0)
        for i in range(book.nrows):
            total += 1
            t = [x for x in book.row_values(i) if x != '']
            if len(t) < 7 or min(b-a for a,b in pairwise(t[:7])) <= 0:
                short += 1
                continue
            assert all(abs(x*1000-round(x*1000)) < 1e-6 for x in t)
            stamps = [round(x*1000) for x in t]
            g = [y-x for x,y in pairwise(stamps)]
            if any(other != name and len(v)==len(g) and
                   all(abs(a-b)<2 for a,b in zip(v,g)) for other,v in seen[day]):
                copies += 1
                continue
            seen[day].append((name,g))
            rows.append((day,sheet.stem,i+1,tuple(MS*s for s in stamps[:7])))
    selected = [r for r in rows if len(seen[r[0]]) >= 2]
    print("total, short, copies, singleton, selected",total,short,copies,
          len(rows)-len(selected),len(selected))
    return selected,pins


def clips(root,name,digest,rows,raw=None):
    path = root / (name+'.WAV')
    raw = path.read_bytes() if raw is None else raw
    assert sha256(raw).hexdigest() == digest
    with wave.open(io.BytesIO(raw)) as w:
        assert (w.getframerate(),w.getnchannels(),w.getsampwidth()) == (96000,1,2)
        for _,_,i,t in rows:
            for j,k in enumerate(t):
                if k < WIDTH or k+WIDTH >= w.getnframes():
                    continue
                w.setpos(k-WIDTH)
                yield (i,j),w.readframes(2*WIDTH+1)


def picks(raw,energy,shift):
    x = np.frombuffer(raw,dtype='<i2').astype(np.int64)
    if energy:
        v = np.convolve(np.diff(x,prepend=x[0])**2,np.ones(21,dtype=int),'same')
    else:
        v = abs(x)
    c = WIDTH+MS*shift
    peak = c-144 + int(v[c-144:c+145].argmax())
    sides = MS*np.arange(5,13)
    background = np.median(v[np.r_[peak-sides,peak+sides]])
    q = int(v[peak]) > 0 and v[peak] >= 4*background
    # Verify by explicit samples and no convolution.
    from struct import unpack
    y = unpack('<7001h',raw)
    def measure(t):
        if energy:
            return sum((y[q]-y[q-1])**2 for q in range(t-10,t+11))
        return abs(y[t])
    z = max(range(c-144,c+145),key=measure)
    floor = median(measure(z+d*MS) for d in range(-12,13) if abs(d)>=5)
    assert peak==z and measure(z)==v[peak] and (
        measure(z)>0 and measure(z)>=4*floor)==bool(q)
    return peak-WIDTH if q else None


def train(chunks,i,t,e,shift):
    if any((i,j) not in chunks for j in range(7)):
        return None
    offsets = [picks(chunks[i,j],e,shift) for j in range(7)]
    if None in offsets:
        return None
    times = [k+d for k,d in zip(t,offsets)]
    return times if all(b>a for a,b in pairwise(times)) else None


def label(g):
    return (tuple(j for j,x in enumerate(g,1) if x==max(g)),
            sum(a<b>c for a,b,c in zip(g,g[1:],g[2:])))


def compare(t):
    gaps = [b-a for a,b in pairwise(t)]
    native = label(gaps)
    direct = label([(g+48)//MS for g in gaps])
    def shifted(a):
        times = [(j+a+48)//MS for j in t]
        return label([b-a for a,b in pairwise(times)])
    breaks = sorted({0,MS,*((-j-48)%MS for j in t)})
    width = [sum(b-a for a,b in pairwise(breaks) if shifted(a)[i]!=native[i])
             for i in (0,1)]
    # Every boundary is at an integer sample. Check all 96 cell midpoints
    # after setting the first peak to zero, with a second descriptor code.
    def alt(g):
        v = np.array(g)
        return (tuple((np.where(v==v.max())[0]+1).tolist()),
                int(np.count_nonzero((np.diff(v)[:-1]>0)&(np.diff(v)[1:]<0))))
    assert alt(np.diff(t)) == native and alt(np.floor(np.diff(t)/96+.5))==direct
    votes = [alt(np.diff(np.floor((np.array(t)-t[0]+a+.5)/96+.5))) for a in range(96)]
    assert width==[sum(v[i]!=native[i] for v in votes) for i in (0,1)]
    return native,direct,width


def replay(root,loader=clips):
    rows,pins = select(root)
    metrics = defaultdict(list)
    for name in sorted(set(r[1] for r in rows)):
        group = [r for r in rows if r[1]==name]
        windows = dict(loader(root,name,pins[name+'.WAV'],group))
        for day,_,i,t in group:
            sheet = compare(t)
            assert sheet[0]==sheet[1] and not any(sheet[2])
            output = []
            for e in (0,1):
                v,l,r = (train(windows,i,t,e,s) for s in (0,-17,17))
                answer = compare(v) if v else None
                print(name,i,day,e,'worksheet',sheet[0],'native, direct, cells',answer,
                      'shifted',bool(l),bool(r))
                output.append((answer,bool(l),bool(r)))
                if v and (any(answer[2]) or sheet[0]!=answer[0]):
                    print('diagnostic',name,i,e,'sample gaps',list(np.diff(v).tolist()))
            for j,key in enumerate(('longest','maxima')):
                flags = []
                for e,(a,l,r) in enumerate(output):
                    f = int(a[0][j]!=a[1][j]) if a else None
                    flags.append(f)
                    metrics[key,e].append((day,f,a[2][j]/96 if a else None,l,r))
                ok = flags[0] is not None and flags[0]==flags[1] and not any(
                    l or r for _,l,r in output)
                metrics[key,2].append((day,flags[0] if ok else None,None,False,False))
    for (key,e),items in sorted(metrics.items()):
        days = sorted(set(v[0] for v in items))
        print('summary',key,e,Counter(v[1] for v in items),'minus/plus',
              sum(v[3] for v in items),sum(v[4] for v in items))
        for field in ([1] if e==2 else [1,2]):
            rates = []
            for day in days:
                v = [a[field] for a in items if a[0]==day]
                bounds = [mean(x if x is not None else p for x in v) for p in (0,1)]
                rates.append(bounds)
                print(key,e,field,day,len(v),*bounds)
            print('equal day bounds',key,e,field,*map(mean,zip(*rates)))


if __name__=='__main__':
    replay(Path(sys.argv[1]))
