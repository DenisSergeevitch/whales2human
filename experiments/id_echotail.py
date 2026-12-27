"""Fixed prefix lag on Pacific catalogue entries. No waveform or pair labels."""
from collections import defaultdict
import csv
from datetime import datetime, timedelta
from decimal import Decimal as D
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
TOL = D('.75')


def load():
    source = HERE/'distil-echoes/pacific_calls.csv'
    if sha256(source.read_bytes()).hexdigest() != '358acdbbbbc770c446aaf3022154d958dcfecf1871a34082934a74e55448c2a8':
        raise ValueError(source)
    files = defaultdict(list)
    with source.open() as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            files[row['deployment'], row['file']].append((D(row['start']), i, row['gaps']))
    return files


def prefixes(start, gaps):
    t = [start * 1000]
    for g in gaps.split()[:2]:
        t.append(t[-1]+D(g))
    return t


def pairs(files):
    for (deployment, name), rows in sorted(files.items()):
        origin = datetime.strptime('_'.join(name.split('.')[0].split('_')[-2:]), '%y%m%d_%H%M%S')
        for (s, a, ga), (t, b, gb) in combinations(sorted(rows), 2):
            if t-s < D('.5'):
                band = 'near'
            elif 1 <= t-s < 3:
                band = 'control'
            else:
                continue
            date = (origin+timedelta(seconds=int(s))).date().isoformat()
            r = dict(deployment=deployment, file=name, date=date, a=a, b=b, band=band,
                     lag_ms='', prefix='', fourth='', future='')
            x, y = prefixes(s, ga), prefixes(t, gb)
            if min(len(x), len(y)) == 3:
                delays = sorted(v-u for u, v in zip(x, y))
                lag = delays[1]
                r.update(lag_ms=lag, prefix=int(max(abs(d-lag) for d in delays) <= TOL))
                if min(len(ga.split()), len(gb.split())) >= 3:
                    ax = x[2] + D(ga.split()[2])
                    by = y[2] + D(gb.split()[2])
                    r.update(fourth=int(abs(by-ax-lag) <= TOL),
                             future=int(min(ax, by) > max(x[2], y[2])))
            yield r


def write(path, rows):
    with path.open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def counts(rows):
    passed = [r for r in rows if r['prefix'] == 1]
    measured = [r for r in passed if r['fourth'] != '']
    future = [r for r in measured if r['future']]
    return dict(pairs=len(rows), calls=len({r[k] for r in rows for k in ('a', 'b')}),
                files=len({r['file'] for r in rows}), days=len({r['date'] for r in rows}),
                no_prefix=sum(r['prefix'] == '' for r in rows),
                no_fourth=sum(r['fourth'] == '' for r in rows),
                passed=len(passed), tested=len(measured),
                hits=sum(r['fourth'] for r in measured), future=len(future),
                future_hits=sum(r['fourth'] for r in future))


def summary(rows, split, label):
    out = dict(split=split, label=label)
    cells = defaultdict(lambda: {'near': [], 'control': []})
    for r in rows:
        cells[r['deployment'], r['date']][r['band']].append(r)
    for band in ('near', 'control'):
        n = counts([r for r in rows if r['band'] == band])
        out.update({band+'_'+k: v for k, v in n.items()})
    for name, den in [('conditional', 'tested'), ('joint', 'pairs')]:
        rates = []
        for cell in cells.values():
            a, b = counts(cell['near']), counts(cell['control'])
            if a[den] and b[den]:
                rates.append((Fraction(a['hits'], a[den]), Fraction(b['hits'], b[den])))
        out[name+'_cells'] = len(rates)
        for i, band in enumerate(('near', 'control')):
            out[name+'_'+band] = (f'{float(sum(t[i] for t in rates)/len(rates)):.6f}'
                                  if rates else '')
    return out


def aggregate(rows, deployments):
    yield summary(rows, 'all', 'all')
    for key, levels in [('deployment', deployments), ('date', {r['date'] for r in rows})]:
        for label in sorted(levels):
            yield summary([r for r in rows if r[key] == label], key, label)
            yield summary([r for r in rows if r[key] != label], 'omit_'+key, label)


if __name__ == '__main__':
    dest = Path(sys.argv[1]).resolve()
    if dest.is_relative_to(HERE.parent):
        raise ValueError('Keep pair keys outside the repository')
    files = load()
    rows = list(pairs(files))
    write(dest, rows)
    write(HERE/'id-echotail-summary.csv', list(aggregate(rows, {d for d, _ in files})))
