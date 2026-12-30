"""Does the wearer's own coda forecast its whole-body reorientation over 10 s?

Scorer for experiments/caller-own-reorient/plan.md (committed before this file).
Reads the S19A retagged table and S06 v2 prh files (through tools/s06.py with
the default repair). Writes counts and scores only, no source rows.

    python3 -I experiments/caller-own-reorient/score.py --retag RETAG.csv --tags S06_DIR --dev --out experiments/caller-own-reorient/dev.txt
    python3 -I experiments/caller-own-reorient/score.py --retag RETAG.csv --tags S06_DIR --held --out experiments/caller-own-reorient/held.txt
"""
import argparse
import csv
import hashlib
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import s06  # noqa: E402

RETAG_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
PRH_SHA = {
    "sw14_106aprh10.mat": "22565bea4ff573ea949fd30f37bd0ce32a242f5a995c503c2feaa39929d7460c",
    "sw14_106bprh10.mat": "88b6b45e4ea385677e16b4f85fd9c6f33e454b238437f91028de92d14ac9d8ae",
    "sw14_114aprh10.mat": "f01720a148eed19fbffafa9a29f5d683de84a584b377b4bb96771f73d7bb6d51",
    "sw14_114bprh10.mat": "f0a42b091984a804904e307dec6a76041d9007ec9c511731f23d9bd554a1fee6",
    "sw14_119aprh10.mat": "1b7cfcc18195c63bcd6e800f76269859ed84606be88e7f3a7a2a66c3b5648f48",
    "sw14_119bprh10.mat": "782295a97a144402a26f8b107704b21247c3b68ade1e96912a7e33f5c5942c4e",
    "sw15_061bprh10.mat": "3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861",
    "sw15_078aprh10.mat": "d5ddb1935a153bfd8e9d95d2ba59e22f3a9465989e3c7f15a3b68f5ace7a011c",
    "sw15_078bprh10.mat": "d72d1eebd2433a8ec2594ce3c06d864895f837611302fbe4b8da32d82c13d2ef",
    "sw15_078cprh10.mat": "88f7fb43f9a8c70a68f669f66cdd297755e5afd86631bfeb2da7005da54e9704",
    "sw15_085aprh10.mat": "4eb203ba4c8e54d6a8531677f4bcaae9f7388c2899bfa65f1e012993b87491bc",
    "sw15_090aprh10.mat": "3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371",
    "sw15_090bprh10.mat": "277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8",
    "sw15_091aprh10.mat": "f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e",
    "sw15_091bprh10.mat": "b7baa5cc481c90b2492d3cb0ade81c56fd33735ef0a8d885e965e5388c059853",
    "sw15_097aprh10.mat": "10bc24d323132cfc7db2fbde61b60b9dd98e6ec460ed84d7e96b86cac378aac5",
    "sw15_100aprh10.mat": "7e86b54c24c9d9d19a9d8ab12951967abaf66274f92c1cb2a211cdc46cc46792",
    "sw15_100bprh10.mat": "4d379bf111dc7341e2115b9fc4dc101b877f0358a546630e89f8c696a008467b",
    "sw16_103aprh10.mat": "5a6a8e10032a2e332dacbd10a29df5ffca0023308f6287500fb1381a1717171d",
    "sw16_115bprh10.mat": "e15234d27247d4f55229e7116210c88b654761db105df60cff16fb31ef0fe274",
    "sw16_133aprh10.mat": "06f68cfe256c7cb2e5f8cc4cab128b8bb4d399bf58aebb8ddd2094a639066261",
    "sw16_134aprh13.mat": "c325460e2ad22bbdc32c7c736cf769d5f2fdedbf7959d04efdc71ea652349ed6",
}
DEV = {
    "sw106a": "2014-04-16", "sw106b": "2014-04-16", "sw114a": "2014-04-24", "sw114b": "2014-04-24",
    "sw119a": "2014-04-29", "sw119b": "2014-04-29", "sw061b": "2015-03-02", "sw078a": "2015-03-19",
    "sw078b": "2015-03-19", "sw078c": "2015-03-19", "sw085a": "2015-03-26", "sw090a": "2015-03-31",
    "sw090b": "2015-03-31",
}
HELD = {
    "sw091a": "2015-04-01", "sw091b": "2015-04-01", "sw097a": "2015-04-07", "sw100a": "2015-04-10",
    "sw100b": "2015-04-10", "sw103a": "2016-04-12", "sw115b": "2016-04-24", "sw133a": "2016-05-12",
    "sw134a": "2016-05-13",
}
SKIP_AFTER = {"sw091a": 6432.0, "sw078c": 16346.0}  # record skips (tools/s06.md); drop if t + HOR beyond
STEP, GAP, CUE, HOR, QUIET, T0 = 5, 60.0, 5.0, 10.0, 60.0, 600.0
PLACEBO = (10.0, 15.0)
SEED, LAM = 20261226, 1e-3
FEATS = ["rot0", "rot1", "dyn", "depth", "shallow", "vspeed", "abspitch", "absroll",
         "activity", "heard5", "ownhist", "elapsed", "tagtime"]
