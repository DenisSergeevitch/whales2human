"""Allocate a fixed whole deployment budget from signal ranks only."""
from collections import Counter
import csv
from hashlib import sha256
from pathlib import Path
import sys

here = Path(__file__).parent.resolve()
budget = here/'id-tagfour-budget.csv'


def read(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


def write(path,rows):
    with path.open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def tag(path):
    return read(path,'1c375bf3ce9d492f7e9a1ec9b11d13033c71fff367db6aac6145b3b2dade3c1d')


def allocate(path):
    for channel in ('1','2'):
        grid = {}
        for r in tag(path):
            if r['channel']==channel:
                h = list(map(float,r['heights'].split()))
                assert len(h)==13 and min(h)>0
                grid[int(r['second'])] = (r['cluster'],int(r['gap']),h)
        assert len(grid)==139
        for omit in ['none',*sorted({c for c,k,h in grid.values()})]:
            keep = sorted(s for s in grid if grid[s][0]!=omit)
            pools = {'raw':[],'gated':[]}
            for s in keep:
                c,k,h = grid[s]
                for i,v in enumerate(h,1):
                    pools['raw'].append((-v,s,i))
                    if i<=k:
                        pools['gated'].append((-v,s,i))
            slots = {'uniform':Counter(keep)}
            for key,items in pools.items():
                selected = sorted(items)[:len(keep)]
                slots[key] = Counter(s for value,s,i in selected)
                assert len(selected)==len(keep)
                assert all(i<=slots[key][s] for value,s,i in selected)
            for s in keep:
                yield dict(channel=channel,omit=omit,second=s,**{key:a[s] for key,a in slots.items()})


if __name__=='__main__':
    write(budget,list(allocate(Path(sys.argv[1]))))
