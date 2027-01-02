"""Test one fixed point against every arrival used in its median."""
from collections import Counter
from decimal import Decimal as D, localcontext
from points import S, C, UNIT, lower, norm2, sub, travel
from verify import check, simultaneous


LEVELS = (('1.0',C//1000),('0.5',C//2000),('3.0',3*C//1000))


def offsets(pos,rows,stop=None):
    """Prefix lower and current upper endpoints, before timing allowances."""
    bounds = []
    left = None
    for marks in rows:
        center = [t-lower(norm2(sub(pos,p))) for t,p in marks]
        left = max(center) if left is None else max(left,max(center))
        right = min(center)-UNIT
        if stop is not None and left-right>=stop:
            return []
        bounds.append((left,right))
    return bounds


def fit_cost(pos,rows):
    limit = 2*LEVELS[-1][1]
    bounds = offsets(pos,rows,limit)
    return max((l-u for l,u in bounds),default=limit)


def certify(pos,rows,e):
    bounds = offsets(pos,rows)
    slack = min(u-l for l,u in bounds)+2*e
    assert slack>0
    # Multiply emission distances by n+1 to keep the arithmetic integral.
    n = len(rows)+1
    sent = [(left-e)*n+j*slack for j,(left,_) in enumerate(bounds,1)]
    assert all(t<u for t,u in zip(sent,sent[1:]))
    with localcontext() as ctx:
        ctx.prec = 85
        for t,marks in zip(sent,rows):
            for obs,p in marks:
                sq = norm2(sub(pos,p))*n*n
                assert max(0,(obs-e)*n-t)**2<=sq<=((obs+e)*n-t)**2
                assert (obs+e)*n>=t
                r = sum((D(x)-D(y))**2 for x,y in zip(p,pos)).sqrt()
                assert abs(D(obs)-r-D(t)/n)<D(e)


def observe(buoys,d,filtered,histories,w,e):
    count = Counter(available=1,margin=int(w.margin))
    first,second = filtered[w.a],filtered[w.b]
    if not first or not second:
        return count
    count['fitted'] += 1
    a = first[0][1]
    options = [(travel(a,b,buoys[0]),b) for _,b in second]
    low,p = min(options)
    high,q = max(options)
    early,late = low[1]<=4*C,high[0]>4*C
    count['pass_witness'] += int(early)
    count['fail_witness'] += int(late)
    certify(a,histories[w.a],e)
    for ok,b,side in ((early,p,True),(late,q,False)):
        if ok:
            certify(b,histories[w.b],e)
            check(buoys,(d[w.a],d[w.b]),C//400,a,b,4*C,side)
    if early and late:
        count['ambiguous'] += 1
        count['ambiguous_in_margin'] += int(w.margin)
        if low[1]<=7*C//2 and high[0]>9*C//2:
            count['spans_full_second'] += 1
    return count


class History:
    def __init__(self,archive):
        self.archive = archive
        self.dates = set()
        self.slices = 0
        self.results = {(ok,k):(Counter(),Counter(),Counter()) for ok in (0,1) for k,e in LEVELS}

    def add(self,g,t,buoys,d,points,block,previous):
        self.dates.add(g[1])
        histories = self.archive.histories(g,t,buoys,d)
        if histories is None:
            return
        self.slices += 1
        passes = {k:[(fit_cost(x,histories[k]),score,x) for score,x in items]
                  for k,items in points.items()}
        for name,e in LEVELS:
            filtered = {k:[(score,x) for cost,score,x in items if cost<2*e]
                        for k,items in passes.items()}
            changes = [[],[]]
            for w in block:
                total,by_day,groups = self.results[w.accepted,name]
                outcome = observe(buoys,d,filtered,histories,w,e)
                total.update(outcome)
                if outcome['ambiguous']:
                    total['in_original_ambiguities'] += int(w in previous)
                    by_day[g[1]] += 1
                    groups[g,w.a,w.b] += 1
                    changes[w.accepted].append((w.a,w.b))
            for i,edges in enumerate(changes):
                self.results[i,name][0]['simultaneous'] += simultaneous(edges)

    def report(self):
        print('Timing snapshots checked against navigation',self.slices)
        for i,label in ((1,'Gate passed'),(0,'Other windows')):
            for name,e in LEVELS:
                count,by_day,groups = self.results[i,name]
                counts = sorted((by_day[q] for q in self.dates),reverse=True)
                print(label,'history tolerance',name,'ms',dict(sorted(count.items())))
                print('  Ambiguous by date and after dropping a date',counts,
                      sum(counts)-max(counts),sum(counts)-min(counts))
                print('  Segments, directed pairs, largest group',len({g for g,a,b in groups}),
                      len(groups),max(groups.values(),default=0))


def artificial():
    from artificial import at
    p = at(0,0,-150)
    receivers = at(0,100),at(-120,0),at(130,20),at(0,-29)
    def marks(t):
        return [(C*t+lower(norm2(sub(p,b))),b) for b in receivers]
    rows = [marks(t) for t in range(7)]
    assert fit_cost(p,rows)<C//1000
    certify(p,rows,C//2000)
    assert fit_cost(p,rows[::-1])>=2*LEVELS[-1][1]
    bad = [row.copy() for row in rows]
    bad[1][1] = (bad[1][1][0],at(-120,0,-80))
    assert fit_cost(p,bad)>=2*LEVELS[-1][1]
    print('Synthetic stationary pulse sequence, displaced buoy and reversed order passed')
