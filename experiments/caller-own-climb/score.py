"""Does the wearer's own coda at depth forecast the change of its own vertical velocity over 30 s?

Scorer for experiments/caller-own-climb/plan.md (committed before this file).
Reads the S19A retagged table and S06 v2 prh files through tools/s06.py (default repairs).
Prints counts and scores only; no source rows are written.

    python3 -I experiments/caller-own-climb/score.py --retag RETAG.csv --tags S06_DIR --dev
    python3 -I experiments/caller-own-climb/score.py --retag RETAG.csv --tags S06_DIR --held [--draws 999]
"""
import argparse
import csv
import hashlib
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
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
    "sw16_133bprh13.mat": "83efd20d38baf9c3dd0131ffb616bd80c40177200eba8d43f29887a542768cd3",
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
    "sw133b": "2016-05-12", "sw134a": "2016-05-13",
}
STEP, GAP, CUE, FAST, MIND, SURF = 5, 60.0, 5.0, 0.5, 20.0, 10.0
PLACEBO = (10.0, 15.0)
SEED = 20261225
FEATS = ["depth", "v0", "v1", "pitch", "dpitch", "absroll", "maxd", "tsurf", "ownhist", "heard", "elapsed"]
# Set after the --dev run and committed before the first --held run.
FROZEN_CUE = "C1"


def year(tag):
    n = tag[2:5]
    return "14" if n in ("106", "114", "119") else "16" if n in ("103", "115", "133", "134") else "15"


def load_retag(path):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != RETAG_SHA:
        raise SystemExit("retag table checksum mismatch")
    out = defaultdict(list)
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh):
            tag = r["Tag"]
            if tag not in DEV and tag not in HELD:
                continue
            f = r["Focal"]
            foc = int(float(f)) if f not in ("", "NaN", "nan") else -1
            n = int(float(r["nClicks"]))
            fast = int(n >= 5 and sum(float(r[f"ICI{k}"]) for k in range(1, 5)) < FAST)
            out[tag].append((float(r["TsTo"]), foc, fast))
    for v in out.values():
        v.sort()
    return out


def load_prh(tagdir, tag):
    from scipy.ndimage import median_filter
    cands = sorted(Path(tagdir).glob(f"sw{year(tag)}_{tag[2:]}prh*.mat"))
    if len(cands) != 1:
        return None
    if PRH_SHA.get(cands[0].name) != hashlib.sha256(cands[0].read_bytes()).hexdigest():
        raise SystemExit(f"{cands[0].name}: checksum mismatch")
    d = s06.loadmat(str(cands[0]), squeeze_me=True, variable_names=["p", "pitch", "roll", "fs"])
    fs = float(d["fs"])
    depth = median_filter(np.asarray(d["p"], float), 5, mode="nearest")
    pitch = np.degrees(np.asarray(d["pitch"], float))
    roll = np.asarray(d["roll"], float)
    w = int(60 * fs)
    v = np.nan_to_num(depth[w:] - depth[:-w], nan=-1e9)
    i = int(np.argmax(v))
    sign = 1 if np.nanmean(pitch[i:i + w]) < 0 else -1
    faults = s06.FAULTS.get(f"sw{year(tag)}_{tag[2:]}", [])
    return {"fs": fs, "depth": depth, "pitch": sign * pitch, "roll": roll, "faults": faults,
            "file": cands[0].name, "notes": "; ".join(s06.notes(d))}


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
    """number of values in (lo, hi]"""
    return int(np.searchsorted(arr, hi, "right") - np.searchsorted(arr, lo, "right"))


def sl(fs, a, b):
    """sample indices for times in (a, b]"""
    return slice(int(math.floor(fs * a)) + 1, int(math.floor(fs * b)) + 1)


def surf_index(depth):
    """for each sample, index of the latest sample with depth <= SURF (or 0)"""
    idx = np.where(depth <= SURF, np.arange(len(depth)), 0)
    return np.maximum.accumulate(idx)


