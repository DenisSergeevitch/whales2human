"""Exhaustive paired rank transitions by panel and density."""
from collections import Counter, defaultdict
from hashlib import file_digest
from pathlib import Path
import csv
import sys
import numpy as np
from scipy.signal import butter,find_peaks,sosfiltfilt
import soundfile as sf
import xlrd
import wave
from hashlib import sha256

here = Path(__file__).parent.resolve()
manifest = {}
for k in ('paired-opening','inputs','may-audio'):
    for line in (here/(k+'.sha256')).read_text().splitlines():
        if line.strip():
            digest,name = line.split(maxsplit=1)
            manifest[name] = digest


def checked(path,digest):
    with path.open('rb') as f:
        if file_digest(f,'sha256').hexdigest()!=digest:
            raise ValueError(path)
    return path


def write(key,rows):
    with (here/f'id-guardcost-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def audio(root,panel,name):
    rel = f'{panel}/{name}'+('.flac' if panel=='S04' else '.WAV')
    return sf.SoundFile(checked(root/rel,manifest[rel]))


def worksheet(root,panel,name,fs):
    rel = f'{panel}/{name}.xls'
    sheet = xlrd.open_workbook(str(checked(root/rel,manifest[rel]))).sheet_by_index(0)
    seen = set()
    times = []
    for i in range(int(panel=='S04'),sheet.nrows):
        t = tuple(round(v*fs) for v in sheet.row_values(i)[4*int(panel=='S04'):] if isinstance(v,(int,float)))
        if t not in seen:
            seen.add(t)
            times.extend((v,i+1) for v in t)
    times.sort()
    cells = defaultdict(list)
    for j,(t,line) in enumerate(times):
        iso = (j==0 or t-times[j-1][0]>fs//100) and (j+1==len(times) or times[j+1][0]-t>fs//100)
        cells[t//fs].append((t%fs,line,iso))
    return cells


root,anchors,mono,other = map(Path,sys.argv[1:])


def table(path,digest):
    with checked(path,digest).open() as f:
        return list(csv.DictReader(f))


def segments():
    groups = defaultdict(list)
    for r in table(other,'1d45ca024b8f076ca0b12733012d9a9b1833be986069fc84d3d9ff73586e253b'):
        groups[r['panel'],r['file']].append(r)
    for (panel,name),rows in groups.items():
        with audio(root,panel,name) as f:
            fs = f.samplerate
            cells = worksheet(root,panel,name,fs)
            assert len(f)//fs==len(rows)
            for j,r in enumerate(rows):
                assert int(r['second'])==j
                m = fs//50
                a,b = j*fs-m,(j+1)*fs+m
                lo,hi = max(a,0),min(len(f),b)
                f.seek(lo)
                x = np.pad(f.read(hi-lo,always_2d=True)[:,0],(lo-a,b-hi),mode='reflect')
                yield panel,name,r,fs,x,[t for t,i,ok in cells[j] if ok]

    refs = table(anchors,'5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
    shifts,marks = defaultdict(dict),defaultdict(list)
    freq = Counter(r['window'] for r in refs)
    for r in refs:
        c,i,t = r['component'],r['clip'],int(r['offset'])
        shifts[c][i] = t
        marks[c].append((int(r['local'])+t,r['window']))
    h = sha256()
    for i in range(1,363):
        h.update(sha256((root/'S07'/f'{i}.wav').read_bytes()).digest())
    if h.hexdigest()!='3c02bccd108d3d51cd061994f83c9c3ee04246d69d28efe95138da51a94d88f3':
        raise ValueError('S07 digest')
    fs = 44100
    for r in table(mono,'f3470b3680742c173a83f620d4ea64d58436e294df35c264b9d694a6c3280fd6'):
        c,j = r['component'],int(r['second'])
        origin = min(shifts[c].values())
        data = bytearray()
        for i,t in sorted(shifts[c].items(),key=lambda z:z[1]):
            with wave.open(str(root/'S07'/f'{i}.wav')) as f:
                pcm = f.readframes(f.getnframes())
            start = 2*(t-origin)
            n = min(len(data)-start,len(pcm))
            assert n>=0 and data[start:start+n]==pcm[:n]
            data.extend(pcm[n:])
        y = np.frombuffer(data,'<i2').astype(float)/32768
        a,b = j*fs-882,(j+1)*fs+882
        lo,hi = max(a,0),min(len(y),b)
        x = np.pad(y[lo:hi],(lo-a,b-hi),mode='reflect')
        ts = [t-origin-j*fs for t,w in marks[c] if freq[w]==1 and (t-origin)//fs==j
              and sum(abs(t-u)<=441 for u,_ in marks[c])==1]
        yield 'S07',c,r,fs,x,sorted(ts)


def admitted(order,fs,radius):
    allowed = bytearray([1])*fs
    blank = bytes(2*radius+1)
    picks = []
    for p in order:
        if allowed[p]:
            picks.append(p)
            a,b = max(0,p-radius),min(fs,p+radius+1)
            allowed[a:b] = blank[:b-a]
    assert len(allowed)==fs
    return picks


def classify(picks,t,tol,raw):
    rank = next((i+1 for i,p in enumerate(picks) if abs(p-t)<=tol),0)
    return ('hit' if rank and rank<=13 else 'later' if rank else 'blocked' if raw else 'absent'),rank


def replay():
    filters = {fs:butter(4,(3000,20000),btype='bandpass',fs=fs,output='sos') for fs in (44100,60000,96000)}
    for panel,name,r,fs,x,ts in segments():
        tol,m = fs//500,fs//50
        z = abs(sosfiltfilt(filters[fs],x))
        peaks = find_peaks(z)[0]
        peaks = peaks[(peaks>=m)&(peaks<m+fs)]
        order = (peaks[np.argsort(-z[peaks],kind='stable')]-m).tolist()
        wide = admitted(order,fs,fs//100)
        narrow = admitted(order,fs,2*tol)
        assert wide[:13]==list(map(int,r['wide_picks'].split()))
        assert narrow[:13]==list(map(int,r['narrow_picks'].split()))
        head = dict(panel=panel,file=name,day=r['day'],second=r['second'],
                    density='sparse' if len(ts)<4 else 'dense')
        counts = Counter()
        for ordinal,t in enumerate(ts,1):
            raw = bool((abs(peaks-m-t)<=tol).any())
            w,i = classify(wide,t,tol,raw)
            n,j = classify(narrow,t,tol,raw)
            blocker = ''
            if w=='hit' and n=='blocked':
                old = wide[i-1]
                blocker = next(k+1 for k,p in enumerate(narrow) if abs(p-old)<=2*tol)
                assert narrow[blocker-1] not in wide
            counts[w,n]+=1
            events.append(dict(**head,mark_id=ordinal,wide=w,narrow=n,wide_rank=i,narrow_rank=j,blocker=blocker))
        assert len(ts)==int(r['clean' if panel!='S07' else 'all_n'])
        for a,label in enumerate(['wide','narrow']):
            assert sum(v for pair,v in counts.items() if pair[a]=='hit')==int(r[label+'_13_hits'])
        transitions = {a+'_'+b:counts[a,b] for a in ('hit','later','blocked','absent')
                       for b in ('hit','later','blocked','absent')}
        yield dict(**head,n=1,clean=len(ts),**transitions)


def summarize(rows):
    fraction = sum(r['clean'] for r in rows if r['density']=='dense')/sum(r['clean'] for r in rows)
    for panel in ['S07','Remote','S04']:
        data = [r for r in rows if r['panel']==panel]
        subsets = [('all','',data)]
        for field in ['file','day']:
            for key in sorted({r[field] for r in data}):
                subsets.append((field,key,[r for r in data if r[field]==key]))
                if field=='day':
                    subsets.append(('drop_day',key,[r for r in data if r[field]!=key]))
        for scope,key,sub in subsets:
            rates = {}
            for density in ('sparse','dense','all'):
                part = [r for r in sub if density=='all' or r['density']==density]
                out = {k:sum(r[k] for r in part) for k in list(rows[0])[5:]}
                net = out['blocked_hit']+out['later_hit']-out['hit_later']-out['hit_blocked']
                rates[density] = 100*net/out['clean'] if out['clean'] else None
                adj = None
                if density=='all' and rates['dense'] is not None and rates['sparse'] is not None:
                    adj = fraction*rates['dense']+(1-fraction)*rates['sparse']
                yield dict(panel=panel,scope=scope,key=key,density=density,**out,
                           net=net,per100=rates[density],pooled_dense=fraction,adjusted=adj)


events = []
rows = list(replay())
assert len(rows)==7671
write('marks',events)
write('seconds',rows)
write('summary',list(summarize(rows)))
