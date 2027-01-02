"""Paired click-level measurement audit. Only aggregate results leave this script."""
import csv
import hashlib
import io
import json
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from fractions import Fraction
from itertools import accumulate, combinations
from pathlib import Path
from statistics import mean, median

ROOT = Path(__file__).resolve().parents[2]
PINS = {
    'table': '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
    'tools/coda-pairs.csv': '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b',
    'tools/shared-clicks.csv': '6a8acf9fd0b114f3bc40c42ffb71ed519d95942727c7453dd05b74b033cffcc2',
    'experiments/s19a-rows/rows.csv': 'cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494',
}


def load(name, path=None):
    raw = Path(path).read_bytes() if path else (ROOT / name).read_bytes().replace(b'\r\n', b'\n')
    if hashlib.sha256(raw).hexdigest() != PINS[name]:
        raise ValueError(f"Different input for {name}")
    return list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))))


@dataclass
class Link:
    ids: tuple
    tags: tuple
    start: Decimal
    usual: bool
    x: tuple
    y: tuple
    artificial: tuple
    signs: tuple


def pulses(row, n):
    try:
        v = [Decimal(row[f'IPI{k}']) for k in range(1, n+1)]
    except (KeyError, InvalidOperation):
        return ()
    if any(not p.is_finite() or p <= Decimal('2.72') or p == 65535 for p in v):
        return ()
    return tuple(int((120*p).to_integral_value(rounding=ROUND_HALF_UP)) for p in v)


def sign(x):
    return int(x > 0) - int(x < 0)


def links(table):
    raw = dict(enumerate(load('table', table), 2))
    pairs = [r for r in load('tools/coda-pairs.csv') if r['table'] == 'S19A']
    used = Counter(int(r[k]) for r in pairs for k in ('line', 'other_line'))
    faulty = {int(r['line']) for r in load('experiments/s19a-rows/rows.csv')}
    shared = {int(r[k]) for r in load('tools/shared-clicks.csv') if r['table'] == 'S19A'
              for k in ('line', 'other_line')}
    retained = []
    flow = Counter(links=len(pairs))
    for r in pairs:
        if int(r['part']) or r['click_twice']:
            continue
        flow['whole'] += 1
        ends = sorted([(r['tag'], int(r['line'])), (r['other_tag'], int(r['other_line']))])
        tags, ids = zip(*ends)
        rows = [raw[i] for i in ids]
        assert tuple(row['Tag'] for row in rows) == tags and tags[0][:-1] == tags[1][:-1]
        n = int(r['clicks'])
        if not (n == int(r['other_clicks']) == int(r['together'])
                == int(rows[0]['nClicks']) == int(rows[1]['nClicks'])):
            continue
        flow['aligned'] += 1
        if n < 4:
            continue
        flow['length'] += 1
        p, q = (pulses(row, n) for row in rows)
        if not p or not q:
            continue
        flow['pulses'] += 1
        try:
            t = [Decimal(row['TsTo']) for row in rows]
            a, b = ([Decimal(row[f'ICI{k}']) for k in range(1, n)] for row in rows)
        except (KeyError, InvalidOperation):
            continue
        if not all(s.is_finite() for s in t) or not all(s.is_finite() and s > 0 for s in a+b):
            continue
        flow['timed'] += 1
        if faulty.intersection(ids):
            continue
        flow['row_check'] += 1
        if shared.intersection(ids):
            continue
        flow['unshared'] += 1
        if any(used[i] > 1 for i in ids):
            continue
        flow['unique'] += 1
        g = [i-j for i, j in zip(a, b)]
        offset = list(accumulate(g, initial=Decimal(0)))
        # Twice the signed midpoint residual. Positive scale leaves all ranks unchanged.
        x = [i-j for i, j in zip(g, g[1:])]
        y = [i-j for i, j in zip(p[1:-1], q[1:-1])]
        retained.append(Link(ids, tags, t[0], r['usual_rule'] == '1',
                             tuple(map(abs, x)), tuple(map(abs, y)),
                             tuple(map(abs, offset[1:-1])),
                             tuple(sign(u*v) for u, v in zip(x, y))))
    if flow['links'] != 461 or flow['pulses'] != 321:
        raise ValueError("Catalogue or eligibility does not match the reference")
    return retained, flow


