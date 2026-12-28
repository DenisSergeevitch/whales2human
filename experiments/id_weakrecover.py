"""Re-review #1631 pooled calls without changing candidate or timing selection."""
from pathlib import Path
import csv
import hashlib
import sys
import numpy as np
from scipy.signal import butter, sosfiltfilt
import soundfile as sf

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
import id_lagtag as lt
import id_twoarrays as old
lt.old = old
root = Path(sys.argv[1])
fs = 16000
sos = butter(4, (2000,7200), fs=fs, btype="bandpass", output="sos")
tracks = {}
with (here/'id-twoarrays-main-marks.tsv').open() as f:
    for r in csv.DictReader(f, delimiter='\t'):
        if r['track'] != '-':
            tracks.setdefault(r['file'], {})[int(r['track'])] = np.cumsum(
                list(map(int, r['sample_deltas'].split(',')))) / fs


def read(r, field):
    p = root/r[field]
    if hashlib.sha256(p.read_bytes()).hexdigest() != r[field+'_sha256']:
        raise ValueError(p)
    with sf.SoundFile(p) as f:
        assert f.samplerate == fs and f.channels == 4
        return f.read()[:,1].copy()


def series(name, start):
    block = {}
    for key, times in sorted(tracks[name].items()):
        v = times[(times >= start) & (times < start+20)]
        if len(v):
            block[key] = v-start
    return block


def band(wave, sample):
    v = wave[sample-800:sample+800]
    assert len(v) == 1600
    return sosfiltfilt(sos, v)


def score(x, y):
    w = np.lib.stride_tricks.sliding_window_view(y, 160)
    w = w-w.mean(axis=1, keepdims=True)
    s = np.abs(w@x)/(np.linalg.norm(w, axis=1)*np.linalg.norm(x))
    assert len(s)==321 and np.isfinite(s).all()
    return float(s.max())


def replay():
    seen = set()
    with (here/'id-twoarrays.csv').open() as f:
        pairs = list(csv.DictReader(f))
    for r in pairs:
        name = r['first']
        day = name.split('.')[1][:8]
        if day not in seen:
            seen.add(day)
            continue
        waves = None
        offset = int(r['offset'])-51
        for i in range(9):
            start = i*20
            a = series(name,start)
            b = series(r['second'],start+offset)
            links = lt.seeds(a,b)
            if len(links)<2:
                continue
            pool = np.concatenate(list(b.values()))
            keys = list(links)
            lag = np.array([links[k][1] for k in keys])
            for t,k in sorted((t,k) for k,v in a.items() for t in v if 12.02<=t<16):
                call = lt.choose(t,keys,lag,pool)
                q = round((t+start)*fs)
                row = dict(day=day,file=name,block=i,sample=q,target=k,
                           outsider=int(k not in keys),call=call,hit=int(call==k))
                if call is not None:
                    if waves is None:
                        waves = read(r,'first'),read(r,'second')
                    j = keys.index(call)
                    res = np.min(abs(pool[None,:]-(t+lag[:,None])),axis=1)
                    row['timing'] = np.delete(res,j).min()-res[j]
                    row['overlap'] = int(np.min(abs(np.delete(lag,j)-lag[j]))<=.0200000001)
                    x = band(waves[0],q)[768:928]
                    x = x-x.mean()
                    for dt,field in [(0,'margin'),(-8000,'minus'),(8000,'plus')]:
                        s = [score(x,band(waves[1],q+round((offset+d)*fs)+dt)[608:1088])
                             for d in lag]
                        row[field] = s[j]-max(s[:j]+s[j+1:])
                        if not dt:
                            row['winner'] = s[j]
                yield row


rows = list(replay())
calls = [r for r in rows if r['call'] is not None]
assert (len(rows),sum(r['outsider'] for r in rows),len(calls),
        sum(r['hit'] for r in calls),sum(r['outsider'] for r in calls)) == (408,122,244,216,24)
methods = 'timing winner minus plus margin'.split()
for name in sorted({r['file'] for r in rows}):
    part = [r for r in calls if r['file']==name]
    for field in methods:
        for i,r in enumerate(sorted(part,key=lambda r:(-r[field],r['sample']))):
            r['keep_'+field] = int(i<len(part)//2)
with (here/'id-weakrecover-calls.csv').open('w',newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(calls[0]), lineterminator='\n')
    w.writeheader()
    w.writerows(rows)


def counts(part):
    h = sum(r['hit'] for r in part)
    o = sum(r['outsider'] for r in part)
    return h,o,len(part)-h-o


days = sorted({r['day'] for r in rows})
print('date files blocks known outsiders timing_refused_known timing_refused_out overlap method kept hit outsider wrong lost_hit dropped_out dropped_wrong')
for d in ['all'] + days + ['-'+v for v in days]:
    part = [r for r in rows if d in ('all',r['day']) or (d.startswith('-') and r['day']!=d[1:])]
    offered = [r for r in part if r['call'] is not None]
    for field in ['all'] + methods:
        yes = [r for r in offered if field=='all' or r['keep_'+field]]
        no = [r for r in offered if field!='all' and not r['keep_'+field]]
        n = counts(part)[1]
        m = counts(offered)[1]
        print(d,len({r['file'] for r in part}),len({(r['file'],r['block']) for r in part}),
              len(part)-n,n,len(part)-n-len(offered)+m,n-m,sum(r['overlap'] for r in offered),
              field,len(yes),*counts(yes),*counts(no))
