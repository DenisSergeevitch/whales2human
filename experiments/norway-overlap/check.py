"""Eight-click coincidences on simultaneous Norwegian tags. See plan.md."""
import hashlib
from pathlib import Path
from runpy import run_path
import sys
import warnings

import numpy as np
import rdata

WENSVEEN = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
READER = "756b6254ba2e4805f9bd257f39e5679e1449c4fbd71a71fcb0d2b10320148218"
PAIRS = (("241a", "241b", "field"), ("244a", "245a", "range"),
         ("255b", "255c", "range"), ("259a", "259b", "unknown"),
         ("248a", "248b", "one-whale"))


def bins(frame, tag):
    sub = frame[frame.ind == tag].sort_values("datetime")
    t, x, depth = sub[["datetime", "SL_hrange_min", "depth_first"]].to_numpy(float).T
    if len(t) == 0 or not np.all(np.diff(t) >= 60 - 1e-5):
        raise ValueError(tag)
    delta = np.diff(depth, prepend=np.nan)
    delta[abs(np.diff(t, prepend=t[0]) - 60) > 1e-5] = np.nan
    phase = np.where(np.isfinite(delta), (delta > 10)*1 - (delta < -10)*1, np.nan)
    return t, x, phase


def bounds(a, b):
    """Strict improvement of the running minimum. See T-401."""
    t, x, _ = a
    v, y, _ = b
    k = v.searchsorted(t)
    ok = k < len(v)
    k = k.clip(max=len(v)-1)
    ok &= (v[k] - t <= 90) & (y[k] > 0) & (x > y[k])
    ok &= np.r_[False, (x[:-1] > 0) & (np.diff(x) > 1e-9)]
    return np.where(ok, x-y[k], 0)


def align(a, b):
    t, x, p = a
    v, y, q = b
    k = v.searchsorted(t)
    l, r = (k-1).clip(min=0), k.clip(max=len(v)-1)
    k = np.where(abs(t-v[l]) <= abs(t-v[r]), l, r)
    i = np.flatnonzero(abs(t-v[k]) <= 30)
    j = k[i]
    sep = np.maximum(bounds(a, b)[i], bounds(b, a)[j])
    exposure = np.where((x[i] > 0) | (y[j] > 0), "+", "-")
    exposure[(exposure == "-") & ~np.isfinite(x[i]+y[j])] = "?"
    return t[i], sep, exposure, p[i] == q[j]


def windows(t):
    view = np.lib.stride_tricks.sliding_window_view(t, 8)
    gap = np.diff(view)
    ok = np.all((0.3 <= gap) & (gap <= 2), axis=1)
    return view[ok, 0], gap[ok]


def compare(u, a, b, shift):
    """Return one row per opportunity and the best real-order delay."""
    t, ga = a
    v, gb = b
    v = v + shift
    i = u.searchsorted(t)
    live = (i < len(u)) & (t > u[i.clip(max=len(u)-1)] - 60)
    first = v.searchsorted(t-1)
    count = v.searchsorted(t+1, side="right") - first
    row = np.flatnonzero(live & (count > 0))
    m = np.repeat(row, count[row])
    n = first[m] + np.arange(len(m)) - np.repeat(np.cumsum(count[row])-count[row], count[row])
    ok = np.max(abs(ga[m]-gb[n]), axis=1) <= .005
    rev = np.max(abs(ga[m]-gb[n, ::-1]), axis=1) <= .005
    start = np.cumsum(count[row])-count[row]
    hit = np.logical_or.reduceat(ok, start)
    null = np.logical_or.reduceat(rev, start)
    lag = v[n[ok]]-t[m[ok]]
    order = np.lexsort((lag, abs(lag), m[ok]))
    delay = np.full(len(row), np.nan)
    delay[hit] = lag[order[np.unique(m[ok][order], return_index=True)[1]]]
    return i[row], hit, null, delay


def show(mask, result):
    i, hit, null, delay = result
    keep = mask[i]
    count, correct, reversed_ = (len(np.unique(i[keep & z])) for z in (True, hit, null))
    print(f"bins {mask.sum()} opportunities {count} real/reverse {correct}/{reversed_}",
          f"starts {keep.sum()} real/reverse {hit[keep].sum()}/{null[keep].sum()}", end=" ")
    if correct:
        print("delay q10/50/90", *(f"{d:.4f}" for d in np.percentile(delay[keep & hit], [10,50,90])))
    else:
        print("delay NA")
    return (correct - reversed_) / count if count else None


