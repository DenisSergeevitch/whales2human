"""Post-score checks of native minute definitions and paired forecast eligibility."""
import argparse
import runpy
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from key import (ARCHIVE, HERE, MINUTE, archive, attach, counts, finite, minute_files,
                 ms, reference)

PAIRS = [("241a", "241b"), ("244a", "245a"), ("255b", "255c"), ("259a", "259b")]


def native(m, e, b, x, dest):
    print("original labels", b.label_orig.value_counts().to_dict())
    valid = finite(b.duration) & (b.duration > 0)
    print("invalid durations", (~valid).sum())
    tables = []
    for k, g in x.groupby("Deploy"):
        if not finite(e.loc[e.Deploy == k, "GMTtime"]).any():
            continue
        u = g[finite(g.nBUZZ) & (g.audits > 0)].copy()
        y = b[b.Deploy == k].sort_values("GMTtime")
        if not finite(u.nBUZZ2).all():
            raise ValueError("Missing alternate count")
        t, s = ms(u.datetime), ms(y.GMTtime)
        u["tag"] = counts(np.sort(ms(y.sfromtot)), ms(u.sfromtot))
        u["start"] = counts(s, t)
        u["no_repeat"] = counts(s[y.prev.ne("BUZZ").to_numpy()], t)
        u["centre"] = counts(s, t - 30000)
        v = y.loc[valid.reindex(y.index)]
        end = np.sort(ms(v.GMTtime) + ms(v.duration))
        u["overlap"] = (ms(v.GMTtime).searchsorted(t + MINUTE)
                        - end.searchsorted(t, side="right"))
        u["edge"] = counts(s, t, pad=1000) > counts(s, t, pad=-1000)
        u["utc"] = t
        tables.append(u)
    u = pd.concat(tables)
    print("native minutes", len(u), "mismatches by tag clock, UTC, centred, overlap")
    for col in ["nBUZZ", "nBUZZ2"]:
        print(col, *((u[c] != u[col]).sum() for c in ["tag", "start", "centre", "overlap"]))
    bad = u[u.start != u.nBUZZ]
    print("UTC discrepancies, near edge, excess by one, change in presence", len(bad),
          bad.edge.sum(), (bad.start == bad.nBUZZ + 1).sum(), (bad.nBUZZ == 0).sum())
    cols = ["Deploy", "tag", "start", "centre", "overlap", "edge", "nBUZZ", "nBUZZ2"]
    bad[cols].to_csv(dest / "native.csv", index_label="mtab_all_row", lineterminator="\n")
    print("additions by tag, exact UTC matches, equal nBUZZ, equal nBUZZ2")
    for k, g in m[m["add"] > 0].groupby("ind"):
        z = u[u.Deploy == k].set_index("utc").reindex(ms(g.datetime))
        print(k, len(g), z.start.count(),
              *((z[c].to_numpy() == g["add"].to_numpy()).sum() for c in ["nBUZZ", "nBUZZ2"]))
    print("extra minute, R name, event, offset ms, definite at 2 s, native minute,"
          " UTC lag ms, depth difference cm, tag offset ms, nBUZZ, nBUZZ2")
    for i, r in m[m.supported & (m.repaired == 0) & (m["count"] > 0)].iterrows():
        t = ms(r.datetime)
        same = u[u.Deploy == r.ind].sort_values("utc")
        lag = same.utc - t
        ix = lag.abs().idxmin()
        if abs(lag.at[ix]) > 30000:
            raise ValueError("No nearby native minute")
        x = same.loc[ix]
        for j, y in b[b.minute_row == i].iterrows():
            dt = ms(y.GMTtime) - t
            print(i, r.source_name, j, dt, 2000 <= dt < 58000, ix, lag.at[ix],
                  round(100 * (x.depth_first - r.depth_first)),
                  ms(y.sfromtot) - ms(x.sfromtot), int(x.nBUZZ), int(x.nBUZZ2))
    return u


