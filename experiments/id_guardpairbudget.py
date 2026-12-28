"""Support only. Read annotations, enrolment metadata and peak matches."""
import csv
from collections import defaultdict, Counter
from pathlib import Path
import sys

here = Path(__file__).parent
root = Path(sys.argv[1])


def load(study,part):
    f = (here if study=='guardreview' else root)/('id-'+study+'-'+part+'.csv')
    with f.open() as stream:
        return list(csv.DictReader(stream))


meta = {r['clip']:r for r in csv.DictReader(open(here/'id-pooledlag-features.csv'))}
anchors = load('sharedmarks','anchors')
freq = Counter(r['window'] for r in anchors)
excluded = {r['clip'] for r in anchors if freq[r['window']]>1}
offset = {r['clip']:int(r['offset']) for r in anchors}
origin = {r['component']:min(offset[t['clip']] for t in anchors if t['component']==r['component'])
          for r in anchors}
marks = defaultdict(dict)
for m in load('nameguard','marks'):
    c,j,i = m['component'],m['second'],m['clip']
    t = int(m['anchor'])+offset[i]-origin[c]-44100*int(j)
    assert 0<=t<44100 and t not in marks[c,j]
    marks[c,j][t] = meta[i]['label'],int(m['wide']),int(m['narrow'])
grid = {(r['component'],r['second']):r for r in load('namedaypool','decisions')}
review = {(r['file'],r['second']):r for r in load('guardreview','seconds') if r['panel']=='S07'}
assert grid.keys()==review.keys() and len(grid)==257
rows = []
for k,r in grid.items():
    names = r['names'].split()
    if len(names)!=2:
        continue
    gallery = {v['label'] for i,v in meta.items() if i not in excluded and v['day']<r['day']}
    past = set(names)<=gallery
    for mode in ('wide','base','extra','narrow','all'):
        x = review[k]
        bonus = x[mode+'_id'] if mode in ('base','extra') else ''
        selected = Counter()
        for ordinal,t in enumerate(sorted(marks[k]),1):
            label,w,n = marks[k][t]
            if mode=='all' or (n if mode=='narrow' else w) or str(ordinal)==bonus:
                selected[label]+=1
        assert set(selected)<=set(names)
        if mode in ('wide','base','extra'):
            assert sum(selected.values())==int(x['initial'])+bool(bonus)
        a,b = sorted(selected[v] for v in names)
        rows.append(dict(mode=mode,component=k[0],second=k[1],day=r['day'],names=r['names'],
                         past=int(past),minimum=a,maximum=b,single=int(a>=2),
                         partial=int(a>=2 and b>=4),disjoint=int(a>=4)))
with open(here/'id-guardpairbudget-support.csv','w',newline='') as f:
    writer = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
for mode in ('wide','base','extra','narrow','all'):
    data = [r for r in rows if r['mode']==mode]
    past = [r for r in data if r['past']]
    print(mode,len(data),len(past))
    for k in ('single','partial','disjoint'):
        y = [r for r in past if r[k]]
        print(k,sum(r[k] for r in data),len(y),len({r['component'] for r in y}),Counter(r['day'] for r in y))
