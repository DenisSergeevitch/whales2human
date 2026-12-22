"""T02 #1586: calibrate the two-condition screen, not the full #1327 test."""
import argparse
import csv
import runpy
from math import sqrt
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SCORE = HERE.parent / 'wait-count' / 'score.py'
DAYS = (4, 6, 8, 12, 16, 24)
NS = (3, 5, 10, 20)
BETAS = (0.0, -0.05, -0.10, -0.15)
REPS = 400
SEED = 1328


def pool(s01, s19):
    """The 110 scored `screen` decisions of #1327, with baseline features."""
    mod = runpy.run_path(str(SCORE))
    sections, first = mod['load'](s01, s19)
    bad = mod['disputed'](sections.values())
    rows, _, _ = mod['challenge_set'](sections, first, bad, 'screen')
    x = np.array([(1.0, *r.x) for r in rows])
    z = np.array([r.count for r in rows], float)
    y = np.array([r.y for r in rows], float)
    dates = np.array([r.a.day for r in rows])
    return x, z, y, dates


def leave_one_date_out(x, z, y, dates):
    """Same estimator as #1327 evaluate(): date-equal MSE and fold slopes."""
    mse0, mse1, slopes = [], [], []
    for day in np.unique(dates):
        test = dates == day
        train = ~test
        med = np.nanmedian(x[train], axis=0)
        raw = np.where(np.isnan(x), med, x)
        b0 = np.linalg.lstsq(raw[train], y[train], rcond=None)[0]
        b1 = np.linalg.lstsq(np.column_stack((raw[train], z[train])), y[train], rcond=None)[0]
        p0 = raw[test] @ b0
        p1 = raw[test] @ b1[:-1] + z[test] * b1[-1]
        mse0.append(((y[test] - p0) ** 2).mean())
        mse1.append(((y[test] - p1) ** 2).mean())
        slopes.append(b1[-1])
    return np.mean(mse0), np.mean(mse1), np.array(slopes)


def limits(counts, reps):
    """Numbers of null cells exceeding the local and global limits (strict)."""
    return sum(k * 20 > reps for k in counts), sum(k * 10 > reps for k in counts)


def wilson(k, n):
    """Pointwise 95% interval for a Monte Carlo proportion."""
    q = 1.959963984540054
    p = k / n
    mid = (p + q*q/(2*n)) / (1 + q*q/n)
    radius = q * sqrt((p*(1-p) + q*q/(4*n))/n) / (1 + q*q/n)
    return mid - radius, mid + radius


def simulate(x, z, y, fitted_sd):
    # For generating synthetic samples only, not the real date holdouts.
    x = np.where(np.isnan(x), np.nanmedian(x, axis=0), x)
    pred = x @ np.linalg.lstsq(x, y, rcond=None)[0]
    fitted = np.sqrt(((y - pred) ** 2).sum() / (len(y) - x.shape[1]))
    sd = fitted if fitted_sd else 1.4238
    print(f'pool SD {fitted:.9f}, simulation SD {sd:.9f}')
    rng = np.random.default_rng(SEED)
    rows, nulls = [], []
    for D in DAYS:
        for n in NS:
            idx = rng.integers(0, len(y), size=(REPS, D*n))
            X, Z = x[idx], z[idx]
            eps = rng.normal(size=idx.shape) * sd
            days = np.repeat(np.arange(D), n)
            outcomes = [pred[idx] + beta * (Z - z.mean()) + eps for beta in BETAS]
            loss0, loss1, negative = np.zeros((3, len(BETAS), D, REPS))
            deficient = np.zeros(REPS, dtype=bool)
            for d in range(D):
                tr, te = days != d, days == d
                train, test = X[:, tr], X[:, te]
                full = np.concatenate((train, Z[:, tr, None]), axis=2)
                singular = np.linalg.svd(full, compute_uv=False)
                deficient |= singular[:, -1] <= 1e-15 * singular[:, 0]
                # The same two design matrices apply to every planted effect.
                P0, P1 = np.linalg.pinv(train, rcond=1e-15), np.linalg.pinv(full, rcond=1e-15)
                for j, Y in enumerate(outcomes):
                    b0 = np.einsum('rkn,rn->rk', P0, Y[:, tr])
                    b1 = np.einsum('rkn,rn->rk', P1, Y[:, tr])
                    p0 = np.einsum('rnp,rp->rn', test, b0)
                    p1 = np.einsum('rnp,rp->rn', test, b1[:, :-1]) + Z[:, te]*b1[:, -1:]
                    loss0[j, d] = ((Y[:, te]-p0)**2).mean(axis=1)
                    loss1[j, d] = ((Y[:, te]-p1)**2).mean(axis=1)
                    negative[j, d] = b1[:, -1] < 0
            gain = 1 - loss1.mean(axis=1) / loss0.mean(axis=1)
            if not np.isfinite(gain).all():
                raise ValueError('non-finite gain')
            signs = 3 * negative.sum(axis=1) >= 2 * D
            passed = (gain >= .01) & signs
            for j, beta in enumerate(BETAS):
                rows.append((D, n, beta, REPS, f'{passed[j].mean():.4f}',
                             f'{signs[j].mean():.4f}', f'{gain[j].mean():.6f}'))
            k = int(passed[0].sum())
            lower = int((passed[0] & ~deficient).sum())
            nulls.append(k)
            lo, hi = wilson(k, REPS)
            se = sqrt((k/REPS) * (1-k/REPS) / REPS)
            print(f'null {D}x{n}: {k}/{REPS} {k/REPS:.2%} SE={100*se:.2f} pp [{lo:.2%}, {hi:.2%}] '
                  f'deficient={deficient.sum()} retained passes={lower}')
    local, stop = limits(nulls, REPS)
    print(f'null cells >5%: {local}/{len(nulls)}; >10%: {stop}/{len(nulls)}')
    if stop:
        print('STOP: calibration failed; no sample-size recommendation')
    else:
        print('No global stop; cells above 5% remain ineligible.')
    return rows  # Keep the original audit format, not a sizing table for publication.


def main(s01, s19, output, fitted_sd=False):
    if output.resolve().is_relative_to(HERE.parents[1]) or output.exists():
        raise ValueError('choose a new output file outside the checkout')
    x, z, y, dates = pool(s01, s19)
    m0, m1, slopes = leave_one_date_out(x, z, y, dates)
    print(f'rebuild: n={len(y)} dates={len(slopes)} MSE {m0:.9f} {m1:.9f}')
    print('count slopes:', *(f'{s:+.7f}' for s in slopes))
    print('waits <= 0.6 s:', int((y <= np.log(.6)).sum()))
    if len(y) != 110 or len(slopes) != 11 or not (slopes < 0).all():
        raise ValueError('does not reproduce #1327 screen sample and direction')
    if not np.allclose([m0, m1], [3.690514977, 3.285086812], rtol=0, atol=1e-8):
        raise ValueError('does not reproduce #1327 screen MSE')
    rows = simulate(x, z, y, fitted_sd)
    with output.open('x', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow('dates per_date beta reps pass sign_only gain'.split())
        writer.writerows(rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('s01', 's19', 'output'):
        parser.add_argument(arg, type=Path)
    parser.add_argument('--fitted-sd', action='store_true', help='replay original fitted noise')
    main(**vars(parser.parse_args()))