def review_counts(m, b, u):
    """Keep the planned counts. Change just the reading of a repeated BUZZ."""
    repeats = b[b.prev == "BUZZ"]
    print("review: 2019 BUZZ, prev BUZZ", len(b), len(repeats))
    print("prev BUZZ by deployment", repeats.groupby("Deploy").size().to_dict())
    print("native mismatches vs nBUZZ, nBUZZ2")
    for rule in ["start", "no_repeat"]:
        print(rule, *(u[rule].ne(u[c]).sum() for c in ["nBUZZ", "nBUZZ2"]))

    q = m[m.supported & m.repaired.notna()]
    removed = repeats.minute_row.value_counts().reindex(q.index, fill_value=0)
    alt = q["count"] - removed
    added = q["add"] > 0
    print("S160W flags, additions", len(q), added.sum())
    for name, n in [("start", q["count"]), ("no_repeat", alt)]:
        print(name, "presence errors", n.gt(0).ne(q.repaired).sum(),
              "exact chart counts", n[added].eq(q.loc[added, "add"]).sum())
    changed = q.index[q["count"].gt(0) != alt.gt(0)]
    print("presence changes: deployment, minute, excluded event, prev, sfromFC (s)")
    for i, r in repeats[repeats.minute_row.isin(changed)].iterrows():
        print(r.Deploy, r.minute_row, i, r.prev, f"{r.sfromFC:.1f}")


def across_years(events, full):
    """Separate post hoc check on the native grid. Keep raw seconds, including fractions."""
    buzz = events[(events.label == "BUZZ") & (events.FC == 1) & finite(events.GMTtime)]
    if not all(finite(full[c]).all() for c in ["datetime", "nBUZZ", "nBUZZ2"]):
        raise ValueError("Missing native time or count")
    if not set(full.aud_deploy) <= set(events.Deploy):
        raise ValueError("Unmatched audit deployment")
    errors = np.zeros((3, 2), dtype=int)
    for tag, g in full.groupby("aud_deploy"):
        t = g.datetime.to_numpy()
        observed = g[["nBUZZ", "nBUZZ2"]].to_numpy()
        y = buzz[buzz.Deploy == tag]
        repeat = y.prev == "BUZZ"
        # The reviewer chose 15 s after seeing the data. Do not fit a cutoff.
        for j, rows in enumerate([y, y[~repeat], y[~(repeat & (y.sfromFC < 15))]]):
            s = np.sort(rows.GMTtime.to_numpy())
            n = s.searchsorted(t + 60) - s.searchsorted(t)
            errors[j] += (n[:, None] != observed).sum(axis=0)
    print("all years, native minutes", len(full), "errors vs nBUZZ, nBUZZ2")
    for label, pair in zip(["FC", "FC without repeats", "FC without repeats <15 s"], errors):
        print(label, *pair)


def common_flips(starts, t):
    """Does any shared offset in ±1 s change each minute's presence? Times are ms."""
    # Half-open membership can change only at integer ms after the planned rounding.
    offsets = np.arange(-1000, 1001)
    shifted = counts(starts, t[:, None] - offsets) > 0
    return (shifted != shifted[:, [1000]]).any(axis=1)


def review_windows(m, b, w):
    targets = w[["a_target", "b_target"]].to_numpy()
    history = targets[:, :, None] - np.array([6, 5, 4, 3, 2, 0])
    restored = m.index[m["add"] > 0]
    print("repair: latest cue or target, any history or target",
          w.changed.sum(), np.isin(history, restored).any(axis=(1, 2)).sum())

    keys = w[["a_target", "b_target", "a_cue", "b_cue"]].to_numpy()
    used = m.loc[np.unique(keys)]
    unstable = used[(used.possible > 0) & (used.definite == 0)]
    common = []
    # A common shift is a special case of independent errors. Only these rows can flip.
    for tag, g in unstable.groupby("ind"):
        s = np.sort(ms(b.loc[b.Deploy == tag, "GMTtime"]))
        flips = common_flips(s, ms(g.datetime))
        common.extend(g.index[flips])
    print("common offset: -1 s, +1 s, union, independent errors")
    edges = [used.index[used[col].gt(0) != used["count"].gt(0)] for col in ["early", "late"]]
    print(*(np.isin(keys, rows).any(axis=1).sum() for rows in [*edges, common, unstable.index]))
    print("minutes sensitive only to independent errors", *unstable.index.difference(common))


def eligible(g):
    complete = g.baseline & g[["BUZZ_pres", "fluken", "depth_first"]].notna().all(axis=1)
    history = complete.shift(2).rolling(5).sum().eq(5)
    gap = g.baseline.shift(1) & g.depth_first.shift(1).ge(20)
    return history & gap & g.baseline & g.BUZZ_pres.notna()


