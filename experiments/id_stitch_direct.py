"""Post-score search over all ten partitions of six timestamps."""
from collections import Counter
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
import soundfile as sf
import xlrd

triples = [(0, i, j) for i, j in combinations(range(1, 6), 2)]
patterns = np.array([[int(k not in t) for k in range(6)] for t in triples])
pairs = list(combinations(range(6), 2))
within = np.array([[p[i] == p[j] for i, j in pairs] for p in patterns])


def features(pulses, times, ms):
    gaps = np.stack([np.diff(times[np.where(patterns == k)[1].reshape(10, 3)], axis=1)
                     for k in range(2)], axis=1)
    sizes = np.log(gaps / (ms*1000))
    ratio = abs(sizes[:, :, 0]-sizes[:, :, 1])
    output = [ratio.mean(1), ratio.max(1), sizes.mean((1, 2)), sizes.max((1, 2))]
    lev = np.array([abs(pulses[i][0]-pulses[j][0]) for i, j in pairs])
    sim = np.array([abs(np.correlate(pulses[i][1], pulses[j][1], "full")
                        [2*ms-ms//4:2*ms+ms//4+1]).max() for i, j in pairs])
    for values, extreme in [(lev, np.max), (sim, np.min)]:
        for mask in (within, ~within):
            pool = np.broadcast_to(values, mask.shape)[mask].reshape(10, -1)
            output.extend([pool.mean(1), extreme(pool, axis=1)])
    return np.array(output).T


def dataset(base, root, remote, trials):
    files = base["paths"](root, remote)
    previous = None
    data, truth = [], []
    for trial in trials:
        name = trial["pair"][0]
        if name != previous:
            file = files[name]
            wave, fs = sf.read(file[".wav" if remote else ".flac"], always_2d=True)
            table = xlrd.open_workbook(str(file[".xls"])).sheet_by_index(0)
            rows = {}
            for i in range(0 if remote else 1, table.nrows):
                row = tuple(round(v*fs) for v in table.row_values(i)[0 if remote else 4:]
                            if isinstance(v, (int, float)))
                if row:
                    rows.setdefault(row, i+1)
            marks = sorted((t, i, j) for row, i in rows.items() for j, t in enumerate(row))
            previous, cache = name, {}
        start = trial["k"]
        times, labels, _ = zip(*marks[start:start+6])
        assert tuple(sorted(set(labels))) == trial["pair"][1:]
        for t in times:
            if t not in cache:
                cache[t] = base["pulse"](wave[:, 0], t, fs//1000)
        data.append(features([cache[t] for t in times], np.array(times), fs//1000))
        correct = np.all(patterns == (np.array(labels) != labels[0]), axis=1) & trial["positive"]
        assert correct.sum() == trial["positive"]
        truth.append(correct)
    return np.stack(data), np.stack(truth)


def rank(x, y, z):
    x = x.reshape(-1, x.shape[-1])
    y = y.ravel().astype(float)
    mu, sd = x.mean(0), x.std(0)
    sd[sd == 0] = 1
    design = np.c_[np.ones(len(x)), (x-mu)/sd]

    def loss(w):
        logits = design @ w
        return (np.logaddexp(0, logits).sum()-y @ logits + .5*w[1:] @ w[1:],
                design.T @ (expit(logits)-y) + np.r_[0, w[1:]])

    fit = minimize(loss, np.zeros(design.shape[1]), method="L-BFGS-B", jac=True,
                   options={"ftol": 1e-12, "maxiter": 1000})
    if not fit.success:
        raise RuntimeError(fit.message)
    return (z-mu)/sd @ fit.x[1:] + fit.x[0]


def report(test, labels, scores, grouped):
    key = lambda i: test[i]["group"] if grouped else "pooled"
    quota = Counter(key(i) for i, t in enumerate(test) if t["emit"][2])
    old = {i for i, t in enumerate(test) if t["hit"][2]}
    chosen = []
    for i in np.argsort(-scores.max(axis=1), kind="stable"):
        if quota[key(i)]:
            quota[key(i)] -= 1
            chosen.append(i)
    assert len(chosen) == 132 and len(old) == 123
    hit = {i for i in chosen if labels[i, scores[i].argmax()]}
    print("grouped", grouped, "hit pairs gained lost new-pattern splits", len(hit),
          len({test[i]["pair"] for i in hit}), len(hit-old), len(old-hit),
          sum(not test[i]["possible"] for i in hit),
          sum(len(test[i]["pair"]) == 2 for i in chosen))
    if grouped:
        print("omit", [len(hit)-len(old)-sum(key(i) == g for i in hit)
                       + sum(key(i) == g for i in old) for g in sorted({t["group"] for t in test})])


if __name__ == "__main__":
    root, source = map(Path, sys.argv[1:])
    assert sha256(source.read_bytes()).hexdigest() == (
        "7efdfd5c51ec6dbacb2924e787ae886c41458bb83b144f6ea6e6fa97eaaf89e9")
    base = runpy.run_path(str(source))
    stitch = runpy.run_path(str(Path(__file__).with_name("id_stitch.py")))
    a = base["load"](root, False)[0]
    b, blocks = base["load"](root, True)[:2]
    train = list(stitch["windows"](a, np.zeros((len(a), 1), int),
                                   {r["name"]: {r["name"]} for r in a}))
    test = list(stitch["windows"](b, base["predict"](a, b), blocks))
    x, y = dataset(base, root, False, train)
    z, truth = dataset(base, root, True, test)
    print("train and test cases positives", len(x), y.sum(), len(z), truth.sum())
    for name, cols in [("T", slice(4)), ("L", slice(4, 8)), ("TL", slice(8)), ("TLS", slice(12))]:
        print(name)
        scores = rank(x[:, :, cols], y, z[:, :, cols])
        for grouped in (False, True):
            report(test, truth, scores, grouped)
