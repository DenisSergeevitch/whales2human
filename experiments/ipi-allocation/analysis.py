"""Blockwise one-to-one retrieval. Run from the repository root, Python 3.11+."""
import csv
import hashlib
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal as D
from functools import cache
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / 'dual-viewpoint-ipi/full-tracks.tsv'
HASH = '499a4f8bd112d4b455c8210cc2aeefd728d3b20781237015ccf4fabe52cc596b'
TOL = D('.15')  # ms for pulses, s for click intervals
RULES = ('joint', 'mutual', 'global')


def read():
    raw = SOURCE.read_bytes().replace(b'\r\n', b'\n')
    assert hashlib.sha256(raw).hexdigest() == HASH
    data, blocks = {}, defaultdict(dict)
    for line, r in enumerate(csv.DictReader(raw.decode().splitlines(), delimiter='\t'), 2):
        block = blocks[r['file_name'], int(r['block_idx'])]
        idx = int(r['track_idx'])
        assert idx not in block
        block[idx] = line
        data[line] = r
        r['week'] = r['ocean'], r['iso_week']
        r['utc'] = datetime.fromisoformat(r['block_utc']).strftime('%G-W%V')
        for key in ['med_ici_s', 'd1_ipi_ms', 'd2_ipi_ms', 'e1_ipi_ms', 'e2_ipi_ms']:
            r[key] = D(r[key])
            assert r[key].is_finite()
    assert len(data) == 561
    costs = []
    for group in blocks.values():
        assert len({data[i]['week'] for i in group.values()}) == 1
        block = {}
        for i in group.values():
            a = data[i]
            edges = {}
            for j in group.values():
                b = data[j]
                if abs(a['med_ici_s'] - b['med_ici_s']) <= TOL:
                    edges[j] = max(abs(a['d1_ipi_ms'] - b['e2_ipi_ms']),
                                   abs(a['e1_ipi_ms'] - b['d2_ipi_ms']))
            if len(edges) >= 2:
                block[i] = edges
        if block:
            costs.append(block)
    return data, len(blocks), costs


def size(edges, forbidden=None):
    """Maximum number of links, via alternating paths."""
    left = {}

    def extend(i, seen):
        for j in edges[i]:
            if j in seen or (i, j) == forbidden:
                continue
            seen.add(j)
            if j not in left or extend(left[j], seen):
                left[j] = i
                return True
        return False

    for i in edges:
        extend(i, set())
    return len(left)


def intersection(edges):
    """Independent check. Keep all optimal branches, intersect their common links."""
    rows = list(edges)

    @cache
    def solve(k, used):
        if k == len(rows):
            return 0, frozenset()
        i = rows[k]
        best, forced = solve(k + 1, used)  # allow skipping this row
        for j in edges[i]:
            if j in used:
                continue
            count, pairs = solve(k + 1, used | {j})
            count += 1
            pairs = pairs | {(i, j)}
            if count > best:
                best, forced = count, pairs
            elif count == best:
                forced = forced & pairs
        return best, forced

    return solve(0, frozenset())


@cache
def choices(graph):
    edges = dict(graph)
    incoming = Counter(j for targets in edges.values() for j in targets)
    joint = {i: row[0] for i, row in graph if len(row) == 1}
    mutual = {i: j for i, j in joint.items() if incoming[j] == 1}
    n = size(edges)
    forced = {(i, j) for i, row in graph for j in row if size(edges, (i, j)) < n}
    assert (n, forced) == intersection(edges)
    assert mutual.items() <= forced
    return joint, mutual, dict(forced)


def trial(block, tol, stress):
    graph = tuple((i, tuple(j for j, d in row.items() if d <= tol))
                  for i, row in block.items())
    original = choices(graph)
    for i in block:
        reduced = tuple((r, tuple(j for j in row if j != i)) for r, row in graph)
        missing = choices(reduced)
        extra = []
        if stress:
            for k in block:
                if k != i:
                    extra.append(choices(tuple(pair for pair in reduced if pair[0] != k)))
        yield i, [(original[m].get(i), missing[m].get(i), any(i in x[m] for x in extra))
                  for m in range(3)]


