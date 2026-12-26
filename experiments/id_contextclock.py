"""Audit available S24G timestamps and conditional PCM order. Aggregate output only."""
import csv
import random
import sys
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from hashlib import sha256
from pathlib import Path

import numpy as np
import openpyxl

here = Path(__file__).resolve().parent
root = Path(sys.argv[1])
sys.path[:0] = [str(here / name) for name in ('s07-join-audit', 'lead-runs')]
from common import load_dc, load_map, read_pcm, clip_detections, pattern, DC_SHA
from score import anchored
from chain import components, edges


def read(file):
    with (root/file).open(encoding='utf-8-sig') as f:
        yield from csv.DictReader(f)


def key(r, workbook=False):
    d = (date(1899, 12, 30) + timedelta(days=int(r['Date'])) if workbook else
         datetime.strptime(r['Date'].replace('-', '/'), '%d/%m/%Y').date())
    return (d, int(r['nClicks']), round(float(r['Length' if workbook else 'Duration']), 4),
            tuple(round(float(r[f'ICI{i}'] or 0), 4) for i in range(1, 10)))


path = root/'S24G/gero2016_identity_cues_ici.xlsx'
assert sha256(path.read_bytes()).hexdigest() == '832718e7a5802bfcd050b1146c04efff6baa59dd752018847f8c37b57d6ad6bc'
book = openpyxl.load_workbook(path, read_only=True, data_only=True)
sheet = iter(book.active.values)
header = next(sheet)
rows = [dict(zip(header, v)) for v in sheet]
book.close()
keys = [key(r, True) for r in rows]
days = {k[0] for k in keys}
mixed = {d for d in days if len({r['Unit'] for r,k in zip(rows,keys) if k[0]==d})>1}
gaps = Counter((d,v[:n-1]) for d,n,t,v in keys)
valid = {i for i,(d,n,t,v) in enumerate(keys) if 3<=n<=10 and t>0 and
         min(v[:n-1])>0 and gaps[d,v[:n-1]]==1}
names = {i:str(r['WhaleID']) for i,r in enumerate(rows)}
named = {i for i,s in names.items() if len(s)==4 and s.isdigit() and int(s)>0}
assert len(named)==1537 and len(keys)==4116
table = 'S01/DominicaCodas.csv'
assert sha256((root/table).read_bytes()).hexdigest()==DC_SHA
dc = load_dc(root/table)
lookup = defaultdict(list)
for j,r in enumerate(read(table),2):
    if dc[j]['date'][:4] <= '2010':
        lookup[key(r)].append(j)
freq = Counter(keys)
mapping = {lookup[k][0]:i for i,k in enumerate(keys) if freq[k]==len(lookup[k])==1}
ids = {dc[j]['num'] for j in mapping}
print('rows/days/valid/named/valid named', len(keys),len(days),len(valid),len(named),len(valid&named))
print('repeated gaps/workbook keys/absent/multiple S01/unique links/unique numbers',
      sum(n for n in gaps.values() if n>1),sum(n for n in freq.values() if n>1),
      sum(not lookup[k] for k in keys),sum(len(lookup[k])>1 for k in keys),len(mapping),len(ids))
recs = {r['REC'] for r in read('S01/sperm-whale-dialogues.csv')}
for p in sorted((root/'S19A').glob('*.csv'))+[root/'S58B/codamd.csv']:
    data = list(read(p))
    numbers = {r.get('codanum',r.get('codaNUM2018')) for r in data}
    print(p.name,'unique keys/overlap/REC covered of',len(numbers),len(ids&numbers),
          len(recs & {r.get('REC') for r in data}),len(recs))
missing = recs - {r['REC'] for r in read('S19A/retagged.csv')}
patterns = {(n,t,v) for d,n,t,v in keys}
left = [r for r in read('S01/sperm-whale-dialogues.csv') if r['REC'] in missing]
print('unmapped REC names/rows/undated matches', sorted(missing),len(left),
      sum(key(dict(r,Date='01/01/2005'))[1:] in patterns for r in left))
ipi = openpyxl.load_workbook(root/'IPI_dataset.xlsx',read_only=True,data_only=True)
print('IPI years',sorted({int(r[0]) for s in ipi for r in s.iter_rows(min_row=2,values_only=True) if r[0]}))
ipi.close()

