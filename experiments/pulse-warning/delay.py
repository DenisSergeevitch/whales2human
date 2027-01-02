"""Post-score delay limits with exact equal-date comparisons. Standard library only."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from pathlib import Path
from statistics import mean
from typing import NamedTuple
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from fixed import HERE, read, locked

BASE = ('median','last','previous')


class Record(NamedTuple):
    day: str
    start: int
    true: int
    prediction: int
    controls: tuple

    def last_delay(self):
        if abs(self.prediction-self.true)>64 or not self.true or not self.prediction:
            return -1
        return min(self.prediction,self.true)-self.start-800

    def timely(self,d):
        issue = self.start+d
        return (self.prediction>=issue+800 and self.true>=issue+800
                and abs(self.prediction-self.true)<=64)


def collect():
    locked()
    original = [x for x in read(HERE/'warnings.csv') if x['mode']=='positions']
    result = defaultdict(list)
    examples = {}
    quick = Counter()
    for x,y in zip(original,read(HERE/'outcomes.csv'),strict=True):
        if any(x[k]!=y[k] for k in ('day','target','anchor')):
            raise ValueError('Check outcome keys')
        if x['state']=='unlinked':
            continue
        t,v,p = int(x['anchor']),int(y['top'] or 0),int(x['forecast'] or 0)
        s = max(t,int(x['fifth'] or 0))
        if p and s+160!=int(x['issue']):
            raise ValueError('Issue timing')
        controls = tuple(int(abs(v-int(x[k]))<=64 and min(v,int(x[k]))>=t+960) for k in BASE)
        row = Record(x['day'],s,v,p,controls)
        result[row.day].append(row)
        if p and v:
            if v<s+960:
                reason = 'lead'
            elif abs(p-v)>64:
                reason = 'error'
            else:
                quick[row.day]+=int(s+160<=t+4000)
                continue
            item = (row.day,x['target'],t,x['station'],s+160,p,v)
            examples[reason]=min(item,examples.get(reason,item))
    return dict(sorted(result.items())),quick,examples


def verify(rows):
    edges = Counter(r.last_delay() for r in rows)
    total = sum(n for d,n in edges.items() if d>=160)
    for d in range(160,max(160,max(edges))+2):
        direct = sum(r.timely(d) for r in rows)
        if total!=direct:
            raise ValueError(('Direct count at',d,total,direct))
        total-=edges[d]


def curve(series):
    rates = [mean(F(sum(r.controls[k] for r in rows),len(rows)) for rows in series.values())
             for k in range(len(BASE))]
    weights = Counter()
    for rows in series.values():
        for row in rows:
            d = row.last_delay()
            if d>=160:
                weights[d]+=F(1,len(series)*len(rows))
    value = sum(weights.values(),F(0))
    changes = [(160,value)]
    for d in sorted(weights):
        value-=weights[d]
        changes.append((d+1,value))
    return BASE[rates.index(max(rates))],max(rates),changes


def report(series):
    best,baseline,changes = curve(series)
    print('dates',*series,'comparison',best,baseline)
    for label,criterion in [('five points',lambda v:v>=F(1,20)),('positive',lambda v:v>0)]:
        crossing = next(j for j,(_,v) in enumerate(changes) if not criterion(v-baseline))
        if not crossing:
            print(label,'already below at 10 ms')
            continue
        first,after = changes[crossing]
        before = changes[crossing-1][1]
        print(label,'last and next (ms), gains (fractions of attempts)',
              f'{(first-1)/16:.4f}',f'{first/16:.4f}',before-baseline,after-baseline)


if __name__=='__main__':
    rows,quick,examples = collect()
    print('date, linked, hits at 10 / 50 / 100 ms, hits issued by t+250 at 10 ms')
    for day,group in rows.items():
        verify(group)
        print(day,len(group),*(sum(r.timely(s) for r in group) for s in (160,800,1600)),quick[day])
    report(rows)
    for d in rows:
        report({k:z for k,z in rows.items() if k!=d})
    print('reason, day, target, fourth, witness, issue, proposed, Top')
    for k in sorted(examples):
        print(k,*examples[k])
