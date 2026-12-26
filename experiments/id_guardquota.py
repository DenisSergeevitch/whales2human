"""Fixed quota per file or S07 day, with guardreview inputs."""
from collections import Counter, defaultdict
from hashlib import file_digest
from pathlib import Path
import csv
import sys
import runpy
import numpy as np
from scipy.signal import butter,sosfiltfilt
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
    with (here/f'id-guardquota-{key}.csv').open('w',newline='') as f:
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
                yield panel,name,r,fs,x,cells[j],(j*fs,len(f))

    refs = table(anchors,'5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
    shifts,marks = defaultdict(dict),defaultdict(list)
    freq = Counter(r['window'] for r in refs)
    for r in refs:
        c,i,t = r['component'],r['clip'],int(r['offset'])
        shifts[c][i] = t
        marks[c].append((int(r['local'])+t,r["window"],meta[i]))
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
        labels = [(t-origin-j*fs,i,freq[w]==1 and sum(abs(t-u)<=441 for u,_,_ in marks[c])==1)
                  for t,w,i in marks[c] if (t-origin)//fs==j]
        yield 'S07',c,r,fs,x,labels,(j*fs,len(y))


meta = {r['clip']:r['label'] for r in table(here/'id-pooledlag-features.csv',
        '3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')}


def lower(labels,x,fs,bounds):
    beg,end = bounds
    a,b = round(.002*fs),round(.008*fs)
    levels = defaultdict(list)
    for t,i,_ in labels:
        if beg+t-a<0 or beg+t+b>end:
            return None
        levels[i].append(x[fs//50+t-a:fs//50+t+b].std())
    if len(levels)!=2:
        return None
    (p,i),(q,_) = sorted((np.median(v),i) for i,v in levels.items())
    return i if p<q else None


def extract():
    review = runpy.run_path(str(here/'id_guardreview.py'))
    refs = table(Path(sys.argv[5]),'ddcb8545954affbd8cf5e1db6802726fe2934861895ec094fbf41b5f8872c267')
    filters = {fs:butter(4,(3000,20000),btype='bandpass',fs=fs,output='sos') for fs in (44100,60000,96000)}
    for (panel,name,r,fs,x,labels,bounds),ref in zip(segments(),refs,strict=True):
        assert (panel,name,r['day'],r['second'])==tuple(ref[k] for k in ('panel','file','day','second'))
        filtered = abs(sosfiltfilt(filters[fs],x))
        wide,narrow = review['lists'](filtered,fs)
        base,extra,rank = review['candidates'](wide,narrow,fs//500)
        assert rank==int(ref['rank'])
        z = filtered[fs//50:fs//50+fs]
        ts = {t:i for t,i,ok in labels if ok}
        fixed = list(map(int,r['wide_picks'].split()))
        assert wide[:13]==fixed
        ids = {t:k for k,t in enumerate(sorted(ts),1)}
        initial = {t for t in ts if min(abs(t-p) for p in fixed)<=fs//500}
        assert len(ts)==int(ref['clean']) and len(initial)==int(ref['initial'])
        low = lower(labels,x,fs,bounds)
        def both(hits):
            count = Counter(ts[t] for t in hits)
            ok = panel!='S07' or len({i for t,i,_ in labels})==2
            return int(ok and sum(n>=2 for n in count.values())>=2)
        assert both(initial)==int(r['wide_13_supported' if panel=='S07' else 'wide_13_both'])
        if panel!='S07' and len(labels)<=12:
            assert (low is not None)==bool(int(r['in_n'])), (name,r['second'],labels,low,r['in_n'])
            assert sum(ts[t]==low for t in initial)==int(r['wide_13_in_quiet'])
        row = dict(panel=panel,file=name,day=r['day'],second=int(r['second']),
                   seconds=1,clean=len(ts),initial=len(initial),pairs=both(initial),
                   levels=int(low is not None),quiet=sum(i==low for i in ts.values()),
                   quiet_initial=sum(ts[t]==low for t in initial))
        for mode,p in [('base',base),('extra',extra)]:
            hit = {t for t in ts if abs(p-t)<=fs//500}
            assert not hit&initial and len(hit)==int(ref[mode+'_hits'])
            assert [ids[t] for t in hit]==[int(k) for k in ref[mode+'_id'].split()]
            row.update({mode+'_height':float(z[p]),mode+'_hits':len(hit),
                        mode+'_pairs':both(initial|hit)-both(initial),
                        mode+'_quiet':sum(ts[t]==low for t in hit)})
        yield row


def allocate(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[r['panel'],r['day'] if r['panel']=='S07' else r['file']].append(r)
    for block in groups.values():
        n = len(block)
        k = (n+9)//10
        for mode in ('base','extra'):
            order = sorted(block,key=lambda r:(-r[mode+'_height'],int(r['file']) if r['panel']=='S07' else 0,r['second']))
            for rank,r in enumerate(order,1):
                r[mode+'_rank'] = rank
                r[mode+'_keep'] = int(rank<=k)
                r['chance'] = k/n


def summary(rows):
    for panel in ('S07','Remote','S04'):
        group = [r for r in rows if r['panel']==panel]
        parts = [('all','',group)]
        for day in sorted({r['day'] for r in group}):
            parts.append(('day',day,[r for r in group if r['day']==day]))
            parts.append(('drop_day',day,[r for r in group if r['day']!=day]))
        if panel!='S07':
            for name in sorted({r['file'] for r in group}):
                parts.append(('file',name,[r for r in group if r['file']==name]))
        for scope,key,part in parts:
            fields = ('seconds','clean','initial','pairs','levels','quiet','quiet_initial')
            out = {k:sum(r[k] for r in part) for k in fields}
            for mode in ('base','extra'):
                picked = [r for r in part if r[mode+'_keep']]
                if mode=='base':
                    out['slots'] = len(picked)
                    out['held'] = len(part)-len(picked)
                assert len(picked)==out['slots']
                for metric in ('hits','pairs','quiet'):
                    field = mode+'_'+metric
                    out[field] = sum(r[field] for r in picked)
                    out[field+'_random'] = round(sum(r[field]*r['chance'] for r in part),8)
                out[mode+'_miss'] = len(picked)-out[mode+'_hits']
            yield dict(panel=panel,scope=scope,key=key,**out)


rows = list(extract())
assert len(rows)==7671
allocate(rows)
write('seconds',[{k:v for k,v in r.items() if not k.endswith('_height')} for r in rows])
write('summary',list(summary(rows)))
