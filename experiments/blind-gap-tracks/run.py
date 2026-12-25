"""Unlabelled timing decoder and retrospective controls for #2895."""
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import datetime
from functools import lru_cache
from hashlib import sha256
import importlib.util
from itertools import product
from pathlib import Path
import sys

import numpy as np

EXP = Path(__file__).resolve().parents[1]
TAGS = "061b 078a 085a 090a 091a 097a 100b 103a 106a 114b 115b 119a 133a 134a".split()
PRIORITY = [383, 1941, 2246, 2251, 3112, 3131, 3298]
CSV = 'S19A/dswp-2014-2016-retagged-maor-2025.csv'


@lru_cache(None)
def words(n):
    """Indices of successive intervals and gap triples for each unordered split."""
    data = []
    for tail in product((0, 1), repeat=n-1):
        w = (0,) + tail
        if min(sum(w), n-sum(w)) < 3:
            continue
        a, b = [[i for i, k in enumerate(w) if k == bit] for bit in (0, 1)]
        data.append((w, b[0], a[:-1]+b[:-1], a[1:]+b[1:],
                     a[:-2]+b[:-2], a[1:-1]+b[1:-1], a[2:]+b[2:], len(a)-1))
    return tuple(np.array(q, dtype=int) for q in zip(*data))


def as_tuple(row):
    return tuple(map(int, row))


def rank(times):
    t = np.asarray(times, dtype=np.int64)
    n = len(t)
    if not 6 <= n <= 14 or not np.all(np.diff(t) > 0) or t[1]-t[0] >= 150000:
        return None
    w, onset, left, right, i, j, k, size = words(n)
    ok = t[onset]-t[0] < 150000
    diff = np.diff(t)
    rough = float(np.median(np.abs(np.log(diff[2:]/diff[1:-1]))))
    local = np.abs(np.log((t[k]-t[j])/(t[j]-t[i]))).mean(axis=1)
    # For m gaps with mean u, sum((g/u - 1)^2) = sum(g^2)/u^2 - m.
    gap = (t[right]-t[left]).astype(float)
    is_a = np.arange(n-2) < size[:, None]
    const = np.zeros(len(w))
    for count, mask in [(size, is_a), (n-2-size, ~is_a)]:
        u = (gap*mask).sum(axis=1)/count
        const += ((gap**2)*mask).sum(axis=1)/(u*u)-count
    const /= n-2
    answers, ties = [], []
    for scores in (local, const):
        rounded = np.where(ok, np.round(scores, 10), np.inf)
        m = int(rounded.argmin())
        answers.append(as_tuple(w[m]))
        ties.append(int(np.sum(rounded == rounded[m])))
    answers.append(tuple(i % 2 for i in range(n)))
    return answers, rough, float(local[ok].min()), ties


def decode(times):
    result = rank(times)
    if result is None:
        return (), False
    labels, rough, local, _ = result
    return labels[0], rough >= .40 and local <= .25


