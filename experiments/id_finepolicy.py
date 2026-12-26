"""Common alignment policies on all matched mono clips."""
from collections import defaultdict, Counter
from hashlib import sha256
from pathlib import Path
from statistics import median
from decimal import Decimal
import csv
import sys
import numpy as np

here = Path(__file__).resolve().parent


def read(path,digest):
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-finepolicy-{key}.csv').open('w',newline='') as f:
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
lagrows = study('audioguardfineties','lags','5c8ffad297801a02ab68f41be8ec8f4ac65679383f2db0ab717e1d681059e546')
for r in lagrows:
    r['chosen'] = int(r['chosen'])
    r['fine'] = float(r['fine'])
base = {r['clip']:r for r in lagrows if r['chosen']}
alternatives = [r for r in lagrows if not r['chosen']]
assert len(alternatives)==81 and len(base)==231
prior = {(r['panel'],r['clip'],r['pair'],r['method']):r for r in study('audioguardfine','slots',
         '6c465a7565ed9be9d932e011b7690d4cebec4b272c9c2f7aeb7a3ace46ba106b')}

audit = here/'s07-join-audit'
sys.path.insert(0,str(audit))
from common import load_dc,load_map,read_pcm,clip_detections,pattern,match_counts
assert sha256((audit/'common.py').read_bytes()).hexdigest()=='016eb68df012dbc0cf32c306db93cefe301ee446019d4c6d47e1b59a10e4c7b6'
assert sha256((audit/'clip-rows.csv').read_bytes()).hexdigest()=='32e6191d3bbe28b43680dcec09abe1e69843de86059a2cb1be63a83ea081ba55'
centers = read(inputs/'id-markambiguity-sets.csv','b549866f27807613b126f7af78eb258afbb83232ff4ac841ba0be1724c1f34da')
anchors = read(here/'id-sharedmarks-anchors.csv','5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
table = inputs/'S01/DominicaCodas.csv'
raw = dict(enumerate(read(table,'53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'),2))
dc,locator = load_dc(table),load_map()
paths = {str(i):inputs/f'S07/{i}.wav' for i in range(1,363)}
assert sha256(b''.join(sha256(p.read_bytes()).digest() for p in paths.values())).hexdigest()=='3c02bccd108d3d51cd061994f83c9c3ee04246d69d28efe95138da51a94d88f3'


def lag(x,times):
    curves = []
    for t in times:
        y = x[t-88:t+353]
        assert len(y)==441 and np.ptp(y)
        u = y-y.mean()
        ac = np.correlate(u,u,'full')[440:]
        curves.append(abs(ac[89:221])/ac[0])
    c = np.mean(curves,axis=0)
    k = int(c.argmax())
    shift = 0.
    if 0<k<len(c)-1:
        l,m,r = c[k-1:k+2]
        if l-2*m+r<0:
            shift = float(np.clip(.5*(l-r)/(l-2*m+r),-.5,.5))
    return k+89,k+89+shift


policies = ('original','high_high','high_low','low_high','low_low','residual')
selected,choices = defaultdict(dict),[]
offsets = np.arange(.495,.505125,.00025)
for i in sorted(base,key=int):
    line = locator[int(i)]
    assert line==int(meta[i]['line'])
    p = pattern(dc[line]['ici'])
    nominal = [Decimal(0)]
    for j in range(1,len(p)):
        nominal.append(nominal[-1]+Decimal(raw[line][f'ICI{j}'])*44100)
    x = read_pcm(str(paths[i]))[0][:,0].astype(float)
    t = np.sort(clip_detections(str(paths[i]))[2][0])
    scores = [(int(h),s,o) for s in (.99,1.,1.01) for h,o in zip(match_counts(t,p*s,offsets,.002),offsets)]
    best = max(scores)
    opt = []
    for h,s,o in scores:
        if h!=best[0]:
            continue
        matched = []
        for j,q in enumerate(p*s+o):
            u = t[np.argmin(abs(t-q))]
            if abs(u-q)<=.002:
                matched.append((j,int(round(u*44100))))
        marks = tuple(u for j,u in matched)
        assert len(set(marks))==len(marks)==h
        loss = sum(abs((v-u)-(nominal[k]-nominal[j])) for (j,u),(k,v) in zip(matched,matched[1:]))
        opt.append((s,o,marks,loss))
    published = {tuple(map(int,r['samples'].split('|'))):j for j,r in enumerate(centers) if r['clip']==i}
    assert set(published)=={v[2] for v in opt}
    for marks,j in published.items():
        native,fine = lag(x,marks)
        assert native==int(centers[j]['lag']) and fine==lagrows[j]['fine']
        assert i==lagrows[j]['clip'] and lagrows[j]['set_row']==str(j+1)
    for policy in policies:
        if policy=='original':
            choice = next(v for v in opt if v[:2]==best[1:])
        elif policy=='residual':
            choice = min(opt,key=lambda v:(v[3],-v[0],-v[1]))
        else:
            d,e = [1 if k=='high' else -1 for k in policy.split('_')]
            choice = max(opt,key=lambda v:(d*v[0],e*v[1]))
        s,o,marks,loss = choice
        j = published[marks]
        if policy in ('original','high_high'):
            assert list(marks)==[int(r['local']) for r in anchors if r['clip']==i] and int(centers[j]['chosen'])
        selected[policy][i] = lagrows[j]['fine']
        choices.append(dict(clip=i,policy=policy,day=day[i],ties=len(opt),sets=len(published),scale=s,offset=o,
                            loss_samples=loss,set_row=j+1,changed=1-int(centers[j]['chosen']),fine=lagrows[j]['fine']))
write('choices',choices)
hist = defaultdict(list)
for r in source:
    q,a,b = ids = (r['query'],r['same'],r['rival'])
    if set(ids)<=clean:
        assert day[a]==day[b]<day[q] and name[q]==name[a]!=name[b]
        hist['duration'].append(ids)
        if r['mixed']=='0':
            hist['unmixed'].append(ids)
assert len(hist['duration'])==2656 and len(hist['unmixed'])==109
results,summary = [],[]
for policy in policies:
    z = selected[policy]
    def distance(q,a,b):
        return abs(z[q]-z[a]),abs(z[q]-z[b])
    for panel,history in hist.items():
        scores = [(day[t[0]],{block[i] for i in t},min(distance(*t))) for t in history]
        cache = {}
        batch = []
        for r in slots:
            if r['panel']!=panel:
                continue
            q = r['clip']
            a,b = r['pair'].split()
            key = day[q],block[a],block[b]
            if key not in cache:
                daily = defaultdict(list)
                for d,used,v in scores:
                    if d<day[q] and not used.intersection(key[1:]):
                        daily[d].append(v)
                limit = median(median(g) for g in daily.values()) if len(daily)>=2 else None
                cache[key] = (limit,' '.join(sorted(daily)),sum(map(len,daily.values())))
            cutoff,dates,n = cache[key]
            assert dates==r['history'] and n==int(r['trials']) and (cutoff is not None)==bool(int(r['available']))
            if cutoff is None:
                continue
            l,h = distance(q,a,b)
            winner = '' if l==h else name[a if l<h else b]
            offer = winner if min(l,h)<=cutoff else ''
            ref = prior[panel,q,r['pair'],'fine']
            prev = ref['winner'] if int(ref['accept']) else ''
            if policy in ('original','high_high'):
                assert cutoff==float(ref['limit']) and min(l,h)==float(ref['distance'])
                assert winner==ref['winner'] and offer==prev
            status = 'hold' if not offer else 'hit' if offer==name[q] else 'wrong' if r['role']=='query' else 'outsider'
            batch.append(dict(panel=panel,policy=policy,day=day[q],clip=q,pair=r['pair'],limit=cutoff,
                              distance=min(l,h),winner=winner,offer=offer,truth=name[q],status=status,
                              changed=int(offer!=prev),cut_changed=int(cutoff!=float(ref['limit']))))
        assert len(batch)==(1753 if panel=='duration' else 34)
        results.extend(batch)
        for d in ['all',*sorted({r['day'] for r in batch})]:
            g = [r for r in batch if d in ('all',r['day'])]
            c = Counter(r['status'] for r in g)
            summary.append(dict(policy=policy,panel=panel,day=d,n=len(g),queries=len({r['clip'] for r in g}),
                                issued_clips=len({r['clip'] for r in g if r['offer']}),
                                **{k:c[k] for k in ('hit','wrong','outsider','hold')},
                                changes=sum(r['changed'] for r in g),thresholds=sum(r['cut_changed'] for r in g)))
write('slots',results)
write('summary',summary)
