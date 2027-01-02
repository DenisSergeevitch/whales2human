"""Every additive offset within five seconds. Performed by: @weals-theater with OpenAI Codex."""
from fractions import Fraction as F
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import assignment
import inputs
import windows


def evaluate(pair,strict=False):
    totals = []
    results = [[],[]]
    checked = 0
    for delta,blocks in windows.sweep(pair):
        if delta in (windows.LEFT,0,windows.RIGHT) or checked%151==0:
            assert blocks==windows.fixed(pair,delta)
        checked += 1
        totals.append(sum(map(len,blocks)))
        for j in (0,1):
            res = assignment.day(blocks,ideal=bool(j),strict=strict)
            results[j].append(res)
            if j:
                assert all(x>=y for x,y in zip(res.upper,results[0][-1].upper))
    return totals,results


def scaled(r,x):
    return F(x,1000*max(1,r.n))


def summary(panel):
    print('sweep states',sum(len(a) for a,b in panel))
    print('eligible simultaneous extrema across dates',
          sum(min(a) for a,b in panel),sum(max(a) for a,b in panel))
    print('dates possibly eligible',sum(max(a)>0 for a,b in panel))
    print('dates ever reaching two cues',sum(max(a)>1 for a,b in panel))
    for j,key in enumerate(('measured','ideal')):
        paths = [b[j] for a,b in panel]
        print(key,'support dates min max',sum(all(r.support() for r in p) for p in paths),
              sum(any(r.support() for r in p) for p in paths))
        print('varying cues min max',sum(min(r.varying for r in p) for p in paths),
              sum(max(r.varying for r in p) for p in paths))
        for idx,name in enumerate(('later','less prior','less own','less shared','minimum of first three')):
            def value(r):
                return scaled(r,r.upper[idx] if idx<4 else min(r.upper[:3]))
            low = sum(min(value(r) for r in p) for p in paths)/len(paths)
            high = sum(max(value(r) for r in p) for p in paths)/len(paths)
            print(name,'largest advantage across clocks',f'{float(low):+.6f}',f'{float(high):+.6f}')


if __name__ == '__main__':
    summary([evaluate(windows.groups(tags,off)) for tags,off,s in inputs.load(*map(Path,sys.argv[1:]))])
