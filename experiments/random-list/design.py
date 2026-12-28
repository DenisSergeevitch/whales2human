"""T-3813. Binary adjacency under planned reinspection. Only standard library."""
import csv
import sys
from collections import Counter
from decimal import Decimal
from fractions import Fraction as Q
from hashlib import sha256
from itertools import groupby, pairwise
from math import sqrt
from pathlib import Path

DIGEST = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
TAGS = '106a 114a 119a 061b 078a 085a 090a 091a 097a 100a 103a 115b 133a 134a'.split()
RATES = [Q(1, 4), Q(1, 2), Q(3, 4)]


def equal(bits):
    return sum(a == b for a, b in pairwise(bits))


def estimate(tagged, p):
    """One block. Uppercase A for first list, B for newly sampled marks."""
    if not 0 < p <= 1 or not tagged or tagged[0][0] != 'A' or tagged[-1][0] != 'A':
        raise ValueError('need a valid rate and anchors')
    z = [Q(0), Q(0)]
    score = Q(0)
    for kind, bit in tagged:
        if kind not in ('A', 'B') or bit not in ('0', '1'):
            raise ValueError('use A0, A1, B0 or B1')
        weight = Q(1) if kind == 'A' else Q(1) / p
        score += z[int(bit)] * weight
        z = [(1 - weight) * x for x in z]
        z[int(bit)] += weight
    return score


def inspect(first, restored, p):
    """One block. restored[i] is the audited interior after first[i] (possibly empty)."""
    if not 0 < p <= 1 or not first or any(i < 0 or i >= len(first)-1 for i in restored):
        raise ValueError('invalid audit design')
    change = sum(equal(first[i] + bits + first[i+1]) - int(first[i] == first[i+1])
                 for i, bits in restored.items())
    return equal(first) + Q(change) / p


def coeff(bits):
    """Integer variance coefficients by degree and squared whole-gap change."""
    n = len(bits) - 2
    assert n >= 0
    coef = Counter({1: n})
    cuts = [i for i, (a, b) in enumerate(pairwise(bits)) if a != b]
    for ix, a in enumerate(cuts):
        for b in cuts[ix + 1:]:
            if b - a >= 2:
                coef[b-a] += 4
    return coef, (equal(bits) - int(bits[0] == bits[-1])) ** 2


def variance(coef, r):
    return sum((v * r**k for k, v in coef.items()), Q(0))


def blocks(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError('S19A version mismatch')
    inputs = {key: [] for key in TAGS}
    with path.open(encoding='utf-8-sig', newline='') as f:
        for row in csv.DictReader(f):
            key = row['Tag'].removeprefix('sw')
            if key in inputs:
                inputs[key].append((Decimal(row['TsTo']), row['REC'], row['Focal']))
    for key, records in inputs.items():
        bits = ''
        for time, chunk in groupby(sorted(records), key=lambda x: x[0]):
            rows = list(chunk)
            _, rec, role = rows[0]
            bad = len(rows) != 1 or role not in ('0.0', '1.0')
            if bits and (bad or rec != last or time - prev > 10):
                yield key, bits
                bits = ''
            if not bad:
                bits += role[0]
                prev, last = time, rec
        if bits:
            yield key, bits


def gaps(bits, hide_switch):
    a = 0
    for b in range(1, len(bits)):
        if b == len(bits)-1 or (bits[b] != bits[b-1]) != hide_switch:
            yield bits[a:b+1]
            a = b


def panel(data, hide_switch, omit=None):
    words = [x for key, x in data if key != omit]
    parts = [gap for x in words for gap in gaps(x, hide_switch)]
    edges = sum(len(x)-1 for x in words)
    count = sum(map(equal, words))
    first = sum(x[0] == x[-1] for x in parts)
    runs = Counter(len(x)-2 for x in parts)
    assert sum(len(x)-1 for x in parts) == edges
    terms = [coeff(x) for x in parts]
    if omit is None:
        print('edges,full_equal,A_edges,A_equal,hidden,max_hidden', edges, count,
              len(parts), first, edges-len(parts), max(runs))
        print('hidden_per_gap:frequency', *(f'{n}:{v}' for n,v in sorted(runs.items())))
    for p in RATES if omit is None else RATES[:1]:
        r = (1-p)/p
        v = [variance(c, r) for c, _ in terms]
        w = [r * delta for _, delta in terms]
        a, b = sum(v), sum(w)
        assert a and b
        ok = (4*b < a and 400*b < edges**2)
        print(omit or 'all', str(p), edges, a, b, f'{sqrt(a):.5f}', f'{sqrt(b):.5f}',
              f'{sqrt(b/a):.7f}', f'{sqrt(b)/edges:.6f}', f'{float(max(v)/a):.6f}',
              f'{float(max(w)/b):.6f}', int(ok))


def main(path):
    data = list(blocks(path))
    print('tags,blocks,marks,edges', len({k for k,_ in data}), len(data),
          sum(len(x) for _, x in data), sum(len(x)-1 for _, x in data))
    assert (len(data), sum(len(x) for _, x in data)) == (221, 2888)
    for hide in (True, False):
        print('hide', 'switch' if hide else 'repeat')
        print('omit p edges Var_event Var_gap SD_event SD_gap SD_ratio gap_per_edge',
              'max_event_share max_gap_share passes')
        panel(data, hide)
        for tag in TAGS:
            panel(data, hide, tag)


if __name__ == '__main__':
    if len(sys.argv) >= 3 and sys.argv[1] == 'score':
        print(estimate(sys.argv[3:], Q(sys.argv[2])))
    else:
        main(Path(sys.argv[1]))
