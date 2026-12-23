"""Rebuild layer-stay forecasts from the caller forward with pyreadr and BFGS."""

import argparse
import hashlib
import io
from bisect import bisect_left, bisect_right
from pathlib import Path

import numpy as np
import pandas as pd
import pyreadr
import rdata
from scipy.optimize import minimize
from scipy.special import expit

PAIRS = {1: ("241a", "241b"), 3: ("244a", "245a"),
         8: ("255b", "255c"), 9: ("259a", "259b")}
EARLY = {199: ("199a", "199b", "199c"), 182: ("182a", "182b"), 186: ("186a", "186b")}
SHA = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
EARLY_SHA = "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"


def read(path, early=False, third=False):
    if hashlib.sha256(path.read_bytes()).hexdigest() != (EARLY_SHA if early else SHA):
        raise ValueError(f"Unexpected bytes in {path.name}")
    raw = pyreadr.read_r(str(path))
    m = raw["mtab"]
    if early:
        m = m.rename(columns={"Tag_ID": "ind", "Start_UTC": "datetime", "fl_rate": "fluken"})
        m["valid"] = m.Session == "Baseline"
        m["BUZZ_pres"] = np.sign(m.nBUZZ)
    else:
        m["valid"] = raw["fitBool_baseline"].iloc[:, 0].fillna(False).to_numpy(bool)
    # pyreadr loses the R row names. Verify the tag order before attaching them.
    named = rdata.read_rda(path)["mtab"]
    np.testing.assert_array_equal(m.ind.to_numpy(), named["Tag_ID" if early else "ind"].to_numpy())
    m["row"] = named.index.to_numpy(int)
    m["tick"] = m.datetime.dt.round("100ms").dt.as_unit("ns").astype("int64") // 100_000_000
    tags = {}
    for group, names in (EARLY if early else PAIRS).items():
        prefix = ("sw05_" if group == 199 else "sw17_") if early else "sw19_"
        if third and group == 8:
            names = (*names, "255d")
        for tag in names:
            h = m[m.ind == prefix + tag]
            if len(h) < 8 or not (np.diff(h.tick) == 600).all():
                raise ValueError(f"Check minute clock on {tag}")
            tags[tag] = list(h[["tick", "valid", "row", "depth_first", "fluken", "BUZZ_pres"]]
                             .itertuples(index=False))
    return tags


def history(w):
    if not all(r.valid and np.isfinite(r.depth_first) for r in w):
        return None
    if not all(np.isfinite(r.fluken) and r.BUZZ_pres in (0, 1) for r in w[:-1]):
        return None
    depth = w[-1].depth_first
    step = depth - w[-2].depth_first
    return [depth, step, abs(step), depth - w[0].depth_first,
            w[-2].fluken, sum(r.fluken for r in w[:-1]) / 5]


def cases(tags, groups=PAIRS):
    for group, names in groups.items():
        for a, b in zip(names, names[1:] + names[:1]):
            sender, recipient = tags[a], tags[b]
            times = [r.tick for r in recipient]
            for j in range(4, len(sender) - 1):
                cue, end = sender[j:j+2]
                i = bisect_left(times, end.tick + 600)
                if i < 5 or i + 2 >= len(times) or times[i] >= end.tick + 1200:
                    continue
                left, right = sender[j-4:j+2], recipient[i-5:i+1]
                xa, xb = history(left), history(right)
                if xa is None or xb is None:
                    continue
                center = (cue.depth_first + end.depth_first) / 2
                gap = center - xb[0]
                if min(center, xb[0]) < 100 or abs(gap) > 75:
                    continue
                future = recipient[i+1:i+3]
                if not all(r.valid and np.isfinite(r.depth_first) for r in future):
                    continue
                k = bisect_right(times, cue.tick)
                prior = all(abs(r.depth_first - center) <= 75 for r in recipient[k-2:k])
                d1, d2 = (r.depth_first - center for r in future)
                stay = max(abs(d1), abs(d2)) <= 75
                lag = (times[i] - end.tick) / 10
                x = xa + xb + [sum(r.BUZZ_pres for r in left[:4]) / 4, right[-2].BUZZ_pres,
                               sum(r.BUZZ_pres for r in right[:-1]) / 5, lag, gap, abs(gap),
                               abs(gap - 2 * xb[1])]
                yield (group, a, cue.row, b, recipient[i].row, lag, int(cue.BUZZ_pres),
                       int(stay), int(prior), d1, d2, x)


def logits(x, y, test):
    train = x[~test]
    scale = train.std(0)
    z = np.column_stack((np.ones(len(x)), (x - train.mean(0)) / np.where(scale, scale, 1)))
    u, target = z[~test], y[~test]

    def objective(w):
        s = u @ w
        cost = np.logaddexp(0., s * (1 - 2 * target)).sum() + 5 * (w[1:] @ w[1:])
        grad = (expit(s) - target) @ u + np.r_[0., 10 * w[1:]]
        return cost, grad

    fit = minimize(objective, np.zeros(z.shape[1]), jac=True, method="BFGS", tol=1e-10)
    if np.max(abs(fit.jac)) > 1e-5:
        raise ValueError("Check optimizer convergence")
    return z[test] @ fit.x


