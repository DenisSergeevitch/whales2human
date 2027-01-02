"""Pool numerical scores from scores.py over all seven fixed receiver choices."""
from __future__ import annotations

import argparse
from itertools import product
from pathlib import Path
import sys
sys.dont_write_bytecode = True

import numpy as np


CHOICES = np.array(list(product([0, 1], repeat=7)))
DATES = np.arange(7)
BACK = np.arange(216) ^ 1


def split_masks(designated):
    n = len(designated)
    return [np.full(n, True), *~np.eye(n, dtype=bool), designated]


def rank(subsets, observed, null):
    """Date x seed, Date x (1 or seed) x 216. Missing a required cell gives rank 218."""
    assert observed.ndim == 2 and null.ndim == 3 and null.shape[2] == 216
    assert len(observed) == len(null)
    out = []
    for take in subsets:
        trial = observed[take].mean(axis=0)
        ref = null[take].mean(axis=0)
        valid = np.isfinite(trial) & np.isfinite(ref).all(axis=1)
        out.append(np.where(valid, 1 + np.sum(ref >= trial[:, None], axis=1), 218))
    return np.stack(out, axis=-1)


def gates(ranks):
    first = ranks[..., 0] <= 2
    leave = first & (ranks[..., 1:-1] <= 10).all(axis=-1)
    return np.stack((first, leave, leave & (ranks[..., -1] <= 10)), axis=-1)


def historical(data):
    raw = data['reference']
    mean, dev = raw.mean(axis=-1, keepdims=True), raw.std(axis=-1, keepdims=True)
    full = (data['replay'] - mean[:, :, None]) / dev[:, :, None]
    ref = (raw - mean) / dev
    dates, designated = data['groups'], data['new']
    pooled = np.stack([full[dates == day].mean(axis=(0, 1)) for day in range(len(designated))])
    base = np.stack([ref[dates == day].mean(axis=(0, 1)) for day in range(len(designated))])
    hist = {}
    for key, arm in (('published', 0), ('masked', 1)):
        hist[key] = rank(split_masks(designated), pooled[:, arm], base[:, None])
    counts = np.bincount(dates)
    only = counts == 1
    hist['seven'] = rank(split_masks(designated[only]), pooled[only, 1], base[only, None])
    return hist


def trial(data):
    d = data['groups']
    ids = np.argsort(d, kind="stable")
    ids = ids[np.bincount(d)[d[ids]] == 1]
    sub = split_masks(data['new'][d[ids]])
    raw = data['reference'][ids]
    mu, sd = raw.mean(axis=-1), raw.std(axis=-1)
    ref = (raw - mu[:, :, None]) / sd[:, :, None]
    ref[:, 1, :] = ref[:, 1, :][:, BACK].copy()
    standardized = (data['one'] - mu[:, None, None]) / sd[:, None, None]
    control = (data['null'] - mu[:, None]) / sd[:, None]
    return sub, ref, standardized, control


def outcomes(sub, ref, one, control):
    actual = np.diagonal(one, axis1=2, axis2=3)
    target = {}
    for how, fun in (('mean', np.mean), ('max', np.max)):
        common = fun(ref, axis=1)[:, None]
        if how == 'mean':
            target['two'] = rank(sub, actual.mean(axis=-1), common)
        target['null_' + how] = rank(sub, fun(control, axis=-1), common)
        pooled = fun(one, axis=-1).transpose(0, 2, 1)
        target[how] = np.stack([rank(sub, pooled[DATES, a], common) for a in CHOICES])
    for key, scores in (('known', actual), ('null_known', control)):
        v = scores.transpose(0, 2, 1)
        target[key] = np.stack([rank(sub, v[DATES, a], ref[DATES, a][:, None])
                                for a in CHOICES])
    reverse = np.diagonal(one[..., ::-1], axis1=2, axis2=3)
    target['selection'] = (actual > reverse) + .5 * (actual == reverse)
    return target


def reestimated(data, rebuilt):
    sub = trial(data)[0]
    means = rebuilt.mean(axis=-1)
    std = rebuilt.std(axis=-1)
    with np.errstate(divide='ignore', invalid='ignore'):
        planted = (data['one'][:, :8] - means) / std
        null = (rebuilt - means[..., None]) / std[..., None]
    obs, ref = {}, {}
    obs['mean'] = planted.mean(axis=-1)
    ref['mean'] = null.mean(axis=-2)
    obs['known'] = np.stack([planted[:, :, i, i] for i in range(2)], axis=2)
    ref['known'] = np.stack([null[:, :, i, i] for i in range(2)], axis=2)
    return {'re_' + k: np.stack([rank(sub, obs[k][DATES, :, a], ref[k][DATES, :, a, :])
                                 for a in CHOICES]) for k in ('mean', 'known')}


