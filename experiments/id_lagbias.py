"""Rebuild waveform scores from frozen pooled timing windows."""
from pathlib import Path
import csv
import hashlib
import json
import sys

import numpy as np
from scipy.signal import butter, sosfiltfilt
import soundfile as sf

HERE = Path(__file__).resolve().parent
SOS = butter(4, (2000,7200), btype='bandpass', fs=16000, output='sos')
METHODS = ['winner','margin','minus_w','minus_m','plus_w','plus_m','near']


def verify(p, digest):
    if hashlib.sha256(p.read_bytes()).hexdigest() != digest:
        raise ValueError(p)


def read(root, r, key):
    p = root / r[key]
    verify(p, r[key+'_sha256'])
    with sf.SoundFile(p) as f:
        if f.samplerate != 16000 or f.channels != 4:
            raise ValueError(p)
        return f.read()[:,1].copy()


def band(x, t):
    v = x[t-800:t+800]
    if len(v)!=1600:
        raise ValueError(t)
    return sosfiltfilt(SOS, v)


def correlation(x, y, t):
    windows = np.lib.stride_tricks.sliding_window_view(band(y,t)[608:1088],160)
    windows = windows - windows.mean(axis=1,keepdims=True)
    scores = abs(windows @ x)/(np.linalg.norm(windows,axis=1)*np.linalg.norm(x))
    if len(scores)!=321 or not np.isfinite(scores).all():
        raise ValueError(t)
    return float(scores.max())


def replay(root, mask):
    table = HERE/'id-twoarrays.csv'
    marks = HERE/'id-lagtag-windows.jsonl'
    verify(table,'c3cb5dac4a2608fefb151a50a1d8bd1658ab129385b212fe4bfbf4a278315dca')
    verify(marks,'972e061035e0fc9bd910ef6cd1e7d6546caa556be00b2ca6f50d79ed67a8a6d0')
    with table.open() as f:
        manifest = {r['first']: r for r in csv.DictReader(f)}
    windows = [json.loads(l) for l in marks.read_text().splitlines()]
    for name in sorted({w['first'] for w in windows if w['sample']=='transfer'}):
        item = manifest[name]
        a, b = read(root,item,'first'), read(root,item,'second')
        for w in windows:
            if w['sample']!='transfer' or w['first']!=name:
                continue
            if (item['second'],int(item['offset'])-51)!=(w['second'],w['offset']):
                raise ValueError(name)
            lags = {s[0]:s[2]*16 for s in w['seeds']}
            pool = sorted({round(t*16000) for _,times in w['receiver'] for t in times})
            times = [round(q[0]*16000) for q in w['queries']]
            for i, q in enumerate(w['queries']):
                t, label = times[i], q[1]
                if mask and label not in lags:
                    continue
                keys = [k for k in lags if not mask or k!=label]
                ranks = sorted((min((abs(u-t-lags[k]),u) for u in pool), k) for k in keys)
                sample = w['block']*320000+t
                row = dict(file=name,day=name[8:16],block=w['block'],index=i,sample=sample,target=label,
                           kind='mask' if mask else 'known' if label in lags else 'outside',called=0)
                if sum(d<=160 for (d,u),k in ranks)==1:
                    (dist,event), win = ranks[0]
                    rival = any(abs(event-u-lags[k])<=160 for j,u in enumerate(times) if j!=i for k in keys)
                    row.update(called=1,seed=win,hit=int(win==label),near=-dist,conflict=int(rival),
                               original_hit_count=sum(min(abs(u-t-d) for u in pool)<=160 for d in lags.values()))
                    x = band(a,sample)[768:928]
                    x = x-x.mean()
                    for dt,field,margin in [(0,'winner','margin'),(-8000,'minus_w','minus_m'),(8000,'plus_w','plus_m')]:
                        values = {k:correlation(x,b,sample+w['offset']*16000+lag+dt) for k,lag in lags.items()}
                        row[field] = values[win]
                        row[margin] = values[win]-max(v for k,v in values.items() if k!=win)
                        if len(keys)>1:
                            row[margin+'_avail'] = values[win]-max(values[k] for k in keys if k!=win)
                yield row


def key(r,m):
    return r[m],-r['sample'],-r['index']


def write(name, rows):
    with (HERE/f'id-lagbias-{name}.csv').open('w') as f:
        writer = csv.DictWriter(f, fieldnames=max(rows,key=len), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


if __name__ == '__main__':
    rows = list(replay(Path(sys.argv[1]),False))
    calls = [r for r in rows if r['called']]
    if (len(rows), len(calls), sum(r['hit'] for r in calls))!=(408,244,216):
        raise ValueError('original replay')
    cuts = {}
    for name in sorted({r['file'] for r in calls}):
        part = [r for r in calls if r['file']==name]
        cuts[name] = {m:key(sorted(part,key=lambda r:key(r,m),reverse=True)[len(part)//2-1],m) for m in METHODS}
    hits = {}
    for m in METHODS:
        selected = [r for r in calls if key(r,m)>=cuts[r['file']][m]]
        hits[m] = sum(r['hit'] for r in selected)
        print(m,len(selected),hits[m],sum(r['kind']=='outside' for r in selected))
        if len(selected)!=120:
            raise ValueError(m)
    if [hits[m] for m in ('winner','margin','minus_m','plus_m')]!=[120,119,105,104]:
        raise ValueError(hits)
    (HERE/'id-lagbias-cuts.json').write_text(json.dumps(cuts,indent=2)+'\n')
    write('natural',rows)
