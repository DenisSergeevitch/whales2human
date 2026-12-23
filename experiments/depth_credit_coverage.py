"""POST HOC checks for experiments/depth-credit-plan.md, added after the review
in #877. Not part of the plan. Written separately: it does not import the scorer
(depth_credit.py) and does not change any earlier output.

C1. The far codas against the other tag's annotation: the predicted time of
    each far bout on the other tag, and that tag's first and last annotation
    and annotated files (S19A `REC`).
C2. Every coda (any credit) at |dz| >= 150 m and >= 15 m: is the predicted
    time inside the other tag's annotated span, or covered (an annotation
    within 30 min before and after)?
C3. A 5 s grid over each pair: hours by depth gap, and the share with both
    tags annotated within 60 s, or both covered, and within covered time
    (time and depth gap are confounded). Depth of the shared views.
C4. 091b before its first dive (probably not yet on its whale), and which far
    codas are usable for the bound.
C5. What supports each clock line, and how far it is extrapolated.
C6. D4 by cue (S19A `REC`): leave one cue out, bootstrap over cues,
    within-cue differences, and how residuals cluster by cue.
C7. Records: every focal coda accounted for, the W02 release flag for sw090b
    that the plan omitted, and where the planned local clock applies.
C8. Sensitivity only, computed after review on these data: a constant
    offset fitted on the calibration views, with a drift allowance, applied
    to the usable far codas over a range of drift bounds and two reference
    times. No bound is adopted from it. It also shows the credit split of the
    calibration views about that offset. No new data is scored.

C3 to C8 cut sw090b at its W02 flag (32,485 s, as in dive.py); C7 shows the
frozen counts with and without it.

    python3 -I experiments/depth_credit_coverage.py --retag RETAG.csv --tags S06_DIR
"""
import argparse
import hashlib
import math
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.io import loadmat
from scipy.ndimage import median_filter

RETAG_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
PRH_SHA = {
    "sw119a": "1b7cfcc18195c63bcd6e800f76269859ed84606be88e7f3a7a2a66c3b5648f48",
    "sw119b": "782295a97a144402a26f8b107704b21247c3b68ade1e96912a7e33f5c5942c4e",
    "sw078a": "d5ddb1935a153bfd8e9d95d2ba59e22f3a9465989e3c7f15a3b68f5ace7a011c",
    "sw078c": "88f7fb43f9a8c70a68f669f66cdd297755e5afd86631bfeb2da7005da54e9704",
    "sw090a": "3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371",
    "sw090b": "277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8",
    "sw091a": "f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e",
    "sw091b": "b7baa5cc481c90b2492d3cb0ade81c56fd33735ef0a8d885e965e5388c059853",
}
PAIRS = [("2014-04-29", "sw119a", "sw119b"), ("2015-03-19", "sw078a", "sw078c"),
         ("2015-03-31", "sw090a", "sw090b"), ("2015-04-01", "sw091a", "sw091b")]
TAGS = [t for _, a, b in PAIRS for t in (a, b)]
FROZEN_RELEASE = {"sw078a": 35600, "sw119a": 33470, "sw119b": 31620}  # as in the plan
W02_RELEASE = dict(FROZEN_RELEASE, sw090b=32485)  # dive.py also flags sw090b
DRIFTS_PPM = (0, 5, 8, 9, 10, 11, 12, 15, 20)  # C8 sensitivity grid, not a declared bound
GAPS = [f"ICI{k}" for k in range(1, 10)]


# ---------------------------------------------------------------- inputs
def load_table(path):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != RETAG_SHA:
        raise SystemExit("retag table checksum mismatch")
    df = pd.read_csv(path, encoding="utf-8-sig", low_memory=False)
    df["line"] = df.index + 2  # CSV line, header = 1
    df = df[df.Tag.isin(TAGS)].copy()
    n = df.nClicks.to_numpy().astype(int)
    for k, c in enumerate(GAPS, start=1):
        v = df[c].to_numpy(float).copy()
        v[n <= k] = 0.0  # compare only the coda's own gaps
        df[c] = v
    df["file"] = df.REC.str.slice(6, 9)
    return {t: df[df.Tag == t].sort_values("TsTo").reset_index(drop=True) for t in TAGS}