def pair_windows(m, a, b):
    left, right = (m[m.ind == "sw19_" + k] for k in (a, b))
    # Get the nearest row before checking eligibility. Ties go to earlier.
    t, u = ms(left.datetime), ms(right.datetime)
    i = left.index[eligible(left)]
    j = []
    for anchor in t[eligible(left)]:
        k = np.abs(u - anchor).argmin()
        j.append(right.index[k] if abs(u[k] - anchor) <= 30000 else 0)
    frame = pd.DataFrame({"a_target": i, "b_target": j})
    frame = frame[frame.b_target.isin(right.index[eligible(right)])].copy()
    for side in "ab":
        frame[side + "_cue"] = frame[side + "_target"] - 2
    return frame


def verify(frame, m, code, tags, pair):
    # Independently use the parent cohort code on the unmodified files.
    actual = []
    for i, j, a, b in frame.itertuples(index=False, name=None):
        w = m.loc[[i, j, a, b]]
        actual.append((*w.source_name[:2], *w.BUZZ_pres.iloc[2:], *w.BUZZ_pres.iloc[:2]))
    expected = [(*rows, *cue, *y) for _, rows, _, cue, y, _, _ in code["windows"](tags, pair)]
    if actual != expected:
        raise ValueError(f"T-1286 roster or original flags differ on {pair}")


def pairs(m, b, dest, folder, verify_parent):
    if verify_parent:
        code = runpy.run_path(str(HERE.parent / "buzz-side" / "score.py"))
        tags = code["parent"]["source"]["read"](folder, False)
    links = b.groupby("minute_row").apply(lambda z: " ".join(map(str, z.index)))
    windows = []
    print("pair, windows, repaired cues, repaired targets, either, unstable cues,"
          " unstable targets, either, repairs in unstable windows, differing windows -60/0/+60")
    for pair in PAIRS:
        w = pair_windows(m, *pair)
        if verify_parent:
            verify(w, m, code, tags, pair)
        cols = list(w)
        for col in cols:
            w[col + "_events"] = w[col].map(links).fillna("")
        w["pair"] = "/".join(pair)
        g = m.loc[w[cols].to_numpy().ravel()]
        if not g.supported.all():
            raise ValueError("No event series")
        for field, mask in [("changed", g["add"] > 0),
                            ("unstable", (g.possible > 0) & (g.definite == 0))]:
            flags = mask.to_numpy().reshape(-1, 4)
            w[field + "_cue"] = flags[:, 2:].any(axis=1)
            w[field + "_target"] = flags[:, :2].any(axis=1)
            w[field] = flags.any(axis=1)
        for c in ["prior", "count", "next"]:
            different = (g.repaired != (g[c] > 0)).to_numpy().reshape(-1, 4)
            w["diff_" + c] = different.any(axis=1)
        windows.append(w)
    all_pairs = pd.concat(windows)
    for w in windows + [all_pairs]:
        name = w.pair.iloc[0] if w.pair.nunique() == 1 else "all"
        print(name, len(w), *w.loc[:, "changed_cue":"unstable"].sum(),
              (w.changed & w.unstable).sum(), *w.loc[:, "diff_prior":"diff_next"].sum())
    used = m.loc[np.unique(all_pairs[cols])]
    added = used[used["add"] > 0]
    print("distinct cue or target minutes, repaired, repaired near edge",
          len(used), len(added), (added.definite == 0).sum())
    # Published counterexample, T-1286 author's check on T-2964, R row name.
    row = added.index[added.source_name == 32882].item()
    y = b[b.minute_row == row]
    print("R 32882, minute, event rows, offsets ms",
          row, *y.index, *(ms(y.GMTtime) - ms(m.datetime.at[row])))
    all_pairs.to_csv(dest / "pairs.csv", index=False, lineterminator="\n")
    return all_pairs


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--archive", type=Path)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--verify-parent", action="store_true", help="also requires S148M")
    args = p.parse_args()
    dest = args.out.resolve()
    if dest.is_relative_to(HERE.parents[1]):
        p.error("Keep working files outside this repository")
    dest.mkdir(exist_ok=True, parents=True)
    m, _ = minute_files(args.folder, follow_up=True)
    m = reference(m, HERE / "reference.csv")
    events, full = archive(args.archive or args.folder / ARCHIVE, follow_up=True, all_years=True)
    e = events[events.Deploy.str.startswith("sw19_")]
    x = full[full.Deploy.str.startswith("sw19_")]
    m, b = attach(m, e)
    u = native(m, e, b, x, dest)
    w = pairs(m, b, dest, args.folder, args.verify_parent)
    review_counts(m, b, u)
    across_years(events, full)
    review_windows(m, b, w)


if __name__ == "__main__":
    main()
