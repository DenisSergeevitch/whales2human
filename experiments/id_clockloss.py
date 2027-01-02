"""Full, all-lag #3534 replay. Keep the two pinned inputs outside Git."""
import csv
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import runpy
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import numpy as np

HERE = Path(__file__).resolve().parent


def load(root):
    # Recreate the upstream relative layout for its two input checks.
    search = (root/'search.py').read_bytes()
    if sha256(search).hexdigest() != 'e1984301d4f62f2348460bf181c24c71ddf3673b3a75603de3cab31bac05dbd2':
        raise ValueError('Expected #3534 search.py at 428d7b2b1f')
    with TemporaryDirectory() as tmp:
        path = Path(tmp)/'interleaved-clock'/'search.py'
        path.parent.mkdir()
        path.write_bytes(search)
        parent = HERE/'broken_clocks.py'
        (Path(tmp)/parent.name).write_bytes(parent.read_bytes())
        api = SimpleNamespace(**runpy.run_path(str(path)))
        old, stamps = api.inputs(root/'clall.txt')
    return old, api, stamps


def pairs(old, stamps):
    for i, (d,e) in enumerate(combinations(old.DAYS,2)):
        x, y = [stamps[min(k for k in stamps if k[:8] == day)] for day in (d,e)]
        yield i, x, y


def cases(x, y, starts, added):
    yield 'blank', y
    yield 'original', np.union1d(y,added)
    for n in (2,4):
        keep = np.ones(added.shape, dtype=bool)
        keep[:n,3] = False
        yield f'omit{n}', np.union1d(y,added[keep])
    source = x[np.array(starts)[:,None]+np.arange(8)]
    for rate in (-1,-.5,.5,1):
        changed = added + (rate/1000)*(source-source[:,:1])
        yield f'rate{rate:+.1f}', np.union1d(y,changed)


def evaluate(i, x, y):
    lag, _, _, starts, added = api.plant(old, x, y, 352600+i)
    result = []
    for name, mix in cases(x,y,starts,added):
        scores = api.score(old,x,mix)
        a,b = api.recover(scores,lag)
        if name == 'blank':
            a,b = [int(n >= 3) for n,_ in scores[-2:]]
        result.append((i,name,scores[3][0],scores[4][0],a,b))
    return result


if __name__ == '__main__':
    from concurrent.futures import ThreadPoolExecutor
    old, api, stamps = load(Path(sys.argv[1]))
    with ThreadPoolExecutor(max_workers=3) as pool:
        futures = [pool.submit(evaluate,*args) for args in pairs(old,stamps)]
        results = []
        for f in futures:
            results.extend(f.result())
            print('pairs scored',len(results)//8,flush=True)
    with (HERE/'id-clockloss.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow('pair condition base_minutes extended_minutes base_hit extended_hit'.split())
        out.writerows(results)
