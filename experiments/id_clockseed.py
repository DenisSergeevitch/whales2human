"""Replay the unmodified #3534 extended score on the four clockflex conditions."""
from concurrent.futures import ThreadPoolExecutor
import csv
from hashlib import sha256
from pathlib import Path
import runpy
import sys
import numpy as np


def baseline(i, x, y):
    draw = api.plant(old, x, y, 363900+i, minimum=3)
    cases = {'blank': y, 'original': None, 'joint': None, 'two': None}
    if draw is not None:
        lag, _, original, starts, added = draw
        source = x[np.array(starts)[:,None] + np.arange(8)]
        drifted = added + .0005*(source-source[:,:1])
        keep = np.ones_like(added,dtype=bool)
        keep[:2,3] = False
        cases.update(original=original, joint=np.union1d(y, drifted[keep]),
                     two=np.union1d(y, added[:2]))
    else:
        print('plant failed', i, flush=True)
    rows = []
    for name, mix in cases.items():
        if mix is None:
            rows.append((i,name,'',0,0))
            continue
        result = api.score(old,x,mix)
        n, edge = result[-1]
        if name in ('blank','two'):
            hit, wrong = int(n>=3), 0
        else:
            hit = api.recover(result,lag)[-1]
            wrong = int(n>=3 and abs(edge-lag)>2)
            assert hit + wrong == int(n>=3)
        rows.append((i,name,n,hit,wrong))
    return rows


if __name__ == '__main__':
    helper = Path(__file__).with_name('id_clockloss.py')
    if sha256(helper.read_bytes()).hexdigest() != 'b405410700bec6a27ad29a53a48e51b6537e36b99beade4aa9588fabf0cd1196':
        raise ValueError('Check id_clockloss.py version')
    m = runpy.run_path(str(helper))
    old, api, stamps = m['load'](Path(sys.argv[1]))
    with ThreadPoolExecutor(max_workers=3) as pool:
        futures = [pool.submit(baseline,*args) for args in m['pairs'](old,stamps)]
        rows = []
        for f in futures:
            rows.extend(f.result())
            print('pairs scored',len(rows)//4,flush=True)
    assert len(rows)==len({r[:2] for r in rows})==112
    with Path(__file__).with_name('id-clockseed.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow(['pair','condition','minutes','hit','wrong'])
        out.writerows(rows)
