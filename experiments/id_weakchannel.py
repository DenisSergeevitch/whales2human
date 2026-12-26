"""Fixed timing decisions and ten BLE channel pairs. No waveform tuning."""
import csv
from hashlib import sha256
import json
from pathlib import Path
import sys
import numpy as np
from scipy import signal
import soundfile as sf

HERE = Path(__file__).resolve().parent
DATA, ROOT = map(Path, sys.argv[1:])
SOS = signal.butter(4,(2000,7200),fs=16000,btype='bandpass',output='sos')
SAME = ('11','22','33','44')
PAIRS = SAME+('12','32','42','21','23','24')


def checked(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    return path


def read(folder, record, field):
    p = checked(folder/record[field],record[field+'_sha256'])
    with sf.SoundFile(p) as f:
        if f.channels!=4 or f.samplerate!=16000:
            raise ValueError(p)
        return f.read()


def cut(x,t):
    v = x[t-800:t+800]
    if v.shape!=(1600,4):
        raise ValueError(t)
    return signal.sosfiltfilt(SOS,v,axis=0)


def scores(a,b,t,u):
    x = cut(a,t)[768:928]
    x = x-x.mean(axis=0)
    y = cut(b,u)[608:1088]
    w = np.lib.stride_tricks.sliding_window_view(y,160,axis=0)
    w = w-w.mean(axis=2,keepdims=True)
    coef = (w @ x)/(np.linalg.norm(w,axis=2)[:,:,None]*np.linalg.norm(x,axis=0))
    if coef.shape!=(321,4,4) or not np.isfinite(coef).all():
        raise ValueError('bad cut')
    return {p:float(np.max(abs(coef[:,int(p[1])-1,int(p[0])-1]))) for p in PAIRS}


def run(panel,name,digest,table,folder):
    with checked(DATA/f'id-{name}-calls.csv',digest).open() as f:
        frozen = list(csv.DictReader(f))
    lookup = {(r['file'],int(r['sample']),int(r['target'])):r for r in frozen}
    with (HERE/table).open() as f:
        manifest = {r['first']: r for r in csv.DictReader(f)}
    rows = []
    for file in sorted({r['file'] for r in frozen}):
        rec = manifest[file]
        a = read(ROOT/folder,rec,'first')
        b = read(ROOT/folder,rec,'second')
        calls = []
        for w in windows:
            if w['first']!=file or w['sample']!=panel:
                continue
            if (w['second'],w['offset'])!=(rec['second'],int(rec['offset'])-51):
                raise ValueError(file)
            pool = {round(t*16000) for _,times in w['receiver'] for t in times}
            seeds = {s[0]:16*s[2] for s in w['seeds']}
            for i,(t,k,*_) in enumerate(w['queries']):
                local = round(t*16000)
                sample = local+w['block']*320000
                gold = lookup.pop((file,sample,k))
                links = [j for j,d in seeds.items() if min(abs(u-local-d) for u in pool)<=160]
                pick = links[0] if len(links)==1 else None
                if gold['call']!=('' if pick is None else str(pick)):
                    raise ValueError('timing gate')
                row = dict(panel=panel,file=file,day=file[8:16],sample=sample,index=i,called=int(pick is not None),
                           outside=int(k not in seeds),hit=int(k==pick))
                if pick is not None:
                    u = sample+w['offset']*16000+seeds[pick]
                    row.update(scores(a,b,sample,u))
                    if abs(row['22']-float(gold['winner']))>1e-8:
                        raise ValueError('waveform replay')
                    row['original'] = int(gold['keep_winner'])
                    calls.append(row)
                rows.append(row)
        del a,b
        for p in PAIRS:
            for j,r in enumerate(sorted(calls,key=lambda v:(-v[p],v['sample'],v['index']))):
                r['keep'+p] = int(j<len(calls)//2)
        for r in calls:
            if r['original']!=r['keep22']:
                raise ValueError('quota')
            r['keepall'] = int(all(r['keep'+p] for p in SAME))
            r['keepany'] = int(any(r['keep'+p] for p in SAME))
    if lookup:
        raise ValueError('unused marks')
    return rows


def report(label,data):
    calls = [r for r in data if r['called']]
    result = {}
    for method in PAIRS+('all','any'):
        key = 'keep'+method
        selected = [r for r in calls if r[key]]
        out = sum(r['outside'] for r in selected)
        hits = sum(r['hit'] for r in selected)
        result[method] = hits
        added = [r for r in selected if not r['original']]
        lost = [r for r in calls if r['original'] and not r[key]]
        print(label,method,len(data)-sum(r['outside'] for r in data),sum(r['outside'] for r in data),
              len(calls),len(selected),hits,len(selected)-hits-out,out,len(added),len(lost),
              sum(r['hit'] for r in added),sum(r['hit'] for r in lost))
    print(label,'minimum_hits_same_all',min(result[p] for p in SAME),min(result[p] for p in PAIRS))


source = checked(HERE/'id-lagtag-windows.jsonl','972e061035e0fc9bd910ef6cd1e7d6546caa556be00b2ca6f50d79ed67a8a6d0')
windows = list(map(json.loads,source.read_text().splitlines()))
transfer = run('transfer','weakrecover','b4f18eef5a038a332b36cce3156164405de5cbe66f97595d4bf2601699707dff','id-twoarrays.csv','dual-audio')
interior = run('interior','weakmask','dc66b0458a9ad34c65296d49b572f278ec2009b6f636f9fa0feb3ab81709032f','id-lagtag-interior.csv','dual-interior')
with (HERE/'id-weakchannel-decisions.csv').open('w') as f:
    writer = csv.DictWriter(f, fieldnames=max(transfer,key=len), lineterminator='\n')
    writer.writeheader()
    writer.writerows(transfer+interior)
print('sample AB known outside timing selected hits wrong outsider_calls added lost gained_hits lost_hits')
for panel,data in [('transfer',transfer),('interior',interior)]:
    report(panel,data)
    days = {r['day'] for r in data}
    if panel=='interior':
        days.add('20191106')
    for day in sorted(days):
        report(day,[r for r in data if r['day']==day])
