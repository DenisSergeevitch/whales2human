"""Fixed BLE review cutoffs at displaced times with within-file detection context."""
from pathlib import Path
import csv
import hashlib
import json
import sys
import numpy as np
from scipy import signal
import soundfile as sf

HERE = Path(__file__).resolve().parent
DATA, ROOT = map(Path, sys.argv[1:])
SOS = signal.butter(4,(2000,7200),fs=16000,btype='bandpass',output='sos')
SHIFTS = [125*i for i in range(-8,9) if i]


def checked(p,h):
    if hashlib.sha256(p.read_bytes()).hexdigest()!=h:
        raise ValueError(p)
    return p


def read(folder, rec, side):
    path = checked(folder/rec[side],rec[side+'_sha256'])
    with sf.SoundFile(path) as f:
        if f.samplerate!=16000 or f.channels!=4:
            raise ValueError(path)
        return f.read()[:,1].copy()


def dense(x):
    sos = signal.butter(4,(2000,7500),fs=16000,btype='bandpass',output='sos')
    env = abs(signal.hilbert(signal.sosfiltfilt(sos,x).astype(np.float32)))
    z = 10**.4
    score = np.zeros_like(env)
    for i in range(0,len(x),32000):
        e = env[i:i+32000]
        m = np.median(e)
        dev = np.float32(float(np.median(abs(e-m)))*1.4826+1e-12)
        score[i:i+32000] = np.where((e>m+z*dev)&(e/(m+1e-12)>=z),e,0)
    p = signal.find_peaks(score,distance=192)[0]
    return p[(p>=80)&(p+80<len(x))]


def band(x,t):
    v = x[t-800:t+800]
    if len(v)!=1600:
        raise ValueError(t)
    return signal.sosfiltfilt(SOS,v)


def score(x,b,t):
    w = np.lib.stride_tricks.sliding_window_view(band(b,t)[608:1088],160)
    w = w-w.mean(axis=1,keepdims=True)
    s = abs(w@x)/(np.linalg.norm(w,axis=1)*np.linalg.norm(x))
    if not np.isfinite(s).all():
        raise ValueError(t)
    return float(s.max())


def events(panel,name,digest,table,folder):
    with checked(DATA/f'id-{name}-calls.csv',digest).open() as f:
        records = [r for r in csv.DictReader(f) if r['call']]
    with (HERE/table).open() as f:
        manifest = {r['first']: r for r in csv.DictReader(f)}
    for file in sorted({r['file'] for r in records}):
        rec = manifest[file]
        a = read(ROOT/folder,rec,'first')
        b = read(ROOT/folder,rec,'second')
        peaks = dense(b)
        group = [r for r in records if r['file']==file]
        gate = sorted([(float(r['winner']),-int(r['sample']),-i) for i,r in enumerate(group)],reverse=True)[len(group)//2-1]
        centers = []
        work = []
        for i,r in enumerate(group):
            w = windows[file,int(r['block'])]
            if w['second']!=rec['second'] or w['offset']!=int(rec['offset'])-51:
                raise ValueError(file)
            _,track,ms,*_ = next(s for s in w['seeds'] if s[0]==int(r['call']))
            sample = int(r['sample'])
            center = sample+16000*w['offset']+16*ms
            start = 16000*(20*w['block']+w['offset'])
            marks = [(start+round(t*16000),k) for k,times in w['receiver'] for t in times]
            if not any(abs(t-center)<=160 for t,k in marks):
                raise ValueError('timing')
            if 'dense' in w:
                cached = [start+round(t*16000) for t in w['dense']]
                if cached!=list(peaks[(peaks>=start)&(peaks<start+320000)]):
                    raise ValueError('dense')
            centers.append(center)
            work.append((w,track,sample,center,start,marks))
        for i,(w,track,sample,center,start,marks) in enumerate(work):
            r = group[i]
            x = band(a,sample)[768:928]
            x -= x.mean()
            main = int((float(r['winner']),-sample,-i)>=gate)
            if main!=int(r['keep_winner']) or abs(score(x,b,center)-float(r['winner']))>1e-8:
                raise ValueError('winner replay')
            for ms in SHIFTS:
                u = center+16*ms
                if not start+800<=u<=start+320000-800:
                    raise ValueError('block')
                s = score(x,b,u)
                if panel=='interior' and abs(ms)==500 and abs(s-float(r['winner_low' if ms<0 else 'winner_high']))>1e-8:
                    raise ValueError('shift replay')
                near = [(t,k) for t,k in marks if abs(t-u)<=160]
                raw = peaks[peaks.searchsorted(u-192):peaks.searchsorted(u+288)]
                inner = [int(t) for t in raw if abs(t-u)<=160]
                empty = not len(raw) and not any(-192<=t-u<=287 for t,k in marks)
                kind = 'pooled' if near else 'peak' if inner else 'blank'
                overlap = any(j!=i and abs(c-u)<480 for j,c in enumerate(centers))
                yield dict(panel=panel,file=file,day=file[8:16],query=i,sample=sample,shift=ms,
                           center=u,original=main,threshold=gate[0],score=s,passed=int((s,-sample,-i)>=gate),
                           kind=kind,strict=int(empty),linked=int(any(k==track for t,k in near)),
                           overlap=int(overlap),pooled=' '.join(map(str,sorted({t for t,k in near}))),
                           dense=' '.join(map(str,inner)))


source = checked(HERE/'id-lagtag-windows.jsonl','972e061035e0fc9bd910ef6cd1e7d6546caa556be00b2ca6f50d79ed67a8a6d0')
windows = {(r['first'],r['block']):r for r in map(json.loads,source.read_text().splitlines())}
rows = list(events('transfer','weakrecover','b4f18eef5a038a332b36cce3156164405de5cbe66f97595d4bf2601699707dff','id-twoarrays.csv','dual-audio'))
rows.extend(events('interior','weakmask','dc66b0458a9ad34c65296d49b572f278ec2009b6f636f9fa0feb3ab81709032f','id-lagtag-interior.csv','dual-interior'))
if len(rows)!=322*16:
    raise ValueError('missing rows')
with (HERE/'id-weakdecoy-scores.csv').open('w') as f:
    writer = csv.DictWriter(f, fieldnames=rows[0],lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
