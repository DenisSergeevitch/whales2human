"""Two matched comparisons on the historical catalogue, no raw data written."""
import sys
from collections import defaultdict
from math import dist, log
from pathlib import Path
from statistics import fmean

EXP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXP))
from runpy import run_path
original = run_path(str(EXP/"caller-by-type"/"run.py"))
read, roster, pick, mean, average = (original[k] for k in ("read", "roster", "pick", "mean", "average"))
from role_from_voice import LABELS

TYPES = ['6i', '7i', '8i', '9i']


def features(x):
    z = tuple(map(log, x))
    return z, (log(sum(x)),), tuple(t-fmean(z) for t in z)


def report(label, values):
    print(label, *(round(v, 6) for v in values))


def contest(rows, label, mode='day', window=False, details=False):
    bank = defaultdict(lambda: defaultdict(list))
    for c in rows:
        x = c.gaps
        vector = features(x[:4])+features(x[-4:]) if window else features(x)
        bank[c.name][c.day].append((c.line, vector))
    days = {w: set(v) for w, v in bank.items()}
    common = set.intersection(*days.values())
    if details and not window:
        print('overlap', label, sorted(common))
    credit = defaultdict(lambda: defaultdict(list))
    for w, dates in bank.items():
        for d, calls in dates.items():
            if mode == 'paired' and d not in common:
                continue
            refs = {}
            for u in bank:
                pool = common if mode in ('paired', 'shared') else days[u]
                use = [k for k in sorted(pool) if k != d and
                       (mode != 'year' or k[:4] != d[:4]) and (mode != 'past' or k < d)]
                if use:
                    refs[u] = average(average(x for _, x in bank[u][k]) for k in use)
            if len(refs) != len(bank):
                continue
            for i, vector in calls:
                choices = [pick({u: dist(x, ref[j]) for u, ref in refs.items()})
                           for j, x in enumerate(vector)]
                scores = tuple((w in v)/len(v) for v in choices)
                credit[w][d].append(scores)
                if details:
                    print('case', label, i, d, w, *(','.join(v) for v in choices))
    calls = [x for v in credit.values() for group in v.values() for x in group]
    if not calls:
        print(label, 'empty')
        return {}, 0
    per_id = {w: mean(mean(x) for x in v.values()) for w, v in credit.items()}
    if details:
        print('hits', label, len(calls), *map(sum, zip(*calls)))
    return per_id, len(calls)


def panel(data, mode, omit='', details=False):
    scores, total = {}, 0
    for typ, rows in data.items():
        rows = [c for c in rows if c.day != omit]
        groups = defaultdict(list)
        eligible = roster(rows)
        for c in rows:
            if c.name not in eligible:
                continue
            key = ''.join(LABELS[c.name][1:3]) if typ == '5R1' else (c.unit if mode == 'unit' else typ)
            groups[key].append(c)
        by_id = {}
        for key, subset in sorted(groups.items()):
            ids = sorted({c.name for c in subset})
            if len(ids) < 2:
                continue
            name = '-'.join(ids) if typ == '5R1' else typ
            label = mode+'-'+name
            values, n = contest(subset, label, mode, typ != '5R1', details)
            if not values:
                continue
            if typ != "5R1" or len(values) == 2:
                total += n
            if typ == '5R1':
                assert len(ids) == 2
                if len(values) == 2:
                    scores[name] = mean(values.values())
                if details:
                    report(f'{label} {n} calls {len(values)} test IDs', mean(values.values()))
            else:
                by_id.update(values)
        if by_id:
            scores[typ] = mean(by_id.values())
            if details:
                report(mode+' '+typ, scores[typ])
    if scores:
        report(f'{mode} {omit or "all"} {total} calls {len(scores)} groups', mean(scores.values()))
        if mode == 'day' and not omit:
            for key in scores:
                report('without '+key, mean(v for k, v in scores.items() if k != key))


if __name__ == '__main__':
    _, old, _ = read(Path(sys.argv[1]))
    for data, modes in [({'5R1': old['5R1', 5]}, ['day', 'paired', 'shared', 'year', 'past']),
                        ({t: old[t, int(t[0])] for t in TYPES}, ['day', 'unit'])]:
        for omit in ['', *sorted({c.day for rows in data.values() for c in rows})]:
            for mode in (['day'] if omit else modes):
                panel(data, mode, omit, not omit)
