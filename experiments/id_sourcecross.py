"""Exploratory cross-ID replay of the #2353 first-coda gate."""
import csv
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, groupby
from math import comb
from pathlib import Path
from statistics import median

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
from shortlist import select

root, archive = map(Path, sys.argv[1:])


def load(path, digest):
    assert sha256(path.read_bytes()).hexdigest() == digest
    with path.open() as f:
        return list(csv.DictReader(f))


def write(name, rows):
    with (here / f'id-sourcecross-{name}.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


ledger = load(archive / 'id-sourceledger-sessions.csv',
              '0fc30b4a84691db3a32da20c1462c7affb83ef487e707706e47fffb4b18de094')
old = load(archive / 'id-sourceunitcue-sessions.csv',
           '6c500f9ac9b5f71ee02562bea9a6620f39f92fa33675b69c7afecee902876b80')
replay = {(r['tag'], r['mode']): r for r in old if r['batch'] == 'later'}
_, tracks, sources, _ = select(root)
ids = {r['tag']: r['idn'] for r in ledger}
dates = {r['tag']: r['date'] for r in ledger
         if int(r['catalogue']) and len(tracks[r['tag']]) >= 16}
assert len(dates) == 19
with (root / 'S19A/retagged.csv').open() as f:
    calls = dict(enumerate(csv.DictReader(f), 2))
units, shapes = {}, {}
lines = defaultdict(list)
for i, r in calls.items():
    t = r['Tag']
    assert units.setdefault(t, r['Unit']) == r['Unit']
    lines[t].append(i)
    n = int(r['nClicks'])
    if 3 <= n <= 41:
        gaps = [Fraction(r[f'ICI{j}']) for j in range(1, n)]
        if min(gaps) > 0:
            shapes[i] = tuple(g / sum(gaps) for g in gaps)


def later(tag, first):
    end = Decimal(calls[first]['TsTo']) + Decimal(calls[first]['Duration'])
    values = []
    for (i, _, _), v in zip(sources[tag], tracks[tag]):
        onset = Decimal(calls[i]['TsTo'])
        if onset > end or (values and i == last):
            last = i
            end = onset + Decimal(calls[i]['Duration'])
            values.append(v)
            if len(values) == 16:
                return median(values)


def only(s):
    return next(iter(s)) if len(s) == 1 else ''


def nearest(pool):
    return only({units[t] for d, t, i in pool if d == pool[0][0]})


def delete_codas(pool, eligible, k):
    """Count uniform masks by first surviving distance, allowing tied units."""
    total = sum(t in eligible for d, t, i in pool)
    if k > total:
        return Counter()
    counts = Counter()
    left = total
    for _, group in groupby(pool, key=lambda a: a[0]):
        group = list(group)
        size = len(group)
        left -= sum(t in eligible for _, t, i in group)
        # All closer rows must have been deleted. Count completions
        # giving one surviving unit at this distance, or a cross-unit tie.
        fixed = {units[t] for _, t, i in group if t not in eligible}
        removable = Counter(units[t] for _, t, i in group if t in eligible)
        def ways(m):
            return comb(left, k-m) if 0 <= k-m <= left else 0
        all_gone = 0 if fixed else ways(size)
        tie = comb(left+sum(removable.values()), k) - all_gone
        for u in fixed | set(removable):
            if fixed - {u}:
                continue
            other = sum(removable.values()) - removable[u]
            wins = (comb(left+removable[u], k-other) if k >= other else 0) - all_gone
            counts[u] += wins
            tie -= wins
        counts[''] += tie
        if not all_gone:
            break
        k -= size
    else:
        counts[''] += 1
    assert min(counts.values()) >= 0
    return +counts


rows = []
for t, day in sorted(dates.items(), key=lambda p: p[1]):
    first = min(lines[t], key=lambda i: (Decimal(calls[i]['TsTo']), i))
    query = later(t, first)
    history = [s for s in dates if dates[s] < day]
    refs = defaultdict(list)
    pool = []
    for s in history:
        refs[ids[s]].append(median(tracks[s]))
        for i in lines[s]:
            if first in shapes and i in shapes and len(shapes[i]) == len(shapes[first]):
                d = sum((a-b)**2 for a, b in zip(shapes[i], shapes[first]))
                pool.append((d, s, i))
    pool.sort()
    full = {a for a in refs if query is not None and
            abs(query - median(refs[a])) <= Decimal('.10')}
    def gate(u):
        return {ids[s] for s in history if units[s] == u} & full
    for method, result in [('full', full), ('nearest', gate(nearest(pool)))]:
        check = replay[t, method]
        assert '|'.join(sorted(result)) == check['result']
        assert first == int(check['first']) and len(pool) == int(check['same_length'])
        assert query is not None
    assert nearest(pool) == replay[t, 'nearest']['cue']
    tags = {s for _, s, i in pool}
    other = {s for s in tags if ids[s] != ids[t]}
    cross = [a for a in pool if a[1] in other]
    k = len(pool)-len(cross)
    removed = len(tags-other)
    target = units[t]
    controls = {'sessions': Counter(nearest([a for a in pool if a[1] not in subset])
                                    for subset in combinations(sorted(other), removed))}
    for name, eligible in [('codas', other), ('within', {s for s in other if units[s] == target})]:
        controls[name] = delete_codas(pool, eligible, k)
        assert controls[name].total() == comb(sum(s in eligible for _, s, i in pool), k)
    for mode, counts in [('original', Counter([nearest(pool)])),
                         ('cross', Counter([nearest(cross)])), *controls.items()]:
        metrics = Counter()
        for u, weight in counts.items():
            result = gate(u)
            for key, value in dict(unit_hit=u == target, unit_wrong=bool(u) and u != target,
                                   hit=result == {ids[t]}, wrong=len(result)==1 and ids[t] not in result,
                                   multi=len(result)>1, empty=not result).items():
                metrics[key] += value * weight
        support = Counter(units[s] for _, s, i in cross)
        active = cross if mode == 'cross' else pool if mode == 'original' else []
        rows.append(dict(tag=t, date=day, valid=len(tracks[t]), newcomer=int(ids[t] not in refs),
                         first=first, focal=calls[first]['Focal'], target=target,
                         sessions=len(tags), removed_sessions=removed, codas=len(pool),
                         removed_codas=k, cross_target=support[target], cross_units=len(support),
                         chance=support[target]/len(cross) if cross else 0,
                         mode=mode, masks=counts.total(),
                         donor='|'.join(f'{s}/{i}' for d,s,i in active if d == active[0][0]),
                         cue=nearest(active), full='|'.join(sorted(full)),
                         **{key: v/counts.total() for key,v in metrics.items()}))
write('sessions', rows)
summary = []
for cut in (128, 16):
    panel = [r for r in rows if r['valid'] >= cut]
    for omit in [''] + sorted({r['date'] for r in panel}):
        for subset in ('all', 'newcomer', 'return', 'competitive'):
            cohort = [r for r in panel if r['date'] != omit and
                      dict(all=True, newcomer=r['newcomer'], competitive=r['cross_target'] and
                           r['cross_units'] > 1, **{'return': not r['newcomer']})[subset]]
            for mode in ('original','cross','sessions','codas','within'):
                v = [r for r in cohort if r['mode'] == mode and r['masks']]
                paired = [r for r in cohort if r['mode']=='cross' and r['tag'] in {a['tag'] for a in v}]
                summary.append(dict(cut=cut, omit=omit, subset=subset, mode=mode, n=len(v),
                                    **{x: sum(r[x] for r in v) for x in
                                       ('chance','unit_hit','unit_wrong','hit','wrong','multi','empty')},
                                    paired_cross_units=sum(r['unit_hit'] for r in paired),
                                    paired_cross_hits=sum(r['hit'] for r in paired)))
write('summary', summary)
