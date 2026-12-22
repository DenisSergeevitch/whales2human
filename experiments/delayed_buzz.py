"""T-95 / #160. Forecast a marked buzz start in a different tag's minute."""
import argparse
import hashlib
import random
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import rdata
from scipy.optimize import minimize
from scipy.special import expit

SHA = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
TRAIN = ["248b", "250a", "253b", "253c"]
PAIRS = [("241a", "241b"), ("244a", "245a"), ("255b", "255c"), ("259a", "259b")]
# Hour and minute of attachment in Table 1, check only.
ON = {"241a": "08:32", "241b": "09:43", "244a": "19:20", "245a": "19:22",
      "248b": "06:23", "250a": "11:32", "253b": "08:07", "255b": "07:11",
      "255c": "08:03", "259a": "09:25", "259b": "10:28"}
MIN = 60000


@dataclass
class Series:
    key: str
    time: np.ndarray
    row: np.ndarray
    good: np.ndarray
    first: np.ndarray
    x: np.ndarray
    y: np.ndarray
    history: np.ndarray
    depth: np.ndarray
    ok: np.ndarray


def extract(key, frame):
    t = np.rint(frame.datetime.to_numpy()*1000).astype(np.int64)
    assert np.all(np.diff(t) == MIN)
    if key in ON:
        stamp = datetime.strptime("2019"+key[:3]+ON[key], "%Y%j%H:%M")
        lag = t[0]/1000-stamp.replace(tzinfo=timezone.utc).timestamp()
        assert 0 <= lag < 120, (key, lag)
        print(key, "first bin seconds after listed minute", round(lag, 1))
    cols = ["BUZZ_pres", "depth_first", "fluken", "DW_2h", "UPAS_2h", "TS"]
    values = frame[cols].to_numpy(dtype=float, na_value=np.nan)
    y, depth, strokes, *_ = values.T
    valid = np.isfinite(values).all(1) & np.isin(y, [0, 1])
    baseline = frame.baseline.to_numpy()
    good = valid & baseline
    # First uninterrupted baseline stretch, irrespective of individual missing labels.
    start = np.flatnonzero(baseline)[0]
    first = np.zeros(len(t), bool)
    first[start:] = np.logical_and.accumulate(baseline[start:])
    x = np.zeros((len(t), 15))
    history = np.zeros(len(t))
    ok = np.zeros(len(t), bool)
    for i in np.flatnonzero(good):
        if i < 10 or not good[i-10:i].all():
            continue
        d = depth[i]
        change = d-depth[i-1]
        history[i] = y[i-10:i].sum()
        # At time t only the first depth of the target minute enters.
        x[i] = [d, change, d-depth[i-3], abs(change), d >= 50, d >= 200, d >= 600,
                strokes[i-1], strokes[i-3:i].mean(), y[i-1], y[i-3:i].mean(),
                history[i]/10, *values[i-1, 3:]]
        ok[i] = True
    print(key, "total outside missing history usable", len(t), (~baseline).sum(),
          (baseline & ~valid).sum(), (good & ~ok).sum(), ok.sum())
    return Series(key, t, frame.source.to_numpy(), good, first, x, y, history, depth, ok)


def read(path, transfer):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Check the supplementary release")
    raw = rdata.read_rda(path)
    m = raw["mtab"]
    m["baseline"] = raw["fitBool_baseline"]
    m["source"] = np.arange(1, len(m)+1)
    assert len(m) == 17710
    keys = TRAIN + ([k for pair in PAIRS for k in pair] if transfer else [])
    return {k: extract(k, m[m.ind == "sw19_"+k].sort_values("datetime")) for k in keys}


def fit(data):
    x = np.vstack([data[k].x[data[k].ok] for k in TRAIN])
    y = np.concatenate([data[k].y[data[k].ok] for k in TRAIN])
    mu, sd = x.mean(0), x.std(0)
    sd[sd == 0] = 1

    def design(v):
        return np.c_[np.ones(len(v)), (v-mu)/sd]

    z = design(x)

    def cost(w):
        s = z@w
        return (np.sum(np.logaddexp(0, s)-s*y)+5*(w[1:]@w[1:]),
                z.T@(expit(s)-y)+np.r_[0, 10*w[1:]])

    result = minimize(cost, np.zeros(z.shape[1]), method="L-BFGS-B", jac=True,
                      options={"ftol": 1e-15, "gtol": 1e-9, "maxiter": 1000})
    if not result.success or max(abs(result.jac)) > .0001:
        raise ValueError(result.message)
    print("train cases and positives", len(y), int(y.sum()), "prevalence", round(y.mean(), 8))
    print("coefficients", *np.round(result.x, 8))
    return {k: design(v.x)@result.x for k, v in data.items()}, y.mean()