def check_episodes(tags, partner, data, losses, text):
    # Walk every source minute, including the ineligible ones that break a run.
    positions = {key: i for i, key in enumerate(zip(data.B, data.b_row))}
    runs = []
    for b in (partner, "255d"):
        in_run = False
        for sample in tags[b]:
            key = (b, sample.row)
            if key not in positions:
                in_run = False
                continue
            if not in_run:
                runs.append([])
                in_run = True
            runs[-1].append(positions[key])
    weights = np.zeros(len(data))
    for run in runs:
        weights[run] = 1 / len(run)
    assert (weights > 0).all()
    base, cue = np.average(losses, axis=1, weights=weights)
    print("Equal episodes", len(runs), base, cue, "gain", base - cue)
    summaries = [s for s in text.splitlines() if s.startswith("equal episodes ")]
    if not summaries:
        print("No episode summary to compare in supplied details")
        return
    line, = summaries
    count, *scores = line.split()[2:]
    assert int(count) == len(runs)
    np.testing.assert_allclose([float(s.split("=")[1]) for s in scores],
                               [base, cue, base - cue], atol=1e-7, rtol=0)


def third_checks(tags, partner, data, losses):
    anchors = set(data.b_row)
    other = next(name for name in PAIRS[8] if name != partner)
    shared = set()
    for pair in (PAIRS[8], (other, "255d")):
        overlap = anchors.intersection(r[4] for r in cases(tags, {8: pair}))
        print("Shared B anchors with", pair, len(overlap))
        shared.update(overlap)
    subsets = {"Unique B": anchors - shared}
    retained = [r.tick for r in tags["255d"] if r.valid]
    for minutes in (30, 60):
        # Truncate the tag itself so a forecast cannot retain a removed endpoint.
        short = [r for r in tags["255d"] if r.tick < retained[-minutes]]
        kept = cases({**tags, "255d": short}, {8: (partner, "255d")})
        subsets[f"Cut {minutes}"] = {r[4] for r in kept}
    for label, rows in subsets.items():
        mask = data.b_row.isin(rows).to_numpy()
        print(label, f"{data.stay[mask].sum()}/{mask.sum()}",
              losses[:, mask].mean(1) if mask.any() else "no cases")


def check(source, details, earlier, third):
    columns = "group A a_row B b_row lag mark stay prior".split()
    offsets = ["delta1", "delta2"]
    fields = columns + offsets + ["x"]
    tags = read(source, third=bool(third))
    data = pd.DataFrame(cases(tags), columns=fields).sort_values("b_row")
    training = data
    groups = PAIRS
    if earlier:
        tags, groups = read(earlier, True), EARLY
    elif third:
        groups = {8: (third, "255d")}
    if earlier or third:
        data = pd.DataFrame(cases(tags, groups), columns=fields).sort_values("b_row")
    text = details.read_text(encoding="utf-8-sig")
    start = text.index(",".join(columns))
    given = pd.read_csv(io.StringIO(text[start:])).sort_values("b_row")
    np.testing.assert_array_equal(data[columns].to_numpy(), given[columns].to_numpy())
    np.testing.assert_allclose(data[offsets], given[offsets], atol=1e-8, rtol=0)
    base, q = np.empty(len(data)), np.empty(len(data))
    group_id = data.group.to_numpy()
    for fold in ([None] if earlier else groups):
        train = training if earlier else training[training.group != fold]
        target = np.ones(len(data), dtype=bool) if earlier else group_id == fold
        combined = pd.concat([train, data[target]])
        test = np.arange(len(combined)) >= len(train)
        x = np.stack(combined.x)
        base[target] = logits(x, combined.stay.to_numpy(), test)
        q[target] = expit(logits(x, combined.mark.to_numpy(), test))
    update = base + np.log(1.5) * (data.mark.to_numpy() - q)
    probs = np.column_stack((expit(base), q, expit(update)))
    delta = abs(probs - given[["p", "q", "updated"]].to_numpy())
    np.testing.assert_allclose(delta, 0, atol=1e-7)
    y = data.stay.to_numpy()
    per_row = np.logaddexp(0., (1 - 2 * y) * np.stack((base, update)))
    losses = []
    for group in groups:
        test = group_id == group
        if not test.any():
            print(group, "no cases")
            continue
        loss = per_row[:, test].mean(1)
        losses.append(loss)
        print(group, f"{sum(y[test])}/{sum(test)}", *loss, "max discrepancy", delta[test].max())
    if third:
        third_checks(tags, third, data, per_row)
        check_episodes(tags, third, data, per_row, text)
    else:
        print("Equal groups" if earlier else "Equal pairs", *np.mean(losses, axis=0))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("details", type=Path)
    variant = parser.add_mutually_exclusive_group()
    variant.add_argument("--earlier", type=Path)
    variant.add_argument("--third-tag", choices=PAIRS[8])
    args = parser.parse_args()
    check(args.source, args.details, args.earlier, args.third_tag)
