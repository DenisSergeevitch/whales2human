"""T-625. A fixed first-day update on Pacific archive days."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import date
from decimal import Decimal
from hashlib import sha256
from itertools import product
from math import log
from pathlib import Path
from statistics import mean, median

PIN = '96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf'


def daily(path):
    if sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError('wrong S02 file')
    groups = defaultdict(list)
    seen, counts = set(), Counter()
    with path.open(encoding='utf-8-sig', newline='') as file:
        for r in csv.DictReader(file):
            counts['input'] += 1
            if len(r['date']) != 10 or r['year'] != r['date'][:4]:
                counts['date'] += 1
                continue
            day = date.fromisoformat(r['date'])
            key = day,r['grpvar'],r['coda_number']
            if key in seen:
                raise ValueError('duplicate call key')
            seen.add(key)
            cell = groups[r['loc'],day]
            a,b = (Decimal(r[k] or '0') for k in ('ICI1','ICI2'))
            if int(r['nclicks'])>=3 and min(a,b)>=Decimal('.015'):
                cell.append((a,b))
                counts['used'] += 1
            else:
                counts['opening'] += 1
    print('calls',dict(counts),'site-days',len(groups))
    return groups


def forecast(groups, unique=False):
    cells, history = defaultdict(dict), defaultdict(list)
    for (site,day), seq in groups.items():
        pairs = set(seq) if unique else seq
        cells[site,day.year][day] = median(log(2/float(a+b)) for a,b in pairs) if len(pairs)>=5 else None
    counts = Counter()
    table = []
    for (site,year), days in sorted(cells.items()):
        first = min(days)
        prior = history[site]
        ready = days[first] is not None and len(prior)>=2
        counts['cells'] += 1
        if len(days)==1:
            counts['no later day'] += 1
        elif days[first] is None:
            counts['too few on first day'] += 1
        elif len(prior)<2:
            counts['too few historical days'] += 1
        elif not any(days[d] is not None for d in days if d!=first):
            counts['no eligible target day'] += 1
        else:
            counts['scored cells'] += 1
        if ready:
            h = median(prior)
            f = days[first]
            preds = (h,(h+f)/2,f,(h+prior[-1])/2)
        for day,target in sorted(days.items()):
            if day!=first:
                if not ready:
                    counts['unavailable forecast'] += 1
                elif target is None:
                    counts['missing target'] += 1
                else:
                    counts['scored days'] += 1
                    table.append((site,day,first,len(prior),target,*preds))
        prior.extend(v for d,v in sorted(days.items()) if v is not None)
    print('unique' if unique else 'primary',dict(counts))
    print('no scores, sites',*sorted({s for s,y in cells}-{r[0] for r in table}))
    print('no scores, years',*sorted({y for s,y in cells}-{r[1].year for r in table}))
    return table


def averages(rows):
    return tuple(mean(x) for x in zip(*rows))


def gain(v):
    return v[0]-v[1]


def report(label, table, verbose=False):
    if not table:
        print(label,'abstain')
        return
    errors = defaultdict(list)
    for site,day,start,n,y,*pred in table:
        errors[day.year,site].append(tuple(abs(y-x) for x in pred))
    years = defaultdict(list)
    print(label,'days cells sites years',len(table),len(errors),len({s for y,s in errors}),len({y for y,s in errors}))
    for (year,site), losses in sorted(errors.items()):
        cell = averages(losses)
        years[year].append(cell)
        if verbose:
            print('cell',year,site,len(losses),*(f'{v:.8f}' for v in (*cell,gain(cell))))
    by_year = {k:averages(v) for k,v in years.items()}
    final = averages(by_year.values())
    print('loss H update first placebo',*(f'{v:.10f}' for v in final),'gain %.10f'%gain(final),
          'relative %.7f'%(gain(final)/final[0]))
    print('pooled gain %.10f'%mean(gain(v) for seq in errors.values() for v in seq))
    if not verbose:
        return
    gains = [gain(v) for v in by_year.values()]
    for year,value in by_year.items():
        print('year',year,'gain %.9f'%gain(value),'omit %.9f'%mean(gain(v) for y,v in by_year.items() if y!=year))
    count = sum(sum(a*b for a,b in zip(gains,signs))>=sum(gains)-1e-12
                for signs in product((-1,1),repeat=len(gains)))
    print('sign reference',count,'of',2**len(gains))
    def change(row):
        return abs(row[4]-row[5])-abs(row[4]-row[6])
    def weighted(row):
        s,d = row[:2]
        return change(row)/(len(errors[d.year,s])*len(years[d.year])*len(years))
    for key in (change,weighted):
        for row in (max(table,key=key),min(table,key=key)):
            print('extreme',key.__name__,row[0],row[1],*(f'{v:.8f}' for v in (*row[4:7],change(row),weighted(row))))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path)
    p.add_argument('--details',type=Path)
    args = p.parse_args()
    groups = daily(args.source)
    rows = forecast(groups)
    report('primary',rows,True)
    counts = Counter(row[0] for row in rows)
    largest = min(counts,key=lambda k:(-counts[k],k))
    report('without '+largest,[r for r in rows if r[0]!=largest])
    report('one week',[r for r in rows if (r[1]-r[2]).days>=7])
    unique = forecast(groups,True)
    report('distinct pairs',unique)
    if args.details:
        with args.details.open('w',newline='') as f:
            w = csv.writer(f,delimiter='\t',lineterminator='\n')
            w.writerow(['mode','site','date','first','history_days','target','H','update','first_day','placebo'])
            for label,panel in [('primary',rows),('unique',unique)]:
                w.writerows([label,*r] for r in panel)


if __name__=='__main__':
    main()
