"""Reconstruct masked links and test individual calls against a substitute."""
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal as D, InvalidOperation
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import sys

DATES = {'sw119': '2014-04-29', 'sw090': '2015-03-31', 'sw091': '2015-04-01'}
BAD = {'sw119b': (D('1019.2'), D('1023.2')), 'sw091a': (D(6432), D(6432))}
LIMIT = D('.002')


@dataclass(frozen=True)
class Call:
    line: int
    rec: str
    start: D
    gaps: tuple
    middle: D

    @property
    def end(self):
        return self.start + sum(self.gaps)

    def clear(self, end):
        bad = BAD.get(self.rec[:6])
        return not bad or self.start > bad[1] or end < bad[0]


def load(path):
    if sha256(path.read_bytes()).hexdigest() != '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2':
        raise ValueError('S01 digest')
    groups = defaultdict(list)
    with path.open(encoding='utf-8-sig') as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            rec = row['REC'].strip()
            if rec[:5] not in DATES or rec[5:6] not in ('a', 'b'):
                continue
            try:
                n, t = D(row['nClicks']), D(row['TsTo'])
                if not (t.is_finite() and n.is_finite() and n == int(n) and 5 <= n <= 29):
                    continue
                g = [D(row['ICI'+str(j)]) for j in range(1, int(n))]
                if not all(x.is_finite() and x > 0 for x in g):
                    continue
            except InvalidOperation:
                continue
            d = (g[1]-g[2])/2
            if n == 5:
                g[1] = g[2] = (g[1]+g[2])/2
            groups[rec[:6]].append(Call(i, rec, t, tuple(g), d))
    return groups


def distance(a, b):
    return max(abs(x-y) for x,y in zip(a.gaps, b.gaps))


def unique(edges):
    counts = Counter(c.line for edge in edges for c in edge)
    return [(a,b) for a,b in edges if counts[a.line] == counts[b.line] == 1]


def clock(a, b, refs):
    votes = defaultdict(list)
    for x,y in refs:
        if x.line != a.line and y.line != b.line:
            votes[round(y.start-x.start)].append((x,y))
    top = max(map(len, votes.values()), default=0)
    modes = [v for v in votes.values() if len(v) == top]
    if top < 5 or len(modes) != 1:
        return False
    refs = unique(modes[0])
    lags = []
    for sign in (-1, 1):
        pool = [(x,y) for x,y in refs if 0 < sign*(x.start-a.start) <= 180]
        if not pool:
            return False
        x,y = min(pool, key=lambda pair: (abs(pair[0].start-a.start), pair[0].line))
        if x.rec != a.rec or y.rec != b.rec or not 0 < sign*(y.start-b.start) <= 180:
            return False
        for c,r in [(a,x), (b,y)]:
            first,last = (c,r) if sign == 1 else (r,c)
            if not first.clear(last.start):
                return False
        lags.append(y.start-x.start)
    return (abs(lags[1]-lags[0]) <= D('.15') and
            abs(b.start-a.start-sum(lags)/2) <= D('.25'))


def links(left, right):
    refs, targets = [], []
    for a in left:
        for b in right:
            if len(a.gaps) != len(b.gaps):
                continue
            if distance(a,b) <= LIMIT and a.clear(a.end) and b.clear(b.end):
                refs.append((a,b))
            if len(a.gaps) == 4 and max(abs(a.gaps[j]-b.gaps[j]) for j in (0,-1)) <= LIMIT:
                targets.append((a,b))
    passed = [(a,b) for a,b in targets if clock(a,b,refs)]
    return [(a,b) for a,b in unique(passed) if a.clear(a.end) and b.clear(b.end)]


def select(links):
    edges = []
    for u,v in combinations(sorted(links, key=lambda z: z[0].start), 2):
        if any(a.rec != b.rec or a.end >= b.start for a,b in zip(u,v)):
            continue
        dist = max(distance(a,b) for a,b in zip(u,v))
        if dist <= D('.010'):
            edges.append((dist,u[0].line,v[0].line,u,v))
    used = set()
    for dist,i,j,u,v in sorted(edges):
        if i not in used and j not in used:
            used.update([i,j])
            yield u,v,dist


def panel(path):
    rows = load(path)
    output = {}
    for stem, expected in zip(DATES, [(60,12), (140,36), (46,20)]):
        day = DATES[stem]
        paired = links(rows[stem+'a'], rows[stem+'b'])
        chosen = list(select(paired))
        agree = sum((v[0].middle-u[0].middle)*(v[1].middle-u[1].middle)>0 for u,v,_ in chosen)
        print(day, 'links', len(paired), 'comparisons', len(chosen), 'agree', agree)
        if (len(paired),len(chosen)) != expected or agree != expected[1]:
            raise ValueError('Stop for reconciliation with #3447')
        output[day] = chosen
    return output


def choose(scores, gated, veto=None):
    value = min(scores)
    if scores.count(value) > 1 or (gated and value > LIMIT):
        return None
    winner = scores.index(value)
    if veto and veto[winner] > LIMIT:
        return None
    return winner


RULES = ('middle_forced','middle_gate','masked_forced','masked_gate','masked_veto')


