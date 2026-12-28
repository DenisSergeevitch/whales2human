"""Exact uniform partner expectation on the observed focal call sets."""
import csv
from fractions import Fraction
from pathlib import Path
import runpy
import sys


def run(helper):
    m = runpy.run_path(str(helper))
    nodes, edges = m['graph']()
    picks = m['choices'](edges)
    multi = [i for i in edges if len(edges[i]) >= 2]
    nights = sorted({nodes[i].night for i in multi})
    for ref,skip in [('full',False),('omit',True)]:
        similar = {i:{j for j in edges[i] if m['anchor'].label(nodes[i],nodes[j],skip=skip)=='+'}
                   for i in multi}
        for rule in ('timing','high','reciprocal'):
            issued = {i:picks[i][rule] for i in multi if picks[i][rule] is not None}
            for day in ['all',*nights,*['without-'+d for d in nights]]:
                def belongs(i):
                    return day in ('all',nodes[i].night) or (
                        day.startswith('without-') and day[8:]!=nodes[i].night)
                calls = [(i,j) for i,j in issued.items() if belongs(i)]
                probs = [Fraction(len(similar[i]),len(edges[i])) for i,j in calls]
                expected = sum(probs,Fraction())
                obs = sum(j in similar[i] for i,j in calls)
                yield dict(reference=ref,rule=rule,night=day,eligible=sum(map(belongs,multi)),
                           issued=len(calls),nights=len({nodes[i].night for i,j in calls}),
                           edges=len({tuple(sorted(p)) for p in calls}),
                           variable=sum(0<p<1 for p in probs),similar=obs,
                           expected_num=expected.numerator,expected_den=expected.denominator,
                           expected=f'{float(expected):.6f}',excess=f'{float(obs-expected):.6f}')


if __name__ == '__main__':
    data = list(run(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('id_splitchoice.py')))
    with Path(__file__).with_name('id-splitnull.csv').open('w',newline='') as f:
        out = csv.DictWriter(f, fieldnames=data[0],lineterminator='\n')
        out.writeheader()
        out.writerows(data)
