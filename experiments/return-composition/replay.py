"""Rebuild the overlaps from S19A and compute exact envelopes."""
from collections import Counter, defaultdict
from decimal import Decimal as D
from hashlib import sha256
from itertools import accumulate
from pathlib import Path
import csv
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bounds import prepare, show


def rows(path, pin):
    if sha256(Path(path).read_bytes()).hexdigest()!=pin:
        raise ValueError('Digest mismatch for '+Path(path).name)
    with open(path, encoding='utf-8-sig', newline='') as f:
        yield from enumerate(csv.DictReader(f),2)


def build(path):
    lookup, marks, recs = {}, {}, defaultdict(list)
    counts = Counter()
    for i,r in rows(path,'17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'):
        counts['rows'] += 1
        if not r['Focal']:
            counts['blank'] += 1
            continue
        gaps = [D(r[f'ICI{k}']) for k in range(1,min(41,int(r['nClicks'])))]
        assert all(g>=0 for g in gaps)
        marks[i] = list(accumulate(gaps,initial=D(r['TsTo'])))
        lookup[i] = r
        recs[r['REC']].append(i)
    def focal(i):
        return D(lookup[i]['Focal'])==1
    def echo(i,j):
        if len(marks[i])!=len(marks[j]):
            return False
        lag = marks[i][0]-marks[j][0]
        return abs(lag)<D('.100') and all(abs(a-b-lag)<=D('.002')
                       for a,b in zip(marks[i],marks[j]))
    disputed = set()
    for _,r in rows('tools/coda-pairs.csv','61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b'):
        if r['table']=='S19A':
            x,y = int(r['line']),int(r['other_line'])
            if x in lookup and y in lookup and focal(x) and focal(y):
                disputed.update([x,y])
    print('disputed endpoints',len(disputed))
    cases = []
    for group in recs.values():
        own = sorted((i for i in group if focal(i)),key=lambda i:marks[i][0])
        for i in group:
            if focal(i):
                continue
            counts['other']+=1
            begin,end = marks[i][0], marks[i][-1]
            active = [j for j in own if marks[j][-1]>begin and marks[j][0]<end]
            if not active:
                counts['no overlap'] += 1
                continue
            if any(echo(i,j) for j in active):
                counts['echo'] += 1
                continue
            w = min(active, key=lambda j:(-marks[j][0],j))
            finish = max(end,marks[w][-1])
            nxt = next((j for j in own if finish<marks[j][0]<=end+10),None)
            ot,wt,nt = [lookup[j]['guy_coda_type'].strip() if j else None for j in [i,w,nxt]]
            if not ot or not wt or (nxt and not nt):
                counts['unknown'] += 1
                continue
            if ot==wt:
                counts['same type']+=1
                continue
            counts['eligible']+=1
            # Post hoc: can a mark after both endings enter the collision?
            near = [(abs(x-y),y) for j in own for y in marks[j] if begin-D('.020')<=y<=end+D('.020')
                    for x in marks[i] if abs(x-y)<=D('.020')]
            counts['any late mark'] += any(y>finish for _,y in near)
            counts['late only'] += bool(near) and all(y>finish for _,y in near)
            tiny = any(gap<D('.001') for gap,_ in near)
            counts['shared']+=tiny
            disputed_case = w in disputed or nxt in disputed
            counts['dispute']+=disputed_case
            d,m,y=lookup[i]['Date'].replace('מרץ','03').replace('מאי','05').split('-')
            cases.append((f'{y}-{int(m):02}-{int(d):02}',int(bool(near)),
                          0 if nxt is None else 1+int(ot==nt), not(tiny or disputed_case)))
    print('roster', [(k,counts[k]) for k in ('rows','blank','other','no overlap','echo',
        'same type','unknown','eligible','shared','dispute','any late mark','late only')])
    return cases


def total(groups):
    return [[sum(g[b][j] for g in groups) for j in range(3)] for b in range(2)]


def report(cases, primary):
    strata = defaultdict(lambda: [[0]*3 for _ in range(2)])
    for date,b,j,ok in cases:
        if primary or ok:
            strata[date][b][j]+=1
    shared = sorted(d for d,t in strata.items() if all(map(sum,t)))
    label = 'primary' if primary else 'screened'
    print(label,'date clean N other match / exposed N other match')
    for d,t in sorted(strata.items()):
        print(d,*t[0],'/',*t[1], 'both' if d in shared else 'unsupported')
    pool = total(list(strata.values()))
    if primary and pool != [[16,106,9],[22,145,21]]:
        raise ValueError('Unexpected parent margins')
    print('pooled',pool,'supported',len(shared),'of',len(strata))
    show('pooled',prepare([pool]),primary)
    selected = [strata[d] for d in shared]
    cells = prepare(selected)
    show('equal dates',cells,primary)
    if not cells:
        return
    if primary:
        for i,d in enumerate(shared):
            show('omit '+d,cells[:i]+cells[i+1:])
        # Sparse dates may force unlike rates even if assignment is random.
        # Hold support or weighting fixed in the comparisons below.
        show('post hoc pooled supported', prepare([total(selected)]))
        show('post hoc equal margins combined',prepare([total(cells)]))


if __name__=='__main__':
    cases = build(sys.argv[1])
    report(cases, True)
    report(cases, False)
