"""End-to-end source coverage in the published ADEON pulse simulation."""
import csv
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, product
from math import comb
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[1]
HASH = {
    'adeon-spacing/planted-hosts.csv': '781ed2bbfcd2d08189691b7d6887253e631abaed2f0a8db64c9f091b84ec53f1',
    'adeon-spacing/planted.csv': 'ce71a1fd31eb74b79a0187ae3a1d8549072db65d07ad0185fd01cf8d95efcc0a',
    'adeon_spacing_planted.py': '6ec72356788a4be12a5aaac82bfa9690b658c6b3d833090924cf0245e0f16e59',
}
STAGES = ('row', 'first', 'second', 'both', 'accepted')


class Source(NamedTuple):
    far: int | None
    release: bool


class Host(NamedTuple):
    date: str
    recorder: str
    kind: str
    members: tuple[Source, ...]


def records(name):
    with (ROOT / 'adeon-spacing' / name).open(newline='') as fp:
        return list(csv.DictReader(fp))


def stages(row):
    a, b = row['first_ms'], row['second_ms']
    agree = bool(a and b and abs(Decimal(a) - Decimal(b)) <= Decimal('0.30'))
    return True, bool(a), bool(b), bool(a and b), agree


def summary(rows):
    return tuple(any(stages(row)[i] for row in rows) for i in range(len(STAGES)))


def roster():
    for name, digest in HASH.items():
        assert sha256((ROOT / name).read_bytes()).hexdigest() == digest
    hosts = {int(row['seed']): row for row in records('planted-hosts.csv')}
    assert set(hosts) == set(range(144))
    assert len({h['path'] for h in hosts.values()}) == 144
    rows = defaultdict(list)
    accepted = Counter()
    for row in records('planted.csv'):
        s, i = int(row['seed']), int(row['whale'])
        assert 0 <= i <= 2 and Path(hosts[s]['path']).stem == row['host']
        bare = (s + i) % 4 == 0
        assert int(row['one_pulse']) == bare
        assert int(row['far_exit']) == (10 * Decimal(row['exit_ms']) > Decimal(row['whale_ms']))
        rows[s, i].append(row)
        if stages(row)[-1]:
            accepted['bare' if bare else 'far' if int(row['far_exit']) else 'near'] += 1
    assert accepted == {'bare': 1, 'far': 29, 'near': 95}
    panel = []
    fresh = Counter()
    for seed, host in sorted(hosts.items()):
        members = []
        for i in range(3):
            data = rows[seed, i]
            bare = (seed + i) % 4 == 0
            far = int(data[0]['far_exit']) if data else None
            assert all(int(row['far_exit']) == far for row in data)
            got = summary(data)
            group = 'bare' if bare else 'unknown' if far is None else 'far' if far else 'near'
            fresh[group, 'total'] += 1
            for label, flag in zip(STAGES, got):
                fresh[group, label] += flag
            if not bare:
                members.append(Source(far, got[-1]))
        date = Path(host['path']).stem.split('.')[1][:8]
        panel.append(Host(date, host['recorder'], host['kind'], tuple(members)))
    assert fresh['bare', 'total'] == 108 and sum(len(h.members) for h in panel) == 324
    print('Accepted trains', sorted(accepted.items()))
    print('Distinct sources: total', *STAGES, 'no_row row_without_release')
    for group in ('bare', 'near', 'far', 'unknown'):
        total = fresh[group, 'total']
        print(group, total, *(fresh[group, k] for k in STAGES),
              total - fresh[group, 'row'], fresh[group, 'row'] - fresh[group, 'accepted'])
    return panel


def hypergeom(groups, observed):
    """Uniformly choose the far positions in each host, convolve count polynomials."""
    coeff = [1]
    denom = 1
    expected = Fraction(0)
    for n, f, k in groups:
        terms = [comb(k, i) * comb(n-k, f-i) for i in range(min(f, k) + 1)]
        assert sum(terms) == comb(n, f)
        nxt = [0] * (len(coeff) + len(terms) - 1)
        for i, x in enumerate(terms):
            for j, y in enumerate(coeff):
                nxt[i+j] += x * y
        coeff = nxt
        denom *= sum(terms)
        expected += Fraction(f * k, n)
    assert sum(coeff) == denom
    assert sum(i * w for i, w in enumerate(coeff)) == expected * denom
    return expected, Fraction(sum(coeff[:observed+1]), denom)


