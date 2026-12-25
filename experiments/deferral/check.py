"""Local post hoc sensitivity. No change to #1070's rules or files."""
import csv, sys
from pathlib import Path
from statistics import mean, median
from collections import Counter, defaultdict
from itertools import combinations
here = Path(sys.argv[2])
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import masked as m, entry_deferral as ed
from recipient_turn import RELEASE
root = Path(sys.argv[1])


def write(name, items):
    with (here / (name + '.csv')).open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=items[0])
        w.writeheader()
        w.writerows(items)


def no(k):
    return int(k.split(':')[1])


def ids(keys):
    return ' '.join(map(str, sorted(map(no, keys))))
records = m.data(root, False)
raw = {c.key: c for seq in records.values() for c in seq}
where = {c.key: (day, r, i) for (day, r), seq in records.items() for i, c in enumerate(seq)}


def span(c):
    d, r, i = where[c.keys[0]]
    return {q.key for q in records[d, r][i:where[c.keys[-1]][2] + 1]}


def cases():
    tab = defaultdict(list)
    for (d, r), seq in records.items():
        tab[d].extend(ed.opportunities(seq, Counter()))
    return tab


def match(tab):
    return [(d, x, y) for d, g in tab.items() for x, y in ed.match(g)]


def delta(p):
    return (p[1].wait - p[2].wait) / 1000


def avg(ps):
    return mean(map(delta, ps)) if ps else None


def used(p):
    return span(p[1]) | span(p[2])


def endpoints(p):
    return set(p[1].keys + p[2].keys)
tab = cases()
pairs = match(tab)
assert len(pairs) == 40 and abs(avg(pairs) + 226.3225) < 1e-08
original = [line.split() for line in (here / 'original.txt').read_text().splitlines() if 'S01:' in line]
assert [(d, *x.keys, *y.keys, str(x.wait - y.wait)) for d, x, y in pairs] == [(*z[:9], z[-1]) for z in original]
days = sorted(set((p[0] for p in pairs)))
tags = defaultdict(list)
retag = defaultdict(list)
for r, c in m.read_table(root, 'S01/sperm-whale-dialogues.csv', 'S01', m.DAYS, 28):
    tags[r[:6]].append(c)
for r, c in m.read_table(root, 'Assayag/roles.csv', 's', m.DAYS, 40):
    retag[r[:6]].append((r, c))


def same(a, b, tol=2000):
    return len(a.us) == len(b.us) >= 3 and m.matches(a, b, len(a.us) - 1, tol)


def findlinks():
    # Same-day two-tag screen only. No attribution from timing alone.
    links = defaultdict(set)
    clock = []
    for a, b in combinations(tags, 2):
        if a[:5] != b[:5] or a not in m.PRIMARY:
            continue
        cand = [(x, y, y.start - x.start) for x in tags[a] for y in tags[b] if x.good and y.good and same(x, y)]
        diffs = sorted((v for x, y, v in cand))
        cluster = max(([w for w in diffs if v <= w <= v + 3000000] for v in diffs), key=len, default=[])
        if len(cluster) < 5:
            continue
        off = median(cluster)
        close = [(x, y) for x, y, v in cand if abs(v - off) <= 500000]
        cnt = Counter((z.key for e in close for z in e))
        for x, y in close:
            if cnt[x.key] == cnt[y.key] == 1:
                links[x.key].add((y.key, y.role))
        clock.append(dict(primary=a, other=b, offset_s=off / 1000000.0, cluster=len(cluster), close=len(close)))
    return (links, clock)