def build(tag, date, codas, rec):
    fs, D = rec["fs"], rec["depth"]
    n = len(D)
    last = surf_index(D)
    allt = np.array([c[0] for c in codas])
    own = np.array([c[0] for c in codas if c[1] == 1])
    ownfast = np.array([c[0] for c in codas if c[1] == 1 and c[2] == 1])
    heard = np.array([c[0] for c in codas if c[1] != 1])
    bl = bouts(allt)
    firsts = np.array([a for a, _ in bl])
    pts, skipped, seen = [], Counter(), set()
    dep = lambda u: float(D[int(math.floor(fs * u))])  # noqa: E731
    for (a, b) in bl:
        t = math.floor(a / STEP) * STEP + STEP
        while t <= b + GAP:
            if t in seen:
                t += STEP
                continue
            seen.add(t)
            if count_in(allt, t - GAP, t) == 0:
                t += STEP
                continue
            w = sl(fs, t - 61, t + 33)
            if w.start < 0 or w.stop > n:
                skipped["edge"] += 1
                t += STEP
                continue
            if not (np.isfinite(D[w]).all() and np.isfinite(rec["pitch"][w]).all() and np.isfinite(rec["roll"][w]).all()):
                skipped["missing"] += 1
                t += STEP
                continue
            if dep(t) < MIND:
                skipped["shallow"] += 1
                t += STEP
                continue
            if any(fa < t + 33 and fb > t - 61 for fa, fb in rec["faults"]):
                skipped["fault"] += 1
                t += STEP
                continue
            i = int(math.floor(fs * t))
            v0 = (dep(t - 10) - dep(t)) / 10.0
            vp = (dep(t + 2) - dep(t + 32)) / 30.0
            p_now = float(np.mean(rec["pitch"][sl(fs, t - 2, t)]))
            r2 = rec["roll"][sl(fs, t - 2, t)]
            k = int(np.searchsorted(firsts, t, "right") - 1)
            j = int(last[i])
            pts.append({
                "tag": tag, "date": date, "t": float(t), "y": vp - v0, "vp": vp,
                "depth": dep(t), "v0": v0, "v1": (dep(t - 30) - dep(t - 10)) / 20.0,
                "pitch": p_now, "dpitch": p_now - float(np.mean(rec["pitch"][sl(fs, t - 12, t - 10)])),
                "absroll": abs(math.degrees(math.atan2(np.mean(np.sin(r2)), np.mean(np.cos(r2))))),
                "maxd": float(np.max(D[j:i + 1])), "tsurf": math.log1p((i - j) / fs),
                "ownhist": count_in(own, t - GAP, t - CUE), "heard": count_in(heard, t - GAP, t),
                "elapsed": math.log1p(t - firsts[k]),
                "C1": int(count_in(own, t - CUE, t) > 0), "C2": int(count_in(ownfast, t - CUE, t) > 0),
                "F1": int(count_in(own, t + PLACEBO[0], t + PLACEBO[1]) > 0),
                "F2": int(count_in(ownfast, t + PLACEBO[0], t + PLACEBO[1]) > 0),
                "disputed": int(any(len(heard) and np.min(np.abs(heard - x)) <= 1.0
                                    for x in own[(own > t - CUE) & (own <= t)])),
            })
            t += STEP
    cover = [(a, b + GAP) for a, b in bl]
    return pts, cover, skipped


def fit(X, y, ridge=1e-3):
    mu, sd = X.mean(0), X.std(0)
    sd[sd == 0] = 1
    Z = np.column_stack([np.ones(len(X)), (X - mu) / sd])
    R = ridge * np.eye(Z.shape[1])
    R[0, 0] = 0
    return mu, sd, np.linalg.solve(Z.T @ Z + R, Z.T @ y)


def pred(m, X):
    mu, sd, w = m
    return np.column_stack([np.ones(len(X)), (X - mu) / sd]) @ w


def mat(pts, cue=None, feats=FEATS):
    X = np.array([[p[f] for f in feats] for p in pts], float)
    if cue is not None:
        X = np.column_stack([X, [p[cue] for p in pts]])
    return X


def load_all(a, table):
    codas = load_retag(a.retag)
    pts, cov, recs = [], {}, {}
    for tag in sorted(table):
        c = codas.get(tag, [])
        nown = sum(x[1] == 1 for x in c)
        if nown == 0:
            print(f"{tag}: excluded (no own codas)")
            continue
        rec = load_prh(a.tags, tag)
        if rec is None:
            print(f"{tag}: excluded (no unique prh file)")
            continue
        p, cv, sk = build(tag, table[tag], c, rec)
        pts += p
        cov[tag] = cv
        recs[tag] = c
        print(f"{tag} {table[tag]} {rec['file']} sha256 ok [{rec['notes']}] codas={len(c)} own={nown} "
              f"points={len(p)} C1+={sum(q['C1'] for q in p)} C2+={sum(q['C2'] for q in p)} skipped={dict(sk)}")
    y = [p["y"] for p in pts]
    print(f"total points {len(pts)}; C1+ {sum(p['C1'] for p in pts)}; C2+ {sum(p['C2'] for p in pts)}; "
          f"mean y {np.mean(y):+.4f} m/s, sd {np.std(y):.4f}")
    return pts, cov, recs


def scores(models, pts, cue, feats=FEATS):
    mb, mc = models
    out = {}
    for date in sorted({p["date"] for p in pts}):
        q = [p for p in pts if p["date"] == date]
        y = np.array([p["y"] for p in q])
        c = np.array([p[cue] for p in q])
        rb = y - pred(mb, mat(q, feats=feats))
        out[date] = {"n": len(q), "cue": int(c.sum()), "mb": float(np.mean(rb ** 2)),
                     "mc": float(np.mean((y - pred(mc, mat(q, cue, feats))) ** 2)),
                     "K": float(rb[c == 1].mean() - rb[c == 0].mean()) if 0 < c.sum() < len(c) else math.nan}
    return out


