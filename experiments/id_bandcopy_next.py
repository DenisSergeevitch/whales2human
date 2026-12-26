"""Frozen earlier-minute galleries on disjoint clock blocks of S09."""
import csv
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from decimal import Decimal as D
import gzip
from hashlib import sha256
from pathlib import Path


def read(name,digest):
    data = (Path(__file__).parent/'who-clicks'/(name+'.csv.gz')).read_bytes()
    assert sha256(data).hexdigest()==digest
    return list(csv.DictReader(gzip.decompress(data).decode().splitlines()))


def write(key,rows):
    with Path(__file__).with_name(f'id-bandcopy-next-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f, fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


voices = read('voices','eee7e74a960096c22a32f81af5fb56680d6ae0109124bdc7fffd4a87972603e1')
delays = read('delays','c2cb408aabd400d45a7f40fc2efa1b7e4077dbd31c380b0313b0c78a3f4eddf5')
tracks = defaultdict(list)
rows = {}
night = {}
for i,(v,d) in enumerate(zip(voices,delays,strict=True),2):
    assert all(v[k]==d[k] for k in ('site','time','way'))
    t = int(v['time'])
    stamp = datetime.fromtimestamp(t,timezone.utc)
    assert stamp.hour>=20 or stamp.hour<4
    night[t] = (stamp-timedelta(hours=4)).date().isoformat()
    if D(v['share'])>=D('.300'):
        continue
    rows[i] = v
    tracks[v['site'],t].append(i)


def clear(i):
    v = rows[i]
    return D(v['quality'])>=2 and D(v['voice'])>D('5.750')


def angle(i,j):
    gap = abs(D(rows[i]['way'])-D(rows[j]['way']))
    return min(gap,360-gap)


def spacing(i,j):
    return abs(D(rows[i]['voice'])-D(rows[j]['voice']))


def label(site,t,q,pair):
    past = tracks[site,t]
    near = [i for i in past if angle(q,i)<=2]
    if min(angle(q,i) for i in pair)>=3:
        if near:
            return 'outside_unreadable'
        if min(angle(q,i) for i in past)>=3:
            return 'outside_all'
        return 'outside_border'
    if len(near)==1 and near[0] in pair:
        i = near[0]
        if sum(angle(j,i)<=2 for j in tracks[site,t+60])==1:
            return 'present'
    return 'unresolved'


assert len(set(night.values()))==38
galleries = {}
for (site,t),seq in tracks.items():
    if t//60%2:
        continue
    pair = [i for i in seq if clear(i)]
    if len(pair)==2 and angle(*pair)>=5 and spacing(*pair)>=D('.100'):
        galleries[site,t] = pair

cases = []
blocks = []
for (site,t),pair in sorted(galleries.items()):
    current = tracks.get((site,t+60),[])
    if current:
        assert night[t+60]==night[t]
    queries = [q for q in current if clear(q)]
    labels = []
    for q in queries:
        distances = [spacing(q,i) for i in pair]
        action = 'hold' if min(distances)>D('.100') else 'tie' if distances[0]==distances[1] else str(pair[distances.index(min(distances))])
        status = label(site,t,q,pair)
        labels.append(status)
        cases.append(dict(evening=night[t],site=site,minute=t,first=pair[0],second=pair[1],
                          query=q,status=status,action=action))
    blocks.append(dict(evening=night[t],site=site,minute=t,non_echo=len(current),clear=len(queries),
                       present=labels.count('present'),outside=sum(k.startswith('outside') for k in labels)))
print('blocks, empty, unreadable, paired',len(blocks),sum(b['non_echo']==0 for b in blocks),
      sum(b['non_echo']>0 and not b['clear'] for b in blocks),sum(bool(b['present'] and b['outside']) for b in blocks))
print(Counter(r['status'] for r in cases))
print(Counter((r['evening'],r['status'].split('_')[0]) for r in cases))

ref_rows = {i for pair in galleries.values() for i in pair}
assert ref_rows.isdisjoint(r['query'] for r in cases)
assert len({r['query'] for r in cases})==len(cases)
for k in ('present','outside'):
    subset = [r for r in cases if r['status'].startswith(k)]
    assert len(subset)>=50 and len({r['evening'] for r in subset})>=3

summary = []
for mode in ('all','evening','omit'):
    for day in [''] if mode=='all' else sorted(set(night.values())):
        for category in ('present','outside','outside_all','outside_border','outside_unreadable','unresolved'):
            x = [r for r in cases if (mode=='all' or (r['evening']==day)==(mode=='evening'))
                 and r['status'].startswith(category)]
            accepted = [r for r in x if r['action']!='hold']
            ties = sum(r['action']=='tie' for r in accepted)
            unresolved = category=='unresolved'
            right = sum(r['action']!='tie' and angle(int(r['action']),r['query'])<=2 for r in accepted)
            if category.startswith('outside'):
                assert not right
            summary.append(dict(mode=mode,evening=day,category=category,
                                nights=len({r['evening'] for r in x}),
                                galleries=len({(r['minute'],r['site']) for r in x}),
                                queries=len(x),accepted=len(accepted),ties=ties,holds=len(x)-len(accepted),
                                correct='' if unresolved else right,
                                errors='' if unresolved else len(accepted)-right,
                                recovery='' if not x or category!='present' else right/len(x),
                                acceptance='' if not x else len(accepted)/len(x)))
write('results',summary)
write('blocks',blocks)
write('choices',cases)
