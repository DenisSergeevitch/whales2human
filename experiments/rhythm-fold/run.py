"""Paired screen test, reproducible from generated waveforms alone."""
import hashlib
from math import log, sqrt
from multiprocessing import Pool
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from scenes import test_scene

F = np.array([560, 1280, 2160])
R = np.array([1040, 1920, 2640])
T = np.arange(620, 851)[:, None]
CAL, TEST = 28471390, 28471391
M = 4080


def components():
    """Union the candidate translations, then index the equivalence classes."""
    parent = list(range(M))

    def root(x):
        while parent[x] != x:
            x = parent[x]
        return x

    for w in range(595, 897):
        for a, b in zip(F, R):
            parent[root(w+b)] = root(w+a)
    _, group, sizes = np.unique([root(i) for i in range(M)],
                                return_inverse=True, return_counts=True)
    for w in range(595, 897):
        assert np.array_equal(group[w+F], group[w+R])
    assert np.all(sizes[group[:512]] == 1)
    return group, sizes


GROUP, SIZES = components()


def energy(beam, offsets):
    windows = np.lib.stride_tricks.sliding_window_view(beam**2, 16, axis=1)
    local = windows[:, T + offsets - 8].sum(axis=-1)
    return local.sum(axis=-1).max(axis=1)


def scores(raw):
    x = raw.astype(np.float64)
    beam = sum(x[:, k, k:k+M] for k in range(4)) / 2
    scale = np.mean(beam[:, :512]**2, axis=1)
    assert np.all(scale > 0) and np.isfinite(beam).all()
    pooled = np.stack([np.bincount(GROUP, weights=row) for row in beam])
    projected = (pooled / np.sqrt(SIZES))[:, GROUP]
    raw_score = np.maximum(energy(beam, F), energy(beam, R))
    return np.column_stack((energy(projected, F), raw_score)) / scale[:, None]


def batch(key):
    panel, mode, start = key
    rows = []
    for i in range(start, start+20):
        scene, _ = test_scene(panel, mode, i)
        if panel == CAL:
            rows.append(scene[:1])
        else:
            control = scene[5].copy()
            control[:, 1150:3600] = scene[0, :, 1150:3600]
            rows.append(np.stack((scene[0], control, *scene[5:7], *scene[3:5])))
    return scores(np.concatenate(rows))


def generate(workers, panel):
    keys = [(panel, mode, i) for mode in range(4) for i in range(0, 1000, 20)]
    out = np.concatenate(workers.map(batch, keys))
    assert np.isfinite(out).all()
    return out.reshape(4000, 1 if panel == CAL else 6, 2)


def cells(pair):
    a, b = pair.T
    result = [int(x.sum()) for x in (a & ~b, b & ~a, a & b, ~a & ~b)]
    assert sum(result) == len(a)
    return result


def report(label, calibration, test):
    cutoff = np.partition(calibration, 3959)[3959]
    hit = test > cutoff
    bg, sham = hit[:, :2].T
    same = np.array_equal(test[:, 0], test[:, 1])
    print(label, "cutoff", f"{cutoff:.8f}", "calibration FP", sum(calibration > cutoff))
    print("background and endpoints equal", same, "FP", bg.sum(), sham.sum())
    print("pair group forward_only reverse_only both neither background_FP")
    for first, name in [(2, "W2"), (4, "P5")]:
        pair = hit[:, first:first+2]
        print(name, "all", *cells(pair), bg.sum())
        for m in range(4):
            keep = np.arange(len(test)) // 1000 == m
            print(name, m, *cells(pair[keep]), bg[keep].sum())
            print(name, "omit"+str(m), *cells(pair[~keep]), bg[~keep].sum())
        gap = np.abs(test[:, first] - test[:, first+1])
        print(name, "max score gap", f"{gap.max():.6g}")
    a, b, both, _ = cells(hit[:, 2:4])
    radius = sqrt(log(40)/(2*len(test)))
    lower = max(0, both/len(test)-radius)
    upper = min(1, bg.mean()+radius)
    print("W2 both lower", f"{lower:.6f}", "FP upper", f"{upper:.6f}")
    if label == "fold":
        print("planned checks pass", same and a+b == 0 and lower >= .50 and upper <= .05)
    assert same


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    digest = hashlib.sha256((ROOT/"scenes.py").read_bytes()).hexdigest()
    assert digest == "f93990315d9b6aea2dd019fd73f84d9722e1464646555b97f373bc8b32073717"
    print("class counts by size starting at 1", *np.bincount(SIZES)[1:])
    with Pool(3) as pool:
        cal = generate(pool, CAL)
        test = generate(pool, TEST)
    for k, label in enumerate(["fold", "raw"]):
        report(label, cal[:, 0, k], test[:, :, k])
