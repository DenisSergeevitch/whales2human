"""T01. Use A's buzz flag only if clock uncertainty preserves its value."""

import argparse
from itertools import product
from pathlib import Path
import runpy

import numpy as np
import pandas as pd

history = runpy.run_path(str(Path(__file__).resolve().parents[1] / "buzz-history/score.py"))
placement, parent = history["placement"], history["parent"]
logistic = parent["logistic"]
BETA, CAP = np.log(1.5), np.log(3.)
SHIFTS = (-15, 0, 15)
DRAWS = 1999


def loss(y, p):
    return -np.log(np.where(y, p, 1-p))


def view(tags, names, train, shift):
    """Shift the donor in each direction. Later combine opposite signs."""
    cases, (first, pre) = placement["sample"](tags, names, shift)
    fit = parent["fit"]
    z = np.column_stack([fit(train, cases, n, 2) for n in (8, 17)])
    q = logistic(fit(train, cases, 17, 1))
    flags = np.array([v[0][5:7] for v in cases.values()], dtype=int)
    x, y, ar = np.array([v[1:] for v in cases.values()]).T
    running = np.empty_like(z)
    for indices in placement["blocks"](first[:, None]):
        outcomes = y[indices]
        running[indices] = history["running"](z[indices], outcomes)
        # Truncate after each decision and change its outcome. The selection
        # step separately checks features with later marks hidden.
        for i, k in enumerate(indices):
            flipped = np.r_[outcomes[:i], 1-outcomes[i]]
            prob = history["running"](z[indices[:i+1]], flipped)[-1]
            np.testing.assert_array_equal(prob, running[k])
    d = pd.DataFrame(list(cases), columns=["B", "br", "A"])
    d["ar"], d["X"], d["Y"], d["q"] = ar, x, y, q
    d["H"], d["p"] = running.T
    d["first"], d["pre"] = first, pre
    d["last"], d["quiet"] = flags[:, 0], flags.sum(axis=1) == 0
    d["lag"] = [v[0][-1] for v in cases.values()]
    return d.set_index(["B", "br", "A"], verify_integrity=True)


def forecasts(tags, names, train, group):
    views = {s: view(tags, names, train, s) for s in SHIFTS}
    common = views[0].index.intersection(views[-15].index).intersection(views[15].index)
    aligned = {s: d.loc[common].reset_index() for s, d in views.items()}
    for s, d in views.items():
        print(group, "donor shift", s, "outside common by X",
              d.loc[~d.index.isin(common), "X"].value_counts().to_dict())
    # −15 s admits the latest candidate. In the opposite extreme its
    # clearance is 30 s smaller. All candidate flags must be observable.
    clearance = aligned[-15].lag - 30
    assert (clearance >= 0).all()
    same_row = aligned[-15].ar == aligned[15].ar
    agree = aligned[-15].X == aligned[15].X
    assert ((aligned[0].ar == aligned[-15].ar) | (aligned[0].ar == aligned[15].ar)).all()
    assert (~agree | (aligned[0].X == aligned[-15].X)).all()
    print(group, "worst lead min/max", clearance.min(), clearance.max(),
          "same row / changed row same flag / changed flag",
          same_row.sum(), (~same_row & agree).sum(), (~agree).sum())
    # Post hoc negative control only. Finish B's minute before even the
    # older candidate could start, allowing a full 15 s advance.
    earlier = []
    times = {b: dict(zip(tags[b].row, tags[b].t)) for b in names}
    for r in aligned[15].itertuples():
        b = tags[r.B]
        j = b.before(times[r.A][r.ar] - 150, 0)
        assert j >= 0 and b.base[j] and np.isfinite(b.mark[j])
        earlier.append(int(b.mark[j]))
    frames = {}
    for s in SHIFTS:
        # Positive s delays the second device, whichever role it plays.
        f = aligned[s].where(aligned[s].A == names[1], aligned[-s], axis=0).copy()
        assert f.Y.equals(aligned[0].Y)
        f["pair"], f["shift"], f["agree"] = group, s, agree
        f["same_row"], f["earlier"] = same_row, earlier
        f["z"] = np.log(f.p) - np.log1p(-f.p)
        f["u"] = (f.X-f.q) * agree
        f["ungated"] = logistic(f.z + BETA*(f.X-f.q))
        f["updated"] = f.ungated.where(agree, f.p)
        for label in ("H", "p", "updated", "ungated"):
            f["miss_" + ("C" if label == "p" else label)] = (f[label] >= .5) != f.Y
        f["gain"] = loss(f.Y, f.p) - loss(f.Y, f.updated)
        frames[s] = f
    return frames


def rotation(d, tags, rng):
    """Keep contiguous runs on B's original grid. Rotate the whole adjustment."""
    starts = {int(r): t for b in d.B.unique() for r, t in zip(tags[b].row, tags[b].t)}
    new = (d.B != d.B.shift()) | (d.br.map(starts).diff() != 600)
    draws = np.zeros(DRAWS)
    for _, run in d.groupby(new.cumsum()):
        u = run.u.to_numpy()
        shifts = np.stack([np.roll(u, k) for k in range(len(u))])
        z = run.z.to_numpy() + BETA*shifts
        risks = np.logaddexp(0., z*(1-2*run.Y.to_numpy())).sum(axis=1)
        gains = loss(run.Y, run.p).sum() - risks
        np.testing.assert_allclose(gains[0], run.gain.sum(), atol=1e-11)
        draws += rng.choice(gains, size=DRAWS)
    print("common stretches", new.sum())
    return draws / len(d)