# Ensure primary tag is first in each comparison.
tags = dict(sorted(tags.items(), key=lambda z: z[0] not in m.PRIMARY))
links, clock = findlinks()
write('clocks', clock)
flags = defaultdict(set)
rows = []
for k, c in raw.items():
    if not c.good:
        continue
    day, r, i = where[k]
    tag = r[:6]
    hits = [(q, b) for q, b in retag[tag] if abs(b.start - c.start) <= 1000 and m.matches(c, b, 2, 1000)]
    assert len(hits) == 1
    rec, b = hits[0]
    assert b.role == c.role
    f = flags[k]
    if rec != r:
        f.add('rec')
    if not b.good or not same(c, b, 1000):
        f.add('gaps')
    if c.us[-1] / 1000000.0 >= RELEASE.get(tag[2:], float('inf')) - 30:
        f.add('release')
    if links[k]:
        f.add('linked')
    if any((v == 1 for _, v in links[k])) and c.role == 1:
        f.add('dual')
    if c.role != 1 and any((v == 1 for _, v in links[k])):
        f.add('other_credit')
    if any((q.key != k and abs(q.start - c.start) <= 2000 for q in tags[tag])):
        f.add('near')
    if any((q.key != k and q.start <= c.us[-1] and (q.us[-1] >= c.start) for q in tags[tag])):
        f.add('overlap')
    rows.append(dict(row=no(k), day=day, rec=r, role=c.role, retag_row=no(b.key), retag_rec=rec, paired_rows_roles=' '.join((f'{no(j)}:{v}' for j, v in sorted(links[k]))), flags=' '.join(sorted(f))))
E = set.union(*map(endpoints, pairs))
U = set.union(*map(used, pairs))
write('rows', [r for r in rows if 'S01:' + str(r['row']) in U])


def flag(keys):
    return set.union(*(flags[k] for k in keys))


def details(p):
    d, x, y = p
    return dict(day=d, late=' '.join((str(no(k)) for k in x.keys)), early=' '.join((str(no(k)) for k in y.keys)), delta_ms=delta(p), all_rows=ids(used(p)), shared_inside=ids(span(x) & span(y)), flags=' '.join(sorted(flag(used(p)))), late_cue_flags=' '.join(sorted(flags[x.keys[2]])), early_cue_flags=' '.join(sorted(flags[y.keys[2]])))
write('pairs', list(map(details, pairs)))
print('key,all,marks', len(E), len(U), Counter((f for k in U for f in flags[k])))
print('pair', Counter((f for p in pairs for f in flag(used(p)))))
print('cue', Counter((f for _, x, y in pairs for c in (x, y) for f in flags[c.keys[2]])))
from functools import lru_cache


def disjoint(ps):
    # All maximum-cardinality row-disjoint subsets, min and max sum over ties.
    blocks = [used(p) for p in ps]
    conflict = [sum((1 << j for j, t in enumerate(blocks) if t & s)) for s in blocks]

    @lru_cache(None)
    def solve(mask):
        if not mask:
            return (0, 1, 0, 0, 0)
        i = max((j for j in range(len(ps)) if mask >> j & 1), key=lambda j: (mask & conflict[j]).bit_count())
        n, w, lo, hi, total = solve(mask & ~conflict[i])
        d = ps[i][1].wait - ps[i][2].wait
        take = (n + 1, w, lo + d, hi + d, total + w * d)
        if not conflict[i] & (mask ^ 1 << i):
            return take
        skip = solve(mask ^ 1 << i)
        if take[0] != skip[0]:
            return max(take, skip)
        return (take[0], w + skip[1], min(take[2], skip[2]), max(take[3], skip[3]), take[4] + skip[4])
    mask = sum((1 << i for i, (_, x, y) in enumerate(ps) if not span(x) & span(y)))
    n, w, lo, hi, total = solve(mask)
    return dict(max_pairs=n, solutions=w, min_ms=lo / n / 1000 if n else '', max_ms=hi / n / 1000 if n else '', mean_over_ties=total / w / n / 1000 if n else '')
summary = []


def report(key, ps):
    dates = sorted(set((p[0] for p in ps)))
    summary.append(dict(test=key, n=len(ps), days=len(dates), delta_ms=avg(ps), day_equal_ms=mean((avg([p for p in ps if p[0] == d]) for d in dates)) if dates else None, **disjoint(ps)))
