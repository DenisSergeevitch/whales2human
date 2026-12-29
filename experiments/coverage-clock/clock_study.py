"""Replay the three tests. Aggregate counts only."""
from collections import Counter
from fractions import Fraction as Q
from math import inf
from pathlib import Path
import sys
from clockmath import P, Point, checked, propagate, required, step_limit
from clock_synthetic import synthetic
from jumps import run as steps
from patterns import match, test
from read_clocks import UNIT, load


def summary(observations):
    # Six other register dates have no second S19A view. They contribute
    # zero everywhere, so each maximum after deletion equals the total.
    total = sum(observations,Counter())
    print(' ',dict(sorted(total.items())))
    print('  leave one date out',
          ' '.join(f'{key}={total[key]-max(row[key] for row in observations)}-{total[key]}'
                   for key in sorted(total)))


def clocks(pairs, case):
    need = [required(pair.anchors) for pair in pairs if pair.anchors]
    print('Pairs with anchors',len(need))
    for label,values in zip(('min_p_stable','min_p_free','min_jump'),zip(*need)):
        print(label,'in seconds, sorted', *(f'{float(v):.9f}' for v in sorted(values)))
    for pair in pairs:
        if not pair.anchors:
            continue
        a,b,j = required(pair.anchors)
        assert propagate(pair.anchors, 0, a) and propagate(pair.anchors, inf, b)
        if j != inf:
            assert propagate(pair.anchors, j)
            if j>0:
                assert not propagate(pair.anchors, j/2)
        else:
            assert not propagate(pair.anchors, inf)

    ix,(mark,x,y,left,right) = case
    points = pairs[ix].anchors
    print('Anchors in target file run',sum(v.run==mark.run for v in points))
    for p in (P,2*P):
        base,free,start = required(points,p)
        limit = step_limit(points,mark.time,mark.run,x,y,p)
        print(f'Bridge at p={float(p):g}, anchors',len(points))
        print('  min p continuous and free, min jump, maximum safe jump',
              *(f'{float(v):.9f}' for v in (base,free,start,limit)))
        for s in (0,inf):
            if not propagate(points,s,p):
                print('  jump',s,'inconsistent')
                continue
            lo,hi = checked(points,mark.time,mark.run,s,p)
            margin = min(lo-(y-10), x+10-hi)
            print('  jump',s,'range width and closing margin in seconds',
                  f'{float(hi-lo):.9f}',f'{float(margin):.9f}')
            assert (margin>=0)==(s<=limit)
        if start<=limit<inf:
            eps = Q(1,10**9)
            lo,hi = checked(points,mark.time,mark.run,limit,p)
            assert y-10<=lo<=hi<=x+10
            lo,hi = checked(points,mark.time,mark.run,limit+eps,p)
            assert lo<y-10 or hi>x+10
        for s in (0,inf):
            tally = Counter()
            for i in range(len(points)):
                subset = points[:i]+points[i+1:]
                if not propagate(subset,s,p):
                    tally['no_fit'] += 1
                    continue
                lo,hi = checked(subset,mark.time,mark.run,s,p)
                verdict = y-10<=lo<=hi<=x+10
                assert verdict == (s<=step_limit(subset,mark.time,mark.run,x,y,p))
                tally['closes' if verdict else 'can_fail'] += 1
            print('  drop one anchor, jump',s,dict(tally))


def coda_support(pair,s):
    count = Counter()
    usable = [x for x in pair.second if x.valid and x.line not in pair.linked]
    count['valid_unlinked'] = len(usable)
    if not pair.anchors:
        count['no_anchors'] = len(usable)
        return count
    if not propagate(pair.anchors,s):
        count['bad_clock'] = len(usable)
        return count
    for x in usable:
        lo,hi = checked(pair.anchors,x.time,x.run,s)
        if hi==inf:
            count['unbounded'] += 1
            continue
        if lo<0 or (pair.cutoff is not None and hi>=pair.cutoff):
            count['range_unclear'] += 1
            continue
        unlisted = not any(lo<=v.time<=hi for v in pair.first)
        A,B = pair.train_a, pair.train_b
        if min(len(A),len(B))<2:
            region = 'no_span'
        elif not B[0]<=x.time*UNIT<=B[-1] or hi*UNIT<A[0] or lo*UNIT>A[-1]:
            region = 'outside'
        elif A[0]<=lo*UNIT and hi*UNIT<=A[-1]:
            region = 'inside'
        else:
            region = 'partial'
        count['usable'] += 1
        count[region] += 1
        if unlisted:
            count['unlisted'] += 1
            count[region+'_unlisted'] += 1
    assert sum(count[k] for k in ('usable','unbounded','range_unclear'))==len(usable)
    if count['outside_unlisted']:
        count['dates_outside_unlisted'] = 1
    return count


def click_support(pair,side,case,reverse):
    count = Counter()
    hits, summary = match(pair.train_a,pair.train_b,reverse)
    count.update(dict(zip(('trains_A','trains_B','matches','reciprocal','kept'),summary)))
    count['dates_two_streams'] = int(bool(pair.train_a and pair.train_b))
    count['dates_hits'] = int(bool(hits))
    if not (pair.anchors and propagate(pair.anchors)):
        count['not_testable'] = len(hits)
        return count

    points = [v._replace(run=0) for v in pair.anchors]
    all_hits = []
    local = []
    for A,B in hits:
        a,b = Q(A[0],UNIT),Q(B[0],UNIT)
        lo,hi = checked(points,b,0)
        count['first_ok' if lo<=a<=hi else 'first_conflict'] += 1
        trace = [Point(Q(t,UNIT),Q(z-t,UNIT),0) for z,t in zip(A,B)]
        all_hits.extend(trace)
        if side==case[0]:
            left,right = case[1][-2:]
            before = (left.time-3600<=b and Q(B[-1],UNIT)<left.time and
                      left.time+left.offset-3600<=a and Q(A[-1],UNIT)<left.time+left.offset)
            after = (right.time<b and Q(B[-1],UNIT)<=right.time+3600 and
                     right.time+right.offset<a and Q(A[-1],UNIT)<=right.time+right.offset+3600)
            if before or after:
                count['before' if before else 'after'] += 1
                local.extend(trace)
    if all_hits:
        count['joint_fit' if propagate(points+all_hits) else 'joint_conflict'] = 1
    if side==case[0]:
        count['target_hits'] = len(hits)
        print('  local before/after',count['before'],count['after'])
        if local:
            count['local_fit'] = int(propagate(points+local))
    return count


def main(args):
    if len(args) not in (2,3):
        raise SystemExit('Supply unmodified S19A CSV and S429C clall.txt, optionally tools/')
    tools = args[2] if len(args)>2 else Path(__file__).resolve().parents[2]/'tools'
    synthetic()
    test()
    pairs,case = load(args[0],args[1],tools)
    clocks(pairs,case)
    steps(pairs,case)
    for s in (0,inf):
        print('Coda support, jump',s)
        summary([coda_support(pair,s) for pair in pairs])
    totals = []
    for reverse in (False,True):
        print('Search clicks, reversed',reverse)
        records = [click_support(pair,i,case,reverse) for i,pair in enumerate(pairs)]
        summary(records)
        totals.append(sum(records,Counter()))
    real,decoy = totals
    confirm = (min(real['before'],real['after'],real['local_fit'])>0 and
               real['before']+real['after']>decoy['before']+decoy['after'])
    print('Local confirmation',confirm)


if __name__ == '__main__':
    main(sys.argv[1:])
