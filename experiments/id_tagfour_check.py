"""Reallocate by repeatedly taking a best remaining prefix extension."""
from collections import defaultdict, Counter
import csv
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent.resolve()))
from id_tagfour import annotations
from id_tagfour_freeze import tag as load_grid


def read(path):
    with open(path) as f:
        return list(csv.DictReader(f))


grid = load_grid(Path(sys.argv[1]))
marks,roles = annotations(Path(sys.argv[2]),grid)
tag = {(r['channel'],int(r['second'])):r for r in grid}
groups = defaultdict(dict)
for r in read(Path(__file__).with_name('id-tagfour-decisions.csv')):
    groups[r['channel'],r['omit'],r['method']][int(r['second'])] = r
for (c,o,m),group in groups.items():
    seconds = sorted(s for (ch,s),r in tag.items() if ch==c and r['cluster']!=o)
    assert seconds==sorted(group)
    heights = {s:list(map(float,tag[c,s]['heights'].split())) for s in seconds}
    limit = {s:dict(uniform=1,gated=int(tag[c,s]['gap']),raw=13)[m] for s in seconds}
    counts = Counter()
    for _ in seconds:
        j = max((i for i in seconds if counts[i]<limit[i]),key=lambda i:heights[i][counts[i]])
        counts[j]+=1
    for s,r in group.items():
        assert counts[s]==int(r['slots'])
        targets = marks[s]
        hits = Counter()
        top = Counter()
        for i,p in enumerate(map(int,tag[c,s]['picks'].split())):
            if i>=counts[s]:
                break
            distances = [abs(p-t) for t in targets]
            best = min(distances)
            if best<=240:
                assert distances.count(best)==1 or s not in roles
                role = roles.get(s,[-1]*len(targets))[distances.index(best)]
                hits[role]+=1
                if i<4:
                    top[role]+=1
        assert sum(hits.values())==float(r['hit'])
        assert hits[0]==float(r['hit0']) and hits[1]==float(r['hit1'])
        assert int(r['joint'])==int(min(hits[0],hits[1])>=2)
        assert int(r['balanced'])==int(top[0]==top[1]==2)
        if m=='raw':
            assert r['slots']==groups[c,o,'gated'][s]['slots']
print(len(groups),'reallocations checked')
