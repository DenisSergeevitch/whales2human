"""Agreement between singletons on different receivers of one local event."""
from collections import Counter, defaultdict
from contextlib import ExitStack, redirect_stdout
import csv
from itertools import combinations
from pathlib import Path
import runpy
from statistics import mean

HERE = Path(__file__).resolve().parent
audit = runpy.run_path(str(HERE.parent/'peak-restarts/audit.py'))


def collect():
    records = defaultdict(list)
    totals = Counter()
    with ExitStack() as stack, redirect_stdout(None):
        export = audit['Exports'](None, stack)
        minutes, _ = audit['load'](HERE.parent/'who-clicks', export)
        for t, _, event, targets in audit['opportunities'](minutes, export):
            rows = list(audit['coverage'](t, 'M', targets))
            if len({r[1] for r in rows}) != 2:
                continue
            totals.update(['event'])
            receivers = []
            for r, arm, h, k in rows:
                totals.update([arm])
                u, v = targets[r]
                early = u.time < v.time
                survivor = (h > 0) if (h > 0) != (k > 0) else None
                receivers.append((arm, early, survivor))
            for (a,e,x), (b,f,y) in combinations(receivers, 2):
                outcome = None
                if x is not None and y is not None:
                    outcome = (x == y, int(x == e) + int(y == f))
                    assert (x == y) == ((e == f) == (outcome[1] != 1))
                for order in ['all', 'stable' if e == f else 'reversed']:
                    records[''.join(sorted((a,b))), order].append(
                        (audit['evening'](t), event, outcome))
    assert totals == {'event':230, 'C':270, 'W':301}
    return records


def summarize(rows):
    counts = Counter()
    events = defaultdict(list)
    for night, event, result in rows:
        if result is not None:
            same, early = result
            counts[early] += 1
            events[night,event].append(same)
    nights = defaultdict(list)
    for (night, _), v in events.items():
        nights[night].append(mean(v))
    scores = list(map(mean, nights.values()))
    omit = [mean(scores[:i]+scores[i+1:]) for i in range(len(scores)) if len(scores)>1]
    flat = [x for v in events.values() for x in v]
    avg = lambda v: f'{mean(v):.6f}' if v else ''
    return [len(rows), len({e for _,e,_ in rows}), len(flat), len(events), len(nights),
            len({e[:2] for _,e in events}), sum(flat), counts[2], counts[0], counts[1],
            avg(flat), avg(list(map(mean,events.values()))), avg(scores),
            avg([min(omit)]) if omit else '', avg([max(omit)]) if omit else '']


if __name__ == '__main__':
    records = collect()
    with (HERE/'wide.csv').open('w', newline='') as f:
        out = csv.writer(f, lineterminator='\n')
        out.writerow(('arms order possible_pairs possible_events pairs events evenings train_pairs '
                      'same both_earlier both_later split pair_mean event_mean evening_mean '
                      'omit_min omit_max').split())
        for arms in ['CW','CC','WW']:
            for order in ['all','stable','reversed']:
                out.writerow([arms,order,*summarize(records[arms,order])])
    for night in sorted({n for n,_,o in records['CW','all'] if o}):
        rows = [r for r in records['CW','all'] if r[0] == night]
        summary = summarize(rows)
        print('CW events and agreement', summary[3], summary[12])
