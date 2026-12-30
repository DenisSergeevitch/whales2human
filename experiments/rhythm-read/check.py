"""Recompute the locked test from scenes.py alone via sparse linear maps."""
import os
for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[key] = "1"

import hashlib
import itertools
import math
from multiprocessing import Pool
from pathlib import Path
import sys

import numpy as np
from scipy.sparse import csr_matrix

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from scenes import BANK, test_scene

CAL, TEST = 71483026, 71483027
SLOTS = np.array([[560, 1280, 2160], [1040, 1920, 2640],
                  [672, 1440, 2272], [928, 1760, 2528]])
T = np.arange(620, 851)
U = np.arange(-7, 8)
P = np.exp(-0.5*(U/3.5)**2) * np.cos(2*np.pi*3400*U/16000 + 0.012*U**2)
N = 4080
RADIUS = math.sqrt(math.log(180)/8000)


def verify_bank():
    mixed = [list(itertools.product(*zip(a, b)))[1:-1]
             for a, b in SLOTS.reshape(2, 2, 3)]
    targets = np.vstack((SLOTS, *mixed, SLOTS+[4,-4,4], SLOTS+[16,-16,16]))
    assert np.array_equal(BANK[:, 1:4], targets)
    assert (BANK[:, 0] == 0).all() and (BANK[:, 4] == 3200).all()


def operators():
    # Visit each vertex once, then sum each component via its incidence row.
    edges = [set() for _ in range(N)]
    for left, right in SLOTS.reshape(2, 2, 3):
        for a, b in zip(left, right):
            for w in range(595, 897):
                edges[w+a].add(w+b)
                edges[w+b].add(w+a)
    label = np.full(N, -1, int)
    for start in range(N):
        todo = [start]
        while todo:
            i = todo.pop()
            if label[i] == -1:
                label[i] = start
                todo.extend(edges[i])
    _, group, size = np.unique(label, return_inverse=True, return_counts=True)
    assert len(size) == 2268 and size.max() == 10
    sums = csr_matrix((np.ones(N), (group, np.arange(N))))

    # Each row represents one (start, positive family) trial.
    def trial_matrix(offset, weights):
        index = (T[:, None, None, None] + SLOTS[None, ::2, :, None] + offset)
        cols = group[index].reshape(len(T)*2, -1)
        rows = np.broadcast_to(np.arange(len(cols))[:, None], cols.shape)
        weight = np.tile(weights, 3)
        scale = np.sqrt((weight**2 / size[cols]).sum(axis=1, keepdims=True))
        values = weight / size[cols] / scale if len(offset) == 15 else 1 / size[cols]
        return csr_matrix((values.ravel(), (rows.ravel(), cols.ravel())),
                          shape=(len(rows), len(size)))
    return sums, trial_matrix(np.arange(-8, 8), np.ones(16)), trial_matrix(U, P)


GROUP_SUM, ENERGY, SCAN = operators()


def scene(job):
    panel, mode, i, cutoff = job
    raw = test_scene(panel, mode, i, calibration=panel == CAL)
    assert raw.dtype == np.float32 and np.isfinite(raw).all()
    # Row order: 24 signals, background, endpoint control. Calibration: controls only.
    sham = raw[1].copy()
    sham[:, 1150:3600] = raw[0, :, 1150:3600]
    rows = np.stack([raw[0], sham]) if panel == CAL else np.stack([*raw[1:], raw[0], sham])
    x = np.add.reduce([rows[:, k, k:k+N] for k in range(4)], dtype=np.float64) / 2
    rms = np.linalg.norm(x[:, :512], axis=1) / math.sqrt(512)
    assert np.all(rms > 0) and np.all(rms == rms[0])
    z = GROUP_SUM @ x.T
    energy = np.max(ENERGY @ (z*z), axis=0) / rms**2
    matched = (SCAN @ z).T.reshape(len(x), len(T), 2).max(axis=2) / rms[:, None]
    ends = T[:, None] + U
    endpoint = x[:, ends] @ P + x[:, ends+3200] @ P
    best = np.sort(np.argsort(-endpoint, kind="stable")[:, :3], axis=1)
    anchored = np.take_along_axis(matched, best, axis=1).max(axis=1)
    scores = np.stack([energy, matched.max(axis=1), anchored], axis=1)
    assert np.isfinite(scores).all() and scores[-2, 0] == scores[-1, 0]
    assert scores[-2, 1] == scores[-1, 1]
    if panel == CAL:
        return scores.max(axis=0)

    # -2 missed, -1 declined, 0..3 final labels in the locked order.
    result = np.full(len(x), -2, int)
    for row in np.flatnonzero(anchored > cutoff):
        idx = best[row]
        slots = T[idx, None, None, None] + SLOTS[None, :, :, None] + U
        evidence = x[row, slots] @ P
        start = np.argmax(endpoint[row, idx] + evidence.max(axis=1).sum(axis=1))
        winners = evidence[start].argmax(axis=0)
        result[row] = winners[0] if np.all(winners == winners[0]) else -1
    return scores, result


