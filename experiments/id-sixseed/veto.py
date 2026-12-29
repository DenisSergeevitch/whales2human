"""Apply the top forecast band only after both disjoint histories are chosen."""
from collections import defaultdict
from contextlib import redirect_stdout
from io import StringIO
from decimal import Decimal
from itertools import combinations
from pathlib import Path
from runpy import run_path

parent = run_path(str(Path(__file__).resolve().parents[1]/'six-in-mixtures/recheck.py'))


def select(rows):
    p = {int(r['j']):Decimal(r['P']) for r in rows}
    pairs = ((a,b) for a,b in combinations(sorted(p),2) if b-a>=6)
    pick = max(pairs,key=lambda ab:p[ab[0]]+p[ab[1]])
    keep = [j for j in pick if p[j]>=Decimal('.8')]
    intact = {int(r['j']) for r in rows if int(r['intact'])}
    return bool(intact.intersection(pick)),len(keep),len(intact.intersection(keep))


if __name__ == '__main__':
    with redirect_stdout(StringIO()):
        parent['verify']()
    held,outcomes,forecasts = map(parent['table'],('held.csv','outcomes.csv','forecasts.csv'))
    by_pair = defaultdict(list)
    assert len({h['week'] for h in held})==18
    for i,(h,f) in enumerate(zip(held,forecasts,strict=True),1):
        assert h['recording']==f['recording']
        by_pair[h['pair']].append(select([r for r in outcomes if int(r['clip'])==i]))
    assert len(by_pair)==9 and all(len(p)==2 for p in by_pair.values())
    clips = [c for pair in by_pair.values() for c in pair]
    print('histories total kept intact_among_kept',2*len(clips),sum(c[1] for c in clips),sum(c[2] for c in clips))
    print('clips total covered intact_among_covered',len(clips),sum(c[1]>0 for c in clips),sum(c[2]>0 for c in clips))
    status = [(all(c[0] for c in p),all(c[1] for c in p),all(c[2] for c in p)) for p in by_pair.values()]
    print('mixtures total original issued successes misses withheld',len(status),sum(a for a,b,c in status),
          sum(b for a,b,c in status),sum(c for a,b,c in status),sum(b and not c for a,b,c in status),
          sum(not b for a,b,c in status))
    print('original successes lost, original misses withheld',sum(a and not c for a,b,c in status),
          sum(not a and not b for a,b,c in status))
