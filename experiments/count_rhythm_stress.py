"""Checks thought of after the score in count_rhythm.py: could encounters that mix clans, or a few odd ones, make the link?

  python -s -E count_rhythm_stress.py DominicaCodas.csv pacific_coda_data.csv data_MedSpermWhales_RawCodas.csv
"""
import sys

import numpy as np

import count_rhythm as cr

SLOW = np.log(1.25)


def report(name, x, y, s, rng):
    print(f"{name}: {len(x)} encounters, link %+.3f, p %.4f" % cr.test(x, y, s, rng))


def strict(name, x, y, s, rng):
    """The same after leaving out each encounter in turn."""
    v = []
    for i in range(len(x)):
        k = np.arange(len(x)) != i
        v.append(cr.test(x[k], y[k], s[k], rng, 4999))
    print(f"  {name}: without one encounter the link is at least {min(r for r, _ in v):+.3f}, p at most {max(p for _, p in v):.4f}, "
          f"above .05 in {sum(p > .05 for _, p in v)} of {len(v)}")


def main():
    rows, rng = cr.pacific(sys.argv[1:4]), np.random.default_rng(cr.lf.SEED)
    base = cr.encounters(rows)
    enc, s = cr.usable(base)
    x, y = cr.means(enc, cr.last)
    report("as scored", x, y, s, rng)

    for drop in (3, 6, 10):
        far = np.hypot(cr.centred(x, s) / cr.centred(x, s).std(), cr.centred(y, s) / cr.centred(y, s).std())
        k = np.sort(np.argsort(far)[:-drop])
        report(f"without the {drop} encounters farthest from their clan", x[k], y[k], s[k], rng)

    a, b = x.copy(), y.copy()
    for v in (a, b):
        for k in np.unique(s):
            v[s == k] /= v[s == k].std(ddof=1)
    report("every clan scaled to the same spread", a, b, s, rng)

    slow = [(*e[:3], {n: g[cr.last(g) > SLOW] for n, g in e[3].items()}) for e in base]
    e2, s2 = cr.usable(slow)
    report("only codas with a last gap over 1.25 times the others", *cr.means(e2, cr.last), s2, rng)
    strict("same", *cr.means(e2, cr.last), s2, rng)

    e3, s3 = cr.usable(base, stratum=lambda e: e[:2])
    x3, y3 = cr.means(e3, cr.last)
    report("inside clan and place", x3, y3, s3, rng)
    strict("same", x3, y3, s3, rng)


if __name__ == "__main__":
    main()
