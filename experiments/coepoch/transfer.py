"""Reconcile the two AEON track tables by duration overlap alone."""
import csv
import gzip
import io
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'recheck-company-identity'))
import score

PIN = 'a22abeee7232d81ccc30833fad54fabc93708b8d'


def table(name):
    key = f'{PIN}:experiments/whale-minutes/{name}'
    raw = score.git('show', key)
    if score.git('hash-object', '--stdin', data=raw) != score.git('rev-parse', key):
        raise ValueError(name)
    if name.endswith('.gz'):
        raw = gzip.decompress(raw)
    return csv.DictReader(io.StringIO(raw.decode('utf-8-sig')))


def extract(devices):
    kinds = {(r['recorder'], r['day']): r['kind'] for r in table('days.csv')}
    data = defaultdict(list)
    for info in table('recorders.csv'):
        if info['amar'] not in devices:
            continue
        rec = info['recorder']
        tracks = defaultdict(dict)
        for t in table(f'whales/{rec}.csv.gz'):
            t['angles'] = {}
            tracks[t['recording']][t['whale']] = t
        for m in table(f'minutes/{rec}.csv.gz'):
            if m['bearing']:
                angles = tracks[m['recording']][m['whale']]['angles']
                assert m['minute'] not in angles
                angles[m['minute']] = Decimal(m['bearing'])
        for r in table(f'recordings/{rec}.csv.gz'):
            stamp = r['recording']
            data[info['amar']+'.'+stamp].append((
                float(r['fit'] or 0), kinds.get((rec, stamp[:8]), ''), tracks.get(stamp, {})))
    return data


def overlap(old, new):
    if not old['start'] or not old['end'] or not new['first'] or not new['last']:
        return Fraction(0)
    a, b = Fraction(old['start'])-30, Fraction(old['end'])+30
    c, d = Fraction(new['first'])-30, Fraction(new['last'])+30
    return max(0, min(b, d)-max(a, c))/(max(b, d)-min(a, c))


def crosswalk(rows, tracks):
    by_old, by_new = defaultdict(dict), defaultdict(dict)
    for r in rows:
        for j, t in tracks.items():
            by_old[r['whale']][j] = by_new[j][r['whale']] = overlap(r, t)

    def winner(options):
        best = max(options.values())
        ids = [k for k, v in options.items() if v == best]
        return ids[0] if best >= Fraction(4, 5) and len(ids) == 1 else None

    result = {}
    for i, opts in by_old.items():
        j = winner(opts)
        if j is not None and winner(by_new[j]) == i:
            result[i] = tracks[j]
    return result


def group_data(g, station, prefix):
    edges, _, cases, *_ = score.audit(g, station, prefix)
    roster = defaultdict(list)
    for r in score.rows(f'experiments/aeon/{prefix}pace.csv'):
        if r['station_day'][:-8] == station:
            roster[r['recording']].append(r)
    return edges, cases, roster


def separated(x, y):
    a, b = x['angles'], y['angles']
    return any(15 <= abs(a[t]-b[t]) % 360 <= 345 for t in a.keys() & b.keys())


def assess(rows, data, roster):
    company, lone = rows[:-1], rows[-1]
    a, b = data.get(company[0].recording, []), data.get(lone.recording, [])
    if len(a) != 1 or len(b) != 1:
        return 0, False
    (fit, kind, tracks), (sf, sk, solo) = a[0], b[0]
    unknown = not kind or not sk
    if min(fit, sf) < 70 or 'other' in (kind, sk):
        return 1, unknown
    if len(solo) != 1:
        return 2, unknown
    x = crosswalk(roster[company[0].recording], tracks)
    y = crosswalk(roster[lone.recording], solo)
    if lone.whale not in y or any(t.whale not in x for t in company):
        return 3, unknown
    chosen = [x[t.whale] for t in company]
    assert len({t['whale'] for t in chosen}) == len(company)
    if len(company) == 2 and not separated(*chosen):
        return 4, unknown
    base = y[lone.whale]['pulses']
    if not base or not all(t['pulses'] for t in chosen):
        return 5, unknown
    good = all(abs(Decimal(t['pulses'])-Decimal(base)) < Decimal('0.1') for t in chosen)
    return 7 if good else 6, unknown


def collect():
    groups = {g[0]: group_data(*g) for g in score.GROUPS}
    data = extract({t.recording.split('.')[0] for edges, _, _ in groups.values()
                    for edge in edges for t in edge})
    return groups, data


def main():
    groups, data = collect()
    output = []
    for mode in ('edge', 'case'):
        panels = defaultdict(list)
        for g, (edges, cases, roster) in groups.items():
            for rows in edges if mode == 'edge' else cases:
                stage, unknown = assess(rows, data, roster)
                item = (rows[:-1], stage, unknown)
                panels[g].append(item)
                if g != '2022':
                    panels['spent'].append(item)
        assert len(panels['spent']) == (407 if mode == 'edge' else 21)
        for panel, items in panels.items():
            counts = Counter(k for _, k, _ in items)
            out = dict(unit=mode, panel=panel, total=len(items))
            for k, label in enumerate(['retrieved', 'quality', 'single', 'mapped',
                                       'geometry', 'measured', 'compatible'], 1):
                out[label] = sum(v for i, v in counts.items() if i >= k)
            for k, label in [(0, 'all'), (2, 'quality'), (7, 'compatible')]:
                subset = [(c, u) for c, s, u in items if s >= k]
                out[label+'_company_sets'] = len({frozenset(c) for c, _ in subset})
                out[label+'_dates'] = len({(c[0].group, c[0].date) for c, _ in subset})
                out[label+'_untyped'] = sum(u for _, u in subset)
            output.append(out)
    with (HERE/'transfer.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=output[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(output)


if __name__ == '__main__':
    main()
