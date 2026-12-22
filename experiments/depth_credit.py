"""Do the depth sensors confirm which tagged whale made a coda?

Scorer for experiments/depth-credit-plan.md. Reads the S19A retagged table and
S06 v2 prh files for four clock-aligned tag pairs. Prints counts, per-candidate
locators (tag, CSV row, time) and the frozen verdict. Writes no source rows.

    python3 -I experiments/depth_credit.py --test
    python3 -I experiments/depth_credit.py --retag RETAG.csv --tags S06_DIR [--list]
    sensitivities: --dz 75 | --dz 300 | --c 1500 | --tol 0.002 | --tol 0.005 | --local
"""
import argparse
import csv
import hashlib
import math
from collections import defaultdict
from pathlib import Path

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
RELEASE = {"sw078a": 35600, "sw119a": 33470, "sw119b": 31620}  # W02 suspected release, file seconds
CAL_DZ = 15.0      # calibration views: |dz| below this
CAL_RESID = 0.020  # drop calibration views with residual above this, refit once
WIN = 2.0          # search half-width, s
DECOYS = (-20.0, -10.0, 10.0, 20.0)
MIN_CLICKS = 4


# ---------------------------------------------------------------- inputs
def load_retag(path, tags):
    data = Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest() != RETAG_SHA:
        raise SystemExit("retag table checksum mismatch")
    out = defaultdict(list)
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for i, r in enumerate(csv.DictReader(fh), start=2):  # CSV line number, header = 1
            if r["Tag"] not in tags:
                continue
            n = int(float(r["nClicks"]))
            ici = []
            for k in range(1, min(n, 10)):
                v = r.get(f"ICI{k}", "")
                ici.append(float(v) if v not in ("", "NaN", "nan") else math.nan)
            foc = r["Focal"]
            out[r["Tag"]].append({"row": i, "t": float(r["TsTo"]), "n": n, "ici": ici,
                                  "focal": int(float(foc)) if foc not in ("", "NaN", "nan") else -1})
    for v in out.values():
        v.sort(key=lambda c: c["t"])
    return out


def load_depth(tagdir, tag):
    import numpy as np
    from scipy.io import loadmat
    from scipy.ndimage import median_filter
    yy = "14" if tag[2:5] == "119" else "15"
    f = Path(tagdir) / f"sw{yy}_{tag[2:]}prh10.mat"
    if hashlib.sha256(f.read_bytes()).hexdigest() != PRH_SHA[tag]:
        raise SystemExit(f"{f.name}: checksum mismatch")
    d = loadmat(f, squeeze_me=True, variable_names=["p", "fs"])
    fs = float(d["fs"])
    p = median_filter(np.asarray(d["p"], float), 5, mode="nearest")
    if tag in RELEASE:
        p[int(fs * (RELEASE[tag] - 30)):] = np.nan
    return {"fs": fs, "p": p}


def depth_at(rec, t):
    i = math.floor(rec["fs"] * t)
    if i < 0 or i >= len(rec["p"]):
        return math.nan
    return float(rec["p"][i])


# ---------------------------------------------------------------- core
def same(a, b, tol):
    if a["n"] != b["n"] or a["n"] < MIN_CLICKS:
        return False
    if any(math.isnan(x) or math.isnan(y) for x, y in zip(a["ici"], b["ici"])):
        return False
    return all(abs(x - y) <= tol for x, y in zip(a["ici"], b["ici"]))


def fit_line(pts):
    """Least squares dt = a + b t; returns a, b, rms."""
    n = len(pts)
    mt = sum(t for t, _ in pts) / n
    md = sum(d for _, d in pts) / n
    sxx = sum((t - mt) ** 2 for t, _ in pts)
    b = sum((t - mt) * (d - md) for t, d in pts) / sxx if sxx > 0 else 0.0
    a = md - b * mt
    rms = math.sqrt(sum((d - a - b * t) ** 2 for t, d in pts) / n)
    return a, b, rms


