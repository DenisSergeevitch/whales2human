"""Refit the four history probabilities from counts.csv. Python standard library."""
from collections import defaultdict, namedtuple
from csv import DictReader
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from statistics import mean

Trial = namedtuple('Trial','tag late cell early tempo progress')


def read(path):
    groups = defaultdict(list)
    with path.open(newline='') as f:
        for row in DictReader(f):
            late,age,sparse,early,tempo,progress = [int(row[k]) for k in
                    ('after_cut','young','sparse','early','tempo','progress')]
            n = int(row['n'])
            if (n < 1 or row['sample'] not in ('train','test')
                    or not {late,age,sparse,early,tempo,progress} <= {0,1}
                    or late and (row['tag']!='106a' or row['sample']!='train')):
                raise ValueError(row)
            groups[row['sample']].extend(n*[Trial(row['tag'],late,(age,sparse),early,tempo,progress)])
    a, b = groups['train'], groups['test']
    if ((len(a),len(b),sum(r.late for r in a)) != (103,82,3)
            or set(r.tag for r in a) & set(r.tag for r in b)):
        raise ValueError('Recheck source and split')
    return a,b


def history(train):
    def chance(cell):
        values = [t.early for t in train if t.cell==cell]
        return F(1+sum(values),2+len(values))
    return {c:chance(c) for c in product((0,1),repeat=2)}


def evaluate(train, trials):
    days = defaultdict(list)
    wins = ties = 0
    for r in trials:
        p = history([x for x in train if x.tag!=r.tag])[r.cell]
        def loss(flag):
            q = max(0,min(1,p + (1 if flag else -1)*F(1,10)))
            return (q-r.early)**2
        a,b = loss(r.tempo),loss(r.progress)
        days[r.tag].append(((p-r.early)**2,a,b))
        wins += int(a<b)
        ties += int(a==b)
    dates = [list(map(mean,zip(*v))) for v in days.values()]
    errors = list(map(mean,zip(*dates)))
    print(len(trials), 'cases', len(dates), 'dates, H A B',
          *(f'{v:.7f}' for v in map(float,errors)), 'A wins',wins,'ties',ties)
    return [b-a for _,a,b in dates]


def main():
    a,test = read(Path(__file__).with_name('counts.csv'))
    different = [r for r in test if r.tempo!=r.progress]
    for label, train in [('original',a),('tag-off',[x for x in a if not x.late]),
                         ('omit date',[x for x in a if x.tag!='106a'])]:
        print(label,'history 00, 01, 10, 11',*history(train).values())
        evaluate(train,train)
        evaluate(train,test)
        effects = evaluate(train,different)
        swaps = [sum(s*d for s,d in zip(signs,effects)) for signs in product((1,-1),repeat=len(effects))]
        print('B-A',mean(effects),'whole-date swaps at least as large',
              sum(d>=sum(effects) for d in swaps),'of',len(swaps))


if __name__=='__main__':
    main()
