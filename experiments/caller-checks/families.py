"""Enumerate local equality patterns. One block map must serve all runs."""
from functools import cache
from pathlib import Path
import runpy

roster=runpy.run_path(str(Path(__file__).with_name('roster.py')))
blocks, costs, runs = (roster[s] for s in ('blocks','costs','runs'))
LIMIT=2_000_000


def edges(ends):
    direct=sorted({(j-k,j) for j in ends for k in (1,2)})
    early=sorted({(j-2,j-1) for j in ends})
    return direct, early, sorted(set(direct+early))


@cache
def component(seq, ends, extra):
    """Minimum excess price per local query pattern and last two names."""
    n=1+max(max(row) for row in seq)
    _,_,pairs=edges(ends)
    flags={e:1<<i for i,e in enumerate(pairs)}
    active={(-1,-1,0):0}
    for j,(x,y) in enumerate(seq):
        f=flags.get((j-2,j),0)
        g=flags.get((j-1,j),0)
        expense=[int(z!=x)+int(z!=y)-int(x!=y) for z in range(n+3)]
        after={}
        for (u,v,mask),spent in active.items():
            for z,p in enumerate(expense):
                if spent+p>extra:
                    continue
                # External symbols are identical up to equality with the last two.
                if z>=n and z not in (u,v) and z!=next(t for t in range(n,n+3) if t not in (u,v)):
                    continue
                key=v,z,mask | (f if u==z else 0) | (g if v==z else 0)
                if spent+p<after.get(key,extra+1):
                    after[key]=spent+p
            if len(after)>LIMIT:
                raise OverflowError('state cap')
        active=after
    best={}
    for (_,_,mask),p in active.items():
        best[mask]=min(best.get(mask,extra+1),p)
    return tuple(best.items())


def assemble(ends, alternatives, E):
    """Combine within a map before permitting different maps."""
    groups=runs(ends)
    possible={}
    for price,seqs in alternatives:
        if price>E:
            continue
        states={0:price}
        shift=0
        for g,seq in zip(groups,seqs,strict=True):
            local=tuple(j-g[0]+2 for j in g)
            table=component(seq,local,E-price)
            nxt={}
            for left,s in states.items():
                for right,t in table:
                    if s+t<=E:
                        nxt[left | (right<<shift)]=s+t
                if len(nxt)>LIMIT:
                    raise OverflowError('state cap')
            shift+=len(edges(g)[2])
            states=nxt
        for bits,value in states.items():
            possible[bits]=min(possible.get(bits,E+1),value)
    assert min(possible.values())==0
    return possible


def panels(ends,alternatives,E):
    options=[(p,t) for p,t in alternatives if p<=E]
    # A single map shape permits holding all other runs fixed and cheapest.
    # Each run may therefore face the full excess allowance on its own.
    if len(options)==1:
        assert options[0][0]==0
        for group,seq in zip(runs(ends),options[0][1],strict=True):
            yield group,assemble(group,[(0,(seq,))],E)
    else:
        yield ends,assemble(ends,options,E)


def outcome(bits,ends,all_edges):
    i={edge:j for j,edge in enumerate(all_edges)}
    return tuple(((bits>>i[j-2,j])&1) - ((bits>>i[j-1,j])&1) for j in ends)
