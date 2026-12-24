"""Post hoc, added after review: how much of the C3 link do the M1 controls leave?

Usage: python3 -I experiments/ending-change/interval.py S19A.csv S06_DIR
"""
import importlib.util
import pathlib
import sys

import numpy as np
import scipy.stats


def load(name):
    spec = importlib.util.spec_from_file_location(name, pathlib.Path(__file__).with_name(name + ".py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


m = load("move")
d = m.s.read(sys.argv[1])
rng = np.random.default_rng(5)
own = {t: (m.depth(sys.argv[2], t), g.TsTo.values, g.Duration.values, g.Ending.values) for t, g in d[(d.Focal == 1) & d.Ending.notna()].groupby("Tag") if len(g) >= 10}


def only_speed(p, first, last, w):
    x = np.c_[np.ones(len(first)), m.speed(p, first - w, first)]
    y = m.speed(p, last, last + w)
    return y - x @ np.linalg.lstsq(x, y, rcond=None)[0]


def earlier(p, first, last, w):
    return m.speed(p, first - w, first)


full = m.left
for label, how in (("raw change of speed", None), ("M1 controls", full), ("only the speed before the call removed", only_speed), ("Ending against the speed before the call", earlier)):
    m.left = how or full
    total, p, each, shifted, n = m.test(own, 30, rng, "change" if how is None else "left")
    half = scipy.stats.t.ppf(.975, len(each) - 1) * each.std(ddof=1) / len(each) ** .5
    print(f"{label:42} r {total:+.3f} ({total - half:+.3f} to {total + half:+.3f})  p {p:.4f}  tags {len(each)}")