def load_pressure(tagdir, tag):
    yy = "14" if tag[2:5] == "119" else "15"
    f = Path(tagdir) / f"sw{yy}_{tag[2:]}prh10.mat"
    if hashlib.sha256(f.read_bytes()).hexdigest() != PRH_SHA[tag]:
        raise SystemExit(f"{f.name}: checksum mismatch")
    d = loadmat(f, squeeze_me=True, variable_names=["p", "fs"])
    return np.asarray(d["p"], float), float(d["fs"])


def depth_track(raw, fs, tag, release):
    p = median_filter(raw, 5, mode="nearest")  # as in the plan
    if tag in release:
        p[int(fs * (release[tag] - 30)):] = np.nan
    return p, fs


def z(track, t):
    p, fs = track
    t = np.atleast_1d(np.asarray(t, float))
    i = np.floor(fs * t).astype(int)
    out = np.full(t.shape, np.nan)
    ok = (i >= 0) & (i < len(p))
    out[ok] = p[i[ok]]
    return out


def nearest_gap(times, t):
    t = np.atleast_1d(t)
    i = np.searchsorted(times, t)
    best = np.full(t.shape, np.inf)
    for k in (i - 1, i):
        ok = (k >= 0) & (k < len(times))
        best[ok] = np.minimum(best[ok], np.abs(times[k[ok]] - t[ok]))
    return best


def covered(times, t, w=1800.0):
    """An annotation within w s before t and within w s after t."""
    t = np.atleast_1d(t)
    i = np.searchsorted(times, t, side="right")
    before = np.where(i > 0, times[np.clip(i - 1, 0, None)], -np.inf)
    j = np.searchsorted(times, t, side="left")
    after = np.where(j < len(times), times[np.clip(j, None, len(times) - 1)], np.inf)
    return (t - before <= w) & (after - t <= w)


# ---------------------------------------------------------------- clock (plan step 1)
def same_rhythm(a, b, tol=0.003):
    """Boolean matrix: same nClicks >= 4 and every gap within tol."""
    na, nb = a.nClicks.to_numpy(int), b.nClicks.to_numpy(int)
    ga, gb = a[GAPS].to_numpy(float), b[GAPS].to_numpy(float)
    m = (na[:, None] == nb[None, :]) & (na[:, None] >= 4)
    m &= np.all(np.abs(ga[:, None, :] - gb[None, :, :]) <= tol, axis=2)
    return m


def fit(t, d):
    b, a = np.polyfit(t, d, 1)
    return a, b


def clock_line(ca, cb, za, zb):
    I, J = np.nonzero(same_rhythm(ca, cb))
    ta, tb = ca.TsTo.to_numpy()[I], cb.TsTo.to_numpy()[J]
    dt = tb - ta
    vals, cnt = np.unique(np.floor(dt / 2.0), return_counts=True)
    centre = (vals[np.argmax(cnt)] + 0.5) * 2.0
    keep = np.abs(dt - centre) <= 1.0
    I, J, ta, tb, dt = I[keep], J[keep], ta[keep], tb[keep], dt[keep]
    dz = np.abs(z(za, ta) - z(zb, tb))
    cand = np.isfinite(dz) & (dz < 15)
    cal = cand.copy()
    a, b = fit(ta[cal], dt[cal])
    cal[cal] = np.abs(dt[cal] - a - b * ta[cal]) <= 0.020
    a, b = fit(ta[cal], dt[cal])
    resid = dt - a - b * ta
    # C8: the same views with a constant offset instead of a line (median, 20 ms cut, once)
    con = cand & (np.abs(dt - np.median(dt[cand])) <= 0.020)
    off = float(np.median(dt[con]))
    return {"a": a, "b": b, "s": float(np.sqrt(np.mean(resid[cal] ** 2))), "I": I, "J": J,
            "ta": ta, "tb": tb, "dt": dt, "dz": dz, "cand": cand, "cal": cal, "resid": resid,
            "con": con, "offset": off, "s0": float(np.sqrt(np.mean((dt[con] - off) ** 2))),
            "t_kept": float(np.mean(ta[con])), "t_all": float(np.mean(ta[cand]))}


