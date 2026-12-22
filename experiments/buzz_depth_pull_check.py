"""T-1088. Reconstruct the cases from both releases and check a --details log."""
import argparse
import hashlib
from collections import defaultdict
from itertools import product
from math import prod
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd
import pyreadr

MH = "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"
BH = "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5"
PAIRS = {"199a": "199c", "199b": "199a", "199c": "199b", "182a": "182b",
         "182b": "182a", "186a": "186b", "186b": "186a"}
STOP = {"182": "2017-07-02 00:54", "186": "2017-07-06 08:32"}


def reconstruct(table, archive):
    if hashlib.sha256(table.read_bytes()).hexdigest() != MH or hashlib.sha256(archive.read_bytes()).hexdigest() != BH:
        raise ValueError("Input checksum mismatch")
    m = pyreadr.read_r(str(table), use_objects=["mtab"])["mtab"]
    m.index = np.arange(1, len(m) + 1)
    with ZipFile(archive) as z:
        buzz, bins = [pd.read_csv(z.open("IsojunnoMiller_2018_" + name + ".csv"), low_memory=False)
                      for name in ("btab", "ltab")]
    bins.index += 2
    tags = {s: ("sw05_" if s.startswith("199") else "sw17_") + s for s in PAIRS}
    for b, a in PAIRS.items():
        donor = m[m.Tag_ID == tags[a]].sort_values("Start_UTC")
        recipient = m[m.Tag_ID == tags[b]].sort_values("Start_UTC")
        # Derive the absolute recording origin from mtab, without attachment constants.
        origin = (donor.Start_UTC - pd.to_timedelta(donor.sfromtot, unit="s")).dt.round("us")
        assert origin.nunique() == 1
        start = origin.iloc[0]
        events = buzz[buzz.ind == tags[a]].copy()
        events["end"] = (events.sfromtot + events.duration).round(6)
        events.sort_values(["end", events.columns[0]], ascending=[False, True], inplace=True)
        half = bins[bins.ind == tags[a]].copy()
        half["end"] = (half.sfromtot + half.duration).round(6)
        # A must be the latest end in the time window, even if its bin then fails.
        assert recipient.Start_UTC.diff().iloc[1:].eq(pd.Timedelta(minutes=1)).all()
        for i in range(3, len(recipient)-1):
            old, mid, prev, now, after = list(recipient.iloc[i-3:i+2].itertuples())
            if b[:3] in STOP and after.Start_UTC > pd.Timestamp(STOP[b[:3]]):
                break
            if now.depth_first < 100 or not np.isfinite(after.depth_first):
                continue
            t = (now.Start_UTC.round("us") - start).total_seconds()
            lag = (t - events.end).round(6)
            window = events[(lag >= 30) & (lag < 90)]
            if window.empty:
                continue
            e = window.iloc[0]
            if e.sfromtot < donor.sfromtot.iloc[0] or e.end > donor.sfromtot.iloc[-1] + 60:
                continue
            gap = e.depth_mean - now.depth_first
            if abs(gap) < 20:
                continue
            # Walk the contiguous leading bins in elapsed seconds. Count all
            # possible parent events, including the one being reconstructed.
            pos = e.sfromtot
            while pos <= e.sfromtot + .5:
                hits = half[half.sfromtot == pos]
                if len(hits) != 1:
                    break
                h = hits.iloc[0]
                parents = (events.sfromtot <= pos) & ((events.end + .01).round(6) >= h.end)
                if not parents.loc[e.name] or parents.sum() != 1 or not 0 < h.duration <= .5:
                    break
                if h.duration == .5:
                    if h.clickrate >= 0 and h.end <= t:
                        own = [now.depth_first, *np.diff([r.depth_first for r in (old, mid, prev, now)]),
                               prev.pitch_mean, prev.fl_rate, prev.RC_prop, prev.nBUZZ,
                               old.nBUZZ + mid.nBUZZ + prev.nBUZZ]
                        extra = [e.depth_mean, gap, abs(gap), np.sign(gap), e.vspeed_mean,
                                 np.log(e.duration), np.log1p(e.odba_rms), np.sqrt(e.pitch_var),
                                 int(h.filtBool1), lag.loc[e.name]]
                        x = own + extra
                        if np.isfinite(x + [h.clickrate]).all():
                            key = (tags[b], now.Index, e.iloc[0], h.name)
                            yield key, x, after.depth_first - now.depth_first, h.clickrate
                    break
                pos = h.end


