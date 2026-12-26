"""Freeze tag proposals and height ranks before joining targets."""
from pathlib import Path
from hashlib import sha256
import sys
import csv

here = Path(__file__).parent.resolve()
budget = here/'id-tagprefix-budget.csv'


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
            for method in ('boundary','leading','extremes'):
                candidates = []
                for s in keep:
                    c,k,h = grid[s]
                    if 2<=k<=11:
                        j = dict(boundary=k+2,leading=4,extremes=13)[method]
                        candidates.append((-h[j-1],s,j))
                for i,(v,s,j) in enumerate(sorted(candidates),1):
                    yield dict(channel=channel,omit=omit,method=method,grid=len(keep),
                               second=s,cluster=grid[s][0],rank4=j,score=-v,order=i,keep=int(i<=20))


if __name__=='__main__':
    write(budget,list(allocate(Path(sys.argv[1]))))
