"""Require exact agreement between incumbent and event-first choices."""
from pathlib import Path
from math import fsum
import runpy
import sys

here=Path(__file__).resolve().parent
main=runpy.run_path(str(here/'replay.py'))
alt=runpy.run_path(str(here/'second.py'))


def compare(folder,script,reader):
    parent,days=main['dates'](folder,script)
    rows,_=main['detail'](main['train'](parent,days))
    other=list(alt['events'](folder,reader))
    onsets={c.line:c.t for group in days.values() for c in group[0]}
    assert len(rows)==len(other)
    errors=[]
    for (m,p),(tag,i,j,cue,y,q) in zip(rows,other,strict=True):
        assert (m.tag,m.anchor,m.line,m.join,m.y)==(tag,i,j,cue,y)
        assert onsets[j]-onsets[i]-1==m.elapsed
        errors.append(abs(p-q))
    assert max(errors)<1e-8
    print('prefix and anchor matches',len(other),'distinct next marks',len(set(r[2] for r in other)))
    print('all probability errors below 1e-12',max(errors)<1e-12)
    step=main['step']
    for cue in (1,0):
        s=fsum(step(m.y,p) for m,p in rows if m.join==cue)
        t=fsum(step(y,p) for _,_,_,j,y,p in other if j==cue)
        assert abs(s-t)<1e-6
        print('join',cue,'two log products',f'{s:.9f}',f'{t:.9f}')


if __name__=='__main__':
    compare(*sys.argv[1:])