def results(query, choices):
    middle = [abs(query.middle-r.middle) for r in choices]
    masked = [distance(query,r) for r in choices]
    return (choose(middle,False), choose(middle,True), choose(masked,False),
            choose(masked,True), choose(masked,True,middle))


def trials(pairs):
    for day, group in pairs.items():
        for i,(u,v,dist) in enumerate(group):
            near = all(b.start-a.start <= 10 for a,b in zip(u,v))
            for order,((a,b),(_,decoy)) in enumerate(((u,v),(v,u))):
                # Correct slot and order are used only for evaluation.
                intact = results(a,[b,decoy])
                reverse = results(a,[decoy,b])
                assert intact == tuple(None if x is None else 1-x for x in reverse)
                absent = results(a,[decoy])
                yield dict(day=day, section=(a.rec,b.rec), pair=(day,i), early=not order,
                           short=near, tight=dist<=LIMIT, intact=intact, absent=absent)


def balanced(values):
    # Mean over dates in each available encounter, then over encounters.
    years = sorted({day[:4] for day in values})
    if not years:
        return ''
    means = []
    for year in years:
        part = [v for k,v in values.items() if k[:4] == year]
        means.append(sum(part)/len(part))
    return sum(means)/len(means)


def support(rows):
    if {r['day'] for r in rows} != set(DATES.values()):
        return False
    for year in ('2014','2015'):
        part = [r for r in rows if r['day'].startswith(year)]
        if len({r['section'] for r in part}) < 2 or len({r['pair'] for r in part}) < 10:
            return False
    return True


def summarize(rows, subset, scope):
    dates = defaultdict(list)
    for r in rows:
        dates[r['day']].append(r)
    for j,rule in enumerate(RULES):
        # The veto thins the same masked forced choices as the masked gate.
        baseline = 0 if j < 2 else 2
        n = len(rows)
        linked = wrong = after = both = both_issued = 0
        expected = Fraction()
        keep,subs = {},{}
        for day,part in dates.items():
            a = [r['intact'][j] for r in part]
            b = [r['absent'][j] for r in part]
            forced = [r['intact'][baseline] for r in part]
            assert all(x is None or x==y for x,y in zip(a,forced))
            accepted = a.count(0)+a.count(1)
            issued = forced.count(0)+forced.count(1)
            if issued:
                expected += Fraction(accepted*forced.count(0),issued)
            linked += a.count(0)
            wrong += a.count(1)
            after += b.count(0)
            both += sum(x==0 and y==0 for x,y in zip(a,b))
            both_issued += sum(x is not None and y==0 for x,y in zip(a,b))
            keep[day] = Fraction(a.count(0),len(a))
            subs[day] = Fraction(b.count(0),len(b))
        yield dict(subset=subset, scope=scope, rule=rule, dates=len(dates),
                   sections=len({r['section'] for r in rows}),
                   comparisons=len({r['pair'] for r in rows}), queries=n,
                   linked=linked, wrong=wrong, held=n-linked-wrong,
                   substitute=after, absent_held=n-after,
                   linked_and_substitute=both, neither_success_nor_substitute=n-linked-after+both,
                   both_issued=both_issued, both_held=n-linked-wrong-after+both_issued,
                   random_linked=expected, random_wrong=linked+wrong-expected,
                   random_absent_wrong=after,
                   linked_rate=balanced(keep), substitute_rate=balanced(subs),
                   contrast=balanced(keep)-balanced(subs) if n else '',
                   meets_full_floor=int(support(rows)))


def aggregates(rows):
    tests = {'all':lambda r:True, 'within10s':lambda r:r['short'],
             'over10s':lambda r:not r['short'], 'within2ms':lambda r:r['tight'],
             'earlier':lambda r:r['early'], 'later':lambda r:not r['early']}
    for subset, criterion in tests.items():
        part = [r for r in rows if criterion(r)]
        yield from summarize(part,subset,'all')
        for d in DATES.values():
            yield from summarize([r for r in part if r['day']==d],subset,d)
        for year in ('2014','2015'):
            yield from summarize([r for r in part if not r['day'].startswith(year)],
                                 subset,'omit_'+year)
        if subset=='all':
            for i,key in enumerate(sorted({r['section'] for r in rows}),1):
                yield from summarize([r for r in rows if r['section']!=key],
                                     subset,'omit_section_%02d'%i)


def main(path):
    rows = list(trials(panel(path)))
    if not support(rows):
        raise ValueError('Insufficient support')
    out = list(aggregates(rows))
    verdict = True
    for year in ('2014','2015'):
        contrast = {r['rule']:r['contrast'] for r in out
                    if r['subset']=='all' and r['scope']=='omit_'+year}
        verdict &= contrast['middle_gate'] > max(0,contrast['masked_gate'])
    print('Planned comparison:', 'pass' if verdict else 'fail')
    with Path(__file__).with_name('id-midordercheck.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(out[0]), lineterminator='\n')
        writer.writeheader()
        for row in out:
            fmt = {k:format(float(v),'.6f') if isinstance(v,Fraction) else v for k,v in row.items()}
            writer.writerow(fmt)
            if row['subset']=='all' and not row['scope'].startswith('omit_section'):
                print(*(fmt[k] for k in ('scope','rule','linked','wrong','held','substitute',
                                         'absent_held','contrast')))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
