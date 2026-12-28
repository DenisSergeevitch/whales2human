"""Minimum link deletions to bound within-chain pulse-spacing spans."""
from decimal import Decimal
from functools import lru_cache
import json
from pathlib import Path
import runpy

root = Path('experiments/recheck-company-identity-conflicts')
audit = runpy.run_path(str(root/'analyze.py'))


def graphs():
    audit['load'](['2022'])
    edges, cases, _ = audit['load'](sorted(set(audit['GROUPS'])-{'2022'}))
    lines = audit['git']('show', audit['BASE']+':experiments/faster-side.sha256').decode()
    expected = {p: h for h, p in (line.split() for line in lines.splitlines())}
    assert len(expected) == 22 and expected == audit['hashes']
    fixed = edges-set().union(*cases)
    near = fixed | audit['nearest'](cases)
    chosen = json.loads((root/'summary.json').read_text())['15']['best']
    ordered = sorted(edges)
    best = fixed | {ordered[k-1] for k in chosen}
    assert list(map(len, (edges, fixed, near, best))) == [407, 365, 386, 386]
    return dict(fixed=fixed, original=edges, nearest=near, repaired=best)


def limits(part):
    values = [(Decimal(str(audit['peaks'][x])), x) for x in set().union(*part)]
    lo, a = min(values)
    hi, b = max(values)
    return hi-lo, a, b


@lru_cache(maxsize=50000)
def solve(edges, limit):
    removed = set()
    for part in audit['components'](edges):
        span, a, b = limits(part)
        if span >= limit:
            path = audit['path'](audit['graph'](part), a, b)
            choices = [solve(frozenset(part-{e}), limit) | {e} for e in path]
            removed.update(min(choices, key=lambda x: (len(x), sorted(x))))
    return frozenset(removed)


def main():
    panels = graphs()
    print('graph threshold_ms components failing links_in_failing max_ms')
    for threshold in ('0.100', '0.200'):
        limit = Decimal(threshold)
        for label, edges in panels.items():
            spans = [(limits(part)[0], len(part)) for part in audit['components'](edges)]
            bad = [n for s, n in spans if s >= limit]
            print(label, limit, len(spans), len(bad), sum(bad), max(s for s, n in spans))
        fixed = panels['fixed']
        cut = solve(frozenset(fixed), limit)
        assert all(limits(p)[0] < limit for p in audit['components'](fixed-cut))
        print('minimum cuts', len(cut), 'remaining', len(fixed-cut))
        by_group = [sum(a[0] == g for a, _ in cut) for g in sorted(set(audit['GROUPS'])-{'2022'})]
        print('cuts sorted groups', *by_group)
        print('omit one range', len(cut)-max(by_group), len(cut)-min(by_group))


if __name__ == '__main__':
    main()
