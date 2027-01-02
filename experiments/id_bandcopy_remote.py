"""Measure remote-only feature support before ranking any query."""
from collections import defaultdict
import csv
from decimal import Decimal as D
import gzip
from hashlib import sha256
from pathlib import Path


def source(path):
    return (Path(__file__).parent/path).read_bytes()


def write(key,rows):
    with Path(__file__).with_name(f'id-bandcopy-remote-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f, fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


raw = source('who-clicks/voices.csv.gz')
assert sha256(raw).hexdigest()=='eee7e74a960096c22a32f81af5fb56680d6ae0109124bdc7fffd4a87972603e1'
voices = dict(enumerate(csv.DictReader(gzip.decompress(raw).decode().splitlines()),2))
cases = list(csv.DictReader(source('id-bandcopy-next-choices.csv').decode().splitlines()))
assert len(cases)==len({r['query'] for r in cases})==294
roles = ('first','second','query')
rows = []
for r in cases:
    triple = [voices[int(r[k])] for k in roles]
    for v,offset in zip(triple,(0,0,60)):
        assert v['site']==r['site'] and int(v['time'])==int(r['minute'])+offset
    for view,h in [('opposite',{'A':'B','B':'A'}[r['site']]),('deep','C')]:
        measures = [D(v['voice'+h]) for v in triple]
        row = dict(view=view,channel=h,evening=r['evening'],site=r['site'],minute=r['minute'],
                   query=r['query'],category=r['status'].split('_')[0])
        for k,m,v in zip(roles,measures,triple):
            row[k+'_finite'] = int(m.is_finite())
            row[k+'_clear'] = int(m.is_finite() and m>D('5.750') and D(v['quality'+h])>=2)
        for test in ('finite','clear'):
            row['refs_'+test] = row['first_'+test]*row['second_'+test]
            row['three_'+test] = row['refs_'+test]*row['query_'+test]
        row['supported'] = int(row['three_clear'] and abs(measures[0]-measures[1])>=D('.100'))
        rows.append(row)

out = []
for view in ('opposite','deep'):
    for day in ['all']+sorted({r['evening'] for r in rows}):
        x = [r for r in rows if r['view']==view and day in ('all',r['evening'])]
        labels = defaultdict(set)
        for r in x:
            if r['supported']:
                labels[r['site'],r['minute']].add(r['category'])
        for cat in ('all','present','outside','unresolved'):
            y = [r for r in x if cat in ('all',r['category'])]
            supported = [r for r in y if r['supported']]
            counts = {k:sum(r[k] for r in y) for k in rows[0] if k.endswith(('_finite','_clear','supported'))}
            out.append(dict(view=view,evening=day,category=cat,total=len(y),**counts,
                            galleries=len({(r['site'],r['minute']) for r in supported}),
                            nights=len({r['evening'] for r in supported}),
                            paired=sum({'present','outside'}<=s for s in labels.values()) if cat=='all' else ''))
    passed = all(r['supported']>=50 and r['nights']>=3 for r in out
                 if r['view']==view and r['evening']=='all' and r['category'] in ('present','outside'))
    print(view,'passes support',passed)
write('coverage',out)
write('queries',rows)
