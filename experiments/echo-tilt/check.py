"""Held-band test on the confirmed support of the previous paired audit."""
from collections import namedtuple
from hashlib import sha256
from pathlib import Path
import runpy
import sys

import numpy as np

PARENT = "513978859d58b6e0570044efa03855ff7212879867e2e649c7b4514a4d20e28d"
METHODS = ("smooth", "copy", "sham")
HZ = 234.375*np.arange(5, 43)
HIGH = HZ >= 5000
X = HZ/10000
SMOOTH = np.column_stack([np.ones(38), X, X**2])
DELAY = np.r_[0, np.repeat(np.arange(1,257), 8)]
AMP = np.r_[0, np.tile([-.8,-.6,-.4,-.2,.2,.4,.6,.8], 256)]
FIT = namedtuple("Fit", "curves chosen candidates")


def copy(d, r):
    return 10*np.log10(1+r*r+2*r*np.cos(2*np.pi*HZ*d/120000))


SHAPES = copy(DELAY[:,None], AMP[:,None])


def folds():
    halves = [np.array_split(np.flatnonzero(m), 4) for m in (~HIGH, HIGH)]
    for part in zip(*halves):
        test = np.concatenate(part)
        yield np.setdiff1d(np.arange(len(HZ)), test), test


def reconstruct(y):
    curves = np.full((3, *y.shape), np.nan)
    choices, counts = [], []
    clicks = np.arange(len(y))
    for train, test in folds():
        # OLS is linear. Fit the measured curve and each candidate shape
        # separately on observed frequencies, then subtract their fits.
        op = SMOOTH@np.linalg.pinv(SMOOTH[train])
        quadratic = y[:,train]@op.T
        ripples = SHAPES - SHAPES[:,train]@op.T
        selected, near = [], []
        for e in y[:,train]-quadratic[:,train]:
            rmse = np.sqrt(np.mean((ripples[:,train]-e)**2, axis=1))
            best = rmse.min()
            selected.append(np.flatnonzero(rmse <= best+1e-10)[0])
            near.append(256 if rmse[0] <= best+.1 else
                        int(np.sum(rmse[1:].reshape(256,8).min(axis=1) <= best+.1)))
        choices.append(selected)
        counts.append(near)
        for z, idx in enumerate((np.zeros_like(clicks), selected, np.roll(selected,-1))):
            curves[z][:,test] = quadratic[:,test]+ripples[idx][:,test]
    assert np.isfinite(curves).all()
    return FIT(curves, np.array(choices), np.array(counts))


def balance_change(spectra):
    tilt = spectra[..., HIGH].mean(axis=-1)-spectra[..., ~HIGH].mean(axis=-1)
    return tilt[..., -2:].mean(axis=-1)-tilt[..., :2].mean(axis=-1)


def sign(z):
    return np.where(abs(z) <= 1e-9, 0, np.sign(z))


def evaluate(a, b):
    ratio = b-a
    fit = reconstruct(ratio)
    mae = np.mean(abs(fit.curves-ratio), axis=(1,2))
    delta = balance_change(fit.curves)
    product = sign(delta)*sign(balance_change(ratio))
    credit = (1+product)/2
    base = balance_change(a)
    reversed_tag = bool(sign(base)*sign(balance_change(b)) < 0)
    predicted = sign(base)*sign(base+delta) < 0
    return np.column_stack([mae,credit]), reversed_tag, predicted, fit


def known():
    for name, r in (("smooth", 0), ("varying", .8)):
        y = 2-3*X+X**2+copy(np.array([5,5,15,15])[:,None], r)
        fit = reconstruct(y)
        errors = np.mean(abs(fit.curves-y), axis=(1,2))
        assert errors[1] < 1e-6
        print("control", name, "mean absolute dB", *(f"{x:.8f}" for x in errors))
    # Bins are integer multiples of 120 kHz / 512.
    for alias in (512-DELAY, DELAY+512):
        assert np.max(abs(SHAPES-copy(alias[:,None], AMP[:,None]))) < 1e-9
    print("aliases verified at 512-d and d+512 samples, sample rate 120000 Hz")


