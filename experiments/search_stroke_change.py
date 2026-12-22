"""T01 #1104. Does variability in A's regular clicking predict B's stroke change?"""
import argparse
import hashlib
import math
from bisect import bisect_right
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
import pyreadr

SHA = "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"
GROUPS = {"sw05_199": "abc", "sw17_182": "ab", "sw17_186": "ab"}
MIN = 60_000  # milliseconds
OWN = 11


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected the S148M Manuscript_mtab_etab.Rd release")
    m = pyreadr.read_r(str(path), use_objects=["mtab"])["mtab"]
    m["row"] = np.arange(1, len(m) + 1)
    m["ms"] = m.Start_UTC.dt.round("ms").to_numpy(dtype="datetime64[ms]").astype("int64")
    fields = ["depth_first", "pitch_mean", "fl_rate", "nBUZZ", "BUZZ_prop", "RC_prop"]
    m["complete"] = (m.Session == "Baseline") & np.isfinite(m[fields]).all(axis=1)
    tags = {}
    for prefix, letters in GROUPS.items():
        for letter in letters:
            tag = prefix + letter
            g = m.loc[m.Tag_ID == tag].sort_values("ms")
            assert len(g) and (np.diff(g.ms) == MIN).all()
            assert np.ptp(g.ms.to_numpy() - np.rint(g.sfromtot.to_numpy() * 1000)) == 0
            rc = g[["RC_prop", "BUZZ_prop"]].dropna()
            assert rc.min().min() >= 0 and rc.sum(axis=1).max() <= 60.000001
            tags[tag] = list(g[["row", "ms", "Session", "complete"] + fields].itertuples())
            base = g[g.Session == "Baseline"]
            print("view", tag, len(g), "baseline", len(base), base.Start_UTC.min(),
                  base.Start_UTC.max(), "runs", 1 + (np.diff(base.ms) != MIN).sum())
    return tags


def decide(t, depth, session, prior, donor, starts, shift):
    """Only the first depth and coverage label of B's target minute are visible."""
    if session != "Baseline" or not math.isfinite(depth):
        return "B_coverage"
    if depth < 100:
        return "B_shallow"
    if len(prior) < 6 or not all(b.complete for b in prior[-6:]):
        return "B_history"
    i = bisect_right(starts, t - shift - MIN - 30_000) - 1
    if i < 3 or t - shift - starts[i] >= MIN + 90_000:
        return "A_clock"
    if not all(a.complete for a in donor[i-3:i+1]):
        return "A_history"
    a, p, q, r = donor[i-3:i+1][::-1]
    if a.depth_first < 100:
        return "A_shallow"
    b, c, d = prior[-3:][::-1]
    own = [depth, depth-b.depth_first, depth-d.depth_first, b.pitch_mean,
           b.fl_rate, c.fl_rate, d.fl_rate, abs(b.fl_rate-c.fl_rate),
           b.RC_prop, b.BUZZ_prop, b.nBUZZ]
    context = [a.depth_first, a.depth_first-p.depth_first, abs(a.depth_first-depth),
               a.pitch_mean, a.fl_rate, abs(a.fl_rate-p.fl_rate), a.BUZZ_prop,
               p.BUZZ_prop, abs(a.BUZZ_prop-p.BUZZ_prop), a.nBUZZ, p.nBUZZ,
               (a.RC_prop+p.RC_prop)/2, (q.RC_prop+r.RC_prop)/2]
    before = [v for v in prior[-6:] if v.ms + MIN <= p.ms + shift]
    lag = (t - a.ms - shift - MIN) / 1000
    assert 30 <= lag < 90 and len(before) >= 2 and len(own) == OWN
    return dict(Arow=a.row, lag=lag, x=own+context, D=abs(a.RC_prop-p.RC_prop),
                pre=abs(before[-1].fl_rate-before[-2].fl_rate), steady=b.fl_rate == c.fl_rate,
                no_buzz=all(v.nBUZZ == v.BUZZ_prop == 0 for v in (a, p)))


