"""Interior click proximity on the recording clock. See interference-plan.md.

Python 3.12, standard library. Keep the two source CSVs and private audit
outputs outside the checkout. All time arithmetic is rational milliseconds.
"""
from argparse import ArgumentParser
from bisect import bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from fractions import Fraction as Q
from functools import cache, cached_property
from hashlib import sha256
from itertools import accumulate, permutations, product
import json
from math import ceil, lcm, prod
from pathlib import Path


S01 = '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'
S19A = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
DAYS = {'sw106a': '2014-04-16', 'sw114b': '2014-04-24', 'sw119a': '2014-04-29',
        'sw061b': '2015-03-02', 'sw078a': '2015-03-19', 'sw085a': '2015-03-26',
        'sw090a': '2015-03-31', 'sw103a': '2016-04-12'}
WINDOWS = (0, 2, 5, 10, 20)
SHIFTS = (-60, -40, -20, 0, 20, 40, 60)


@dataclass(frozen=True)
class Mark:
    row: int
    role: int
    t: Q
    gaps: tuple

    @cached_property
    def clicks(self):
        return tuple(accumulate(self.gaps, initial=self.t))

    @property
    def end(self):
        return self.clicks[-1]


@dataclass(frozen=True)
class Pair:
    rec: str
    a: Mark
    b: Mark

    @property
    def day(self):
        return DAYS[self.rec[:6]]


def select(rec, seq, disputed, audit):
    """First failed condition per onset, preserving all marks as potential blockers."""
    starts = Counter(m.t for m in seq)
    audit.update(recs=1, marks=len(seq), disputed_marks=len(disputed))
    for i, b in enumerate(seq):
        a = seq[i-1] if i else None
        if not a:
            audit['first'] += 1
        elif starts[a.t] > 1 or starts[b.t] > 1:
            audit['tied'] += 1
        elif (a.role == 1) == (b.role == 1):
            audit['roles'] += 1
        elif a.row in disputed or b.row in disputed:
            audit['disputed'] += 1
        elif not 0 < b.t-a.t < 10000 or b.t >= a.end:
            audit['timing'] += 1
        elif any(m.end > b.t for m in seq[:i-1]):
            audit['other_active'] += 1
        elif any(m.role == a.role and m.end > a.t for m in seq[:i-1]):
            audit['same_role_active'] += 1
        elif len(a.gaps) != 4 or len(b.gaps) != 4:
            audit['not_five'] += 1
        else:
            audit['eligible'] += 1
            yield Pair(rec, a, b)


def load(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f'Unexpected SHA-256 for {path.name}')
    transfer = digest == S19A
    tags = {tag[:5]: tag for tag in DAYS if (tag == 'sw103a') == transfer}
    recs, others = defaultdict(list), defaultdict(list)
    with path.open(encoding='utf-8-sig', newline='') as stream:
        for i, r in enumerate(csv.DictReader(stream), 2):
            rec = r['REC']
            tag = tags.get(rec[:5])
            if not tag or (transfer and rec[:6] != tag):
                continue
            role = int(r['Whale'])
            if transfer and (r['Date'] != '12-04-2016' or r['Tag'] != tag
                             or (Q(r['Focal']) == 1) != (role == 1)):
                raise ValueError(f'Transfer metadata conflict at row {i}')
            if rec[:6] != tag and role != 1:
                continue
            t, n = Q(r['TsTo'])*1000, int(r['nClicks'])
            gaps = tuple(Q(r[f'ICI{j}'])*1000 for j in range(1, n))
            if n < 1 or t < 0 or any(x <= 0 for x in gaps):
                raise ValueError(f'Invalid mark at row {i}')
            if rec[:6] == tag:
                recs[rec].append(Mark(i, role, t, gaps))
            else:
                others[tag, n].append(gaps)
    if {rec[:6] for rec in recs} != set(tags.values()):
        raise ValueError('Missing a selected tag')
    pairs, audit = [], defaultdict(Counter)
    for rec in sorted(recs, key=lambda x: (DAYS[x[:6]], x)):
        seq = sorted(recs[rec], key=lambda m: (m.t, m.row))
        disputed = {m.row for m in seq if m.role == 1 and any(
            all(abs(x-y) < 2 for x, y in zip(m.gaps, gaps))
            for gaps in others[rec[:6], len(m.gaps)+1])}
        pairs.extend(select(rec, seq, disputed, audit[DAYS[rec[:6]]]))
    return pairs, {day: dict(a) for day, a in audit.items()}