def print_history(rows, counts):
    print("S429C historical reconstruction, eight dates and eleven unordered pairs")
    print("sum over both directions, for these paired comparisons only")
    for title, total in zip(("marks", "vetoed marks", "eligible listener anchors"),
                            counts.sum(axis=(0, 1))):
        print(f"  {title}: {total}")
    print("cumulative gates out of 40 seeds")
    for arm in ('published', 'masked', 'seven'):
        print(f"  {arm}: ", *gates(rows[arm]).sum(axis=0))
    assert gates(rows['published'])[:, -1].sum() == 38
    assert gates(rows['masked'])[:, -1].sum() == 36


def summary(rows):
    print("seven dates with one pair, 128 fixed assignments x 40 seeds")
    print("arm, passed all dates / with omissions / with subset, out of 40 on average")
    for key in ('two', 'mean', 'known', 'max'):
        g = gates(rows[key])
        per = g.sum(axis=-2)
        print(f"  {key}: " + " ".join(f"{z:.4f}" for z in per.reshape(-1, 3).mean(axis=0)))
        if per.ndim == 2:
            tt = per[:, -1]
            print("    min median max, assignments at least 32/40:",
                  tt.min(), np.median(tt), tt.max(), np.sum(tt >= 32))
            print("    total complete decisions:", int(tt.sum()), "of", g[..., 2].size)
            # Counts failing each robustness gate among all-date passes.
            omit = ((rows[key][:, :, 1:-1] > 10) & g[:, :, 0, None]).sum(axis=(0, 1))
            print("    specific omission failures (increasing order):", *sorted(omit))
    zero = {}
    for key in ('mean', 'known', 'max'):
        passed = gates(rows['null_' + key])[..., -1]
        zero[key] = passed.mean()
        print(f"  null {key}: {passed.sum()}/{passed.size} ({100 * zero[key]:.4f}%)")
    loc = rows['selection'].mean(axis=(1, 2))
    print("active-side selection, date percentages sorted:",
          " ".join(f"{100*z:.3f}" for z in sorted(loc)))
    print(f"mean {loc.mean()*100:.3f}%, vs half {100*(loc.mean()-.5):+.3f} pp")
    two = gates(rows['two'])[:, -1].astype(float)
    one = gates(rows['mean'])[:, :, -1].mean(axis=0)
    loss = two - one
    draws = np.random.default_rng(429).integers(0, 40, size=(10000, 40))
    low, high = np.quantile(loss[draws].mean(axis=1), [.025, .975], method="linear")
    print(f"paired mean loss {100*loss.mean():.3f} pp, 95% resampling [{100*low:.3f}, {100*high:.3f}]")
    material = (two.sum() >= 32 and one.mean() < .80 and loss.mean() >= .15 and
                low > 0 and zero['mean'] <= .05)
    strong = gates(rows['mean'])[:, :, -1].sum(axis=1).min() >= 32 and zero['mean'] <= .05
    print("primary:", "material loss" if material else "refuted" if strong else "unresolved")
    for key in ('known', 'max'):
        gain = gates(rows[key])[:, :, -1].mean() - one.mean()
        rescue = zero[key] <= .05 and gain >= .15 and one.mean() + gain >= .80
        print(f"{key} gain {100*gain:+.3f} pp, diagnostic rescue {rescue}")
    for key in ('mean', 'known'):
        if 're_' + key not in rows:
            continue
        r = rows['re_' + key]
        old = gates(rows[key])[:, :8, 2]
        new = gates(r)[:, :, 2]
        print(f"{key} seeds 0 to 7, frozen {old.sum()}/{old.size}, rebuilt {new.sum()}/{new.size}, "
              f"lost {(old & ~new).sum()}, gained {(new & ~old).sum()}, "
              f"abstained {np.any(r == 218, axis=2).sum()}")


def run(private, replay_only=False):
    data = np.load(private / "primary.npz")
    rows = historical(data)
    print_history(rows, data['counts'])
    if replay_only:
        return
    rows.update(outcomes(*trial(data)))
    path = private / 'rebuilt.npz'
    if path.exists():
        rows.update(reestimated(data, np.load(path)['rebuilt']))
    else:
        print("Rebuilt sensitivity pending")
    summary(rows)
    np.savez(private / "ranks.npz", **rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("private", type=Path)
    parser.add_argument("--replay-only", action="store_true")
    args = parser.parse_args()
    run(args.private, args.replay_only)
