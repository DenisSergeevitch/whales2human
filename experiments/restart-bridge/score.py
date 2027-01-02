"""One fixed forecast and an opportunity-by-opportunity measurement check."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from inputs import ref, load, OFF, PAIRS, TAGS, NOR


def spans(clicks):
    start = 0
    out = []
    for i in range(1, len(clicks)+1):
        if i == len(clicks) or not 200 <= clicks[i]-clicks[i-1] <= 2000:
            if i-start >= 5:
                out.append(ref.Span(clicks[start], clicks[i-1], start, i-1))
            start = i
    return out


def shared(x, y):
    def runs(z):
        for i in range(len(z)-4):
            gaps = [b-a for a, b in zip(z[i:i+4], z[i+1:i+5])]
            if min(gaps) >= 200 and max(gaps) <= 2000:
                yield z[i], gaps
    right = list(runs(y))
    keys = [t for t, _ in right]
    for t, gaps in runs(x):
        for _, other in right[bisect_left(keys,t-3000):bisect_right(keys,t+3000)]:
            if all(abs(a-b) < 2 for a, b in zip(gaps, other)):
                return True
    return False


def prefix(r, times):
    # Re-detect spans with all post-issue clicks removed, including from B.
    t = r['issue_ms']
    q = t-80000
    a, b = [v[:bisect_right(v, t)] for v in (times[r['a']], times[r['b']])]
    left, right = spans(a), spans(b)
    state, prev, _ = ref.classify_risk(left, [s.start for s in left], q)
    assert state == r['sound'] and (q-prev.end)/1000 == r['c'][10]
    assert tuple(r['h'][4:]) == ref.own_rc_context(right, [s.start for s in right], q)
    return shared(a[bisect_left(a,t-180000):], b[bisect_left(b,t-180000):])


def cases(group, pair, times, depth, cut, train, veto=True, detail=False):
    ref.GROUPS[group] = pair
    source = ({k: spans(times[k]) for k in pair}, depth, cut)
    rows = ref.collect_group(source, group, 0, True)
    flags = {r['key']: prefix(r, times) for r in rows['issued']}
    keep = [r for r in rows['scored'] if not (veto and flags[r['key']])]
    if detail:
        for tag in pair:
            def pick(seq):
                return [r for r in seq if r['b']==tag]
            issued, measured, saved = map(pick, (rows['issued'], rows['scored'], keep))
            print('  to', tag, 'in', group, 'boundaries', rows['flows'][tag]['B_boundaries'],
                  'issued', len(issued), 'missing', len(issued)-len(measured),
                  'missing R',sum(r['sound']=='restart' and r['y'] is None for r in issued),
                  'removed', len(measured)-len(saved), 'R/P',
                  sum(r['sound']=='restart' for r in saved),
                  sum(r['sound']=='continued' for r in saved))
    stats = (len(rows['issued']), len(rows['issued'])-len(rows['scored']),
             len(rows['scored'])-len(keep))
    return ref.score_rows(keep, train), stats


def summary(label, ev, counts=None):
    if counts is not None:
        print(label, 'issued/missing/veto', *counts)
    bydate = defaultdict(lambda: defaultdict(list))
    for z in ev:
        r = z['row']
        bydate[r['a'][:-1]][(r['a'],r['b'])].append(z)
    if not ev:
        print(label, 'empty')
        return {}
    def metric(m):
        return mean(mean(mean(z['losses'][m] for z in seq) for seq in day.values())
                    for day in bydate.values())
    loss = {m: metric(m) for m in ref.MODELS}
    loss['gain'] = loss['C']-loss['F']
    nr = sum(z['sound']=='restart' for z in ev)
    flip = sum((z['p']['C']>=.5)!=(z['p']['F']>=.5) for z in ev)
    print(label, 'dates/dirs', len(bydate), sum(map(len,bydate.values())),
          'R/P/flip', nr,len(ev)-nr,flip,
          ' '.join(f'{m}={x:.8f}' for m,x in loss.items()))
    return dict(loss, dates=len(bydate), nr=nr, np=len(ev)-nr, flip=flip)


def measure(gold, auto):
    def group(ev):
        return {z['key']: ('R' if z['sound']=='restart' else 'P') for z in ev}
    a, b = group(gold), group(auto)
    counts = Counter((a.get(k,'-'), b.get(k,'-')) for k in a.keys()|b.keys())
    print('  ref x list R/P/-', ' | '.join(' '.join(str(counts[i,j]) for j in 'RP-')
                                          for i in 'RP-'))
    good = True
    for v in 'RP':
        n, m = list(a.values()).count(v), list(b.values()).count(v)
        hits = counts[v,v]
        print(' ',v,'hits/ref/list',hits,n,m)
        good &= min(n,m)>0 and 5*hits >= 4*max(n,m)
    return good


def panel(raw, clicks, train, phase, shift, veto=True, detail=False):
    ev, records = [], []
    for group, pair in PAIRS.items():
        times, depths = {}, {}
        for tag, stress in zip(pair,(0,shift)):
            clock = OFF[tag]+stress*1000
            times[tag] = [clock+x for x in clicks[tag]]
            depths[tag] = []
            for j in range(phase*10, len(raw[tag]), 600):
                t = clock + j*100
                depths[tag].append(ref.DepthRow(t,t,float(raw[tag][j]),j,True))
        scores, stats = cases(group, pair, times, depths, {k:[] for k in pair},
                              train, veto, detail)
        ev.extend(scores)
        records.append(stats)
    return ev, tuple(map(sum,zip(*records)))


def main(folder):
    assert len(spans([0,200,400,600,2600]))==1 and not spans([0,199,399,600,1000])
    x = list(range(0,1001,250))
    assert shared(x, [v+3000 for v in x]) and not shared(x, [v+3001 for v in x])
    assert not shared(x, [0,252,500,750,1000])
    source, _ = ref.load_sources(folder/'Supplementary_data.Rdata')
    train = [r for g in ref.COMP_GROUPS for r in ref.collect_group(source,g,0,True)['scored']]
    assert len(train)==36
    gold = ref.score_rows(ref.collect_group(source,'241',0,True)['scored'],train)
    original = summary('annotated', gold)
    assert len(gold)==11 and round(original['gain'],6)==.024421 and original['nr']==7
    raw, clicks = load(folder)
    for shift, veto in [(0,True),(-1,True),(1,True),(0,False)]:
        times = {k:[x+NOR[k]+shift*1000 for x in clicks[k]] for k in TAGS}
        auto, stats = cases('241', TAGS, times, source[1], source[2], train,
                            veto, shift==0 and veto)
        loss = summary(f'241 shift={shift} veto={veto}',auto,stats)
        ok = measure(gold, auto)
        if shift==0 and veto:
            print('interchangeable', ok and loss.get('gain',0)>0)
    ev, counts = panel(raw, clicks, train, 0, 0, detail=True)
    result = summary('Dominica', ev, counts)
    print('Distinct B measurements',len({(z['b'],z['row']['issue_row']) for z in ev}))
    print('B became deeper/flat',sum(z['y'] for z in ev),sum(z['step']==0 for z in ev))
    dates = sorted({k[:-1] for k in OFF})
    stress = []
    for d in dates:
        subset = [z for z in ev if z['b'][:-1]==d]
        summary(d,subset)
        if subset:
            stress.append(summary('drop '+d,[z for z in ev if z['b'][:-1]!=d]))
    bad = {'sw14_119b','sw15_078c'}
    stress.append(summary('omit suspect tags',
                          [z for z in ev if {z['row']['a'],z['b']}.isdisjoint(bad)]))
    for phase, shift in [(15,0),(30,0),(45,0),(0,-1),(0,1)]:
        stress.append(summary(f'phase={phase} shift={shift}',
                              *panel(raw,clicks,train,phase,shift)))
    summary('no veto', *panel(raw,clicks,train,0,0,False))
    r = result
    candidate = bool(r and min(r['nr'],r['np'])>=10 and r['flip']>=5 and
                     r['dates']>=3 and r['gain']>=.005 and
                     all(r['F'] < r[m] for m in ('H','U','mirror','persistence'))
                     and all(s.get('gain',0)>0 for s in stress))
    print('list candidate',candidate)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
