"""Assemble masked-onset forecasts. All clock calculations use exact fractions."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from statistics import median
import csv

DATES = dict(sw119='2014-04-29', sw078='2015-03-19', sw090='2015-03-31',
             sw091='2015-04-01', sw133='2016-05-12')


def source(path, digest):
    assert sha256(path.read_bytes()).hexdigest() == digest
    with path.open(encoding='utf-8-sig', newline='') as src:
        return list(csv.DictReader(src))


@dataclass
class Row:
    block: tuple
    t: F
    end: F | None
    ipi: tuple
    gap: F | None


def fetch(root):
    root = Path(root)
    table = source(root/'S19A/dswp-2014-2016-retagged-maor-2025.csv',
                   '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
    pairs = source(root/'pairs.csv', '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b')
    links = [(int(r['line']), int(r['other_line'])) for r in pairs if r['table'] == 'S19A']
    rows, streams = {}, defaultdict(list)
    for i, r in enumerate(table, 2):
        if r['Tag'][:5] not in DATES:
            continue
        t = F(r['TsTo'])
        m = int(r['nClicks'])
        gaps, pulses = [], []
        u = t
        for k in range(m):
            if k:
                g = Decimal(r[f'ICI{k}'] or 0)
                if not g.is_finite() or g <= 0:
                    break
                gaps.append(F(g))
                u += gaps[-1]
            streams[r['Tag']].append((u, i))
            z = Decimal(r[f'IPI{k+1}'] or 0)
            pulses.append(int(F(z)*120+F(1, 2)) if z.is_finite()
                          and z > Decimal('2.72') and z != 65535 else None)
        rows[i] = Row((r['Tag'], r['REC'], r['Bout']), t, u if len(gaps) == m-1 else None,
                      tuple(pulses), median(gaps) if gaps else None)
    touched = set()
    for stream in streams.values():
        stream.sort()
        for k, (t, i) in enumerate(stream):
            j = k+1
            while j < len(stream) and (stream[j][0]-t)*1000 <= 1:
                if i != stream[j][1]:
                    touched.update((i, stream[j][1]))
                j += 1
    return rows, links, touched


@dataclass
class Trial:
    a: int
    b: int
    sources: tuple
    pick: int
    rhythm: int
    forecasts: tuple
    target: F


def predict(i, ids, pulses, rows, past, flat):
    """No access to the other recorder's times beyond the four past lags."""
    t = [rows[j].t for j in ids]
    rate = 0 if flat else median((past[v]-past[u])/(t[v]-t[u])
                                 for u, v in combinations(range(4), 2))
    pred = tuple(d+rate*(rows[i].t-s) for d, s in zip(past, t))
    pi = min(range(4), key=lambda k: abs(pulses[ids[k]]-pulses[i]))
    ri = min(range(4), key=lambda k: abs(rows[ids[k]].gap-rows[i].gap))
    return pi, ri, (*pred, median(pred), pred[ri])


def build(data, reverse=False, variant='main', verify=False):
    rows, links, touched = data
    def degree_key(i, j):
        return (i, None if variant == 'unique' else rows[j].block[0])
    counts = Counter(degree_key(i, j) for a, b in links for i, j in ((a, b), (b, a)))
    blocks = defaultdict(dict)
    stats = defaultdict(Counter)
    pulses = {}
    for a, b in links:
        if reverse:
            a, b = b, a
        r = rows[a]
        day = DATES[r.block[0][:5]]
        if variant == 'no090' and day == '2015-03-31':
            continue
        st = stats[day]
        st['links'] += 1
        if counts[degree_key(a, b)] != 1 or counts[degree_key(b, a)] != 1:
            st['duplicate'] += 1
            continue
        if r.end is None or len(r.ipi) < 3:
            st['short'] += 1
            continue
        keep = [v for v in r.ipi[int(variant == 'no_first'):] if v is not None]
        if len(keep) < 3:
            st['pulse'] += 1
            continue
        if variant == 'collision' and a in touched:
            st['collision'] += 1
            continue
        pulses[a] = median(keep)
        blocks[day, *r.block, *rows[b].block][a] = b
    tests = {}
    for key, lookup in sorted(blocks.items()):
        st = stats[key[0]]
        order = sorted(lookup, key=lambda i: (rows[i].t, i))
        def difference(i):
            return 1000*(rows[lookup[i]].t-rows[i].t)
        out = []
        for i in order:
            t = rows[i].t
            past = tuple(j for j in reversed(order) if rows[j].end < t and t-rows[j].t <= 30)[:4]
            if len(past) != 4 or len({rows[j].t for j in past}) < 4:
                st['history'] += 1
                continue
            def forecast(lags):
                return predict(i, past, pulses, rows, tuple(lags[j] for j in past), variant == 'flat')
            observed = {j: difference(j) for j in past}
            pi, ri, preds = forecast(observed)
            if verify:
                # Perturb every nonhistorical B lag. Then add an affine trend
                # to every lag with A and the exogenous pairing held fixed.
                moved = {j: difference(j)+(0 if j in past else 500+j) for j in order}
                assert forecast(moved) == (pi, ri, preds)
                tilt = {j: difference(j) + 19 + F(3, 7)*rows[j].t for j in order}
                p, r, z = forecast(tilt)
                assert (p, r) == (pi, ri)
                assert [v-tilt[i] for v in z] == [v-difference(i) for v in preds]
            b = lookup[i]
            if any(rows[lookup[j]].end is None or rows[lookup[j]].end >= rows[b].t for j in past):
                st['late_B'] += 1
                if variant == 'complete':
                    continue
            out.append(Trial(i, b, past, pi, ri, preds, difference(i)))
        if out:
            tests[key] = out
            st['all'] += len(out)
            if len(out) > 1:
                st['blocks'] += 1
                st['used'] += len(out)
    return tests, stats
