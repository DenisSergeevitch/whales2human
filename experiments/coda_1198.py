"""Pilot tempo-calibration replay and transfer from other first-day forms."""
import csv
import math
import random
import sys
from collections import Counter, defaultdict
from datetime import date
from hashlib import sha256
from pathlib import Path
from statistics import mean, median, quantiles

PIN = '96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf'


def read(path, screen):
    if sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError('Expected Pacific S02 v2')
    cells = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    seen = defaultdict(list)
    counts = Counter()
    with path.open(encoding='utf-8-sig') as stream:
        for r in csv.DictReader(stream):
            try:
                day = date.fromisoformat(r['date'])
                if str(day.year) != r['year']:
                    raise ValueError()
            except ValueError:
                counts['date'] += 1
                continue
            area,clan,code = r['loc'],r['clan_name'],r['coda_type']
            n = int(r['nclicks'])
            if not 3 <= n <= 10 or {area,clan,code} & {'','NA','#N/A'} or 'NOISE' in code:
                counts['metadata'] += 1
                continue
            gaps = tuple(round(float(r[f'ICI{i}'])*1e9) for i in range(1,n))
            if min(gaps) <= 0:
                counts['gaps'] += 1
                continue
            prior = seen[day,n]
            if screen and any(max(abs(a-b) for a,b in zip(gaps,v)) < 2000000 for v in prior):
                counts['copies'] += 1
                continue
            prior.append(gaps)
            cells[day.year,area,clan][day][n,code].append(sum(gaps))
            counts['used'] += 1
    print('input',dict(counts),'dates',len({d for d,n in seen}))
    return cells


def fmt(row):
    return ' '.join(f'{x:.9f}' for x in row)


def center(rows):
    return tuple(mean(col) for col in zip(*rows))


def summarize(mode,rows,cells):
    if not rows:
        print(mode,'no cases')
        return
    groups = defaultdict(list)
    for (year,area,clan,start,anchor,d,t,n),loss in rows:
        groups[year,area,clan].append(loss)
        print('case',mode,year,area,clan,start,*anchor,d,*t,n,fmt(loss))
    pairs = {k:center(v) for k,v in groups.items()}
    for k,v in pairs.items():
        print('pair',mode,*k,len(groups[k]),fmt(v))
    areas = sorted({a for y,a,c in groups})
    clans = sorted({c for y,a,c in groups})
    print('summary',mode,len(rows),len(groups),len(areas),len(clans),fmt(center(pairs.values())))
    print('observations',mode,'later dates',len({key[5] for key,v in rows}),
          'target calls',sum(len(cells[k[:3]][k[5]][k[6]]) for k,v in rows),
          'beat no correction by pair',sum(v[0]<v[1] for v in pairs.values()),
          'ties',sum(v[0]==v[1] for v in pairs.values()))
    worst = max(rows,key=lambda x:x[1][0]-x[1][1])
    print('worst against zero correction',mode,worst)
    for col in range(1,len(rows[0][1])):
        values = {k:v[col]-v[0] for k,v in pairs.items()}
        def omissions(index,labels):
            scores = [mean(v for k,v in values.items() if k[index]!=q) for q in labels]
            return min(scores),max(scores)
        by_area = [[v for k,v in values.items() if k[1]==a] for a in areas]
        rng = random.Random(1192)
        boot = [mean(x for region in rng.choices(by_area,k=len(areas)) for x in region)
                for _ in range(4999)]
        q = quantiles(boot,n=40,method='inclusive')
        print('gain',mode,col,fmt((mean(values.values()),*omissions(1,areas),
               *omissions(2,clans),q[0],q[-1])))


def run(path,screen):
    print('remove copies',screen)
    cells = read(path,screen)
    used = set()
    counts = Counter()
    pilot,other,matched = [],[],[]
    for (y,a,c),days in sorted(cells.items()):
        print('dates',y,a,c,*sorted(days))
        if (a,c) in used:
            continue
        used.add((a,c))
        if len(days)==1:
            counts['one day'] += 1
            continue
        earlier = defaultdict(list)
        for (year,area,clan),past in cells.items():
            if year<y and area!=a and clan==c:
                for day in past.values():
                    for t,v in day.items():
                        earlier[t].extend(v)
        ref = {t:median(v) for t,v in earlier.items()}
        start = min(days)
        first = days[start]
        common = sorted(first.keys() & ref.keys())
        if not common:
            counts['no shared first form'] += 1
            continue
        anchor = max(common,key=lambda t:len(first[t]))
        shift = {t:math.log(median(first[t])/ref[t]) for t in common}
        add = median(first[anchor])-ref[anchor]
        print('anchor',y,a,c,start,*anchor,len(first[anchor]),len(common))
        for d,calls in sorted(days.items()):
            if d==start:
                continue
            for t,events in sorted(calls.items()):
                if t==anchor:
                    counts['same form'] += 1
                    continue
                if t not in ref:
                    counts['no target history'] += 1
                    continue
                delta = math.log(median(events)/ref[t])
                rest = [k for k in common if k!=anchor and k!=t]
                key = y,a,c,start,anchor,d,t,len(rest)
                one = abs(delta-shift[anchor])
                if ref[t]+add>0:
                    errors = (one,abs(delta),abs(delta-math.log(1+add/ref[t])))
                    pilot.append((key,errors))
                    ties = [abs(delta-shift[k]) for k in rest if len(first[k])==len(first[anchor])]
                    if ties:
                        matched.append((key,errors+(mean(ties),)))
                else:
                    counts['nonpositive additive'] += 1
                if len(rest)>=2:
                    offsets = [shift[k] for k in rest]
                    errors = (abs(delta-median(offsets)),abs(delta),one,
                              mean(abs(delta-x) for x in offsets))
                    other.append((key,errors))
                else:
                    counts['fewer than two alternatives'] += 1
    print('support',len(cells),len(used),dict(counts))
    summarize('pilot',pilot,cells)
    summarize('same-frequency',matched,cells)
    summarize('other',other,cells)


if __name__=='__main__':
    for screen in (True,False):
        run(Path(sys.argv[1]),screen)
