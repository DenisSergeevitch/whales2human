"""Recount at each possible return using sorted event times. Read scorer logs."""
from bisect import bisect_right
from collections import Counter, defaultdict
from itertools import combinations, groupby
from math import exp, log, log1p
from pathlib import Path
from statistics import mean
import sys

from .matched_returns import inputs


def independent(rows):
    # Share input decoding and section names only. Rebuild both conflict screens.
    marked = set()
    tags = sorted({x.tag for x in rows})
    for x, y in combinations(rows, 2):
        if not (x.b or y.b) or x.tag==y.tag or len(x.times)!=len(y.times) or len(x.times)<2:
            continue
        if all(abs((b-a)-(v-u))<=2_000_000 for a,b,u,v in
               zip(x.times, x.times[1:], y.times, y.times[1:])):
            marked.update([(x.rec,x.line),(y.rec,y.line)])
    main = max(tags, key=lambda a:sum(r.tag==a and r.b for r in rows))
    for rec, it in groupby(sorted(rows, key=lambda a:(a.rec,a.times[0],a.line)), lambda a:a.rec):
        block = list(it)
        if rec.startswith(('sw140b_Coda_27','sw143a_Coda_8')):
            continue
        if not rec.startswith(('sw140','sw143')) and block[0].tag!=main:
            continue
        bad = {a.line for a in block if a.bad or (a.rec,a.line) in marked}
        pulses = sorted((t, a.b, a.line) for a in block for t in a.times)
        for k, (t, role, i) in enumerate(pulses):
            j = k-1
            while j>=0 and t-pulses[j][0]<=2_000_000:
                if pulses[j][1]!=role:
                    bad.update((i,pulses[j][2]))
                j -= 1
        b = [v for v in block if v.b]
        own = [t for t, role, _ in pulses if role]
        releases = [sorted(v.times[1]+100_000_000 for v in block if not v.b and
                           len(v.times)>1 and (v.line in bad)==flag) for flag in (False,True)]

        def seen(values, stop, width):
            return bisect_right(values, stop)>bisect_right(values, stop-width)

        def at(index, tick):
            half = 500_000_000
            p, q, z = b[index-1:index+2]
            if bad & {p.line, q.line, z.line}:
                return
            now = q.times[0]+tick*half
            if seen(releases[1], now, 4*half):
                return
            estimate = 2*q.times[0]-p.times[0]
            key = (now-half//2 <= estimate <= now+3*half//2,
                   seen(own, now, half//2), seen(releases[0], now, 4*half))
            base = 2**(int(key[0])-int(key[1]))*1.5**key[2]
            w = tuple(base*1.5**seen(releases[0], now+j*half, half) for j in [0,-1,1])
            return key, (base, *w)

        ranges = {i:(b[i+1].times[0]-b[i].times[0]-1)//500_000_000
                  for i in range(1,len(b)-1)}
        for i,k in ranges.items():
            if k not in range(1,20) or not (left := at(i,k)):
                continue
            for j,h in ranges.items():
                if h>k and (right := at(j,k)):
                    yield (rec,k,b[i].line,b[i+1].line,b[j].line,b[j+1].line,
                           int(left[0]==right[0]),*left[1],*right[1])


def audit(source, log):
    expected = {(day,*r) for day,rows in source.items() for r in independent(rows)}
    matches = defaultdict(list)
    for line in log.read_text().splitlines():
        p = line.split()
        if p[0]=='all':
            panel = list(map(float,p[1:]))
        if p[0]!='pair':
            continue
        numbers = tuple(map(float,p[9:]))
        expected.remove((p[1],p[2],*map(int,p[3:9]),*numbers))
        a,b = numbers[:4], numbers[4:]
        changes = [log1p(y/x) for x,y in zip(a,b)]
        direction = int(a[1]>a[0])-int(b[1]>b[0])
        matches[p[1],p[2],p[4]].append((b[0]/a[0],direction,changes,p[8]=='1'))
    assert not expected
    days = Counter(row[0] for row in matches)
    rates = Counter()
    pairs = []
    tight = defaultdict(list)
    hit_count = equal_count = tight_count = 0
    values = [0.]*4
    for (day,rec,line), group in matches.items():
        hit_count += any(d for _,d,_,_ in group)
        equal_count += any(d and same for _,d,_,same in group)
        if sub := [v[0]-v[1] for _,_,v,same in group if same]:
            tight[day].append(mean(sub))
            tight_count += 1
        w = 1/(len(days)*days[day]*len(group))
        for ratio, d, loss, same in group:
            rates[ratio,d] += w
            pairs.append(loss[0]-loss[1])
            for i,v in enumerate(loss):
                values[i] += v*w
    base,cue,older,future = values
    restricted = mean(mean(g) for g in tight.values())
    checks = [len(days),len(matches),hit_count,len(days_with_contrast(matches)),
              base,cue,base-cue,base-older,base-future,tight_count,restricted]
    assert max(abs(x-y) for x,y in zip(checks,panel))<1e-10
    print('verified', log.name, len(pairs), len(matches), hit_count, equal_count,
          sum(x>0 for x in pairs),sum(x<0 for x in pairs),mean(pairs))
    sensitivity(matches, days)
    return rates


def sensitivity(matches, days):
    """Post hoc. Keep each hit and its controls together, including ties."""
    whole = expected = 0.
    by_day = Counter()
    cued_hits = 0
    for (day, rec, line), group in matches.items():
        by_day[day] += len(group)
        cued_hits += any(d > 0 for _, d, *_ in group)
        weight = 1/(len(days)*days[day])
        # Normalize both sets of weights to 1 for the observed hit.
        base = [1.] + [r for r, *_ in group]
        cue = [1.] + [r*1.5**(-d) for r, d, *_ in group]
        whole += weight*log(sum(base)/sum(cue))
        if base == cue:
            continue
        # If the updated weights were true, let each member be the hit
        # in turn and score it against every other member as in the plan.
        total = sum(cue)
        for b, c in zip(base, cue):
            gain = sum(log1p(x/b)-log1p(y/c) for x, y in zip(base, cue))
            # The self term is zero. Only the other members count.
            expected += weight*(c/total)*gain/len(group)
    day, count = by_day.most_common(1)[0]
    print('sensitivity', day, count, cued_hits, whole, expected)


def days_with_contrast(matches):
    return {key[0] for key,group in matches.items() if any(d for _,d,_,_ in group)}


def profile(rates):
    # z is log multiplier. The score gain is concave in z.
    def gain(z):
        return sum(w*(log1p(r)-log1p(r*exp(-d*z))) for (r,d), w in rates.items())

    def slope(z):
        return sum(w*d/(1+exp(d*z)/r) for (r,d),w in rates.items())

    assert any(d<0 for r,d in rates)
    lo, hi = 0., 1.
    while slope(hi)>0:
        hi *= 2
    b = hi
    for _ in range(70):
        m = (lo+hi)/2
        if slope(m)>0:
            lo = m
        else:
            hi = m
    # Search by direct probability on the bounded multiplier interval.
    x,y = 1.,exp(b)

    def loss(k):
        return -sum(w*log(1/(1+r/k**d)) for (r,d),w in rates.items())

    for _ in range(90):
        l = (2*x+y)/3
        r = (x+2*y)/3
        if loss(l)<loss(r):
            y = r
        else:
            x = l
    assert abs(gain(lo)-(loss(1)-loss(x)))<1e-10
    print('optimum',exp(lo),gain(lo),slope(0))


if __name__ == '__main__':
    root, panel, mode, path = sys.argv[1:]
    rates = audit(inputs(Path(root),panel,mode), Path(path))
    profile(rates)
