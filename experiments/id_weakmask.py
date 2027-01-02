"""Interior #1631 waveform review from fixed JSONL. Replay original decisions too."""
import csv
import json
from pathlib import Path
import sys
import hashlib
import numpy as np
from scipy.signal import butter, sosfiltfilt
import soundfile as sf

here = Path(__file__).resolve().parent
root = Path(sys.argv[1])
fs = 16000
sos = butter(4,(2000,7200),fs=fs,btype="bandpass",output="sos")
methods = "timing winner margin winner_low margin_low winner_high margin_high".split()
with (here/'id-lagtag-windows.jsonl').open() as f:
    blocks = [json.loads(v) for v in f]


def read(panel):
    name = 'id-twoarrays.csv' if panel=='transfer' else 'id-lagtag-interior.csv'
    with (here/name).open() as f:
        return {r['first']:r for r in csv.DictReader(f)}


def waves(panel, manifest):
    folder = root/('dual-audio' if panel=='transfer' else 'dual-interior')
    for key in ('first','second'):
        path = folder/manifest[key]
        if hashlib.sha256(path.read_bytes()).hexdigest()!=manifest[key+'_sha256']:
            raise ValueError(path)
        with sf.SoundFile(path) as f:
            assert f.samplerate==fs and f.channels==4
            yield f.read()[:,1].copy()


def band(x, q):
    v = x[q-800:q+800]
    assert len(v)==1600
    return sosfiltfilt(sos,v)


def corr(x, y):
    c = np.r_[0,np.cumsum(y)]
    ss = np.r_[0,np.cumsum(y*y)]
    v = ss[160:]-ss[:-160]-(c[160:]-c[:-160])**2/160
    r = np.abs(np.correlate(y,x,'valid'))/np.sqrt((x@x)*v)
    assert len(r)==321 and np.isfinite(r).all()
    return float(max(r))


def replay(panel, files):
    current = None
    for b in blocks:
        if b['sample']!=panel:
            continue
        name = b['first']
        manifest = files[name]
        assert b['second']==manifest['second'] and b['offset']==int(manifest['offset'])-51
        if name!=current:
            a,y = waves(panel,manifest)
            current = name
        pool = np.array([round(t*fs) for _,v in b['receiver'] for t in v])
        keys = [v[0] for v in b['seeds']]
        delays = np.array([v[2]*16 for v in b['seeds']])
        for t,k,*_ in b['queries']:
            frame = round(t*fs)
            query = frame+20*b['block']*fs
            r = dict(file=name,day=name.split('.')[1][:8],block=b['block'],sample=query,target=k,
                     outsider=int(k not in keys),call=None,hit=0)
            res = np.min(abs(pool[None,:]-frame-delays[:,None]),axis=1)
            j,l = np.argsort(res)[:2]
            if res[j]<=160<res[l]:
                r.update(call=keys[j],hit=int(keys[j]==k),timing=(res[l]-res[j])/fs)
                x = band(a,query)[768:928]
                x -= x.mean()
                for shift,suffix in [(0,''),(-8000,'_low'),(8000,'_high')]:
                    scores = [corr(x,band(y,query+b['offset']*fs+d+shift)[608:1088])
                              for d in delays]
                    r['winner'+suffix] = scores[j]
                    r['margin'+suffix] = scores[j]-max(scores[:j]+scores[j+1:])
            yield r


def review(rows):
    for name in sorted({r['file'] for r in rows}):
        calls = [r for r in rows if r['file']==name and r['call'] is not None]
        for field in methods:
            for i,r in enumerate(sorted(calls,key=lambda v:(-v[field],v['sample']))):
                r['keep_'+field] = int(i<len(calls)//2)


def key(r):
    return r['file'],int(r['sample'])


def counts(part):
    h = sum(r['hit'] for r in part)
    o = sum(r['outsider'] for r in part)
    return h,o,len(part)-h-o


if __name__ == '__main__':
    old,new = read('transfer'),read('interior')
    for fn in [lambda r:r['first'].split('.')[1][:8],lambda r:r['first'],lambda r:r['second']]:
        assert not {fn(v) for v in old.values()} & {fn(v) for v in new.values()}
    def hashes(files):
        return {r[k+'_sha256'] for r in files.values() for k in ('first','second')}
    assert not hashes(old) & hashes(new)
    with Path(sys.argv[2]).open() as f:
        reference = {key(v):v for v in csv.DictReader(f)}
    original = list(replay('transfer',old))
    review(original)
    assert len(reference)==len(original)==408
    for r in original:
        ref = reference[key(r)]
        assert ref['call']==('' if r['call'] is None else str(r['call']))
        if r['call'] is not None:
            for field,alt in zip(methods[:3]+['margin_low','margin_high'],['timing','winner','margin','minus','plus']):
                assert abs(float(ref[alt])-r[field])<1e-8
                assert int(ref['keep_'+alt])==r['keep_'+field]
    rows = list(replay('interior',new))
    review(rows)
    assert len(rows)==len(set(map(key,rows)))==124 and not set(map(key,rows)) & reference.keys()
    assert counts([r for r in rows if r['call'] is not None])==(75,2,1)
    with (here/'id-weakmask-calls.csv').open('w',newline='') as f:
        w = csv.DictWriter(f, fieldnames=max(rows,key=len).keys(),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    print('original 408 reproduced, interior 124 new, overlapping queries 0, shared file hashes 0, shared dates 0')
    days = sorted({f.split('.')[1][:8] for f in new})
    print('date files blocks known outsiders timing_refused_known timing_refused_out method kept hit outsider wrong lost_hit dropped_out dropped_wrong')
    for day in ['all'] + days + ['-'+d for d in days]:
        part = [r for r in rows if day in ('all',r['day']) or (day.startswith('-') and r['day']!=day[1:])]
        calls = [r for r in part if r['call'] is not None]
        for field in ['all']+methods:
            yes = [r for r in calls if field=='all' or r['keep_'+field]]
            no = [r for r in calls if field!='all' and not r['keep_'+field]]
            n,m = counts(part)[1],counts(calls)[1]
            print(day,len({r['file'] for r in part}),len({(r['file'],r['block']) for r in part}),
                  len(part)-n,n,len(part)-n-len(calls)+m,n-m,field,len(yes),*counts(yes),*counts(no))
