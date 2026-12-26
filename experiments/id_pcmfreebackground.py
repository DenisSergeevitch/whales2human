"""Type-matched two-date assignments with disjoint test components."""
import csv
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path

import sys
import numpy as np

here = Path(__file__).resolve().parent
from itertools import combinations, product


def read(path,digest):
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open() as f:
        return list(csv.DictReader(f))


features = read(here/'id-pooledlag-features.csv','3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')
clip = np.array([int(r['clip']) for r in features])
day,y = (np.array([r[f] for r in features]) for f in ('day','label'))
block = clip.copy()
for r in read(Path(sys.argv[1])/'id-pcmfolds-edges.csv','2a9a0c14138c52f5b766816dad8da01102d04c45bfc88bea74ec0f5bfbd84aae'):
    a,b = [block[clip==int(r[f])].item() for f in ('a','b')]
    block[(block==a)|(block==b)] = min(a,b)
reference = read(Path(sys.argv[2]),'7572b080382eb70487b757779412ccb14f4f30ccf8b972122f4ef07fef328ea1')
profiles = np.array([[float(r[f'x{i}']) for i in range(9,39)] for r in features])
def write(key,rows):
    with (here/f'id-pcmfreebackground-{key}.csv').open('w') as f:
        out = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


anchors = read(Path(sys.argv[1])/'id-sharedmarks-anchors.csv','5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
samples = {c:[] for c in clip}
for r in anchors:
    samples[int(r['clip'])].append(int(r['local']))
duration = np.array([max(samples[c])-min(samples[c]) for c in clip])
mixed = np.array([len(set(y[block==b]))>1 for b in block])
assert all(len(set(day[block==b]))==1 for b in set(block))


def draws(d,u,v,pure):
    keep = (day==d)&(~mixed if pure else True)
    pairs = [(i,j) for i in np.flatnonzero(keep&(y==u))
             for j in np.flatnonzero(keep&(y==v)) if block[i]!=block[j]]
    counts = Counter((block[i],block[j]) for i,j in pairs)
    if not pairs:
        return None
    w = np.array([1/(len(counts)*counts[block[i],block[j]]) for i,j in pairs])
    assert np.isclose(w.sum(),1)
    return np.array(pairs).T,w,len(counts)


kind = np.array([r['type'] for r in features])
count = np.array([len(samples[c]) for c in clip])
valid_type = np.array([bool(t) and 'NOISE' not in t for t in kind])
type_score = ((kind[:,None]==kind)&valid_type[:,None]&valid_type).astype(int)
count_score = (count[:,None]==count).astype(int)
duration_score = -abs(duration[:,None]-duration)
methods = ['cosine','duration','type','count']


def evaluate(row,left,right,panel,model_scores,available):
    z = dict(**row,panel=panel)
    out = dict(quartets=0,components=0,mass=0,counts='',types='')
    for tag in ('ai','aj','bi','bj'):
        out[tag+'_clips'] = out[tag+'_blocks'] = 0
    for name in methods:
        out[name] = out[name+'_ties'] = ''
    if left is not None and right is not None:
        (i,j),w,_ = left
        (k,l),v,_ = right
        x1,x2 = np.indices((len(i),len(k)))
        ids = np.stack([i[x1],j[x1],k[x2],l[x2]],axis=2).reshape(-1,4)
        weight = (w[:,None]*v).ravel()
        mask = available[ids].all(axis=1)
        if panel!='all':
            mask &= np.ptp(count[ids],axis=1)==0
        if panel=='type':
            mask &= (kind[ids]==kind[ids[:,0],None]).all(axis=1)&valid_type[ids[:,0]]
        ids,weight = ids[mask],weight[mask]
        if len(ids):
            out.update(quartets=len(ids),components=len(np.unique(block[ids],axis=0)),mass=weight.sum(),
                       counts=' '.join(map(str,np.unique(count[ids]))),types=' '.join(np.unique(kind[ids])))
            for tag,cols in zip(('ai','aj','bi','bj'),ids.T):
                out[tag+'_clips'] = len(set(cols))
                out[tag+'_blocks'] = len(set(block[cols]))
            if model_scores is not None:
                weight /= weight.sum()
                i,j,k,l = ids.T
                for name,s in zip(methods,[model_scores,duration_score,type_score,count_score]):
                    delta = (s[i,k]+s[j,l])-(s[i,l]+s[j,k])
                    out[name+'_ties'] = weight[abs(delta)<=1e-10].sum()
                    out[name] = weight[delta>1e-10].sum()+out[name+'_ties']/2
                if panel=='type':
                    assert np.isclose(out['count_ties'],1) and np.isclose(out['type_ties'],1)
    z.update(out)
    z['supported'] = int(bool(out['quartets']) and model_scores is not None)
    return z


def macro(rows,field,by):
    groups = defaultdict(list)
    for r in rows:
        groups[r[by]].append(r[field])
    return np.mean([np.mean(g) for g in groups.values()])


sys.path.insert(0,str(here))
from id_joint import recordings
audio = recordings(Path(sys.argv[1]))
curves = []
for c in clip:
    values = []
    for mark in samples[c]:
        signal = audio[c][mark-88:mark+353]
        assert len(signal)==441
        v = signal-signal.mean()
        ac = np.correlate(v,v,'full')[440:]
        values.append(abs(ac)/ac[0] if ac[0] else np.zeros(441))
    curves.append(np.mean(values,axis=0))
curves = np.stack(curves)
bins = np.arange(441)*10000//44100


def extract(start):
    values = np.column_stack([curves[:,bins==k].max(axis=1) for k in range(start,start+30)])
    centered = values-values.mean(axis=1,keepdims=True)
    norm = np.linalg.norm(centered,axis=1,keepdims=True)
    unit = centered/np.where(norm==0,1,norm)
    return values,unit@unit.T


primary,score = extract(20)
np.testing.assert_allclose(primary,profiles,atol=1e-12,rtol=0)
print('clips, marks, max profile discrepancy',len(clip),sum(map(len,samples.values())),np.max(abs(primary-profiles)))
sys.path.insert(0,str(here/'s07-join-audit'))
from common import clip_detections
runs = read(Path(sys.argv[3]),'a86041beb48b2aea5b5474625d0c95dfea2feb466c5e809904eb95afedb25178')
marks = read(Path(sys.argv[4]),'b549866f27807613b126f7af78eb258afbb83232ff4ac841ba0be1724c1f34da')
adj = defaultdict(list)
for row in runs:
    a,b,i,j,n = (int(row[k]) for k in ('a','b','start_a','start_b','frames'))
    assert n>=1102 and np.array_equal(audio[a][i:i+n],audio[b][j:j+n])
    adj[a].append((b,i-j))
    adj[b].append((a,j-i))
clock = {}
for root in audio:
    if root not in clock:
        stack = [(root,0)]
        while stack:
            c,offset = stack.pop()
            if c in clock:
                assert clock[c]==(root,offset)
                continue
            clock[c] = root,offset
            stack.extend((j,offset+d) for j,d in adj[c])
for c,b in zip(clip,block):
    assert set(clip[block==b])=={j for j in clip if clock[j][0]==clock[c][0]}
detected,peaks = {},defaultdict(set)
for c,(root,offset) in clock.items():
    fs,_,times,_,_ = clip_detections(str(Path(sys.argv[1])/'S07'/f'{c}.wav'))
    detected[c] = {round(v*fs) for v in times[0]}
    peaks[root].update(t+offset for t in detected[c])
for row in marks:
    assert set(map(int,row['samples'].split('|')))<=detected[int(row['clip'])]
print('runs, detections',len(runs),sum(map(len,detected.values())))
audit = []
retained = defaultdict(list)
for c in clip:
    root,offset = clock[c]
    assert set(samples[c])<=detected[c]
    for t in samples[c]:
        low,high = t-1411,t-970
        conflicts = [s for s in peaks[root] if s-88<high+offset and s+353>low+offset]
        local = [s for s in detected[c] if abs(s-(t-1323))<441]
        valid = not conflicts and low>=0 and t+353<=len(audio[c])
        if valid:
            retained[c].append(t)
        audit.append(dict(clip=c,mark=t,root=root,offset=offset,conflicts=len(conflicts),
                          local=len(local),paired=int(valid)))
write('marks',audit)
print('retained, lost only via shared clock',sum(r['paired'] for r in audit),
      sum(r['conflicts']>0 and not r['local'] for r in audit))
print('remaining per clip',sorted(Counter(len(retained[c]) for c in clip).items()))

def paired(shift):
    result = []
    for c in clip:
        values = []
        for t in retained[c]:
            mark = t-shift
            if shift:
                root,offset = clock[c]
                assert min(abs(mark+offset-s) for s in peaks[root])>=441
            signal = audio[c][mark-88:mark+353]
            assert len(signal)==441
            v = signal-signal.mean()
            ac = np.correlate(v,v,'full')[440:]
            values.append(abs(ac)/ac[0] if ac[0] else np.zeros(441))
        result.append(np.mean(values,axis=0) if values else np.zeros(441))
    return np.stack(result)


curves = paired(0)
primary,score = extract(20)
curves = paired(1323)
background,control = extract(20)
cells,summary = [],[]
for complete in (0,1):
    available = np.array([len(retained[c])>=4 and (not complete or len(retained[c])==len(samples[c])) for c in clip])
    print('complete, clips',complete,sum(available))
    for ref in reference:
        if ref['panel']!='type':
            continue
        a,b,pure = ref['a'],ref['b'],int(ref['pure'])
        u,v = ref['pair'].split('/')
        left,right = [draws(d,u,v,pure) for d in (a,b)]
        row = dict(a=a,b=b,dates=ref['dates'],pair=ref['pair'],pure=pure,complete=complete,
                   before=int(ref['quartets']))
        r = evaluate(row,left,right,'type',score,available)
        early = evaluate({},left,right,'type',control,available)
        assert r['quartets']==early['quartets']<=row['before']
        if r['supported']:
            r.update(background=early['cosine'],background_ties=early['cosine_ties'],
                     difference=r['cosine']-early['cosine'])
        else:
            r.update(background='',background_ties='',difference='')
        cells.append(r)
methods = ['cosine','background','difference','duration']
write('cells',cells)
for pure,complete in product((0,1),repeat=2):
    pool = [r for r in cells if r['pure']==pure and r['complete']==complete and r['supported']]
    scopes = {'all':pool}
    for d in sorted({r[f] for r in pool for f in ('a','b')}):
        scopes['date='+d] = [r for r in pool if d not in (r['a'],r['b'])]
    for p in sorted({r['pair'] for r in pool}):
        scopes['pair='+p] = [r for r in pool if r['pair']!=p]
    for n in sorted({v for r in pool for v in r['pair'].split('/')}):
        scopes['name='+n] = [r for r in pool if n not in r['pair'].split('/')]
    for drop,rows in scopes.items():
        for by in ('pair','dates'):
            z = dict(pure=pure,complete=complete,drop=drop,weight=by,cells=len(rows),
                     dates=len({r['dates'] for r in rows}),pairs=len({r['pair'] for r in rows}))
            for metric in methods:
                z[metric] = macro(rows,metric,by) if rows else ''
            summary.append(z)
write('summary',summary)

# Independent unfitted profile check on the unmixed strict draws.
for row in cells:
    if not row['pure'] or not row['supported']:
        continue
    allowed = np.array([len(retained[c])>=4 and
                        (not row['complete'] or len(retained[c])==len(samples[c])) for c in clip])
    pools = [np.flatnonzero((day==d)&(y==n)&allowed&~mixed&valid_type)
             for d in (row['a'],row['b']) for n in row['pair'].split('/')]
    for label,values in [('cosine',primary),('background',background)]:
        def unit(i):
            z = values[i]-values[i].mean()
            return z/np.linalg.norm(z)
        wins = []
        for i,j,k,l in product(*pools):
            if len({(kind[t],count[t]) for t in (i,j,k,l)})!=1:
                continue
            delta = np.dot(unit(i)-unit(j),unit(k)-unit(l))
            wins.append(.5 if abs(delta)<=1e-10 else float(delta>0))
        assert len(wins)==row['quartets']==row['components']
        assert abs(np.mean(wins)-row[label])<1e-12