def transplant(host, donor):
    scale = (host.end-host.t)/(donor.end-donor.t)
    inside = tuple(host.t + (x-donor.t)*scale for x in donor.clicks[1:4])
    return (host.t, *inside, host.end)


def nearest(a, b):
    return min(abs(x-y) for x, y in product(a, b))


def groups(pairs):
    blocks = defaultdict(list)
    for p in pairs:
        blocks[p.rec, p.a.role, p.b.role].append(p)
    return [tuple(sorted(blocks[k], key=lambda p: (p.b.t, p.b.row)))
            for k in sorted(blocks) if len(blocks[k]) > 1]


@cache
def rotations(block):
    """Rows are host pairs. Columns are offsets k=0,...,n-1, donor i+k."""
    n = len(block)
    rows = []
    for i, pair in enumerate(block):
        values = {f'ms{t}': [] for t in WINDOWS} | dict(all10=[], all0=[])
        a = pair.a.clicks
        for k in range(n):
            b = transplant(pair.b, block[(i+k) % n].b)
            inside, full = nearest(a[1:4], b[1:4]), nearest(a, b)
            for t in WINDOWS:
                values[f'ms{t}'].append(int(inside <= t))
            values['all10'].append(int(full <= 10))
            values['all0'].append(int(full == 0))
        rows.append(values)
    counts = {key: list(map(sum, zip(*(r[key] for r in rows)))) for key in rows[0]}
    return rows, counts


def block_info(block):
    p = block[0]
    return dict(day=p.day, rec=p.rec, a_role=p.a.role, b_role=p.b.role, n=len(block),
                b_ids=[p.b.row for p in block], offsets=rotations(block)[1])


def daily(blocks, key='ms10'):
    stats = defaultdict(Counter)
    for b in blocks:
        values = rotations(b)[1][key]
        stats[b[0].day].update(n=len(b), observed=values[0], expected=Q(sum(values), len(b)))
    return dict(sorted(stats.items()))


def rates(obs, ref):
    return dict(observed=float(obs), reference=float(ref), effect=float(ref-obs))


def summary(stats):
    if not stats:
        return dict(n=0, dates=0, days={})
    days = {}
    for d, r in stats.items():
        n, obs, ref = r['n'], r['observed'], r['expected']
        days[d] = dict(n=n, flags=obs, expected=float(ref), exact=str(ref),
                       **rates(Q(obs, n), ref/n))
    total = sum(stats.values(), Counter())
    n, obs, ref = total['n'], total['observed'], total['expected']
    means = [sum(Q(v[k], v['n']) for v in stats.values())/len(days)
             for k in ('observed', 'expected')]
    return dict(n=n, flags=obs, expected=float(ref), exact=str(ref), dates=len(days), days=days,
                pooled=rates(Q(obs, n), ref/n), equal_date=rates(*means))


