"""Tabulate hits, wrong offsets and omissions by input date."""
import csv
from itertools import combinations
from pathlib import Path

here = Path(__file__).parent
pairs = list(combinations(range(8),2))


def read(label):
    with (here/f'id-clock{label}.csv').open() as f:
        return list(csv.DictReader(f))


def report(seed,method,rows):
    assert len(rows)==len({(r['pair'],r['condition']) for r in rows})==112
    for arm in ('original','joint','blank','two'):
        s = [r for r in rows if r['condition']==arm]
        assert len(s)==28
        hits = [pairs[int(r['pair'])] for r in s if int(r['hit'])]
        wrong = sum(int(r['wrong']) for r in s)
        disjoint = sum(a%2==0 and b==a+1 for a,b in hits)
        loo = [sum(i not in p for p in hits) for i in range(8)]
        print(seed,method,arm,len(hits),wrong,disjoint,min(loo),max(loo),*loo)


if __name__ == '__main__':
    flex = read('flex')
    for r in read('foil'):
        assert any(all(t[k]==r[k] for k in ('pair','condition','origins','minutes','hit')) for t in flex)
    print('seed method arm hit wrong disjoint min max leave-out-0-through-7')
    report(363900,'baseline',read('seed'))
    report(363900,'free',flex)
    cap = read('cap')
    for seed,method in dict.fromkeys((r['seed_base'],r['method']) for r in cap):
        report(seed,method,[r for r in cap if (r['seed_base'],r['method'])==(seed,method)])
