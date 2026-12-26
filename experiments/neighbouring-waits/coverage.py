"""Post-score checks of support in the stratum outside the mirror sample."""
import csv
from collections import defaultdict
from copy import copy
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from endpoints import three
from score import L, M, Panel, matching


def credit(rows, root):
    # A B end identifies an origin, a B start a return. Require unique locators.
    with (root/'S19A'/'dswp-2014-2016-retagged-maor-2025.csv').open(encoding='utf-8-sig', newline='') as f:
        lookup = {i: (r['REC'], r['Bout']) for i, r in enumerate(csv.DictReader(f), 2)}
    loc = defaultdict(list)
    for w in rows:
        if w.focal == 1:
            loc[w.tag, w.start, 'start'].append(lookup[w.line])
            if w.complete:
                loc[w.tag, w.end, 'end'].append(lookup[w.line])

    def same(a, b):
        groups = [loc[w[0], t, k] for w in (a, b)
                  for t, k in [(w[1], 'end'), (w[1]+w[2], 'start')]]
        return all(len(q) == 1 and all(q[0]) and q == groups[0] for q in groups)
    return same


def summary(k, vals):
    print(k, len(vals), vals.count(1), vals.count(-1), sum(vals),
          f'{np.mean(vals):+.6f}' if vals else '-')


def run(root, name):
    p = Panel(root, name)
    if name == 'home':
        rows = L.load(root)[0]
        same = credit(rows, root)
    else:
        rows = M.load(root)
    by_unit = defaultdict(list)
    for w in rows:
        by_unit[w.unit].append(w)
    raw = {u: L.Tag(v).on for u, v in by_unit.items()}
    screen = L.screened(rows, by_unit)
    out = defaultdict(list)
    omit = copy(p)
    omit.strict = np.zeros_like(p.strict)
    diff = np.zeros_like(p.mate, float)
    for i, j in zip(*np.where(p.strict)):
        a, b = p.iv[p.case[i]], p.iv[p.opp[i, j]]
        unit = a[0]
        args = a[1], b[1], a[2], b[2], p.sec
        u, v, e, mirror, inside = three(raw[unit], *args, 'raw')
        assert u == p.x[p.first[i], 4] and e == p.x[p.mate[i, j], 4]
        out['full'].append(u-v)
        if name == 'home' and same(a, b):
            out['same REC Bout full'].append(u-v)
        if name == 'may':
            out['full '+unit].append(u-v)
        if mirror:
            continue
        omit.strict[i, j] = True
        diff[i, j] = u-v
        out['omitted'].append(u-v)
        if inside:
            out['omitted >=1s'].append(u-v)
        for label, t in [('screen', screen[unit].on), ('buffer', raw[unit])]:
            h, l = three(t, *args, label)[:2]
            out['omitted '+label].append(h-l)
        out[p.date[i]].append(u-v)
        if name == 'home' and same(a, b):
            out['same REC Bout omitted'].append(u-v)
        if name == 'may':
            out['omitted '+unit].append(u-v)
    if name == 'may':
        for sample in ('full', 'omitted'):
            by_sheet = [out[sample+' '+u] for u in sorted(set(p.unit))]
            margins = [sum(out[sample])-sum(sub) for sub in by_sheet if sub]
            print(sample, 'one sheet deleted, net range', min(margins), max(margins))
    print(name, 'N short-only long-only net mean')
    for k in sorted(out):
        summary(k, out[k])
    matching(omit, diff)


if __name__ == '__main__':
    for variant in ('home', 'may', 'clean', 'views'):
        run(Path(sys.argv[1]), variant)