def clock(views, deps, A, B, local=None):
    """Calibration line t_B - t_A = a + b t_A from small-|dz| shared views.
    With local=(t, half), use only views within half seconds of t (>= 3 needed)."""
    pts = []
    for va, vb in views:
        dz = depth_at(deps[A], va["t"]) - depth_at(deps[B], vb["t"])
        if math.isfinite(dz) and abs(dz) < CAL_DZ:
            if local is None or abs(va["t"] - local[0]) <= local[1]:
                pts.append((va["t"], vb["t"] - va["t"]))
    if len(pts) < 3:
        return None
    a, b, _ = fit_line(pts)
    kept = [(t, d) for t, d in pts if abs(d - a - b * t) <= CAL_RESID]
    if len(kept) < 3:
        return None
    a, b, rms = fit_line(kept)
    return {"a": a, "b": b, "s": rms, "n": len(kept), "times": sorted(t for t, _ in kept)}


def shared_views(ca, cb, tol):
    import numpy as np
    pairs = [(a, b) for a in ca for b in cb if same(a, b, tol)]
    if not pairs:
        return []
    dts = np.array([b["t"] - a["t"] for a, b in pairs])
    bins = np.floor(dts / 2.0)
    vals, cnt = np.unique(bins, return_counts=True)
    centre = (vals[np.argmax(cnt)] + 0.5) * 2.0
    return [p for p, d in zip(pairs, dts) if abs(d - centre) <= 1.0]


def score_pair(codas, deps, date, A, B, dzmin, c, tol, local):
    """Return candidate records for both credit directions of one pair."""
    views = shared_views(codas[A], codas[B], tol)
    cal = clock(views, deps, A, B)
    out, excl = [], defaultdict(int)
    if cal is None:
        excl["no clock line"] += 1
        return out, excl, None, []

    def pred(src, t, cl):  # predicted time on the other tag's clock
        if src == A:
            return t + cl["a"] + cl["b"] * t
        return (t - cl["a"]) / (1.0 + cl["b"])

    both = []
    for X, Y in ((A, B), (B, A)):
        for cx in codas[X]:
            if cx["focal"] != 1 or cx["n"] < MIN_CLICKS or any(math.isnan(v) for v in cx["ici"]):
                continue
            cl = cal
            if local:
                tA = cx["t"] if X == A else pred(X, cx["t"], cal)
                cl = clock(views, deps, A, B, (tA, 1800.0)) or cal
            ty = pred(X, cx["t"], cl)
            zx, zy = depth_at(deps[X], cx["t"]), depth_at(deps[Y], ty)
            if not (math.isfinite(zx) and math.isfinite(zy)):
                excl["depth missing or after release"] += 1
                continue
            dz = abs(zx - zy)
            hits = [cy for cy in codas[Y] if abs(cy["t"] - ty) <= WIN and same(cx, cy, tol)]
            if any(h["focal"] == 1 for h in hits):
                if dz >= dzmin and len(hits) == 1:
                    both.append({"X": X, "Y": Y, "row": cx["row"], "t": cx["t"], "dz": dz,
                                 "lag": hits[0]["t"] - ty, "tau": dz / c})
                excl["credited on both tags"] += 1
                continue
            if dz < dzmin:
                excl[f"|dz| < {dzmin:g} m"] += 1
                continue
            if len(hits) == 0:
                excl["unmatched"] += 1
                continue
            if len(hits) > 1:
                excl["ambiguous"] += 1
                continue
            lag = hits[0]["t"] - ty
            tau = dz / c
            eps = 0.020 + 3 * cl["s"]
            cls = "consistent" if lag >= tau - eps else "reversed" if lag <= -tau + eps else "neither"
            dec = sum(1 for sh in DECOYS
                      if any(abs(cy["t"] - ty - sh) <= WIN and same(cx, cy, tol) for cy in codas[Y]))
            tA = cx["t"] if X == A else ty
            near = min(abs(tA - t) for t in cal["times"])
            out.append({"date": date, "X": X, "Y": Y, "row": cx["row"], "yrow": hits[0]["row"],
                        "t": cx["t"], "n": cx["n"], "zx": zx, "zy": zy, "dz": dz, "tau": tau,
                        "lag": lag, "eps": eps, "cls": cls, "decoys": dec, "near_cal": near})
    return out, excl, cal, both


