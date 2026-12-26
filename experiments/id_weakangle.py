"""Internal timing at receiver B. Do not retain track membership of late B events."""
import csv
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import sys
import numpy as np
from scipy import signal
import soundfile as sf

HERE = Path(__file__).resolve().parent
DATA, ROOT = map(Path, sys.argv[1:])
SOS = signal.butter(4,(2000,7500),fs=16000,btype='bandpass',output='sos')
WAVE = signal.butter(4,(2000,7200),fs=16000,btype='bandpass',output='sos')
METHODS = ('angle','integer','winner','timing')


def checked(path, expected):
    if hashlib.sha256(path.read_bytes()).hexdigest()!=expected:
        raise ValueError(path)
    return path


def read(folder,rec,k):
    path = checked(folder/rec[k],rec[k+'_sha256'])
    with sf.SoundFile(path) as f:
        if f.channels!=4 or f.samplerate!=16000:
            raise ValueError(path)
        return f.read()


def cut(x,t,sos):
    v = x[t-800:t+800]
    if len(v)!=1600:
        raise ValueError(t)
    return signal.sosfiltfilt(sos,v,axis=0)


def waveform(a,b,t,u):
    x = cut(a[:,1],t,WAVE)[768:928]
    x = x-x.mean()
    w = np.lib.stride_tricks.sliding_window_view(cut(b[:,1],u,WAVE)[608:1088],160)
    w = w-w.mean(axis=1,keepdims=True)
    s = np.abs(w@x)/(np.linalg.norm(w,axis=1)*np.linalg.norm(x))
    if not np.isfinite(s).all():
        raise ValueError(t)
    return float(s.max())


def delays(b,t):
    v = cut(b,t,SOS)
    x = v[736:864,0]
    result = []
    for c in (1,2,3):
        w = np.lib.stride_tricks.sliding_window_view(v[728:872,c],128)
        rho = (w@x)/np.maximum(1e-20,np.linalg.norm(w,axis=1)*np.linalg.norm(x))
        i = int(rho.argmax())
        d = 0.
        if 0<i<16 and np.count_nonzero(rho==rho[i])==1:
            left,peak,right = rho[i-1:i+2]
            den = left-2*peak+right
            if den < -1e-12:
                d = .5*(left-right)/den
        if abs(d)>.5:
            raise ValueError(t)
        result.append((i-8+d,i-8))
    return np.array(result)


def blind(w):
    base = 320000*w['block']+16000*w['offset']
    pool = sorted({base+round(t*16000) for _,times in w['receiver'] for t in times})
    train = {k:[base+round(t*16000) for t in times if t<10] for k,times in w['receiver']}
    seeds = {j:(16*ms,train[k]) for j,k,ms,*_ in w['seeds']}
    if any(len(ts)<4 for d,ts in seeds.values()):
        raise ValueError('early support')
    return pool,seeds


def key(r,m):
    return r[m],-r['sample'],-r['index']


def run(panel,name,digest,table,folder):
    with checked(DATA/f'id-{name}-calls.csv',digest).open() as f:
        saved = list(csv.DictReader(f))
    lookup = {(r['file'],int(r['sample']),int(r['target'])):r for r in saved}
    with (HERE/table).open() as f:
        manifest = {r['first']:r for r in csv.DictReader(f)}
    rows = []
    for file in sorted({r['file'] for r in saved}):
        rec = manifest[file]
        a,b = [read(ROOT/folder,rec,k) for k in ('first','second')]
        @lru_cache(None)
        def feature(t):
            return delays(b,t)
        calls = []
        for w in windows:
            if w['first']!=file or w['sample']!=panel:
                continue
            if w['second']!=rec['second'] or w['offset']!=int(rec['offset'])-51:
                raise ValueError(file)
            pool,seeds = blind(w)
            refs = {k:np.median([feature(t) for t in ticks],axis=0) for k,(_,ticks) in seeds.items()}
            for i,(t,label,*_) in enumerate(w['queries']):
                sample = w['block']*320000+round(t*16000)
                gold = lookup.pop((file,sample,label))
                centers = {k:sample+w['offset']*16000+d for k,(d,_) in seeds.items()}
                choices = {k:min((abs(u-v),u) for u in pool) for k,v in centers.items()}
                for mask in range(1+int(label in seeds)):
                    valid = [k for k,(d,u) in choices.items() if d<=160 and not (mask and k==label)]
                    pick = valid[0] if len(valid)==1 else None
                    if not mask and gold['call']!=('' if pick is None else str(pick)):
                        raise ValueError('timing')
                    row = dict(panel=panel,file=file,day=file[8:16],sample=sample,index=i,
                               kind='mask' if mask else 'known' if label in seeds else 'outside',
                               called=int(pick is not None),hit=int(pick==label))
                    if pick is not None:
                        d,u = choices[pick]
                        delta = np.linalg.norm(feature(u)-refs[pick],axis=0)
                        row.update(seed=pick,event=u,angle=-float(delta[0]),integer=-float(delta[1]),
                                   winner=waveform(a,b,sample,centers[pick]),timing=-d)
                        if not mask:
                            if abs(float(gold['winner'])-row['winner'])>1e-8:
                                raise ValueError('winner')
                            row['original'] = int(gold['keep_winner'])
                        else:
                            row['original'] = ''
                        calls.append(row)
                    rows.append(row)
        natural = [r for r in calls if r['kind']!='mask']
        for m in METHODS:
            threshold = sorted(key(r,m) for r in natural)[-(len(natural)//2)]
            for r in calls:
                r['keep_'+m] = int(key(r,m)>=threshold)
            if sum(r['keep_'+m] for r in natural)!=len(natural)//2:
                raise ValueError('budget')
        if any(r['original']!=r['keep_winner'] for r in natural):
            raise ValueError('wave replay')
        del a,b
    if lookup:
        raise ValueError('unused')
    return rows


inp = checked(HERE/'id-lagtag-windows.jsonl','972e061035e0fc9bd910ef6cd1e7d6546caa556be00b2ca6f50d79ed67a8a6d0')
windows = list(map(json.loads,inp.read_text().splitlines()))
rows = []
for panel,args,total in [
    ('transfer',('weakrecover','b4f18eef5a038a332b36cce3156164405de5cbe66f97595d4bf2601699707dff','id-twoarrays.csv','dual-audio'),(244,33)),
    ('interior',('weakmask','dc66b0458a9ad34c65296d49b572f278ec2009b6f636f9fa0feb3ab81709032f','id-lagtag-interior.csv','dual-interior'),(78,6))
]:
    part = run(panel,*args)
    if tuple(sum(r['called'] for r in part if (r['kind']=='mask')==m) for m in (False,True))!=total:
        raise ValueError('mask replay')
    rows.extend(part)
with (HERE/'id-weakangle-decisions.csv').open('w') as f:
    writer = csv.DictWriter(f, fieldnames=max(rows,key=len), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