def solve(x, y, train):
    mu, sd = x[train].mean(0), x[train].std(0)
    sd[sd == 0] = 1
    z = np.column_stack((np.ones(len(x)), (x - mu) / sd))
    penalty = np.diag([0] + [np.sqrt(30)] * x.shape[1])
    rhs = np.r_[y[train], np.zeros(len(penalty))]
    coef = np.linalg.lstsq(np.vstack((z[train], penalty)), rhs, rcond=None)[0]
    return z @ coef


def check_timing(table, keys, x, y, context, u):
    """Independently enumerate 186b's nominal offsets using only cross terms."""
    m = pyreadr.read_r(str(table), use_objects=["mtab"])["mtab"]
    m.index = np.arange(1, len(m) + 1)
    b = m[m.Tag_ID == "sw17_186b"].sort_values("Start_UTC")
    # reconstruct() already checked the one-minute grid. Each shallow or
    # missing start separates the deep minutes on its two sides.
    run = (~(np.isfinite(b.depth_first) & (b.depth_first >= 100))).cumsum()
    for strict in (False, True):
        groups = defaultdict(list)
        for i, (tag, row, _, _) in enumerate(keys):
            if tag == "sw17_186b":
                sign = x[i, 12]
                toward = strict and sign * x[i, 3] > 0
                groups[run.at[row], x[i, 9] // 250, toward].append((sign * (y[i] - context[i]), u[i]))
        # Square terms cancel on rotation. Each list holds the change in
        # total squared loss for every cut of one chronological sequence.
        offsets = []
        for group in groups.values():
            errors, rates = zip(*group)
            offsets.append([sum(e * (a - b) for e, a, b in zip(errors, rates, rates[k:] + rates[:k]))
                            for k in range(len(group))])
        n = sum(map(len, offsets))
        hits = sum(sum(values) <= n * 1e-8 for values in product(*offsets))
        print("186b prior motion matched", strict, "tail", f"{hits}/{prod(map(len, offsets))}")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("table", "archive", "log"):
        p.add_argument(name, type=Path)
    args = p.parse_args()
    keys, x, y, rate = zip(*reconstruct(args.table, args.archive))
    x, y = np.array(x), np.array(y)
    tag = np.array([key[0] for key in keys])
    train = np.char.startswith(tag, "sw05")
    expected = solve(x, np.array(rate), train)
    own = solve(x[:, :9], y, train)
    context = solve(x, y, train)
    u = np.clip(rate - expected, -10, 10)
    cue = context + .5 * x[:, 12] * u
    values = np.column_stack((x[:, 3], y, own, context, u, cue))
    logged = {}
    for line in args.log.read_text(encoding="utf-8-sig").splitlines():
        if line.startswith("case sw"):
            f = line.split()
            key = (f[1], int(f[2]), f[3], int(f[4]))
            if key in logged:
                raise ValueError(f"Duplicate {key}")
            logged[key] = list(map(float, f[9:15]))
    if len(keys) != len(logged) or set(keys) != logged.keys():
        raise ValueError(f"Case mismatch {len(keys)} vs {len(logged)}: {list(set(keys) ^ logged.keys())[:4]}")
    delta = np.abs(values - [logged[key] for key in keys])
    np.testing.assert_allclose(delta, 0, atol=1e-8)
    print("matched", len(keys), "max difference", delta.max())
    for group in ("sw05_199", "sw17_182", "sw17_186", "sw17"):
        ix = np.char.startswith(tag, group)
        errors = np.column_stack((x[:, 3], own, context, cue)) - y[:, None]
        loss = np.mean([np.mean(errors[tag == k]**2, axis=0) for k in np.unique(tag[ix])], axis=0)
        print(group, ix.sum(), "repeat own context rate", loss)

    def direction(change):
        return change[~train] * x[~train, 12] > 0

    print("test direction hits", *(np.sum(direction(v) == direction(y)) for v in (context, cue)),
          "changes", np.sum(direction(context) != direction(cue)))
    check_timing(args.table, keys, x, y, context, u)


if __name__ == "__main__":
    main()