def copy_veto(times, labels):
    """Best ordered matching. An optimum can start at a pair difference."""
    a, b = [[int(t) for t, z in zip(times, labels) if z == h] for h in (0, 1)]
    need = max(3, (9*min(len(a), len(b))+9)//10)
    for lo in {v-u for v in b for u in a}:
        i = j = matches = 0
        while i < len(a) and j < len(b):
            d = b[j]-a[i]
            if d < lo:
                j += 1
            elif d > lo+4000:
                i += 1
            else:
                matches += 1
                i += 1
                j += 1
        if matches >= need:
            return True
    return False


def source(path, digest):
    if sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() != digest:
        raise ValueError(path.name)
    spec = importlib.util.spec_from_file_location(path.stem, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def inputs(d):
    files = {}
    for line in (EXP/'inputs.sha256').read_text().splitlines():
        if not line.strip():
            continue
        h, name = line.split()
        if name in (CSV, 'S01/DominicaCodas.csv') or (
                name.startswith('S04/') and name.endswith('.xls')):
            if sha256((d/name).read_bytes()).hexdigest() != h:
                raise ValueError(name)
            files[name] = d/name
    assert len(files) == 29
    return files


@dataclass(frozen=True)
class Row:
    tag: str
    rec: str
    line: int
    voice: str
    n: int
    clicks: tuple

    @property
    def start(self):
        return self.clicks[0]

    @property
    def end(self):
        return self.clicks[-1]

    @property
    def gaps(self):
        return tuple(v-u for u, v in zip(self.clicks, self.clicks[1:]))


def s19(path):
    tags, recs = defaultdict(list), defaultdict(list)
    with path.open(encoding='utf-8-sig', newline='') as f:
        for num, r in enumerate(csv.DictReader(f), 2):
            tag = r['Tag'][2:]
            if tag not in TAGS:
                continue
            times, n = [float(r['TsTo'])], int(r['nClicks'])
            for j in range(1, min(n, 41)):
                g = float(r[f'ICI{j}'] or 0)
                if g <= 0:
                    break
                times.append(times[-1]+g)
            role = r['Focal'].strip()
            c = Row(tag, r['REC'], num, 'w' if role and float(role) == 1 else 'o',
                    n, tuple(times))
            recs[c.rec].append(c)
            if role:
                tags[tag].append(c)
    return tags, recs


def may(files):
    import xlrd
    sheets = {}
    for name, path in sorted(files.items()):
        if not name.endswith('.xls'):
            continue
        s = xlrd.open_workbook(str(path)).sheet_by_index(0)
        if set(s.col_values(1)[1:]) - {0, 1} or path.stem in (
                'sw140b_Coda_27', 'sw143a_Coda_8'):
            continue
        rows = []
        for j in range(1, s.nrows):
            t = tuple(float(x) for x in s.row_values(j)[4:] if x != '')
            rows.append(Row(path.stem[2:5], path.stem, j+1,
                            'w' if s.cell_value(j, 1) == 1 else 'o', len(t), t))
        sheets[path.stem] = rows
    assert len(sheets) == 17
    return sheets


def near(groups):
    parent = source(EXP/'answer-or-together/score.py',
                    'a79ed6b7695f9af1edd47a285ec242ba05463ebeac0ca2feb8c55105ae7f1831')
    spans = [s for rows in groups.values() for s in parent.clusters(parent.screen(rows)[0])]
    pairs = [(w, o) for rows, _, _ in spans for w in rows if w.voice == 'w'
             for o in rows if o.voice == 'o' and abs(o.start-w.start) < .15]
    return len(spans), sum(len(x[0]) for x in spans), pairs


def micros(times):
    return tuple(round(t*1e6) for t in times)


def canon(ids):
    return tuple(i ^ ids[0] for i in ids)


def fmt(x):
    return ''.join(map(str, x))


def attempts(pairs):
    out = []
    for a, b in pairs:
        ordered = sorted((round(t*1e6), k) for k, row in enumerate((a,b)) for t in row.clicks)
        t, h = zip(*ordered)
        d = min(abs(u-v) for u in a.clicks for v in b.clicks)
        mark = any(.001 <= abs(u-v) < .020 for u in a.clicks for v in b.clicks)
        assert d > .001
        reason = ('incomplete' if len(t) != a.n+b.n else
                  'short' if min(a.n, b.n) < 3 else 'long' if len(t) > 14 else
                  'tie' if len(set(t)) != len(t) else '')
        out.append((a, b, t, canon(h), mark, reason))
    return out


def score(t, h):
    result = rank(t)
    if result is None:
        return [(), (), ()], 0., float('inf'), [0, 0], [0]*3, [0]*3, False, False
    y, r, l, ties = result
    alert = r >= .40 and l <= .25
    survived = alert and not copy_veto(t, y[0])
    equal = [sum(i == j for i, j in zip(q,h)) for q in y]
    right = [int(q == h) for q in y]
    partial = [max(a, len(t)-a)/len(t) for a in equal]
    return y, r, l, ties, right, partial, alert, survived


def ave(q):
    return ' '.join(f'{x:.5f}' for x in q)


def audit(pairs, title):
    cases = attempts(pairs)
    print(title, 'eligibility', sorted(Counter(c[-1] or 'use' for c in cases).items()))
    print('id wearer other mark reference local constant odd-even R L ties(L,C) alert kept')
    groups, bymark = defaultdict(list), defaultdict(list)
    acc, tied, errors = [], [], []
    for a, b, t, h, mark, reason in cases:
        name = a.rec if title == 'S04' else a.tag
        if reason:
            print(name, a.line, b.line, int(mark), reason, a.n, b.n)
            continue
        y, r, l, ties, right, partial, alert, keep = score(t, h)
        print(name, a.line, b.line, int(mark), fmt(h), *(fmt(q) or '-' for q in y),
              f'{r:.5f} {l:.5f}', *ties, int(alert), int(keep))
        groups[a.tag].append(right + [int(alert), int(keep)])
        bymark[mark].append(right + [int(alert), int(keep)])
        acc.append(partial)
        errors.append([len(t)]+[round((1-u)*len(t)) for u in partial])
        tied.append(ties)
    print('group n | exact local constant odd-even | alert kept')
    for key, g in sorted(groups.items()):
        print(key, len(g), *np.sum(g, axis=0))
    for k, v in sorted(bymark.items()):
        print('marked', k, len(v), *np.sum(v, axis=0))
    tot = np.vstack(list(groups.values()))
    print('all', len(tot), *tot.sum(axis=0), 'ties', *(np.array(tied)>1).sum(axis=0))
    print('partial mean', ave(np.mean(acc, axis=0)), 'marks/errors', *np.sum(errors,axis=0))
    for k in (1,2):
        d = tot[:, 0]-tot[:, k]
        print('against', k, 'win lose', sum(d>0), sum(d<0))
    keys = sorted(groups)
    means = np.array([np.mean(groups[k], axis=0) for k in keys])
    m = means.mean(axis=0)
    print('date average', len(keys), ave(m))
    if len(keys) > 1:
        v = np.column_stack([means, means[:,0]-means[:,1], means[:,0]-means[:,2]])
        for key in keys+['090a+091a']:
            omit = [r for k,r in zip(keys,v) if k not in key.split('+')]
            print('omit', key, ave(np.mean(omit, axis=0)))
        rng = np.random.default_rng(2887)
        bs = v[rng.integers(len(v), size=(10000, len(v)))].mean(axis=1)
        for q in (2.5, 97.5):
            print('bootstrap', q, ave(np.percentile(bs, q, axis=0)))
        lo = np.array([np.delete(v,i,axis=0).mean(axis=0) for i in range(len(v))])
        gate = (len(keys)>=8, len(tot)>=50, m[0]>=.5, m[0]-max(m[1:3])>=.1,
                lo[:, -2:].min()>0)
        print('gates dates pairs recovery gains omissions', *map(bool, gate))
    return cases


def union_veto(times):
    """Can a single common lag link disjoint pairs leaving <=1 stray mark?"""
    t = tuple(map(int, times))
    n = len(t)
    if n < 6:
        return False
    edges = sorted((t[j]-t[i], i, j) for i in range(n) for j in range(i+1,n)
                   if 18000 <= t[j]-t[i] <= 152000)
    for lag in {max(20000,d-2000) for d, _, _ in edges}:
        adjacency = [0]*n
        for d, i, j in edges:
            if abs(lag-d) <= 2000:
                adjacency[i] |= 1 << j
                adjacency[j] |= 1 << i
        if sum(bool(x) for x in adjacency) < n-1:
            continue

        @lru_cache(None)
        def cover(mask):
            if mask < 1:
                return True
            bit = mask & -mask
            rest = mask ^ bit
            if mask.bit_count()%2 and cover(rest):
                return True
            choices = adjacency[bit.bit_length()-1] & rest
            while choices:
                b = choices & -choices
                if cover(rest ^ b):
                    return True
                choices ^= b
            return False

        if cover((1 << n)-1):
            return True
    return False


def historical(path):
    seen = set()
    with path.open(encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f):
            key, n = int(r['codaNUM2018']), int(r['nClicks'])
            if key > 4930 or not 5 <= n <= 10:
                continue
            day = datetime.strptime(r['Date'].replace('/','-'), '%d-%m-%Y').date()
            if not 2005 <= day.year <= 2012:
                continue
            gaps = [float(r[f'ICI{i}']) for i in range(1,n)]
            if min(gaps) <= 0:
                continue
            t = micros(np.cumsum([0.] + gaps))
            if len(set(t)) == n and (day,t) not in seen:
                seen.add((day,t))
                yield day, t, key, 'NOISE' in r['CodaType'].upper()


def singles(name, events):
    output = []
    for day, t, key in events:
        possible = t[1]-t[0] < 150000
        y, alert = decode(t)
        union = union_veto(t)
        keep = alert and not copy_veto(t,y)
        output.append((day, int(possible), int(alert), int(keep), int(keep and not union)))
        if alert:
            print(name, 'flag', day, key, fmt(y), keep, 'union veto', union)
    print(name, 'days total possible alerts after-label after-both', len({q[0] for q in output}),
          len(output), *np.sum([q[1:] for q in output], axis=0))


def controls(recs, old):
    lone = []
    for rows in recs.values():
        for c in rows:
            if not 6 <= c.n <= 14 or len(c.clicks) != c.n:
                continue
            if any(r != c and r.start <= c.end and c.start <= r.end for r in rows):
                continue
            t = micros(c.clicks)
            if len(set(t)) != c.n:
                print('rounded collision in isolated row', c.tag, c.line)
                continue
            lone.append((c.tag,t,c.line))
    singles('S19A isolated', lone)
    for k in (None, True, False):
        singles('S01 noise='+str(k),
                [(d,t,id_) for d,t,id_,noisy in old if len(t)>=6 and k in (None,noisy)])


def deletion(cases):
    outcomes = []
    print('post-score union screen, other line, alert, surviving either veto, exact')
    receipts = []
    for a,b,t,h,_,reason in cases:
        if reason:
            continue
        y, alert = decode(t)
        u = union_veto(t)
        c = copy_veto(t,y)
        receipts.append([u,alert,c and alert,u and alert,alert and not (c or u),
                         alert and not (c or u) and h == y])
        if u or b.line in PRIORITY:
            print('review', a.tag, a.line, b.line, 'union', u, 'alert', alert,
                  'kept', alert and not (c or u), 'exact', h == y)
        cuts = []
        for i in range(len(t)):
            x, z = t[:i]+t[i+1:], canon(h[:i]+h[i+1:])
            if min(sum(z),len(z)-sum(z)) < 3 or x[z.index(1)]-x[0] >= 150000:
                continue
            _,_,_,_,right,partial,_,_ = score(x,z)
            cuts.append(right+partial)
        if cuts:
            outcomes.append(np.array(cuts))
    print('union / alert / vetoed by labels / vetoed by union / kept / kept exact',
          *np.sum(receipts, axis=0))
    print('drop-one, pairs, variants, exact local constant odd-even',
          len(outcomes), sum(map(len,outcomes)), *np.vstack(outcomes)[:,:3].sum(axis=0).astype(int))
    print('by pair exact, partial', ave(np.mean([v.mean(axis=0) for v in outcomes], axis=0)))
    print('worst drop per pair', ave(np.mean([v.min(axis=0) for v in outcomes], axis=0)))


def challenge(old):
    rows = [(day,t) for day,t,_,noise in old if len(t)==5 and not noise]
    print('historical anchors and days', len(rows), len(set(d for d,_ in rows)))
    stats = defaultdict(list)
    for i, (day,t) in enumerate(rows):
        j = (i+1)%len(rows)
        while rows[j][0] == day:
            j = (j+1)%len(rows)
        for arm, z in [('same', t), ('different', rows[j][1])]:
            for rate in (100,101):
                for ms, lost in product((37,83,121), (3,5)):
                    shifted = [ms*1000 + round(v*rate/100) for k,v in enumerate(z,1) if k!=lost]
                    if any(abs(a-b) < 20000 for a in t for b in shifted):
                        continue
                    x = tuple(sorted((*t,*shifted)))
                    u = union_veto(x)
                    labels, alert = decode(x)
                    c = alert and copy_veto(x, labels)
                    stats[arm,rate].append((day,lost,u,alert,c,u and alert,alert and not (u or c)))
    print('arm rate lost total eligible union alert labelVeto unionVeto kept days dateMeanUnion')
    for (arm,rate), data in sorted(stats.items()):
        for k in (0,3,5):
            selected = [v for v in data if not k or v[1]==k]
            totals = np.sum([v[2:] for v in selected],axis=0)
            days = defaultdict(list)
            for d,_,u,*_ in selected:
                days[d].append(u)
            print(arm,rate,k,len(rows)*(3 if k else 6),len(selected),*totals,len(days),
                  f'{np.mean([np.mean(x) for x in days.values()]):.6f}')


def main(root, first=False):
    files = inputs(root)
    tags, recs = s19(files[CSV])
    primary = near(tags)
    external = near(may(files))
    assert primary[:2] == (65, 2559) and len(primary[2]) == 116
    assert len(external[2]) == 8
    panels = []
    for q, name in ((primary,'S19A'), (external,'S04')):
        print(q[0], q[1], len(q[2]))
        panels.append(audit(q[2], name))
    if not first:
        for cases in panels:
            deletion(cases)
        old = list(historical(files['S01/DominicaCodas.csv']))
        controls(recs, old)
        challenge(old)


if __name__ == '__main__':
    main(Path(sys.argv[1]), '--first' in sys.argv)
