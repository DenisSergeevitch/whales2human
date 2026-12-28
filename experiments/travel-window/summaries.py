"""Read the three T-1469 summary tables. No positions or labels are printed."""
from collections import defaultdict
from csv import DictReader
from dataclasses import dataclass
from fractions import Fraction as Q
from hashlib import sha256
from io import StringIO
from pathlib import Path
from statistics import median
from points import S, C


HASH = {
    'rows':'134529f1f1df9711bf2cd8fa8b871118284511fdcd9ce45138f6bdfcdf9bd399',
    'buoys':'e2c1b58334afd401fc720371ef51886ce9b990c8e4654dc770160618f015d457',
    'clicks':'3e87f2f5e5309a4ba319fc3d878bd9c79dab26c3e2634011b8ef4179eba60119'
}


def table(root,kind):
    path = Path(root)/'experiments'/('s09-3of4-pace-'+kind+'.tsv')
    raw = path.read_bytes().replace(b'\r\n',b'\n')
    assert sha256(raw).hexdigest()==HASH[kind]
    yield from DictReader(StringIO(raw.decode('utf-8-sig')),delimiter='\t')


def group(r):
    return tuple(r[k] for k in ('wave','date','file','seg_start','ref'))


def snapshot(r):
    return group(r), Q(r['t0_rel'])


def scaled(x):
    assert x.denominator==1
    return int(x)


@dataclass(frozen=True)
class Window:
    a: str
    b: str
    accepted: bool
    margin: bool


def panel(root):
    locations = {}
    pulse = defaultdict(list)
    for r in table(root,'buoys'):
        order = [r['ref']]+[s for s in 'ABCD' if s!=r['ref']]
        xyz = tuple(tuple(scaled(S*Q(r[s+'_'+axis])) for axis in 'xyz') for s in order)
        key = snapshot(r)
        assert key not in locations or locations[key]==xyz
        locations[key] = xyz
    for r in table(root,'clicks'):
        timing = [r['tau_'+s+'_ms'] for s in 'ABCD']
        if r['is_3of4']!='0' or not all(timing):
            continue
        delays = tuple(Q(t) for s,t in zip('ABCD',timing) if s!=r['ref'])
        pulse[group(r),r['tid']].append((Q(r['t_rel_s']),delays))
    for seq in pulse.values():
        seq.sort(key=lambda t:t[0])
    rows = defaultdict(list)
    for r in table(root,'rows'):
        x,y = Q(r['dcausal_trf_s']), Q(r['dcausal_lbfgs_s'])
        ok = max(x,y)<=4 and abs(x-y)<=Q(1,2)
        assert ok==bool(int(r['causal_verified']))
        margin = max(x,y)<=Q(7,2) and abs(x-y)<=Q(1,100)
        rows[snapshot(r)].append((Window(r['tid_a'],r['tid_b'],ok,margin),Q(r['sep_ms'])))
    assert sum(map(len,rows.values()))==202
    assert sum(w.accepted for block in rows.values() for w,_ in block)==140
    assert len({g[1] for g,t in rows})==4
    for (g,t),block in rows.items():
        local = {}
        assert len({w.b for w,_ in block})==len(block)
        for w,sep in block:
            assert w.a!=w.b
            for tid in (w.a,w.b):
                if tid not in local:
                    eligible = [v for time,v in pulse[g,tid] if time<t][-7:]
                    assert 6<=len(eligible)<=7
                    local[tid] = tuple(median(v) for v in zip(*eligible))
            separation2 = sum((x-y)**2 for x,y in zip(local[w.a],local[w.b]))
            assert (sep-Q(1,10000))**2<=separation2<=(sep+Q(1,10000))**2
        delays = {tid:tuple(scaled(C*z/1000) for z in v) for tid,v in local.items()}
        yield g,t,locations[g,t],delays,[w for w,_ in block]
