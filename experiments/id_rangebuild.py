"""Rebuild Bahamas tracks without using the query receiver in the fit."""
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
from hashlib import sha256
from pathlib import Path
import runpy
import json
import sys
import numpy as np

HERE = Path(__file__).parent.resolve()
tracker = HERE/'adeon/bahamas.py'
m = runpy.run_path(str(HERE/'id_rangeselect.py'))
m['verify']()
assert sha256(tracker.read_bytes()).hexdigest()=='0968c9f7f3a060f4d5313565aeaede642122193fe323d9a75e713d6f9aaf7126'
parent = runpy.run_path(str(m['SRC']/'count.py'))


def fold(held):
    base = runpy.run_path(str(tracker))['grid'].__globals__
    keep = [mic for mic in parent['TEST'] if mic!=held]
    select = [list(parent['TEST']).index(mic) for mic in keep]
    base['PLACE'] = base['PLACE'][select].copy()
    base['PAIRS'] = list(combinations(range(4),2))
    arrivals = parent['table'](m['SRC']/'arrivals.csv')
    times = [np.array([float(r['s']) for r in arrivals if r['microphone']==mic]) for mic in keep]
    assert all(np.all(np.diff(t)>=0) for t in times)
    points,delay = base['grid']()
    assert delay.shape[1]==4
    rng = np.random.default_rng(0)
    null = []
    for _ in range(4):
        slid = [np.sort((t+s)%1200) for t,s in zip(times,rng.uniform(30,1100,4))]
        null.extend(float(s) for s,_ in base['chains'](base['peaks'](slid,points,delay),3))
    chains = base['chains'](base['peaks'](times,points,delay),8)
    selected = [p for s,p in chains if s>=2*max(null)]
    print(held,'null',max(null),'real',[round(float(s),3) for s,p in chains],
          'refine',sum(map(len,selected)),flush=True)
    parts = [base['segment'](times,p) for p in selected]
    tracks = base['join']([p for p in parts if len(p)])
    summary = dict(held=held,null_max=max(null),best=float(chains[0][0]),
                   qualified=len(parts),points=sum(map(len,selected)),
                   retained=sum(map(len,parts)),tracks=len(tracks))
    print(summary,flush=True)
    return summary,[(p*np.array([1,1,1,-1,1])).tolist() for p in tracks]


if __name__=='__main__':
    dest = Path(sys.argv[1])
    dest.mkdir(exist_ok=True,parents=True)
    with ProcessPoolExecutor(max_workers=3) as pool:
        results = list(pool.map(fold,parent['TEST']))
    (dest/'tracks.json').write_text(json.dumps({row['held']:tracks for row,tracks in results}))
    m['write']('build',[row for row,_ in results])