# Set after the --dev run and committed with dev.txt before the first --held run.
FROZEN_CUE = "C1"  # dev.txt: neither cue positive, pre-declared default


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load_retag(path, tags):
    if sha(path) != RETAG_SHA:
        raise SystemExit("retag table checksum mismatch")
    out, names = defaultdict(list), defaultdict(Counter)
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh):
            tag = r["Tag"]
            if tag not in tags:
                continue
            f = r["Focal"]
            foc = int(float(f)) if f not in ("", "NaN", "nan") else -1
            n = int(float(r["nClicks"]))
            icis = tuple(round(float(r[f"ICI{k}"]), 4) for k in range(1, min(n, 41))) if n > 1 else ()
            out[tag].append((float(r["TsTo"]), foc, n, icis))
            if foc == 1:
                names[tag][r["Name"]] += 1
    for v in out.values():
        v.sort()
    return out, names


def prh_path(tagdir, tag):
    yy = "14" if tag[2:5] in ("106", "114", "119") else "16" if tag[2:5] in ("103", "115", "133", "134") else "15"
    cands = sorted(Path(tagdir).glob(f"sw{yy}_{tag[2:]}prh*.mat"))
    if len(cands) != 1:
        return None
    if PRH_SHA.get(cands[0].name) != sha(cands[0]):
        raise SystemExit(f"{cands[0].name}: checksum mismatch")
    return cands[0]


def load_prh(path):
    from scipy.ndimage import median_filter
    d = s06.loadmat(str(path), squeeze_me=True, variable_names=["p", "A", "M", "pitch", "roll", "fs"])
    fs = float(d["fs"])
    p = np.asarray(d["p"], float).ravel().copy()
    n = len(p)
    A = np.asarray(d["A"], float).reshape(-1, 3)[:n]
    M = np.asarray(d["M"], float).reshape(-1, 3)[:n]
    pitch = np.degrees(np.asarray(d["pitch"], float).ravel()[:n])
    roll = np.asarray(d["roll"], float).ravel()[:n]
    depth = np.roll(median_filter(p, 5, mode="nearest"), 2)  # causal 5-point median, as T-1938
    depth[:4] = np.nan
    return {"fs": fs, "n": n, "A": A, "M": M, "depth": depth, "pitch": pitch, "roll": roll,
            "notes": s06.notes(d)}


def sl(fs, a, b):
    """sample indices for times in (a, b] (T-1938 convention)"""
    return slice(int(math.floor(fs * a)) + 1, int(math.floor(fs * b)) + 1)


def frame(rec, u):
    w = sl(rec["fs"], u - 1, u)
    g, m = rec["A"][w].mean(0), rec["M"][w].mean(0)
    gn = np.linalg.norm(g)
    if not (np.isfinite(g).all() and np.isfinite(m).all()) or gn == 0:
        return None
    z = g / gn
    y = np.cross(z, m)
    yn = np.linalg.norm(y)
    if yn == 0:
        return None
    y = y / yn
    x = np.cross(y, z)
    return np.column_stack([x, y, z])


def angle(W1, W2):
    c = (np.trace(W2.T @ W1) - 1.0) / 2.0
    return math.degrees(math.acos(min(1.0, max(-1.0, c))))


def bouts(times):
    out, s, last = [], None, None
    for t in times:
        if last is None or t - last > GAP:
            if s is not None:
                out.append((s, last))
            s = t
        last = t
    if s is not None:
        out.append((s, last))
    return out


def count_in(arr, lo, hi):
    return int(np.searchsorted(arr, hi, "right") - np.searchsorted(arr, lo, "right"))


def onsets(own):
    """own coda starts with no own coda start in the QUIET s before"""
    own = np.sort(own)
    keep = [own[i] for i in range(len(own)) if i == 0 or own[i] - own[i - 1] > QUIET]
    return np.array(keep)


