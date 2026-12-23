"""Recount from decimal gaps with a growing library and logged predictions."""
import csv
import sys
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal as D
from hashlib import sha256
from math import fsum, log
from pathlib import Path
from statistics import median


def load(path):
    if sha256(path.read_bytes()).hexdigest() != '96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf':
        raise ValueError('Wrong Pacific source')
    archive = defaultdict(list)
    previous = defaultdict(list)
    with path.open(encoding='utf-8-sig') as f:
        for record in csv.DictReader(f):
            try:
                d = datetime.strptime(record['date'],'%Y-%m-%d').date()
            except ValueError:
                continue
            n = int(record['nclicks'])
            a,c,t = (record[k] for k in ('loc','clan_name','coda_type'))
            if str(d.year)!=record['year'] or n<3 or n>10 or 'NOISE' in t:
                continue
            if any(s in ('','NA','#N/A') for s in (a,c,t)):
                continue
            intervals = [D(record['ICI'+str(i)]) for i in range(1,n)]
            if any(g<=0 for g in intervals):
                continue
            eq = any(all(abs(x-y)<D('.002') for x,y in zip(intervals,v))
                     for v in previous[n,d])
            if not eq:
                previous[n,d].append(intervals)
            archive[d.year].append((a,c,d,(n,t),sum(intervals),eq))
    return archive


def fmt(values):
    return ' '.join(f'{x:.9f}' for x in values)


def replay(archive,remove):
    past = defaultdict(list)
    earliest = set()
    output = defaultdict(list)
    for year in sorted(archive):
        daily = defaultdict(lambda:defaultdict(list))
        for site,unit,d,key,x,copy in archive[year]:
            if remove and copy:
                continue
            daily[site,unit][d,key].append(x)
        for (site,unit),records in sorted(daily.items()):
            if (site,unit) in earliest:
                continue
            earliest.add((site,unit))
            # On the first year of the pair there can be no local past.
            ref = {k:median(v) for (clan,k),v in past.items() if clan==unit}
            first = min(d for d,k in records)
            library = {k:median(rows) for (d,k),rows in records.items() if d==first and k in ref}
            if not library:
                continue
            sizes = {k:len(records[first,k]) for k in library}
            top = min(library,key=lambda k:(-sizes[k],k))
            def transfer(k):
                return log(library[k])-log(ref[k])
            for (date,target),v in sorted(records.items()):
                if date<=first or target==top or target not in ref:
                    continue
                base = ref[target]
                true = log(median(v))
                reference = log(base)
                baseline = abs(true-reference)
                one = abs(true-(reference+transfer(top)))
                pool = sorted(library.keys()-{target,top})
                idx = year,site,unit,first,*top,date,*target,len(pool)
                additive = base + library[top] - ref[top]
                if additive>0:
                    losses = (one,baseline,abs(true-log(additive)))
                    output['pilot'].append((idx,losses))
                    tied = [abs(true-reference-transfer(k)) for k in pool if sizes[k]==sizes[top]]
                    if tied:
                        output['same-frequency'].append((idx,losses+(fsum(tied)/len(tied),)))
                if len(pool)>1:
                    forecast = [reference+transfer(k) for k in pool]
                    errors = (abs(true-median(forecast)),baseline,one,
                              fsum(abs(true-r) for r in forecast)/len(forecast))
                    output['other'].append((idx,errors))
        for (site,unit),records in daily.items():
            for (date,key),v in records.items():
                past[unit,key].extend(v)
    for mode in ('pilot','same-frequency','other'):
        rows = output[mode]
        if not rows:
            print(mode,'no cases')
            continue
        sizes = Counter(k[1:3] for k,v in rows)
        for k,v in rows:
            print('case',mode,*k,fmt(v))
        summary = [fsum(v[i]/sizes[k[1:3]] for k,v in rows)/len(sizes)
                   for i in range(len(rows[0][1]))]
        print('summary',mode,len(rows),len(sizes),len({a for a,c in sizes}),
              len({c for a,c in sizes}),fmt(summary))


if __name__=='__main__':
    archive = load(Path(sys.argv[1]))
    for remove in (True,False):
        replay(archive,remove)
