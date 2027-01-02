"""Casewise bounds on demonstrated compatibility across alternative mappings."""
from collections import defaultdict
import csv
from decimal import Decimal
import gzip
import io
from itertools import permutations
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
score = runpy.run_path(str(HERE.parent / 'recheck-company-identity/score.py'))
REV = 'a22abeee7232d81ccc30833fad54fabc93708b8d'


def table(path):
    git = score['git']
    ref = f'{REV}:experiments/whale-minutes/{path}'
    data = git('show', ref)
    assert git('hash-object', '--stdin', data=data) == git('rev-parse', ref)
    if path.endswith('.gz'):
        data = gzip.decompress(data)
    return csv.DictReader(io.StringIO(data.decode('utf-8-sig')))


def catalogue(wanted):
    days = {(r['recorder'], r['day']): r['kind'] for r in table('days.csv')}
    found = defaultdict(list)
    for device in table('recorders.csv'):
        prefix = device['amar'] + '.'
        stamps = {k[len(prefix):] for k in wanted if k.startswith(prefix)}
        if not stamps:
            continue
        rec = device['recorder']
        tracks = {}
        for r in table(f'recordings/{rec}.csv.gz'):
            t = r['recording']
            if t in stamps:
                assert t not in tracks
                tracks[t] = {}
                found[prefix + t].append((float(r['fit'] or 0), days.get((rec, t[:8]), ''), tracks[t]))
        if not tracks:
            continue
        for r in table(f'whales/{rec}.csv.gz'):
            t, i = r['recording'], r['whale']
            if t in tracks:
                assert i not in tracks[t]
                tracks[t][i] = dict(r, times={})
        for r in table(f'minutes/{rec}.csv.gz'):
            if r['recording'] in tracks:
                times = tracks[r['recording']][r['whale']]['times']
                assert r['minute'] not in times
                if r['bearing']:
                    times[r['minute']] = Decimal(r['bearing']), int(r['clicks'])
    return found


def timed(old, new):
    lo, hi = old.start, old.end
    if not new['first'] or not new['last'] or not lo <= hi:
        return False
    x, y = float(new['first']), float(new['last'])
    return 5 * (min(hi, y) - max(lo, x) + 60) >= 4 * (max(hi, y) - min(lo, x) + 60)


def evidence(u, v, w):
    pulses = [z['pulses'] for z in (u, v, w)]
    if not all(pulses):
        return 0
    p, q, lone = map(Decimal, pulses)
    if max(abs(p - lone), abs(q - lone)) >= Decimal('0.1'):
        return 1
    x, y = u['times'], v['times']
    ok = [k for k in x.keys() & y.keys()
          if 15 <= abs(x[k][0] - y[k][0]) % 360 <= 345]
    if not ok:
        return 2
    return 4 if any(x[k][1] and y[k][1] for k in ok) else 3


def evaluate(case, found, require_time):
    a, b, l = case
    records = [found[k.recording] for k in (a, l)]
    if any(len(r) != 1 for r in records):
        return 'missing', []
    if any(fit < 70 or kind == 'other' for [(fit, kind, _)] in records):
        return 'excluded', []
    status = 'known' if all(r[0][1] == 'sperm' for r in records) else 'unknown'
    company, lone = [r[0][2] for r in records]
    if len(lone) != 1:
        return status, []
    w = next(iter(lone.values()))
    assignments = [(u, v) for u, v in permutations(company.values(), 2)
                   if not require_time or (timed(a, u) and timed(b, v) and timed(l, w))]
    return status, [evidence(u, v, w) for u, v in assignments]


def summary(panel, rule, rows):
    out = dict(panel=panel, rule=rule, cases=len(rows))
    for k in ('missing', 'excluded', 'known', 'unknown'):
        out[k] = sum(s == k for _, s, _ in rows)
    out.update(mapped=sum(bool(z) for _, _, z in rows),
               multiple=sum(len(z) > 1 for _, _, z in rows),
               assignments=sum(len(z) for _, _, z in rows))
    for j, k in enumerate(('pulses', 'close', 'pass', 'active'), 1):
        possible = [(c, s) for c, s, z in rows if z and max(z) >= j]
        out[k + '_any'] = len(possible)
        if j >= 3:
            out[k + '_all'] = sum(bool(z) and min(z) >= j for _, _, z in rows)
            out[k + '_unknown'] = sum(s == 'unknown' for c, s in possible)
            out[k + '_pairs'] = len({frozenset(c[:2]) for c, s in possible})
            out[k + '_groups'] = len({c[0].group for c, s in possible})
    return out


if __name__ == '__main__':
    cases = [c for g in score['GROUPS'] for c in score['audit'](*g)[2]]
    found = catalogue({r.recording for c in cases for r in c})
    output = []
    for rule in ('iou', 'free'):
        rows = [(c, *evaluate(c, found, rule == 'iou')) for c in cases]
        for panel in ['development', 'test'] + [g[0] for g in score['GROUPS'][1:]]:
            subset = [r for r in rows if (r[0][0].group != '2022' if panel == 'test'
                      else r[0][0].group == ('2022' if panel == 'development' else panel))]
            if panel in ('test', 'development'):
                assert len(subset) == (21 if panel == 'test' else 29)
            output.append(summary(panel, rule, subset))
    with (HERE / 'bound.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=output[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(output)