def other_time(cl, X, A, t):
    return t + cl["a"] + cl["b"] * t if X == A else (t - cl["a"]) / (1.0 + cl["b"])


# ---------------------------------------------------------------- checks
def frozen_accounting(codas, tracks, clocks):
    """Plan steps 2-3 for every Focal = 1 coda; returns counts and far codas."""
    cnt = {k: 0 for k in ("focal", "fewer than 4 clicks", "gap missing", "credited on both tags", "|dz| < 150 m",
                          "depth missing or after release", "unmatched", "ambiguous", "matched")}
    far, short = [], []
    for date, A, B in PAIRS:
        cl = clocks[A]
        for X, Y in ((A, B), (B, A)):
            cx, cy = codas[X], codas[Y]
            foc = cx[cx.Focal == 1]
            cnt["focal"] += len(foc)
            sr = same_rhythm(foc, cy)
            ty_all = cy.TsTo.to_numpy()
            for k in range(len(foc)):
                row = foc.iloc[k]
                if row.nClicks < 4:
                    cnt["fewer than 4 clicks"] += 1
                    short.append((X, int(row.line), row.TsTo, int(row.nClicks)))
                    continue
                if np.isnan(row[GAPS].to_numpy(float)).any():
                    cnt["gap missing"] += 1
                    continue
                ty = other_time(cl, X, A, row.TsTo)
                zx, zy = z(tracks[X], row.TsTo)[0], z(tracks[Y], ty)[0]
                if not (math.isfinite(zx) and math.isfinite(zy)):
                    cnt["depth missing or after release"] += 1
                    continue
                hit = sr[k] & (np.abs(ty_all - ty) <= 2.0)
                if np.any(cy.Focal.to_numpy()[hit] == 1):
                    cnt["credited on both tags"] += 1
                    continue
                dz = abs(zx - zy)
                if dz < 150:
                    cnt["|dz| < 150 m"] += 1
                    continue
                cnt[["unmatched", "matched", "ambiguous"][min(int(hit.sum()), 2)]] += 1
                far.append({"date": date, "X": X, "Y": Y, "line": int(row.line), "t": row.TsTo, "ty": ty,
                            "zx": zx, "zy": zy, "dz": dz})
    return cnt, far, short


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--retag", required=True)
    ap.add_argument("--tags", required=True)
    a = ap.parse_args()
    codas = load_table(a.retag)
    raw = {t: load_pressure(a.tags, t) for t in TAGS}
    frozen = {t: depth_track(*raw[t], t, FROZEN_RELEASE) for t in TAGS}
    tracks = {t: depth_track(*raw[t], t, W02_RELEASE) for t in TAGS}
    print("inputs: retag and 8 prh checksums match")
    ann = {t: codas[t].TsTo.to_numpy() for t in TAGS}
    clocks, partner = {}, {}
    for date, A, B in PAIRS:
        clocks[A] = clocks[B] = clock_line(codas[A], codas[B], frozen[A], frozen[B])
        partner[A], partner[B] = (A, B), (A, B)

    cnt_frozen, far, short = frozen_accounting(codas, frozen, clocks)
    cnt_w02, far_w02, _ = frozen_accounting(codas, tracks, clocks)

    print("\n## C1 far focal codas (|dz| >= 150 m) against the other tag's annotation")
    print("  bout: codas | caller depth | predicted time on other tag | other depth | other tag annotated (files)")
    bouts = {}
    for f in far:
        bouts.setdefault((f["X"], f["Y"]), []).append(f)
    for (X, Y), fs_ in bouts.items():
        ty = np.array([f["ty"] for f in fs_])
        zx, zy = [f["zx"] for f in fs_], [f["zy"] for f in fs_]
        files = ", ".join(sorted(codas[Y].file.unique()))
        inside = int(np.sum((ty >= ann[Y].min()) & (ty <= ann[Y].max())))
        print(f"  {X} -> {Y}: {len(fs_)} | {min(zx):.0f}-{max(zx):.0f} m | {ty.min():,.0f}-{ty.max():,.0f} s | "
              f"{min(zy):.0f}-{max(zy):.0f} m | {ann[Y].min():,.0f}-{ann[Y].max():,.0f} s (files {files}); "
              f"inside span {inside}")
    print(f"  total {len(far)} far focal codas; inside the other tag's annotated span: "
          f"{sum(ann[f['Y']].min() <= f['ty'] <= ann[f['Y']].max() for f in far)}")

    print("\n## C2 every coda (any credit) by depth gap at its predicted time on the other tag")
    rows = []
    for date, A, B in PAIRS:
        cl = clocks[A]
        for X, Y in ((A, B), (B, A)):
            cx = codas[X]
            ty = other_time(cl, X, A, cx.TsTo.to_numpy())
            dz = np.abs(z(frozen[X], cx.TsTo.to_numpy()) - z(frozen[Y], ty))
            span = (ty >= ann[Y].min()) & (ty <= ann[Y].max())
            rows.append(pd.DataFrame({"dz": dz, "focal": cx.Focal.to_numpy() == 1, "span": span,
                                      "cov": covered(ann[Y], ty), "w300": nearest_gap(ann[Y], ty) <= 300}))
    R = pd.concat(rows)
    R = R[np.isfinite(R.dz)]
    for thr in (150, 15):
        s = R[R.dz >= thr]
        print(f"  |dz| >= {thr} m: {len(s)} codas ({int(s.focal.sum())} focal); inside other tag's span "
              f"{int(s.span.sum())}; covered (annotation within 30 min before and after) {int(s['cov'].sum())}; "
              f"any other-tag coda within 300 s {int(s.w300.sum())}")

    print("\n## C3 5 s grid on the first tag's clock where both depths exist")
    G = []
    for date, A, B in PAIRS:
        cl = clocks[A]
        pa, fsa = tracks[A]
        pb, fsb = tracks[B]
        t0, t1 = max(0.0, other_time(cl, B, A, 0.0)), min(len(pa) / fsa, other_time(cl, B, A, len(pb) / fsb))
        t = np.arange(math.ceil(t0 / 5) * 5, t1, 5.0)
        tb = other_time(cl, A, A, t)
        dz = np.abs(z(tracks[A], t) - z(tracks[B], tb))
        ok = np.isfinite(dz)
        t, tb, dz = t[ok], tb[ok], dz[ok]
        G.append(pd.DataFrame({"dz": dz,
                               "both60": (nearest_gap(ann[A], t) <= 60) & (nearest_gap(ann[B], tb) <= 60),
                               "bothcov": covered(ann[A], t) & covered(ann[B], tb)}))
    G = pd.concat(G)
    for name, m in (("|dz| >= 150 m", G.dz >= 150), ("|dz| 5-150 m", (G.dz >= 5) & (G.dz < 150)),
                    ("|dz| < 5 m", G.dz < 5)):
        g = G[m]
        print(f"  {name}: {len(g) * 5 / 3600:.1f} h; both tags annotated within 60 s {100 * g.both60.mean():.1f}%; "
              f"both covered {100 * g.bothcov.mean():.1f}%")
    print("  within time when both tags are covered (time and depth gap are confounded):")
    for name, m in (("|dz| < 5 m", G.dz < 5), ("|dz| 5-15 m", (G.dz >= 5) & (G.dz < 15)),
                    ("|dz| >= 15 m", G.dz >= 15), ("|dz| >= 150 m", G.dz >= 150)):
        g = G[m & G.bothcov]
        share = f"{100 * g.both60.mean():.1f}%" if len(g) else "n/a"
        print(f"    {name}: covered {len(g) * 5 / 3600:.2f} h; both annotated within 60 s {share}")
    print("  depth of the shared views (mean of the two wearers):")
    for date, A, B in PAIRS:
        cl = clocks[A]
        zm = (z(frozen[A], cl["ta"]) + z(frozen[B], cl["tb"])) / 2
        print(f"    {A}/{B}: {len(zm)} views, median {np.nanmedian(zm):.0f} m, deeper than 100 m "
              f"{100 * np.nanmean(zm > 100):.0f}%, max {np.nanmax(zm):.0f} m")

    print("\n## C4 091b before its first dive (tag probably not yet on its whale); far codas usable for the bound")
    first_dive = {}
    for t in TAGS:
        p, fs = raw[t]
        p = p.copy()
        p[: int(5 * fs)] = np.nan  # start-of-record transient
        first_dive[t] = np.nonzero(p > 2.0)[0][0] / fs
    p, fs = raw["sw091b"]
    seg = p[int(5 * fs): int(first_dive["sw091b"] * fs)]
    print(f"  sw091b raw pressure: first sample {p[0]:.1f} m, back above -1 m by {np.argmax(p > -1) / fs:.1f} s; "
          f"from 5 s to {first_dive['sw091b']:,.0f} s ({(first_dive['sw091b'] - 5) / 60:.0f} min) "
          f"between {seg.min():.1f} and {seg.max():.1f} m")
    longest = 0.0
    for t in TAGS:
        q, fsq = tracks[t]
        sh = np.r_[False, (q < 2.0) & np.isfinite(q), False].astype(int)
        st, en = np.nonzero(np.diff(sh) == 1)[0], np.nonzero(np.diff(sh) == -1)[0]
        valid = np.isfinite(q)
        last = np.nonzero(valid)[0][-1]
        for s_, e_ in zip(st, en):
            if s_ / fsq > first_dive[t] and e_ <= last:  # between dives, not at record end
                longest = max(longest, (e_ - s_) / fsq)
    print(f"  longest interval at < 2 m between dives on any of the eight tags: {longest / 60:.0f} min")
    first = codas["sw091b"].iloc[0]
    print(f"  sw091b first annotation {first.TsTo:,.0f} s at {z(frozen['sw091b'], first.TsTo)[0]:.0f} m")
    unusable = [f for f in far if f["ty"] < first_dive[f["Y"]] or f["t"] < first_dive[f["X"]]]
    for f in unusable:
        print(f"  excluded: {f['X']} line {f['line']} -> {f['Y']} {f['ty']:,.1f} s, before {f['Y']}'s first dive "
              f"at {first_dive[f['Y']]:,.0f} s")
    usable = [f for f in far if f not in unusable]
    print(f"  far focal codas: frozen {len(far)}; usable for the bound {len(usable)} on "
          f"{len({f['date'] for f in usable})} pairs")

    print("\n## C5 what supports each clock line")
    for date, A, B in PAIRS:
        cl = clocks[A]
        tc = cl["ta"][cl["cal"]]
        fa = [f for f in usable + unusable if f["date"] == date]
        line = f"  {A}/{B}: {int(cl['cal'].sum())} views over {tc.max() - tc.min():,.0f} s ({A} {tc.min():,.0f}-" \
               f"{tc.max():,.0f}), slope {cl['b'] * 1e6:+.1f} ppm, rms {1000 * cl['s']:.2f} ms"
        if fa:
            tA = np.array([f["t"] if f["X"] == A else f["ty"] for f in fa])
            dist = np.array([np.min(np.abs(tc - t)) for t in tA])
            shift = (cl["a"] + cl["b"] * tA) - cl["offset"]
            line += f"; far codas {dist.min():,.0f}-{dist.max():,.0f} s from the nearest view, line minus " \
                    f"constant offset {shift.min():+.2f} to {shift.max():+.2f} s"
        print(line)
    cl = clocks["sw078a"]
    cue = codas["sw078a"].REC.to_numpy()[cl["I"]]
    for c in sorted(set(cue[cl["cal"]])):
        m = cl["cal"] & (cue == c)
        if m.sum() >= 3:
            b = np.polyfit(cl["ta"][m], cl["tb"][m] - cl["ta"][m], 1)[0]
            print(f"    cue {c}: {int(m.sum())} views over {np.ptp(cl['ta'][m]):.0f} s, own slope {b * 1e6:+.0f} ppm")

    print("\n## C6 D4 by cue (residuals in ms; A = first tag of the pair)")
    rng = np.random.default_rng(877)
    for date, A, B in PAIRS:
        cl = clocks[A]
        m = cl["cal"]
        r = 1000 * cl["resid"][m]
        fa = codas[A].Focal.to_numpy()[cl["I"][m]] == 1
        fb = codas[B].Focal.to_numpy()[cl["J"][m]] == 1
        ga, gb = fa & ~fb, fb & ~fa
        cue = codas[A].REC.to_numpy()[cl["I"][m]]
        cues = sorted(set(cue))
        diff = r[ga].mean() - r[gb].mean()
        print(f"  {A}/{B}: {A}-credited {int(ga.sum())} (sd {r[ga].std():.2f}), {B}-credited {int(gb.sum())} "
              f"(sd {r[gb].std():.2f}), difference {diff:+.2f}; {len(cues)} cues")
        for c in cues:
            k = cue == c
            if (ga & k).sum() and (gb & k).sum():
                print(f"    within cue {c}: {r[ga & k].mean() - r[gb & k].mean():+.2f} "
                      f"({int((ga & k).sum())} vs {int((gb & k).sum())})")
        loo = {c: r[ga & (cue != c)].mean() - r[gb & (cue != c)].mean() for c in cues
               if (ga & (cue != c)).sum() and (gb & (cue != c)).sum()}
        if loo:
            c_max = max(loo, key=lambda c: abs(loo[c] - diff))
            print(f"    leave one cue out: {min(loo.values()):+.2f} to {max(loo.values()):+.2f}; "
                  f"largest change without {c_max} ({int((cue == c_max).sum())} views, {int((ga & (cue == c_max)).sum())} "
                  f"{A}-credited, mean {r[cue == c_max].mean():+.2f}): {loo[c_max]:+.2f}")
        else:
            print("    leave one cue out: every cue holds all views of one credit group")
        idx = {c: np.nonzero(cue == c)[0] for c in cues}
        boot = []
        for _ in range(10000):
            ii = np.concatenate([idx[c] for c in rng.choice(cues, len(cues))])
            if ga[ii].any() and gb[ii].any():
                boot.append(r[ii][ga[ii]].mean() - r[ii][gb[ii]].mean())
        cm = np.array([r[cue == c].mean() for c in cue])
        print(f"    bootstrap over cues (10,000, 95%): {np.percentile(boot, 2.5):+.2f} to {np.percentile(boot, 97.5):+.2f}; "
              f"per-view rms {np.sqrt(np.mean(r ** 2)):.2f}, of which between cues {np.sqrt(np.mean(cm ** 2)):.2f}, "
              f"within cues {np.sqrt(np.mean((r - cm) ** 2)):.2f}")

    print("\n## C7 records")
    order = ["focal", "fewer than 4 clicks", "gap missing", "credited on both tags", "|dz| < 150 m",
             "depth missing or after release", "unmatched", "ambiguous", "matched"]
    print("  frozen release flags:   " + ", ".join(f"{k} {cnt_frozen[k]}" for k in order))
    print("  plus sw090b W02 flag:   " + ", ".join(f"{k} {cnt_w02[k]}" for k in order))
    print(f"  far codas identical with the sw090b flag: {[f['line'] for f in far] == [f['line'] for f in far_w02]}")
    for X, line, t, n in short:
        print(f"  not scored by the plan's 4-click rule: {X} CSV line {line}, {t:.2f} s, {n} clicks")
    print("  planned local clock (scorer --local: line from calibration views within 30 min, at least 3, "
          "else the pair's line):")
    for f in far:
        A = partner[f["X"]][0]
        cl = clocks[A]
        tA = f["t"] if f["X"] == A else f["ty"]
        n = int(np.sum(cl["cand"] & (np.abs(cl["ta"] - tA) <= 1800)))
        f["local"] = n
    for (X, Y), fs_ in bouts.items():
        ns = sorted({f["local"] for f in fs_})
        print(f"    {X} -> {Y}: {len(fs_)} codas, calibration views within 30 min: {ns}")

    print("\n## C8 SENSITIVITY ONLY, computed after review on these data; no drift bound is adopted from it")
    print("  constant offset = median t_Y - t_X over the calibration views (|dz| < 15 m), dropping views > 20 ms")
    print("  from the median once; tolerance = 20 ms + 3 rms about the offset + D x |t - reference time|;")
    print("  decidable if tau = |dz| / 1550 m/s exceeds the tolerance")
    for date, A, B in PAIRS:
        cl = clocks[A]
        cue = codas[A].REC.to_numpy()[cl["I"]]
        con, cand = cl["con"], cl["cand"]
        r = 1000 * (cl["dt"] - cl["offset"])
        fa = codas[A].Focal.to_numpy()[cl["I"]] == 1
        fb = codas[B].Focal.to_numpy()[cl["J"]] == 1
        ga, gb = cand & fa & ~fb, cand & fb & ~fa
        print(f"  {A}/{B}: offset on {int(con.sum())} of {int(cand.sum())} calibration views, "
              f"{len(set(cue[con]))} of {len(set(cue[cand]))} cues, over {np.ptp(cl['ta'][con]):,.0f} s; "
              f"rms {1000 * cl['s0']:.2f} ms; {A}-credited minus {B}-credited about the offset "
              f"{r[ga].mean() - r[gb].mean():+.2f} ms ({int(ga.sum())} vs {int(gb.sum())})")
    tA, tau = [], []
    for f in usable:
        A = partner[f["X"]][0]
        cl = clocks[A]
        t_a = f["t"] if f["X"] == A else f["t"] - cl["offset"]
        ty = f["t"] + cl["offset"] if f["X"] == A else t_a
        tA.append((A, t_a, f["X"]))
        tau.append(abs(z(tracks[f["X"]], f["t"])[0] - z(tracks[f["Y"]], ty)[0]) / 1550.0)
    print(f"  decidable of {len(usable)} usable far codas, by drift bound D (ppm):")
    for ref, label in (("t_kept", "mean time of the views kept"), ("t_all", "mean time of all calibration views")):
        row = []
        for d in DRIFTS_PPM:
            n = sum(tau[k] > 0.020 + 3 * clocks[A]["s0"] + d * 1e-6 * abs(t - clocks[A][ref])
                    for k, (A, t, _) in enumerate(tA))
            row.append(f"{d}:{n}")
        print(f"    reference = {label}: " + ", ".join(row))
    print(f"  largest fitted slope on the three pairs with calibration views spread over 40 min or more: "
          f"{max(abs(clocks[A]['b']) for _, A, _ in PAIRS if A != 'sw078a') * 1e6:.1f} ppm")

if __name__ == "__main__":
    main()
