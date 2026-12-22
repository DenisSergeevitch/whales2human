# /// script
# requires-python = ">=3.13,<3.14"
# dependencies = ["numpy==2.5.5", "pandas==3.1.2", "rdata==1.1.0", "xarray==2026.12.0"]
# ///
"""Rebuild the detailed T-442 ledger from A's clock and integrate a separate bound."""

import hashlib
import sys
import warnings
from bisect import bisect_left
from io import StringIO
from itertools import permutations
from pathlib import Path

import numpy as np
import pandas as pd
import rdata


def source(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(path.name)
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", 'Missing constructor for R class "POSIX')
        return rdata.read_rda(path)


def series(table, name):
    part = table[table.ind.str.endswith("_" + name)].sort_values("datetime")
    assert (part.datetime.diff().dropna() == 60).all()
    return part.reset_index(names="row")


def inputs(h, end, caller):
    if end < 5 or end >= len(h):
        return
    past = h.iloc[end - 5 : end]
    if not past.use.all() or past[["mark", "stroke"]].isna().any().any():
        return
    z = h.depth_first.iloc[end - 5 : end + 1].to_numpy(float)
    if not np.isfinite(z).all():
        return
    travel = np.diff(z)
    flags = past.mark.to_list()
    if caller:
        flags.pop()
    return [
        *flags,
        past.stroke.mean(),
        past.stroke.iat[-1],
        sum(abs(travel)),
        sum(travel),
        abs(travel[4]),
        travel[3],
        travel[4],
        np.log(max(z[-1], 1)),
        z[-1],
    ]


def maximum_gap(a, b, lag):
    """Largest interpolated gap, with B's decision at time zero (seconds)."""
    edges = np.array([-lag - 60, -lag])
    clock = np.array([-180, -120, -60, 0])
    inside = clock[(clock > edges[0]) & (clock < edges[1])]
    knots = np.r_[edges, inside]
    return np.max(np.abs(np.interp(knots, edges, a) - np.interp(knots, clock, b)))


def recount(table, pairs):
    for pair, names in pairs.items():
        for a, b in permutations(names):
            first, second = series(table, a), series(table, b)
            clock = second.datetime.to_numpy()
            for j in range(4, len(first) - 1):
                t = first.datetime.iat[j]
                i = bisect_left(clock, t + 90)
                if i < 5 or i >= len(clock) or clock[i] >= t + 150:
                    continue
                if first.depth_first.iat[j] < 100 or second.depth_first.iat[i] < 100:
                    continue
                if (
                    not second.use.iat[i]
                    or second.mark.iat[i - 1] != 0
                    or pd.isna(second.mark.iat[i])
                ):
                    continue
                left, right = inputs(first, j + 1, True), inputs(second, i, False)
                if left is None or right is None:
                    continue
                lag = round(clock[i] - t - 60, 1)
                fraction = (lag - 30) / 60
                depth = (
                    fraction * second.depth_first.iat[i - 2]
                    + (1 - fraction) * second.depth_first.iat[i - 1]
                )
                gap = abs(depth - first.depth_first.iloc[j : j + 2].mean())
                largest = maximum_gap(
                    first.depth_first.iloc[j : j + 2].to_numpy(float),
                    second.depth_first.iloc[i - 3 : i + 1].to_numpy(float),
                    lag,
                )
                strict = sum(second.mark.iloc[i - 3 : i]) == 0
                yield (
                    pair,
                    a,
                    first.row.iat[j],
                    b,
                    second.row.iat[i],
                    lag,
                    gap,
                    largest,
                    first.mark.iat[j],
                    second.mark.iat[i],
                    strict,
                    right,
                    right + left + [gap, lag, 1 / (1 + gap / 100)],
                )


def refit(train, test, feature, target):
    design = np.array(train[feature].tolist())
    mu, sigma = design.mean(axis=0), design.std(axis=0)
    sigma[sigma == 0] = 1
    x = np.column_stack([np.ones(len(train)), (design - mu) / sigma])
    beta = np.zeros(x.shape[1])
    penalty = np.diag([0] + [10] * (len(beta) - 1))
    for _ in range(60):
        prob = 1 / (1 + np.exp(-(x @ beta)))
        hessian = x.T @ ((prob * (1 - prob))[:, None] * x) + penalty
        step = np.linalg.solve(hessian, x.T @ (train[target].to_numpy() - prob) - penalty @ beta)
        beta += step
        if max(abs(step)) < 1e-11:
            break
    else:
        raise ArithmeticError("No convergence")
    eta = beta[0] + (np.stack(test[feature]) - mu) / sigma @ beta[1:]
    return 1 / (1 + np.exp(-eta))


def bound(panel):
    # At weight level t the included gaps must form a prefix.
    # Integrate the highest line 2*(U - t*V), including the empty prefix.
    r = panel.p * (1 - panel.p) * (panel.x - panel.q)
    mass = 1 / (panel.groupby("pair").y.transform("size") * panel.pair.nunique())
    terms = pd.DataFrame({"u": r * (panel.y - panel.p) * mass, "v": r * r * mass})
    prefixes = terms.groupby(panel.gap).sum().cumsum()
    u, v = np.vstack([[0.0, 0.0], prefixes]).T
    total = 0
    for i in range(len(u)):
        lo = max(0, np.max((u[i + 1 :] - u[i]) / (v[i + 1 :] - v[i]), initial=0))
        hi = min(1, np.min((u[i] - u[:i]) / (v[i] - v[:i]), initial=1))
        if hi > lo:
            total += (hi - lo) * (2 * u[i] - (hi + lo) * v[i])
    return total


def subset(name, rows):
    losses = rows[["history", "p", "cue"]].sub(rows.y, axis=0).pow(2)
    avg = losses.groupby(rows.pair).mean().mean()
    print(
        name,
        len(rows),
        "rows",
        int(rows.y.sum()),
        "starts",
        " ".join(f"{k}={v:.8f}" for k, v in avg.items()),
        f"saved={avg.p - avg.cue:+.8f}",
    )


def coverage(primary, earlier, main, early):
    initial = set()
    for _, tag in main.groupby("ind", observed=True):
        use = tag.sort_values("datetime").use
        starts = use & ~use.shift(fill_value=False)
        initial.update(use.index[use & (starts.cumsum() == 1)])
    subset("First baseline runs", primary[primary.ar.isin(initial) & primary.br.isin(initial)])

    prior = early.sort_values("datetime").groupby("Tag_ID").BUZZ_prop.shift()
    values = prior.loc[earlier.br].to_numpy(float)
    clean = earlier[values == 0]
    print("Previous B minute", "with buzz time", sum(values > 0), "unknown", sum(np.isnan(values)))
    subset("No recorded buzz time", clean)


def review(f, primary, splits):
    """Post hoc comparisons on the exact rows verified against the ledger."""
    assert (f.largest + 1e-6 >= f.gap).all()
    c = 100 / (100 + f.gap)
    for name, terms in {
        "start": [f.x],
        "depth": [c],
        "joint": [f.x, c, f.x * c],
    }.items():
        design = f.assign(extra=np.column_stack([np.stack(f.own), *terms]).tolist())
        for mask in splits:
            f.loc[mask, name] = refit(design[primary & ~mask], design[mask], "extra", "y")

    losses = f[["history", "p", "start", "depth", "joint"]].sub(f.y, axis=0).pow(2)
    gains = pd.DataFrame(
        {
            "context": losses.history - losses.p,
            "marked": f.x * f.saved,
            "zero": (1 - f.x) * f.saved,
            "add_x": losses.history - losses.start,
            "add_c": losses.history - losses.depth,
            "add_all": losses.history - losses.joint,
            "over_c": losses.depth - losses.joint,
        }
    )
    np.testing.assert_allclose(gains.marked + gains.zero, f.saved)
    for panel in (primary, ~primary):
        by_pair = gains[panel].groupby(f.pair).mean()
        omit = (by_pair.sum() - by_pair) / (len(by_pair) - 1)
        print(by_pair.to_string(float_format="%+.8f"))
        summary = pd.DataFrame(
            {"mean": by_pair.mean(), "omit_min": omit.min(), "omit_max": omit.max()}
        )
        print(summary.to_string(float_format="%+.8f"))
        close = f[panel & (f.gap <= 100)]
        for label, g in [
            ("throughout", close[close.largest <= 100]),
            ("crossed", close[close.largest > 100]),
        ]:
            print(label, len(g), "B starts / rows by x=1, x=0")
            for key, rows in [*g.groupby("pair"), ("all", g)]:
                print(
                    key,
                    *(f"{int(rows.y[rows.x == x].sum())}/{(rows.x == x).sum()}" for x in [1, 0]),
                )


def verify(folder, output):
    study = source(
        folder / "Supplementary_data.Rdata",
        "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8",
    )
    m = study["mtab"]
    main = m.assign(use=study["fitBool_baseline"], mark=m.BUZZ_pres, stroke=m.fluken)
    early = source(
        folder / "Manuscript_mtab_etab.Rd",
        "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb",
    )["mtab"]
    early = early.assign(
        ind=early.Tag_ID,
        datetime=early.Start_UTC,
        use=early.Session == "Baseline",
        mark=(early.nBUZZ > 0).astype(float).where(early.nBUZZ.notna()),
        stroke=early.fl_rate,
    )
    groups = {
        241: ("241a", "241b"),
        245: ("244a", "245a"),
        255: ("255b", "255c"),
        259: ("259a", "259b"),
    }
    transfer = {n: (f"{n}a", f"{n}b") for n in [199, 182, 186]}
    rows = [*recount(main, groups), *recount(early, transfer)]
    keys = "pair a ar b br".split()
    f = pd.DataFrame(rows, columns=keys + "lag gap largest x y strict own both".split())
    primary = f.pair.isin(groups)
    splits = [*(f.pair == group for group in groups), ~primary]
    for mask in splits:
        train, test = f[primary & ~mask], f[mask]
        for out, features, target in [
            ("p", "both", "y"),
            ("q", "both", "x"),
            ("history", "own", "y"),
        ]:
            f.loc[mask, out] = refit(train, test, features, target)
    change = f.p * (1 - f.p) * (f.x - f.q)
    f["cue"] = f.p + change * 50 / (100 + f.gap)
    f["constant"] = f.p + change / 4
    f["reverse"] = f.p - change * 50 / (100 + f.gap)
    f["saved"] = (f.cue - f.p) * (2 * f.y - f.cue - f.p)

    lines = Path(output).read_text().splitlines()
    header = next(line for line in lines if line.startswith("row pair "))
    rows = [line[4:] for line in lines if line.startswith("row ") and line != header]
    ledger = pd.read_csv(StringIO("\n".join([header[4:], *rows])), sep=" ")
    checked = f.merge(ledger, on=keys, validate="one_to_one", suffixes=("", "_reported"))
    assert len(checked) == len(f) == len(ledger)
    for col in ledger.columns.drop(keys):
        np.testing.assert_allclose(checked[col], checked[col + "_reported"], atol=1e-6, rtol=0)
    for selected in (primary, ~primary):
        panel = f[selected]
        saved = panel.groupby("pair").saved.mean().mean()
        print(
            f"Verified {len(panel)} rows, {int(panel.y.sum())} starts, "
            f"saving {saved:+.8f}, ceiling {bound(panel):.8f}"
        )
    coverage(f[primary], f[~primary], main, early)
    review(f, primary, splits)


if __name__ == "__main__":
    verify(Path(sys.argv[1]), sys.argv[2])
