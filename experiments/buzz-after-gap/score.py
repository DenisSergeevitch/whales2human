"""T-1273. Does the T-1226 forecast after two zeros travel to earlier tags?"""
import argparse
from collections import Counter
from contextlib import redirect_stdout
from dataclasses import replace
from datetime import datetime, timezone
import hashlib
import io
import itertools
from pathlib import Path
import runpy
import warnings
from zipfile import ZipFile

import numpy as np
import pandas as pd
from scipy.special import expit, logit


ROOT = Path(__file__).resolve().parents[1]
order = runpy.run_path(str(ROOT / "buzz-order/score.py"))
parent = order["parent"]
FIT, TEST = parent["LATE"], parent["EARLY"]
STEPS = (-15, 0, 15)
KEY = ["b", "br", "a"]
SCALE = np.log(1.5) / 4
FIELDS = "h c m r reverse".split()


def centers(folder, tags):
    """Difference from bin center, in minutes. Mismatches never change the main test."""
    archive = folder / "S101B.zip"
    if hashlib.sha256(archive.read_bytes()).hexdigest() != (
            "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5"):
        raise ValueError("Unexpected S101B archive")
    with ZipFile(archive) as z:
        if hashlib.sha256(z.read("IsojunnoMiller_2018_btab.csv")).hexdigest() != (
                "23bf8dd42abd08d3535e000504d25b77a7b0f4cd8f226d878baa098356c44c57"):
            raise ValueError("Unexpected S101B member")
    # Use T-878's recording origins and all onsets, not its study windows.
    load = runpy.run_path(str(ROOT / "feeding_minute_timing.py"))["load"]
    with warnings.catch_warnings():
        # Retain numerical epoch seconds, as in the T-368 reader. Check below.
        warnings.filterwarnings("ignore", 'Missing constructor for R class "POSIX')
        records = load(folder / "Manuscript_mtab_etab.Rd", archive)
    result = {}
    for name, rec in records.items():
        np.testing.assert_array_equal(rec.time, 100 * tags[name].t)
        bins = rec.clocks(0, True)
        delta = np.full(len(rec.time), np.nan)
        for j, (t, n) in enumerate(zip(rec.time, rec.count)):
            if n == len(bins[j]):
                delta[j] = np.mean([(v-t)/60000 - .5 for v, _ in bins[j]]) if n else 0.
        result[name] = delta
    return result


def coverage(tags, members):
    """Log attrition before viewing the target, then follow-up by latest A flag."""
    loss, after = Counter(), Counter()
    complete = parent["complete"]
    for a, b in itertools.permutations(members, 2):
        src, rec = tags[a], tags[b]
        for i, t in enumerate(rec.t):
            j = src.before(t, 300)
            if not complete(rec, i) or not np.isfinite(rec.z[i]):
                loss["B history"] += 1
            elif rec.z[i] < 20:
                loss["shallow"] += 1
            elif rec.mark[i-2:i].any():
                loss["recent B"] += 1
            elif not complete(src, j+1) or t-src.t[j] >= 1500:
                loss["A history"] += 1
            else:
                status = ("outside" if not rec.base[i] else
                          "unknown" if not np.isfinite(rec.mark[i]) else "scored")
                after[int(src.mark[j]), status] += 1
    print("screen", *members, loss.total()+after.total(), dict(loss), dict(after))
    return sum(after[x, "scored"] for x in (0, 1))


