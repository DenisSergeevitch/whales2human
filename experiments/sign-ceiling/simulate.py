"""Independent proposed pairs, thinning and non-ties. No archive access."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bounds import HOURS, MODELS, save


def run(which, model, h, trials=50000):
    v = np.array(list(map(float, MODELS[model])))
    rng = np.random.default_rng([21359, which, h])
    g = 384//h
    records = []
    for i in range(0, trials, 250):
        m = min(250, trials-i)
        rates = rng.exponential((h-.25), (m, g))
        visits, n, u, sums = np.zeros((4, m, g))
        for _ in range(2):
            proposed = rng.poisson(rates)
            counts = rng.binomial(proposed, .6)*(rng.random(rates.shape) < .8)
            unequal = rng.binomial(counts, .2)
            # Multinomial allocation of unequal pairs to the magnitudes.
            left, total = unequal.copy(), np.zeros_like(sums)
            for j, size in enumerate(v):
                chosen = rng.binomial(left, 1/(len(v)-j)) if j+1 < len(v) else left
                total += size*chosen
                left = left-chosen
            visits += counts > 0
            n += counts
            u += unequal
            sums += total/np.maximum(1, counts)
        x = sums/np.maximum(1, visits)
        active = visits > 0
        groups, pairs = active.sum(1), n.sum(1)
        strict = np.where(active, np.log1p(.45*(x-.1)), 0).sum(1)
        direction = np.log1p(.45*x).sum(1)
        enough = (groups >= 5) & (pairs >= 10)
        records.append(np.stack((groups, pairs, u.sum(1), enough, strict/g,
                                 enough & (strict >= np.log(20)), enough & (direction >= np.log(20)))))
    active, pairs, unequal, ok, logs, high, positive = np.hstack(records)
    return dict(model=model, hours=h, seed=21359, trials=trials, active_med=np.median(active),
                pairs_med=np.median(pairs), unequal_med=np.median(unequal), support=ok.mean(),
                mean_log=round(logs.mean(), 10), mean_log_se=round(logs.std(ddof=1)/np.sqrt(trials), 10),
                attainable_above_0=int(positive.sum()), attainable_above_100=int(high.sum()))


if __name__ == "__main__":
    rows = [run(i, model, h) for i, model in enumerate(MODELS) for h in HOURS]
    save(Path(sys.argv[1])/"simulation.csv", rows)
