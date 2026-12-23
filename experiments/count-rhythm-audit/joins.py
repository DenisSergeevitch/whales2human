"""T-1650 with dates further apart joined into one encounter, inside clans and inside clan and place.

  python -s -E experiments/count-rhythm-audit/joins.py pacific_coda_data.csv
"""
from common import *
from common import O

for gap in (2, 3, 5, 7, 14, 30):
    O.encounters(R, gap)
    E, x, y, loc = base(R)
    clan = [e[0] for e in E]
    print(f'dates up to {gap} days apart joined')
    show('  inside clan', x, y, clan, n=100000)
    for m in (3, 2):
        show(f'  inside clan and place, groups of {m} or more', x, y, list(zip(clan, loc)), m=m, n=100000)
