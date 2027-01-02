"""Secondary splits. Published row labels are unavailable at issue."""
from pathlib import Path
import runpy
import sys
import numpy as np

s = runpy.run_path(str(Path(__file__).with_name("score.py")))
fmt = s["fmt"]


def weighted(x, y, tr, test, files):
    _, code, count = np.unique(files[tr], return_inverse=True, return_counts=True)
    wt = 1/count[code]
    wt = wt/wt.mean()
    w = wt[:, None]
    a = x[tr]
    avg = np.average(a, axis=0, weights=wt)
    sd = np.sqrt(np.average((a-avg)**2, axis=0, weights=wt))
    z = (x-avg)/np.where(sd < 1e-10, 1, sd)
    b = y[tr]
    u = z[tr]
    mu = np.average(b, weights=wt)
    beta = np.linalg.solve((u*w).T@u+100*np.eye(u.shape[1]), u.T@(wt*(b-mu)))
    return np.maximum(mu+z[test]@beta, 0)


def grades(name, y, p, pair, w=None):
    if w is None:
        w = np.ones(len(y))
    def mean(v, k):
        return np.average(v[k], weights=w[k])
    a, b = [mean((k*p-y)**2, pair) for k in (1, .906)]
    r = mean(y, pair)/mean(p, pair)-1
    u = mean(y, ~pair)/mean(p, ~pair)-1
    print(name, pair.sum(), (~pair).sum(), fmt(a, b, a-b, r, u, r-u))


def split_boot(yr, weeks, mask, pair, y, p):
    stats = s["aggregate"](pair, y, p)*mask[:, None]
    rng = np.random.default_rng(3274)
    draws = np.zeros((10000, 6))
    for k in s["YEARS"]:
        keep = yr == k
        ww, ids = np.unique(weeks[keep], return_inverse=True)
        agg = np.zeros((len(ww), 6))
        np.add.at(agg, ids, stats[keep])
        draws += agg[rng.integers(len(ww), size=(10000, len(ww)))].sum(1)
    for name, a in [("saving", draws[:, 0]/draws[:, 1]), ("pair_ratio", draws[:, 2]/draws[:, 3]-1)]:
        print(name, np.isfinite(a).sum(), fmt(*np.nanpercentile(a, [2.5, 97.5])))


def run(root):
    yr, files, weeks, v = s["load"](root)
    pair, match = v[:, 4].astype(bool), v[:, 5].astype(bool)
    no_pair = ~np.isin(files, files[pair])
    inner = {}
    for year in s["YEARS"]:
        for line in (root/f"inner-{year}.txt").read_text().splitlines():
            name, i, *y = line.split()
            inner[name, int(i)] = list(map(int, y))
    narrow = np.array([inner[name, int(r[0])] for name, r in zip(files, v)])
    assert len(inner) == len(files)
    print("counts of training singles after excluding recordings with pairs", *[
          (no_pair & (yr != year)).sum() for year in s["YEARS"]])
    print("panel pairs singles mse updated saving pair_ratio single_ratio adjusted")
    for j, p in enumerate(s["forecasts"](yr, v)):
        print(("after", "before")[j])
        y = v[:, 6+j]
        x = v[:, 8+j*32:40+j*32]
        base = y[~pair].sum()/p[~pair].sum()
        for name, keep in [("listed", match), ("rest", ~match)]:
            grades(name, y[keep], p[keep], pair[keep])
            print("against all singles", fmt(y[keep & pair].sum()/p[keep & pair].sum()-base))
            split_boot(yr, weeks, keep, pair, y, p)
        for label in ("isolated_files", "training_file_weights", "center", "edge"):
            target = {"center": narrow[:, j], "edge": y-narrow[:, j]}.get(label, y)
            pred = np.zeros(len(y))
            for year in s["YEARS"]:
                test = yr == year
                train = ~test & (no_pair if label == "isolated_files" else ~pair)
                if label == "training_file_weights":
                    pred[test] = weighted(x, target, train, test, files)
                else:
                    pred[test] = s["predict"](x, target, train, test)
            grades(label, target, pred, pair)
        weights = np.empty(len(y))
        for keep in (pair, ~pair):
            _, ii, n = np.unique(files[keep], return_inverse=True, return_counts=True)
            weights[keep] = 1/n[ii]
        grades("grading_file_weights", y, p, pair, weights)


if __name__ == "__main__":
    run(Path(sys.argv[1]))
