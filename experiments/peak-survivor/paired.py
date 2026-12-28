"""Common-support visibility comparisons with an independent match count."""
from bisect import bisect_left, bisect_right
from collections import defaultdict
from pathlib import Path
from statistics import mean
import csv
import runpy

HERE = Path(__file__).resolve().parent
history = runpy.run_path(str(HERE/'history.py'))
main = history['main']


def check(r,sign):
    lines = {k:(local[0],sorted(lists[r['receiver']][0]),main['p']['parse'](delay[r['receiver']]))
             for k,local,lists,delay in r['trains'] if k in r['event'][:2]}
    counts = []
    for line,i in zip(r['event'][:2],r['event'][2:]):
        x,y,tau = lines[line]
        low,high = sorted([x[i-1]+sign*j for j in (500000,1500000)])
        valid = [v for v in x if low<=v<=high and 15000<=v+tau<=5985000]
        if len(valid)<3:
            return None
        hits = 0
        for v in valid:
            j = bisect_left(y,v+tau-15000)
            if bisect_right(y,v+tau+15000)==j+1:
                u = y[j]-tau
                hits += int(bisect_right(x,u+15000)-bisect_left(x,u-15000)==1)
        counts.append((hits,len(valid)))
    (a,b),(c,d) = counts
    return None if a*d==b*c else a*d>c*b


def run(rows):
    for arm in 'CW':
        pool = [r for r in rows if r['arm']==arm]
        nights = sorted({r['night'] for r in pool})
        for d in [None]+nights:
            earlier = [r for r in pool if r['night']!=d and r['past'] is not None]
            both = [r for r in earlier if r['future'] is not None]
            split = [r for r in both if r['past']!=r['future']]
            groups = defaultdict(lambda:defaultdict(list))
            for r in earlier:
                key = r['night'],r['event'][:2],r['receiver']
                groups[key][r['past']].append(r['past']==r['hit'])
            by_date = defaultdict(list)
            for (day,_,_),sides in groups.items():
                if len(sides)==2:
                    by_date[day].append(mean(map(mean,sides.values())))
            score = mean(map(mean,by_date.values())) if by_date else None
            yield [arm,d or 'none',len(both),len(split),sum(r['past']==r['hit'] for r in split),
                   *(x for m in ['past','future','remote'] for x in main['scores'](both,m)[2:3]+main['scores'](both,m)[5:]),
                   sum(map(len,by_date.values())),len(by_date),'' if score is None else f'{score:.7f}']


if __name__ == '__main__':
    rows = [r for r in main['records'](True) if r['n']==1]
    for r in rows:
        for name,sign in [('past',-1),('future',1)]:
            r[name] = check(r,sign)
            assert r[name]==history['choose'](r,sign)
    with (HERE/'paired.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow('arm omitted both disagree past_wins past_correct past_mean future_correct future_mean remote_correct remote_mean changing_groups nights balanced'.split())
        out.writerows(run(rows))
