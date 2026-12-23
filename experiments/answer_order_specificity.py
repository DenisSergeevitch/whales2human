"""What can distinguish a response to direction from any response to a cue?"""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import chain, combinations, product
from math import comb, sqrt
from pathlib import Path
import runpy
import sys


source = Path(__file__).with_name('answer_order.py')
if not __debug__ or source.is_symlink() or sha256(source.read_bytes()).hexdigest()!=(
        'e57565a5b4bbff0afc0ced66f22b4fae925d8678d7c9934190a9e6905bff31d1'):
    raise ValueError('Check flags and companion script')
api = runpy.run_path(str(source))


def widths(n,p,a,b):
    # k = number of positive responses facing either cue. Maximize the width
    # over all feasible k. Never calculate k for the recorded assignments.
    assert 0<=p<=n and 0<=a<=a+b<=n
    return 2*min(a,b,p,n-p)


def check():
    for n in range(1,10):
        for p in range(n+1):
            for a in range(n+1):
                for b in range(n-a+1):
                    by_k = defaultdict(list)
                    for choices in combinations(range(n),p):
                        k = sum(j<a+b for j in choices)
                        s = sum(j<a for j in choices)+sum(j not in choices for j in range(a,a+b))
                        by_k[k].append(s)
                    assert max(max(v)-min(v) for v in by_k.values())==widths(n,p,a,b)
                    for k,v in by_k.items():
                        assert max(v)-min(v)==2*min(a,b,k,a+b-k)
                    looser = list(chain.from_iterable(by_k.values()))
                    assert max(looser)-min(looser)==sum(min(z,n-z,p,n-p) for z in (a,b))
    print('all compositions up to length nine verified')


def groupings(data,tag,mode):
    groups,disputed = data
    grouped = []
    for key,calls in sorted(groups.items()):
        if key[0]!=tag:
            continue
        rows,_ = api['enrol'](({key:calls},disputed),tag,mode)
        if rows:
            grouped.append(rows)
    runs = list(chain.from_iterable(grouped))
    recs = [list(chain.from_iterable(g)) for g in grouped]
    day = [list(chain.from_iterable(runs))] if runs else []
    return runs,recs,day


def summarize(groups):
    total = better = mixed = 0
    for g in groups:
        a,b = (sum(x.cue==u for x in g) for u in (1,-1))
        n,p = len(g),sum(x.bit for x in g)
        v = widths(n,p,a,b)
        total += v
        mixed += v>0
        # Permit at most one A direction to be wrong, keeping membership fixed.
        if a:
            better = max(better,widths(n,p,a-1,b+1)-v)
        if b:
            better = max(better,widths(n,p,a+1,b-1)-v)
    return total,better,mixed


def within_day(runs):
    # Post hoc. Hold B totals by run but fix the number responding
    # positively at any eligible cue only across the day. Score range
    # before knowing that total, by convolution of possible allocations.
    cur = {0:(0,0)}
    for g in runs:
        n,p = len(g),sum(x.bit for x in g)
        a,b = (sum(x.cue==u for x in g) for u in (1,-1))
        nxt = {}
        for k in range(max(0,p-(n-a-b)),min(a+b,p)+1):
            # Agreements = b-k+2j with j positives at positive cues.
            lo,hi = b-k+2*max(k-b,0),b-k+2*min(k,a)
            for before,(left,right) in cur.items():
                key = before+k
                pair = left+lo,right+hi
                u,v = nxt.get(key,pair)
                nxt[key] = min(u,pair[0]),max(v,pair[1])
        cur = nxt
    return max(hi-lo for lo,hi in cur.values())


def credit_test(data):
    # A hypothetical gap swap could create a new attribution conflict with
    # another tag. Lock every such B against the other tags' original marks.
    groups,disputed = data
    by_day = defaultdict(list)
    for calls in groups.values():
        for x in calls:
            if x.wearer and x.complete:
                by_day[x.tag[:3],x.n].append(x)
    extra = set()
    for calls in by_day.values():
        for b in calls:
            if b.line in disputed:
                continue
            swapped = b.gaps[1::-1]+b.gaps[2:]
            if any(q.tag!=b.tag and all(abs(x-y)<=2*api['MS'] for x,y in zip(swapped,q.gaps))
                   for q in calls):
                extra.add(b.line)
    print('additional guarded rows by tag',
          sorted(Counter(x.tag for g in groups.values() for x in g if x.line in extra).items()))
    for panel in ('TRAIN','LATE','ALT'):
        for mode in ('plan','loose'):
            before,after = [],[]
            for tag in api[panel]:
                for key,calls in sorted(groups.items()):
                    if key[0]!=tag:
                        continue
                    guard = {x.time for x in calls if x.line in extra}
                    runs,_ = api['enrol'](({key:calls},disputed),tag,mode)
                    for g in runs:
                        d = api['design'](g,mode)
                        before.append(api['calibrated'](d)[0])
                        d.pins = tuple(x.bit if x.time in guard else v for x,v in zip(g,d.pins))
                        after.append(api['calibrated'](d)[0])
            h,j = api['combine'](before),api['combine'](after)
            print('credit guard',panel,mode,sum(h.values()),sum(j.values()),
                  api['span'](j),round(float(api['power'](j,2)),8))


