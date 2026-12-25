"""T-292. Does a shorter typical search gap on A herald a buzz on B?"""
import argparse
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd
import rdata
from scipy.optimize import brentq, minimize
from scipy.special import expit

INPUTS = {
    "Manuscript_mtab_etab.Rd": "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb",
    "Supplement_data.csv": "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d",
}
# S101T Table 3.7. Common time on animals, not clock origins.
ATTACHED = {"182": ("2017-07-01 17:17:16", "2017-07-02 06:00:52"),
            "186": ("2017-07-05 23:08:53", "2017-07-06 11:46:32")}
MINUTE = 60_000
HOUR = 60 * MINUTE
HISTORY = "depth change1 change5 pitch strokes strokes5 regular regular5 buzzes5 baseline run".split()
OWN = HISTORY + ["own_seen", "own_gap", "own_cue"]
CONTEXT = OWN + ["a_" + col for col in HISTORY] + ["separation", "lag", "duration", "ICI_first"]


def utc(stamp):
    return int(pd.Timestamp(stamp, tz="UTC").timestamp() * 1000)


def millis(seconds):
    return (seconds * 1000).round().astype("int64")


def read(root):
    for name, expected in INPUTS.items():
        if hashlib.sha256((root / name).read_bytes()).hexdigest() != expected:
            raise ValueError("Wrong SHA-256 for " + name)
    classes = {**rdata.conversion.DEFAULT_CLASS_MAP, "POSIXct": lambda x, attrs: x}
    m = rdata.read_rda(root / "Manuscript_mtab_etab.Rd", constructor_dict=classes)["mtab"]
    c = pd.read_csv(root / "Supplement_data.csv")
    c["line"] = np.arange(len(c)) + 2  # CSV line, header is line 1
    data = {}
    for pair in ATTACHED:
        for suffix in "ab":
            tag = "sw17_" + pair + suffix
            rows = m[m.Tag_ID == tag].sort_values("Start_UTC")
            calls = c[c.ind == tag].copy()
            origin, = (millis(rows.Start_UTC) - millis(rows.sfromtot)).unique()
            calls["start"] = origin + millis(calls.sfromtot)
            calls["end"] = calls.start + millis(calls.duration)
            times = pd.to_datetime(calls.GMTtime, utc=True, format="mixed")
            printed = times.dt.as_unit("ms").astype("int64")
            offsets = calls.start - printed
            if not offsets.between(-1000, 1000).all():
                raise ValueError("Check GMT stamps for " + tag)
            history = minutes(rows, calls)
            known = history.y_count.notna()
            print(tag, "origin", pd.Timestamp(origin, unit="ms"), "GMT delta ms",
                  offsets.min(), offsets.max(), "trains", len(calls),
                  "known bins", known.sum(), "missing", history.loc[~known, "row"].tolist(),
                  "nBUZZ vs timed in known bins", int(history.y_count.sum()), history.timed[known].sum(),
                  "disagree", (known & (history.y_count != history.timed)).sum(),
                  "unique timed in file", calls.loc[calls.label == "BUZZ", "start"].nunique())
            data[pair + suffix] = (history, calls)
    return data


def minutes(m, calls):
    t = millis(m.Start_UTC)
    if not (np.diff(t) == MINUTE).all():
        raise ValueError("Nonconsecutive minutes")
    buzzes = np.unique(calls.loc[calls.label == "BUZZ", "start"])
    timed = np.searchsorted(buzzes, t + MINUTE) - np.searchsorted(buzzes, t)
    # Only the first depth is used from the decision minute.
    prior = m.shift()
    usable = m[["depth_first", "pitch_mean", "fl_rate", "RC_prop", "BUZZ_prop",
                "nBUZZ", "Session"]].notna().all(axis=1)
    return pd.DataFrame(dict(
        t=t, row=m.index, depth=m.depth_first, change1=m.depth_first.diff(),
        change5=m.depth_first.diff(5), pitch=prior.pitch_mean,
        strokes=prior.fl_rate, strokes5=prior.fl_rate.rolling(5).mean(),
        regular=prior.RC_prop, regular5=prior.RC_prop.rolling(5).mean(),
        buzzes5=prior.nBUZZ.rolling(5).sum(), baseline=prior.Session.eq("Baseline"),
        run=prior.Session.isin(["CAS", "HPAS", "MPAS", "NS"]),
        covered=usable.shift().rolling(5).sum().eq(5) & m.depth_first.notna(),
        quiet=prior.nBUZZ.eq(0) & prior.BUZZ_prop.abs().lt(1e-6),
        # The eligibility check excludes unknown nBUZZ before any fit or score.
        y_count=m.nBUZZ, timed=timed, y=m.nBUZZ.gt(0).fillna(False).astype(int)
    )).reset_index(drop=True)


