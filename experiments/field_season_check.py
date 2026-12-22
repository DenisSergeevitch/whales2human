"""Independent T-625 recount by scanning earlier years afresh for each day."""
import csv
from collections import defaultdict
from hashlib import sha256
from math import log
from pathlib import Path
from statistics import fmean
import sys


def middle(seq):
    a = sorted(seq)
    return (a[(len(a)-1)//2]+a[len(a)//2])/2


def run(path, details):
    pin = '96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf'
    assert sha256(path.read_bytes()).hexdigest()==pin
    calls = defaultdict(list)
    with path.open(encoding='utf-8-sig') as f:
        for row in csv.DictReader(f):
            day = row['date']
            if len(day)!=10 or day[:4]!=row['year']:
                continue
            seq = calls[row['loc'],day]
            a,b = float(row['ICI1'] or 0), float(row['ICI2'] or 0)
            if min(a,b)>=.015 and int(row['nclicks'])>=3:
                seq.append((a,b))
    with details.open() as f:
        records = list(csv.DictReader(f,delimiter='\t'))
    check = {(r['mode'],r['site'],r['date']):r for r in records}
    assert len(check)==len(records)
    errors = []
    for mode in ('primary','unique'):
        medians = {}
        for key,v in calls.items():
            gaps = v if mode=='primary' else set(v)
            if len(gaps)>=5:
                medians[key] = middle(log(2.)-log(a+b) for a,b in gaps)
        days = defaultdict(list)
        for (site,date),y in sorted(medians.items()):
            start = min(d for s,d in calls if s==site and d[:4]==date[:4])
            older = sorted(d for s,d in medians if s==site and d[:4]<date[:4])
            if len(older)<2 or start==date or (site,start) not in medians:
                continue
            h = middle(medians[site,d] for d in older)
            first = medians[site,start]
            update = (h+first)/2
            placebo = (h+medians[site,older[-1]])/2
            reference = check.pop((mode,site,date))
            assert reference['first']==start and int(reference['history_days'])==len(older)
            for k,v in zip(('target','H','update','first_day','placebo'), (y,h,update,first,placebo)):
                errors.append(abs(float(reference[k])-v))
            days[date[:4],site].append(abs(h-y)-abs(update-y))
        years = defaultdict(list)
        for (year,site),v in days.items():
            years[year].append(fmean(v))
        values = [fmean(v) for v in years.values()]
        flips = [0.]
        for a in values:
            flips = [v+d for v in flips for d in (a,-a)]
        print(mode,sum(map(len,days.values())),len(days),len(years),'gain %.12f'%fmean(values),
              sum(g >= sum(values)-1e-12 for g in flips),len(flips))
    print('rows',len(records),'largest absolute difference %.4g'%max(errors))
    assert not check and max(errors)<1e-12


if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]))
