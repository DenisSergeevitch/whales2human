"""Public crosswalk of event sets only. No path or pressure calculation."""
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal as D, ROUND_HALF_UP, ROUND_FLOOR
import csv
from hashlib import sha256
from itertools import product, combinations
from pathlib import Path
import sys


def load(path, digest):
    raw = Path(path).read_bytes().replace(b'\r\n', b'\n').rstrip() + b'\n'
    assert digest in (sha256(Path(path).read_bytes()).hexdigest(), sha256(raw).hexdigest())
    return dict(enumerate(csv.DictReader(raw.decode('utf-8-sig').splitlines()), 2))


def date(row):
    return datetime.strptime(row['Date'].replace('-', '/'), '%d/%m/%Y').date().isoformat()


def vector(row):
    return tuple(D(row[f'ICI{i}'] or 0) for i in range(1, int(row['nClicks'])))


def close(x, y):
    return len(x) == len(y) and max(abs(a - b) for a, b in zip(x, y)) <= D('.002')


root = Path(sys.argv[1])
a = load(root/'S19A/retagged.csv', '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
b = load(root/'S01/DominicaCodas.csv', '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45')
ledger = load(sys.argv[2], '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b')
day = '2015-04-01'
tags = ('sw091a', 'sw091b')
rows = [[i for i, x in a.items() if x['Tag'] == t and date(x) == day] for t in tags]
assert list(map(len, rows)) == [119, 128]
indices = rows[0] + rows[1]
gaps = {i: vector(a[i]) for i in indices}
assert all(3 <= len(v) <= 40 and min(v) > 0 for v in gaps.values())
start = {i: D(a[i]['TsTo']) for i in indices}
end = {i: start[i] + sum(gaps[i]) for i in indices}
rec = {i: a[i]['REC'].strip() for i in indices}
focal = {i: int(D(a[i]['Focal'])) for i in indices}
names = {i: a[i]['IDN'] for i in indices}
assert all(focal[i] == (names[i] != '0') for i in indices)
pairs = {(i, j): start[j] - start[i] for i, j in product(*rows) if close(gaps[i], gaps[j])}
votes = Counter((d + D('.5')).to_integral_value(rounding=ROUND_FLOOR) for d in pairs.values())
(anchor, top), (_, second) = votes.most_common(2)
assert top >= 5 and top > second
aligned = {p for p, lag in pairs.items() if abs(lag - anchor) <= D('1.5')}
degree = Counter(i for p in aligned for i in p)
ordered = sorted((p for p in aligned if all(degree[i] == 1 for i in p)), key=lambda p: (start[p[0]], p))
assert len(pairs) == 88 and len(ordered) == 60
overlap = set()
for tagrows in rows:
    for i, j in combinations(tagrows, 2):
        if rec[i] == rec[j] and max(start[i], start[j]) <= min(end[i], end[j]):
            overlap.update([i, j])

ready, switches = set(), []
for p, q in zip(ordered, ordered[1:]):
    if not all(rec[i] and rec[i] == rec[j] and 0 < start[j] - start[i] <= 8
               and start[j] - end[i] > D('.002') for i, j in zip(p, q)):
        continue
    if overlap.intersection(p + q):
        continue
    ready.update([p, q])
    if {tuple(focal[i] for i in x) for x in (p, q)} == {(0, 1), (1, 0)}:
        assert 30 <= start[p[0]] and end[q[0]] <= 31474 and 5403 <= start[p[1]] and end[q[1]] <= 29470
        assert not start[p[0]] <= 6432 <= end[q[0]]
        switches.append((p, q))
used = {p for switch in switches for p in switch}
assert len(switches) == 19 and len(used) == 23
# The ten public row quartets in the #3193 README are consecutive within two runs.
published = [((i, i+70), (i+1, i+71)) for i in (*range(2687, 2695), 2697, 2698)]
assert set(published) <= set(switches)

mapping = {x['codaNUM2018']: i for i, x in b.items()}
assert len(mapping) == len(b) and len({x['codaNUM2018'] for x in a.values()}) == len(a)
cross = {i: mapping[a[i]['codaNUM2018']] for i in indices if a[i]['codaNUM2018'] in mapping}
assert all(date(b[j]) == day and names[i] == b[j]['IDN'] for i, j in cross.items())


def links(table):
    return {tuple(sorted((int(r['line']), int(r['other_line'])))) for r in ledger.values()
            if r['table'] == table and r['part'] == '0'}


slinks = {p for p in links('S19A') if set(p).intersection(indices)}
assert all(i in rows[0] and j in rows[1] for i, j in slinks)
direct = {tuple(sorted((cross[i], cross[j]))): (i, j) for i, j in slinks if i in cross and j in cross}
assert set(direct) == {p for p in links('DominicaCodas') if date(b[p[0]]) == day}
def offer_key(x):
    return date(x), tuple(round(float(y), 4) for y in vector(x))


copies = Counter(offer_key(x) for x in b.values() if 3 <= int(x['nClicks']) <= 10)
offers, late = set(), set()
base = defaultdict(list)
bad = {'', 'na', '#n/a', 'noise', '-noise'}
for i, x in b.items():
    n = int(x['nClicks'])
    if not 3 <= n <= 10:
        continue
    vec = vector(x)
    unit, kind, w, clan = (x[k].strip() for k in ('Unit', 'CodaType', 'IDN', 'Clan'))
    if (copies[offer_key(x)] == 1 and min(offer_key(x)[1]) > 0 and round(float(x['Duration']), 4) > 0 and
            len(unit) == 1 and unit.isalpha() and kind and 'NOISE' not in kind.upper()
            and len(w) == 4 and w.isdigit() and int(w) > 0):
        offers.add(i)
        if date(x) > '2010-12-31' and kind.upper() == '5R1' and n == 5:
            late.add(i)
    if min(vec) >= D('.015') and not {kind.lower(), clan.lower()} & bad:
        base[clan, kind, n, (100 * sum(vec)).to_integral_value(rounding=ROUND_HALF_UP)].append(i)
assert (len(offers), len(late)) == (2676, 200)
hits = set()
for group in base.values():
    if len({date(b[i]) for i in group}) < 2:
        continue
    for p in combinations([i for i in group if date(b[i]) == day], 2):
        if close(vector(b[p[0]]), vector(b[p[1]])):
            hits.add(p)
assert len(hits) == 110 and len(hits.intersection(direct)) == 58
discordant = {e for e in hits if len({b[i]['IDN'] for i in e} - {'0'}) == 2}
assert len(discordant) == 11 and len(discordant.intersection(direct)) == 6
print('Other discordant hits, endpoints shared with switches',
      len(discordant - direct.keys()),
      len({i for e in discordant - direct.keys() for i in e} & {cross[i] for p in used for i in p}))
conflicts = {p for p in slinks if len({names[i] for i in p} - {'0'}) == 2}
panels = dict(ledger=slinks, mapped=set(direct.values()), conflicts=conflicts,
              offers=conflicts & {p for e, p in direct.items() if set(e) <= offers},
              late5R1=conflicts & {p for e, p in direct.items() if set(e) <= late},
              base={direct[e] for e in hits if e in direct},
              base_conflicts=conflicts & {direct[e] for e in hits if e in direct})
result = []
for k, group in panels.items():
    result.append(dict(panel=k, events=len(group), names=len({names[i] for p in group for i in p} - {'0'}),
                       candidates=len(group.intersection(pairs)), aligned=len(group & aligned),
                       unique=len(group.intersection(ordered)), before_credit=len(group & ready),
                       used=len(group & used), switches=sum(bool(group.intersection(s)) for s in switches),
                       shared_lines=len({i for p in group for i in p} & {i for p in used for i in p}),
                       both_positive=sum(all(focal[i] for i in p) for p in group)))
with Path(__file__).with_name('id-bandcopy-creditpaths-counts.csv').open('w', newline='') as f:
    out = csv.DictWriter(f, fieldnames=result[0], lineterminator='\n')
    out.writeheader()
    out.writerows(result)
print('Mapped S19A rows, all BASE hits, conflict IDs', len(cross), len(hits), sorted({names[i] for p in conflicts for i in p}))