def cue_cols(own, t):
    on = onsets(own)
    return {
        "C1": int(count_in(own, t - CUE, t) > 0), "C3": int(count_in(on, t - CUE, t) > 0),
        "F1": int(count_in(own, t + PLACEBO[0], t + PLACEBO[1]) > 0),
        "F3": int(count_in(on, t + PLACEBO[0], t + PLACEBO[1]) > 0),
    }


def build(tag, date, codas, rec, skipped):
    fs, n = rec["fs"], rec["n"]
    allt = np.array([c[0] for c in codas])
    own = np.array([c[0] for c in codas if c[1] == 1])
    heard = np.array([c[0] for c in codas if c[1] != 1])
    bl = bouts(allt)
    firsts = np.array([a for a, _ in bl])
    pts, seen = [], set()
    for (a, b) in bl:
        t = math.floor(a / STEP) * STEP + STEP
        while t <= b + GAP:
            if t in seen or count_in(allt, t - GAP, t) == 0:
                t += STEP
                continue
            seen.add(t)
            t0 = t
            t += STEP
            if t0 < T0:
                skipped["first10min"] += 1
                continue
            if tag in SKIP_AFTER and t0 + HOR > SKIP_AFTER[tag]:
                skipped["clockskip"] += 1
                continue
            w = sl(fs, t0 - 21, t0 + HOR)
            if w.start < 4 or w.stop > n:
                skipped["edge"] += 1
                continue
            ok = all(np.isfinite(rec[k][w]).all() for k in ("A", "M", "depth", "pitch", "roll"))
            Ws = {u: frame(rec, u) for u in (t0 - 20, t0 - 10, t0, t0 + HOR)} if ok else {}
            if not ok or any(v is None for v in Ws.values()):
                skipped["missing"] += 1
                continue
            i, i5 = int(math.floor(fs * t0)), int(math.floor(fs * (t0 - 5)))
            k = int(np.searchsorted(firsts, t0, "right") - 1)
            r2 = rec["roll"][sl(fs, t0 - 2, t0)]
            pt = {
                "tag": tag, "date": date, "t": float(t0),
                "y": angle(Ws[t0], Ws[t0 + HOR]),
                "rot0": angle(Ws[t0 - 10], Ws[t0]), "rot1": angle(Ws[t0 - 20], Ws[t0 - 10]),
                "dyn": float(np.std(np.linalg.norm(rec["A"][sl(fs, t0 - 10, t0)], axis=1))),
                "depth": float(rec["depth"][i]), "shallow": int(rec["depth"][i] < 10.0),
                "vspeed": float((rec["depth"][i] - rec["depth"][i5]) / 5.0),
                "abspitch": abs(float(np.mean(rec["pitch"][sl(fs, t0 - 2, t0)]))),
                "absroll": abs(math.degrees(math.atan2(np.mean(np.sin(r2)), np.mean(np.cos(r2))))),
                "nheard60": count_in(heard, t0 - GAP, t0), "heard5": count_in(heard, t0 - CUE, t0),
                "ownhist": count_in(own, t0 - GAP, t0 - CUE),
                "elapsed": math.log1p(t0 - firsts[k]), "tagtime": math.log(t0),
            }
            pt["activity"] = pt["nheard60"] + count_in(own, t0 - GAP, t0)
            pt.update(cue_cols(own, t0))
            pts.append(pt)
    cover = [(a, b + GAP) for a, b in bl]
    return pts, own, cover


def mat(pts, cols):
    return np.array([[p[c] for c in cols] for p in pts], float)


def fit(pts, cols):
    X = mat(pts, cols)
    y = np.array([p["y"] for p in pts])
    mu, sd = X.mean(0), X.std(0)
    sd[sd == 0] = 1.0
    Z = np.column_stack([np.ones(len(X)), (X - mu) / sd])
    pen = LAM * np.eye(Z.shape[1])
    pen[0, 0] = 0.0
    beta = np.linalg.solve(Z.T @ Z + pen, Z.T @ y)
    return {"cols": cols, "mu": mu, "sd": sd, "beta": beta}


def predict(m, X):
    return np.column_stack([np.ones(len(X)), (X - m["mu"]) / m["sd"]]) @ m["beta"]


def mse(y, yhat):
    return float(np.mean((y - yhat) ** 2))


def by_date(pts):
    d = defaultdict(list)
    for p in pts:
        d[p["date"]].append(p)
    return dict(sorted(d.items()))


