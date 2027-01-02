"""Shift the center of the original intervals with four bias assumptions."""
from pathlib import Path
import sys

import numpy as np
from scipy.stats import t

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run

METHODS = ("raw", "oracle", "low", "high")
CORE = ("scene", 60, "strata")


def adjustment():
    b = np.array(run.RATES)
    rates = np.stack((b, np.maximum(b-.01, 0), b+.01))
    return np.vstack((np.zeros_like(b), -.002 + .952*rates))


def sample(offset):
    # Reuse the two initial mechanisms and both sampling permutations.
    draws = [run.draws(100000+i) for i in range(offset, offset+run.BATCH)]
    u, mark, triple, a, b, common, marks, scenes = map(np.stack, zip(*draws))
    exposed = np.arange(12) >= 6
    truth = u < np.where(exposed, .55, .50)
    corrupt = np.stack((mark, triple.repeat(3, axis=2)))
    first = np.where(corrupt < np.where(np.arange(240) < 60, .30, .05)[:, None],
                     exposed, truth)
    blind = common.repeat(3, axis=2) < np.array(run.RATES)[:, None, None, None]
    reader1 = truth ^ (a < .02)
    reader2 = truth ^ (b < .02)
    review = np.where(blind, exposed, .5*reader1 + .5*reader2)
    weight = np.where(exposed, 2, -2)
    initial = ((first.astype(float)-truth)*weight).mean(axis=(2, 3))
    correction = (review[None]-first[:, None])*weight
    populations = {"scene": correction.mean(-1),
                   "mark": correction.reshape(*correction.shape[:3], -1)}
    for key, strata in run.designs(marks, scenes):
        total = initial[:, None]
        variance = 0
        for w, indices, size in strata:
            selected = np.take_along_axis(populations[key[0]], indices[None, None], -1)
            n = indices.shape[1]
            total = total + w*selected.mean(-1)
            variance = variance + w**2*selected.var(-1, ddof=1)*(1-n/size)/n
        df = min(len(idx[0]) for _, idx, _ in strata)-1
        half_width = t.ppf(.975, df)*np.sqrt(variance)
        # Axes are correction method, initial mechanism, blind rate, panel.
        error = total[None] - adjustment()[:, None, :, None]
        yield key, error, np.abs(error) <= half_width


def main():
    hits = {}
    primary = []
    assert run.N == 5000 and run.N % run.BATCH == 0
    for start in range(0, run.N, run.BATCH):
        for key, error, ok in sample(start):
            hits[key] = hits.get(key, 0) + ok.sum(-1)
            if key == CORE:
                primary.append((error[:, 0], ok[:, 0]))
    assert len(hits) == 12
    eligible = {key: run.upper(x/run.N) >= .95 for key, x in hits.items()}
    print("initial blind unit sample scheme hits_raw hits_oracle hits_low hits_high")
    for (unit, n, scheme), counts in hits.items():
        for i, initial in enumerate(("mark", "triple")):
            for j, b in enumerate(run.RATES):
                print(initial, b, unit, n, scheme, *counts[:, i, j])
    print("method eligible_of_120 no_qualifier sole multiple_of_50")
    for m, method in enumerate(METHODS):
        distinct = sum(x[m].sum() for x in eligible.values())
        cases = np.stack([sum(x[m].astype(int) for (_, n, _), x in eligible.items()
                              if n in (360, 720//(12+c))) for c in run.COSTS])
        print(method, distinct, (cases == 0).sum(), (cases == 1).sum(), (cases >= 2).sum())
    errors, cover = (np.concatenate(x, axis=2) for x in zip(*primary))
    print("stratified_60 blind bias rmse coverage change paired_se")
    for m, method in enumerate(METHODS):
        for j, b in enumerate(run.RATES):
            x = errors[m, j]
            delta = cover[m, j].astype(float)-cover[0, j]
            print(method, b, f"{x.mean():+.8f}", f"{np.sqrt((x*x).mean()):.8f}",
                  f"{cover[m,j].mean():.5f}", f"{delta.mean():+.5f}",
                  f"{delta.std(ddof=1)/np.sqrt(run.N):.7f}")


if __name__ == "__main__":
    main()
