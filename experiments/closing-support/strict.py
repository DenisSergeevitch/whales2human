"""After #998. Can we demonstrate more than 100 ms? See strict-plan.md."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path
import sys

import numpy as np

# Run from an export of the stated #998 commit.
sys.path.insert(0, str(Path("experiments/closing-support").resolve()))
from field import LAWS, SCENARIOS, sample, wilson
from matching import table


def job(args):
    law, regime, hours, budget, delta = args
    groups = budget//(hours*SCENARIOS[regime][0])
    seed, trials = 50108, 20000
    rng = np.random.default_rng([seed, LAWS.index(law), int(regime == "con"), budget, hours, round(delta*1e6)])
    step = max(32, 140000//groups)
    parts = []
    for j in range(0, trials, step):
        z = sample(rng, min(step, trials-j), groups, hours, regime, delta, law)
        x, n, count, info = z[:4]
        ok = (n >= 5) & (count >= 10)
        # x==0 can mean a tie or an inactive group. Remove the latter.
        stats = [np.log1p(s*.45*(x-d)).sum(axis=1)-(groups-n)*np.log1p(-s*.45*d)
                 for s, d in ((1, 0), (-1, .1), (1, .1))]
        parts.append(np.stack([n, count, info, ok, x.sum(1)/np.maximum(1, n)]
                              + [v >= np.log(20) for v in stats]))
    n, count, info, ok, mean, positive, small, large = np.hstack(parts)
    ok = ok.astype(bool)
    assert not np.any(small*large)
    assert np.all(large <= positive)
    result = dict(law=law, regime=regime, hours=hours, budget=budget, delta=delta,
                  groups=groups, seed=seed, trials=trials, support=ok.mean(), active=np.median(n),
                  pairs=np.median(count), unequal=np.median(info), realized=round(mean[ok].mean(), 7))
    for name, v in (("positive", positive), ("small", small), ("large", large)):
        k = int(v[ok].sum())
        result[name] = k/trials
        result[name+"_lo"] = round(wilson(k, trials)[0], 8)
        result[name+"_hi_cond"] = round(wilson(k, ok.sum())[1], 8)
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("out", type=Path)
    a = p.parse_args()
    a.out.mkdir(exist_ok=True, parents=True)
    scenarios = [(law, regime, h, b, d)
                 for law, regime in (("main", "opt"), ("main", "con"), ("cluster", "con"))
                 for b in (768, 384, 1536, 3072) for h in (1, 2, 4)
                 for d in ((0, .05, .1, .125, .15) if b == 768 else (.10, .15))]
    with ProcessPoolExecutor(max_workers=3) as pool:
        rows = []
        for r in pool.map(job, scenarios):
            rows.append(r)
            if len(rows) % 3 == 0:
                table(a.out/"strict.csv", rows)
    assert len(rows) == 99
    print(len(rows), "rows", sum(r["trials"] for r in rows), "studies")