def donors(a, t, lag):
    # j indexes the second A minute. The edge can coincide with t - lag.
    j = np.searchsorted(a.time+MIN, t-lag*1000, side="right")-1
    right = np.searchsorted(a.time+MIN, t, side="right")-1
    if j < 1 or t-a.time[j]-MIN >= lag*1000+MIN or right-j != lag//60:
        return None
    if not (a.ok[j-1] and a.ok[j] and a.good[j:right+1].all()):
        return None
    return j


def issue(a, b, scores, prevalence, details):
    logit = scores[b.key]
    predicted = expit(scores[a.key])
    rows = []
    for i in np.flatnonzero(b.ok):
        t = b.time[i]
        j = donors(a, t, 660)
        if j is None:
            continue

        def update(k):
            if k is None:
                return np.nan
            return .25*(a.y[k-1]+a.y[k]-predicted[k-1]-predicted[k])

        y = b.y[i]
        change = update(j)
        expected = .5*(predicted[j-1:j+1].mean()-prevalence)
        lead = (t-a.time[j]-MIN)/1000
        cue = int(a.y[j-1]+a.y[j] > 0)
        base = logit[i]
        history = (b.history[i]+prevalence)/11
        first = b.first[i] and a.first[j]
        quiet = b.x[i, 10] == 0
        checks = [update(donors(a, t, lag)) for lag in (60, 600, 720)]
        adjustments = [0, change, -change, expected, expected+change, *checks]
        forecast = np.r_[history, expit(base+np.array(adjustments))]
        rows.append((i, y, cue, first, quiet, lead, base, change, *forecast))
        if details:
            print("case", b.key, b.row[i], a.key, a.row[j-1], a.row[j], lead,
                  int(y), cue, int(first), int(quiet), *(f"{v:.10f}" for v in forecast))
    print(b.key, "no donor", b.ok.sum()-len(rows), "scored", len(rows))
    return np.array(rows, dtype=float).reshape(-1, 17)


def weights(groups):
    n = sum(any(k in groups and len(groups[k]) for k in pair) for pair in PAIRS)
    result = {}
    for pair in PAIRS:
        active = [k for k in pair if k in groups and len(groups[k])]
        for k in active:
            result[k] = 1/(n*len(active))
    return result


def compare(label, groups, cols=(8, 9, 10, 11, 12, 13)):
    w = weights(groups)
    if not w:
        print(label, "no cases")
        return
    loss = sum(w[k]*((groups[k][:, cols]-groups[k][:, [1]])**2).mean(0) for k in w)
    print(label, "n", sum(len(g) for g in groups.values()), "directions", len(w),
          "Brier", *(f"{v:.8f}" for v in loss), "gain", f"{loss[1]-loss[2]:+.8f}")


def rotate(groups):
    rng = random.Random(160)
    w = weights(groups)
    draws = np.zeros(1999)
    observed = 0.
    movable = 0
    runs = 0
    for k in w:
        g = groups[k]
        factor = w[k]/len(g)
        observed += factor*np.sum((g[:, 9]-g[:, 1])**2-(g[:, 10]-g[:, 1])**2)
        for chunk in np.split(g, np.flatnonzero(np.diff(g[:, 0]) != 1)+1):
            runs += 1
            n = len(chunk)
            movable += n if n > 1 else 0
            idx = np.arange(n)
            base = np.sum((chunk[:, 9]-chunk[:, 1])**2)
            # Reuse the same gain whenever the circular offset repeats.
            gains = np.array([base-np.sum((expit(chunk[:, 6]+chunk[(idx-r) % n, 7])
                                           - chunk[:, 1])**2) for r in range(n)])
            draws += factor*gains[[rng.randrange(n) for _ in draws]]
    print("runs movable", runs, movable, "observed", f"{observed:+.8f}",
          "rotation gain", *np.round(np.quantile(draws, [.025, .5, .975]), 8),
          "tail", (1+sum(draws >= observed-1e-12))/2000)