def verdict(cands):
    n = len(cands)
    pairs = {c["date"] for c in cands}
    rev = sum(c["cls"] == "reversed" for c in cands)
    nei = sum(c["cls"] == "neither" for c in cands)
    con = n - rev - nei
    dec = sum(c["decoys"] for c in cands) / (len(DECOYS) * n) if n else math.nan
    if n < 10 or len(pairs) < 2:
        v = "INSUFFICIENT"
    elif rev >= 2 or rev >= 0.2 * n:
        v = "CREDITS CONTRADICTED"
    elif nei >= 0.2 * n:
        v = "CLOCK OR MATCHING PROBLEM"
    elif con >= 0.9 * n and rev == 0 and dec < 0.2:
        v = "CREDITS SUPPORTED BY THE DEPTH BOUND"
    else:
        v = "MIXED"
    return v, n, con, rev, nei, dec, len(pairs)


def run(codas, deps, dzmin, c, tol, local, listing):
    allc = []
    for date, A, B in PAIRS:
        cands, excl, cal, both = score_pair(codas, deps, date, A, B, dzmin, c, tol, local)
        if cal:
            print(f"{date} {A}/{B}: clock t_B - t_A = {cal['a']:+.4f} + {cal['b']:+.3e} t_A, "
                  f"rms {1000 * cal['s']:.2f} ms on {cal['n']} calibration views")
        print("   exclusions: " + ", ".join(f"{k} {v}" for k, v in sorted(excl.items())))
        k = defaultdict(int)
        for x in cands:
            k[(x["X"], x["cls"])] += 1
        print("   matched: " + (", ".join(f"credited {X} {cl} {v}" for (X, cl), v in sorted(k.items())) or "none"))
        for x in both:
            fav = x["X"] if x["lag"] > 0 else x["Y"]
            print(f"   credited on both: {x['X']} row {x['row']} |dz| {x['dz']:.0f} m lag {1000 * x['lag']:+.0f} ms "
                  f"(tau {1000 * x['tau']:.0f}) -> earlier at {fav}")
        allc += cands
    v, n, con, rev, nei, dec, np_ = verdict(allc)
    print(f"\nPRIMARY (|dz| >= {dzmin:g} m, c {c:g} m/s, gap tolerance {1000 * tol:g} ms{', local clock' if local else ''}):")
    print(f"  matched {n} on {np_} pairs: consistent {con}, reversed {rev}, neither {nei}; "
          f"decoy windows with a match {dec:.3f} per window -> {v}")
    if allc:
        cnt = defaultdict(int)
        for x in allc:
            cnt[x["date"]] += 1
        big = max(cnt, key=cnt.get)
        r = verdict([x for x in allc if x["date"] != big])
        print(f"  without {big} ({cnt[big]} candidates): matched {r[1]}, consistent {r[2]}, reversed {r[3]}, "
              f"neither {r[4]} -> {r[0]}")
    if listing:
        print("\n  date tag row t n depthX depthY |dz| tau lag eps class decoys near_cal_s other_row")
        for x in allc:
            print(f"  {x['date']} {x['X']} {x['row']} {x['t']:.3f} {x['n']} {x['zx']:.1f} {x['zy']:.1f} "
                  f"{x['dz']:.0f} {1000 * x['tau']:.0f} {1000 * x['lag']:+.0f} {1000 * x['eps']:.0f} "
                  f"{x['cls']} {x['decoys']} {x['near_cal']:.0f} {x['yrow']}")
    return v, allc


