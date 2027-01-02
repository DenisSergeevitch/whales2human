"""Audit stereo pulse selection under two other annotation exports."""
from collections import Counter, defaultdict
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path
import csv
import sys
import numpy as np

here = Path(__file__).resolve().parent
root = Path(sys.argv[1])


def read(path, digest):
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def write(key, rows):
    with (here/f'id-bandstereo-exports-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


ret = read(root/'S19A/retagged.csv','17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
dialog = read(root/'S01/sperm-whale-dialogues.csv','1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2')
tags = read(root/'S58B/codamd.csv','e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899')
dc = read(root/'S01/DominicaCodas.csv','53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45')
mono = read(root/'id-audioindependence-components.csv','9b1fe8fbe91bc0fe04da1af61c01daa7a352df21de6d068fe8e22306028ffe7c')
assert len(mono)==231 and all(r['day'].startswith('2005-') for r in mono)
assert all('2005' not in r['Date'] for r in ret)
audit = here/'s07-join-audit'
assert sha256((audit/'common.py').read_bytes()).hexdigest()=='016eb68df012dbc0cf32c306db93cefe301ee446019d4c6d47e1b59a10e4c7b6'
sys.path.insert(0,str(audit))
from common import clip_detections,pattern,match_counts

catalog = {int(r['clip']):dc[int(r['line'])-2] for r in read(audit/'clip-rows.csv',
    '32e6191d3bbe28b43680dcec09abe1e69843de86059a2cb1be63a83ea081ba55')}
inventory = read(here/'id-audiochannel-inventory.csv','f6db221f3b334321a44255f4ce21cddf93c45e72bc9466733e59657ed2f91e69')
centers = {int(r['clip']):tuple(map(int,r['positions'].split())) for r in inventory
           if r['reason']=='used' and r['day']=='2015-03-02'}
prior = read(here/'id-audiobackground-pairs.csv','2bc531619492b50f95225119734e7c1f348c4eb38352417021db26974d8b6781')
manifest_path = here/'stereo-caller-label.sha256'
assert sha256(manifest_path.read_bytes()).hexdigest()=='1511145cda657fe198c5b96239d6ff5cba6b3770441ed182686dc362dab8f383'
manifest = dict(reversed(s.split()) for s in manifest_path.read_text().splitlines())
rec = list(dict.fromkeys(r['REC'] for r in ret[:218]))
order = sorted(range(218),key=lambda j:(rec.index(ret[j]['REC']),int(ret[j]['Whale']),j))
mapping = dict(zip([i for i in range(1204,1423) if i!=1390],order,strict=True))
assert all(catalog[i]['codaNUM2018']==ret[mapping[i]]['codaNUM2018'] for i in centers)
nr = Counter(r['codaNUM2018'].strip() for r in ret)
nt = Counter(r['codanum'].strip() for r in tags)
tag = {r['codanum'].strip():r for r in tags}


def gaps(r):
    n = D(r['nClicks'])
    if n<3 or n!=int(n):
        return ()
    g = tuple(D(r.get(f'ICI{k}') or 'NaN') for k in range(1,int(n)))
    return g if all(z.is_finite() and z>0 for z in g) else ()


def timing(r):
    t = D(r['TsTo'])
    g = gaps(r)
    if not g or not t.is_finite() or t<0:
        return ()
    return tuple([t+sum(g[:k]) for k in range(len(g)+1)]+list(g[:2]))


def cue(r):
    k = r['codaNUM2018'].strip()
    if not (nr[k]==nt[k]==1 and D(r['Focal'])==1 and int(r['Whale'])==1 and timing(r)):
        return False
    t = tag[k]
    u,v = D(t['Duration']),D(r['Duration'])
    return (t['focal'].lower()=='true' and t['handv'] in ('a','i') and
            min(u,v)>0 and abs(u-v)<=D('.001'))


left = {j:timing(r) for j,r in enumerate(ret) if r['Tag']=='sw061b'}
right = {j:timing(r) for j,r in enumerate(dialog) if r['REC'][:6]=='sw061b'}
assert set(order)<=left.keys()
assert all(ret[j]['Date'] in ('02-03-2015','02-מרץ-2015') for j in left)
edges = defaultdict(list)
reverse = Counter()
eps = D('.002')
for j,a in left.items():
    for k,b in right.items():
        if a and len(a)==len(b) and abs(a[0]-b[0])<=eps and max(abs(x-y) for x,y in zip(a,b))<=eps:
            edges[j].append(k)
            reverse[k] += 1
matched = {i:dialog[edges[j][0]] for i,j in mapping.items()
           if len(edges[j])==1 and reverse[edges[j][0]]==1}
print('Full retag and dialogue rows, invalid vectors',len(left),len(right),
      sum(not v for v in left.values()),sum(not v for v in right.values()))


def positions(times,pred):
    times = np.sort(times)
    if not len(times):
        return {}
    offsets = np.arange(.495,.505125,.00025)
    _,scale,start = max((int(n),s,o) for s in (.99,1.,1.01)
                        for n,o in zip(match_counts(times,pred*s,offsets,.002),offsets))
    out = {}
    for j,t in enumerate(pred*scale+start):
        a = times[np.argmin(abs(times-t))]
        if abs(a-t)<=.002:
            out[j] = a
    return out


def select(r,ts):
    g = gaps(r)
    if not 3<=len(g)<=9:
        return ()
    a,b = [positions(t,pattern(list(map(float,g)))) for t in ts]
    ix = sorted(a.keys()&b.keys())
    mid = tuple(sorted({round(44100*(a[k]+b[k])/2) for k in ix}))
    return mid if min(len({a[k] for k in ix}),len({b[k] for k in ix}),len(mid))>=4 else ()


sub = {'retag':{},'dialog':{}}
for i,original in centers.items():
    path = f'S07/{i}.wav'
    assert sha256((root/path).read_bytes()).hexdigest()==manifest[path]
    _,_,ts,_,live = clip_detections(str(root/path))
    assert all(live) and select(catalog[i],ts)==original
    sub['retag'][i] = select(ret[mapping[i]],ts)
    if i in matched:
        sub['dialog'][i] = select(matched[i],ts)


def good(x):
    return bool(x) and min(np.diff(x))>=486


pools = {key:[(int(r['a']),int(r['b'])) for r in prior if r['panel']==mode and
              (key!='greedy' or int(r['greedy']))]
         for key,mode in [('before','before'),('matched','matched'),('greedy','matched')]}
sets = dict(mapped=set(mapping),used=set(centers))
sets.update({k:{i for pair in v for i in pair} for k,v in pools.items()})
assert list(map(len,sets.values()))==[218,172,144,98,56]
clips = []
for key,g in sets.items():
    pairs = [(ret[mapping[i]],matched[i]) for i in g if i in matched]
    row = dict(panel=key,n=len(g),cue=sum(cue(ret[mapping[i]]) for i in g),
               linked_cue=sum(cue(a) for a,b in pairs),
               invalid=sum(not left[mapping[i]] for i in g),
               missing=sum(bool(left[mapping[i]]) and not edges[mapping[i]] for i in g),
               onset_changed=sum(D(a["TsTo"])!=D(b["TsTo"]) for a,b in pairs),
               ambiguous=sum(bool(edges[mapping[i]]) and i not in matched for i in g),
               linked=len(pairs),role_changed=sum(int(a['Whale'])!=int(b['Whale']) for a,b in pairs),
               wearer_changed=sum((int(a['Whale'])==1)!=(int(b['Whale'])==1) for a,b in pairs),
               dialogue_gap_changed=sum(gaps(a)!=gaps(b) for a,b in pairs),
               duration_changed=sum(D(a['Duration'])!=D(b['Duration']) for a,b in pairs))
    if key!='mapped':
        row['catalog_count_changed'] = sum(D(catalog[i]['nClicks'])!=D(ret[mapping[i]]['nClicks']) for i in g)
        row['catalog_gap_changed'] = sum(gaps(catalog[i])!=gaps(ret[mapping[i]]) for i in g)
        for view,vals in sub.items():
            row[view+'_failed'] = sum(not vals[i] for i in g if i in vals)
            row[view+'_changed'] = sum(bool(vals[i]) and vals[i]!=centers[i] for i in g if i in vals)
    clips.append(row)
write('clips',[{k:r.get(k,'') for k in clips[-1]} for r in clips])
pairrows = []
for panel,pool in pools.items():
    for view,vals in sub.items():
        counters = Counter()
        for a,b in pool:
            if a not in vals or b not in vals:
                counters['unlinked'] += 1
                continue
            pair_rows = [matched[i] if view=='dialog' else ret[mapping[i]] for i in (a,b)]
            if D(pair_rows[0]['nClicks'])!=D(pair_rows[1]['nClicks']):
                counters['count_lost'] += 1
            if view=='dialog':
                d = [D(matched[i]['Duration']) for i in (a,b)]
                if min(d)<=0 or max(d)>D('1.10')*min(d):
                    counters['duration_lost'] += 1
            if not all(good(vals[i]) for i in (a,b)) or len(vals[a])!=len(vals[b]):
                counters['center_gate_lost'] += 1
            elif vals[a]==centers[a] and vals[b]==centers[b]:
                counters['same_cuts'] += 1
            else:
                counters['changed_cuts'] += 1
        pairrows.append(dict(panel=panel,view=view,n=len(pool),**{k:counters[k] for k in
            ('unlinked','count_lost','duration_lost','center_gate_lost','same_cuts','changed_cuts')}))
write('pairs',pairrows)

# Post-score check of whether the two kinds of loss concern the same pairs.
for pool in pools.values():
    count_loss = {(a,b) for a,b in pool if D(ret[mapping[a]]['nClicks'])!=D(ret[mapping[b]]['nClicks'])}
    no_link = {(a,b) for a,b in pool if a not in matched or b not in matched}
    assert count_loss==no_link
