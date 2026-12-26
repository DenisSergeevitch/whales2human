"""The second run, after review: mirrored pairs averaged first, 50 seeds. See the end of plan.md.   python3 rerun.py"""
import csv
from multiprocessing import Pool

import numpy as np

import likeness as K
import sea as S

SEEDS = 50
FOUND = S.found


def one(a):
    where = K.places()
    voting = {n for n, (t, _) in where.items() if t in K.LOWER}
    S.found = lambda t, az, f: FOUND(t, az, f) if f["name"] in voting else []
    kind, o, seed, sign = a
    K.SETS = "test-other", "test-third"
    return K.one(a)


def main():
    R = [{k: float(v) for k, v in r.items()} for r in csv.DictReader(open(S.HERE / "fit.csv"))]
    V = [{k: r[k] for k in ("lost", "stray", "blur", "near", "rough", "extra")} for r in R if r["distance"] <= 0.10]
    J = [(k, o, n, g) for k in range(2) for o in V for n in range(SEEDS) for g in (1, -1)]
    with Pool(S.JOBS) as P:
        A = np.array(P.map(one, J, chunksize=1)).reshape(2, len(V), SEEDS, 2, 2)
    pair = A.mean(3)
    mean, top = pair.mean(2), pair.mean(2) + 1.96 * pair.std(2, ddof=1) / SEEDS ** 0.5
    stands = True
    for j, t in enumerate(("test-other", "test-third")):
        x, y = A[..., 0, j].ravel(), A[..., 1, j].ravel()
        c = np.mean([np.corrcoef(A[k, i, :, 0, j], A[k, i, :, 1, j])[0, 1] for k in range(2) for i in range(len(V))])
        published = dict(zip(("test-other", "test-third"), (0.63, 0.59)))[t]
        print(f"\n{t}: published {published:+.2f}, lower end {K.LOWER[t]}; a run and its mirror correlate at {c:.2f}")
        for k, name in enumerate(K.KINDS[:2]):
            explains = (mean[k, :, j] >= published / 2).sum()
            print(f"   {name}: means {mean[k, :, j].min():+.3f} to {mean[k, :, j].max():+.3f}, upper ends to {top[k, :, j].max():+.3f}; below the lower end {(top[k, :, j] < K.LOWER[t]).sum()} of {len(V)}; half the published reached in {explains}; single runs reaching it {(A[k, ..., j] >= published).sum()} of {A[k, ..., j].size}")
        stands &= bool((top[:, :, j] < K.LOWER[t]).all())
    print("\n->", "STANDS" if stands else "not all below: see each test")
    with open(K.HERE / "rerun.csv", "w") as f:
        f.write("kind,sea,test,mean,upper\n")
        f.writelines(f"{K.KINDS[k]},{i},{t},{mean[k, i, j]:.3f},{top[k, i, j]:.3f}\n" for k in range(2) for i in range(len(V)) for j, t in enumerate(("test-other", "test-third")))


if __name__ == "__main__":
    main()