def ceiling(arrays):
    """Tangent bound for one joint clock setting, using fixed baseline logits."""
    z, u, y, w = np.concatenate(arrays).T
    w = w / len(arrays)
    lo, hi = 0., CAP
    for _ in range(40):
        b = (lo+hi)/2
        slope = w @ (u * (y - logistic(z + b*u)))
        if slope > 0:
            lo = b
        else:
            hi = b
    sign = 1-2*y
    gain = w @ (np.logaddexp(0., z*sign) - np.logaddexp(0., (z+b*u)*sign))
    return gain + max(-b*slope, (CAP-b)*slope)


def bounds(results):
    arrays = {g: {s: np.column_stack([d.z, d.u, d.Y, np.full(len(d), 1/len(d))])
                  for s, d in views.items()} for g, views in results.items()}
    for omit in [None, *results]:
        groups = [g for g in results if g != omit]
        values = {ss: ceiling([arrays[g][s] for g, s in zip(groups, ss)])
                  for ss in product(SHIFTS, repeat=len(groups))}
        worst = min(values, key=values.get)
        print("omit", omit, "nominal upper / all-settings upper / witness",
              values[(0,)*len(groups)], values[worst], worst)


def report(results, tags):
    rng = np.random.default_rng(241259)
    losses, quiet, null, clocks, support = [], [], [], [], []
    for group, views in results.items():
        d = views[0]
        counts = d.loc[d.agree, "X"].value_counts()
        support.append(len(d) >= 100 and min(counts.get(x, 0) for x in (0, 1)) >= 20)
        losses.append([loss(d.Y, d[m]).mean() for m in ("H", "p", "updated", "ungated")])
        clocks.append([views[s].gain.mean() for s in SHIFTS])
        quiet.append(d.loc[d.quiet, "gain"].mean())
        null.append(rotation(d, tags, rng))
        print(group, "starts / n / agreed 1,0 / quiet n", d.Y.sum(), len(d),
              counts.get(1, 0), counts.get(0, 0), d.quiet.sum())
        print("H, C, gated, ungated", *losses[-1], "savings by clock", *clocks[-1])
    all_rows = pd.concat([views[0] for views in results.values()], ignore_index=True)
    for cols in (["agree", "X"], ["B"], ["same_row", "agree"], ["pair", "agree", "X"]):
        print(all_rows.groupby(cols).agg(n=("Y", "size"), earlier=("earlier", "sum"), pre=("pre", "sum"),
              last=("last", "sum"), starts=("Y", "sum"), C_miss=("miss_C", "sum"),
              new_miss=("miss_updated", "sum"), gain=("gain", "mean")).to_string())
    d = all_rows
    print("pooled", len(d), "starts", d.Y.sum(), "agreed", d.agree.sum(),
          "misses H/C/gated/ungated", *d[["miss_H", "miss_C", "miss_updated", "miss_ungated"]].sum(),
          "fixed/introduced", (d.miss_C & ~d.miss_updated).sum(), (~d.miss_C & d.miss_updated).sum())
    print("quiet starts / n", d.loc[d.quiet, "Y"].sum(), d.quiet.sum(), "savings", np.array(quiet))
    print(d.loc[[d.gain.idxmin(), d.gain.idxmax()]].to_string(index=False))
    h, base, gated, ungated = np.mean(losses, axis=0)
    gains = np.array(clocks)[:, 1]
    obs = gains.mean()
    omit = (gains.sum()-gains)/3
    boot = np.mean(list(product(gains, repeat=4)), axis=1)
    offsets = np.mean(list(product(*clocks)), axis=1)
    draws = np.mean(null, axis=0)
    tail = (1 + np.count_nonzero(draws >= obs-1e-12))/(1+DRAWS)
    print("H C gated ungated", h, base, gated, ungated, "saving", obs)
    print("omissions", omit, "central resamples", np.quantile(boot, [.025, .975]))
    print("clock range", offsets.min(), offsets.max(), "positive / >=.001",
          (offsets > 0).sum(), (offsets >= .001).sum())
    unconditional = [[(loss(f.Y, f.p)-loss(f.Y, f.ungated)).mean()
                      for f in views.values()] for views in results.values()]
    all_gains = np.mean(list(product(*unconditional)), axis=1)
    print("ungated range / positive / gated wins", all_gains.min(), all_gains.max(),
          (all_gains > 0).sum(), (offsets > all_gains).sum())
    print("rotation mean/tail", draws.mean(), tail, "quiet gain", np.mean(quiet))
    if not all(support):
        print("Inconclusive on coverage")
    elif obs < .001:
        print("Retire at the planned minimum")
    elif (gated < min(h, ungated) and (gains > 0).sum() >= 3 and gains[0] > 0
          and omit.min() > 0 and np.mean(quiet) > 0 and offsets.min() > 0 and tail <= .05):
        print("Candidate on reused encounters")
    else:
        print("Inconclusive on controls")
    bounds(results)


def main(folder, rows):
    tags = parent["source"]["read"](folder, False)
    train = {k: v for names in parent["EARLY"].values()
             for k, v in parent["trials"](tags, names, 300).items()}
    print("training comparisons / B minutes", len(train), len({k[:2] for k in train}))
    results = {g: forecasts(tags, names, train, g) for g, names in parent["LATE"].items()}
    if rows:
        pd.concat([d for views in results.values() for d in views.values()]).to_csv(
            rows, index=False, float_format="%.15g", lineterminator="\n")
    report(results, tags)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--rows", type=Path)
    args = parser.parse_args()
    np.set_printoptions(precision=10)
    pd.set_option("display.precision", 9)
    main(args.folder, args.rows)
