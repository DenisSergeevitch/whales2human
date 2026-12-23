"""Independent recount for experiments/w02-later-plan.md (written separately from
w02_later.py: pandas rolling windows, searchsorted shared-click screen, its own
clock offsets). Prints the later-date events and the decisive counts.

Added after review in #876: the four addendum A1 trips on sw103a, read from the
S19A table (RETAG.csv, Focal = 1 as the wearer) with the same pandas code, and
the pooled 18-trip counts, Fisher p and verdict. The first two output blocks are
unchanged.

    python3 -I experiments/w02_later_check.py DIALOGUES.csv RETAG.csv S06_DIR
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.io import loadmat
from scipy.stats import fisher_exact

TAGS = {"sw091a": "2015-04-01", "sw091b": "2015-04-01", "sw097a": "2015-04-07", "sw100a": "2015-04-10",
        "sw100b": "2015-04-10", "sw115b": "2016-04-24", "sw133a": "2016-05-12", "sw133b": "2016-05-12",
        "sw134a": "2016-05-13"}
S19A_TAGS = {"sw103a": "2016-04-12"}  # addendum A1, added to this recount after review in #876


def click_times(frame, ici):
    return {r.row: r.TsTo + np.concatenate([[0], np.cumsum([getattr(r, c) for c in ici[:int(r.nClicks) - 1]])])
            for r in frame.itertuples()}


def shared_click_rows(frame, clicks):
    """Wearer rows with a click within 1 ms of a click of another row on the same tag."""
    bad = set()
    for tag, g in frame.groupby("tag"):
        allc = np.sort(np.concatenate([clicks[r] for r in g.row]))
        for r in g[g.Whale == 1].row:
            own = clicks[r]
            for t in own:
                i = np.searchsorted(allc, t)
                nb = allc[max(0, i - 2):i + 3]
                if np.sum(np.abs(nb - t) <= 0.001) > np.sum(np.abs(own - t) <= 0.001):
                    bad.add(r)
                    break
    return bad


def trips(dates, wearer, bad, s06):
    out = []
    for tag in dates:
        f = next(s06.glob(f"sw1?_{tag[2:]}prh*.mat"))
        d = loadmat(f, squeeze_me=True, variable_names=["p", "fs"])
        fs = float(d["fs"])
        p = pd.Series(np.asarray(d["p"], float))
        p.iloc[0] = p.iloc[1]
        w = 2 * round(0.25 * fs) + 1
        z = p.rolling(w).median().to_numpy()
        deep = np.flatnonzero(z > 10)
        end = deep[-1] + round(60 * fs) + 1
        z = z[:end]
        L5 = round(5 * fs)
        shallow = pd.Series((z <= 10).astype(float))
        vis_start = np.flatnonzero(shallow[::-1].rolling(L5).sum()[::-1].to_numpy() == L5)
        seen = set()
        for r in wearer[wearer.tag == tag].sort_values(["TsTo", "row"]).itertuples():
            k5 = int(np.floor(fs * (r.TsTo + r.span)))
            if k5 >= len(z) or not z[k5] > 10:
                continue
            exc = np.searchsorted(vis_start, k5)
            if exc in seen or r.row in bad:
                continue
            seen.add(exc)
            if k5 + round(1205 * fs) > len(z):
                continue
            away = not np.any((vis_start >= k5) & (vis_start < k5 + round(1200 * fs)))
            spd = (z[round((r.TsTo - 1) * fs)] - z[round((r.TsTo - 6) * fs)]) / 5
            out.append((dates[tag], tag, r.row, r.span < 0.5, spd >= 0.9, away))
    return pd.DataFrame(out, columns=["date", "tag", "row", "fast", "desc", "away"])


def counts(ev):
    f, s = ev[ev.fast], ev[~ev.fast]
    return (f"events {len(ev)} on {ev.date.nunique()} dates; fast {f.away.sum()}/{len(f)} away; "
            f"slower {s.away.sum()}/{len(s)} away; sound correct {(ev.fast == ev.away).sum()}; "
            f"movement correct {(ev.desc == ev.away).sum()}")


def decision(ev):
    """The frozen rule of w02-later-plan.md, recomputed here."""
    f, s = ev[ev.fast], ev[~ev.fast]
    diff = f.away.mean() - s.away.mean()
    correct = (ev.fast == ev.away).mean()
    p = fisher_exact([[f.away.sum(), (~f.away).sum()], [s.away.sum(), (~s.away).sum()]],
                     alternative="greater")[1]
    if diff >= 0.5 and correct >= 0.8 and p <= 0.05:
        v = "HELD"
    elif diff < 0.25 or p > 0.20:
        v = "FAILED"
    else:
        v = "WEAKENED"
    return f"difference {diff:+.3f}; correct {correct:.1%}; Fisher one-sided p {p:.5f}; verdict {v}"


def main():
    dlg, retag, s06 = sys.argv[1], sys.argv[2], Path(sys.argv[3])
    df = pd.read_csv(dlg, encoding="utf-8-sig")
    df["row"] = df.index + 2
    df["tag"] = df.REC.str[:6]
    df = df[df.tag.isin(TAGS)].copy()
    ici = [f"ICI{k}" for k in range(1, 29)]
    clicks = click_times(df, ici)
    wearer = df[(df.Whale == 1) & (df.nClicks >= 5)].copy()
    wearer["span"] = wearer[["ICI1", "ICI2", "ICI3", "ICI4"]].sum(axis=1)

    bad = shared_click_rows(df, clicks)
    # same-date duplicate wearer rows (same n, first four gaps within 3 ms, near the modal offset)
    for x in TAGS:
        for y in TAGS:
            if x >= y or TAGS[x] != TAGS[y]:
                continue
            a, b = df[(df.tag == x) & (df.nClicks >= 5)], df[(df.tag == y) & (df.nClicks >= 5)]
            m = a.merge(b, on="nClicks", suffixes=("_x", "_y"))
            ok = np.ones(len(m), bool)
            for c in ("ICI1", "ICI2", "ICI3", "ICI4"):
                ok &= (m[c + "_x"] - m[c + "_y"]).abs().to_numpy() <= 0.003
            m = m[ok]
            if len(m) < 5:
                continue
            dt = (m.TsTo_y - m.TsTo_x).to_numpy()
            mode = pd.Series(np.floor(dt / 2)).mode().iloc[0] * 2 + 1
            near = dt[np.abs(dt - mode) <= 1]
            if len(near) < 5:
                continue
            off = np.median(near)
            mm = m[(m.Whale_x == 1) & (m.Whale_y == 1) & ((m.TsTo_y - m.TsTo_x - off).abs() <= 2)]
            bad |= set(mm.row_x) | set(mm.row_y)

    ev = trips(TAGS, wearer, bad, s06)
    print(ev.to_string(index=False))
    print(f"RECOUNT {counts(ev)}")

    # Addendum A1 (added after review in #876): sw103a from the S19A table, same code path
    r = pd.read_csv(retag, encoding="utf-8-sig", low_memory=False)
    r["row"] = r.index + 2  # S19A CSV line
    r = r[r.Tag.isin(S19A_TAGS)].copy()
    r["tag"] = r.Tag
    r["Whale"] = (r.Focal == 1).astype(int)
    ici40 = [f"ICI{k}" for k in range(1, 41)]
    w19 = r[(r.Whale == 1) & (r.nClicks >= 5)].copy()
    w19["span"] = w19[["ICI1", "ICI2", "ICI3", "ICI4"]].sum(axis=1)
    ev19 = trips(S19A_TAGS, w19, shared_click_rows(r, click_times(r, ici40)), s06)
    print("\nA1 sw103a (S19A lines):")
    print(ev19.to_string(index=False))
    print(f"RECOUNT A1 sw103a {counts(ev19)}")
    pooled = pd.concat([ev, ev19], ignore_index=True)
    print(f"RECOUNT A1 pooled {counts(pooled)}")
    print(f"RECOUNT A1 pooled {decision(pooled)}")
    print(f"RECOUNT step 1 {decision(ev)}")

if __name__ == "__main__":
    main()
