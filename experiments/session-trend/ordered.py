"""The planned scores without days whose numbers are not in time order. Written after order.py.

Usage: python3 -I experiments/session-trend/ordered.py S02.csv S782M.csv S01.csv
Leaves out Dominica 2005 to 2010 and every day with fewer than half the shuffled steps down.
"""
import importlib.util
import pathlib
import sys

import numpy as np
import pandas as pd


def load(name):
    spec = importlib.util.spec_from_file_location(name, pathlib.Path(__file__).with_name(name + ".py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


score, order = load("score"), load("order")

a, b, c = (pd.read_csv(p, low_memory=False) for p in sys.argv[1:4])
a = a[a.date.str.len() == 10]
year = c.Date.str[-4:].astype(int)
c = c[year >= 2011]
tables = (("Pacific", a, a["loc"] + a.date, score.serial(a.coda_number), a.nclicks),
          ("Mediterranean", b, b["loc"] + b.date, b.codanum, b.nclicks), ("Dominica", c, c.Date.str.replace("-", "/"), c.codaNUM2018, c.nClicks))
clean = []
for sea, d, day, number, n in tables:
    t = order.days(pd.DataFrame(dict(set=sea, day=day, order=number, n=n)).dropna())
    bad = set(t.day[t.down < .5 * t.shuffled])
    clean.append(d[~day.isin(bad)])
    print(f"{sea}: days left out for order {len(bad)}")
queue = list(clean)
score.pd = type("P", (), {**{k: getattr(pd, k) for k in ("DataFrame", "concat", "to_numeric", "factorize")}, "read_csv": staticmethod(lambda p, **k: queue.pop(0))})
days = score.read(sys.argv[1:4])
rng = np.random.default_rng(3)
for k in days:
    v = {s: np.array([score.slope(*d[2:]) for d in days[k] if d[0] == s]) for s in score.SEAS}
    v = {s: x[np.isfinite(x)] for s, x in v.items()}
    for s in score.SEAS:
        print(score.show(f"{k} {s}", v[s], rng))
    print(score.show(f"{k} Mediterranean + Dominica", np.concatenate([v[s] for s in score.SEAS[1:]]), rng))
    print(score.show(f"{k} all three", np.concatenate(list(v.values())), rng))