def match(retained):
    groups = defaultdict(list)
    for link in retained:
        groups[link.tags, len(link.x)].append(link)
    units = []
    for key in sorted(groups):
        pending = {l.ids: l for l in groups[key]}
        candidates = sorted((abs(pending[i].start - pending[j].start), i, j)
                            for i, j in combinations(sorted(pending), 2))
        for gap, i, j in candidates:
            if i in pending and j in pending:
                units.append((pending.pop(i), pending.pop(j)))
    return units


def day(unit):
    return unit[0].tags[0][:-1]


def block(unit):
    a, b = unit
    return a.tags, int(min(a.start, b.start) // 60)


def votes(x, y):
    return Counter(sign((x[i]-x[j])*(y[i]-y[j])) for i, j in combinations(range(len(x)), 2))


def credit(c):
    return Fraction(2*c[1] + c[0], 2*c.total())


def compare(unit, artificial=False):
    a, b = unit
    u, v = (a.artificial, b.artificial) if artificial else (a.y, b.y)
    obs = votes(a.x, u) + votes(b.x, v)
    swap = votes(a.x, v) + votes(b.x, u)
    # Equal lengths imply equal numbers of interior comparisons for both links.
    return credit(obs), credit(swap), obs, swap


def report(units, artificial=False):
    dates = defaultdict(list)
    observed, control, signs = Counter(), Counter(), Counter()
    changes = Counter()
    for pair in units:
        real, swapped, a, b = compare(pair, artificial)
        dates[day(pair)].append((real, swapped))
        observed.update(a)
        control.update(b)
        changes[sign(real - swapped)] += 1
        for link in pair:
            signs.update(link.signs)
    if not dates:
        return None
    by_date = {d: tuple(map(mean, zip(*v))) for d, v in sorted(dates.items())}
    real, swap = map(mean, zip(*by_date.values()))
    def triple(a, b):
        return [round(float(x), 8) for x in (a, b, a-b)]
    def counts(c):
        return [c[i] for i in (1, 0, -1)]
    return dict(units=len(units), scores=triple(real, swap),
                dates={d: [len(dates[d]), *triple(*vals)] for d, vals in by_date.items()},
                observed=counts(observed), control=counts(control), unit_signs=counts(changes),
                signed_clicks=None if artificial else counts(signs))


def analyze(table):
    retained, flow = links(table)
    units = match(retained)
    groups = Counter(map(day, units))
    out = dict(flow=flow, singletons=len(retained)-2*len(units), units=len(units),
               tags=len({a.tags for a, b in units}), dates=groups, blocks=len(set(map(block, units))),
               interior_clicks=sum(2*len(a.x) for a, b in units))
    if len(units) < 40 or sum(n >= 3 for n in groups.values()) < 3:
        return dict(out, verdict="insufficient coverage")
    def omit(key):
        return [report([p for p in units if key(p) != k])['scores'][2]
                for k in sorted(set(map(key, units)))]
    def extent(xs):
        return [min(xs), max(xs)]
    gaps = [abs(a.start-b.start) for a, b in units]
    primary = report(units)
    dates, blocks = omit(day), omit(block)
    ok = (primary['scores'][0] >= 0.55 and primary['scores'][2] >= 0.05
          and min(dates + blocks) > 0)
    return dict(out, gap_seconds=[float(z) for z in (min(gaps), median(gaps), max(gaps))],
                primary=primary, omit_day=dict(zip(sorted(groups), dates)), omit_block=extent(blocks),
                close=report([p for p, g in zip(units, gaps) if g <= 60]),
                usual=report([(a, b) for a, b in units if a.usual and b.usual]),
                common_mark=report(units, True), verdict="descriptive support" if ok else "failed")


if __name__ == '__main__':
    print(json.dumps(analyze(sys.argv[1]), indent=2))
