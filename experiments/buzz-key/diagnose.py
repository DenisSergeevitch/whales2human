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
    e, x = archive(args.archive or args.folder / ARCHIVE, follow_up=True)
    m, b = attach(m, e)
    native(m, e, b, x, dest)
    pairs(m, b, dest, args.folder, args.verify_parent)


if __name__ == "__main__":
    main()
