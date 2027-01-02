"""Spacing ceiling and original-index agreement on each designated pair."""
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import accumulate, combinations, product
from pathlib import Path
import runpy
import sys

near = runpy.run_path(str(Path(__file__).with_name('near.py')))
indices = range(5)


def compatible(offsets):
    return max(offsets)-min(offsets) <= Decimal('.001')


def classify(x, y, k):
    full = [a-b for a,b in zip(x,y,strict=True)]
    assert len(full)==5
    choices = [list(combinations([i for i in indices if i!=lost],k)) for lost in indices]
    for i,j in product(indices,repeat=2):
        same = other = False
        for a,b in product(choices[i],choices[j]):
            if compatible([x[s]-y[t] for s,t in zip(a,b)]):
                if a==b:
                    same = True
                else:
                    other = True
        common = [v for u,v in enumerate(full) if u not in (i,j)]
        assert same == any(compatible(z) for z in combinations(common,k))
        if i!=j and k==4:
            assert not same
        yield 'equal' if i==j else 'different', int(same)+2*int(other)


def main(path):
    rows, refs = near['catalog'](path)
    stats = defaultdict(Counter)
    for pair in refs:
        a,b = (rows[p] for p in pair)
        day = near['panel'].parent.TAG_DATE[a.tag]
        x,y = [tuple(accumulate(r.gaps,initial=near['elapsed'](r))) for r in (a,b)]
        for k in (4,3):
            outcomes = list(classify(x,y,k))
            for group,n in [('equal',5),('different',20)]:
                c = Counter(v for label,v in outcomes if label==group)
                assert sum(c.values())==n
                c.update(pairs=1,always=int(not c[0]),any_unequal_only=int(c[2]>0))
                for scope in (day,'all'):
                    stats[scope,group,k].update(c)
    print('date losses k pairs trials pass same_only unequal_only both neither pairs_any_unequal_only pairs_always')
    for (day,group,k),c in sorted(stats.items()):
        n = sum(c[i] for i in range(4))
        print(day,group,k,c['pairs'],n,n-c[0],c[1],c[2],c[3],c[0],
              c['any_unequal_only'],c['always'])


if __name__ == '__main__':
    main(Path(sys.argv[1]))
