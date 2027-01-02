"""Transfer the paired-profiles masks and unchanged stability test to other dates."""
from collections import Counter,defaultdict
from decimal import Decimal
from hashlib import sha256
from itertools import product
from pathlib import Path
import csv
import runpy
import sys

HERE = Path(__file__).resolve().parent
parent = runpy.run_path(str(HERE/'id_rankhold.py'))
models,views,score = (parent[k] for k in ('models','views','score'))


def groups(root):
    root = Path(root)
    rows = dict(enumerate(views['table'](
        root/'S19A/dswp-2014-2016-retagged-maor-2025.csv',
        '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'),2))
    pairs = views['table'](root/'coda-pairs-62225543.csv',
                           '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b')
    raw = defaultdict(list)
    counts = Counter()
    tags = set()
    for r in pairs:
        if r['table']!='S19A':
            continue
        i,j = int(r['line']),int(r['other_line'])
        assert rows[i]['Tag']==r['tag'] and rows[j]['Tag']==r['other_tag']
        counts.update((i,j))
        a,b = sorted((i,j),key=lambda k:rows[k]['Tag'])
        key = tuple(tuple(rows[k][f] for f in ('Tag','REC','Bout')) for k in (a,b))
        x,y = key[0][0],key[1][0]
        assert x<y and x[:-1]==y[:-1]
        if x[:-1]=='sw090':
            continue
        tags.update((x,y))
        raw[key].append((a,b))
    ticks = {i:list(views['marks'](r)) for i,r in rows.items() if r['Tag'] in tags}
    tol = Decimal('.001')
    bad = set()
    for tag in tags:
        marks = sorted((t,i) for i,seq in ticks.items() if rows[i]['Tag']==tag for t,_ in seq)
        for k,(t,i) in enumerate(marks):
            h = k+1
            while h<len(marks) and marks[h][0]-t<=tol:
                if marks[h][1]!=i:
                    bad.update((marks[k],marks[h]))
                h += 1

    def align(i,j):
        a,b = ticks[i],ticks[j]
        candidates = [(u,v) for u,v in product(a,b)
                      if abs((u[0]-a[0][0])-(v[0]-b[0][0]))<=tol]
        left,right = map(Counter,zip(*candidates))
        return [(u,v) for u,v in candidates if left[u]==right[v]==1
                and (u[0],i) not in bad and (v[0],j) not in bad]

    for gid,key in enumerate(sorted(raw)):
        links = sorted(((i,j) for i,j in raw[key] if counts[i]==counts[j]==1),
                       key=lambda p:(ticks[p[0]][0][0],p[0]))
        bout = [views['Series'](i,j,4*k//len(links),
                tuple(ticks[z][0][0] for z in (i,j)),tuple(ticks[z][-1][0] for z in (i,j)),
                align(i,j)) for k,(i,j) in enumerate(links)]
        yield gid,key[0][0][:-1],len(raw[key]),bout


def tally(rows):
    return [len(rows),sum(r['a'] for r in rows),sum(r['b'] for r in rows),
            sum(r['a']!=r['b'] for r in rows)]


def run(root):
    levels = defaultdict(list)
    digest = sha256()
    for gid,day,n,bout in groups(root):
        rows = score(bout)
        for r in rows:
            digest.update((','.join(str(int(v)) for v in
                          (gid,r['index'],r['a'],r['b'],r['a2'],r['b2']))+'\n').encode())
        a = [r for r in rows if r['a2']]
        b = [r for r in rows if r['b2']]
        both = [r for r in a if r['b2']]
        margin = sorted(rows,key=lambda r:-min(r['amargin'],r['bmargin']))[:len(both)]
        counts = [n,len(bout),sum(r.values() is not None for r in bout)]
        for selected in (rows,a,b,both,margin):
            counts.extend(tally(selected))
        counts.append(sum(r['a']==r['b'] and not (r['a2'] and r['b2']) for r in rows))
        levels['group',str(gid),day].append(counts)
        levels['day','',day].append(counts)
        levels['all','','all'].append(counts)
    days = sorted(day for unit,_,day in levels if unit=='day')
    for day in days:
        levels['without','',day] = [r for d in days if d!=day for r in levels['day','',d]]
    print(digest.hexdigest())
    with (HERE/'id-ranktransfer.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow(['scope','group','day','raw','unique','measured']+
                     [m+'_'+k for m in ['all','a','b','both','margin']
                      for k in ['n','high_a','high_b','errors']]+['lost_agree'])
        for key,data in levels.items():
            out.writerow([*key,*map(sum,zip(*data))])


if __name__ == '__main__':
    run(sys.argv[1])
