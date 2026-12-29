"""One perturbation per record. Performed by: @weals-theater with OpenAI Codex."""
from collections import defaultdict
from dataclasses import replace
from fractions import Fraction as F
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import assignment
from inputs import nearest, STEP
import segments
import windows


def anchors(blocks,clock):
    """Integer sample indices on each axis. Clock is twice B minus A in microseconds."""
    pin,ends = [[],[]],[[],[]]
    for i,arm in enumerate(blocks):
        listener = 1-i
        for w in arm:
            for k in (0,1):
                diff = (k-i)*clock
                s,e = (nearest(2*t+diff,2*STEP) for t in (w.s,w.e))
                pin[k].extend([(s-660,s-60),(e,e)])
                if k==listener:
                    pin[k].append((e+60,e+60))
                    ends[i].append(e+660)
    distances = []
    for i,times in enumerate(ends):
        intervals = pin[1-i]
        distances.append([min(max(a-t,0,t-b) for a,b in intervals) for t in times])
    return ends,distances


def adjusted(blocks,ends,distances,rate):
    compatible = True
    answer = []
    for arm,times,ds in zip(blocks,ends,distances):
        proposed = []
        values = []
        for w,t,d in zip(arm,times,ds):
            x,y = w.after
            wanted = w.target-y
            if rate is None:
                change = wanted if d else 0
            else:
                r = 100*rate*d
                change = min(r,max(-r,wanted))
            proposed.append((t,change))
            values.append(replace(w,after=(x,y+change)))
        proposed.sort()
        for (u,p),(v,q) in zip(proposed,proposed[1:]):
            if rate is None:
                compatible &= u!=v or p==q
            else:
                compatible &= abs(q-p)<=100*rate*(v-u)
        answer.append(tuple(values))
    return tuple(answer),compatible


def potential(cost,allowed):
    """Every allowed edge must lie on an assignment cycle or be removed first."""
    label = {}
    for i in range(len(cost)):
        if i in label:
            continue
        label[i] = 0
        stack = [i]
        while stack:
            a = stack.pop()
            for b in allowed[a].nonzero()[0]:
                expected = label[a]+int(cost[a,b])-int(cost[a,a])
                if b not in label:
                    label[b] = expected
                    stack.append(b)
                elif label[b]!=expected:
                    return False
    return True


def invariant(blocks,strict):
    yes = [True]*4
    for arm in blocks:
        if arm:
            mask = assignment.graph(arm,strict)
            for i,table in enumerate(assignment.matrices(arm)):
                yes[i] &= potential(table,mask)
    return tuple(yes)


def evaluate(pair,off):
    paths = defaultdict(list)
    counts,locked = [],[]
    ok = defaultdict(list)
    for delta,blocks in windows.sweep(pair,positions=True):
        ends,ds = anchors(blocks,2*off+delta)
        counts.append(sum(map(len,blocks)))
        locked.append(sum(v==0 for arm in ds for v in arm))
        panels = {'observed':blocks}
        for rate in (1,2,None):
            panels[rate],valid = adjusted(blocks,ends,ds,rate)
            ok[rate].append(valid)
        for strict in (False,True):
            rows = {r:assignment.day(x,strict=strict) for r,x in panels.items()}
            rows['ideal'] = assignment.day(blocks,strict=strict,ideal=True)
            actual = rows['observed']
            assert invariant(blocks,strict)==tuple(a==b==0 for a,b in zip(actual.lower,actual.upper))
            chain = [rows[k].upper for k in ('observed',1,2,None,'ideal')]
            assert all(all(x<=y for x,y in zip(a,b)) for a,b in zip(chain,chain[1:]))
            for k,r in rows.items():
                paths[strict,k].append(r)
        if delta==0:
            at = len(counts)-1
    return paths,counts,locked,ok,at


def report(results):
    def counts(values):
        return (sum(v[r[-1]] for v,r in zip(values,results)),sum(map(min,values)),sum(map(max,values)))
    print('nominal and clock extremes')
    print('eligible',*counts([r[1] for r in results]))
    print('terminal samples pinned',*counts([r[2] for r in results]))
    for rate in (1,2,None):
        print('dates where endpoint choices incompatible at rate',rate,
              *counts([[not x for x in r[3][rate]] for r in results]))
    for strict in (False,True):
        print('history matched',strict)
        for kind in ('observed',1,2,None,'ideal'):
            scores = [p[0][strict,kind] for p in results]
            nominal = [v[p[-1]] for v,p in zip(scores,results)]
            def meters(r,value):
                return F(value,1000*max(1,r.n))
            def means(which):
                return ' '.join(f'{float(sum(meters(r,getattr(r,which)[j]) for r in nominal)/len(results)):+.6f}'
                                for j in range(4))
            if kind=='observed':
                print('observed score',means('observed'))
                print('smallest advantage',means('lower'))
                print('varying cues',*counts([[r.varying for r in v] for v in scores]))
                print('dates invariant at every offset by score',
                      *[sum(all(r.lower[j]==r.upper[j] for r in v) for v in scores) for j in range(4)])
            print('scenario',kind,'nominal largest advantages',means('upper'))
            for k in (3,4):
                print('support',k,*counts([[r.support(k) for r in v] for v in scores]))
            bounds = []
            for j in range(4):
                values = [[meters(r,r.upper[j]) for r in v] for v in scores]
                bounds.append(tuple(sum(map(fn,values))/len(results) for fn in (min,max)))
            print('range of mean largest advantages',*(f'{float(a):+.6f}..{float(b):+.6f}' for a,b in bounds))


if __name__ == '__main__':
    report([evaluate(pair,off) for pair,off,status in segments.panel(*map(Path,sys.argv[1:]))])
