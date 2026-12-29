"""Recount held two-history choices using only frozen CSVs."""
from csv import DictReader
from decimal import Decimal
from hashlib import sha256
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]/'six-in-mixtures'


def read(name):
    with (HERE/name).open(newline='') as f:
        return list(DictReader(f))


def clips():
    held,forecasts,outcomes = map(read,('held.csv','forecasts.csv','outcomes.csv'))
    assert len(held)==len(forecasts)==18 and len(outcomes)==1073
    assert len({r['week'] for r in held})==18
    results = []
    for i,(h,f) in enumerate(zip(held,forecasts),1):
        assert h['recording']==f['recording']
        rows = [r for r in outcomes if int(r['clip'])==i]
        assert len(rows)==int(f['histories'])==int(h['histories'])
        text = ''.join(f"{r['j']},{f['C']},{r['P']},{int(r['D']):.10f},{f['flat']}\n" for r in rows)
        assert sha256(text.encode()).hexdigest()==f['predictions_sha256']
        assert sorted({int(r['j']) for r in rows})==[int(r['j']) for r in rows]
        results.append((h['pair'],rows))
    assert len({p for p,_ in results})==9
    return results


def choices(rows):
    scores = {int(r['j']):(Decimal(r['P']),int(r['D'])) for r in rows}
    pairs = list(combinations(scores,2))
    legal = [(i,j) for i,j in pairs if j-i>=6]
    selected = {}
    for method,k in [('P',0),('D',1),('earliest',None),('unrestricted',0)]:
        def score(i):
            return scores[i][k] if k is not None else 0
        pool = pairs if method=='unrestricted' else legal
        pick = min(pool,key=lambda p:(-sum(map(score,p)),p),default=())
        selected[method] = sorted(pick,key=lambda i:(-score(i),i))
    alive = {int(r['j']) for r in rows if int(r['intact'])}
    selected['ceiling'] = sorted(max(legal,key=lambda p:len(alive.intersection(p)),default=()),
                                 key=lambda i:i not in alive)
    for name,pick in selected.items():
        first,second = [j in alive for j in pick] if pick else (False,False)
        yield name,(not pick,first,not first and second,first and second,first or second)


def run():
    data = clips()
    print('verified clips histories',len(data),sum(len(rows) for _,rows in data))
    results = [dict(choices(rows)) for _,rows in data]
    print('method infeasible first rescue both any | mixture_first rescue both any')
    wins = {}
    for method in results[0]:
        rows = [r[method] for r in results]
        pairs = []
        for i in range(0,len(rows),2):
            assert data[i][0]==data[i+1][0]
            a,b = rows[i:i+2]
            first,both,any_hit = (a[k] and b[k] for k in (1,3,4))
            pairs.append((first,any_hit and not first,both,any_hit))
        wins[method] = [p[-1] for p in pairs]
        print(method,*map(sum,zip(*rows)),'|',*map(sum,zip(*pairs)))
    for other in ('D','earliest','unrestricted'):
        diff = [int(x)-int(y) for x,y in zip(wins['P'],wins[other])]
        omit = [sum(diff)-d for d in diff]
        print('P versus',other,'wins losses omission range',diff.count(1),diff.count(-1),min(omit),max(omit))


if __name__ == '__main__':
    run()
