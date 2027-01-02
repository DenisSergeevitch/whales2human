"""Recount exact pairs and rerank with native NumPy distances."""
import csv
from collections import defaultdict
from pathlib import Path
import numpy as np
import sys
sys.path.insert(0,str(Path(__file__).parent.resolve()))
from id_tagprefix import annotations
from id_tagprefix_freeze import tag as load_grid


def read(path):
    with open(path) as f:
        return list(csv.DictReader(f))


grid = load_grid(Path(sys.argv[1]))
marks,mixed = annotations(Path(sys.argv[2]),grid)
tag = {(r['channel'],int(r['second'])):r for r in grid}
roles = {s:np.array(flags,dtype=int) for s,flags in mixed.items()}
groups = defaultdict(dict)
for r in read(Path(__file__).with_name('id-tagprefix-decisions.csv')):
    groups[r['channel'],r['omit'],r['method']][int(r['second'])] = r
for (c,o,m),group in groups.items():
    seconds = sorted(s for (ch,s),r in tag.items() if ch==c and r['cluster']!=o and 2<=int(r['gap'])<=11)
    assert seconds==sorted(group)
    scores = []
    for s in seconds:
        r = tag[c,s]
        k = int(r['gap'])
        idx = [0,1]+dict(boundary=[k,k+1],leading=[2,3],extremes=[11,12])[m]
        scores.append(min(np.fromstring(r['heights'],sep=' ')[idx[2:]]))
        t = np.array(marks[s])
        p = np.fromstring(r['picks'],sep=' ',dtype=int)[idx]
        d = abs(t[:,None]-p)
        valid = (d==d.min(axis=0))&(d<=240)
        exact = False
        balanced = False
        if s in roles and np.all(valid.sum(axis=0)==1):
            flags = roles[s][d.argmin(axis=0)]
            balanced = sum(flags)==2
            exact = balanced and flags[0]==flags[1]
        assert exact==(group[s]['label']=='exact')
        assert balanced==(group[s]['label'] in ('exact','wrong'))
    rank = np.argsort(-np.array(scores),kind='stable')
    assert [seconds[j] for j in rank[:20]]==[s for s,r in group.items() if int(r['keep'])]
    if m=='boundary' and o=='none':
        print(c,[(s,r['cluster'],r['pattern'],r['k']) for s,r in group.items()
                 if int(r['keep']) and r['label']=='exact'])
print('Verified',len(groups),'groups')
