#!/usr/bin/env python3
"""T-1699 (experiments/dialect-map) with many other sets of days left out: how often does its p for "choice" fall below its limit of .025?

  other_days.py TABLE [SETS [JOBS]]     TABLE is pacific_coda_data.csv of S02; 400 sets and 4 processes if not given

Each set holds whole days outside the coarse time, drawn at random until about as many rows are gone as there are coarse ones. Needs numpy and pandas. 400 sets take about two minutes.
"""
import hashlib, importlib.util, multiprocessing, random, sys
from pathlib import Path
import numpy as np, pandas as pd

HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import coarse


def one(job):
    """For each set: seed, rows left out, pairs of sites, sites, change from 500 to 10,000 km in %, p. Everything after the choice of days is the published program."""
    path, need, seeds = job; spec = importlib.util.spec_from_file_location("score", HERE.parent / "dialect-map/score.py"); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    m.SHA = hashlib.sha256(Path(path).read_bytes()).hexdigest(); full = pd.read_csv(path, low_memory=False); by, out = {}, []
    for i, text in full.date.items():
        d = coarse.day(str(text))
        if d and not coarse.FIRST <= d <= coarse.LAST: by.setdefault(d, []).append(i)
    for seed in seeds:
        left, drop, order = need if seed else 0, [], sorted(by); random.Random(seed).shuffle(order)
        for d in order:
            if left <= 0: break
            if len(by[d]) <= left + 20: left -= len(by[d]); drop += by[d]
        cut = full.drop(index=drop); m.pd = type("pd", (), {"read_csv": staticmethod(lambda *a, **k: cut.copy()), "to_numeric": pd.to_numeric, "DataFrame": pd.DataFrame, "get_dummies": pd.get_dummies})
        sites, pairs = m.read(path); t = m.Test(sites, pairs, "choice"); rng = np.random.default_rng(1); real = t.slope(np.arange(len(t.log))); null = np.array([t.slope(t.deal(rng)) for _ in range(2000)])
        out.append((seed, len(drop), len(t.y), len(set(t.i) | set(t.j)), 100 * (real - null.mean()) * m.FAR / t.y.mean(), (1 + np.sum(np.abs(null - null.mean()) >= abs(real - null.mean()))) / 2001))
    return out


def main(path, sets=400, jobs=4):
    head, rows = coarse.read(path); need = sum(coarse.coarse(head, rows)[0]); seeds = list(range(sets + 1))
    with multiprocessing.Pool(jobs) as pool: r = sorted(x for part in pool.imap_unordered(one, [(path, need, seeds[i::jobs]) for i in range(jobs)]) for x in part)
    print("nothing left out: {} rows less, {} pairs of {} sites, {:+.1f}% from 500 to 10,000 km, p {:.4f}".format(*r[0][1:])); v = np.array(r[1:])
    up = v[:, 4] > 0; p = v[:, 5]; print(f"{len(v)} other sets of days, {v[:, 1].min():.0f} to {v[:, 1].max():.0f} rows less: p below .025 in {np.mean(up & (p < .025)):.1%}, .0166 or below in {np.mean(up & (p <= .0166)):.1%}")
    for name, k, form in (("p", 5, ".4f"), ("change from 500 to 10,000 km in %", 4, "+.1f"), ("sites", 3, ".0f")): print(f"{name}: " + ", ".join(f"{q:.0%} {np.quantile(v[:, k], q):{form}}" for q in (.05, .25, .5, .75, .95)))


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3, 4) or sys.argv[1] == "--help": print(__doc__); sys.exit(sys.argv[1:] != ["--help"])
    main(sys.argv[1], *map(int, sys.argv[2:]))
