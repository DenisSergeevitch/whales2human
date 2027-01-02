"""What can two shorter lengths predict about the next longer call?

Usage: python -I forecast.py PACIFIC MEDITERRANEAN DOMINICA PAIRS
"""
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from math import log, sqrt
from pathlib import Path
from statistics import fmean
from typing import NamedTuple
import csv
import sys
from importlib.util import module_from_spec,spec_from_file_location


spec = spec_from_file_location('screens',Path(__file__).with_name('screens.py'))
quality = module_from_spec(spec)
spec.loader.exec_module(quality)


DIGESTS = {
    'S02':'96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf',
    'S782M':'67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71',
    'S01':'53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45',
    'pairs':'61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b',
}
GAP = Decimal('0.015')
ORDER = ('E','left','right','zero','R','X')
ONLINE = (*ORDER,'historical','last','prefix')
SEPARATION = ('distance2','tied')


class Call(NamedTuple):
    day: str
    gaps: tuple
    logs: tuple


class Scores(NamedTuple):
    day: str
    m: int
    count: int
    losses: tuple


def csv_rows(file):
    with file.open(encoding='utf-8-sig',newline='') as f:
        for i,r in enumerate(csv.DictReader(f),2):
            yield i,{k.lower():v.strip() for k,v in r.items()}


def duration(text):
    if not text or text in ('NA','#N/A'):
        return None
    d = Decimal(text)
    return d if d.is_finite() and d>0 else None


def load(source,path,duplicates):
    counts, records, coarse = Counter(), [], set()
    for i,r in csv_rows(path):
        counts['raw'] += 1
        if source=='S02':
            day = r['date']
            if len(day)!=10 or day[:4]!=r['year']:
                counts['uncertain date'] += 1
                continue
        elif source=='S782M':
            d = datetime.strptime(r['date'],'%m/%d/%Y')
            assert (d.year,d.month,d.day)==tuple(int(r[k]) for k in ('year','month','day'))
            day = d.date().isoformat()
            if r['codacontam'].lower()!='clean':
                counts['other than clean'] += 1
                continue
            if int(r['codanum']) in quality.repeats:
                counts['copy'] += 1
                continue
        else:
            day = datetime.strptime(r['date'].replace('-','/'),'%d/%m/%Y').date().isoformat()
            if day==quality.excluded:
                counts['missing marks date'] += 1
                continue
            if i in duplicates:
                counts['copy'] += 1
                continue
            if day==quality.later:
                day=quality.earlier
        m = int(Decimal(r['nclicks']))-1
        gaps = tuple(duration(r.get(f'ici{j}')) for j in range(1,m+1))
        if source=='S02' and quality.first_month<=day[:7]<=quality.last_month:
            listed = [duration(v) for key,v in r.items() if key.startswith('ici') and key[3:].isdigit()]
            if all(abs((v*1000).remainder_near(5)) < Decimal('.051') for v in listed if v):
                coarse.add(day)
        logs = tuple(log(x) if x and x>=GAP else None for x in gaps)
        records.append(Call(day,gaps,logs))
    clean = [r for r in records if r.day not in coarse]
    counts['coarse days'] = len(coarse)
    counts['coarse date rows'] = len(records)-len(clean)
    counts['included'] = len(clean)
    print(source,dict(counts))
    return clean


def complete(calls):
    return [c for c in calls if 3<=len(c.gaps)<=9 and None not in c.logs]


def far(calls):
    """Retroactive check for possible copies spanning different years."""
    groups = defaultdict(list)
    for i,c in enumerate(calls):
        groups[len(c.gaps)].append((c.gaps,c.day[:4],i))
    epsilon = Decimal('.002')
    removed = set()
    for rows in groups.values():
        rows.sort()
        for k,(g,y,i) in enumerate(rows):
            j = k+1
            while j<len(rows) and rows[j][0][0]-g[0]<=epsilon:
                x,year,line = rows[j]
                if year!=y and all(abs(v-w)<=epsilon for v,w in zip(x,g)):
                    removed.update((i,line))
                j+=1
    print('possible copies removed',len(removed))
    return [c for i,c in enumerate(calls) if i not in removed]


def local(x):
    return {j:x[j-2]-2*x[j-1]+x[j] for j in range(2,len(x))}


def stretch(profile,m):
    """Change m-1 log-gap positions to m, represented by second differences."""
    return {j:((j-2)*profile.get(j-1,0)+(m-j-1)*profile.get(j,0))/(m-1)
            for j in range(2,m)}