def tail(blocks):
    """Convolve integer counts within dates. Stream one half of the weighted
    date combinations against a cumulative histogram of the smaller half."""
    stats = daily(blocks)
    if not stats:
        return None
    scale = lcm(*(r['n'] for r in stats.values()))
    observed = sum(r['observed']*(scale//r['n']) for r in stats.values())
    distributions = {day: Counter({0: 1}) for day in stats}
    for b in blocks:
        d = b[0].day
        updated = Counter()
        for x, n in distributions[d].items():
            for y, m in Counter(rotations(b)[1]['ms10']).items():
                updated[x+y] += n*m
        distributions[d] = updated

    parts = [[], []]
    sizes = [1, 1]
    for d in sorted(stats, key=lambda k: -len(distributions[k])):
        side = int(sizes[0] > sizes[1])
        parts[side].append([(x*(scale//stats[d]['n']), n) for x, n in distributions[d].items()])
        sizes[side] *= len(distributions[d])

    def sums(arrays):
        for terms in product(*arrays):
            yield sum(x for x, n in terms), prod(n for x, n in terms)

    small, large = sorted(parts, key=lambda p: prod(map(len, p)))
    hist = Counter()
    for x, n in sums(small):
        hist[x] += n
    keys = sorted(hist)
    cdf = list(accumulate((hist[x] for x in keys), initial=0))
    hits = total = 0
    for x, n in sums(large):
        hits += n*cdf[bisect_right(keys, observed-x)]
        total += n*cdf[-1]
    if total != prod(map(len, blocks)):
        raise ArithmeticError('Rotation mass mismatch')
    return dict(hits=hits, total=total, lower=hits/total, observed_units=observed,
                units_per_one=scale*len(stats), day_histograms=distributions)


def compare(blocks, full=False):
    result = summary(daily(blocks))
    result.update(blocks=len(blocks), recs=len({b[0].rec for b in blocks}))
    if full:
        result.update(tail=tail(blocks), blocks_detail=list(map(block_info, blocks)))
    return result


def fragility(stats):
    deficit = sum((v['expected']-v['observed'])/v['n'] for v in stats.values())
    added = {}
    for d, v in sorted(stats.items(), key=lambda item: (item[1]['n'], item[0])):
        if deficit <= 0:
            break
        k = min(v['n']-v['observed'], ceil(deficit*v['n']))
        if k:
            added[d] = k
            deficit -= Q(k, v['n'])
    return dict(flags_needed=sum(added.values()), by_day=added,
                remaining_effect=float(deficit/len(stats)))


def jitter(p):
    a, b = p.a.clicks[1:4], p.b.clicks
    if b[0]-p.a.t <= 60 or p.a.end-b[0] <= 60:
        return None
    return dict(interior=[int(nearest(a, [x+t for x in b[1:4]]) <= 10) for t in SHIFTS],
                entry=[int(nearest(a, [b[0]+t]) <= 10) for t in SHIFTS])


def shifted(records, key):
    days = defaultdict(Counter)
    for d, values in records:
        bits = values[key]
        days[d].update(n=1, observed=bits[3], expected=Q(sum(bits)-bits[3], 6))
    result = summary(days)
    result['shifts'] = {}
    for i, t in enumerate(SHIFTS):
        flags = Counter()
        for day, values in records:
            flags[day] += values[key][i]
        result['shifts'][t] = dict(flags=sum(flags.values()), days=dict(flags),
                                    pooled=sum(flags.values())/len(records),
                                    equal_date=sum(flags[d]/v['n'] for d, v in days.items())/len(days))
    return result


ORDERS = list(permutations(range(4)))


def permute(p):
    a = p.a.clicks[1:4]
    return [int(nearest(a, tuple(accumulate((p.b.gaps[j] for j in order[:3]),
                                           initial=p.b.t))[1:]) <= 10) for order in ORDERS]


def order_summary(records):
    days = defaultdict(Counter)
    for d, values in records:
        hits = sum(values)
        days[d].update(n=1, observed=values[0], expected=Q(hits, 24), never=int(not hits),
                       always=int(hits == 24), flexible=int(0 < hits < 24),
                       actual_flexible=int(0 < hits < 24 and values[0]))
    result = summary(days)
    for k in ('never', 'always', 'flexible', 'actual_flexible'):
        result[k] = sum(v[k] for v in days.values())
        for d in days:
            result['days'][d][k] = days[d][k]
    result['minimum_pooled'] = result['always']/len(records)
    result['minimum_equal_date'] = sum(v['always']/v['n'] for v in days.values())/len(days)
    return result


def record(p):
    a, b = p.a.clicks, p.b.clicks
    closest, i, j = min((abs(a[i]-b[j]), i, j) for i in range(1, 4) for j in range(1, 4))
    return dict(day=p.day, rec=p.rec, a=p.a.row, b=p.b.row, a_role=p.a.role, b_role=p.b.role,
                a_start_ms=float(a[0]), b_start_ms=float(b[0]), a_end_ms=float(a[-1]),
                b_end_ms=float(b[-1]), overlap_ms=float(a[-1]-b[0]), a_click=i+1, b_click=j+1,
                closest_ms=float(closest), exact_ms=str(closest), flag=int(closest <= 10),
                zeros=sum(x == y for x, y in product(a[1:4], b[1:4])),
                all_ms=float(nearest(a, b)), all_zeros=sum(x == y for x, y in product(a, b)))


def table(pairs, blocks, diagnostics):
    counts = Counter((p.rec, p.a.role, p.b.role) for p in pairs)
    flags = {p: values for b in blocks for p, values in zip(b, rotations(b)[0])}
    rows, shifts, orders = [], [], []
    for p in pairs:
        r = record(p)
        r['block'] = counts[p.rec, p.a.role, p.b.role]
        if p in flags:
            r.update({'rot_'+k: ''.join(map(str, v)) for k, v in flags[p].items()})
            if diagnostics:
                changes = jitter(p)
                if changes:
                    shifts.append((p.day, changes))
                    r.update({'shift_'+k: ''.join(map(str, v)) for k, v in changes.items()})
                bits = permute(p)
                orders.append((p.day, bits))
                r.update(orders=''.join(map(str, bits)), order_hits=sum(bits))
                if bits[0] and 0 in bits:
                    r['avoid'] = ''.join(str(i+1) for i in ORDERS[bits.index(0)])
        rows.append(r)
    return rows, shifts, orders


def raw(rows):
    return dict(n=len(rows), flags=sum(r['flag'] for r in rows),
                zero_pairs=sum(r['zeros'] > 0 for r in rows),
                zero_distances=sum(r['zeros'] for r in rows),
                all_zero_pairs=sum(r['all_zeros'] > 0 for r in rows),
                all_zero_distances=sum(r['all_zeros'] for r in rows))


def verdict(s):
    main, extra = s['main'], s['extra']
    if (main['n'] < 120 or sum(d['n'] >= 10 for d in main['days'].values()) < 4
            or main['expected'] < 10):
        return 'inconclusive'
    if main['equal_date']['effect'] <= 0:
        return 'failed'
    guards = [*s['checks'].values(), *s['omissions'].values(), s['windows']['ms5'],
              s['windows']['ms20'], s['intact']['interior']]
    if (main['equal_date']['effect'] >= .02 and main['tail']['lower'] <= .05
            and all(g['n'] and g['equal_date']['effect'] > 0 for g in guards)
            and extra['n'] >= 20 and extra['equal_date']['effect'] > 0):
        return 'candidate'
    return 'inconclusive'


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('s01', type=Path)
    parser.add_argument('s19a', type=Path)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    out = args.out.resolve()
    if out.is_relative_to(Path(__file__).resolve().parents[1]):
        parser.error('Keep private outputs outside the checkout')
    dev, audit = load(args.s01, S01)
    extra, more = load(args.s19a, S19A)
    blocks, other = groups(dev), groups(extra)
    rows, shifts, orders = table(dev, blocks, True)
    transfer, _, _ = table(extra, other, False)
    included = [r for r in rows if r['block'] > 1]
    recs = Counter(r['rec'] for r in included)
    largest = max(sorted(recs), key=recs.get)
    checks = dict(no_largest=compare(groups([p for p in dev if p.rec != largest])),
                  wearer_first=compare(groups([p for p in dev if p.a.role == 1])),
                  wearer_second=compare(groups([p for p in dev if p.b.role == 1])),
                  long_overlap=compare(groups([p for p in dev if p.a.end-p.b.t > 200])))
    results = dict(inputs={'S01': S01, 'S19A': S19A}, audit=audit | more, all=raw(rows),
                   all_extra=raw(transfer), included=raw(included), main=compare(blocks, True),
                   extra=compare(other, True), checks=checks, largest_rec=largest,
                   omissions={d: compare(groups([p for p in dev if p.day != d])) for d in audit},
                   windows={k: summary(daily(blocks, k)) for k in ('ms0','ms2','ms5','ms20','all10','all0')},
                   intact={k: shifted(shifts, k) for k in ('interior', 'entry')},
                   orders=order_summary(orders), fragility=fragility(daily(blocks)),
                   examples=dict(closest=min(included, key=lambda r: r['closest_ms']),
                                 avoidable=next((r for r in included if 'avoid' in r), None)))
    results['verdict'] = verdict(results)
    serialized = json.dumps(results, indent=2, allow_nan=False)
    out.mkdir(parents=True, exist_ok=True)
    with (out / 'pairs.csv').open('x', encoding='utf-8', newline='') as stream:
        fields = list(dict.fromkeys(k for r in rows+transfer for k in r))
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows+transfer)
    with (out / 'summary.json').open('x', encoding='utf-8') as stream:
        stream.write(serialized + '\n')
    print(results['verdict'], results['main']['n'], results['main']['equal_date'],
          results['main']['tail']['lower'])


if __name__ == '__main__':
    main()