# ---------------------------------------------------------------- self-test
def selftest():
    """Synthetic pair: whale A at 10 m, whale B at 400 m for half the time.
    Planted correct credits must score consistent, planted reversed credits reversed."""
    import numpy as np
    rng = np.random.default_rng(1)
    fs = 10.0
    T = 4000
    off, drift = 187.0, 2e-6  # each depth record is on its own tag clock, like TsTo
    pa = np.full(int(T * fs), 10.0)
    pb = np.full(int((T + off + 10) * fs), 12.0)
    pb[int((2000 + off) * fs):] = 400.0
    deps = {"sw119a": {"fs": fs, "p": pa}, "sw119b": {"fs": fs, "p": pb}}
    codas = {"sw119a": [], "sw119b": []}
    row = [0]

    def add(tag, t, n, ici, foc):
        row[0] += 1
        codas[tag].append({"row": row[0], "t": t, "n": n, "ici": list(ici), "focal": foc})

    def emit(src, t0, foc_on_src, foc_on_other):
        n = 5
        ici = list(rng.uniform(0.15, 0.35, n - 1))
        tb_clock = lambda t: t + off + drift * t
        za, zb = pa[int(t0 * fs)], pb[int(tb_clock(t0) * fs)]
        r = abs(za - zb) + 5.0
        lag = r / 1500.0
        if src == "sw119a":
            add("sw119a", t0, n, ici, foc_on_src)
            add("sw119b", tb_clock(t0 + lag), n, ici, foc_on_other)
        else:
            add("sw119b", tb_clock(t0), n, ici, foc_on_src)
            add("sw119a", t0 + lag, n, ici, foc_on_other)

    for t0 in np.arange(50, 1950, 40):       # calibration: both shallow
        emit("sw119a" if int(t0) % 80 else "sw119b", float(t0), 1, 0)
    for t0 in np.arange(2050, 3000, 60):      # deep separation, correct credits
        emit("sw119a", float(t0), 1, 0)
    for t0 in np.arange(3010, 3900, 90):      # deep separation, credit reversed
        emit("sw119b", float(t0), 0, 1)       # B made it, A's tag credits its own wearer
    for v in codas.values():
        v.sort(key=lambda c: c["t"])
    global PAIRS
    saved = PAIRS
    PAIRS = [("synthetic", "sw119a", "sw119b")]
    try:
        cands, excl, cal, _ = score_pair(codas, deps, "synthetic", "sw119a", "sw119b", 150, 1550, 0.003, False)
    finally:
        PAIRS = saved
    k = defaultdict(int)
    for c in cands:
        k[(c["X"], "early" if c["t"] < 3005 else "late", c["cls"])] += 1
    print("self-test clock:", f"a {cal['a']:.4f} (true {off}), b {cal['b']:.2e} (true {drift}), n {cal['n']}")
    print("self-test classes:", dict(k))
    ok_cons = k[("sw119a", "early", "consistent")] == 16
    ok_rev = k[("sw119a", "late", "reversed")] == 10
    print("SELF-TEST", "PASS" if ok_cons and ok_rev and not k[("sw119a", "early", "reversed")] else "FAIL")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--retag")
    ap.add_argument("--tags")
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--dz", type=float, default=150.0)
    ap.add_argument("--c", type=float, default=1550.0)
    ap.add_argument("--tol", type=float, default=0.003)
    ap.add_argument("--local", action="store_true", help="clock line from calibration views within 30 min")
    a = ap.parse_args()
    if a.test:
        selftest()
        return
    tags = {t for _, x, y in PAIRS for t in (x, y)}
    codas = load_retag(a.retag, tags)
    deps = {t: load_depth(a.tags, t) for t in sorted(tags)}
    print("inputs: retag and 8 prh checksums match")
    run(codas, deps, a.dz, a.c, a.tol, a.local, a.list)


if __name__ == "__main__":
    main()