def load_sources(folder, clicks, root):
    path = folder / "Wensveen.RData"
    if hashlib.sha256(path.read_bytes()).hexdigest() != WENSVEEN:
        raise ValueError("S160W")
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message="Missing constructor for R class.*")
        m = rdata.read_rda(path)["mtab"]
    src = root / "experiments/transit-dive-boundaries/score.py"
    if hashlib.sha256(src.read_text(encoding="utf-8").encode()).hexdigest() != READER:
        raise ValueError("Use T-2960 at the revision in README.md")
    reader = run_path(str(src))
    tab = reader["tables"](folder / "experiment_clean.RData")
    tags = {"sw19_"+k for a, b, _ in PAIRS for k in (a,b)}
    ok, extra = {}, {}
    for k, rows in reader["clicks"](clicks, tags):
        if k not in tab:
            print(k, len(rows), "archive missing")
            continue
        dives, minutes = tab[k]
        dives = dives[dives[:, 0].argsort()]
        reason = reader["screen"](k, rows, dives, minutes)
        bucket = ok
        if reason:
            print(k, len(rows), reason)
            if reason != "missing minutes" or k not in ("sw19_241b", "sw19_248a"):
                continue
            bucket = extra
            sub = m[m.ind == k].sort_values("datetime")
            utc, depth = sub[["datetime","depth_first"]].to_numpy(float).T
            origin = np.median(dives[:, 2] - dives[:, 0])
            if k == "sw19_241b" and abs(origin - 1567071796.0406263) > 1:
                print("secondary origin failed")
                continue
            minutes = np.column_stack((utc - origin, depth, utc))
            reason = reader["screen"](k, rows, dives, minutes)
            if reason:
                print("secondary failed", reason)
                continue
            print("secondary", end=" ")
        origin = np.median(minutes[:, 2] - minutes[:, 0])
        t = np.unique(rows[:, 0])
        starts, gap = windows(t)
        bucket[k] = ((starts+origin, gap), dives)
        print(k, "rows/unique/windows", len(rows), len(t), len(starts), "depth n/med/p90",
              *(f"{z:.3f}" for z in reader["clock"](*rows.T, minutes)))
    return m, ok, extra


def main(folder, clicks, root):
    m, records, extra = load_sources(folder, clicks, root)
    print("Primary")
    cells = survey(m, records, PAIRS, {})
    print("Secondary only: substitute S160W minutes for missing minutes")
    survey(m, records | extra, (PAIRS[0], PAIRS[-1]), cells)


def survey(m, records, pairs, cells):
    for left, right, group in pairs:
        a, b = "sw19_"+left, "sw19_"+right
        x, y = bins(m, a), bins(m, b)
        u, sep, ex, phase = align(x, y)
        print(left, right, group, "simultaneous", len(u), "exposure +/-/?",
              *(sum(ex == k) for k in "+-?"), "max bound km",
              f"{max(bounds(x,y).max(), bounds(y,x).max()):.3f}",
              ">=4", sum(sep >= 4))
        if a not in records or b not in records:
            print("abstain")
            continue
        kinds = np.where(sep >= 4, "separated", "unknown") if group == "range" else np.full(len(u),group)
        wa, dives = records[a]
        wb, _ = records[b]
        for shift in (0, -5, -1, -.11, .11, 1, 5):
            result = compare(u, wa, wb, shift)
            for z in sorted(np.unique(kinds)):
                mask = kinds == z
                print(z, "shift", shift, end=" ")
                show(mask, result)
                if shift:
                    continue
                for s in sorted(np.unique(ex[mask])):
                    for p in (False, True):
                        sub = mask & (ex == s) & (phase == p)
                        if sub.any():
                            print(" exposure",s, "equal-phase",int(p),end=" ")
                            cells[z, s, p] = show(sub, result)
                if z == "field":
                    i, hit, rev, _ = result
                    diffs = []
                    for start, end in dives[:, 2:]:
                        keep = (u[i] < start) | (u[i] >= end)
                        n, h, r = (len(np.unique(i[keep & h])) for h in (True,hit,rev))
                        if n:
                            diffs.append((h-r)/n)
                    print(" delete dive",len(diffs),"of",len(dives),
                          *(f"{v:.5f}" for v in (min(diffs),max(diffs))) if diffs else ())
    for p in (False,True):
        a, b = [cells.get((k, "+", p)) for k in ("field", "separated")]
        print("Exposure equal-phase", int(p), "field minus separated excess",
              f"{a-b:.5f}" if None not in (a,b) else "abstain")
    return cells


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