def challenge(groups, data, logits):
    print("diagnostic order C F run-mean deviation recent-C recent-F")
    all_losses = {}
    deep = {}
    for k, g in groups.items():
        if not len(g):
            continue
        b = data[k]
        i = g[:, 0].astype(int)
        level = np.zeros(len(g))
        for run in np.split(np.arange(len(g)), np.flatnonzero(np.diff(i) != 1)+1):
            level[run] = g[run, 7].mean()
        history = []
        submerged = []
        errors = np.zeros(len(b.y))
        errors[b.ok] = b.y[b.ok]-expit(logits[k][b.ok])
        for t in i:
            j = t
            while j > max(t-10, 0) and b.ok[j-1]:
                j -= 1
            history.append(errors[j:t].mean() if j < t else 0)
            submerged.append(min(b.depth[t-3:t+1]) >= 100)
        recent = np.clip(g[:, 9]+history, .001, .999)
        pred = np.c_[g[:, 9:11], expit(g[:, 6]+level), expit(g[:, 6]+g[:, 7]-level),
                     recent, expit(np.log(recent/(1-recent))+g[:, 7])]
        all_losses[k] = ((pred-g[:, [1]])**2).mean(0)
        deep[k] = g[submerged]
        print(k, *np.round(all_losses[k], 8))
    w = weights(groups)
    print("diagnostic average", *np.round(sum(w[k]*all_losses[k] for k in w), 8))
    for value in (0, 1):
        contribution = sum(w[k]*np.mean((g[:, 2] == value) *
                           ((g[:, 9]-g[:, 1])**2-(g[:, 10]-g[:, 1])**2))
                           for k, g in groups.items() if k in w)
        print("cue", value, "contribution", f"{contribution:+.8f}")
    compare("four depths >=100 m", deep)


def report(groups):
    print("order history C F opposite expected expected+cue")
    for k, g in groups.items():
        compare(k, {k: g})
        print(k, "cue / B / hits C F / F wins / leads", int(g[:, 2].sum()), int(g[:, 1].sum()),
              *(int(((g[:, j] >= .5) & (g[:, 1] == 1)).sum()) for j in (9, 10)),
              int((abs(g[:, 10]-g[:, 1]) < abs(g[:, 9]-g[:, 1])).sum()),
              (float(g[:, 5].min()), float(g[:, 5].max())) if len(g) else "-")
    for pair in PAIRS:
        members = {k: groups[k] for k in pair}
        all_rows = np.vstack(list(members.values()))
        print("pair", pair[0], "cue and B positives",
              int(all_rows[:, 2].sum()), int(all_rows[:, 1].sum()))
        compare(pair[0]+" pair", members)
        compare("omit "+pair[0], {k: g for k, g in groups.items() if k not in pair})
    compare("primary", groups)
    for label, col in [("first stretch", 3), ("quiet", 4)]:
        compare(label, {k: g[g[:, col] == 1] for k, g in groups.items()})
    for label, col in [("recent", 14), ("one earlier in delay", 15), ("one later in delay", 16)]:
        compare("history C F "+label, {k: g[np.isfinite(g[:, col])] for k, g in groups.items()},
                (8, 9, 10, col))
    for value in (0, 1):
        keep = {k: g[g[:, 2] == value] for k, g in groups.items()}
        w = weights(keep)
        if not w:
            print("cue", value, "absent")
            continue
        print("cue", value, "n", sum(map(len, keep.values())), "observed C F",
              *np.round(sum(w[k]*keep[k][:, [1, 9, 10]].mean(0) for k in w), 7))
    rotate(groups)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--transfer", action="store_true")
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    data = read(args.archive, args.transfer)
    logits, mean = fit(data)
    if args.transfer:
        groups = {b: issue(data[a], data[b], logits, mean, args.details)
                  for x, y in PAIRS for a, b in [(y, x), (x, y)]}
        report(groups)
        challenge(groups, data, logits)
