"""Second reconstruction from column indices, incremental history and subset probabilities."""
import csv
import sys
from collections import Counter, defaultdict
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
from math import log
from pathlib import Path
from statistics import mean

PIN = '96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf'


def read(path,screen):
    if sha256(path.read_bytes()).hexdigest()!=PIN:
        raise ValueError('Wrong CSV')
    seen,first,rows = defaultdict(list),{},[]
    with path.open(encoding='utf-8-sig',newline='') as f:
        lines = csv.reader(f)
        h = next(lines)
        start = h.index('ICI1')
        for line,r in enumerate(lines,2):
            c,t = r[h.index('clan_name')],r[h.index('coda_type')]
            n = int(r[h.index('nclicks')])
            if n not in [4,7] or c in ['','NA','#N/A']:
                continue
            try:
                d = datetime.strptime(r[h.index('date')],'%Y-%m-%d').date()
            except ValueError:
                continue
            if d.year!=int(r[h.index('year')]):
                continue
            if n==7 and first.get((c,t),9999)>d.year:
                first[c,t] = d.year
            raw = [Fraction(x or 0) for x in r[start:start+n-1]]
            if any(x*200<3 for x in raw):
                continue
            if screen and any(all(abs(x-y)*500<1 for x,y in zip(raw,b)) for b in seen[n,d]):
                continue
            seen[n,d].append(raw)
            rows.append((d,line,c,t,n,[log(x) for x in raw]))
    return first,sorted(rows)


def vector_mean(v):
    return list(map(mean,zip(*v)))


def expected(q,book,k,match):
    def residual(template):
        r = [x-y for x,y in zip(q,template)]
        if match:
            # Subtract the two observed boundary residuals first, then center.
            r = [v-r[2] for v in r[:3]]+[v-r[3] for v in r[3:]]
        center = sum(r)/6
        return sum(abs(x-center) for x in r)/6
    vals = sorted(map(residual,book))
    # Sequential probability of selecting this rank given all smaller ones missed.
    mass = Fraction(1)
    answer = 0
    for i,x in enumerate(vals):
        prob = mass*k/(len(vals)-i)
        answer += x*float(prob)
        mass -= prob
        if not mass:
            break
    assert not mass
    return answer


def evaluate(first,rows,match):
    history = defaultdict(lambda:defaultdict(list))
    scored = {}
    for year in sorted({r[0].year for r in rows}):
        fours,sevens = defaultdict(dict),defaultdict(list)
        for (clan,t,n),series in history.items():
            shape = vector_mean([vector_mean(v) for v in series.values()])
            if n==4:
                fours[clan][t] = shape
            else:
                sevens[clan].append(shape)
        books = {}
        for c,forms in fours.items():
            if len(forms)>=2:
                books[c] = [forms[i]+forms[j] for i in forms for j in forms if i!=j]
        for d,i,c,t,n,q in rows:
            if d.year!=year:
                continue
            history[c,t,n][d].append(q)
            if n!=7 or first[c,t]!=year or c not in books or not sevens[c] or len(books)<2:
                continue
            k = min(len(sevens[c]),min(map(len,books.values())))
            far = [expected(q,data,k,match) for tag,data in books.items() if tag!=c]
            scored[c,d,t,i,k] = (expected(q,books[c],k,match),
                                 expected(q,sevens[c],k,match),mean(far))
    return scored


def summarize(records):
    if not records:
        return ()
    labels = defaultdict(set)
    dates = defaultdict(set)
    counts = Counter()
    for clan,d,t,line,k in records:
        labels[clan,d.year].add(t)
        dates[clan,d.year,t].add(d)
        counts[clan,d,t] += 1
    sums = [0.,0.,0.]
    for (c,d,t,i,k),v in records.items():
        divisor = len(labels)*len(labels[c,d.year])*len(dates[c,d.year,t])*counts[c,d,t]
        for j,n in enumerate(v):
            sums[j] += n/divisor
    return sums

def fmt(values):
    return ' '.join(f'{x:.8f}' for x in values)


def report(name,data,detail=False):
    dates = {d for c,d,t,i,k in data}
    cells = {(c,d.year) for c,d,t,i,k in data}
    entries = {(c,t) for c,d,t,i,k in data}
    years = {d.year for d in dates}
    clans = {c for c,y in cells}
    scores = summarize(data)
    print('summary',name,len(data),len(dates),len(entries),len(cells),len(years),
          len(clans),fmt(scores) or 'NA')
    if not detail:
        return
    for c,y in sorted(cells):
        subset = {key:v for key,v in data.items() if key[0]==c and key[1].year==y}
        widths = {key[-1] for key in subset}
        k, = widths
        print('season',c,y,k,len(subset),len({r[2] for r in subset}),fmt(summarize(subset)))
    for key,v in sorted(data.items()):
        print('row',*key,fmt(v))
    for mode,values,get in [('date',dates,lambda r:r[1]),('year',years,lambda r:r[1].year),
                            ('clan',clans,lambda r:r[0])]:
        for u in sorted(values):
            kept = {key:v for key,v in data.items() if get(key)!=u}
            a,b,c = summarize(kept)
            print('omit',mode,u,fmt([b-a,c-a]))


if __name__ == '__main__':
    first,rows = read(Path(sys.argv[1]),True)
    result = evaluate(first,rows,True)
    report('main',result,True)
    report('tempo',evaluate(first,rows,False))
    report('K2',{k:v for k,v in result.items() if k[-1]>=2})
    days = defaultdict(set)
    for c,d,t,i,k in result:
        days[c,t].add(d)
    report('repeated',{r:v for r,v in result.items() if len(days[r[0],r[2]])>=2})
    first,rows = read(Path(sys.argv[1]),False)
    report('no_screen',evaluate(first,rows,True))
