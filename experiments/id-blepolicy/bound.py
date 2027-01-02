"""Hindsight recovery limits, retaining missing proposals as failures."""
from collections import Counter
import csv
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
PIN = '1fc4602af88a7693f57e28d38e09bcf80319723c4998c4085f1ef04d576630c1'


def panel():
    raw = (HERE.parent/'ble-joint-assignment/assignments.csv').read_bytes()
    assert sha256(raw).hexdigest()==PIN
    rows = list(csv.DictReader(raw.decode().splitlines()))
    assert len({r['utc'] for r in rows})==len(rows)==228
    for r in rows:
        if r['panel']=='unlabelled':
            continue
        def offered(method):
            keys = all(r[method+'_'+tilt] for tilt in ('old','new'))
            assert keys == bool(int(r[method+'_real']))
            return keys
        def same(method):
            return all(r['first_'+k]==r[method+'_'+k] for k in ('old','new'))
        first, l280 = int(r['first']), int(r['L280'])
        assert first <= offered('first') and l280 <= offered('L280')
        if offered('first') and offered('L280'):
            cell = 4*same('ranked') + 2*same('L280') + offered('L89')
        else:
            cell = -1
        yield r['utc'][:10],cell,first,l280


def main():
    data = list(panel())
    dates = Counter(day for day,*_ in data)
    assert len(data)==143 and sum(max(a,b) for _,_,a,b in data)==62
    print('dates',len(dates))
    by_cell = {}
    winners = []
    for metric in ('pooled','equal_date'):
        weighted = [(k,a,b,Fraction(1) if metric=='pooled' else Fraction(1,len(dates)*dates[d]))
                    for d,k,a,b in data]
        def score(policy):
            return sum(w*(max(a,b) if k<0 else a if policy & (1<<k) else b)
                       for k,a,b,w in weighted)
        scores = [score(policy) for policy in range(256)]
        best = max(scores)
        winners.append({i for i,v in enumerate(scores) if v==best})
        union = sum(w*max(a,b) for k,a,b,w in weighted)
        direct = 0
        for cell in range(-1,8):
            part = [(a,b,w) for k,a,b,w in weighted if k==cell]
            first = sum(w*a for a,b,w in part)
            l280 = sum(w*b for a,b,w in part)
            either = sum(w*max(a,b) for a,b,w in part)
            optimum = either if cell<0 else max(first,l280)
            direct += optimum
            row = by_cell.setdefault(cell,['fixed' if cell<0 else f'{cell:03b}',len(part)])
            row.extend([first,l280,either,optimum] if metric=='pooled' else
                       [f'{float(v):.9f}' for v in (first,l280,either,optimum)])
        assert direct==best
        print(metric,'fallback best union, gain, optimal policies',
              scores[0],best,union,float(best-scores[0]),len(winners[-1]))
        print('rates',*[float(v)/(143 if metric=='pooled' else 1) for v in (scores[0],best,union)])
    print('common optima',len(set.intersection(*winners)))
    with (HERE/'bound.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow(['cell','minutes']+[m+'_'+s for m in ('pooled','equal_date')
                                         for s in ('first','L280','union','best')])
        out.writerows(by_cell.values())


if __name__ == '__main__':
    main()
