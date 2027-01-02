"""Evaluate acoustic prompt limits in a metric space. Aggregate outputs only."""
import argparse
from collections import Counter
from hashlib import sha256
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from travel import M, MS, problem
from program import solve


PINS = {
    'reading.py':'4d5bac5a8f5a4780899f9c15019288d15c66c27e5980607117cc35e0119954f3',
    'directions.py':'07aa715a760df6d9dfc4981370cb3e64ae5a5b26d7cf71ef984c00aafa555611',
}
DELAYS = (0,1,5,10,20,40)
CAPS = (500,1000,5000,25000)


def load(args):
    for name,pin in PINS.items():
        data = (args.source/name).read_bytes().replace(b'\r\n',b'\n')
        if sha256(data).hexdigest() != pin:
            raise ValueError('Check #4242 code revision')
    sys.path.insert(0,str(args.source.resolve()))
    import reading
    import directions
    entries = []
    for p,stations,motion,times,fit,locations in reading.records(args.old,args.tracks):
        tags, common = directions.evaluate(stations,motion,times,directions.Scenario())
        verified = fit is not None
        chosen = verified and common and tags[0].startswith('direction-')
        entries.append((p.group[2],times,locations,fit,
                        (True,verified,verified and common,chosen)))
    sizes = [sum(flags[i] for *_,flags in entries) for i in range(4)]
    print('all, direct examples, strict common examples, bearing exclusions', *sizes)
    assert sizes == [336,267,158,47]
    return entries


def count_dates(days, outcomes, label):
    kept = Counter(d for d,_,ok in outcomes if ok)
    denom = Counter(d for d,active,_ in outcomes if active)
    a, b = sum(kept.values()), sum(denom.values())
    deleted = [(a-kept[d],b-denom[d]) for d in days]
    print(label,'pass',a,'of',b,'represented',len(kept),
          'by_date', *sorted((kept[d] for d in days),reverse=True),
          'omit_pass',min(t for t,_ in deleted),max(t for t,_ in deleted),
          'omit_total',min(n for _,n in deleted),max(n for _,n in deleted))


def unbounded(entries, days, slack, reverse):
    out = []
    witness = 0
    for d,times,positions,fit,flags in entries:
        x = problem(times,positions,slack,reverse)
        result = x.ceiling()
        check = solve(x,'limit')
        if result is None:
            assert check is None and fit is None
        else:
            assert check is not None and abs(check-result.value) < 3
            if fit is not None and fit[int(reverse)]:
                assert result.value >= 0
            if result.value >= 0:
                hint = [(a+b)//2 for a,b in x.bounds]
                radius = x.witness(hint,0)
                assert radius is not None
                witness += 1
        out.append((d,flags,result))
    print('allowance',slack,'reverse',int(reverse),'LP checks',len(out),'witnesses',witness)
    for k,label in enumerate(('all','direct','common','excluded')):
        subset = [(d,t) for d,f,t in out if f[k] and t is not None]
        limits = [t for d,t in subset]
        def passed(r):
            return sum(t.value >= r*MS for t in limits)
        def lost(r):
            return sum(t.value < r*MS <= t.same for t in limits)
        print(label,'consistent',len(limits),'pass',*(passed(r) for r in DELAYS),
              'strictly_tighter',sum(t.tighter for t in limits),
              'changed',*(lost(r) for r in DELAYS))
        if k == 3 and not reverse and slack == MS:
            for r in DELAYS:
                count_dates(days,[(d,True,t.value >= r*MS) for d,t in subset],
                            f'excluded_delay_{r}')
    return out


def radii(entries, days):
    fits = []
    for d,times,positions,_,flags in entries:
        if flags[3]:
            data = problem(times,positions,MS)
            any_pair = solve(data,'free')
            causal = solve(data,'reply')
            assert any_pair is not None and causal is not None
            assert any_pair[0] <= causal[1]
            fits.append((d,any_pair,causal))
    print('caps in metres',*CAPS)
    for i,name in ((1,'free'),(2,'reply')):
        bounds = [x[i] for x in fits]
        lows,highs = zip(*bounds)
        print(name,'outward min and max in metres',
              min(lows)//M,(min(highs)+M-1)//M,max(lows)//M,(max(highs)+M-1)//M,
              'widest_interval_ticks',max(b-a for a,b in bounds))
        for cap in CAPS:
            fail = sum(a>cap*M for a,b in bounds)
            ok = sum(b<=cap*M for a,b in bounds)
            print(name,cap,'yes no unknown',ok,fail,len(bounds)-ok-fail)
            if name == 'reply':
                count_dates(days,[(f[0],True,f[i][1] <= cap*M) for f in fits],f'reply_{cap}')
    effects = [(c[0]-b[1],c[1]-b[0]) for d,b,c in fits]
    print('strict radius increase',sum(a>0 for a,b in effects),
          'increase over 1 m',sum(a>M for a,b in effects),
          'largest outward increase in metres',max(a for a,b in effects)//M,
          (max(b for a,b in effects)+M-1)//M)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path,help='pinned #4242 experiment directory')
    parser.add_argument('old',type=Path,help='pinned #4006 checkout root')
    parser.add_argument('tracks',type=Path,help='local navigation files')
    entries = load(parser.parse_args())
    days = {x[0] for x in entries}
    assert len(days) == 6
    print('delay thresholds in ms',*DELAYS)
    for slack in (MS, MS+2*M):
        forward = unbounded(entries, days, slack, False)
        reverse = unbounded(entries, days, slack, True)
        tally = Counter()
        for (_,_,x),(_,_,y) in zip(forward,reverse):
            assert (x is None) == (y is None)
            if x is not None:
                tally[x.value>=0,y.value>=0] += 1
        print('only forward, only reverse, neither, both',
              tally[True,False],tally[False,True],tally[False,False],tally[True,True])
    radii(entries,days)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O')
    main()