def guesses(short,mid,m):
    one = stretch(mid,m)
    two = stretch(stretch(short,m-1),m)
    return {j:(mid[j-1]+mid[j]-short[j-1],mid[j],mid[j-1],0.,
               one[j],2*one[j]-two[j]) for j in range(3,m-1)}


def synth():
    # A two-ended shape can also look exactly like stretching.
    def harmonic(j):
        return sum(Fraction(1,i) for i in range(1,j+1))

    for variant in ('additive','shared'):
        cache = {}
        for m in range(3,10):
            x = [Fraction(m*j+1) + (j**4+(m+1-j)**3 if variant=='additive' else
                 harmonic(j-1)-3*harmonic(m-j)) for j in range(1,m+1)]
            cache[m] = local(x)
            if m>=5:
                for j,values in guesses(cache[m-2],cache[m-1],m).items():
                    assert values[0]==cache[m][j]
                    if variant=='shared':
                        assert values[4]==cache[m][j]
    print('synthetic identity and non-flat overlap pass')


def splitting(records):
    """Sufficient statistics for estimation and scoring in A."""
    blocks = defaultdict(list)
    for c in records:
        blocks[c.day,len(c.gaps)].append(local(c.logs))
    stats = {}
    for (day,m),patterns in blocks.items():
        stats[day,m] = (len(patterns),
                        {j:fmean(row[j] for row in patterns) for j in range(2,m)},
                        {j:fmean(row[j]**2 for row in patterns) for j in range(2,m)})
    return stats


def mean_year_day(day_values):
    grouped = defaultdict(list)
    for d,values in day_values.items():
        grouped[d[:4]].append(values)
    return tuple(map(fmean,zip(*(tuple(map(fmean,zip(*values))) for values in grouped.values()))))


def fit(stats,year,omit):
    estimates = {}
    for k in range(3,9):
        used = {day:values for (day,m),values in stats.items()
                if m==k and day[:4]<year and day[:4]!=omit}
        if len(used)<3 or sum(n for n,_,_ in used.values())<10:
            continue
        profile = mean_year_day({day:tuple(mu.values()) for day,(_,mu,_) in used.items()})
        estimates[k] = dict(enumerate(profile,2))
    return {m:guesses(estimates[m-2],estimates[m-1],m) for m in range(5,10)
            if m-2 in estimates and m-1 in estimates}


def hidden(stats,history,omit):
    results,skipped = [],Counter()
    for (day,m),(n,mu,second) in stats.items():
        if m<5 or day[:4]==omit:
            continue
        pred = history[day[:4]].get(m)
        if pred is None:
            skipped[m] += n
            continue
        losses = []
        for j,q in pred.items():
            items = [second[j]-2*mu[j]*v+v*v for v in q]
            items.extend(((q[0]-q[4])**2,int(abs(q[0]-q[4])<=1e-12)))
            losses.append(items)
        results.append(Scores(day,m,n,tuple(map(fmean,zip(*losses)))))
    return results,skipped


def issue(prefix,weights):
    """No count or continuation field. Log gap 4 given three log intervals."""
    a,b,c = prefix
    return (*(2*c-b+z for z in weights),c,(a+b+c)/3)


def learn_continuation(earlier,rules):
    support = 0
    table = defaultdict(list)
    for row in earlier:
        m = len(row.logs)
        x = row.logs
        if m<4 or None in x[:4]:
            continue
        direct = x[1]-2*x[2]+x[3]
        if m in rules:
            values = rules[m][3]
            support += 1
        else:
            values = (direct,)*len(ORDER)
        table[row.day].append((*values,direct))
    if not support or len(table)<3 or sum(map(len,table.values()))<10:
        return None
    return mean_year_day({day:tuple(map(fmean,zip(*scores))) for day,scores in table.items()})


def online(calls,history,omit):
    models = {year:learn_continuation((c for c in calls if c.day[:4]<year and c.day[:4]!=omit),rules)
              for year,rules in history.items()}
    blocks,counts = defaultdict(list),Counter()
    for c in calls:
        year = c.day[:4]
        if year==omit:
            continue
        prefix = c.logs[:3]
        if len(prefix)<3 or None in prefix:
            counts['ineligible'] += 1
            continue
        if models[year] is None:
            counts['training abstentions'] += 1
            continue
        predicted = issue(prefix, models[year])
        assert issue((prefix+(999.,)*8)[:3],models[year]) == predicted
        counts['issued'] += 1
        if len(c.logs)==3:
            counts['no fourth'] += 1
        elif c.logs[3] is None:
            counts['unusable fourth'] += 1
        else:
            counts['graded'] += 1
            blocks[c.day].append([(c.logs[3]-v)**2 for v in predicted])
    scores = [Scores(d,0,len(vals),tuple(map(fmean,zip(*vals)))) for d,vals in blocks.items()]
    return scores,counts


