"""Aggregate timing witnesses and sufficient all-position guarantees."""
from collections import Counter
from points import C, E, catalogue, travel
from summaries import panel
from outer import cover, enclosed, guaranteed
from verify import check, simultaneous
from recheck import confirm


def inspect(buoys,delays,points,cells,w):
    first,second = points[w.a],points[w.b]
    counts = Counter(windows=1,margin=int(w.margin))
    if not first or not second:
        counts['missing_A'] += int(not first)
        counts['missing_B'] += int(not second)
        counts['missing_either'] += 1
        return counts
    counts['fitted'] += 1
    safe = guaranteed(cells[w.a],cells[w.b])
    counts['safe'] += int(safe)
    if safe:
        confirm(buoys,delays[w.a],delays[w.b])
    a = first[0][1]
    ref = buoys[0]
    pair = delays[w.a],delays[w.b]
    arrivals = [(travel(a,b,ref),cost,b) for cost,b in second]
    for ms,e in [('2.5',E),('1.0',C//1000),('0.5',C//2000)]:
        if max(first[0][0],second[0][0])>e**2:
            continue
        counts['fit_'+ms] += 1
        options = [z for z in arrivals if z[1]<=e**2]
        low,_,p = min(options)
        high,_,q = max(options)
        early,late = low[1]<=4*C,high[0]>4*C
        if ms=='2.5':
            counts['pass_witness'] += int(early)
            counts['fail_witness'] += int(late)
            assert not safe or (early and not late)
        if early:
            check(buoys,pair,e,a,p,4*C,True)
        if late:
            check(buoys,pair,e,a,q,4*C,False)
        if early and late:
            counts['ambiguous_'+ms] += 1
            if ms=='2.5':
                counts['ambiguous_in_margin'] += int(w.margin)
                if low[1]<=7*C//2 and high[0]>9*C//2:
                    check(buoys,pair,e,a,p,7*C//2,True)
                    check(buoys,pair,e,a,q,9*C//2,False)
                    counts['spans_full_second'] += 1
    return counts


def audit(rows,history=None):
    dates = set()
    counts = [Counter(),Counter()]
    at = [Counter(),Counter()]
    shared = [Counter(),Counter()]
    for group,t,buoys,delays,block in rows:
        day = group[1]
        dates.add(day)
        points = {k:catalogue(buoys,v) for k,v in delays.items()}
        cells = {k:cover(buoys,v) for k,v in delays.items()}
        for k,options in points.items():
            if options:
                assert enclosed(options[0][1],buoys[0],cells[k])
        changes = [[],[]]
        previous = set()
        for w in block:
            report = inspect(buoys,delays,points,cells,w)
            idx = int(w.accepted)
            counts[idx].update(report)
            if report['ambiguous_2.5']:
                previous.add(w)
                at[idx][day] += 1
                shared[idx][group,w.a,w.b] += 1
                changes[idx].append((w.a,w.b))
        for idx in (0,1):
            counts[idx]['simultaneous'] += simultaneous(changes[idx])
        if history:
            history.add(group,t,buoys,delays,points,block,previous)
    for i,label in ((1,'Gate passed'),(0,'Other windows')):
        ordered = sorted((at[i][x] for x in dates),reverse=True)
        s = shared[i]
        print(label,dict(sorted(counts[i].items())))
        print('  Ambiguous by date, largest first',ordered)
        print('  Ambiguous after one date omitted',sum(ordered)-max(ordered),sum(ordered)-min(ordered))
        print('  Segments, pairs within segments, largest pair count',
              len({g for g,a,b in s}),len(s),max(s.values(),default=0))


def main(root,directory=None):
    rows = list(panel(root))
    histories = None
    if directory:
        from navigation import Archive
        from history import History, artificial
        artificial()
        histories = History(Archive(root,directory,rows))
    audit(rows,histories)
    if histories:
        histories.report()
