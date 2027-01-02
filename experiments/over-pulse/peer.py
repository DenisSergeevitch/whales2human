"""Cross-tag support for predictions, without selecting on reference membership."""
import csv
from collections import Counter
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
B = run_path(str(HERE/'blind.py'))
M = B['M']
METHODS = ('gap','timing','pulse')


def load(path):
    data = [v for v in B['evaluate'](path) if v['role']=='held']
    assert len(data)==670
    _, rows, _ = M['load'](path)
    offsets = {}
    for a,b in M['HELD']:
        delta = round(float(M['offset'](rows,a,b)[0])*1_000_000)
        offsets[a,b],offsets[b,a] = delta,-delta
    return data,offsets


def fits(src,dst,groups,offset):
    for group in groups:
        lo,hi = -300000,300000
        for i in group:
            diff = dst[i]-offset-src[i]
            lo,hi = max(lo,diff-3000),min(hi,diff+3000)
            if hi < lo:
                return False
    return True


def stage(v,method,data,offsets,shift):
    if method not in v['issued']:
        return 'hold'
    partition = v['offers'][method][1]
    matches = []
    for w in data:
        delta = offsets.get((v['tag'],w['tag']))
        if delta is None or len(w['t']) != len(v['t']):
            continue
        if fits(v['t'],w['t'],partition,delta-shift):
            matches.append(w)
    if len(matches) != 1:
        return 'multiple' if matches else 'none'
    w, = matches
    if method not in w['issued']:
        return 'time'
    return 'agree' if partition==w['offers'][method][1] else 'dual'


def summarize(data,method,states):
    seq = ['agree','dual','time','multiple','none']
    for label,cut in [('local',5),('time',3),('dual',2),('agree',1)]:
        keep = [i for i in data if states[i] in seq[:cut]]
        exact = sum(method in data[i]['right'] for i in keep)
        yield [label,len(data),len(data)-len(keep),len(keep),exact,len(keep)-exact]


def main(path):
    rows,offsets = load(path)
    dates = sorted({v['tag'][:5] for v in rows})
    scopes = {'all':dict(enumerate(rows))}
    for day in dates:
        scopes[day] = {i:v for i,v in enumerate(rows) if v['tag'][:5]==day}
        scopes['omit-'+day] = {i:v for i,v in enumerate(rows) if v['tag'][:5]!=day}
    for kind in ('confirmed','unconfirmed'):
        scopes[kind] = {i:v for i,v in enumerate(rows) if v['confirmed']==(kind=='confirmed')}
    with (HERE/'peer.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow('method shift_s scope gate views withheld issued exact wrong multiple'.split())
        for method in METHODS:
            for shift in (0,-5,5):
                states = [stage(v,method,rows,offsets,shift*1000000) for v in rows]
                for scope,panel in scopes.items():
                    multiple = sum(states[i]=='multiple' for i in panel)
                    for result in summarize(panel,method,states):
                        out.writerow([method,shift,scope,*result,multiple])


if __name__ == '__main__':
    main(sys.argv[1])