def summarize(records,names):
    if not records:
        return None
    grouped = defaultdict(dict)
    for s in records:
        grouped[s.m][s.day] = s.losses
    means = list(map(fmean,zip(*(mean_year_day(block) for block in grouped.values()))))
    lengths = len(grouped)
    years = len({r.day[:4] for r in records})
    days = len({r.day for r in records})
    calls = sum(r.count for r in records)
    supported = years>=2 and days>=3 and calls>=20 and (names==ONLINE or lengths>=2)
    other = min(range(1,len(names)),key=lambda i:means[i])
    advantage = (1-means[0]/means[other])*100 if means[other]>0 else float('-inf')
    return (calls,days,years,lengths,means,names[other],advantage,supported)


def write(label,records,names):
    data = summarize(records,names)
    if not data:
        print(label,'none')
        return
    n,d,y,k,means,rival,gain,support = data
    text = ' '.join(f'{v:.9f}' for v in means[:len(names)])
    if names == ORDER:
        text += f' RMS-E-R {sqrt(means[-2]):.9f} ties {means[-1]:.6f}'
    print(label,n,d,y,k,text,'best',rival,'gain%',f'{gain:+.4f}',
          ('pass' if gain>=1 else 'fail') if support else 'low support')


def range_drop(tag,sets,names):
    rows = [summarize(block,names) for block in sets]
    valid = [r[6] for r in rows if r and r[7]]
    if valid:
        print(tag,'supported/total, gain%',len(valid),len(rows),
              f'{min(valid):+.4f}',f'{max(valid):+.4f}')
    else:
        print(tag,'supported/total',0,len(rows))


def score(calls):
    keep = complete(calls)
    stats = splitting(keep)
    years = sorted({c.day[:4] for c in calls})
    print('A usable all lengths 3 to 9',len(keep),'of',len(calls))
    print('A methods',*ORDER)
    print('B methods',*ONLINE)
    print('row columns: calls date-units years length-strata losses')
    def panels(omit=None):
        history = {y:fit(stats,y,omit) for y in years if y!=omit}
        return hidden(stats,history,omit),online(calls,history,omit)
    (a,skip),(b,counts) = panels()
    print('A skipped calls by m',dict(sorted(skip.items())))
    print('B flow',dict(counts))
    write('A',a,ORDER)
    write('B',b,ONLINE)
    for year in years:
        write('A-year-'+year,[r for r in a if r.day[:4]==year],ORDER)
        write('B-year-'+year,[r for r in b if r.day[:4]==year],ONLINE)
    print('A cells with eligible calls: year, gaps, count, date units, losses')
    for year in years:
        for m in range(5,10):
            units = [r for r in a if r.day[:4]==year and r.m==m]
            possible = [n for (d,k),(n,mu,t) in stats.items() if k==m and d[:4]==year]
            if not possible:
                continue
            text = 'abstain'
            if units:
                assert sum(r.count for r in units)==sum(possible)
                vals = summarize(units,ORDER)[4]
                text = ' '.join(f'{v:.9f}' for v in vals[:len(ORDER)])
            print('cell',year,m,sum(possible),len(possible),text)
    for m in range(5,10):
        write(f'A-m{m}',[r for r in a if r.m==m],ORDER)
    for threshold in (6,7):
        write(f'A-min{threshold}',[r for r in a if r.m>=threshold],ORDER)
    days = sorted({r.day for r in a})
    range_drop('A leave-date',([r for r in a if r.day!=d] for d in days),ORDER)
    drop_a,drop_b = [],[]
    for year in years:
        (aa,_),(bb,_) = panels(year)
        drop_a.append(aa)
        drop_b.append(bb)
    range_drop('A leave-year',drop_a,ORDER)
    range_drop('B leave-year',drop_b,ONLINE)
    revised = splitting(far(keep))
    sensitive,_ = hidden(revised,{y:fit(revised,y,None) for y in years},None)
    write('A-cross-year-guard',sensitive,ORDER)


def main():
    synth()
    paths = dict(zip(DIGESTS,map(Path,sys.argv[1:]),strict=True))
    for k,path in paths.items():
        if sha256(path.read_bytes()).hexdigest()!=DIGESTS[k]:
            raise SystemExit('wrong digest for '+k)
    copies = {int(r['click_twice']) if r['click_twice'] else max(int(r['line']),int(r['other_line']))
              for i,r in csv_rows(paths['pairs']) if r['table']=='DominicaCodas'}
    for key in ('S02','S782M','S01'):
        score(load(key,paths[key],copies))


if __name__ == '__main__':
    main()
