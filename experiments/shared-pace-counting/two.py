"""After review: half of the recordings lose slow whales, the other half fast ones. See the end of plan.md.   python3 two.py"""
import csv
from collections import defaultdict
from multiprocessing import Pool

import numpy as np

import likeness as K
import sea as S

SEEDS, RATES, TESTS = 50, (3.0, 1.0), ("test-other", "test-third")
FOUND = S.found


def one(a):
    rate, o, seed, sign = a
    where = K.places()
    voting = {n for n, (t, _) in where.items() if t in K.LOWER}
    S.found = lambda t, az, f: FOUND(t, az, f) if f["name"] in voting else []
    K.SETS = TESTS
    F, W = S.real()
    by = defaultdict(list)
    for w in W:
        by[w["file"]["unit"]].append(w["y"])
    ends = {u: np.quantile(v, (0.05, 0.95)) for u, v in by.items()}
    slow = lambda w: min(1.0, np.exp(-rate * (w["y"] - ends[w["file"]["unit"]][0])))
    fast = lambda w: min(1.0, np.exp(-rate * (ends[w["file"]["unit"]][1] - w["y"])))
    left = (np.mean([slow(w) for w in W]) + np.mean([fast(w) for w in W])) / 2
    o = dict(o, sign=sign, shared=0.0, slower=0.0, fade=6.0, extra=(1 + o["extra"]) / left - 1)
    V = S.sea((seed, o))[1]
    rng = np.random.default_rng([11, seed])
    slow_half = dict(zip((f["name"] for f in F), rng.random(len(F)) < 0.5))
    V = [w for w, r in zip(V, rng.random(len(V))) if r < (slow if slow_half[w["file"]["name"]] else fast)(w)]
    return K.scores(V, where)


def main():
    R = [{k: float(v) for k, v in r.items()} for r in csv.DictReader(open(S.HERE / "fit.csv"))]
    V = [{k: r[k] for k in ("lost", "stray", "blur", "near", "rough", "extra")} for r in R if r["distance"] <= 0.10]
    J = [(rate, o, n, g) for rate in RATES for o in V for n in range(SEEDS) for g in (1, -1)]
    with Pool(S.JOBS) as P:
        A = np.array(P.map(one, J, chunksize=1)).reshape(len(RATES), len(V), SEEDS, 2, len(TESTS))
    pair = A.mean(3)
    mean, top = pair.mean(2), pair.mean(2) + 1.96 * pair.std(2, ddof=1) / SEEDS ** 0.5
    for j, t in enumerate(TESTS):
        published = {"test-other": 0.63, "test-third": 0.59}[t]
        print(f"\n{t}: published {published:+.2f}, lower end {K.LOWER[t]}")
        for k, rate in enumerate(RATES):
            print(f"   both ends lost, rate {rate:g}: means {mean[k, :, j].min():+.3f} to {mean[k, :, j].max():+.3f}, upper ends to {top[k, :, j].max():+.3f}; below the lower end {(top[k, :, j] < K.LOWER[t]).sum()} of {len(V)}; half the published reached in {(mean[k, :, j] >= published / 2).sum()}")
    with open(K.HERE / "two.csv", "w") as f:
        f.write("rate,sea,test,mean,upper\n")
        f.writelines(f"{rate:g},{i},{t},{mean[k, i, j]:.3f},{top[k, i, j]:.3f}\n" for k, rate in enumerate(RATES) for i in range(len(V)) for j, t in enumerate(TESTS))


if __name__ == "__main__":
    main()