pins = dict(reversed(s.split()) for s in (here/'lead-runs/more.sha256').read_text().splitlines())
locator = load_map()
pool = defaultdict(list)
for r in dc.values():
    if r['ok']:
        pool[r['n']].append(r)


def blind(i, times, dur, fs):
    ranks = sorted(((anchored([times],pattern(r['ici'])),j)
                    for j,r in dc.items() if r['ok'] and abs(r['dur']+1-dur)*fs<=1.00001),
                   reverse=True)
    if not ranks:
        return
    hits,j = ranks[0]
    row = dc[j]
    n = row['n']
    if n<5 or hits/n<.9 or hits-(ranks[1][0] if len(ranks)>1 else 0)<2:
        return
    others = [r for r in pool[n] if r['date']!=row['date']]
    decoys = random.Random(1600+i).sample(others,40)
    if sum(anchored([times],pattern(r['ici']))>=.8*n for r in decoys)<=10:
        return j


links, clocks = {}, []
for fs,clips in [(44100,range(1,363)),(96000,range(777,817))]:
    files = {}
    for i in clips:
        name = f'S07/{i}.wav'
        p = root/name
        assert sha256(p.read_bytes()).hexdigest()==pins[name]
        rate,dur,ts,_,live = clip_detections(str(p))
        assert rate==fs
        files[i] = read_pcm(str(p))[0]
        choices = {blind(i,np.sort(t),dur,fs) for t in ts}
        if len(choices)==1 and None not in choices and (fs==44100 or all(live)):
            links[i] = choices.pop()
    direct = list(edges(files,fs))
    for pos in components(files,direct):
        clocks.append((fs,pos,{i:len(files[i]) for i in pos},
                       {frozenset((i,j)) for i,j,_ in direct if i in pos}))
counts = Counter(links.values())
unique = {i:j for i,j in links.items() if counts[j]==1 and locator[i]==j}
selected = {i:mapping[j] for i,j in unique.items() if j in mapping and mapping[j] in valid}
for panel in (range(1,363),range(777,817)):
    print(panel,'blind/duplicate/disagree/unique/eligible/named',sum(i in links for i in panel),
          sum(counts[links[i]]>1 for i in panel if i in links),
          sum(locator[i]!=links[i] for i in panel if i in links),sum(i in unique for i in panel),
          sum(i in selected for i in panel),sum(selected.get(i) in named for i in panel))
block, earlier, strict, guarded = {},defaultdict(set),defaultdict(set),defaultdict(set)
for fs,pos,lengths,direct in clocks:
    assert len({dc[unique[i]]['date'] for i in pos if i in unique})<=1
    kept = selected.keys() & pos.keys()
    for i in kept:
        block[selected[i]] = min(pos)
        start = pos[i]+round(.48*fs)
        for j in kept-{i}:
            end = pos[j]+lengths[j]
            if end-round(.48*fs)<start:
                earlier[selected[i]].add(selected[j])
                if end-round(.475*fs)<pos[i]+round(.475*fs):
                    guarded[selected[i]].add(selected[j])
                if end<start and frozenset((i,j)) in direct:
                    strict[selected[i]].add(selected[j])
print('max linked duration',max(keys[i][2] for i in block))
print('panel rows named IDs dates components mixedDayNamed afterFirstDayNamed')
def report(label,items):
    targets = named & set(items)
    print(label,len(items),len(targets),len({names[i] for i in targets}),
          len({keys[i][0] for i in targets}),len({block[i] for i in targets if i in block}),
          sum(keys[i][0] in mixed for i in targets),sum(keys[i][0]>min(days) for i in targets))
report('valid',valid)
assert guarded==earlier and max(keys[i][2] for i in block)<1.7
report('linked',block)
for label,pairs in [('ordered',earlier),('direct',strict)]:
    report(label,pairs)
    report(label+'-namedPeer',{i for i,v in pairs.items() if v&named})
    for d in sorted({keys[i][0] for i in pairs}):
        report(str(d),{i for i in pairs if keys[i][0]==d})
    print(label,'named target counts',sorted(Counter(names[i] for i in named & pairs.keys()).items()))
