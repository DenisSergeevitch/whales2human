#!/usr/bin/env python3
"""Independent zero-import verifier for cross-ocean-term-depth-interaction.

Does NOT import score.py. Independently reads S590Z buzz_events.csv and
S101B/S243C ZIP archives and checks 10 headline quantities via numpy lstsq.
"""

from __future__ import annotations

import argparse
import collections
import csv
import hashlib
import io
import json
import math
import os
import zipfile

import numpy as np
import scipy.io

SHA_SZ = "69c6d1d6d615d947f16f199446d461ea818a8e12ec5cb0d04243f8f450e9bf2a"
SHA1 = "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5"
SHA2 = "8570ec455897b00bd1295b0309d14320a253b2d0811f3d9b9708a76877c5a476"
SHA3 = "dd62b9ca0150e62d8506d0577e5868fa3eeacadb4135265ca11557a28b17b9c4"
BAD = {"", "NA", "NaN", "nan", "None", "Inf", "-Inf", "inf", "-inf"}


def pf(s: str | None) -> float | None:
    if s is None or s in BAD:
        return None
    v = float(s)
    return v if math.isfinite(v) else None


def rmed5(x: np.ndarray) -> np.ndarray:
    m = x.size
    return np.array([float(np.median(x[max(0, i - 2) : min(m, i + 3)])) for i in range(m)], dtype=np.float64)


