import argparse
import importlib.util
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
from math import comb
from pathlib import Path
from statistics import mean

def controls(flags):
    n=len(flags)
    indices=[i for i,f in enumerate(flags) if f]
    if not indices:
        raise ValueError('control on abstention')
    given=int(indices[0] >= n-3)
    flipped=int(indices[-1] < 3)
    # Rotations are equivalent to moving the circular three-slot end window.
    cyc=Fraction(sum(sum(flags[(end-k)%n] for k in range(min(n,3)))==len(indices)
                     for end in range(n)), n)
    rnd=Fraction(comb(min(3,n),len(indices)),comb(n,len(indices)))
    return given,cyc,flipped,rnd

def self_test():
    for n in range(1,9):
        for bits in product((False,True),repeat=n):
            if not any(bits):
                continue
            observed,rot,reversed_,shuffle=controls(bits)
            oracle=lambda x: int(len(x)-1-x.index(True)<=2)
            assert observed==oracle(bits) and reversed_==oracle(bits[::-1])
            assert rot==Fraction(sum(oracle(bits[j:]+bits[:j]) for j in range(n)),n)
            assert 0<=shuffle<=1

def fmt(k,rows):
    n=len(rows)
    observed=sum(r[0] for r in rows)
    rotational=sum(r[1] for r in rows)
    flipped=sum(r[2] for r in rows)
    shuffled=sum(r[3] for r in rows)
    only=sum(r[0]>r[2] for r in rows)
    other=sum(r[0]<r[2] for r in rows)
    return (f'{k}: n={n:d}; observed={observed:d}; rotation={float(rotational):.5f}; '
            f'reversed={flipped:d}; shuffle={float(shuffled):.5f}; observed-only={only}; reversed-only={other}')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--repo',type=Path,required=True)
    p.add_argument('source', choices=['dominica','pacific','galapagos'])
    p.add_argument('input',type=Path)
    a=p.parse_args()
    spec=importlib.util.spec_from_file_location('upstream',a.repo/'experiments'/'closing.py')
    upstream=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(upstream)
    self_test()
    dates=defaultdict(list)
    counts=Counter()
    for day,gaps,_ in upstream.calls(a.source,a.input):
        counts['eligible']+=1
        if gaps[7]>=.100:
            counts['trigger_at_nine']+=1
            continue
        flags=tuple(g>=.100 for g in gaps[8:])
        if not any(flags):
            counts['no_later_trigger']+=1
            continue
        values=controls(flags)
        if values[3] in (0,1):
            counts['forced_failure' if not values[3] else 'forced_success']+=1
            continue
        counts['scored']+=1
        dates[day].append(values)
    print(a.source,dict(counts))
    for day,r in sorted(dates.items()):
        print(fmt(day,r))
    print(fmt('pooled',[r for group in dates.values() for r in group]))
    if dates:
        rates=[float(mean(mean(r[j] for r in group) for group in dates.values())) for j in range(4)]
        print('equal-date rates: observed %.2f%%; rotation %.2f%%; reversed %.2f%%; shuffle %.2f%%' % tuple(100*x for x in rates))
    if len(dates)>1:
        largest=max(sorted(dates),key=lambda d:len(dates[d]))
        print(fmt('without '+largest,[r for d,group in dates.items() if d!=largest for r in group]))
