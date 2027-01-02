"""Small exact checks of union coverage, history updating and count bounds."""
import itertools
from pathlib import Path
import runpy

here = Path(__file__).resolve().parent
score = runpy.run_path(here/"score.py")
alt = runpy.run_path(here/"check.py")
cases = counts = 0
for ends in ([], [0], [1], [-30000], [-30001,0], [0,30000], [0,30001], [-30001,-1], [-40000,-2000,0]):
    for t in (0,1,2,30000,30001,45000,60000):
        for lo,hi in ((0,0),(0,1),(0,100),(20000,20030),(29999,30001)):
            expected = sorted({any(t-30000 <= v+x < t for v in ends) for x in range(lo,hi+1)})
            actual = score["possibilities"](ends,t,lo,hi)
            assert list(actual)==expected
            assert alt["possible"]([t-v for v in ends],lo,hi)==expected
            cases += 1
states = [(q,y) for q in [(False,),(True,),(False,True)] for y in (0,1)]
for n in range(5):
    for rows in itertools.combinations_with_replacement(states,n):
        for q,y in states:
            lo,hi = score["limits"](rows,q,y)
            outcomes = [v for k,v in rows]
            brute = [(float(alt["predict"](c,outcomes,m))-y)**2 for m in q
                     for c in itertools.product(*(k for k,v in rows))]
            assert (lo,hi)==(min(brute),max(brute))
            counts+=1
print(cases,"delay intervals and",counts,"history cases agree with enumeration")
