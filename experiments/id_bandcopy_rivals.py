"""Reconstruct the first three peak lists only, retaining the original winner."""
from collections import Counter
import csv
from hashlib import sha256
from pathlib import Path


def source(name):
    return (Path(__file__).parent/name).read_text()


# Stop before the parent's main loop. D is never loaded here.
model = {'__file__': __file__}
exec(source('id_bandcopy_master.py').split('\ntapes = ')[0],model)
read,span = model['read'],model['span']


def options(streams,m):
    a,b,c = streams
    a = span(a,100*m,9900*m)
    for k in a:
        picks = list(model['prefix'](a,b,c,k,m))
        if len(picks)!=1:
            continue
        first,lags = picks[0]
        q = model['complete'](a,b,c,m,first,lags)
        if q is None:
            continue
        paths = [q]
        for s,lag in zip((b,c),lags):
            initial, = model['links'](s,first,m)
            x,y = [model['matches'](s,t,lag,m) for t in q[3:]]
            assert len(x)==len(y)==1
            paths.append((*initial,x[0],y[0]))
        assert all(len(set(p))==5 and p==tuple(sorted(p)) for p in paths)
        yield paths


def overlap(p,q):
    return max(p[0],q[0])<min(p[-1],q[-1])


def audit(row):
    tape = row['tape']
    abc = [read(tape,i) for i in (1,2,3)]
    m = abc[0][0]
    n = min(r[1] for r in abc)//(10000*m)
    assert n==int(row['blocks'])
    chosen = []
    counts = Counter()
    for block in range(n):
        base = block*10000*m
        streams = [[x-base for x in span(s,base,base+10000*m-1)] for _,_,s in abc]
        found = sorted(options(streams,m),key=lambda path:(path[0][-1],path[0]))
        if not found:
            continue
        winner = found[0]
        chosen.append((block,winner[0]))
        others = found[1:]
        distinct = [r for r in others if all(set(p).isdisjoint(q) for p,q in zip(winner,r))]
        concurrent = [r for r in distinct if overlap(winner[0],r[0])]
        eligible = [r for r in concurrent if all(overlap(p,q) for p,q in zip(winner,r))]
        for name,group in [('alternative',others),('distinct',distinct),
                           ('overlap_A',concurrent),('overlap_ABC',eligible)]:
            counts[name+'_options'] += len(group)
            counts[name+'_blocks'] += bool(group)
    assert len(chosen)==int(row['selected'])
    assert counts['alternative_options']+len(chosen)==int(row['quintuples'])
    assert sha256(repr(chosen).encode()).hexdigest()==row['digest']
    return dict(tape=tape,selected=len(chosen),**counts)


out = [audit(row) for row in csv.DictReader(source('id-bandcopy-master-support.csv').splitlines())]
with Path(__file__).with_name('id-bandcopy-rivals-support.csv').open('w',newline='') as f:
    writer = csv.DictWriter(f,fieldnames=out[0],lineterminator='\n')
    writer.writeheader()
    writer.writerows(out)
for row in out:
    print(row)
if min(r['overlap_ABC_blocks'] for r in out)<5 or sum(r['overlap_ABC_blocks'] for r in out)<20:
    print('Stop before D')
