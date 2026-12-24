"""T-1440. Compare alignment sensitivity, a separate date and a lane control."""
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
import hashlib
from itertools import groupby
from pathlib import Path
from statistics import mean, median
import sys
import xlrd

MS = 10**6


@dataclass
class Call:
    rec: str
    row: int
    start: int
    role: str
    gaps: tuple

    @property
    def length(self):
        return sum(self.gaps)

    @property
    def valid(self):
        return bool(self.role and self.gaps and min(self.gaps)>0)


def ns(value):
    return round(float(value)*10**9)


def check(path,pin):
    if hashlib.sha256(path.read_bytes()).hexdigest()!=pin:
        raise ValueError('Check version '+path.name)


def load(dialogue,may,april,july):
    rows = defaultdict(list)
    pins = dict(line.split()[::-1] for line in Path('experiments/inputs.sha256').read_text().splitlines())
    check(dialogue,pins['S01/sperm-whale-dialogues.csv'])
    check(april,'17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
    check(july,'a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7')
    for panel,path in [('S01',dialogue),('April',april)]:
        with path.open(encoding='utf-8-sig') as f:
            for i,r in enumerate(csv.DictReader(f),2):
                if panel=='April':
                    if r['Tag']!='sw103a':
                        continue
                    assert r['Date']=='12-04-2016'
                g = tuple(ns(r[f'ICI{j}']) for j in range(1,int(r['nClicks'])))
                rows[panel].append(Call(r['REC'],i,ns(r['TsTo']),r['Whale'],g))
    for name,pin in sorted(pins.items()):
        if not name.startswith('S04/') or not name.endswith('.xls'):
            continue
        path = may/Path(name).name
        check(path,pin)
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        for j in range(1,sheet.nrows):
            r = sheet.row_values(j)
            marks = [ns(v) for v in r[4:] if v!='']
            if len(marks)>1:
                g = tuple(y-x for x,y in zip(marks,marks[1:]))
                rows['May'].append(Call(path.stem,j+1,marks[0],str(r[1]),g))
    with july.open(encoding='utf-8-sig') as f:
        for i,r in enumerate(csv.DictReader(f),2):
            gaps = []
            for j in range(1,40):
                v = r['ICI'+str(j)]
                if not v or not float(v)>0:
                    break
                gaps.append(ns(v))
            rows['Lanes'].append(Call(r['Recording'],i,ns(r['TfS']),r['SegmentWhale'],tuple(gaps)))
    assert {x.rec[:5] for p in ('May','S01') for x in rows[p]}.isdisjoint({'sw103'})
    for k,v in rows.items():
        print('source',k,len(v),len(set(x.rec for x in v)))
    return rows


def segments(panel,rows,extra):
    black = set(extra)
    buckets = defaultdict(list)
    by_file = defaultdict(list)
    for i,x in enumerate(rows):
        by_file[x.rec].append(i)
        if panel in ('S01','May'):
            b = buckets[x.rec[:5],len(x.gaps)]
            for j in b:
                y = rows[j]
                if x.rec[:6]!=y.rec[:6] and all(abs(v-w)<=2*MS for v,w in zip(x.gaps,y.gaps)):
                    black.update((i,j))
            b.append(i)
    print('exclude',panel,len(black))
    for ids in by_file.values():
        ids.sort(key=lambda i:rows[i].start)
        for keep,part in groupby(ids,lambda i:i not in black):
            if keep:
                yield [rows[i] for i in part]


def sign(x):
    return int(x>2*MS)-int(x< -2*MS)


def credit(x,y):
    return (1+x*y)/2


def evaluate(panel,blocks,skip,tail=False):
    results, counts = [], Counter()
    for part in blocks:
        for j in range(skip,len(part),6):
            seq = part[j:j+6]
            if len(seq)<(2 if tail else 6):
                counts['partial']+=1
                continue
            a,b,*later = seq
            if not a.valid or not b.valid or a.role==b.role or len(a.gaps)!=len(b.gaps):
                counts['opening']+=1
                continue
            guess = sign(a.length-b.length)
            ready = max(x.start+x.length for x in (a,b))
            if not guess or (later and ready>=later[0].start):
                counts['tie or started']+=1
                continue
            past = [[x.length for x in part[:j] if x.valid and x.role==who
                     and len(x.gaps)==len(a.gaps) and x.start+x.length<=a.start]
                    for who in (a.role,b.role)]
            if not all(past):
                counts['history']+=1
                continue
            mid = sign(median(past[0])-median(past[1]))
            last = sign(past[0][-1]-past[1][-1])
            c,d = [next((x for x in later if x.role==who),None) for who in (a.role,b.role)]
            day = a.rec[:5] if panel in ('May','S01') else panel
            y = changed = None
            if c and d and c.valid and d.valid:
                y = sign(c.length-d.length)
                changed = int(any(len(x.gaps)!=len(a.gaps) for x in (c,d)))
            counts['missing' if y is None else 'known']+=1
            results.append((day,a.rec,a.row,guess,mid,last,y,changed))
    print('filter',panel,skip,int(tail),dict(counts))
    return results


def by_date(rows):
    table = defaultdict(list)
    for day,_,_,x,h,k,y,_ in rows:
        if y is not None:
            table[day].append([credit(p,y) for p in (x,h,k)])
    return {d:(len(v),*map(mean,zip(*v))) for d,v in sorted(table.items())}


def show(panel,label,rows,details=False):
    table = by_date(rows)
    n = sum(x[0] for x in table.values())
    scores = [mean(v[j] for v in table.values()) for j in (1,2,3)] if n else []
    if n:
        scores.append(scores[0]-scores[2])
    print('score',panel,label,len(table),n,*[f'{s:.8f}' for s in scores])
    if details:
        for d,v in table.items():
            print('date',panel,label,d,v[0],*[f'{s:.8f}' for s in v[1:]])
        if len(table)>1:
            gains = [v[1]-v[3] for v in table.values()]
            omit = [(sum(gains)-g)/(len(gains)-1) for g in gains]
            print('omission',panel,label,min(omit),max(omit))


def report(panel,parts):
    pooled = []
    full = []
    for offset in range(6):
        cases = evaluate(panel,parts,offset)
        for row in cases:
            print('case',panel,offset,*row)
        show(panel,offset,cases,offset==0)
        pooled.extend(cases)
        full.extend(evaluate(panel,parts,offset,True))
    show(panel,'pool',pooled,True)
    show(panel,'tails',full)
    lower,upper = defaultdict(list),defaultdict(list)
    for d,_,_,x,_,k,y,_ in full:
        values = [(x-k)*v/2 for v in ((-1,0,1) if y is None else (y,))]
        lower[d].append(min(values))
        upper[d].append(max(values))
    if lower:
        print('bounds',panel,len(full),sum(r[6] is None for r in full),
              mean(map(mean,lower.values())),mean(map(mean,upper.values())))
    if panel=='April':
        for rec in sorted({p[0].rec for p in parts}):
            show(panel,'omit-'+rec,[r for r in pooled if r[1]!=rec])
        for changed in (0,1):
            show(panel,'changed-'+str(changed),[r for r in pooled if r[7]==changed])


if __name__=='__main__':
    data = load(*map(Path,sys.argv[1:]))
    prior = {x.gaps for src in ('S01','May') for x in data[src]}
    for source,rows in data.items():
        report(source,list(segments(source,rows,[])))
    match = [i for i,x in enumerate(data['April']) if x.gaps in prior]
    print('exact April',len(match))
    july = data['Lanes']
    freq = Counter((x.rec,x.start) for x in july)
    repeat = [i for i,x in enumerate(july) if freq[x.rec,x.start]>1]
    for panel,src,omit in [('NoMatch','April',match),('Split','Lanes',repeat)]:
        blocks = list(segments(src,data[src],omit))
        show(panel,'pool',[r for k in range(6) for r in evaluate(src,blocks,k)])