def date_scores(models, pts, cue, Xr=None, Xc=None, min_cue=5):
    """per-date gain and level-free contrast; Xr/Xc may be given (null draws)"""
    rival, full = models
    y = np.array([p["y"] for p in pts])
    Xr = mat(pts, FEATS) if Xr is None else Xr
    Xc = np.column_stack([Xr, [p[cue] for p in pts]]) if Xc is None else Xc
    er, ec = y - predict(rival, Xr), y - predict(full, Xc)
    c = Xc[:, -1] > 0
    out = {}
    dates = np.array([p["date"] for p in pts])
    for d in sorted(set(dates)):
        s = dates == d
        if (c & s).sum() < min_cue:
            continue
        gain = float(np.mean(er[s] ** 2) - np.mean(ec[s] ** 2))
        contrast = float(er[s & c].mean() - er[s & ~c].mean()) if (s & ~c).any() else float("nan")
        out[d] = (gain, contrast, int(s.sum()), int((c & s).sum()))
    return out


def summary(sc):
    if not sc:
        return float("nan"), float("nan"), 0, 0
    g = [v[0] for v in sc.values()]
    k = [v[1] for v in sc.values()]
    return float(np.mean(g)), float(np.nanmean(k)), sum(x > 0 for x in g), len(g)


def load_split(args, tagmap, log):
    codas, names = load_retag(args.retag, tagmap)
    pts, own, cover = [], {}, {}
    skipped = Counter()
    for tag in sorted(tagmap):
        if tag not in codas or not any(c[1] == 1 for c in codas[tag]):
            log(f"  {tag}: no own coda, left out")
            continue
        path = prh_path(args.tags, tag)
        if path is None:
            log(f"  {tag}: no unique prh file, left out")
            continue
        rec = load_prh(path)
        p, o, cv = build(tag, tagmap[tag], codas[tag], rec, skipped)
        log(f"  {tag} {tagmap[tag]} {path.name} sha ok; points {len(p)}, own codas {len(o)}; "
            f"s06: {rec['notes'].strip() if isinstance(rec['notes'], str) else rec['notes']}")
        pts += p
        own[tag], cover[tag] = o, cv
    log(f"  abstentions: {dict(sorted(skipped.items()))}")
    return pts, own, cover, codas, names


def lodo(pts, cue):
    res = {}
    for d, test in by_date(pts).items():
        train = [p for p in pts if p["date"] != d]
        models = (fit(train, FEATS), fit(train, FEATS + [cue]))
        sc = date_scores(models, test, cue)
        if d in sc:
            res[d] = sc[d]
    return res


def run_dev(args, log):
    log("caller-own-reorient: development run (development dates only)")
    pts, own, cover, codas, names = load_split(args, DEV, log)
    for d, ps in by_date(pts).items():
        log(f"  {d}: points {len(ps)}, C1 {sum(p['C1'] for p in ps)}, C3 {sum(p['C3'] for p in ps)}, "
            f"mean Y {np.mean([p['y'] for p in ps]):.2f} deg")
    means = {}
    for cue in ("C1", "C3"):
        res = lodo(pts, cue)
        g, k, pos, nd = summary(res)
        means[cue] = g
        log(f"  {cue} leave-one-date-out: mean gain {g:+.3f} deg^2 on {pos}/{nd} dates; mean contrast {k:+.2f} deg")
        for d, v in res.items():
            log(f"    {d}: gain {v[0]:+.3f}, contrast {v[1]:+.2f}, points {v[2]}, cue {v[3]}")
    ok = {c: g for c, g in means.items() if np.isfinite(g) and g > 0}
    frozen = max(ok, key=ok.get) if ok else "C1"
    log(f"  FROZEN cue: {frozen}" + ("" if ok else " (default; development did not support either)"))
    full = fit(pts, FEATS + [frozen])
    log("  cue model on all development points, standardised coefficients:")
    for c, b in zip(["const"] + full["cols"], full["beta"]):
        log(f"    {c:9s} {b:+.4f}")


def shifted_own(own, cover, rng):
    segs = sorted(cover)
    merged = []
    for a, b in segs:
        if merged and a <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], b)
        else:
            merged.append([a, b])
    lens = np.array([b - a for a, b in merged])
    cum = np.concatenate([[0], np.cumsum(lens)])
    L = cum[-1]
    pos = []
    for t in own:
        j = next((j for j, (a, b) in enumerate(merged) if a < t <= b), None)
        if j is None:
            continue
        pos.append(cum[j] + t - merged[j][0])
    pos = (np.array(pos) + rng.uniform(0, L)) % L
    j = np.searchsorted(cum, pos, "right") - 1
    j = np.clip(j, 0, len(merged) - 1)
    return np.sort(np.array([merged[k][0] + (q - cum[k]) for k, q in zip(j, pos)]))