def future_check(tags, rows, data):
    """Flip A after its history and B from the target on, once per direction."""
    for (a, b), group in rows.groupby(["a", "b"]):
        r = group.iloc[len(group)//2]
        altered = {}
        for name, last in ((a, r.ar), (b, r.br)):
            tag = tags[name]
            flags = tag.mark.copy()
            start = np.flatnonzero(tag.row == last).item() + int(name == a)
            flip = (np.arange(len(flags)) >= start) & np.isfinite(flags)
            flags[flip] = 1 - flags[flip]
            altered[name] = replace(tag, mark=flags)
        with redirect_stdout(io.StringIO()):
            other, changed = order["histories"](altered, (a, b), 0)
        key = b, r.br, a
        f, x, y, ar = data[key]
        assert other[key] == (f, x, 1-y, ar)
        match = changed[(changed.b == b) & (changed.br == r.br)].iloc[0]
        assert all(r[k] == match[k] for k in ("k", "actual", "reverse", "clear", "pre"))
    print("future flips passed", len(rows.groupby(["a", "b"])), "directions")


def build(folder):
    tags = parent["source"]["read"](folder, False)
    ix, runs = {}, {}
    for members in (FIT | TEST).values():
        for name in members:
            rec = tags[name]
            times = [datetime.fromtimestamp(v/10, timezone.utc).isoformat()
                     for v in (rec.t[0], rec.t[-1]+600)]
            print(name, *times, len(rec.t), "baseline", rec.base.sum())
            ix[name] = dict(zip(rec.row, range(len(rec.t))))
            runs[name] = parent["runs"](rec)
    delta = centers(folder, tags)
    train = {key: val for names in FIT.values()
             for key, val in parent["trials"](tags, names, 300).items()}
    assert len(train) == 2874
    frames = []
    for g, names in TEST.items():
        n = coverage(tags, names)
        offsets = (0, -15, 15, -30, 30) if g == "199" else (0, -15, 15)
        for offset in offsets:
            with redirect_stdout(io.StringIO()):
                data, rows = order["histories"](tags, names, offset)
            rows = rows[rows.clear == 1].reset_index(drop=True)
            if abs(offset) == 30:
                rows = rows[(rows.a != "199a") & (rows.b != "199a")].reset_index(drop=True)
            if not offset:
                assert len(rows) == n
                future_check(tags, rows, data)
            keep = {(r.b, r.br, r.a): data[r.b, r.br, r.a] for r in rows.itertuples()}
            d = order["forecast"](train, keep, rows)
            details = []
            for r in d.itertuples():
                a, b = tags[r.a], tags[r.b]
                j, i = ix[r.a][r.ar], ix[r.b][r.br]
                assert b.t[i] - a.t[j] - 600 == round(10*(r.lag+offset))
                flags = a.mark[j-4:j+1][::-1].astype(int)
                active = b.active[i-2:i]
                details.append(("".join(map(str, flags)), int(b.row[runs[r.b][i]]),
                                active.sum(), delta[r.a][j-4:j+1].sum()))
            d["flags"], d["run"], d["active"], d["correction"] = zip(*details)
            frames.append(d.assign(group=g, offset=offset))

    d = pd.concat(frames, ignore_index=True)
    assert not d.duplicated(KEY + ["offset"]).any()
    expected = np.where((d.group == "199") & (d.a != "199a") & (d.b != "199a"), 5, 3)
    common = d.groupby(KEY).y.transform("size") == expected
    print("outside intersection by group, offset, X", d[~common].groupby(
        ["group", "offset", "x"]).size().to_dict())
    d = d[common].copy()
    f = np.array([list(s) for s in d["flags"]], dtype=int)
    d["step"] = f @ np.arange(2, -3, -1)
    for field, step in [("r", d.step), ("reverse", -d.step), ("fine", d.step+d.correction)]:
        d[field] = np.where(step == 0, d.m, expit(logit(d.m)+SCALE*step))
    d["gain"] = order["loss"](d.m, d.y) - order["loss"](d.r, d.y)
    return d["group a ar b br offset lag flags k x pre active run y step correction".split()
             + FIELDS + ["fine", "gain"]].reset_index(drop=True)


def group_scores(d):
    # A minute with two possible senders gets two half-weights, not two votes.
    losses = {s: order["loss"](d[s], d.y) for s in FIELDS}
    work = d.assign(**losses)
    numeric = FIELDS + ["gain"]
    return (work.groupby(["group", "b", "br"])[numeric].mean()
            .groupby(level="group").mean())


def clocks(table):
    """Use one consistent displacement per instrument, including in the trio."""
    gains = []
    for g, members in TEST.items():
        d = table[table.group == g]
        scores = []
        original = d[d.offset == 0].set_index(KEY)
        for offsets in itertools.product(STEPS, repeat=len(members)-1):
            shifts = dict(zip(members, (0, *offsets)))
            case = d[d.offset == d.a.map(shifts)-d.b.map(shifts)]
            diff = case.set_index(KEY).loc[original.index]
            assert len(case) == len(original) and (diff.y == original.y).all()
            gain = group_scores(case).gain.iloc[0]
            print("clock", g, offsets, "gain", gain, "row/flags/reversals",
                  sum(diff.ar != original.ar), sum(diff["flags"] != original["flags"]),
                  sum(diff.step * original.step < 0))
            scores.append(gain)
        gains.append(scores)
    values = np.mean(list(itertools.product(*gains)), axis=1)
    print("81 clocks range", min(values), max(values), "positive/reached .001",
          sum(values > 0), sum(values >= .001))
    return min(values)


def rotation(d):
    """Each increment visits each case once over all circular shifts in a cell."""
    d = d.copy()
    d["movable"], d["advantage"] = False, 0.
    for _, cell in d.groupby(["a", "b", "run", "k"]):
        if cell.step.nunique() == 1:
            continue
        logits = logit(cell.m.to_numpy())[:, None] + SCALE*cell.step.to_numpy()[None, :]
        losses = np.logaddexp(0., (1-2*cell.y.to_numpy()[:, None])*logits)
        d.loc[cell.index, "movable"] = True
        d.loc[cell.index, "advantage"] = losses.mean(axis=1)-losses.diagonal()
    targets = d.groupby(["group", "b", "br"]).agg(
        advantage=("advantage", "mean"), movable=("movable", "max"), run=("run", "first"))
    res = targets.groupby(level=0).agg(
        advantage=("advantage", "mean"), movable=("movable", "sum"))
    print("rotation vs R", res.to_string(), "mean", res.advantage.mean())
    return min(res.advantage)


def ceiling(d):
    """Bound the hindsight gain over M, on the nominal fixed sample."""
    wt = 1 / d.groupby(KEY[:2]).a.transform("size")
    wt = (wt / wt.groupby(d.group).transform("sum")).to_numpy() / d.group.nunique()
    z, inc, y = logit(d.m.to_numpy()), SCALE*d.step.to_numpy(), d.y.to_numpy()

    def slope(w):
        return wt @ ((y-expit(z + w*inc))*inc)

    # For any w >= 0, concavity gives saving <= w*slope(0).
    if slope(0) <= 0:
        return slope(0), 0., 0.
    if np.all(inc*(2*y-1) >= 0):
        return slope(0), np.inf, wt @ (np.logaddexp(0., (1-2*y)*z)*(inc != 0))
    lo, hi = 0., 1.
    while slope(hi) > 0:
        hi *= 2
    for _ in range(55):
        mid = (lo+hi)/2
        if slope(mid) > 0:
            lo = mid
        else:
            hi = mid
    saving = wt @ (np.logaddexp(0., z) + y*hi*inc - np.logaddexp(0., z+hi*inc))
    # Tangent at hi decreases, so its maximum over w >= 0 is at zero.
    return slope(0), hi, saving-hi*slope(hi)


def report(table):
    d = table[table.offset == 0].copy()
    s = group_scores(d)
    avg = s.mean()
    print(s.to_string(float_format="%.9f"), "\nequal", avg.to_string(float_format="%.9f"))
    mixed = d[d.k.between(1, 4)].drop_duplicates(KEY[:2])
    support = mixed.groupby("group").y.agg(["size", "sum", "nunique"])
    print("mixed targets", support.to_string())
    for g, group in d.groupby("group"):
        y = group.drop_duplicates(KEY[:2]).y
        print(g, "starts/targets/rows", y.sum(), len(y), len(group),
              "better/tied/worse", *(sum(np.sign(group.gain) == j) for j in (1, 0, -1)),
              "M/R misses", *(sum((group[s] >= .5) != group.y) for s in ("m", "r")),
              "slope/weight/upper", *ceiling(group))
    print("all slope/weight/upper", *ceiling(d))
    print("lag", d.lag.min(), d.lag.max())
    print("pair rows before and after", d.groupby(np.sign(d.step)).agg(
        n=("y", "size"), before=("pre", "sum"), starts=("y", "sum")).to_string())
    print("largest losses and gain", pd.concat([
        d[d.step*sign > 0].nsmallest(1, "gain") for sign in (1, -1)
    ] + [d.nlargest(1, "gain")]).to_string(index=False))
    omit = (s.gain.sum()-s.gain)/2
    samples = np.mean(list(itertools.product(s.gain, repeat=3)), axis=1)
    print("omit", omit.to_dict(), "27 resamples", np.sort(samples),
          "middle 95%", np.quantile(samples, [.025, .975]))
    worst = clocks(table)
    rot = rotation(d)
    print("B buzz time missing", d.active.isna().sum())
    d["fine_gain"] = order["loss"](d.m, d.y)-order["loss"](d.fine, d.y)
    for label, z in [("zero buzz time", d[d.active == 0]),
                     ("matched starts", d[d.fine.notna()])]:
        print(label, "pair rows / distinct", len(z), len(z.drop_duplicates(KEY[:2])))
        cols = ["gain", "fine_gain"] if label == "matched starts" else ["gain"]
        print(z.groupby(["group", "b", "br"])[cols].mean().groupby(level=0).mean()
              .to_string(float_format="%.9f"))
    if len(support) != 3 or support["size"].min() < 20 or min(support["nunique"]) < 2:
        return "INCONCLUSIVE on support"
    if avg.gain <= 0 or (s.gain > 0).sum() < 2:
        return "RETIRE"
    if (worst >= .001 and avg.r < min(avg.h, avg.c, avg.reverse)
            and min(omit) > 0 and rot > 0):
        return "CANDIDATE on reused groups"
    return "INCONCLUSIVE on controls"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--rows", type=Path, required=True)
    args = parser.parse_args()
    if Path(__file__).resolve().parents[2] in args.rows.resolve().parents:
        parser.error("Keep row-level output outside the checkout")
    table = build(args.folder)
    table.to_csv(args.rows, index=False)
    print(report(table))
