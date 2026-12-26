"""Historical spectral agreement and a matched earlier-window control."""
from collections import defaultdict, Counter
from hashlib import sha256
from pathlib import Path
from statistics import median
from functools import lru_cache
import csv
import sys
import wave
import numpy as np

here = Path(__file__).resolve().parent


def read(path,digest):
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-finechannel-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)



inputs = Path(sys.argv[1])


def study(key,name,digest):
    root = inputs if key in ('audioscreen','audiolink') else here
    return read(root/f'id-{key}-{name}.csv',digest)


slots = study('audiopeakcut','slots','2db73a304050460a87541c3831e0a58067de09961b409705ac3b7e946ece22f3')
meta = {r['clip']:r for r in read(inputs/'id-audioindependence-components.csv','9b1fe8fbe91bc0fe04da1af61c01daa7a352df21de6d068fe8e22306028ffe7c')}
source = study('audiolink','triples','0577b6c6125720a7870f119520cc6578798a120e04d190298ebc6c2a0d6008fd')
screen = study('audioscreen','clips','ceda78799c10096e0b46d2cd72505e86df4b8a5ae3fc52bf4485824325e4a427')
clean = {r['clip'] for r in screen if r['keep']=='1'}
day,name,block = ({i:r[k] for i,r in meta.items()} for k in ('day','label','component'))
assert len(set(zip(day.values(),block.values())))==len(set(block.values()))