def recent(clock, calls):
    rc = calls[calls.label == "RC"].sort_values("end").copy()
    rc["unique_end"] = ~rc.end.duplicated(keep=False)
    cols = ["line", "end", "duration", "ICI_first", "ICI_med", "ClickN", "note", "unique_end"]
    # Select before checking quality. A later ambiguous train prevents fallback.
    last = pd.merge_asof(clock.to_frame("by"), rc[cols], left_on="by", right_on="end")
    last["lag"] = (last.by + 30_000 - last.end) / 1000
    last["fresh"] = last.lag.le(180)
    last["clear"] = (last.fresh & last.unique_end.eq(True)
                     & last.note.str.startswith("RC end:", na=False)
                     & last.ClickN.gt(5) & last.ClickN.le(5 * last.duration)
                     & last.ICI_first.between(.2, 2) & last.ICI_med.between(.2, 2))
    ratio = (last.ICI_first / last.ICI_med).where(last.clear, 1)
    last["cue"] = np.log(ratio.clip(.5, 2))
    return last


def decide(data, pair, recipient, shift=0, show=False):
    """Shift only A's clock in seconds. Do not change the actual B outcomes."""
    sender = pair + ("a" if recipient.endswith("b") else "b")
    b, own = data[recipient]
    a, calls = data[sender]
    on, off = map(utc, ATTACHED[pair])
    clock = b.t - 30_000 - 1000 * shift
    earlier = pd.merge_asof(clock.to_frame("by"), a, left_on="by", right_on="t")
    last = recent(clock, calls)
    previous = recent(b.t - 30_000, own)
    keep = np.ones(len(b), dtype=bool)
    counts = {"start": len(b)}
    for reason, passed in [
        ("off", (b.t >= on) & (b.t + MINUTE <= off)),
        ("followup", b.y_count.notna()),
        ("B_history", b.covered),
        ("depth", b.depth >= 100),
        ("search", b.regular >= 30),
        ("buzz", b.quiet),
        ("A_history", earlier.covered.eq(True) & (clock - earlier.t < MINUTE)),
        ("age", last.fresh),
        ("quality", last.clear),
    ]:
        ok = passed.fillna(False).to_numpy(bool)
        counts[reason] = int((keep & ~ok).sum())
        keep &= ok
    if show:
        print("B", recipient, counts, "kept", keep.sum())
    x = pd.concat([b, earlier[HISTORY + ["t"]].add_prefix("a_"), last], axis=1)
    x["separation"] = (b.depth - earlier.depth).abs()
    x["own_seen"] = previous.clear
    x["own_gap"] = previous.ICI_med.where(previous.clear, 0)
    x["own_cue"] = previous.cue
    x["B"] = recipient
    x["A"] = sender
    x["pair"] = pair
    result = x.loc[keep].copy()
    assert result.t.is_unique and result.lag.between(30, 180).all()
    assert (result.a_t + 30_000 + shift * 1000 <= result.t).all()
    return result


def logit(train, test, columns, clip=False):
    """Ridge on the sum of losses, training scale only. Omit constants."""
    raw = train[columns].to_numpy(float)
    sd = raw.std(axis=0)
    selected = sd > 1e-10

    def design(rows):
        z = (rows[columns].to_numpy(float) - raw.mean(axis=0))[:, selected] / sd[selected]
        if clip:
            z = np.clip(z, -2, 2)
        return np.column_stack([np.ones(len(rows)), z])

    x, y = design(train), train.y.to_numpy(float)

    def objective(beta):
        z = x @ beta
        pen = 10 * beta.copy()
        pen[0] = 0
        return loss(y, z).sum() + beta @ pen / 2, x.T @ (expit(z) - y) + pen

    fit = minimize(objective, np.zeros(x.shape[1]), jac=True, method="BFGS", tol=1e-7)
    if not np.isfinite(fit.fun) or np.max(np.abs(fit.jac)) > 1e-5:
        raise ValueError(fit.message)
    return design(test) @ fit.x


def loss(y, log_odds):
    return np.logaddexp(0, (1 - 2*y) * log_odds)


def forecasts(data, shift=0):
    cases = {pair: pd.concat([decide(data, pair, pair + s, shift, shift == 0)
                              for s in "ab"], ignore_index=True) for pair in ATTACHED}
    result = []
    for pair, other in [("182", "186"), ("186", "182")]:
        test = cases[pair].copy()
        test["own"] = logit(cases[other], test, OWN)
        test["context"] = logit(cases[other], test, CONTEXT)
        result.append(test)
    rows = pd.concat(result, ignore_index=True)
    rows["plus"] = rows.context + rows.cue
    rows["gain"] = loss(rows.y, rows.context) - loss(rows.y, rows.plus)
    return rows


