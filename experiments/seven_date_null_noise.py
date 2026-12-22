"""Post hoc controls for seven_date_null.py, chosen after its result.

python -I experiments/seven_date_null_noise.py PATH/sperm-whale-dialogues.csv [--draws 500] [--jobs 8]
The planned shuffle keeps each cue in its date and click-count class, so it can
still tell a model which class it came from. These controls remove that.
  date   permute cues within date only
  all    permute cues across all dates
  noise  replace the cue by independent standard normal numbers
Multiclass and joined cues (#252, #274 and any screen with a custom JOIN) skip noise.
"""
import importlib.util
import sys
from pathlib import Path

_s = importlib.util.spec_from_file_location("seven_date_null", Path(__file__).with_name("seven_date_null.py"))
base = importlib.util.module_from_spec(_s)
sys.modules["seven_date_null"] = base
_s.loader.exec_module(base)

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

import numpy as np

CONTROLS = ("date", "all", "noise")


def run(job):
    name, path, draws = job
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(name + ".py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    recs = m.read(Path(path))
    freq = m.frequencies(recs)
    dev = m.collect(recs, m.DEV, freq, Counter())
    fs = m.folds(m.views_of(recs, freq, dev))
    tag = np.array([c["tag"] for c in dev])
    raw = np.array([c["f"] for c in dev], dtype=float)
    plain = m.KIND != "multiclass" and np.array_equal(m.cue_values(dev), raw)
    rng = np.random.default_rng(91597 + base.SCREENS[name][0])

    def within():
        order = np.arange(len(dev))
        for t in np.unique(tag):
            i = np.flatnonzero(tag == t)
            order[i] = rng.permutation(i)
        return order

    def wins(order=None, f=None):
        if f is None:
            return sum(b > a for b, a, _, _ in m.lodo(fs, order).values())
        return sum(b.mean() > m.losses(cs, tr, te, f).mean() for cs, tr, te, b in fs.values())
    out = {"date": [wins(within()) for _ in range(draws)],
           "all": [wins(rng.permutation(len(dev))) for _ in range(draws)]}
    if plain:
        out["noise"] = [wins(f=rng.standard_normal(len(dev))) for _ in range(draws)]
    return name, {k: np.array(v) for k, v in out.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv")
    ap.add_argument("--draws", type=int, default=500)
    ap.add_argument("--jobs", type=int, default=8)
    a = ap.parse_args()
    with ProcessPoolExecutor(a.jobs) as pool:
        res = list(pool.map(run, [(n, a.csv, a.draws) for n in base.SCREENS]))
    print("PR    " + " ".join(f"{c:>7}" for c in CONTROLS) + "   chance of at least five wins")
    for n, w in res:
        print(f"{base.SCREENS[n][0]}   " + " ".join(f"{(w[c] >= 5).mean():7.1%}" if c in w else "      -" for c in CONTROLS))
    for c in CONTROLS:
        rate = np.array([(w[c] >= 5).mean() for _, w in res if c in w])
        six = np.array([(w[c] >= 6).mean() for _, w in res if c in w])
        lo, hi = np.quantile(rate[np.random.default_rng(7).integers(len(rate), size=(10_000, len(rate)))].mean(1), [.025, .975])
        print(f"{c}: {len(rate)} screens, >=5 {rate.mean():.1%} ({lo:.1%} to {hi:.1%}), range {rate.min():.1%} to {rate.max():.1%};"
              f" >=6 {six.mean():.1%}, worst {six.max():.1%}; mean wins {np.mean([w[c].mean() for _, w in res if c in w]):.2f}")


if __name__ == "__main__":
    main()