anchors = read(here/'id-sharedmarks-anchors.csv','5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
paths = {str(i):inputs/f'S07/{i}.wav' for i in range(1,363)}
assert sha256(b''.join(sha256(p.read_bytes()).digest() for p in paths.values())).hexdigest()=='3c02bccd108d3d51cd061994f83c9c3ee04246d69d28efe95138da51a94d88f3'
prior = study('finepolicy','slots','3980a63a9b7b9465bd0af6d5c5312922b1e14f8163886ffadd0b5f6a9a9e0ffe')
policies = defaultdict(dict)
for r in prior:
    policies[r['panel'],r['clip'],r['pair']][r['policy']] = r['offer']

hist = defaultdict(list)
for r in source:
    q,a,b = ids = (r['query'],r['same'],r['rival'])
    if set(ids)<=clean:
        assert day[a]==day[b]<day[q] and name[q]==name[a]!=name[b]
        hist['duration'].append(ids)
        if r['mixed']=='0':
            hist['unmixed'].append(ids)
assert len(hist['duration'])==2656 and len(hist['unmixed'])==109
used = {i for q,a,b in hist['duration'] for i in (q,a,b)}
used.update(i for r in slots for i in (r['clip'],*r['pair'].split()))
marks = defaultdict(list)
for r in anchors:
    marks[r['clip']].append(int(r['local']))

views = {'pulse':0,'early':1323}
freq = np.fft.rfftfreq(88,1/44100)
edges = np.arange(2000,20001,3000)
taper = np.hanning(88)


def feature(x,centers,shift):
    logs = []
    for center in centers:
        k = center-shift
        if k<44 or k+44>len(x):
            return None
        power = abs(np.fft.rfft(x[k-44:k+44]*taper))**2
        bands = np.histogram(freq,bins=edges,weights=power)[0]
        if not bands.sum():
            return None
        logs.append(np.log(bands/bands.sum()+1e-12))
    return np.median(logs,axis=0)


features = {}
for i in used:
    with wave.open(str(paths[i])) as w:
        assert (w.getframerate(),w.getnchannels(),w.getsampwidth())==(44100,1,2)
        x = np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').astype(float)
    assert len(marks[i])>=4 and min(np.diff(marks[i]))>=486
    both = {v:feature(x,marks[i],shift) for v,shift in views.items()}
    if all(f is not None for f in both.values()):
        features[i] = both
print('clips, usable, detected centers',len(used),len(features),sum(len(marks[i]) for i in used))


@lru_cache(None)
def distance(v,q,a):
    return float(np.linalg.norm(features[q][v]-features[a][v]))


@lru_cache(None)
def calibrate(panel,date,components):
    original = Counter()
    daily = {v:defaultdict(list) for v in views}
    for q,a,b in hist[panel]:
        if day[q]>=date or not components.isdisjoint([block[q],block[a],block[b]]):
            continue
        original[day[q]] += 1
        if all(i in features for i in (q,a,b)):
            for v in views:
                daily[v][day[q]].append(min(distance(v,q,a),distance(v,q,b)))
    limits = {v:median(median(x) for x in g.values()) for v,g in daily.items() if len(g)>=2}
    return original,limits


results = []
groups = defaultdict(list)
for r in slots:
    p,q = r['panel'],r['clip']
    a,b = r['pair'].split()
    assert day[a]==day[b]<day[q]==r['day'] and name[q]==r['label']
    assert (name[q] in (name[a],name[b]))==(r['role']=='query')
    original,limits = calibrate(p,day[q],frozenset(block[i] for i in (q,a,b)))
    assert ' '.join(sorted(original))==r['history'] and sum(original.values())==int(r['trials'])
    assert (len(original)>=2)==bool(int(r['available']))
    record = dict(panel=p,day=day[q],clip=q,pair=r['pair'],role=r['role'],truth=name[q])
    rules = policies.get((p,q,r['pair']),{})
    assert bool(rules)==bool(int(r['available']))
    if rules:
        assert len(rules)==6 and rules['original']==rules['high_high']
    consent = rules['original'] if len(set(rules.values()))==1 else ''
    record.update(agreement=consent,available=int(bool(rules)),usable=int(bool(limits) and
                        all(i in features for i in (q,a,b))))
    for v in views:
        offer = ''
        if record['usable']:
            d,e = distance(v,q,a),distance(v,q,b)
            record[v+'_min'] = min(d,e)
            record[v+'_limit'] = limits[v]
            if d!=e and min(d,e)<=limits[v]:
                offer = name[a if d<e else b]
        else:
            record[v+'_min'] = record[v+'_limit'] = ''
        record[v] = offer
        record[v+'_veto'] = offer if offer==consent else ''
    results.append(record)
    for date in (day[q],'all'):
        groups[p,date].append(record)
assert len(policies)==sum(r['available'] for r in results)==1787
write('slots',results)

summary = []
for (p,date),g in sorted(groups.items()):
    base = [r for r in g if r['agreement']]
    h = sum(r['agreement']==r['truth'] for r in base)
    for method in ('agreement','pulse','early','pulse_veto','early_veto'):
        issued = [r for r in g if r[method]]
        errors = [r for r in issued if r[method]!=r['truth']]
        k = len(issued)
        expected = ''
        if method.endswith('_veto') and date!='all':
            expected = k*h/len(base) if base else 0
        elif method.endswith('_veto'):
            expected = sum(r['random_hits'] for r in summary if r['panel']==p and r['method']==method)
        summary.append(dict(panel=p,day=date,method=method,slots=len(g),queries=len({r['clip'] for r in g}),
                            unavailable=sum(1-r['available'] for r in g),issued=k,
                            answered_clips=len({r['clip'] for r in issued}),hit=k-len(errors),
                            wrong=sum(r['role']=='query' for r in errors),
                            outsider=sum(r['role']=='outsider' for r in errors),
                            error_clips=len({r['clip'] for r in errors}),hold=len(g)-k,random_hits=expected,
                            random_errors=k-expected if expected!='' else ''))
write('summary',summary)

# Post-score verification of the 34 supported unmixed slots via a direct
# Fourier matrix, explicit frequency masks and fresh calibration per slot.
from math import dist
bins = np.arange(45)
transform = np.exp(-2j*np.pi*np.outer(bins,np.arange(88))/88)
masks = np.array([(bins*44100>=lo*88)&(bins*44100<(lo+3000)*88)
                  for lo in range(2000,20000,3000)])
assert not np.any(bins*44100==20000*88)
for view,shift in views.items():
    vectors = {}
    for i in features:
        with wave.open(str(paths[i])) as w:
            audio = np.frombuffer(w.readframes(w.getnframes()),dtype='<i2')
        powers = []
        for t in marks[i]:
            signal = audio[t-shift-44:t-shift+44]*taper
            energy = masks@(abs(transform@signal)**2)
            powers.append(np.log(energy/energy.sum()+1e-12))
        vectors[i] = [median(column) for column in zip(*powers)]
        assert np.allclose(vectors[i],features[i][view],rtol=0,atol=1e-8)
    checked = 0
    for r in results:
        if r['panel']!='unmixed' or not r['usable']:
            continue
        q = r['clip']
        a,b = r['pair'].split()
        scores = defaultdict(list)
        for t in hist['unmixed']:
            if day[t[0]]>=day[q] or {block[i] for i in t}&{block[q],block[a],block[b]}:
                continue
            scores[day[t[0]]].append(min(dist(vectors[t[0]],vectors[i]) for i in t[1:]))
        cut = np.median([np.median(g) for g in scores.values()])
        ranked = sorted((dist(vectors[q],vectors[i]),name[i]) for i in (a,b))
        (best,label),(other,_) = ranked
        assert abs(cut-r[view+'_limit'])<1e-8
        assert r[view]==(label if best<=cut and best<other else '')
        checked += 1
    print(view,'verified',checked)

# Post-score support audit. Keep the broad calibration unchanged.
for field in ('agreement', 'pulse_veto', 'early_veto'):
    accepted = [r['clip'] for r in results if r['panel']=='duration' and r[field]]
    clean_queries = [i for i in accepted if meta[i]['mixed']=='0']
    print(field, 'broad offers, queries, unmixed offers, unmixed queries',
          len(accepted), len(set(accepted)), len(clean_queries), len(set(clean_queries)))
