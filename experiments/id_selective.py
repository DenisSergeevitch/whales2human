"""Chronological open-set catalogue matching. No probability calibration."""
from collections import defaultdict, Counter
from math import log, isfinite
from statistics import median, mean
from pathlib import Path
import sys


def features(gaps):
    if len(gaps) != 4 or not all(isfinite(x) and x > 0 for x in gaps):
        raise ValueError("Four positive finite intervals in seconds required")
    total = sum(gaps)
    return tuple(x/total for x in gaps) + (log(total),)


def center(rows, agg):
    return tuple(map(agg, zip(*rows)))


def parts(x, y):
    return sum(abs(a-b) for a,b in zip(x[:4], y[:4])), abs(x[4]-y[4])


def distance(x, y):
    shape, pace = parts(x, y)
    return shape + .5 * pace


def unique(ranked):
    return ranked[0][1] if ranked[1][0] - ranked[0][0] > 1e-12 else None


def match(query, history, cap=.10, baseline=False):
    """Query gap tuples and {candidate: {prior date: [gap tuples]}}."""
    eligible = {i:days for i,days in history.items() if sum(map(len,days.values())) >= 3}
    if len(query) < 3 or len(eligible) < 2:
        return dict(candidate=None, reason='insufficient support')
    agg = mean if baseline else median
    refs = {i:center([center([features(g) for g in calls], agg)
                      for calls in days.values() if calls], agg) for i,days in eligible.items()}
    calls = [features(g) for g in query]
    q = center(calls, agg)
    if baseline:
        a,b = [unique(sorted((parts(q,y)[k], i) for i,y in refs.items())) for k in (0,1)]
        if a is None or a != b:
            return dict(candidate=None, reason='disagreement')
        return dict(candidate=a, reason='agreement', distance=distance(q,refs[a]))

    def rank(x):
        return sorted((distance(x,y), i) for i,y in refs.items())

    ranked = rank(q)
    d, best = ranked[0]
    second = ranked[1][0]
    votes = sum(unique(rank(x)) == best for x in calls)
    if unique(ranked) is None:
        reason = 'tie'
    elif d > cap:
        reason = 'too distant'
    elif 3*d > 2*second:
        reason = 'ambiguous'
    elif 3*votes < 2*len(calls):
        reason = 'inconsistent calls'
    else:
        reason = 'candidate'
    return dict(candidate=best if reason == 'candidate' else None, reason=reason,
                distance=d, runner_distance=second, votes=votes, calls=len(calls))


def select(path):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from role_from_voice import LABELS, OLD, load
    keys = defaultdict(list)
    for r in load(path):
        g = tuple(r['icis'][:4])
        if r['era'] == OLD and r['type'] in ('1+1+3','5R1') and r['nclicks']==5 and min(g)>0:
            keys[r['date'],g].append(r)
    days = defaultdict(lambda:defaultdict(list))
    for (date,g),rows in keys.items():
        w = rows[0]['idn']
        if len(rows)==1 and w in LABELS:
            _, unit, label, _ = LABELS[w]
            if label and unit == rows[0]['unit_col']:
                days[date][unit,rows[0]['type'],w].append(g)
    return days


def evaluate(days, omit=None, cap=.10, baseline=False):
    library = defaultdict(lambda:defaultdict(dict))
    for date in sorted(days):
        if date == omit:
            continue
        for (u,k,w),xs in sorted(days[date].items()):
            hist = {i:v for i,v in library[u,k].items() if sum(map(len,v.values()))>=3}
            result = match(xs,hist,cap,baseline)
            group = ('short' if len(xs)<3 else 'few' if len(hist)<2 else
                     'return' if w in hist else 'absent')
            yield date,u,k,w,len(xs),group,result
            if group=='return' and len(hist)>=3:
                del hist[w]
                yield date,u,k,w,len(xs),'forced',match(xs,hist,cap,baseline)
        for (u,k,w),xs in days[date].items():
            library[u,k][w][date] = xs


def report(rows, tag, budget=None):
    for group in ('natural','return','absent','forced'):
        g = [r for r in rows if r[5]==group or group=='natural' and r[5] in ('return','absent')]
        calls = [r for r in g if r[6]['candidate'] is not None]
        if budget is not None:
            calls = sorted(calls,key=lambda r:r[6]['distance'])[:budget]
        right = sum(r[3]==r[6]['candidate'] for r in calls)
        print(tag,group,len(g),len({r[0] for r in g}),len({r[1] for r in g}),
              right,len(calls)-right,len(g)-len(calls),
              right/len(calls) if calls else None,len(calls)/len(g) if g else None)
        if budget is not None:
            break


if __name__ == '__main__':
    days = select(Path(sys.argv[1]))
    rows = list(evaluate(days))
    base = list(evaluate(days,baseline=True))
    print('method panel bundles dates units right wrong withheld precision coverage')
    report(rows,'primary')
    report(base,'baseline')
    report(base,'budget',sum(r[5]!='forced' and r[6]['candidate'] is not None for r in rows))
    for cap in (.05,.15):
        report(list(evaluate(days,cap=cap)),cap)
    print(Counter(r[5] for r in rows))
    for r,b in zip(rows,base):
        assert r[:6]==b[:6]
        print('trial',*r[:6],r[6]['candidate'],b[6]['candidate'],r[6]['reason'])
    for date in sorted(days):
        report(list(evaluate(days,omit=date)),date)
