"""Recount nested peer decisions with integer extrema, printing aggregates only."""
from pathlib import Path
import runpy
import sys

HERE = Path(__file__).resolve().parent


def feasible(values):
    lo, hi = min(values), max(values)
    return -303000 <= lo and hi <= 303000 and hi-lo <= 6000


def stage(source, method, peers, shift, pooled):
    if method not in source['issued']:
        return 0
    proposal = source['offers'][method][1]
    groups = [range(len(source['t']))] if pooled else proposal
    hits = []
    for peer, offset in peers:
        diff = [y+shift-offset-x for x,y in zip(source['t'],peer['t'])]
        if all(feasible([diff[i] for i in g]) for g in groups):
            hits.append(peer)
    if len(hits)!=1:
        return 1
    peer = hits[0]
    if method not in peer['issued']:
        return 2
    return 3 + int(peer['offers'][method][1]==proposal)


def check(path):
    blind = runpy.run_path(str(HERE/'blind.py'))
    old = blind['M']
    _,rows,_ = old['load'](path)
    offsets = {}
    for a,b in old['HELD']:
        us = round(old['offset'](rows,a,b)[0]*1_000_000)
        offsets[a,b],offsets[b,a] = us,-us
    data = [v for v in blind['evaluate'](path) if v['role']=='held']
    assert len(data)==670
    peers = [[(p,offsets[v['tag'],p['tag']]) for p in data
              if (v['tag'],p['tag']) in offsets and len(v['t'])==len(p['t'])] for v in data]
    dates = sorted({v['tag'][:5] for v in data})
    scopes = dict(all=data)
    for date in dates:
        scopes[date] = [v for v in data if v['tag'][:5]==date]
        scopes['omit-'+date] = [v for v in data if v['tag'][:5]!=date]
    for flag in (True,False):
        scopes['confirmed' if flag else 'unconfirmed'] = [v for v in data if v['confirmed']==flag]
    print('pooled shift_s method scope total then exact/false for local unique dual agree')
    for pooled in (False,True):
        for shift in (0,-5,5):
            for m in ('gap','timing','pulse'):
                for src,candidates in zip(data,peers):
                    src['stage'] = stage(src,m,candidates,shift*1_000_000,pooled)
                for name,panel in scopes.items():
                    counts = []
                    for level in range(1,5):
                        passed = [v for v in panel if v['stage']>=level]
                        exact = sum(m in v['right'] for v in passed)
                        counts.append(f'{exact}/{len(passed)-exact}')
                    print(int(pooled),shift,m,name,len(panel),*counts)


if __name__ == '__main__':
    for sign in (-1,1):
        assert feasible([sign*303000,sign*297000])
        assert not feasible([sign*303001])
        assert not feasible([sign*303000,sign*296999])
    check(Path(sys.argv[1]))