def lodo(pts, cue):
    res = {}
    for date in sorted({p["date"] for p in pts}):
        tr = [p for p in pts if p["date"] != date]
        te = [p for p in pts if p["date"] == date]
        res.update(scores(models(tr, cue), te, cue))
    return res


def models(pts, cue, feats=FEATS):
    y = np.array([p["y"] for p in pts])
    return fit(mat(pts, feats=feats), y), fit(mat(pts, cue, feats), y)


def summary(res, minc=5):
    s = {k: v for k, v in res.items() if v["cue"] >= minc}
    g = [v["mb"] - v["mc"] for v in s.values()]
    k = [v["K"] for v in s.values()]
    return (float(np.mean(g)) if g else math.nan), sum(x > 0 for x in g), len(g), s, (float(np.mean(k)) if k else math.nan)


def show(res, label):
    G, npos, nd, s, K = summary(res)
    for d, v in res.items():
        print(f"  {d}: n={v['n']} cue+={v['cue']} rival={v['mb']:.5f} cue={v['mc']:.5f} "
              f"gain={v['mb'] - v['mc']:+.6f} contrast={v['K']:+.4f} {'scored' if d in s else 'not scored'}")
    print(f"  {label}: equal-date mean gain {G:+.6f} (m/s)^2; positive on {npos}/{nd} scored dates; contrast K {K:+.4f} m/s")
    return G, npos, nd, s, K


def rotate(times, labels, cover, rng):
    L = sum(b - a for a, b in cover)
    if L <= 120 or not len(times):
        return np.asarray(times), np.asarray(labels)
    starts = np.cumsum([0] + [b - a for a, b in cover])
    u, lab = [], []
    for t, l in zip(times, labels):
        for k, (a, b) in enumerate(cover):
            if a <= t <= b:
                u.append(starts[k] + t - a)
                lab.append(l)
                break
    s = rng.uniform(60, L - 60)
    new = []
    for x in (np.array(u) + s) % L:
        k = min(int(np.searchsorted(starts, x, "right") - 1), len(cover) - 1)
        new.append(cover[k][0] + x - starts[k])
    o = np.argsort(new)
    return np.array(new)[o], np.array(lab)[o]