report('original', pairs)
for d in days:
    report('only ' + d, [p for p in pairs if p[0] == d])
    report('omit ' + d, [p for p in pairs if p[0] != d])
for title, mask in [('full-gap mismatch', {'gaps'}), ('recording name', {'rec'}), ('any cross-tag', {'linked'}), ('combined', {'linked', 'gaps', 'rec', 'near', 'release'}), ('any overlap', {'overlap'})]:
    keep = lambda c: not flag(span(c)) & mask
    report('exclude ' + title, [p for p in pairs if keep(p[1]) and keep(p[2])])
    report('rematch ' + title, match({d: [c for c in v if keep(c)] for d, v in tab.items()}))
for key, keep in [('isolated cue', lambda c: 'overlap' not in flags[c.keys[2]]), ('role 2 cue', lambda c: raw[c.keys[2]].role == 2), ('no cue linked', lambda c: 'linked' not in flags[c.keys[2]]), ('two-tag credited cue', lambda c: 'other_credit' in flags[c.keys[2]])]:
    report(key, [p for p in pairs if all(map(keep, p[1:]))])
    report('rematch ' + key, match({d: [c for c in v if keep(c)] for d, v in tab.items()}))
report('same REC', [p for p in pairs if where[p[1].keys[0]][1] == where[p[2].keys[0]][1]])


def changed(keys):
    # Perturb the downstream binary role only; keep QC and timestamps frozen.
    ds = {where[k][0] for k in keys}
    before = {k: raw[k].role for k in keys}
    try:
        for k, r in before.items():
            raw[k].role = 1 if r != 1 else 2
        updated = {d: [] for d in ds}
        for (day, r), seq in records.items():
            if day in ds:
                updated[day].extend(ed.opportunities(seq, Counter()))
        ps = match({**tab, **updated})
        return (len(ps), avg(ps))
    finally:
        for k, r in before.items():
            raw[k].role = r
cues = {c.keys[2] for p in pairs for c in p[1:]}
changes = []
for k in sorted(U, key=no):
    n, v = changed([k])
    changes.append(dict(row=no(k), day=where[k][0], role=raw[k].role, cue=k in cues, flags=' '.join(sorted(flags[k])), pairs=n, delta_ms=v))
write('single_flip', changes)
print('single flip', len(changes), min((r['delta_ms'] for r in changes)), max((r['delta_ms'] for r in changes)))
for pool in [[k for k in U if 'gaps' in flags[k]], list(cues)]:
    result = []
    for n in range(1, 4):
        if len(pool) > 10 and n > 1:
            break
        for keys in combinations(sorted(pool), n):
            size, value = changed(keys)
            result.append(dict(flipped=ids(keys), n=size, delta_ms=value))
    if len(pool) <= 10:
        write('gap_flips', result)
    print('pool', len(pool), min((r['delta_ms'] for r in result)), max((r['delta_ms'] for r in result)))
double = []
for a, b in combinations(sorted(cues, key=no), 2):
    n, v = changed([a, b])
    double.append(dict(cue1=no(a), cue2=no(b), n=n, delta_ms=v))
write('double_cue_flips', double)
print('two cue flips', len(double), min((r['delta_ms'] for r in double)), max((r['delta_ms'] for r in double)), sum((r['delta_ms'] > 0 for r in double)))
for title, mask in [('cross-tag or gaps', {'linked', 'gaps'}), ('gaps or cue overlap', {'gaps'})]:
    keep = lambda c: not flag(span(c)) & mask and ('cue overlap' not in title or 'overlap' not in flags[c.keys[2]])
    report('exclude ' + title, [p for p in pairs if keep(p[1]) and keep(p[2])])
    report('rematch ' + title, match({d: [c for c in v if keep(c)] for d, v in tab.items()}))
write('sensitivity', summary)
