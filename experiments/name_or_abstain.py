"""Chronological catalogue challenge for S01, using only earlier reference days."""
from collections import Counter, defaultdict
from math import log
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from role_from_voice import LABELS, OLD, load


def select(path):
    keys = defaultdict(list)
    for r in load(path):
        gaps = tuple(r['icis'][:4])
        if (r['era'] == OLD and r['type'] in ('1+1+3', '5R1')
                and r['nclicks'] == 5 and min(gaps) > 0):
            keys[r['date'], gaps].append(r)
    days = defaultdict(lambda: defaultdict(list))
    for (date, gaps), rows in keys.items():
        w = rows[0]['idn']
        if len(rows) != 1 or w not in LABELS:
            continue
        _, unit, stage, _ = LABELS[w]
        if stage is None or rows[0]['unit_col'] != unit:
            continue
        d = sum(gaps)
        days[date][unit, rows[0]['type'], w].append(
            tuple(g/d for g in gaps) + (log(d),))
    return days


def center(xs):
    return tuple(sum(col)/len(xs) for col in zip(*xs))


def choose(candidates):
    return candidates[0][1] if candidates[1][0]-candidates[0][0] > 1e-12 else None


def predict(x, enrolled):
    shape = choose(sorted((sum(abs(a-b) for a,b in zip(x[:4], v[:4])), w)
                          for w,v in enrolled.items()))
    pace = choose(sorted((abs(x[4]-v[4]), w) for w,v in enrolled.items()))
    return (shape if shape == pace else None, shape, pace)


def evaluate(days, minimum=1, drop=None):
    refs = defaultdict(lambda: defaultdict(list))
    counts = Counter()
    for date in sorted(days):
        if date == drop:
            continue
        for (u,k,w), xs in days[date].items():
            enrolled = {i:center(v) for i,v in refs[u,k].items()
                        if len(v) >= minimum and counts[u,k,i] >= 3}
            if len(enrolled) < 2:
                for x in xs:
                    yield date, w, 'unsupported', (None,)*3
                continue
            for x in xs:
                yield date, w, 'return' if w in enrolled else 'absent', predict(x, enrolled)
                if w in enrolled and len(enrolled) >= 3:
                    other = {i:v for i,v in enrolled.items() if i != w}
                    yield date, w, 'forced', predict(x, other)
        # Update after the whole test day, including callers not yet enrolled.
        for (u,k,w), xs in days[date].items():
            refs[u,k][w].append(center(xs))
            counts[u,k,w] += len(xs)


def report(rows, tag, detail=False):
    for group in ('return', 'absent', 'forced', 'natural', 'unsupported'):
        pool = [(d,w,p) for d,w,g,p in rows if g == group or
                (group == 'natural' and g in ('return', 'absent'))]
        def metrics(sample, i):
            n = len(sample)
            hit = sum(p[i] == w for d,w,p in sample)
            called = sum(p[i] is not None for d,w,p in sample)
            return (n, hit, called-hit, n-called, hit/called if called else None,
                    called/n if n else None)
        print(tag, group, 'dates', len({d for d,w,p in pool}), 'IDs',
              len({w for d,w,p in pool}), 'joint/shape/pace',
              *[metrics(pool,i) for i in range(3 if detail else 1)])
        if detail and group in ('return','absent','forced'):
            for j in (0,1):
                for key in sorted({r[j] for r in pool}):
                    print(group, key, metrics([r for r in pool if r[j] == key], 0))


if __name__ == '__main__':
    days = select(Path(sys.argv[1]))
    print('metrics: trials, right, wrong, withheld, precision, coverage')
    for minimum in (1,2):
        report(list(evaluate(days, minimum)), str(minimum), True)
    for date in sorted(days):
        report(list(evaluate(days, drop=date)), date)

    # Post hoc: pair every artificial disappearance with the original call.
    natural = Counter()
    paired = Counter()
    for day, true, group, (pred, _, _) in evaluate(days):
        if group == 'forced':
            assert previous[:2] == (day, true) and previous[2] == 'return'
            old = previous[3]
            paired['correct' if old == true else 'wrong' if old else 'withheld',
                   'named' if pred else 'withheld'] += 1
        elif pred:
            natural[pred, true == pred] += 1
        previous = day, true, group, pred
    print('paired', paired)
    for name in sorted({w for w, _ in natural}):
        print('predicted ID, correct, wrong', name, natural[name, True], natural[name, False])