class Tee:
    def __init__(self, *s):
        self.s = s

    def write(self, x):
        for f in self.s:
            f.write(x)

    def flush(self):
        for f in self.s:
            f.flush()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--retag", required=True)
    ap.add_argument("--tags", required=True)
    ap.add_argument("--dev", action="store_true")
    ap.add_argument("--held", action="store_true")
    ap.add_argument("--draws", type=int, default=999)
    ap.add_argument("--out", help="also write the printed output to this file")
    a = ap.parse_args()
    if a.out:
        sys.stdout = Tee(sys.stdout, open(a.out, "w", encoding="utf-8"))

    print("## Development dates")
    dpts, _, _ = load_all(a, DEV)
    print("\n## Development selection (leave one development date out)")
    gains = {}
    for cue in ("C1", "C2"):
        print(f" {cue}")
        gains[cue] = show(lodo(dpts, cue), cue)[0]
    ok = {k: v for k, v in gains.items() if v == v}
    best = max(ok, key=lambda k: ok[k]) if ok else "C1"
    choice = best if ok and ok[best] > 0 else "C1"
    print(f"selection: C1 {gains['C1']:+.6f}, C2 {gains['C2']:+.6f} -> chosen {choice}"
          f"{'' if ok and ok[best] > 0 else ' (default: neither positive)'}")
    mb, mc = models(dpts, choice)
    coef = mc[2][-1] / mc[1][-1]
    print(f"frozen cue model on all {len(dpts)} development points: cue coefficient {coef:+.5f} m/s per cue; "
          "standardized weights " + " ".join(f"{f}={w:+.4f}" for f, w in zip(["const"] + FEATS + [choice], mc[2])))
    if not a.held:
        return
    if FROZEN_CUE is None or FROZEN_CUE != choice:
        raise SystemExit(f"FROZEN_CUE ({FROZEN_CUE}) must be committed as {choice} before the held run")
    cue, sgn = FROZEN_CUE, (1 if coef > 0 else -1)

    print("\n## Held-out dates")
    hpts, hcov, hcod = load_all(a, HELD)
    print(f"\n## Held-out test, frozen development models, cue {cue}")
    res = scores((mb, mc), hpts, cue)
    G, npos, nd, sc, K = show(res, "held")

    print(f"\n## Rotation null ({a.draws} draws; own codas rotated within each tag's covered time)")
    rng = np.random.default_rng(SEED)
    bytag = defaultdict(list)
    for p in hpts:
        bytag[p["tag"]].append(p)
    own0 = {t: (np.array([c[0] for c in hcod[t] if c[1] == 1]),
                np.array([c[2] for c in hcod[t] if c[1] == 1])) for t in bytag}
    saved = [(p[cue], p["ownhist"]) for p in hpts]
    nullG, nullK = [], []
    for _ in range(a.draws):
        for t, q in bytag.items():
            ot, ol = rotate(*own0[t], hcov[t], rng)
            src = ot if cue == "C1" else ot[ol == 1]
            for p in q:
                x = p["t"]
                p[cue] = int(count_in(src, x - CUE, x) > 0)
                p["ownhist"] = count_in(ot, x - GAP, x - CUE)
        r = scores((mb, mc), hpts, cue)
        g = [r[d]["mb"] - r[d]["mc"] for d in sc]
        k = [r[d]["K"] for d in sc]
        nullG.append(float(np.mean(g)) if g else math.nan)
        nullK.append(float(np.nanmean(k)) if k and not all(math.isnan(x) for x in k) else math.nan)
    for p, s in zip(hpts, saved):
        p[cue], p["ownhist"] = s
    nullG, nullK = np.array(nullG), np.array(nullK)
    pval = (1 + int((nullG >= G).sum())) / (1 + len(nullG))
    pK = (1 + int((sgn * nullK >= sgn * K).sum())) / (1 + len(nullK))
    print(f"gain: null mean {np.nanmean(nullG):+.6f} 95th pct {np.nanpercentile(nullG, 95):+.6f} p={pval:.3f}")
    print(f"contrast (one-sided, sign of frozen coefficient {sgn:+d}): null mean {np.nanmean(nullK):+.4f} p={pK:.3f}")

    print("\n## Future placebo (own coda starting in (t+10, t+15]), fitted on development")
    fk = "F1" if cue == "C1" else "F2"
    rf = scores(models(dpts, fk), hpts, fk)
    gf = float(np.mean([rf[d]["mb"] - rf[d]["mc"] for d in sc])) if sc else math.nan
    for d in sc:
        print(f"  {d}: placebo+={rf[d]['cue']} gain={rf[d]['mb'] - rf[d]['mc']:+.6f}")
    print(f"placebo mean gain on scored dates {gf:+.6f} (real {G:+.6f})")

    print("\n## Sensitivities (do not change the verdict)")
    for d in sc:
        g = [sc[k]["mb"] - sc[k]["mc"] for k in sc if k != d]
        print(f"  without {d}: {np.mean(g):+.6f} ({sum(x > 0 for x in g)}/{len(g)})")
    G1, p1, n1, _, K1 = summary(scores((mb, mc), [p for p in hpts if p["tag"] != "sw115b"], cue))
    print(f"  without 115b: {G1:+.6f} ({p1}/{n1}) K {K1:+.4f}")
    f2 = [f for f in FEATS if f != "pitch"]
    G2, p2, n2, _, K2 = summary(scores(models(dpts, cue, f2), hpts, cue, f2))
    print(f"  without absolute pitch: {G2:+.6f} ({p2}/{n2}) K {K2:+.4f}")
    G3, p3, n3, _, K3 = summary(scores((mb, mc), [p for p in hpts if not (p[cue] and p["disputed"])], cue))
    print(f"  drop disputed cue points ({sum(1 for p in hpts if p[cue] and p['disputed'])}): {G3:+.6f} ({p3}/{n3}) K {K3:+.4f}")
    G4, p4, n4, _, K4 = summary(scores((mb, mc), [p for p in hpts if p["depth"] >= 100], cue))
    print(f"  deep only (>=100 m): {G4:+.6f} ({p4}/{n4}) K {K4:+.4f}")
    print("  descriptive mean y (cue vs none) per held date: " + "; ".join(
        f"{d} {np.mean([p['y'] for p in hpts if p['date'] == d and p[cue]] or [math.nan]):+.3f} vs "
        f"{np.mean([p['y'] for p in hpts if p['date'] == d and not p[cue]] or [math.nan]):+.3f}" for d in res))

    print("\n## Verdict (plan rule)")
    if nd < 3:
        v = "INCONCLUSIVE (fewer than 3 scored held dates)"
    elif (G > 0 and npos >= math.ceil(2 * nd / 3) and pval <= 0.05 and gf < G / 2
          and sgn * K > 0 and pK <= 0.05):
        v = "HELD"
    elif G <= 0 or pval > 0.20:
        v = "NOT HELD"
    else:
        v = "INCONCLUSIVE"
    print(v)


if __name__ == "__main__":
    main()