def rotate(r, rng):
    # Shift each train once per draw, carrying its value to every repeated use.
    ids, first, back = np.unique(r.line.to_numpy(), return_index=True, return_inverse=True)
    y, z, cue = (r[k].to_numpy(float) for k in ("y", "context", "cue"))
    moves = np.empty((len(first), 999))
    mobile = 0
    unique = r.iloc[first].reset_index(drop=True).sort_values("end")
    for _, group in unique.groupby(["A", unique.end // HOUR]):
        j = group.index.to_numpy()
        mobile += len(j) if len(j) > 1 else 0
        offsets = (np.arange(len(j))[:, None] + rng.integers(len(j), size=999)) % len(j)
        moves[j] = cue[first[j[offsets]]]
    null = loss(y, z).mean() - loss(y[:, None], z[:, None] + moves[back]).mean(axis=0)
    print(r.pair.iloc[0], "movable", mobile, "/", len(ids), "rotated mean gain",
          round(null.mean(), 7), "tail", tail(null, r.gain.mean()))
    return null


def tail(null, observed):
    return (1 + (null >= observed - 1e-12).sum()) / (1 + len(null))


def best(r, weights):
    # Convex loss. A nonnegative derivative at zero rules out every positive weight.
    y, z, q = (r[k].to_numpy(float) for k in ("y", "context", "cue"))

    def derivative(w):
        return np.average(q * (expit(z + w * q) - y), weights=weights)

    initial = derivative(0)
    w = 0 if initial >= 0 else brentq(derivative, 0, 100)
    gain = np.average(loss(y, z) - loss(y, z + w*q), weights=weights)
    print(f"derivative {initial:.8f}, hindsight weight {w:.6f}, saving {gain:.8f}")


def ranges(data, r):
    """Diagnostic only. Nearest B mark to A onset within a minute, either side."""
    geometry = pd.DataFrame(index=r.index, columns=["km", "chord", "b_time", "b_line"], dtype=float)
    for b, group in r.groupby("B"):
        a = group.A.iloc[0]
        cols = ["start", "Lat_whale", "Lon_whale", "depth_first"]
        left = data[a][1].set_index("line").loc[group.line, cols].copy()
        left.index = group.index
        left["case"] = left.index
        right = data[b][1][cols + ["line"]].sort_values("start", kind="stable")
        right["b_time"] = right.start
        # merge_asof prefers the earlier mark on a tie. Do not fill missing positions.
        near = pd.merge_asof(left.sort_values("start"), right, on="start",
                             direction="nearest", tolerance=MINUTE)
        lat1, lat2, lon1, lon2 = (np.radians(near[k]) for k in
                                  ("Lat_whale_x", "Lat_whale_y", "Lon_whale_x", "Lon_whale_y"))
        h = np.sin((lat2 - lat1)/2)**2 + np.cos(lat1)*np.cos(lat2)*np.sin((lon2 - lon1)/2)**2
        horizontal = 12742 * np.arcsin(np.sqrt(h))
        dx, dy = near.depth_first_x, near.depth_first_y
        geometry.loc[near.case, "km"] = np.hypot(horizontal, (dx - dy)/1000).to_numpy()
        chord2 = (dx - dy)**2 + 4 * (6371000 - dx) * (6371000 - dy) * h
        geometry.loc[near.case, "chord"] = np.sqrt(chord2).to_numpy()
        geometry.loc[near.case, "b_time"] = near.b_time.to_numpy()
        geometry.loc[near.case, "b_line"] = near.line.to_numpy()
    return geometry


def scores(label, r):
    if len(r):
        errors = [loss(r.y, z).mean() for z in (r.own, r.context, r.plus, r.context - r.cue)]
        gain = loss(r.y, r.context) - loss(r.y, r.plus)
        print(f"{label:15} {len(r):4} {r.y.sum():3} {r.line.nunique():3}",
              " ".join(f"{error:.7f}" for error in errors), f"{gain.mean():+.7f}",
              (gain > 0).sum(), (gain < 0).sum())
    else:
        print(label, "empty")


def challenges(train, r):
    """Exploratory checks decided after the primary scores. No new encounters."""
    print("post-score checks: rates observed, context, updated",
          np.round([r.y.mean(), expit(r.context).mean(), expit(r.plus).mean()], 6))
    print("Brier B, context, plus",
          np.round([((expit(z) - r.y)**2).mean() for z in (r.own, r.context, r.plus)], 7))
    print("at p >= .5, false alarms and misses for B, context, plus",
          [(int(((z >= 0) & (r.y == 0)).sum()), int(((z < 0) & (r.y == 1)).sum()))
           for z in (r.own, r.context, r.plus)])
    p = train.y.mean()
    for name, own, z in [
        ("constant", np.log(p / (1-p)), np.log(p / (1-p))),
        ("clipped", logit(train, r, OWN, True), logit(train, r, CONTEXT, True))
    ]:
        scores(name, r.assign(own=own, context=z, plus=z + r.cue))
    scores("lead >=60s", r[r.lag >= 60])
    blocks = r.groupby(r.t // HOUR).gain.agg(["sum", "size"]).to_numpy()
    rng = np.random.default_rng(2920)
    totals = blocks[rng.integers(len(blocks), size=(10000, len(blocks)))].sum(axis=1)
    print("hour resample gain", np.round(np.quantile(totals[:, 0] / totals[:, 1], [.025, .975]), 7))


def travel(data, r, position):
    """Could sound from the annotated end have reached B by decision time?"""
    marked = position.chord.notna()
    late = position.chord > 1500 * r.lag
    # Allow B motion from its mark to any receipt between A end and t.
    drift = np.maximum(abs(r.t - position.b_time), abs(r.end - position.b_time)) / 1000
    slack = position.chord - 10 * (r.duration + drift + 4) - 1600 * (r.lag + 2)
    print("nominal delay > lead", late.sum(), "/", marked.sum(), "still late with",
          "favorable assumptions", (slack > 10000).sum(), "of which buzzes",
          r.y[slack > 10000].sum())
    scores("nominal timely", r[marked & ~late])
    i = slack.idxmax()
    print("largest conflict B row, A/B lines, chord m, lag, A duration, B allowance s, margin m",
          r.row[i], int(r.line[i]), int(position.b_line[i]), round(position.chord[i]), r.lag[i],
          round(r.duration[i], 3), round(drift[i], 3), round(slack[i]))
    # A late arrival at t need not be late at the actual first marked buzz.
    for j, case in r[late & (r.y == 1)].iterrows():
        calls = data[case.B][1]
        hits = calls[(calls.label == "BUZZ") & calls.start.between(
            case.t, case.t + MINUTE, inclusive="left")]
        buzz = hits.loc[hits.start.idxmin()]
        print("late at decision: B row, buzz line, nominal arrival and buzz lag (s)",
              case.row, int(buzz.line), round(position.chord[j]/1500 - case.lag, 3),
              (buzz.start - case.t)/1000)


def report(data, x):
    rng = np.random.default_rng(292)
    null = []
    print("sample          N  yes A_trains  B_only  context  plus  reversed  gain  better worse")
    for pair, r in x.groupby("pair"):
        scores(pair, r)
        for tag, sub in r.groupby("B"):
            scores(tag, sub)
        for name, sub in [
            ("narrowed", r[r.cue > 0]), ("other", r[r.cue <= 0]),
            ("baseline", r[r.baseline & r.a_baseline]),
            ("single use", r.sort_values("t").drop_duplicates("line")),
            ("no buildup", r[(r.buzzes5 == 0) & (r.strokes <= r.strokes5)]),
            ("agreement", r[r.y_count == r.timed]),
            ("timed starts", r.assign(y=(r.timed > 0).astype(int)))
        ]:
            scores(name, sub)
        position = ranges(data, r)
        d = position.km
        print("range proxy n, min/median/max km", d.count(), np.round(d.quantile([0, .5, 1]).values, 2))
        scores("within 5 km", r[d <= 5])
        scores("over 5 km", r[d > 5])
        h = r.t // HOUR
        omit = [r.gain[h != k].mean() for k in h.unique()]
        print("hours", len(omit), "omit one, fixed forecasts", np.round([min(omit), max(omit)], 7))
        print("A lag s", r.lag.min(), r.lag.max(), "detections",
              int(r.drop_duplicates("line").ClickN.sum()), "B starts", int(r.y_count.sum()))
        null.append(rotate(r, rng))
        best(r, None)
        challenges(x[x.pair != pair], r)
        travel(data, r, position)
    print("equal-pair tail", tail(np.mean(null, axis=0), x.groupby("pair").gain.mean().mean()))
    best(x, 1 / x.groupby("pair").t.transform("size"))
    for shift in [-10, 10]:
        for pair, r in forecasts(data, shift).groupby("pair"):
            scores(f"{pair} A {shift:+d}s", r)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("--cases", action="store_true")
    args = parser.parse_args()
    data = read(args.inputs)
    x = forecasts(data)
    report(data, x)
    if args.cases:
        print("B mtab_row A csv_line lag_s starts timed_count odds_factor p_B p_context p_plus saved")
        for r in x.itertuples():
            print(r.B, r.row, r.A, int(r.line), f"{r.lag:.3f}", int(r.y_count), r.timed,
                  f"{np.exp(r.cue):.9f}", f"{expit(r.own):.9f}", f"{expit(r.context):.9f}",
                  f"{expit(r.plus):.9f}", f"{r.gain:.9f}")
