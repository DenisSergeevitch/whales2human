"""Rebuild T-623 forecasts with scalar distances and explicit pairwise CRPS."""
from collections import defaultdict
from datetime import datetime
from hashlib import sha256
from itertools import islice
from math import dist, exp, fsum, isfinite, log
from pathlib import Path
from statistics import mean, median
import csv
import sys


def source(file, digest, test):
    if sha256(file.read_bytes()).hexdigest()!=digest:
        raise ValueError(file.name)
    with file.open(encoding='utf-8-sig', newline='') as f:
        for i,r in enumerate(csv.DictReader(f),2):
            try:
                day = datetime.strptime(r['date'],'%Y%m%d' if test else '%Y-%m-%d').date()
            except ValueError:
                continue
            if test and day.year!=2023:
                continue
            if not test and (day.year!=int(r['year']) or day.year>=2023):
                continue
            n = int(r['nclicks']) if not test else 6
            a,b,c,d,e = [float(r['ICI'+str(j)] or 0) if j<n else 0. for j in range(1,6)]
            if min(a,b,c)<.015 or not all(map(isfinite,(a,b,c))):
                continue
            yield i,day.isoformat(),tuple(map(log,(a,b,c))),c,d,e,r.get('loc')=='GAL'


def choose(ranked, restricted):
    used = set()
    for _,line,day,future,local in ranked:
        if restricted and day in used:
            continue
        used.add(day)
        yield future


def measure(donors, third, observed):
    n = len(donors)
    times = [third*exp(g) for g in donors]
    estimates = list(map(log,times))
    discrepancy = fsum(abs(x-log(observed)) for x in estimates)/n
    spread = fsum(abs(x-y) for x in estimates for y in estimates)/(2*n*n)
    return discrepancy-spread,median(times)


def run(root, check):
    pool = source(root/'S02/pacific_coda_data.csv',
                  '96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf',False)
    test = source(root/'S03/codasp.galapagos.20260423.csv',
                  '7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d',True)
    refs = [(p,i,day,log(d)-log(c),loc) for i,day,p,c,d,e,loc in pool if d>0 and isfinite(d)]
    reference = {}
    with check.open(newline='') as f:
        for r in csv.DictReader(f,delimiter='\t'):
            key = r['mode'],int(r['line'])
            if key in reference:
                raise ValueError(key)
            reference[key] = r
    results = defaultdict(lambda:defaultdict(list))
    checked, worst, exact = 0,0.,0
    for i,day,p,c,d,e,_ in test:
        if not d>0:
            continue
        ranked = sorted((dist(p,q),line,date,ratio,loc) for q,line,date,ratio,loc in refs)
        exact += int(ranked[0][0]==0)
        for mode in ('primary','no_exact','one_per_date','interior'):
            if mode=='interior' and e<=0:
                continue
            values = {}
            for name,site in [('pooled',None),('local',True),('elsewhere',False),('repeat',None)]:
                if name=='repeat':
                    ratios = [0.]
                else:
                    eligible = (row for row in ranked if (site is None or row[-1]==site)
                                and (mode!='no_exact' or row[0]!=0))
                    ratios = list(islice(choose(eligible,mode=='one_per_date'),32))
                    assert len(ratios)==32
                values[name],values[name+'_median_s'] = measure(ratios,c,d)
            original = reference.pop((mode,i))
            assert original['date']==day and float(original['observed_s'])==d
            worst = max(worst,max(abs(float(original[k])-v) for k,v in values.items()))
            results[mode][day].append(values['pooled']-values['local'])
            checked += 1
    assert not reference and worst<1e-10
    for mode,panel in results.items():
        print(mode, sum(map(len,panel.values())),len(panel),'gain %.12f'%mean(map(mean,panel.values())))
    print('scored exact openings',exact,'rows checked',checked,'max error %.4g'%worst)


if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]))