def fe_lstsq(recs: list[dict], cols: list[str], yk: str, fe: str) -> dict[str, float]:
    cc = collections.Counter(r["cl"] for r in recs)
    grps = collections.defaultdict(list)
    for r in recs:
        grps[r[fe]].append(r)
    xs, ys = [], []
    for _, rs in sorted(grps.items()):
        if len(rs) < 2:
            continue
        w = np.array([1.0 / cc[r["cl"]] for r in rs], dtype=np.float64)
        sw = np.sqrt(w)
        Xm = np.array([[r[c] for c in cols] for r in rs], dtype=np.float64)
        ym = np.array([r[yk] for r in rs], dtype=np.float64)
        Xm = Xm - (w @ Xm) / w.sum()
        ym = ym - (w @ ym) / w.sum()
        xs.append(Xm * sw[:, None])
        ys.append(ym * sw)
    b, *_ = np.linalg.lstsq(np.vstack(xs), np.concatenate(ys), rcond=None)
    return {c: float(b[i]) for i, c in enumerate(cols)}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--s590z", default=os.environ.get("S590Z_BUZZ_CSV", ""))
    ap.add_argument("--ds1", default=os.environ.get("S101B_ZIP", ""))
    ap.add_argument("--ds2", default=os.environ.get("S243C_DS2", ""))
    ap.add_argument("--ds3", default=os.environ.get("S243C_DS3", ""))
    ap.add_argument("--results-json", required=True)
    args = ap.parse_args()
    assert hashlib.sha256(open(args.s590z, "rb").read()).hexdigest() == SHA_SZ
    assert hashlib.sha256(open(args.ds1, "rb").read()).hexdigest() == SHA1
    assert hashlib.sha256(open(args.ds2, "rb").read()).hexdigest() == SHA2
    assert hashlib.sha256(open(args.ds3, "rb").read()).hexdigest() == SHA3

    by_d = collections.defaultdict(list)
    for r in csv.DictReader(open(args.s590z, encoding="utf-8-sig")):
        by_d[r["dive_id"]].append(r)
    sz = []
    for did, rs in sorted(by_d.items()):
        rs.sort(key=lambda r: float(r["buzz_start_s"]))
        for k in range(len(rs) - 1):
            a, b = rs[k], rs[k + 1]
            vals = [pf(a.get("ramp_up_duration_s")), pf(a.get("plateau_duration_s")),
                    pf(a.get("terminal_duration_s")), pf(a.get("buzz_duration_s")),
                    pf(a.get("post_buzz_pause_s")), pf(a.get("buzz_end_s")),
                    pf(b.get("buzz_start_s")), pf(a.get("avg_depth_m")),
                    pf(a.get("median_click_rate_hz")), pf(a.get("max_click_rate_hz"))]
            if any(v is None for v in vals):
                continue
            ramp, plat, term, dur, pause, te, tn, dep, mr, xr = vals
            if min(ramp, plat, term, dur, pause, mr, xr) <= 0:
                continue
            ttnb = tn - te
            srch = ttnb - pause
            if ttnb <= 0 or srch <= 0:
                continue
            dc = dep / 1000.0 - 0.55
            lt = math.log1p(term)
            sz.append({
                "cl": a["individual_id"], "did": did, "dep": dep, "dc": dc,
                "lr": math.log1p(ramp), "lp": math.log1p(plat), "lt": lt, "tx": lt * dc,
                "mr": math.log(mr), "xr": math.log(xr), "ys": math.log(srch), "yp": math.log(pause),
            })

    with zipfile.ZipFile(args.ds1) as z:
        brows = [r for r in csv.DictReader(io.StringIO(z.read("IsojunnoMiller_2018_btab.csv").decode("utf-8-sig"))) if pf(r.get("sfromtot")) is not None]
    clk = {}
    for zp in (args.ds2, args.ds3):
        with zipfile.ZipFile(zp) as z:
            for fn in z.namelist():
                if not fn.endswith(".mat"):
                    continue
                ind = fn.replace("C_table_", "").replace(".mat", "")
                m = scipy.io.loadmat(io.BytesIO(z.read(fn)), struct_as_record=False, squeeze_me=True)
                t = np.asarray(m["sfromtot"], dtype=np.float64).ravel()
                pp = np.asarray(m["ppeak"], dtype=np.float64).ravel()
                ok = np.isfinite(t) & np.isfinite(pp)
                t = t[ok]
                t.sort()
                clk[ind] = t
    bm = collections.defaultdict(list)
    for r in brows:
        bm[r["ind"]].append(r)
    no = []
    for ind, rs in sorted(bm.items()):
        rs.sort(key=lambda r: float(r["sfromtot"]))
        ta = clk[ind]
        dids = []; di = 0; pe = None
        for r in rs:
            s, d = float(r["sfromtot"]), float(r["duration"])
            if pe is None or s - pe > 600.0:
                di += 1
            dids.append(f"{ind}_d{di}"); pe = s + d
        for k in range(len(rs) - 1):
            a, b = rs[k], rs[k + 1]
            vals = [pf(a.get("duration")), pf(a.get("pausedurl")), pf(b.get("IBI")),
                    pf(a.get("depth_mean")), pf(a.get("odba_rms")), pf(a.get("vspeed_mean")),
                    pf(a.get("pitch_var")), pf(a.get("head_var"))]
            if any(v is None for v in vals):
                continue
            dur, pause, ibi_n, dep, odba, vs, pv, hv = vals
            if dur <= 0 or pause < 0 or odba <= 0 or pv < 0 or hv < 0 or ibi_n <= 0:
                continue
            ttnb = pause + ibi_n
            if ttnb <= 0 or ttnb > 600.0:
                continue
            sk = float(a["sfromtot"])
            t = ta[int(np.searchsorted(ta, sk - 1e-3, side="left")) : int(np.searchsorted(ta, sk + dur + 1e-3, side="right"))]
            if t.size < 11:
                continue
            dt = np.diff(t); vi = np.flatnonzero(dt > 1e-6)
            if vi.size < 10:
                continue
            tl, tr = t[vi], t[vi + 1]
            r = 1.0 / dt[vi]; sm = rmed5(r)
            p90 = float(np.percentile(sm, 90.0)); mr = float(np.median(r))
            if p90 <= 0 or mr <= 0:
                continue
            hi = np.flatnonzero(sm >= 0.70 * p90)
            if hi.size == 0:
                continue
            ia, ib = int(hi[0]), int(hi[-1])
            dc = dep / 1000.0 - 0.55
            lt = math.log1p(float(tr[-1] - tr[ib]))
            no.append({
                "cl": ind, "did": dids[k], "dep": dep, "dc": dc,
                "lr": math.log1p(float(tl[ia] - tl[0])), "lp": math.log1p(float(tr[ib] - tl[ia])),
                "lt": lt, "tx": lt * dc, "mr": math.log(mr), "xr": math.log(p90),
                "ys": math.log(ibi_n), "yp": math.log(pause) if pause > 0 else None,
            })

    hc = ["lr", "lp", "lt", "dc", "tx", "mr", "xr"]
    sc = ["lr", "lp", "lt", "dc", "mr", "xr"]
    ref = json.load(open(args.results_json, encoding="utf-8"))

    sz_d = fe_lstsq(sz, hc, "ys", "did")
    sz_pd = fe_lstsq(sz, hc, "yp", "did")
    sz_s5 = fe_lstsq([r for r in sz if r["dep"] < 550.0], sc, "ys", "cl")
    no_i = fe_lstsq(no, hc, "ys", "cl")
    no_d = fe_lstsq(no, hc, "ys", "did")
    no_pi = fe_lstsq([r for r in no if r["yp"] is not None], hc, "yp", "cl")
    no_s5 = fe_lstsq([r for r in no if r["dep"] < 550.0], sc, "ys", "cl")
    no_s7 = fe_lstsq([r for r in no if r["dep"] >= 750.0], sc, "ys", "cl")

    checks = [
        ("s590z_pairs", float(len(sz)), float(ref["counts"]["s590z_pairs"])),
        ("norway_pairs", float(len(no)), float(ref["counts"]["norway_pairs"])),
        ("sz_dive_tx", sz_d["tx"], ref["primary"]["s590z_search_dive"]["beta"]["term_x_dc"]),
        ("sz_dive_lt550", sz_d["lt"], ref["primary"]["s590z_search_dive"]["beta"]["log1p_term"]),
        ("sz_pause_dive_tx", sz_pd["tx"], ref["primary"]["s590z_pause_dive"]["beta"]["term_x_dc"]),
        ("no_ind_tx", no_i["tx"], ref["primary"]["norway_search_ind"]["beta"]["term_x_dc"]),
        ("no_dive_tx", no_d["tx"], ref["primary"]["norway_search_dive"]["beta"]["term_x_dc"]),
        ("no_pause_ind_tx", no_pi["tx"], ref["primary"]["norway_pause_ind"]["beta"]["term_x_dc"]),
        ("sz_lt550_term", sz_s5["lt"], ref["strata"]["s590z"]["<550"]["beta"]["log1p_term"]),
        ("no_ge750_term", no_s7["lt"], ref["strata"]["norway"][">=750"]["beta"]["log1p_term"]),
    ]
    md = 0.0
    for name, got, exp in checks:
        df = abs(got - exp)
        md = max(md, df)
        print(f"  {name}: check={got:.15g} ref={exp:.15g} diff={df:.3e}")
    print(f"CHECKED {len(checks)} quantities | MAX ABS DIFF: {md:.3e}")
    assert md < 1e-12, f"Diff exceeded 1e-12: {md}"


if __name__ == "__main__":
    main()
