"""T-626 independent rational replay and direct hierarchical ranking."""
from collections import defaultdict
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from statistics import mean,median
import csv
import sys


def source(path,old):
    pin = ('96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf' if old else
           '7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d')
    if sha256(path.read_bytes()).hexdigest()!=pin:
        raise ValueError(path)
    with path.open(encoding='utf-8-sig',newline='') as f:
        for i,r in enumerate(csv.DictReader(f),2):
            if old:
                if (r['loc']!='GAL' or len(r['date'])!=10 or r['date'][:4]!=r['year']
                        or r['year']>='2023' or int(r['nclicks'])<4):
                    continue
            elif not r['date'].startswith('2023'):
                continue
            us = tuple(Fraction(r['ICI'+str(j)] or '0')*1000000 for j in (1,2,3))
            if min(us)>=15000:
                yield r['date'].replace('-',''),i,us


def distance(gaps,unit):
    return median(min(x%unit,unit-x%unit) for x in gaps)


def replay(older,newer,bin_us,details):
    def match_key(gaps):
        return tuple(round(x/bin_us) for x in gaps)
    archive = defaultdict(list)
    for day,i,gaps in older:
        archive[match_key(gaps)].append((day,i,distance(gaps,100)))
    matched_days, matched_calls = set(),set()
    by_date = defaultdict(list)
    count = 0
    for day,i,gaps in newer:
        score = distance(gaps,100)
        strata = defaultdict(list)
        for date,j,other in archive[match_key(gaps)]:
            matched_days.add(date)
            matched_calls.add(j)
            count += 1
            strata[date].append(Fraction(int(other<score)+int(other<=score),2))
        if strata:
            value = mean(mean(v) for v in strata.values())
            by_date[day].append(value)
            assert abs(float(value) - details.pop((bin_us,i)))<1e-12
    overall = mean(mean(v) for v in by_date.values())
    print(bin_us,'pairs',count,'old calls and dates',len(matched_calls),len(matched_days),
          'recent calls and dates',sum(map(len,by_date.values())),len(by_date),'accuracy %.12f'%float(overall))


if __name__=='__main__':
    root = Path(sys.argv[1])
    past = list(source(root/'S02/pacific_coda_data.csv',True))
    recent = list(source(root/'S03/codasp.galapagos.20260423.csv',False))
    with open(sys.argv[2],newline='') as f:
        rows = list(csv.DictReader(f,delimiter='\t'))
    details = {(int(Fraction(r['bin_s'])*1000000),int(r['line'])):float(r['grid']) for r in rows}
    assert len(rows)==len(details)
    for width in (20000,10000):
        replay(past,recent,width,details)
    assert not details
