"""Frequency deletion on photo-group columns, no clan matching."""
from collections import Counter
import csv
from hashlib import sha256
from itertools import combinations
from math import comb
from pathlib import Path
import sys

import numpy as np

PINS = {
    "Fig3a_mat": "bef9e21155698e37d2e5c34a211a8f3fa9edefb1ee7562fc7110a90c3485ff63",
    "Fig3a_mat_labels": "0afb7ee155e735c889ab35b76e6200dc6502579acb1b102437b03fe24a74f7e4",
    "Fig3b_table": "8d7dbd5f3de7b3bccce68e5f7af4b20046d93cdb2e828b7140c851b083fbfdd1",
    "pacific": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
    "dict": "21c7bf294b3688a08b2801ee963b16dda701e57c1a09c652d2a481e166ea3a11",
}


def checked(path, name):
    if sha256(path.read_bytes()).hexdigest() != PINS[name]:
        raise ValueError(name)
    return path


def align(m, ids, vectors, labels):
    assert len(set(ids)) == len(ids) == len(labels) == 79 and set(ids) == set(labels)
    i, j = np.argsort(ids), np.argsort(labels)
    return m[np.ix_(i, i)], vectors[j]


def read(root):
    def rows(name):
        path = checked(root/("Cantor_etal_"+name+".csv"), name)
        with path.open(encoding="utf-8-sig", newline="") as f:
            return list(csv.reader(f))

    m = np.array(rows("Fig3a_mat"), float)
    ids = [int(float(row[0])) for row in rows("Fig3a_mat_labels")]
    tab = rows("Fig3b_table")
    labels = list(map(int, tab[0][1:]))
    x = np.array([r[1:] for r in tab[1:]], float).T
    assert m.shape == (79, 79) and np.isfinite(m).all()
    assert x.shape == (79, 27) and np.isfinite(x).all() and (x >= 0).all()
    ref, vectors = align(m, ids, x, labels)
    m2, x2 = align(m[::-1, ::-1], ids[::-1], x[::-1], labels[::-1])
    assert np.array_equal(m2, ref) and np.array_equal(x2, vectors)
    print("max asymmetry", f"{np.max(abs(ref-ref.T)):.8g}")
    ok = vectors.sum(axis=1) > 0
    print("full test abstains, empty groups", (~ok).sum())
    assert ok.sum() == 77
    print("identical positive pairs", sum(comb(v, 2) for v in Counter(map(tuple, vectors[ok])).values()))
    print("group sum min max", f"{x.sum(axis=1).min():.5f}", f"{x.sum(axis=1).max():.5f}")
    checked(root/"dict", "dict")
    with checked(root/"pacific.csv", "pacific").open(encoding="utf-8-sig", newline="") as f:
        codes = {int(r["grpvar"]) for r in csv.DictReader(f)}
    print("S02 codes, shared integers, 1..N control", len(codes), len(set(ids) & codes),
          len(set(ids) & set(range(1, len(codes)+1))))
    return ref[np.ix_(ok, ok)], vectors[ok]


def sums(v):
    val = np.array([0.])
    for x in v:
        val = np.r_[val, val+x]
    return val


def masscontrols(other, mass, target, seed):
    cut = len(other)//2
    a, b = sums(mass[other[:cut]]), sums(mass[other[cut:]])
    order = np.argsort(b, kind="stable")
    left = np.searchsorted(b[order], .99*target-a)
    right = np.searchsorted(b[order], 1.01*target-a, side="right")
    end = np.cumsum(right-left)
    n = int(end[-1])
    draws = np.arange(n) if n <= 512 else np.random.default_rng(seed).choice(n, 512, replace=False)
    out = []
    for pos in draws:
        i = int(np.searchsorted(end, pos, side="right"))
        second = order[right[i]-end[i]+pos]
        bits = i+(int(second) << cut)
        use = other[[bool(bits & (1 << j)) for j in range(len(other))]]
        assert abs(mass[use].sum()/target-1) <= .01+1e-12
        out.append(use)
    assert len({tuple(u) for u in out}) == len(out)
    return n, out


