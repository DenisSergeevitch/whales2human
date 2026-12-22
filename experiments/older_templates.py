"""Compare two supplied names with a strictly earlier rhythm library."""
import argparse
import csv
from collections import Counter, defaultdict
from datetime import datetime
from fractions import Fraction as F
from hashlib import sha256
from itertools import islice
from pathlib import Path
from statistics import mean, median

import openpyxl

H = 'eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29'
T = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
NAMES = ('1+1+3','2+3','5R1','5R2','5R3')


def gaps(r):
    return tuple(round(float(r[f'ICI{k}'] or 0)*1e7) for k in range(1,5))


def center(rows):
    return tuple(median(map(F, axis)) for axis in zip(*rows))


def earlier(book):
    if sha256(book.read_bytes()).hexdigest() != H:
        raise ValueError('Expected S82R in SOURCES.md')
    sheet = openpyxl.load_workbook(book, read_only=True, data_only=True)['allcodas']
    lines = sheet.values
    head = next(lines)
    groups = defaultdict(lambda: defaultdict(list))
    flow = Counter()
    for key, row in enumerate(islice(lines,4930),1):
        r = dict(zip(head,row))
        assert r['codaNUM2018'] == key and r['Date'].year < 2013
        name = str(r['ELKI2name']).split()[-1]
        if r['nClicks'] != 5:
            flow['count'] += 1
        elif name not in NAMES:
            flow['name'] += 1
        elif min(gaps(r)) <= 0:
            flow['gaps'] += 1
        else:
            flow['use'] += 1
            groups[name][r['Date'].date()].append(gaps(r))
    print('gallery', dict(flow))
    refs = {}
    for name in NAMES:
        data = groups[name]
        refs[name] = center([center(rows) for rows in data.values()])
        print('class', name, sum(map(len,data.values())), len(data), 'median gaps ms',
              *(float(x/10000) for x in refs[name]))
    return refs, groups


def later(path, all_tags=False):
    if sha256(path.read_bytes()).hexdigest() != T:
        raise ValueError('Expected S19A in SOURCES.md')
    days = defaultdict(list)
    with path.open(newline='',encoding='utf-8') as f:
        for i, r in enumerate(csv.DictReader(f),2):
            date = r['Date'].replace('מרץ','03').replace('מאי','05')
            days[datetime.strptime(date,'%d-%m-%Y').date().isoformat()].append((i,r))
    for day, rows in sorted(days.items()):
        tag = min(r['Tag'] for i,r in rows)
        counts = Counter()
        for i,r in rows:
            g, d = r['guy_coda_type'], r['decision_tree_coda_type']
            if r['Tag'] != tag and not all_tags:
                counts['tag'] += 1
            elif int(r['nClicks']) != 5 or min(gaps(r)) <= 0:
                counts['train'] += 1
            elif g not in NAMES or d not in NAMES:
                counts['outside'] += 1
            elif g == d:
                counts['agree'] += 1
            else:
                counts['dispute'] += 1
                yield day,i,g,d,gaps(r)
        if not all_tags:
            print('flow',day,tag,dict(counts))


def distances(x,y):
    gap = sum((a-b)**2 for a,b in zip(x,y))
    span = (sum(x)-sum(y))**2
    shape = sum((F(a,sum(x))-b/sum(y))**2 for a,b in zip(x,y))
    return gap,span,shape


def summarize(cases):
    for label, keep in [('early',lambda day:day <= '2015-03-31'),
                        ('later',lambda day:day > '2015-03-31'),('both',lambda day:True)]:
        use = {d:z for d,z in cases.items() if keep(d)}
        print('period',label,'n dates',sum(map(len,use.values())),len(use))
        for drop in [None]+list(use):
            if len(use) > (drop is not None):
                stats = [tuple(map(mean,zip(*v))) for d,v in use.items() if d!=drop]
                print('omit',drop,'gap span shape all-D all-G',
                      *(round(float(mean(x)),6) for x in zip(*stats)))


def main(library,path,details):
    refs, data = earlier(library)
    cases = defaultdict(list)
    outcomes = Counter()
    primary = list(later(path))
    for day,i,g,d,x in primary:
        z = {k:distances(x,y) for k,y in refs.items()}
        wins = tuple(F(1,2) if a==b else int(a<b) for a,b in zip(z[d],z[g]))
        best = [k for k in z if z[k][0]==min(t[0] for t in z.values())]
        cases[day].append(wins+(int(best==[d]),int(best==[g])))
        outcomes[g,d,best[0] if len(best)==1 else 'tie'] += 1
        if details:
            print('case',day,i,g,d,*wins,','.join(best))
    print('directions and nearest',dict(sorted(outcomes.items())))
    for day,z in cases.items():
        print('score',day,len(z),*map(sum,zip(*z)))
    summarize(cases)

    # Post hoc support ceiling. Multiple tags may show the same sound.
    all_rows = list(later(path, True))
    print('all tags disputes',dict(sorted(Counter(r[0] for r in all_rows).items())))
    # Are the later comparisons driven by one gallery year?
    queries = [q for q in primary if q[0] > '2015-03-31']
    for year in sorted({d.year for cls in data.values() for d in cls}):
        new = {}
        for name, block in data.items():
            v = [center(rows) for date,rows in block.items() if date.year!=year]
            if v:
                new[name] = center(v)
        outcomes = Counter()
        for day,i,g,d,x in queries:
            if g not in new or d not in new:
                outcomes['skip'] += 1
                continue
            a,b = (distances(x,new[k])[0] for k in (g,d))
            outcomes['G' if a<b else 'D' if a>b else 'tie'] += 1
        print('omit gallery year',year,dict(outcomes))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('xlsx',type=Path)
    p.add_argument('csv',type=Path)
    p.add_argument('--details',action='store_true')
    args = p.parse_args()
    main(args.xlsx,args.csv,args.details)
