"""#722. Run with python3 -IB linked722.py /path/to/stale_gap.py S01.csv."""
import hashlib
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
import runpy
from statistics import mean, median
import sys
from types import SimpleNamespace


def witness(r, gap):
    """A synthetic gap vector with unchanged onset, count and duration."""
    if r.first == gap:
        return r
    total = sum(r.gaps)
    scale = (total-gap)/(total-r.first)
    tail = [(x*scale).quantize(Decimal('.0001')) for x in r.gaps[1:-1]]
    new = (gap, *tail, total-gap-sum(tail))
    assert min(new) > 0 and len(new) == len(r.gaps) and sum(new) == total
    return r._replace(gaps=new)


def panel(m, events, tags):
    # The cross-tag copy flag is for a separate sensitivity, never primary eligibility.
    groups = m.sample(events, set(), tags)
    cases = [c for rows in groups.values() for c in rows]
    targets = {c.lines[-1] for c in cases}
    assert len(targets) == len(cases)
    fixed = targets & {c.lines[-2] for c in cases}
    assert fixed == targets & {i for c in cases for i in c.lines[:3]}
    by_line = {r.line: r for seq in events.values() for r in seq}
    gaps = {i: r.first for i, r in by_line.items()}
    disagreements = {c.lines[-1] for c in cases if c.long and c.spread}
    print('targets, reused, long disagreements, reused disagreements',
          len(targets), len(fixed), len(disagreements), len(fixed & disagreements))
    changes, history, lift = {}, {}, {}
    daily = defaultdict(list)
    for rows in groups.values():
        share = mean(c.long for c in rows)
        for c in rows:
            p, q, r, i = c.lines
            latest, typical = gaps[r], median([gaps[p], gaps[q], gaps[r]])
            history[i] = c.lines, latest, typical, c.long
            switch = typical if c.long else latest
            # The same choice y=switch maximizes the gain over every rival.
            # Leave answers that already achieve it untouched.
            y = gaps[i]
            best = abs(latest-typical)
            actual = abs(y-(latest if c.long else typical))-abs(y-switch)
            assert actual <= best
            if i not in fixed and actual < best:
                changes[i] = switch
            gain = float(actual if i in fixed else best)
            latest_gain = gain if c.long else 0.
            median_gain = 0. if c.long else gain
            day = c.rec[:6]
            if c.long:
                lift[i] = day, float(best-actual)
            daily[day].append((float(actual) if c.long else 0., float(best) if c.long else 0.,
                               latest_gain, median_gain, gain, (1-share if c.long else share)*gain))
    means = {d: tuple(map(mean, zip(*daily[d]))) for d in tags}
    avg = tuple(map(mean, zip(*means.values())))
    print('date n fixed observed-latest free-latest linked-latest median inverse rotate')
    for d, row in means.items():
        n = sum(by_line[i].rec[:6] == d for i in fixed)
        print(d, len(daily[d]), n, *row)
    print('means', *avg)
    omit = [(avg[2]*len(tags)-v[2])/(len(tags)-1) for v in means.values()]
    print('omit linked-latest', min(omit), max(omit))

    # Check attainability by rerunning the parent's selection and losses.
    new = {k: [witness(r, changes[r.line]) if r.line in changes else r for r in seq]
           for k, seq in events.items()}
    test = m.sample(new, set(), tags)
    first = {r.line: r.first for seq in new.values() for r in seq}
    replay = defaultdict(list)
    assert groups.keys() == test.keys()
    for key, rows in test.items():
        assert [c.lines for c in rows] == [c.lines for c in groups[key]]
        share = mean(c.long for c in rows)
        for c in rows:
            p, q, r, i = c.lines
            assert history[i] == (c.lines, first[r], median([first[p], first[q], first[r]]), c.long)
            loss = m.losses(c, share)
            replay[c.rec[:6]].append([v-loss[0] for v in loss[1:]])
    for d in tags:
        check = list(map(mean, zip(*replay[d])))
        assert max(abs(a-b) for a,b in zip(check, means[d][2:])) < 1e-10
    print('replay OK, changed', len(changes))

    # Post hoc sensitivity. Let one or more copied answers contradict their
    # later use, or force the most influential free answer to remain observed.
    def ranked(ids):
        return sorted(((delta/len(daily[d])/len(tags), i)
                       for i,(d,delta) in lift.items() if i in ids), reverse=True)
    locked, free = ranked(fixed), ranked(targets-fixed)
    for label, items in [('copied', locked), ('free', free)]:
        for v, i in items[:3]:
            lines, last, typical, _ = history[i]
            print(label, lines, 'latest median outcome weight-adjusted lift',
                  last, typical, gaps[i], v)
    print('allow one or two conflicts', avg[2]+locked[0][0], avg[2]+sum(x for x,_ in locked[:2]))
    print('retain largest free / edit it alone', avg[2]-free[0][0], avg[0]+free[0][0])


if __name__ == '__main__':
    source, data = map(Path, sys.argv[1:])
    if hashlib.sha256(source.read_bytes()).hexdigest() != (
            'd40d12076745f2ed0c522d3e7f199d1765f63c42a6afaa49777d4df92a4e63a6'):
        raise ValueError('Expected stale_gap.py at #722 revision 0ad7a994')
    module = SimpleNamespace(**runpy.run_path(str(source)))
    table, _ = module.load(data)
    for dates in (module.EARLY, module.LATE):
        panel(module, table, dates)
