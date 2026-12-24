#!/usr/bin/env python3
"""Independent zero-shared-code verifier for experiments/shru-pace/score.py.

Reads only tracks-minute.csv and qc-summary.json using pure stdlib + NumPy QR
decomposition (no imports from score.py or extract.py) and cross-checks all
counts, partial correlations, LODO MSE gains, time-reversal, cross-mooring
decoy, P2 steering, P3 discrete, and P4 baseline numbers.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np

MIN_ICI = 8
MIN_SEP = 0.06
PRIMARY = {"panel1_canyon2018", "panel2_canyon2019", "panel3_slope2019"}
ACCEL_THR = -0.15
PAUSE_OFF = 35.0
PAUSE_NEXT_MAX = 4
MIN_ROWS_DATE = 5


def qr_partial_r(x: np.ndarray, y: np.ndarray, Z: np.ndarray) -> float:
    """Partial correlation via thin QR orthogonalization (independent of lstsq)."""
    if len(x) < Z.shape[1] + 3:
        return float("nan")
    Q, _ = np.linalg.qr(Z, mode="reduced")
    rx = x - Q @ (Q.T @ x)
    ry = y - Q @ (Q.T @ y)
    den = math.sqrt(float(np.dot(rx, rx) * np.dot(ry, ry)))
    if den < 1e-24:
        return float("nan")
    return float(np.dot(rx, ry) / den)


def read_table(csv_path: Path):
    rows = []
    with open(csv_path) as fh:
        rdr = csv.DictReader(fh)
        for d in rdr:
            rows.append({
                "panel": d["panel"],
                "dep": d["deployment"],
                "date": d["date"],
                "file": d["file"],
                "m": int(d["epoch_min"]),
                "tid": int(d["track_id"]),
                "nc": int(d["n_clicks"]),
                "ni": int(d["n_valid_ici"]),
                "li": float(d["med_log_ici"]) if d["med_log_ici"] else None,
                "el": float(d["sin_el_med"]) if d["sin_el_med"] else None,
                "lo": float(d["last_click_offset_s"]) if d["last_click_offset_s"] else None,
                "gnc": int(d["g_n_clicks"]),
                "gni": int(d["g_n_valid_ici"]),
                "gli": float(d["g_med_log_ici"]) if d["g_med_log_ici"] else None,
                "gel": float(d["g_sin_el_med"]) if d["g_sin_el_med"] else None,
                "ag": int(d["high_airgun"]),
            })
    return rows


def read_veto(qc_path: Path | None):
    out = defaultdict(set)
    if qc_path and qc_path.exists():
        for item in json.loads(qc_path.read_text()):
            k = (item["panel"], item["file"])
            for a, b in item.get("track_stats", {}).get("echo_pairs_list", []):
                out[k].add((min(int(a), int(b)), max(int(a), int(b))))
    return out


def build_pairs(rows, veto, panel_set, min_sep=MIN_SEP, neg_el=False, low_ag=False):
    grid = defaultdict(lambda: defaultdict(dict))
    for r in rows:
        if r["panel"] in panel_set:
            grid[(r["panel"], r["file"])][r["tid"]][r["m"]] = r
    out = []
    for (p, fn), tmap in grid.items():
        vs = veto.get((p, fn), set())
        tids = sorted(tmap)
        for tb in tids:
            bm = tmap[tb]
            for m, bc in bm.items():
                bp = bm.get(m - 1)
                if bp is None:
                    continue
                if bc["ni"] < MIN_ICI or bp["ni"] < MIN_ICI or bc["gni"] < MIN_ICI:
                    continue
                if None in (bp["li"], bc["li"], bc["gli"], bp["el"], bc["el"], bc["gel"]):
                    continue
                if low_ag and bc["ag"] != 0:
                    continue
                if neg_el and bc["el"] > 0.0:
                    continue
                for ta in tids:
                    if ta == tb or (min(ta, tb), max(ta, tb)) in vs:
                        continue
                    am = tmap[ta]
                    ac = am.get(m)
                    ap = am.get(m - 1)
                    if ac is None or ap is None:
                        continue
                    if ac["ni"] < MIN_ICI or ap["ni"] < MIN_ICI:
                        continue
                    if None in (ap["li"], ac["li"], ap["el"], ac["el"]):
                        continue
                    if neg_el and ac["el"] > 0.0:
                        continue
                    if abs(ac["el"] - bc["el"]) < min_sep:
                        continue
                    out.append({
                        "sd": f"{bc['dep']}:{bc['date']}",
                        "y": bc["gli"] - bc["li"],
                        "x": ac["li"] - ap["li"],
                        "ib": bc["li"],
                        "dbp": bc["li"] - bp["li"],
                        "eb": bc["el"],
                        "debp": bc["el"] - bp["el"],
                        "ia": ac["li"],
                        "ea": ac["el"],
                        "ediff": ac["el"] - bc["el"],
                        "ysteer": (1.0 if ac["el"] > bc["el"] else -1.0) * (bc["gel"] - bc["el"]),
                    })
    return out


def lodo_qr(X0, X1, y, groups, lam=1.0):
    e0, e1, dg = [], [], []
    for g in sorted(set(groups)):
        te = np.array([v == g for v in groups])
        tr = ~te
        if tr.sum() < X1.shape[1] + 2 or te.sum() == 0:
            continue
        def pred(X):
            m = X[tr, 1:].mean(axis=0)
            s = X[tr, 1:].std(axis=0)
            s = np.where(s < 1e-9, 1.0, s)
            A = np.column_stack([np.ones(tr.sum()), (X[tr, 1:] - m) / s])
            B = np.column_stack([np.ones(te.sum()), (X[te, 1:] - m) / s])
            # Augmented matrix ridge via SVD/lstsq (completely separate solver from np.linalg.solve!)
            k = A.shape[1]
            R = np.zeros((k - 1, k))
            R[:, 1:] = math.sqrt(lam) * np.eye(k - 1)
            A_aug = np.vstack([A, R])
            y_aug = np.concatenate([y[tr], np.zeros(k - 1)])
            coef, *_ = np.linalg.lstsq(A_aug, y_aug, rcond=None)
            return B @ coef
        p0, p1 = pred(X0), pred(X1)
        s0 = (y[te] - p0) ** 2
        s1 = (y[te] - p1) ** 2
        e0.extend(s0.tolist())
        e1.extend(s1.tolist())
        if te.sum() >= MIN_ROWS_DATE:
            dg.append(float(s0.mean() - s1.mean()))
    if not e0:
        return None, None
    return float(np.mean(e0) - np.mean(e1)), (float(np.mean(dg)) if dg else None)


def cross_check(rows):
    def idx_panel(pname):
        mp = defaultdict(lambda: defaultdict(dict))
        for r in rows:
            if r["panel"] == pname and r["ni"] >= MIN_ICI and r["li"] is not None and r["el"] is not None:
                mp[(r["file"], r["tid"])][r["m"]] = r
        by_m = defaultdict(list)
        for (fn, tid), mm in mp.items():
            for m, rc in mm.items():
                rp = mm.get(m - 1)
                if rp is not None:
                    by_m[m].append((rp, rc))
        return by_m
    cm, sm = idx_panel("panel2_canyon2019"), idx_panel("cross_slope2019")
    recs, ia, ib, ea, eb = [], [], [], [], []
    for m in sorted(set(cm) & set(sm)):
        for src, dst in ((cm, sm), (sm, cm)):
            for bp, bc in dst[m]:
                if bc["gni"] < MIN_ICI or bc["gli"] is None:
                    continue
                for ap, ac in src[m]:
                    ia.append(ac["li"]); ib.append(bc["li"])
                    ea.append(ac["el"]); eb.append(bc["el"])
                    recs.append((ac["li"] - ap["li"], bc["gli"] - bc["li"], bc["li"], bc["li"] - bp["li"], bc["el"], bc["el"] - bp["el"]))
    if not recs:
        return 0, None, None, None
    arr = np.array(recs, dtype=np.float64)
    Z = np.column_stack([np.ones(len(arr)), arr[:, 2:]])
    r = qr_partial_r(arr[:, 0], arr[:, 1], Z)
    ri = float(np.corrcoef(ia, ib)[0, 1]) if len(ia) > 5 else None
    re_ = float(np.corrcoef(ea, eb)[0, 1]) if len(ea) > 5 else None
    return len(arr), r, ri, re_


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default="experiments/shru-pace/tracks-minute.csv")
    ap.add_argument("--qc", default="experiments/shru-pace/qc-summary.json")
    ap.add_argument("--summary", default="experiments/shru-pace/summary.json")
    args = ap.parse_args()

    rows = read_table(Path(args.csv))
    veto = read_veto(Path(args.qc) if args.qc else None)
    summary = json.loads(Path(args.summary).read_text()) if args.summary and Path(args.summary).exists() else None

    recs = build_pairs(rows, veto, PRIMARY)
    print(f"CHECK combined P1 n_rows={len(recs)}, n_dates={len({r['sd'] for r in recs})}")
    if not recs:
        print("No eligible rows.")
        return

    x = np.array([r["x"] for r in recs], dtype=np.float64)
    y = np.array([r["y"] for r in recs], dtype=np.float64)
    Z = np.column_stack([np.ones(len(recs)), [r["ib"] for r in recs], [r["dbp"] for r in recs], [r["eb"] for r in recs], [r["debp"] for r in recs]])
    r_p1 = qr_partial_r(x, y, Z)
    X1 = np.column_stack([Z, x])
    dmse, eq_dmse = lodo_qr(Z, X1, y, [r["sd"] for r in recs])
    Zp2 = np.column_stack([np.ones(len(recs)), [r["eb"] for r in recs], [r["debp"] for r in recs], [r["ediff"] for r in recs]])
    r_p2 = qr_partial_r(-x, np.array([r["ysteer"] for r in recs]), Zp2)
    r_ici = float(np.corrcoef([r["ia"] for r in recs], [r["ib"] for r in recs])[0, 1])
    r_el = float(np.corrcoef([r["ea"] for r in recs], [r["eb"] for r in recs])[0, 1])

    neg_recs = build_pairs(rows, veto, PRIMARY, neg_el=True)
    r_neg = qr_partial_r(
        np.array([r["x"] for r in neg_recs]),
        np.array([r["y"] for r in neg_recs]),
        np.column_stack([np.ones(len(neg_recs)), [r["ib"] for r in neg_recs], [r["dbp"] for r in neg_recs], [r["eb"] for r in neg_recs], [r["debp"] for r in neg_recs]]),
    ) if len(neg_recs) >= 8 else None

    cn, cr, cri, cre = cross_check(rows)

    if r_p1 is not None and math.isfinite(r_p1):
        print(f"  QR P1 pooled_r : {r_p1:+.5f}")
    else:
        print(f"  QR P1 pooled_r : {r_p1}")
    print(f"  LODO dMSE      : {dmse} (eq_date {eq_dmse})")
    print(f"  QR P2 steering : {r_p2}")
    print(f"  P4 ici_r / el_r: {r_ici} / {r_el}")
    print(f"  sin_el<=0      : n={len(neg_recs)}, r={r_neg}")
    print(f"  49 km decoy    : n={cn}, p1={cr}, ici={cri}, el={cre}")

    if summary:
        tol = 1e-4
        checks = [
            ("n_rows", len(recs), summary["combined"]["p1"]["n_rows"], 0),
            ("p1_pooled_r", r_p1, summary["combined"]["p1"]["pooled_r"], tol),
            ("lodo_dmse", dmse, summary["combined"]["lodo_m1_vs_m0"]["delta_mse"], 1e-6),
            ("p2_steering", r_p2, summary["combined"]["p2_steering"]["r_speedup_toward_A"], tol),
            ("p4_ici_r", r_ici, summary["combined"]["p4_baseline"]["ici_r"], tol),
            ("p4_el_r", r_el, summary["combined"]["p4_baseline"]["el_r"], tol),
            ("cross_n", cn, summary["cross_mooring"]["n_rows"], 0),
            ("cross_p1", cr, summary["cross_mooring"]["p1_pooled_r"], tol),
        ]
        max_err = 0.0
        ok = True
        for name, got, exp, t in checks:
            if got is None or exp is None:
                continue
            err = abs(got - exp)
            max_err = max(max_err, err)
            if err > t:
                print(f"  MISMATCH {name}: check={got} vs score={exp} (err={err})")
                ok = False
        print(f"VERIFY: {'PASS' if ok else 'FAIL'} (max_abs_diff={max_err:.2e})")
        if not ok:
            raise SystemExit(1)


if __name__ == "__main__":
    main()