def enumerate_tail(groups, observed):
    """Independently choose recovered subsets, keeping the far flags fixed."""
    ways = {0: 1}
    total = 1
    for n, f, k in reversed(groups):
        choices = [sum(i < f for i in choice) for choice in combinations(range(n), k)]
        total *= len(choices)
        nxt = Counter()
        for hit in choices:
            for j, w in ways.items():
                if j + hit <= observed:
                    nxt[j + hit] += w
        ways = nxt
    return Fraction(sum(ways.values()), total)


def complete(panel, unknown):
    groups = []
    far_count = 0
    for host in panel:
        labels = [m.far if m.far is not None else next(unknown) for m in host.members]
        assert all(not m.release or m.far is not None for m in host.members)
        far_count += sum(m.release and f for m, f in zip(host.members, labels))
        groups.append((len(labels), sum(labels), sum(m.release for m in host.members)))
    n, f, k = map(sum, zip(*groups))
    mean, p = hypergeom(groups, far_count)
    assert p == enumerate_tail(groups, far_count)
    gap = None if f in (0, n) else Fraction(k-far_count, n-f) - Fraction(far_count, f)
    return n, f, k, far_count, gap, mean, p


def limits(panel):
    return [complete(panel, iter([i] * 432)) for i in (0, 1)]


def tests():
    row = {'first_ms': '3.1', 'second_ms': '3.4'}
    assert summary([row, row])[-1] and not summary([])[-1]
    toy = [Host('', '', '', (Source(0, True), Source(1, True))),
           Host('', '', '', (Source(1, False), Source(0, True), Source(None, False))),
           Host('', '', '', (Source(None, False), Source(1, True)))]
    cases = [complete(toy, iter(bits)) for bits in product([0, 1], repeat=2)]
    low, high = limits(toy)
    assert low[4] == min(r[4] for r in cases) and high[4] == max(r[4] for r in cases)
    assert low[6] == max(r[6] for r in cases) and high[6] == min(r[6] for r in cases)
    assert complete(toy[:1], iter(()))[6] == 1
    print('Toy roster and completion checks passed')


def show(label, panel):
    lo, hi = limits(panel)
    n, f, k, y, gap, mean, p = lo
    assert gap is None or hi[4] is None or gap <= hi[4]
    assert hi[6] <= p
    def percent(fraction):
        return 'undefined' if fraction is None else f'{100*float(fraction):.2f}'

    print(label, len(panel), n, f, hi[1], k-y, y, f'{100*f/n:.2f}', f'{100*hi[1]/n:.2f}',
          percent(Fraction(y, k) if k else None), percent(gap), percent(hi[4]),
          f'{float(mean):.3f}', f'{float(hi[5]):.3f}', f'{float(hi[6]):.8g}', f'{float(p):.8g}')
    return gap, p


def main():
    tests()
    panel = roster()
    print('label hosts sources far_min far_max near_recovered far_recovered',
          'initial_far_percent_min max recovered_far_percent near_advantage_pp_min max',
          'expected_far_min max tail_min max')
    primary = [show('all', panel)]
    kind = [show(k, [h for h in panel if h.kind == k]) for k in ('quiet', 'busy')]
    for recorder in sorted({h.recorder for h in panel}):
        show(recorder, [h for h in panel if h.recorder == recorder])
        show('omit_' + recorder, [h for h in panel if h.recorder != recorder])
    show('without_encounter', [h for h in panel if not '20191028' <= h.date <= '20191104'])
    for date in sorted({h.date for h in panel}):
        primary.append(show('omit_' + date, [h for h in panel if h.date != date]))
    print('Overall and each date omission pass:',
          all(g >= Fraction(1, 10) and p <= Fraction(1, 20) for g, p in primary))
    print('Quiet and busy positive:', all(g > 0 for g, p in kind))


if __name__ == '__main__':
    main()
