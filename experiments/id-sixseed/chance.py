"""Exact mixture count law conditional on the published intact flags."""
import csv
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, product
from math import prod
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
table = runpy.run_path(str(HERE.parent/'six-in-mixtures/recheck.py'))['table']


def clips():
    forecasts, held, outcomes = map(table, ('forecasts.csv','held.csv','outcomes.csv'))
    assert len(forecasts)==len(held)==18 and len(outcomes)==1073
    for i, (f,h) in enumerate(zip(forecasts,held),1):
        assert f['recording']==h['recording'] and int(h['pair'])==(i+1)//2
        rows = [r for r in outcomes if int(r['clip'])==i]
        assert len(rows)==int(f['histories'])
        p = {int(r['j']):Decimal(r['P']) for r in rows}
        assert sorted(p)==[int(r['j']) for r in rows]
        text = ''.join(f"{r['j']},{float(f['C']):.10f},{float(r['P']):.10f},"
                       f"{float(r['D']):.10f},{float(f['flat']):.10f}\n" for r in rows)
        assert sha256(text.encode()).hexdigest()==f['predictions_sha256']
        options = [(a,b) for a,b in combinations(sorted(p),2) if b-a>=6]
        if not options:
            yield False, Fraction(0)
            continue
        best = max(options,key=lambda pair: p[pair[0]]+p[pair[1]])
        intact = {int(r['j']) for r in rows if int(r['intact'])}
        lost = sum(a not in intact and b not in intact for a,b in options)
        yield bool(intact.intersection(best)), 1-Fraction(lost,len(options))


def main():
    success, rates = zip(*clips())
    observed = sum(a and b for a,b in zip(success[::2],success[1::2]))
    probs = [a*b for a,b in zip(rates[::2],rates[1::2])]
    law = [Fraction(1)]
    for p in probs:
        law = [a*(1-p)+b*p for a,b in zip(law+[0],[0]+law)]
    check = [Fraction(0)]*10
    for bits in product((0,1), repeat=9):
        check[sum(bits)] += prod(p if bit else 1-p for p,bit in zip(probs,bits))
    assert law==check and sum(law)==1 and sum(i*v for i,v in enumerate(law))==sum(probs)
    with (HERE/'chance.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow(['successes','probability_exact','probability','at_least'])
        for i,v in enumerate(law):
            out.writerow([i,str(v),f'{float(v):.12g}',f'{float(sum(law[i:])):.12g}'])
    print('P clips, mixtures, expected mixtures, inclusive tail',
          sum(success),observed,float(sum(probs)),float(sum(law[observed:])))


if __name__ == '__main__':
    main()
