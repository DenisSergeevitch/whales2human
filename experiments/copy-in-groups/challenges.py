"""Post hoc checks suggested by independent reviewers. See plan addendum."""
import csv
from fractions import Fraction as F
from importlib.util import module_from_spec, spec_from_file_location
from math import comb, prod
from pathlib import Path
import runpy
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
spec = spec_from_file_location("sim", HERE / "simulate.py")
sim = module_from_spec(spec)
spec.loader.exec_module(sim)
e = sim.e
rng = np.random.Generator(np.random.PCG64(287525))


def matched_moments(rows, a, b):
    w = (b-.30)/(b-a)
    assert abs((.30-a)*(b-.30)-.0525) < 1e-12
    indices, n = sim.partition(rows, 'group')
    blocks, observed = sim.design(rows, True)
    scores = []
    for _ in range(sim.N//sim.BATCH):
        theta = np.where(rng.random((sim.BATCH, n)) < w, a, b)
        on = rng.random((sim.BATCH, len(rows))) < theta[:, indices]
        t = np.zeros(sim.BATCH)
        for ix, x, h, f in blocks:
            v = rng.permuted(np.broadcast_to(h, (sim.BATCH, len(h))), axis=1)
            y = np.where(on[:, ix], v, x)
            t += ((y == v)-f[y]).sum(axis=1)
        scores.append(t)
    sim.describe(f'{a}/{b}', np.concatenate(scores) <= observed+1e-9)


def forced(rows):
    # Under the primary shuffle the count of H != P in each group is fixed.
    conflict = [o for o in rows if o['P'] != o['H']]
    ns = [len(g) for g in e.buckets(conflict, lambda o: o['grp'])]
    m = sum(o['X'] == o['H'] for o in conflict)
    print("conflicts per contributing group", ns, "matches", m)
    q = F(3, 10)
    def rising(x, n):
        return prod(x+i for i in range(n))
    for k in (None, 9, 3, 1, 0):
        p = [1]
        for n in ns:
            if k is None:
                d = [comb(n, j)*q**j*(1-q)**(n-j) for j in range(n+1)]
            elif k:
                d = [comb(n, j)*rising(q*k, j)*rising((1-q)*k, n-j)/rising(k, n)
                     for j in range(n+1)]
            else:
                d = [1-q]+[0]*(n-1)+[q]
            assert sum(d) == 1
            p = e.convolve(p, d)[:m+1]
        print("k", k, "Pr(forced <= matches)", f"{float(sum(p)):.9f}")


def variations(rows, source):
    read = runpy.run_path(str(HERE / "second.py"))["select"]
    other = read(source, HERE.parent / "behaviour-labels/deployments.csv")
    with open(source, encoding='utf-8-sig') as src:
        raw = list(csv.DictReader(src))
    native, clear, days = [], [], []
    assert len(rows) == len(other)
    for o, c in zip(rows, other):
        assert (o['tag'], o['t'], o['prev']) == (c.tag, c.x.start, c.p.start)
        assert [o[k] for k in 'PHX'] == ['other' if v.kind == 'pool' else v.kind
                                        for v in (c.p, c.h, c.x)]
        native.append(dict(o, **{k:raw[v.key]['guy_coda_type']
                                 for k, v in zip('PHX', (c.p, c.h, c.x))}))
        h = raw[c.h.key]
        if not (h['REC'] == 'sw061b00' and float(h['Whale']) == 2):
            clear.append(o)
        days.append(dict(o, grp=o['date']))
    for label, data in [('native', native), ('omit ambiguous H', clear), ('date', days)]:
        print(label)
        e.report(data, True, False)


if __name__ == '__main__':
    sample = e.select(sys.argv[1])
    for group in (sample, [o for o in sample if o['tag'] != 'sw061b']):
        print("n", len(group), "lower/upper hits fraction Wilson95 Wilson95/100")
        for a, b in [(0, .475), (.225, 1), (.05, .51), (.20, .825)]:
            if group is sample or (a > 0 and b < 1):
                matched_moments(group, a, b)
    forced(sample)
    variations(sample, sys.argv[1])
