"""Rebuild the planned panels. Use rank and a minimax LP, without the cycle code."""
from collections import Counter, defaultdict
import csv
from datetime import datetime
from decimal import Decimal
from hashlib import sha256
from itertools import combinations, permutations
from pathlib import Path
from statistics import mean, median
import sys

import numpy as np
from scipy.optimize import linprog

D = Decimal


def read(file, pin):
    assert sha256(Path(file).read_bytes()).hexdigest() == pin
    with open(file, encoding='utf-8-sig', newline='') as inp:
        return list(csv.DictReader(inp))


def panel(cells):
    if not cells:
        return 0,0,0.
    # One unconstrained coefficient per observed name, one per date.
    variables = sorted({(i,s) for row in cells for i,s in enumerate(row)})
    design = np.array([[row[i] == s for i,s in variables] for row in cells], float)
    y = np.array(list(cells.values()), float)
    rank = np.linalg.matrix_rank(design)
    predictable = sum(np.linalg.matrix_rank(np.delete(design,i,axis=0)) == rank
                      for i in range(len(cells))) if len(cells)>1 else 0
    matrix = np.column_stack([np.r_[design,-design], -np.ones(2*len(cells))])
    lp = linprog([0.]*len(variables)+[1.], A_ub=matrix, b_ub=np.r_[y,-y],
                 bounds=(None,None), method='highs')
    assert lp.success and abs(np.max(abs(design@lp.x[:-1]-y))-lp.fun) < 1e-6
    return len(cells)-rank, predictable, lp.fun


def audit(name, cells):
    print(name, len(cells), '%d %d %.8f' % panel(cells))
    for axis in [0,1]:
        groups = {k[axis] for k in cells}
        subset = [panel({k:v for k,v in cells.items() if k[axis] != g}) for g in groups]
        rank, _, loss = zip(*subset)
        print('omit', ('name','date')[axis], min(rank), max(rank),
              '%.8f %.8f' % (min(loss),max(loss)))


def tags(source):
    data = read(source, '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
    pair = read('tools/coda-pairs.csv', '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b')
    shared = {int(r[f]) for r in pair if r['table']=='S19A' for f in ['line','other_line']}
    freq = Counter(r['codaNUM2018'] for r in data)
    seen, valid, days = {}, {}, defaultdict(list)
    flags = set()
    for i,r in enumerate(data,2):
        if (r['Focal'],r['Whale']) != ('1.0','1'):
            continue
        tag, animal = r['Tag'], r['Name'].strip()
        if animal and animal != 'UNID':
            assert seen.setdefault(tag, animal) == animal
        n = int(r['nClicks'])
        if not 3 <= n <= 41:
            continue
        gaps = [D(r['ICI%d'%j]) for j in range(1,n)]
        if not all(v.is_finite() and v>0 for v in gaps):
            continue
        days[tag[:5],n].append((i,tag,gaps))
        vals = [D(r['IPI%d'%j] or 'NaN') for j in range(1,4)]
        if (animal and animal != 'UNID' and r['codaNUM2018'] and freq[r['codaNUM2018']]==1
                and all(v.is_finite() and 1<=v<=7 for v in vals)):
            valid[i] = (tag, median(vals))
    for batch in days.values():
        for (i,a,x),(j,b,y) in combinations(batch,2):
            if a != b and all(abs(p-q)<=D('.002') for p,q in zip(x,y)):
                flags.update([i,j])
    widest = {(animal,t[:5]):0 for t,animal in seen.items()}
    audit('wide',widest)
    use = 0
    for a,b in combinations(set(seen.values()), 2):
        trial = dict(widest)
        trial[a,'extra'] = trial[b,'extra'] = 0
        use += int(panel(trial)[0]>panel(widest)[0])
    print('useful pairs',use)
    for label,reject in [('IPI',flags),('no-shared-view',flags|shared)]:
        bytag, cells = defaultdict(list), defaultdict(list)
        for i,(tag,v) in valid.items():
            if i not in reject:
                bytag[tag].append(v)
        m = {t:median(v) for t,v in bytag.items() if len(v)>=5}
        for t,v in m.items():
            cells[seen[t],t[:5]].append(v)
        ranks = Counter()
        for q,p,a in permutations(m,3):
            if seen[q]==seen[p]!=seen[a] and q[:5]!=p[:5]==a[:5]:
                win = abs(m[q]-m[p])-abs(m[q]-m[a])
                ranks[(win>0)-(win<0)] += 1
        print('tags',len(m),'win/tie/loss',*[ranks[i] for i in [-1,0,1]])
        audit(label, {k:median(v) for k,v in cells.items()})


def history(source):
    data = read(source, '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45')
    roster = {'F':'5703 5727 5722 5560 5561 5130 5563','U':'6035 6058 5151 5562',
              'J':'5978 5987 5979 5981','A':'5586 5720 5712'}
    unique = defaultdict(list)
    for r in data:
        try:
            day = datetime.strptime(r['Date'].replace('-','/'), '%d/%m/%Y').date()
        except ValueError:
            continue
        if 2005 <= day.year <= 2010 and r['nClicks']=='5' and r['CodaType'] in ('5R1','1+1+3'):
            gaps = tuple(D(r[f'ICI{i}']) for i in range(1,5))
            if all(v.is_finite() and v>0 for v in gaps):
                unique[day,gaps].append(r)
    for kind in ['1+1+3','5R1']:
        cells = defaultdict(list)
        for (day,gaps), rows in unique.items():
            r = rows[0]
            name = r['IDN'].strip()
            if len(rows)==1 and r['CodaType']==kind and name in roster.get(r['Unit'],'').split():
                cells[name,day].append(1000*sum(gaps))
        for k in (1,5):
            audit(kind+' >= '+str(k), {key: mean(v) for key,v in cells.items() if len(v)>=k})


if __name__=='__main__':
    assert panel({(0,0):10,(0,1):10,(1,1):10,(1,0):50}) == (1,4,10.)
    tags(sys.argv[1])
    history(sys.argv[2])
