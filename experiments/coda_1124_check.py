"""T-1124. Independent calculation from CSV positions and decimal gaps."""
import csv
import sys
from collections import defaultdict,Counter
from datetime import datetime
from decimal import Decimal
from hashlib import sha256
from itertools import combinations,product
from pathlib import Path
from math import log,exp
from statistics import mean,median


def table(screen):
    f = Path(sys.argv[1])
    if sha256(f.read_bytes()).hexdigest()!='96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf':
        raise ValueError(f)
    seen = defaultdict(list)
    with f.open(encoding='utf-8-sig') as stream:
        reader = csv.reader(stream)
        next(reader)
        for r in reader:
            if r[0] not in ('REG','SH','PALI','FP','RI','SI','PO') or r[2] in ('','NA','#N/A'):
                continue
            try:
                d = datetime.strptime(r[6],'%Y-%m-%d').date()
            except ValueError:
                continue
            if str(d.year)!=r[5] or int(r[10]) not in range(3,11):
                continue
            iv = tuple(Decimal(x) for x in r[12:11+int(r[10])])
            if min(iv)<=0:
                continue
            day = seen[d,len(iv)]
            if screen and any(max(abs(x-y) for x,y in zip(iv,u))<Decimal('0.002') for u in day):
                continue
            day.append(iv)
            yield (r[0],r[4],r[10],r[2]),d,tuple(map(float,iv))


def show(vals):
    return ' '.join(f'{v:.11f}' for v in vals)


def pairs(screen,adjust):
    cells = defaultdict(lambda:defaultdict(list))
    for key,d,iv in table(screen):
        cells[key][d].append([x/sum(iv) for x in iv])
    out = []
    for key,calendar in cells.items():
        vals = {}
        for day,group in calendar.items():
            n = len(group)
            if n<2:
                continue
            total = [sum(z) for z in zip(*group)]
            # Replace the self inner product by the mean of off-diagonal
            # inner products for a date with repeated calls.
            diag = sum(x*x for v in group for x in v)
            norm = sum(z*z for z in total)
            within = (norm-diag)/(n*(n-1)) if adjust else norm/(n*n)
            vals[day] = [x/n for x in total],within
        for d,e in combinations(sorted(vals),2):
            x,a = vals[d]
            y,b = vals[e]
            target = a+b-2*sum(i*j for i,j in zip(x,y))
            gap = (e-d).days
            out.append((key,e.year,gap,target))
    return out


def check(label):
    data = pairs(label!='all',label!='raw')
    result = []
    total = count = neg = 0
    for clan in sorted({k[0] for k,y,t,z in data}):
        train = [(k,t,z) for k,y,t,z in data if y<=2009 and k[0]!=clan]
        test = [(k,t,z) for k,y,t,z in data if y>2009 and k[0]==clan]
        freq = Counter(k for k,t,z in train)
        current = Counter(k for k,t,z in test)
        if len(freq)<3 or len({t for k,t,z in train})<2 or not current:
            continue
        count += len(current)
        total += len(test)
        neg += sum(z<0 for k,t,z in test)
        scores = []
        for code in ('saturation','baseline','linear'):
            def transform(t):
                return -exp(-t/365) if code=='saturation' else (t if code=='linear' else 0)
            xbar = sum(transform(t)/freq[k] for k,t,z in train)/len(freq)
            ybar = sum(z/freq[k] for k,t,z in train)/len(freq)
            num = sum((transform(t)-xbar)*(z-ybar)/freq[k] for k,t,z in train)
            den = sum((transform(t)-xbar)**2/freq[k] for k,t,z in train)
            b = max(0,num/den) if den else 0
            mse = sum((z-ybar-b*(transform(t)-xbar))**2/current[k] for k,t,z in test)/len(current)
            scores.append(mse)
        result.append(scores)
    print(label,'clans',len(result),'cells',count,'date-pairs',total,'negative',neg,
          'means',show([mean(z) for z in zip(*result)]))


for variant in ['main','all','raw']:
    check(variant)
