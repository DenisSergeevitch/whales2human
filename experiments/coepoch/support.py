"""Recheck shared controls without inferring separation across gaps."""
import csv
from collections import Counter, defaultdict
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'recheck-company-identity'))
import score


def classify(a, b, points):
    x, y = [points[t.recording, int(t.whale)] for t in (a, b)]
    common = x.keys() & y.keys()
    if not common:
        return 'disjoint'
    starts = [t for t in common if t + 30 in common and t + 60 in common]
    if not starts:
        return 'gaps'
    far = {t for t in common if abs((x[t] - y[t] + 180) % 360 - 180) >= 15}
    if any({t, t + 30, t + 60} <= far for t in starts):
        return 'sustained'
    return 'angle'


def collect(group, station, prefix):
    edges, _, witnesses, *_ = score.audit(group, station, prefix)
    wanted = {(a.recording, int(a.whale)) for u, v, _ in witnesses for a in (u, v)}
    points = defaultdict(dict)
    for r in score.rows(f'experiments/aeon/{prefix}tracks.csv.gz'):
        if r['station_day'][:-8] != station or r['tilt'] != '0':
            continue
        key = r['recording'], int(r['whale'])
        if key in wanted:
            t = int(r['second'])
            assert t not in points[key]
            points[key][t] = float(r['bearing'])
    assert points.keys() == wanted
    return edges, [(a, b, lone, classify(a, b, points)) for a, b, lone in witnesses]


def summary(panel, edges, cases):
    counts = Counter(c for *_, c in cases)
    good = [(a, b, l) for a, b, l, c in cases if c == 'sustained']
    rejected = {(x, l) for a, b, l in good for x in (a, b)}
    assert rejected <= edges
    left = {x for x, _ in edges - rejected}
    out = dict(panel=panel, edges=len(edges), cases=len(cases))
    for k in ['disjoint', 'gaps', 'angle', 'sustained']:
        out[k] = counts[k]
    for name, rows in [('all', cases), ('supported', good)]:
        out[name+'_pairs'] = len({frozenset((a, b)) for a, b, *_ in rows})
        out[name+'_recordings'] = len({(a.group, a.recording) for a, *_ in rows})
        out[name+'_groups'] = len({a.group for a, *_ in rows})
    out.update(removed=len(rejected), retained=len(edges - rejected), appearances=len(left),
               dates=len({(a.group, a.date) for a in left}), weeks=len({a.week for a in left}))
    return out


def main():
    data = {g[0]: collect(*g) for g in score.GROUPS}
    rows = [summary('development', *data.pop('2022'))]
    edges = set().union(*(e for e, _ in data.values()))
    cases = [row for _, w in data.values() for row in w]
    assert (rows[0]['cases'], len(edges), len(cases)) == (29, 407, 21)
    rows.append(summary('spent', edges, cases))
    rows.extend(summary(group, *d) for group, d in data.items())
    weeks = sorted({a.week for a, _ in edges})
    assert len(weeks) == 57
    for i, week in enumerate(weeks):
        rows.append(summary(f'omit-{i+1}', {(a, l) for a, l in edges if a.week != week},
                            [r for r in cases if r[0].week != week]))
    with (HERE / 'support.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    print(Counter((r['sustained'], r['cases'], r['supported_groups']) for r in rows[-57:]))


if __name__ == '__main__':
    main()
