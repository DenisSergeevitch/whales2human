"""Additional check of an unchanged peak choice after #4896. Run with TABLES AUDIO."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
from sector import direction, offsets, outside, matches, evaluate, RATE, read, verified


def measure(x, y, origin, p):
    def tests(u, old=None):
        out=[]
        for k in range(4):
            tri, lag = offsets(u,k)
            out.append(evaluate(x,y,origin,p.time,tri,k,lag,old[k].peak if old else None))
        return out
    u=direction(p.bearing,p.height)
    original=tests(u)
    if not matches(original):
        return None
    if p.index in (168,220):
        margins=[s.a*s.a-s.b*s.b for s in original]
        print("original",p.index,"min face",1+int(np.argmin(margins)),f"{min(margins):.8f}")
    old, new=[],[]
    for a,d in outside(u):
        same=tests(d,original)
        if not matches(same):
            continue
        second=tests(d)
        shifts=[s.peak-b.peak for s,b in zip(second,original)]
        if not matches(second) or max(map(abs,shifts))>16:
            continue
        old.append(a)
        if not any(shifts):
            new.append(a)
            assert all(s.vote==t.vote and abs(s.a-t.a)<1e-10 and abs(s.b-t.b)<1e-10 for s,t in zip(same,second))
    if p.index in (168,220):
        print("rivals",p.index,old,new)
    return len(old),len(new)


def main(tables,audio):
    results={}
    for name,group in sorted(verified(tables,audio).items()):
        if not group:
            continue
        blocks=read(audio/name,group)
        for p in group:
            sec=p.time//RATE
            x,y=(np.concatenate([blocks[s][i] for s in (sec-1,sec,sec+1)]) for i in (0,1))
            result=measure(x,y,(sec-1)*RATE,p)
            if result is not None:
                results[p]=result
    for group,expect,fn in [('gap',(48,45),lambda p:p.kind=='gap'),
                            ('unlisted',(13,13),lambda p:p.kind=='gap' and not p.listed),
                            ('visible',(249,249),lambda p:p.kind=='visible')]:
        matched={p:v for p,v in results.items() if fn(p)}
        def summarize(v):
            return len(v),sum(a>0 for a,b in v),sum(b>0 for a,b in v),sum(b for a,b in v)
        z=summarize(list(matched.values()))
        assert z[:2]==expect
        print(group,"nominal, within16, zero shift, zero shift angles",*z)
        for day in sorted({p.day for p in matched}):
            yes=summarize([v for p,v in matched.items() if p.day==day])
            no=summarize([v for p,v in matched.items() if p.day!=day])
            print(day,*yes,"leave out",*no)


if __name__=='__main__':
    assert __debug__
    main(*map(Path,sys.argv[1:]))