def double_credit(codas, pairs):
    """own codas on one tag of a pair matching an own coda on the other tag (same click count,
    all ICIs within 2 ms) at the pair's median offset +-5 s; returns {tag: set of times}"""
    out = defaultdict(set)
    for a, b in pairs:
        oa = [c for c in codas.get(a, []) if c[1] == 1 and c[2] >= 3]
        ob = [c for c in codas.get(b, []) if c[1] == 1 and c[2] >= 3]
        cand = []
        for x in oa:
            for z in ob:
                if x[2] == z[2] and max(abs(u - v) for u, v in zip(x[3], z[3])) < 0.002:
                    cand.append((x[0], z[0], z[0] - x[0]))
        if not cand:
            continue
        off = float(np.median([c[2] for c in cand]))
        for ta, tb, dlt in cand:
            if abs(dlt - off) <= 5.0:
                out[a].add(ta)
                out[b].add(tb)
    return out


def run_held(args, log):
    if FROZEN_CUE is None:
        raise SystemExit("set FROZEN_CUE from dev.txt and commit before the later-date run")
    cue, fcue = FROZEN_CUE, "F" + FROZEN_CUE[1:]
    log(f"caller-own-reorient: later-date run, frozen cue {cue}, placebo {fcue}")
    dpts, _, _, dcodas, dnames = load_split(args, DEV, log)
    rival, full = fit(dpts, FEATS), fit(dpts, FEATS + [cue])
    plac = fit(dpts, FEATS + [fcue])
    hpts, own, cover, codas, names = load_split(args, HELD, log)
    log("  pre-scoring checks (no model yet):")
    for d, ps in by_date(hpts).items():
        ys = np.array([p["y"] for p in ps])
        log(f"    {d}: points {len(ps)}, {cue} points {sum(p[cue] for p in ps)}, "
            f"tags {sorted(set(p['tag'] for p in ps))}, share Y>30 deg {np.mean(ys > 30):.3f}, "
            f"depth<10 m {np.mean([p['shallow'] for p in ps]):.2f}")
    dc = double_credit(codas, [("sw091a", "sw091b"), ("sw100a", "sw100b")])
    ndc = sum(len(v) for v in dc.values())
    log(f"    own codas credited on both tags of a later pair (shape + median offset): {ndc} "
        f"{ {k: len(v) for k, v in dc.items()} }")

    sc = date_scores((rival, full), hpts, cue)
    g, k, pos, nd = summary(sc)
    log(f"  RESULT gain {g:+.3f} deg^2 on {pos}/{nd} scored dates; level-free contrast {k:+.3f} deg")
    for d, v in sc.items():
        log(f"    {d}: gain {v[0]:+.3f}, contrast {v[1]:+.2f}, points {v[2]}, cue {v[3]}")
    psc = date_scores((rival, plac), hpts, fcue, min_cue=0)
    psc = {d: psc[d] for d in sc if d in psc}
    pg = summary(psc)[0]
    log(f"  placebo ({fcue}) gain on the same dates {pg:+.3f} deg^2 (half real = {g / 2:+.3f})")

    rng = np.random.default_rng(SEED)
    order = list(range(len(hpts)))
    Xr0 = mat(hpts, FEATS)
    ia, io = FEATS.index("activity"), FEATS.index("ownhist")
    nulls = []
    for _ in range(args.draws):
        Xr = Xr0.copy()
        cc = np.zeros(len(hpts))
        newown = {t: shifted_own(own[t], cover[t], rng) for t in own}
        for j in order:
            p = hpts[j]
            o = newown[p["tag"]]
            Xr[j, io] = count_in(o, p["t"] - GAP, p["t"] - CUE)
            Xr[j, ia] = p["nheard60"] + count_in(o, p["t"] - GAP, p["t"])
            cc[j] = cue_cols(o, p["t"])[cue]
        s = date_scores((rival, full), hpts, cue, Xr=Xr, Xc=np.column_stack([Xr, cc]))
        s = {d: v for d, v in s.items()}
        nulls.append(summary(s)[:2] if s else (float("nan"), float("nan")))
    ng = np.array([x[0] for x in nulls])
    nk = np.array([x[1] for x in nulls])
    vg, vk = ng[np.isfinite(ng)], nk[np.isfinite(nk)]
    pgain = (1 + np.sum(vg >= g)) / (1 + len(vg))
    pcon = (1 + np.sum(vk >= k)) / (1 + len(vk))
    log(f"  rotation null ({args.draws} draws, {len(vg)} usable): gain mean {vg.mean():+.3f}, 95th {np.percentile(vg, 95):+.3f}, p {pgain:.3f}")
    log(f"  rotation null contrast: mean {vk.mean():+.3f}, 95th {np.percentile(vk, 95):+.3f}, p {pcon:.3f}")

    c1 = nd >= 3
    c2 = g > 0 and pos >= math.ceil(2 * nd / 3)
    c3, c4 = pgain <= 0.05, (k > 0 and pcon <= 0.05)
    c5 = pg < g / 2
    log(f"  conditions: dates>=3 {c1}; gain>0 & >=2/3 {c2}; gain p<=.05 {c3}; contrast>0 & p<=.05 {c4}; placebo<half {c5}")
    if nd < 3:
        verdict = "INCONCLUSIVE (too few dates)"
    elif all([c1, c2, c3, c4, c5]):
        verdict = "HELD"
    elif g <= 0 or pgain > 0.20:
        verdict = "NOT HELD"
    else:
        verdict = "INCONCLUSIVE"
    log(f"  VERDICT (plan rule): {verdict}")

    log("  sensitivities (do not change the verdict):")
    for d in sc:
        rest = {x: v for x, v in sc.items() if x != d}
        log(f"    without {d}: mean gain {summary(rest)[0]:+.3f}, contrast {summary(rest)[1]:+.3f}")
    best = {}
    for p in hpts:
        best.setdefault(p["date"], Counter())[p["tag"]] += 1
    keep = {d: c.most_common(1)[0][0] for d, c in best.items()}
    s1 = date_scores((rival, full), [p for p in hpts if keep[p["date"]] == p["tag"]], cue)
    log(f"    one tag per date {keep}: gain {summary(s1)[0]:+.3f} on {summary(s1)[2]}/{summary(s1)[3]}, contrast {summary(s1)[1]:+.3f}")
    devn = set().union(*[set(v) for v in dnames.values()])
    rep = sorted(t for t in names if set(names[t]) & devn)
    s2 = date_scores((rival, full), [p for p in hpts if p["tag"] not in rep], cue)
    log(f"    drop later tags whose whale also wears a dev tag {rep}: gain {summary(s2)[0]:+.3f} on {summary(s2)[2]}/{summary(s2)[3]}, contrast {summary(s2)[1]:+.3f}")
    disp = []
    for p in hpts:
        if not p[cue]:
            disp.append(p)
            continue
        cs = codas[p["tag"]]
        heard = [c[0] for c in cs if c[1] != 1]
        mine = [c[0] for c in cs if c[1] == 1 and p["t"] - CUE < c[0] <= p["t"]]
        if not any(abs(h - m) <= 1.0 for m in mine for h in heard):
            disp.append(p)
    s3 = date_scores((rival, full), disp, cue)
    log(f"    drop cue points with a heard coda within 1 s of the cue coda ({len(hpts) - len(disp)} dropped): gain {summary(s3)[0]:+.3f} on {summary(s3)[2]}/{summary(s3)[3]}, contrast {summary(s3)[1]:+.3f}")
    s4 = date_scores((rival, full), [p for p in hpts if not (p[cue] and any(
        p["t"] - CUE < x <= p["t"] for x in dc.get(p["tag"], ())))], cue)
    log(f"    drop cue points whose cue coda is double-credited: gain {summary(s4)[0]:+.3f} on {summary(s4)[2]}/{summary(s4)[3]}")
    for lab, f in (("depth < 10 m", lambda p: p["shallow"] == 1), ("depth >= 10 m", lambda p: p["shallow"] == 0)):
        s5 = date_scores((rival, full), [p for p in hpts if f(p)], cue)
        log(f"    {lab}: gain {summary(s5)[0]:+.3f} on {summary(s5)[2]}/{summary(s5)[3]}, contrast {summary(s5)[1]:+.3f}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--retag", required=True)
    ap.add_argument("--tags", required=True)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--dev", action="store_true")
    g.add_argument("--held", action="store_true")
    ap.add_argument("--draws", type=int, default=999)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    lines = []

    def log(s):
        print(s)
        lines.append(s)

    (run_dev if args.dev else run_held)(args, log)
    Path(args.out).write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
