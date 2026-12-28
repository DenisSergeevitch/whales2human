"""Prediction on the next annotation conditional on an already late beat."""
from collections import Counter, namedtuple
from decimal import Decimal
from itertools import product
from pathlib import Path
import sys

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view
from scipy.special import expit

sys.path.insert(0, str(Path(__file__).resolve().parent))
from inputs import DEPLOYMENTS, verify
from windows import Device, read_times, s06

SEC = 10**9
TICK = SEC // 10
Case = namedtuple("Case", "tag ordinal outcome cue early fraction features lead reverse")
MODELS = "constant fraction history plus_peak plus_early"


def delays(t, device, cuts):
    """Integer ns. Only the risk screen and outcome can read a subsequent mark."""
    tag = device.tag
    cuts["marks"] += len(t)
    cuts["short"] += min(5, len(t))
    last = np.arange(5, len(t))
    hist = sliding_window_view(np.diff(t), 5)
    p = np.sort(hist, axis=1)[:, 2]

    def keep(label, flag):
        nonlocal last, hist, p
        cuts[label] += int((~flag).sum())
        last, hist, p = last[flag], hist[flag], p[flag]

    keep("pace", (p >= 4*TICK) & (p <= SEC)
         & ((hist >= SEC//4) & (hist <= 15*TICK)
            & (5 * abs(hist - p[:, None]) <= p[:, None])).all(axis=1))
    keep("terminal", last < len(t)-1)
    keep("not_late", 5 * (t[last+1] - t[last]) > 8*p)
    n = k = 0
    faults = [(round(10*u)-10, round(10*v)+10) for u, v in s06.FAULTS.get(tag, [])]
    for j, period, gaps in zip(last, p, hist):
        stop = t[j]
        if tag == "sw15_091a" and stop - 30*SEC <= 6432*SEC and 5*stop + 11*period >= 5*6432*SEC:
            cuts["clock"] += 1
            continue
        if tag == "sw15_091a" and stop > 6432*SEC:
            stop -= 1123*SEC//100
        if not device.inside((stop - 30*SEC)/SEC, (5*stop + 11*period)/(5*SEC)):
            cuts["outside"] += 1
            continue
        a, i = stop // TICK, (stop + period) // TICK
        if any(lo <= idx <= hi for idx in (a, a-50) for lo, hi in faults):
            cuts["pressure"] += 1
            continue
        lead = (5*stop + 8*period - 5*(i+1)*TICK) / (5*SEC)
        if lead < .1 or i+1 >= len(device.p) or i >= len(device.rough):
            raise ValueError("issue boundary or file length")
        m = device.rough[i - 10*np.arange(6)]
        depth, earlier = device.p[[a, a-50]]
        if not np.isfinite(np.r_[depth, earlier, m]).all():
            cuts["invalid"] += 1
            continue
        occupied = len(np.unique((t[j] - t[np.searchsorted(t, t[j]-30*SEC, side="right"):j+1])//SEC))
        relative = gaps / period
        features = [np.log((k+1)/(5+n-k)), period/SEC, *relative, relative.std(), occupied,
                    depth, (depth-earlier)/5, *np.log1p(1000*m[1:3])]
        cue = int(m[0] > max(m[1], m[2]))
        early = int(m[3] > max(m[4], m[5]))
        y = int(9*period <= 5*(t[j+1]-t[j]) <= 11*period)
        reverse = int(m[3] > max(m[1], m[2]))
        yield Case(tag, int(j+1), y, cue, early, (k+1)/(n+6), features, lead, reverse)
        # Another anchor necessarily observes this next mark before its issue.
        n, k = n+1, k+y


def records(clicks, directory):
    verify(clicks, directory)
    differences = 0

    def nanos(token):
        nonlocal differences
        # Preserve half-ns ties in the file before rounding to even.
        exact = round(Decimal(token.decode("ascii")) * SEC)
        differences += int(exact != round(float(token) * SEC))
        return exact

    ticks = read_times(clicks, parse=nanos)
    print("ns differing if read as float first", differences)
    rows, cuts = [], Counter()
    for tag in DEPLOYMENTS:
        t = ticks[tag].astype(np.int64)
        rows.extend(delays(t, Device(directory, tag), cuts))
    print("screen", dict(cuts))
    return rows


def logistic(x, y, train):
    """Standardize on training opportunities only. Newton steps with backtracking."""
    base = x[train]
    sd = base.std(0)
    z = np.column_stack((np.ones(len(y)), (x-base.mean(0))/np.where(sd > 0, sd, 1)))
    a, b = z[train], y[train]
    penalty = np.diag([0.] + [10.]*x.shape[1])
    beta = np.zeros(z.shape[1])

    def cost(w):
        return np.logaddexp(0, (1-2*b)*(a @ w)).sum() + 5*w[1:] @ w[1:]

    for _ in range(60):
        prob = expit(a @ beta)
        grad = a.T @ (prob - b) + penalty @ beta
        hessian = (a.T * (prob*(1-prob))) @ a + penalty
        step = np.linalg.solve(hessian, grad)
        if np.max(abs(step)) < 1e-10:
            break
        for shrink in range(40):
            trial = beta - step / 2**shrink
            if cost(trial) <= cost(beta) + 1e-10:
                beta = trial
                break
        else:
            raise ArithmeticError("line search")
    else:
        raise ArithmeticError("convergence")
    return z[~train] @ beta, beta[-1]


def forecast(rows):
    dates = np.array([w.tag[5:8] for w in rows])
    groups = np.array([{"091": "090", "100": "097"}.get(d, d) for d in dates])
    y = np.array([w.outcome for w in rows])
    c = np.array([w.cue for w in rows])
    e = np.array([w.early for w in rows])
    f = np.array([w.fraction for w in rows])
    x = np.array([w.features for w in rows])
    losses, scales = np.empty((len(rows), 5)), {}
    for group in dict.fromkeys(groups):
        fit = groups != group
        rate = y[fit].mean()
        if not 0 < rate < 1:
            raise ValueError("one training class")
        hist, _ = logistic(x, y, fit)
        peak, slope = logistic(np.column_stack((x, c)), y, fit)
        shift, other = logistic(np.column_stack((x, e)), y, fit)
        scales[group] = [slope, other]
        logits = np.column_stack((np.full(len(hist), np.log(rate/(1-rate))),
                                  np.log(f[~fit]/(1-f[~fit])), hist, peak, shift))
        losses[~fit] = np.logaddexp(0, (1-2*y[~fit, None])*logits)
    return dates, groups, y, c, losses, scales


def report(rows):
    dates, groups, y, cue, loss, slopes = forecast(rows)
    print("minimum margin in seconds", f"{min(w.lead for w in rows):.9f}")
    print("date n returns cues returns_with_cue", MODELS, "history-minus-peak")
    for d in [tag[5:8] for tag in dict.fromkeys(k[:-1] for k in DEPLOYMENTS)]:
        pick = dates == d
        print(d, pick.sum(), y[pick].sum(), cue[pick].sum(), (y*cue)[pick].sum(),
              summary(loss[pick].mean(0)) if pick.any() else "no forecasts")
    print("pooled", len(rows), y.sum(), cue.sum(), (y*cue).sum(), summary(loss.mean(0)))
    means = np.array([np.mean([loss[dates == day].mean(0)
                               for day in np.unique(dates[groups == g])], axis=0) for g in slopes])
    print("equal groups", len(means), summary(means.mean(0)))
    print("group peak_slope earlier_slope retained_gain_without_group")
    diff = means[:, 2] - means[:, 3]
    for j, (g, beta) in enumerate(slopes.items()):
        print(g, *(f"{v:.8f}" for v in [*beta, np.delete(diff, j).mean()]))
    ge = sum((diff * sign).mean() >= diff.mean() - 1e-12
             for sign in product([-1, 1], repeat=len(diff)))
    print("positive slopes", sum(v[0] > 0 for v in slopes.values()), "of", len(slopes))
    print("groups improved", (diff > 0).sum(), "signs at least observed", ge, "/", 2**len(diff))
    gain = loss[:, 2] - loss[:, 3]
    print("opportunities improved tied worsened", (gain > 0).sum(), (gain == 0).sum(), (gain < 0).sum())
    for name, j in [("worst", gain.argmin()), ("best", gain.argmax())]:
        w = rows[j]
        print(name, w.tag, w.ordinal, "cue", w.cue, "return", w.outcome, summary(loss[j]))


def summary(r):
    return " ".join(f"{z:.8f}" for z in [*r, r[2]-r[3]])


if __name__ == "__main__":
    report(records(*sys.argv[1:]))