def sensitivities(root):
    data = api['records'](root)
    credit_test(data)
    late,alt = api['LATE'],api['ALT']
    views = [api['TRAIN'],late,[alt[0]]+late[1:],late[:2]+alt[2:],alt]
    print('grouping, width, with up to one cue error, useful strata, useful dates')
    for mode in ('plan','sizes','tight'):
        tables = {t:groupings(data,t,mode) for t in sorted(set(chain.from_iterable(views)))}
        for tags in views:
            print(mode,tags[0],tags[2])
            print('run totals with daily cue margin',sum(within_day(tables[t][0]) for t in tags))
            for i,key in enumerate(('run','REC','date')):
                if key=='REC':
                    offers = [tuple(sum(x.cue==u for x in g) for u in (-1,1))
                              for t in tags for g in tables[t][i] if any(x.cue for x in g)]
                    print('REC with cue, with both signs, cue count, sizes',len(offers),
                          sum(min(pair)>0 for pair in offers),sum(map(sum,offers)),
                          sorted(map(sum,offers)))
                stats = [summarize(tables[t][i]) for t in tags]
                total = sum(v for v,_,_ in stats)
                print(key,total,total+max(m for _,m,_ in stats),
                      sum(c for _,_,c in stats),[t for t,(v,_,_) in zip(tags,stats) if v])


def feedback():
    # Synthetic sequence. Both A signs are chosen by earlier B bits only.
    groups = defaultdict(list)
    for bits in product(range(2),repeat=4):
        trans = tuple(sorted(Counter(zip(bits,bits[1:])).items()))
        groups[bits[0],bits[-1],trans].append(bits)
    count = 0
    for options in groups.values():
        for path in options:
            cue = (1-path[0],1-path[1])
            def match(bits):
                return sum(a==b for a,b in zip(cue,bits[1:3]))
            mass = Fraction(sum(match(u)>=match(path) for u in options),len(options))
            assert mass in (1,Fraction(1,2))
            count += mass<1
    assert count==2
    for n in (40,80):
        risk = sum(comb(n,k)*Fraction(7**(n-k),8**n)*min(1,Fraction(2**k,20))
                   for k in range(n+1))
        print('independent synthetic chains, rejection rate',n,float(risk))


def reverse_copy():
    # Synthetic schedules only. A echoes B's last sign, B ignores A.
    paths = [tuple(int(j in (i,i+1)) for j in range(20)) for i in range(1,18)]
    rows = []
    for path in paths:
        assert Counter(zip(path,path[1:]))=={(0,0):16,(0,1):1,(1,1):1,(1,0):1}
        def score(v):
            return sum(a==b for a,b in zip(path[:-1],v[1:]))
        assert score(path)==17
        rows.append(Counter(score(v) for v in paths))
    def total(hist):
        return sum(mult for key,mult in hist.items() if key[0]>=51)
    trials = Counter()
    for triple in product(rows,repeat=3):
        mass = api['combine']([{(v,0):w for v,w in h.items()} for h in triple])
        assert sum(mass.values())==17**3
        trials[total(mass)] += 1
    assert max(trials)==237
    print('synthetic reverse copying, number of cases and highest tail',
          sum(trials.values()),Fraction(max(trials),17**3))


def sequential():
    # Product lower bound on affinity under a conditional odds envelope.
    c = 2*2**.25/(1+sqrt(2))
    def upper(n):
        rho = c**n
        if rho<sqrt(.05):
            return 1.
        return (sqrt(.05)*rho+sqrt(.95*(1-rho*rho)))**2
    for n in (13,14,30,31):
        print('conditional odds, opportunities, upper power',n,upper(n))
    assert upper(30)<.8<upper(31)


if __name__=='__main__':
    check()
    feedback()
    reverse_copy()
    sequential()
    sensitivities(Path(sys.argv[1]))