def build(tags, group, shift_s=0):
    letters = GROUPS[group]
    counts, rows = Counter(), []
    for src, dest in zip(letters, letters[1:]+letters[:1]):
        aa, bb = tags[group+src], tags[group+dest]
        starts = [a.ms for a in aa]
        shift = shift_s * 1000
        for j, b in enumerate(bb):
            args = b.ms, b.depth_first, b.Session, bb[max(0, j-6):j]
            decision = decide(*args, aa, starts, shift)
            # Remove all A bins not finished by t, even from the clock lookup.
            end = bisect_right(starts, b.ms-shift-MIN)
            assert decision == decide(*args, aa[:end], starts[:end], shift)
            if isinstance(decision, str):
                counts[decision] += 1
                continue
            if not math.isfinite(b.fl_rate):
                counts["missing_high" if decision["D"] >= 5 else "missing_low"] += 1
                continue
            y = abs(b.fl_rate-bb[j-1].fl_rate)
            rows.append(dict(decision, group=group, B=group+dest, Brow=b.row,
                             t=b.ms, hour=b.ms//(60*MIN), y=y))
    n = sum(len(tags[group+k]) for k in letters)
    assert len(rows) + sum(counts.values()) == n
    print("gate", group, shift_s, n, dict(counts), "scored", len(rows))
    return pd.DataFrame(rows)


def ridge(x, y):
    mu, sd = x.mean(0), x.std(0)
    sd[sd == 0] = 1
    z = (x-mu)/sd
    beta = np.linalg.solve(z.T @ z + 20*np.eye(len(mu)), z.T @ (y-y.mean(0)))
    return lambda v: y.mean(0) + (v-mu)/sd @ beta


def train(g):
    x = np.stack(g.x)
    own = ridge(x[:, :OWN], g.y.to_numpy())
    joint = ridge(x, g[["y", "D"]].to_numpy())

    def predict(rows):
        x = np.stack(rows.x)
        h = own(x[:, :OWN]).clip(min=0)
        c, expected = joint(x).T
        c = c.clip(min=0)
        u = (rows.D - expected.clip(0, 60))/60
        step = c*u/4
        gain = (rows.y-c)**2 - (rows.y-c-step)**2
        return rows.assign(H=h, C=c, u=u, cue=c+step, reverse=c-step, gain=gain)
    return predict


def weights(g):
    return 1/(g.group.nunique() * g.groupby("group").B.transform("nunique").to_numpy()
              * g.groupby("B").t.transform("size").to_numpy())


def report(label, g):
    if g.empty:
        print(label, "empty")
        return
    w = weights(g)
    mse = w @ (g[["H", "C", "cue", "reverse"]].to_numpy()-g.y.to_numpy()[:, None])**2
    step = g.cue-g.C
    xy, xx = w @ ((g.y-g.C)*step), w @ (step**2)
    optimum = max(xy, 0)/xx if xx else 0
    print(label, len(g), "D>=5", sum(g.D >= 5), "MSE H C cue reverse",
          *(f"{v:.8f}" for v in mse), "gain%", round(100*(1-mse[2]/mse[1]), 5),
          "best_mult", round(optimum, 5), "ceiling%", round(100*optimum*xy/mse[1], 5),
          "better/worse/tied", *(sum(np.sign(g.gain) == s) for s in (1, -1, 0)))


def timing(g):
    # Rows are already ordered by direction and time within direction.
    rng = np.random.default_rng(521)
    cuts = (g.B != g.B.shift()) | (g.t.diff() != MIN)
    blocks = np.split(g.u.to_numpy(), np.flatnonzero(cuts)[1:])
    w, c, y = weights(g), g.C.to_numpy(), g.y.to_numpy()
    observed = w @ (g.cue-g.y)**2
    null = []
    for _ in range(1999):
        u = np.concatenate([np.roll(b, rng.integers(len(b))) for b in blocks])
        null.append(w @ (c*(1+u/4)-y)**2)
    lower = sum(v <= observed for v in null)
    print("runs", len(blocks), "singletons", sum(len(b) == 1 for b in blocks),
          "null MSE", np.quantile(null, [.025, .5, .975]), "as good", lower,
          "tail", (1+lower)/2000)


def run_check(g):
    """Post hoc, per recipient. Compare the actual alignment to all cyclic phases."""
    runs = []
    for _, v in g.groupby((g.t.diff() != MIN).cumsum()):
        c, u, y = v[["C", "u", "y"]].to_numpy().T
        total = np.mean([np.sum((c*(1+np.roll(u, k)/4)-y)**2) for k in range(len(v))])
        # At each position every u occurs once across all cyclic placements.
        direct = np.sum((c-y)**2 + (c-y)*c*u.mean()/2 + c**2*np.mean(u**2)/16)
        np.testing.assert_allclose(total, direct, atol=1e-11, rtol=1e-12)
        advantage = total - np.sum((v.cue-v.y)**2)
        runs.append((v.Brow.iloc[0], v.Brow.iloc[-1], len(v), v.gain.sum(), advantage))
    first, last, n, gain, adv = np.array(runs).T
    left = (gain.sum()-gain)/(len(g)-n)
    timed = (adv.sum()-adv)/(len(g)-n)
    j = left.argmin()
    print("run check", g.B.iloc[0], "favorable/all", sum(adv > 1e-12), len(n),
          "gain range", left.min(), left.max(), "most influential B", int(first[j]), int(last[j]),
          "rotation MSE", np.mean((g.cue-g.y)**2)+adv.sum()/len(g),
          "timing advantage", adv.sum()/len(g), "range", timed.min(), timed.max())


def audit(g, cases):
    drops = [g[g.hour != h] for h in g.hour.unique()]
    gains = [weights(v) @ v.gain for v in drops if v.B.nunique() == g.B.nunique()]
    print("drop hour", len(gains), "of", len(drops), "C minus cue", min(gains), max(gains))
    for high, v in g.groupby(g.D >= 5):
        print("raw D>=5", high, len(v), "pre/future", v.pre.mean(), v.y.mean())
    report("no buzz", g[g.no_buzz])
    report("steady", g[g.steady])
    for name, v in g.groupby("B"):
        report(name, v)
        run_check(v)
        print("lag", v.lag.unique())
        for r in (v if cases else v.nsmallest(1, "gain")).itertuples():
            print("case", name, r.Brow, r.Arow, r.lag, r.D, *(f"{x:.9f}" for x in
                  (r.pre, r.y, r.H, r.C, r.u, r.cue, (r.C-r.y)**2, (r.cue-r.y)**2, r.gain)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive", type=Path)
    p.add_argument("--cases", action="store_true")
    p.add_argument("--fit-only", action="store_true")
    args = p.parse_args()
    tags = read(args.archive)
    fit, *test = GROUPS
    data = build(tags, fit)
    if len(data) < 100:
        raise ValueError("Insufficient training sample")
    predict = train(data)
    report("training", predict(data))
    if args.fit_only:
        return
    results = []
    for group in test:
        g = predict(build(tags, group))
        results.append(g)
        support = (len(g) >= 50 and g.B.nunique() == 2 and g.B.value_counts().min() >= 15
                   and 10 <= sum(g.D >= 5) <= len(g)-10)
        print("support", group, support)
        report(group, g)
        audit(g, args.cases)
        for shift in (-20, 20):
            v = predict(build(tags, group, shift))
            report(f"clock {shift}", v)
            shared = g.merge(v, on="Brow")
            print("lost/new/changed A", len(g)-len(shared), len(v)-len(shared),
                  sum(shared.Arow_x != shared.Arow_y))
    both = pd.concat(results, ignore_index=True)
    report("equal dates", both)
    timing(both)


if __name__ == "__main__":
    main()
