"""Compare the candidate filter and price bound to exhaustive small examples."""
from itertools import combinations, permutations, product
from pathlib import Path
from random import Random
import sys
import runpy

here = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent
api = runpy.run_path(str(here/'joint.py'))
price_bound = runpy.run_path(str(Path(__file__).with_name('prices.py')))['bound']


def examples(a,b,rate,err):
    n,m = len(a),len(b)
    for k in range(min(n,m)+1):
        for rows in combinations(range(n),k):
            for cols in permutations(range(m),k):
                for colors in product((0,1),repeat=k):
                    cells = tuple(zip(rows,cols))
                    for p,q in combinations(range(k),2):
                        if colors[p] == colors[q]:
                            x, y = a[rows[p]]-a[rows[q]], b[cols[p]]-b[cols[q]]
                            if 2000*abs(x-y) > rate*abs(x+y)+8000*err:
                                break
                    else:
                        ordered = all(cols[p]<cols[q] for p,q in combinations(range(k),2)
                                      if colors[p] == colors[q])
                        yield cells,ordered,len(set(colors)) <= 1


g = Random(192)
count = 0
for _ in range(300):
    a,b = [sorted(g.choices(range(15),k=g.randint(1,4))) for _ in range(2)]
    rate,err = g.choice((0,6,500,1800)),g.randrange(3)
    paths = list(examples(a,b,rate,err))
    one = max(len(c) for c,_,single in paths if single)
    two = max(len(c) for c,_,_ in paths)
    assert two == max(len(c) for c,ordered,_ in paths if ordered)
    depth = api['depth'](a,b,rate,err)
    pool = [z for z,d in depth.items() if d >= max(1,two-one)]
    assert any(len(c)==two and ordered and set(c)<=set(pool) for c,ordered,_ in paths)
    split = g.sample(pool,min(len(pool),2))
    for bits in product((0,1),repeat=len(split)):
        fixed = dict(zip(split,bits))
        scale = g.randint(1,10)
        u,v = [[g.randrange(scale+1) for _ in times] for times in (a,b)]
        corrections = [[i,j,g.randint(-10,10)] for i,j in split+[g.choice(pool)]]
        _,_,_,cap = price_bound(a,b,rate,err,pool,fixed,[scale,u,v,corrections])
        for cells,_,_ in paths:
            if set(cells)<=set(pool) and all((z in cells)==f for z,f in fixed.items()):
                assert len(cells)<=cap
        count += 1
print('300 exhaustive synthetic lists,', count, 'branch bounds checked')