def counts(cases):
    ok = sum(link == i for i, (link, _, _) in cases.items())
    issued = sum(link is not None for link, _, _ in cases.values())
    missing = sum(hide is not None for _, hide, _ in cases.values())
    both = sum(extra for _, _, extra in cases.values())
    return len(cases), ok, issued, missing, both


def rates(nums):
    n, ok, take, false, both = nums
    return ok/take if take else float('nan'), take/n, false/n, both/n


def passes(nums):
    n, ok, take, false, _ = nums
    return take > 0 and 10*ok >= 9*take, 4*take >= n, 10*false <= n


def summary(nums):
    n, ok, take, false, both = nums
    pct = ' '.join(f'{rate:.2%}' if rate == rate else 'NA' for rate in rates(nums))
    return f'{n} {ok} {take-ok} {take} {n-take} {false} {both} | {pct}'


def report(data, cases):
    print('rule N correct wrong issued abstain hide double | precision coverage hide/N double/N')
    for k, name in enumerate(RULES):
        print(name, summary(counts({i: v[k] for i, v in cases.items()})))
    forced = {i: v[2] for i, v in cases.items()}
    extra = [(i, g[0]) for i, (_, m, g) in cases.items()
             if m[0] is None and g[0] is not None]
    print('global additions to mutual (query, selected line):', extra)
    print('global errors (query, selected line):',
          [(i, j) for i, (j, _, _) in forced.items() if j not in (None, i)])
    print('substitutions (hidden column, selected line):',
          [(i, j) for i, (_, j, _) in forced.items() if j is not None])
    for field in ('week', 'deployment'):
        groups = sorted({data[i][field] for i in forced})
        omits = [counts({i: v for i, v in forced.items() if data[i][field] != group})
                 for group in groups]
        print(field, len(groups), 'omission ranges for global', ' '.join(
            f'{min(a):.2%}..{max(a):.2%}' for a in zip(*map(rates, omits))))
        if field == 'week':
            for group in groups:
                sub = {i: v for i, v in forced.items() if data[i][field] == group}
                print(*group, summary(counts(sub)))


def main():
    assert choices(((1, (1, 2)), (2, (1, 2))))[2] == {}
    assert choices(((1, (1, 2)), (2, (2,)))) == ({2: 2}, {}, {1: 1, 2: 2})
    assert choices(((1, (2,)), (2, (2,))))[2] == {}
    data, nblocks, costs = read()
    fixed = dict(case for block in costs for case in trial(block, TOL, True))
    print('tracks', len(data), 'blocks', nblocks, 'eligible', len(fixed),
          'eligible blocks', len(costs))
    mismatches = [i for i, v in data.items() if v['iso_week'] != v['utc']]
    print('UTC week mismatches all', mismatches, 'eligible', sorted(set(mismatches) & fixed.keys()))
    oceans = sorted({data[i]['ocean'] for i in fixed})
    panels = {o: [b for b in costs if data[next(iter(b))]['ocean'] == o] for o in oceans}
    panels['pooled'] = costs
    limits = sorted({D(0)} | {d for b in costs for row in b.values() for d in row.values()})
    print('Distinct settings incl. zero', len(limits))
    simultaneous = set(limits)
    for name, blocks in panels.items():
        cases = {i: fixed[i] for b in blocks for i in b}
        print(f'\n{name} blocks {len(blocks)}')
        report(data, cases)
        by_limit = {t: counts({i: v[2] for b in blocks for i, v in trial(b, t, False)})
                    for t in limits}
        viable = {t for t, c in by_limit.items() if all(passes(c))}
        if name != 'pooled':
            simultaneous &= viable
        admissible = [t for t, c in by_limit.items() if passes(c)[0] and passes(c)[2]]
        print('All gates', len(viable), 'precision + removal', len(admissible))
        if admissible:
            best = max(admissible, key=lambda t: by_limit[t][2])
            print('Max issued subject to precision + removal, first threshold (ms)',
                  best, 'N correct issued hide', *by_limit[best][:4])
    print('Simultaneous passing settings in both oceans', len(simultaneous))
    print('Graphs verified by both algorithms incl. synthetic cases', choices.cache_info().currsize)


if __name__ == '__main__':
    main()
