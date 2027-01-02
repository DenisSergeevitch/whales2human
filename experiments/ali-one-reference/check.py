"""One-name reference test in two recordings of the same audiovisual encounter."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from hashlib import sha256
from itertools import product
from pathlib import Path
import sys
import wave

import numpy as np

SESSIONS = ('081356','085452')
TEST = (3,4,8,9)
TRAIN = {3:(7,), 4:(7,), 8:(1,2), 9:(1,2)}
PAIR = {1:(1,), 2:(2,), 3:(3,4), 4:(6,5), 7:(7,), 8:(8,9), 9:(11,10)}
FS = 256000


def rows(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def select(root, session, lookup):
    table = rows(root/'ground_truth_acoustic'/f'20230504_{session}_validated_clicks.csv')
    times = [Decimal(r['T_H0']) for r in table]
    counts = Counter()
    keep = []
    for i,r in enumerate(table):
        if r['is_focal']!='1' or not r['track'] or r['scene_id']=='no_scene':
            counts['not focal']+=1
            continue
        s = int(r['scene_id'].removeprefix('scene'))
        track = Decimal(r['track'])
        if s not in PAIR or track not in PAIR[s]:
            counts['outside']+=1
            continue
        role = PAIR[s].index(track)
        t = times[i]
        candidates = lookup[session,t]
        if len(candidates)!=1:
            counts['no unique link']+=1
            continue
        o = candidates[0]
        if (o['scene_id']!=r['scene_id'] or o['final_ID']!=('Ali','Daren')[role]
                or o['optical_subset']!='1' or not o['track'] or Decimal(o['track'])!=track):
            counts['labels']+=1
            continue
        if abs(Decimal(o['T_H0_loc'])-t)>Decimal('.001'):
            counts['clock']+=1
            continue
        if any(abs(u-t)<=Decimal('.003') for j,u in enumerate(times) if j!=i):
            counts['close']+=1
            continue
        counts['kept']+=1
        keep.append((s,role,t))
    print(session,len(table),dict(counts))
    return keep


def profiles(folder):
    for line in Path(__file__).with_name('inputs.sha256').read_text().splitlines():
        digest,name = line.split()
        if sha256((folder/name).read_bytes()).hexdigest()!=digest:
            raise ValueError(name)
    root = folder/'01_data'
    lookup = defaultdict(list)
    for o in rows(root/'ground_truth_optical/localization_optical_dataset.csv'):
        if o['T_H0_clust']:
            lookup[o['session_id'],Decimal(o['T_H0_clust'])].append(o)
    features = {c:defaultdict(list) for c in (1,4,0)}
    for session in SESSIONS:
        marks = select(root,session,lookup)
        with wave.open(str(root/'raw_audio'/f'20230504_{session}UTC_V12.wav')) as f:
            assert (f.getnchannels(), f.getsampwidth(), f.getframerate())==(5,2,FS)
            for s,role,t in marks:
                start = round(t*FS)-512
                if start<0 or start+1024>f.getnframes():
                    continue
                f.setpos(start)
                data = np.frombuffer(f.readframes(1024),'<i2').reshape(1024,5).astype(float)
                for c,out in features.items():
                    x = data[:,c]-data[:,c].mean()
                    power = abs(np.fft.rfft(x*np.hanning(1024)))**2
                    # 250 Hz per bin. Start at 4 kHz, stop before 52 kHz.
                    bands = power[16:208].reshape(12,16).sum(axis=1)
                    if bands.sum()>0:
                        db = 10*np.log10(np.mean(x*x))
                        out[s,role].append((t,np.sqrt(bands/bands.sum()),db))
    return features


def match(a,b,window):
    pool = [(abs(x[0]-y[0]),x[0],y[0],i,j)
            for (i,x),(j,y) in product(enumerate(a),enumerate(b))
            if abs(x[0]-y[0])<=window]
    used_a,used_b = set(),set()
    for _,_,_,i,j in sorted(pool):
        if i not in used_a and j not in used_b:
            used_a.add(i)
            used_b.add(j)
            yield a[i],b[j]


def fmt(values):
    return ' '.join(f'{v:.5f}' for v in values)


def evaluate(data, age, close=False):
    print('max gap ms',age,'within 3 dB only',close,'order spectrum level-distance louder')
    means = {}
    pooled = []
    for s in TEST:
        reference = [row for u in TRAIN[s] for row in data[u,0]]
        vector = np.median([r[1] for r in reference],axis=0)
        level = np.median([r[2] for r in reference])
        def distance(r):
            return np.array([np.linalg.norm(r[1]-vector),abs(r[2]-level),-r[2]])
        scores = []
        for x,y in match(data[s,0],data[s,1],Decimal(age)/1000):
            if close and abs(x[2]-y[2])>3:
                continue
            scores.append((1+np.sign(distance(y)-distance(x)))/2)
        print('scene',s,'reference',len(reference),'pairs',len(scores),end=' ')
        if not scores:
            print('unscored')
            continue
        scores = np.stack(scores)
        print('wins',*(scores==1).sum(axis=0),'ties',*(scores==.5).sum(axis=0),
              'accuracy',fmt(scores.mean(axis=0)))
        means[s] = scores.mean(axis=0)
        pooled.extend(scores)
    if pooled:
        print('pooled',len(pooled),fmt(np.mean(pooled,axis=0)))
    for label,scenes in [('macro',TEST),('to 081356',(3,4)),('to 085452',(8,9))]+[
            (f'omit {s}',[u for u in TEST if u!=s]) for s in means]:
        group = [means[u] for u in scenes if u in means]
        print(label,len(group),fmt(np.mean(group,axis=0)) if group else 'unscored')


if __name__=='__main__':
    for channel,data in profiles(Path(sys.argv[1])).items():
        print('column',channel,'eligible by scene (Ali, Daren)')
        for scene in PAIR:
            print(scene,len(data[scene,0]),len(data[scene,1]))
        for ms in (100,50,200):
            evaluate(data,ms)
        evaluate(data,100,True)
