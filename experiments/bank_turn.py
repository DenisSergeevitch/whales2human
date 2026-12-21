import argparse
import sys
from itertools import product
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.spatial.transform import Rotation

sys.path.insert(0, str(Path(__file__).resolve().parent))
import three_click_pitch as source


def orientation(sensor, sign):
    angles = sensor[:, [3, 1, 2]] * [1, sign, 1]
    return Rotation.from_euler("ZYX", angles, degrees=True)


def audit(folder, tag, sensor):
    path = next((folder / "S06").glob(f"sw??_{tag}prh10.mat"))
    mat = loadmat(path, variable_names=["Aw", "Mw"])
    for sign in (-1, 1):
        rotation = orientation(sensor[::10], sign)
        errors = []
        for key in ("Aw", "Mw"):
            world = rotation.apply(mat[key][:len(sensor):10])
            unit = world / np.linalg.norm(world, axis=1, keepdims=True)
            errors.append(1 - np.linalg.norm(np.nanmean(unit, axis=0)))
        print("dispersion", tag, sign, *errors)


def block(sensor, tick, sign, shifted=False):
    r = orientation(sensor[tick-40:tick+1:5], sign)
    step = (r[1:] * r[:-1].inv()).as_rotvec()
    forward = (Rotation.from_rotvec(step/2) * r[:-1]).apply([1, 0, 0])
    up = [0, 0, 1] - forward[:, 2:] * forward
    length = np.linalg.norm(up, axis=1, keepdims=True)
    up = np.divide(up, length, out=np.zeros_like(up), where=length > 1e-12)
    a, b = [abs((step * axis).sum(axis=1)) for axis in (forward, up)]
    if shifted:
        b = np.roll(b, 4)
    total = np.maximum(a, b).sum()
    return np.minimum(a, b).sum()/total if total else 0., a.sum(), b.sum()


def design(trials, sensors, sign=-1, early=False, shifted=False):
    x, y = [], []
    for t in trials:
        sensor = sensors[t.tag]
        k = t.tick - 51 * early
        history = sensors["early"][t.row] if early else t.x[0]
        x.append((*history, *block(sensor, k, sign), *block(sensor, k-40, sign)))
        y.append(block(sensor, k+40, sign, shifted)[0])
    return np.array(x), np.array(y)


def ridge(x, y, train):
    center = x[train].mean(axis=0)
    sd = x[train].std(axis=0)
    z = (x-center)/np.where(sd > 0, sd, 1)
    a = z[train]
    w = np.linalg.solve(a.T @ a + 10*np.eye(a.shape[1]), a.T @ (y[train]-y[train].mean()))
    return y[train].mean() + z @ w, w[-1]


def forecast(x, y, groups, keep):
    pred = np.zeros(len(y))
    for g in np.unique(groups[keep]):
        test = keep & (groups == g)
        train = keep & ~test & (groups != source.TEST)
        pred[test] = ridge(x, y, train)[0][test]
    return pred


def losses(tags, mask, y, p, q):
    return np.array([[np.mean((v[tags == d]-y[tags == d])**2) for v in (p, q)]
                     for d in np.unique(tags[mask])])


def summary(tags, mask, y, p, q):
    return np.mean([[(v[m]-y[m]) @ (v[m]-y[m])/m.sum() for v in (p, q)]
                    for d in np.unique(tags[mask]) if (m := mask & (tags == d)).any()], axis=0)


def score(trials, sensors, transfer):
    tags = np.array([t.tag for t in trials])
    groups = np.where(np.isin(tags, ["078a", "085a", "090a"]), "5151", tags)
    cue = np.array([t.cue for t in trials])
    dev = tags != source.TEST
    test = ~dev if transfer else dev
    all_rows = np.ones(len(tags), bool)
    for g in np.unique(groups[test]):
        c = cue[groups == g]
        print("support", g, len(c), c.std())
    for name, options in [("early", dict(early=True)), ("reverse", dict(sign=1)),
                          ("shift", dict(shifted=True)), ("primary", {})]:
        x, y = design(trials, sensors, **options)
        full = np.column_stack((x, cue))
        p = forecast(x, y, groups, all_rows)
        q = forecast(full, y, groups, all_rows)
        print(name, *summary(tags, test, y, p, q), "slope", ridge(full, y, dev)[1])
    print("persistence", summary(tags, test, y, x[:, -6], q)[0])
    for d in np.unique(tags[test]):
        m = tags == d
        print(d, m.sum(), *summary(tags, m, y, p, q), (abs(q[m]-y[m]) < abs(p[m]-y[m])).sum())
    for name, flags in [("clear", [t.clear for t in trials]), ("paired", [bool(t.partner) for t in trials]),
                        ("pulse", [bool(t.distinct) for t in trials])]:
        m = test & flags
        if m.any():
            print(name, m.sum(), *summary(tags, m, y, p, q))
    for i in np.flatnonzero(test):
        t = trials[i]
        print("row", t.tag, t.row, t.tick, cue[i], y[i], p[i], q[i], t.agreement,
              t.clear, t.partner, t.distinct)
    if transfer:
        return
    contributions = []
    for g in np.unique(groups):
        m = groups != g
        print("omit", g, *summary(tags, m, y, forecast(x, y, groups, m),
                                  forecast(full, y, groups, m)))
        a, b = losses(tags, ~m, y, p, q).sum(axis=0)
        contributions.append(a-b)
    flips = np.array(list(product([-1, 1], repeat=len(contributions)))) @ contributions
    print("sign tail", (flips >= flips[-1]-1e-12).sum(), len(flips))
    rng = np.random.default_rng(551)
    hits = 0
    for _ in range(999):
        for d in np.unique(tags):
            m = tags == d
            full[m, -1] = np.roll(cue[m], rng.integers(m.sum()))
        rotated = forecast(full, y, groups, dev)
        a, b = summary(tags, dev, y, rotated, q)
        hits += a <= b + 1e-12
    print("rotation tail", hits, 999)


def main(folder, transfer):
    tags = source.TRAIN + ((source.TEST,) if transfer else ())
    trials = source.select(folder, tags)
    calls = source.rows(folder, "retagged/dswp-2014-2016-retagged-maor-2025.csv", tags)
    sensors = {"early": {}}
    for tag in tags:
        sensor = sensors[tag] = source.tag_data(folder, tag)
        audit(folder, tag, sensor)
        starts = [(t*10, i, r["Focal"] == "1.0") for i, r, t, _ in calls[tag]]
        local = [t for t in trials if t.tag == tag]
        print("conflict", tag, sum(t.agreement == "conflict" for t in local))
        for t in local:
            onset = next(s for s, i, _ in starts if i == t.row)
            assert t.tick - 51 + 40 < onset
            sensors["early"][t.row] = source.features(sensor, starts, t.tick-51, t.row)
    score([t for t in trials if t.agreement != "conflict"], sensors, transfer)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("--transfer", action="store_true")
    args = parser.parse_args()
    main(args.folder, args.transfer)