def noisy_controls():
    """Post hoc power check using the same held bands and 168 clicks per draw."""
    rng = np.random.default_rng(3907)
    print("rho amplitude smooth_dB copy_minus_smooth_dB copy_wins_of_10")
    for rho in (.5, .9):
        groups = []
        for _ in range(10):
            noise = rng.normal(size=(168, len(HZ)))
            for j in range(1, len(HZ)):
                noise[:, j] = rho*noise[:, j-1]+np.sqrt(1-rho*rho)*noise[:, j]
            delays = rng.integers(1, 257, size=(168, 1))
            groups.append((noise, delays))
        for amplitude in (0., .2, .3, .4):
            smooth, delta = [], []
            for noise, delays in groups:
                # Set noise separately per condition to match the observed
                # smooth-model error. The copy fit never sets this scale.
                signal = 2-3*X+X**2+copy(delays, amplitude)
                def smooth_loss(y):
                    residual = np.empty_like(y)
                    for train, test in folds():
                        coeff = np.linalg.lstsq(SMOOTH[train], y[:, train].T, rcond=None)[0]
                        residual[:, test] = y[:, test] - (SMOOTH[test] @ coeff).T
                    return abs(residual).mean()
                low, high = 0., 15.
                assert smooth_loss(signal) < 3.074317 < smooth_loss(signal+high*noise)
                for _ in range(26):
                    mid = (low+high)/2
                    if smooth_loss(signal+mid*noise) < 3.074317:
                        low = mid
                    else:
                        high = mid
                y = signal + high*noise
                errors = np.mean(abs(reconstruct(y).curves-y), axis=(1, 2))
                assert abs(errors[0] - 3.074317) < 1e-6
                smooth.append(errors[0])
                delta.append(errors[1]-errors[0])
            print(rho, amplitude, f"{np.mean(smooth):.4f}", f"{np.mean(delta):+.4f}",
                  sum(d < 0 for d in delta))


def summary(rows):
    return " ".join(f"{err:.6f}/{100*agree:.3f}" for err,agree in rows)


def ambiguity(candidates):
    x = np.concatenate(candidates)
    return (f"near-delay counts {x.min()} to {x.max()} median {np.median(x):.1f}"
            f" multiple {np.sum(x>1)}/{x.size}, all 256 {np.sum(x==256)}")


def audit(data):
    known()
    means, all_counts = {}, []
    flips = np.zeros((2,3), dtype=int)
    n = np.zeros(2, dtype=int)
    print("methods", *METHODS, "cells MAE_dB/sign_percent")
    for day, views in data.items():
        events, counts = [], []
        for a,b in views:
            stats, real, predicted, fit = evaluate(a.db, b.db)
            events.append(stats)
            flips[int(real)] += predicted
            n[int(real)] += 1
            counts.append(fit.candidates.ravel())
        all_counts.extend(counts)
        means[day] = np.mean(events, axis=0)
        print(day, len(events), summary(means[day]), ambiguity(counts))
    assert n.tolist() == [26,13]
    for actual in [1,0]:
        print("predicted flips on", n[actual], "reversed" if actual else "others", *flips[actual])
    print("all", ambiguity(all_counts))
    passes = True
    for skip in (None, *means):
        agg = np.mean([v for d,v in means.items() if d != skip], axis=0)
        passes &= (agg[1,0] < min(agg[0,0],agg[2,0]) and
                   agg[1,1] > max(agg[0,1],agg[2,1]))
        print("omit", skip, summary(agg))
    print("copy advantage", bool(passes))


def load(tables, sensors, parent):
    if sha256(parent.read_bytes().replace(b"\r\n", b"\n")).hexdigest() != PARENT:
        raise ValueError("Unexpected paired-view code")
    return runpy.run_path(str(parent))["support"](tables, sensors)


if __name__ == "__main__":
    if sys.argv[1:] == ["--noise"]:
        noisy_controls()
    else:
        audit(load(*map(Path, sys.argv[1:])))