def cells(pair):
    return np.bincount(pair @ np.array([1, 2]), minlength=4)[[1, 2, 3, 0]].tolist()


def summarize(scores, output, cut):
    votes = scores > cut
    assert np.array_equal(output != -2, votes[:, :, 2])
    print("cutoffs", *(f"{v:.10f}" for v in cut))
    modes = np.repeat(np.arange(4), 1000)
    subsets = [("all", modes >= 0)] + [(str(m), modes == m) for m in range(4)] + [
        ("omit"+str(m), modes != m) for m in range(4)]
    print("rows: subset, rule, control counts (bg, sham, either), then")
    print("W2, P5 (plus only, minus only, both, neither, largest gap)")
    for name, keep in subsets:
        for k, rule in enumerate(("Energy", "Scan", "Anchored")):
            v = votes[keep, :, k]
            c = v[:, -2:]
            row = [name, rule, *c.sum(axis=0), c.any(axis=1).sum()]
            for j in (0, 2):
                gap = abs(scores[keep, j, k] - scores[keep, j+1, k]).max()
                row.extend([*cells(v[:, j:j+2]), f"{gap:.7g}"])
            print(*row)
    print("reads: per form [W+, W-, P+, P-, reject, miss], label cells, correct cells")
    for shift, offset in ((0, 0), (4, 16), (16, 20)):
        for j in (0, 2):
            cols = slice(j+offset, j+offset+2)
            y = output[:, cols]
            hist = [np.bincount(v+2, minlength=6)[[2,3,4,5,1,0]].tolist() for v in y.T]
            print(shift, ("W2", "P5")[j//2], *hist, cells(y >= 0), cells(y == [j, j+1]))
            if shift:
                for k, rule in enumerate(("Energy", "Scan", "Anchored")):
                    diff = np.abs(np.diff(scores[:, cols, k], axis=1)).max()
                    print(shift, j, rule, *cells(votes[:, cols, k]), f"{diff:.7g}")
    print("control labels (bg, sham)", *(output[:, -2:] >= 0).sum(axis=0))
    upper = votes[:, -2:, 2].any(axis=1).mean() + RADIUS
    ok = upper <= 0.05
    print("either negative upper", f"{upper:.8f}")
    for j, family, lo in ((0, "W2", 4), (2, "P5", 10)):
        pair = votes[:, j:j+2, :]
        both = pair.all(axis=1)
        gain = both[:, 2].astype(int) - both[:, 0]
        read = output[:, j:j+2]
        good = (read == [j, j+1]).all(axis=1)
        mixed = output[:, lo:lo+6] >= 0
        print(family, "mixed labels by mask", *mixed.sum(axis=0), "total", mixed.sum())
        print(family, "gain counts [-1 0 1]", *np.bincount(gain+1, minlength=3))
        print("subset, both correct, one correct, any mixed labels (out of 6 per scene)")
        for name, keep in subsets:
            only = (read[keep] == [j, j+1]).sum(axis=1) == 1
            print(name, good[keep].sum(), only.sum(), mixed[keep].sum())
        a = both[:, 2].mean() - RADIUS
        g = gain.mean() - 2*RADIUS
        c = good.mean() - RADIUS
        f = mixed.mean(axis=1).mean() + RADIUS
        agree = np.array_equal(pair[:, 0, 2], pair[:, 1, 2])
        print(family, "agreement", agree, "bounds", *(f"{v:.8f}" for v in [a,g,c,f]))
        ok = ok and agree and a >= .75 and g >= .2 and c >= .65 and f <= .1
    print("All locked requirements met:", bool(ok))


def main():
    if not __debug__:
        raise RuntimeError("Run without -O")
    digest = hashlib.sha256((ROOT/"scenes.py").read_bytes()).hexdigest()
    assert digest == "c323040bb4a5751c11b8ed18fc6101fa73d2395393a0f782026452f8bc6fed98"
    verify_bank()
    with Pool(3) as pool:
        def jobs(seed, cut=None):
            return [(seed, m, i, cut) for m in range(4) for i in range(1000)]
        cal = np.stack(pool.map(scene, jobs(CAL), chunksize=10))
        cut = np.sort(cal, axis=0)[3959]
        assert ((cal > cut).sum(axis=0) == 40).all()
        scores, output = zip(*pool.map(scene, jobs(TEST, cut[2]), chunksize=10))
    summarize(np.stack(scores), np.stack(output), cut)


if __name__ == "__main__":
    main()
