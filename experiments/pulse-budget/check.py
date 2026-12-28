"""Offline prefix comparison on the S09 rows of T-2110. Python 3.10+."""
from collections import defaultdict
from decimal import Decimal as D, getcontext
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from statistics import mean, median
import csv
import gzip
import sys

getcontext().prec = 80
sizes = (1, 2, 3, 5, 10)
features = ('ipi_bull','pk16','ipi_2_9')
pins = {
    '2023a':'31a40d56b32a11ebc5ddd476d45c10b73e4ae3c680e6e603ec7c4f770f1a5189',
    '2023b':'4bb052023f6b64ec977fb8b0777435b62c541fde84ab25afa52dbb1a3b8d1d93',
    '2023c':'9a1e52806febf5c70108b9288beb9cb9df9509664abb495e1dc3bff181ec2800',
    '2024':'42aa383c59bb7dc1d8413824da18145d08c9ee5bf7e52dc33800495c1268ed93',
}
tracks = defaultdict(lambda: defaultdict(list))
for part, pin in pins.items():
    path = Path(sys.argv[1])/('sw_clicks_'+part+'.csv.gz')
    if sha256(path.read_bytes()).hexdigest() != pin:
        raise ValueError('wrong file '+path.name)
    with gzip.open(path,'rt',newline='') as f:
        for row in csv.DictReader(f):
            click = {k:D(row[k]) for k in ('t','tau_1','tau_2','tau_3',*features)}
            assert all(v.is_finite() for v in click.values())
            click['c'] = int(row['c'])
            tracks[row['date']][int(row['whale'])].append(click)


def profile(seq):
    return [median(c[k] for c in seq) for k in features]


def enroll(left, right, cuts):
    stage = 0
    for t in cuts:
        x,y = [[c for c in train if t-20 < c['t'] <= t][-10:] for train in (left,right)]
        if min(len(x),len(y)) < 10:
            continue
        stage = max(stage,1)
        if any(t-r[-1]['t']>10 for r in (x,y)):
            continue
        stage = max(stage,2)
        sep = sum((x[-1][k]-y[-1][k])**2 for k in ('tau_1','tau_2','tau_3'))
        if sep < D('0.080')**2:
            continue
        stage = max(stage,3)
        a,b = profile(x),profile(y)
        if abs(a[0]-b[0]) >= D('0.10'):
            return 4,(t,a,b)
    return stage,None


def grade(query,own,other):
    return tuple(F(1+(abs(q-a)<abs(q-b))-(abs(q-a)>abs(q-b)),2) for q,a,b in zip(query,own,other))


# Each query may supply several budgets. Give dates equal weight, not numbers of pairs.
def summary(records,k):
    by_day = defaultdict(list)
    wait = []
    for date, pair, track, elapsed, grades in records:
        if k in grades:
            by_day[date].append(grades[k])
            wait.append(elapsed[k])
    rates = {date:tuple(map(mean,zip(*items))) for date,items in by_day.items()}
    if not rates:
        print(k,'no queries')
        return {}
    values = tuple(map(mean,zip(*rates.values())))
    ties = [sum(x[j]==F(1,2) for xs in by_day.values() for x in xs) for j in range(3)]
    print(k,len(wait),len(by_day),len({r[1] for r in records if k in r[4]}),*(round(float(v),6) for v in values),ties,median(wait))
    return rates


print('T-2686 bounds under nested eligibility, from published counts')
print('correct at five among ten-eligible',1760-(2674-2051), 'to',1760)
print('ten minus five pp',round((1501-1760)*100/2051,3),
      round((1501-1760+623)*100/2051,3))
print('date rows tracks pairs enrolled queries_with_ten')
records = []
possible = 0
reached = [0]*5
for date,group in sorted(tracks.items()):
    for tr in group.values():
        tr.sort(key=lambda c:(c['t'],c['c']))
    begin = min(tr[0]['t'] for tr in group.values())
    end = max(tr[-1]['t'] for tr in group.values())
    cuts = [begin+20*i for i in range(1,1+int((end-begin)//20))]
    pairs = list(combinations(sorted(group),2))
    possible += len(pairs)
    matched = complete = 0
    for left,right in pairs:
        stage, result = enroll(group[left],group[right],cuts)
        for j in range(stage+1):
            reached[j] += 1
        if result is None:
            continue
        matched += 1
        t,a,b = result
        for track,own,other in ((left,a,b),(right,b,a)):
            trial = [c for c in group[track] if t < c['t'] <= t+20]
            grades = {k:grade(profile(trial[:k]),own,other) for k in sizes if len(trial)>=k}
            elapsed = {k:trial[k-1]['t']-t for k in grades}
            records.append((date,(date,left,right),track,elapsed,grades))
            complete += int(10 in grades)
    print(date,sum(map(len,group.values())),len(group),len(pairs),matched,complete)
print('no supplied rows on planned dates',sorted({'2023-12-07','2023-12-22','2023-12-28'} - tracks.keys()))
print('pair counts through all, history, recency, geometry, interval gates',reached)
print('possible',possible,'enrolled',len(records)//2,'possible queries after enrollment',len(records))
fixed = [r for r in records if 10 in r[4]]
sides = defaultdict(int)
for r in fixed:
    sides[r[1]] += 1
both = [r for r in fixed if sides[r[1]]==2]
for label, subset in [('available',records),('same queries',fixed),('both sides',both)]:
    print(label,'pairs',len({r[1] for r in subset}),'queried tracks',len({(r[0],r[2]) for r in subset}))
    print('n queries dates pairs bull level wide ties[bull,level,wide] median_wait_s')
    scored = {k:summary(subset,k) for k in sizes}
    if label=='available' or not scored[10]:
        continue
    diff = {day:v[0]-scored[1][day][0] for day,v in scored[10].items()}
    print('date one ten gain')
    for day in sorted(diff):
        print(day,scored[1][day][0],scored[10][day][0],diff[day])
    if len(diff)<2:
        print('too few dates')
        continue
    omit = [mean(v for day,v in diff.items() if day!=d) for d in diff]
    ten,level,_ = map(mean,zip(*scored[10].values()))
    print('gain and omission range pp',*(round(100*float(v),4) for v in (mean(diff.values()),min(omit),max(omit))))
    print('pass',len(diff)>=5 and mean(diff.values())>=F(1,20) and ten>max(level,F(1,2)) and min(omit)>0)

# Post hoc contrast: what if the busiest dates count in proportion to query count?
print('post hoc pooled primary credits')
for k in sizes:
    print(k, sum(r[4][k][0] for r in fixed), '/', len(fixed))
print('total supplied rows',sum(len(t) for group in tracks.values() for t in group.values()))
print('total supplied tracks',sum(map(len,tracks.values())))