def rank(s, present):
    matrix = np.round(s, 10)
    matrix[:, ~present] = -np.inf
    np.fill_diagonal(matrix, -np.inf)
    indices = np.argsort(-matrix, axis=1, kind="stable")[:, :5]
    indices[~present] = -1
    if present.sum() <= 5:
        indices[:, max(0, present.sum()-1):] = -1
    return indices


def neighbours(v, verify=False):
    norms = np.linalg.norm(v, axis=1)
    ok = norms > 0
    y = np.divide(v, norms[:, None], out=np.zeros_like(v), where=ok[:, None])
    result = rank(y@y.T, ok)
    if verify:
        for i in np.where(ok)[0]:
            valid = np.flatnonzero(ok & (np.arange(len(v)) != i))
            if len(valid):
                d = np.square(y[valid]-y[i]).sum(axis=1)
                assert result[i, 0] == valid[np.argmin(np.round(d/2, 10))]
    return result


def effect(x, drop, prior, reference, verify=False):
    after = neighbours(np.delete(x, drop, axis=1), verify)
    return [(after[:, 0] == prior[:, 0]).mean(),
            np.any(after[:, :, None] == prior[:, None, :], axis=2).mean(),
            float((after[:, 0] == -1).sum()),
            (after[:, 0] == reference[:, 0]).mean()]


def controls(label, n, selections, x, mass, target, prior, ref):
    if not selections:
        print(label, "no controls")
        return None
    retention = np.array([effect(x, s, prior, ref)[0] for s in selections])
    error = np.array([abs(mass[s].sum()/target-1) for s in selections])
    sizes = list(map(len, selections))
    p5, p95 = np.percentile(retention, [5, 95])
    print(label, n, len(selections), min(sizes), max(sizes),
          *(f"{v:.5f}" for v in (error.mean(), error.max(), retention.mean(), p5, p95)))
    return p5


def main(root):
    ref, x = read(root)
    tie = rank(np.ones((6, 6)), np.ones(6, bool))
    assert list(tie[:, 0]) == [1, 0, 0, 0, 0, 0]
    decision = []
    for fold in range(2):
        train = np.arange(len(x)) % 2 == fold
        mass = x[train].sum(axis=0)/x[train].sum()
        v = x[~train]
        ref_rank = rank(ref[np.ix_(~train, ~train)], np.ones(len(v), dtype=bool))
        prior = neighbours(v, verify=True)
        print("fold train test initial_ref", fold, train.sum(), len(v),
              f"{np.mean(ref_rank[:, 0] == prior[:, 0]):.5f}")
        for count in (1, 3):
            drop = np.argsort(-mass, kind="stable")[:count]
            target = mass[drop].sum()
            other = np.delete(np.arange(len(mass)), drop)
            seed = 13000+10*fold+count
            one, five, zero, agreement = effect(v, drop, prior, ref_rank, verify=True)
            print("rows mass top1 top5 zeros ref", ",".join(str(i+1) for i in drop),
                  f"{target:.5f} {one:.5f} {five:.5f} {int(zero)} {agreement:.5f}")
            print("control possible used min_n max_n mean_rel_error max_rel_error avg p5 p95")
            n, picked = masscontrols(other, mass, target, seed)
            p5 = controls("mass", n, picked, v, mass, target, prior, ref_rank)
            samples = list(map(list, combinations(other, count)))
            n2 = len(samples)
            if n2 > 512:
                ids = np.random.default_rng(seed+1000).choice(n2, 512, replace=False)
                samples = [samples[i] for i in ids]
            controls("count", n2, samples, v, mass, target, prior, ref_rank)
            if count == 1:
                decision.append(one <= .75 and n >= 20 and one < p5)
    print("secondary 77 group gate", all(decision))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("input validation requires assertions")
    main(Path(sys.argv[1]))
