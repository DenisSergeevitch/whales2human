"""One extra review. Input and peak routines shared with guardcost."""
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
    with (here/f'id-guardreview-{key}.csv').open('w',newline='') as f:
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


root,anchors,mono,other = map(Path,sys.argv[1:5])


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


def candidates(wide, narrow, tol):
    fixed = wide[:13]
    base = wide[13] if len(wide)>13 else None
    rank, extra = next(((i,p) for i,p in enumerate(narrow,1)
                        if all(abs(q-p)>2*tol for q in fixed)), (0,None))
    return base,extra,rank


def compare(wide, narrow, tol, ts):
    fixed = wide[:13]
    base,extra,rank = candidates(wide,narrow,tol)
    def match(p):
        return next((t for t in ts if abs(p-t)<=tol),None) if p is not None else None
    old = set(map(match,fixed))-{None}
    a,b = match(base),match(extra)
    assert a not in old and b not in old
    i,j = int(a is not None),int(b is not None)
    later = next((k for k,p in enumerate(wide,1) if b is not None and abs(p-b)<=tol),0)
    assert not later or later>13
    ids = {t:i for i,t in enumerate(ts,1)}
    return dict(rank=rank,base_id=ids.get(a),extra_id=ids.get(b),wide_rank=later,
                seconds=1,clean=len(ts),initial=len(old),same=int(base is not None and base==extra),
                base_empty=int(base is None),extra_empty=int(extra is None),
                base_hits=i,extra_hits=j,base_unmatched=int(base is not None)-i,
                extra_unmatched=int(extra is not None)-j,wins=j*(1-i),losses=i*(1-j),
                both=i*j,unblocked=j*int(not later),net=j-i)


def lists(z,fs):
    tol,m = fs//500,fs//50
    peaks = find_peaks(z)[0]
    peaks = peaks[(peaks>=m)&(peaks<m+fs)]
    order = (peaks[np.argsort(-z[peaks],kind='stable')]-m).tolist()
    wide = admitted(order,fs,fs//100)
    narrow = admitted(order,fs,2*tol)
    return wide,narrow


def replay():
    reference = table(Path(sys.argv[5]),'bccd62068a9737eac8b2424d0bf2ea3f29e7793d6693a42bcf941089678b040f')
    filters = {fs:butter(4,(3000,20000),btype='bandpass',fs=fs,output='sos') for fs in (44100,60000,96000)}
    for (panel,name,r,fs,x,ts),ref in zip(segments(),reference,strict=True):
        tol,m = fs//500,fs//50
        z = abs(sosfiltfilt(filters[fs],x))
        wide,narrow = lists(z,fs)
        assert wide[:13]==list(map(int,r['wide_picks'].split()))
        assert narrow[:13]==list(map(int,r['narrow_picks'].split()))
        head = dict(panel=panel,file=name,day=r['day'],second=r['second'],
                    density='sparse' if len(ts)<4 else 'dense')
        assert all(ref[k]==v for k,v in head.items())
        info = compare(wide,narrow,tol,ts)
        assert info['clean']==int(ref['clean']) and info['initial']==int(r['wide_13_hits'])
        yield dict(**head,**info)


def summarize(rows):
    keys = list(rows[0])[list(rows[0]).index('seconds'):]
    for panel in ['S07','Remote','S04']:
        data = [r for r in rows if r['panel']==panel]
        subsets = [('all','',data)]
        for field in ['file','day']:
            for key in sorted({r[field] for r in data}):
                subsets.append((field,key,[r for r in data if r[field]==key]))
                if field=='day':
                    subsets.append(('drop_day',key,[r for r in data if r[field]!=key]))
        for scope,key,sub in subsets:
            for density in ('sparse','dense','all'):
                part = [r for r in sub if density=='all' or r['density']==density]
                out = {k:sum(r[k] for r in part) for k in keys}
                yield dict(panel=panel,scope=scope,key=key,density=density,**out)


if __name__ == '__main__':
    rows = list(replay())
    assert len(rows)==7671
    write('seconds',rows)
    write('summary',list(summarize(rows)))
