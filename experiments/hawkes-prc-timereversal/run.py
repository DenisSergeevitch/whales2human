#!/usr/bin/env python3
"""T-2369: Time-reversal symmetry of Hawkes excitation and bipolar PRC.

Implements experiments/hawkes-prc-timereversal/plan.md.
Verifies SHA-256 checksums of all inputs before reading.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import itertools
import math
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize

S01_SHA256 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
S19A_SHA256 = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
HAWAII_SHA256 = "df9bb3ad9c0a4fda1c6528d88d6a89baadc62f6a77d3046cb6ea66c2b540ac7e"

HEBREW_MONTHS = {
    "ינו": "01",
    "פבר": "02",
    "מרץ": "03",
    "אפר": "04",
    "מאי": "05",
    "יונ": "06",
    "יול": "07",
    "אוג": "08",
    "ספט": "09",
    "אוק": "10",
    "נוב": "11",
    "דצמ": "12",
}


def verify_sha256(path: Path, expected: str, label: str) -> None:
    if not path.is_file():
        raise FileNotFoundError(f"Missing {label}: {path}")
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    got = h.hexdigest()
    if got != expected:
        raise ValueError(f"SHA-256 mismatch for {label} ({path.name}): expected {expected}, got {got}")


def normalize_dmy(raw: str) -> str:
    s = raw.strip()
    parts = s.split("-")
    if len(parts) == 3 and len(parts[0]) == 2 and len(parts[2]) == 4:
        mm = HEBREW_MONTHS.get(parts[1], parts[1])
        return f"{parts[2]}-{mm}-{parts[0]}"
    return s


def dedup_rows(rows: list[dict]) -> list[dict]:
    kept_by_date: dict[str, list[dict]] = defaultdict(list)
    kept: list[dict] = []
    for r in rows:
        dup = False
        for prev in kept_by_date[r["date"]]:
            if prev["n_clicks"] != r["n_clicks"]:
                continue
            same_scope = (prev["tag"] != r["tag"]) or (
                prev["rec"] == r["rec"] and abs(prev["t"] - r["t"]) < 0.5
            )
            if not same_scope:
                continue
            if all(abs(a - b) <= 0.002 for a, b in zip(prev["icis"], r["icis"])):
                dup = True
                break
        if not dup:
            kept_by_date[r["date"]].append(r)
            kept.append(r)
    return kept


def load_s19a(path: Path) -> tuple[pd.DataFrame, dict[str, str]]:
    verify_sha256(path, S19A_SHA256, "S19A")
    raw: list[dict] = []
    tag_to_date: dict[str, str] = {}
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        for idx, row in enumerate(csv.DictReader(fh)):
            tag = (row.get("Tag") or "").strip()
            date = normalize_dmy(row.get("Date") or "")
            if tag and date:
                tag_to_date[tag] = date
            try:
                n_clicks = int(float(row["nClicks"]))
                tsto = float(row["TsTo"])
            except (KeyError, ValueError, TypeError):
                continue
            if n_clicks < 3:
                continue
            caller = (row.get("Whale") or "").strip()
            rec = (row.get("REC") or "").strip()
            if not caller or not rec or not tag or not date:
                continue
            icis: list[float] = []
            ok = True
            for j in range(1, n_clicks):
                try:
                    val = float(row[f"ICI{j}"])
                except (KeyError, ValueError, TypeError):
                    ok = False
                    break
                if not math.isfinite(val) or val <= 0.0:
                    ok = False
                    break
                icis.append(val)
            if not ok:
                continue
            raw.append(
                {
                    "row_idx": idx,
                    "date": date,
                    "tag": tag,
                    "rec": rec,
                    "caller": caller,
                    "t": tsto,
                    "n_clicks": n_clicks,
                    "icis": tuple(icis),
                }
            )
    kept = dedup_rows(raw)
    df = pd.DataFrame(
        [{"date": r["date"], "rec": r["rec"], "caller": r["caller"], "t": r["t"]} for r in kept]
    )
    return df, tag_to_date


def load_s01(path: Path, tag_to_date: dict[str, str]) -> pd.DataFrame:
    verify_sha256(path, S01_SHA256, "S01")
    raw: list[dict] = []
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        for idx, row in enumerate(csv.DictReader(fh)):
            rec = (row.get("REC") or "").strip()
            tag = rec[:6]
            date = tag_to_date.get(tag, "")
            if not date:
                raise ValueError(f"Unmapped S01 tag {tag!r} from REC={rec!r}")
            try:
                n_clicks = int(float(row["nClicks"]))
                tsto = float(row["TsTo"])
            except (KeyError, ValueError, TypeError):
                continue
            if n_clicks < 3:
                continue
            caller = (row.get("Whale") or "").strip()
            if not caller or not rec:
                continue
            icis: list[float] = []
            ok = True
            for j in range(1, n_clicks):
                try:
                    val = float(row[f"ICI{j}"])
                except (KeyError, ValueError, TypeError):
                    ok = False
                    break
                if not math.isfinite(val) or val <= 0.0:
                    ok = False
                    break
                icis.append(val)
            if not ok:
                continue
            raw.append(
                {
                    "row_idx": idx,
                    "date": date,
                    "tag": tag,
                    "rec": rec,
                    "caller": caller,
                    "t": tsto,
                    "n_clicks": n_clicks,
                    "icis": tuple(icis),
                }
            )
    kept = dedup_rows(raw)
    return pd.DataFrame(
        [{"date": r["date"], "rec": r["rec"], "caller": r["caller"], "t": r["t"]} for r in kept]
    )


def load_hawaii(path: Path) -> pd.DataFrame:
    verify_sha256(path, HAWAII_SHA256, "Hawaii S08 near-join-calls.csv")
    nj = pd.read_csv(path).sort_values(["encounter", "start"]).reset_index(drop=True)
    nj["date"] = nj["encounter"].astype(str)
    nj["rec"] = nj["encounter"].astype(str)
    nj["t"] = nj["start"].astype(float)
    nj["caller"] = (np.round(nj["delay_ms"].astype(float) / 2.0) * 2.0).astype(str)
    return nj[["date", "rec", "caller", "t"]].copy()


def exact_flip_p(vals) -> float:
    arr = [float(v) for v in vals if np.isfinite(v)]
    d = len(arr)
    if d == 0:
        return float("nan")
    obs = abs(sum(arr) / d)
    if obs == 0.0:
        return 1.0
    hits = sum(
        1
        for signs in itertools.product((-1.0, 1.0), repeat=d)
        if abs(sum(s * v for s, v in zip(signs, arr)) / d) >= obs - 1e-15
    )
    return hits / (1 << d)


def lodo_range(arr: np.ndarray) -> tuple[float, float]:
    if len(arr) <= 1:
        v = float(arr[0]) if len(arr) else float("nan")
        return (v, v)
    tot = float(np.sum(arr))
    vals = [(tot - float(v)) / (len(arr) - 1) for v in arr]
    return (min(vals), max(vals))


def fit_poisson_ll(X_tr: np.ndarray, y_tr: np.ndarray, X_te: np.ndarray, y_te: np.ndarray, l2: float = 1e-2):
    w0 = np.zeros(X_tr.shape[1])
    w0[0] = math.log(max(float(y_tr.mean()), 1e-6))

    def nll_grad(w: np.ndarray):
        eta = np.clip(X_tr @ w, -12.0, 5.0)
        lam = np.exp(eta)
        loss = float(np.sum(lam - y_tr * eta) + 0.5 * l2 * np.sum(w[1:] ** 2))
        grad = X_tr.T @ (lam - y_tr)
        grad[1:] += l2 * w[1:]
        return loss, grad

    res = minimize(nll_grad, w0, jac=True, method="L-BFGS-B")
    eta_te = np.clip(X_te @ res.x, -12.0, 5.0)
    ll_bits = float(np.sum(y_te * eta_te - np.exp(eta_te)) / math.log(2.0))
    return ll_bits, res.x


def build_phase_grid(
    df: pd.DataFrame,
    reverse_time: bool = False,
    dt_bin: float = 0.25,
    include_future: bool = False,
    min_calls: int = 3,
) -> pd.DataFrame:
    blocks = []
    for _, g in df.groupby("rec"):
        callers = sorted(g["caller"].unique())
        if len(callers) < 2:
            continue
        t_arr = g["t"].to_numpy(dtype=float)
        if reverse_time:
            t_arr = (float(t_arr.max()) + float(t_arr.min())) - t_arr
        t_min, t_max = float(t_arr.min()), float(t_arr.max())
        if t_max - t_min < 15.0:
            continue
        date = g["date"].iloc[0]
        grid = np.arange(t_min + 5.0, t_max - 5.0, dt_bin)
        if len(grid) < 10:
            continue
        c_arr = g["caller"].to_numpy()
        times_by_c = {c: np.sort(t_arr[c_arr == c]) for c in callers}

        def running_phase(times: np.ndarray):
            idx1 = np.searchsorted(times, grid, side="left") - 1
            idx0 = idx1 - 1
            has_two = idx0 >= 0
            t1 = times[np.maximum(idx1, 0)]
            t0 = times[np.maximum(idx0, 0)]
            period = np.clip(t1 - t0, 1.0, 20.0)
            elapsed = np.where(idx1 >= 0, grid - t1, 60.0)
            active = has_two & (elapsed <= 2.0 * period)
            phi = 2.0 * math.pi * (elapsed / period)
            return (
                elapsed,
                active.astype(float),
                np.where(active, np.cos(phi), 0.0),
                np.where(active, np.sin(phi), 0.0),
                phi,
            )

        phase_info = {c: running_phase(times_by_c[c]) for c in callers}

        for c in callers:
            own_t = times_by_c[c]
            if len(own_t) < min_calls:
                continue
            other_t = np.sort(np.concatenate([times_by_c[o] for o in callers if o != c]))
            idx_e = np.searchsorted(own_t, grid, side="left")
            y = ((idx_e < len(own_t)) & (own_t[np.minimum(idx_e, len(own_t) - 1)] < grid + dt_bin)).astype(float)

            dt_own, act_b, cos_b, sin_b, phi_b = phase_info[c]
            f_refrac = (dt_own < 1.5).astype(float)
            f_cadence = np.exp(-0.5 * ((np.log(np.clip(dt_own, 0.2, 60.0)) - math.log(3.5)) / 0.6) ** 2)

            diff_own = grid[:, None] - own_t[None, :]
            m_op = (diff_own > 0.0) & (diff_own <= 20.0)
            k_own_fast = np.sum(np.where(m_op, np.exp(-np.clip(diff_own, 0.0, 20.0) / 2.0), 0.0), axis=1)
            k_own_slow = np.sum(np.where(m_op, np.exp(-np.clip(diff_own, 0.0, 20.0) / 10.0), 0.0), axis=1)

            diff_oth = grid[:, None] - other_t[None, :]
            m_cp = (diff_oth > 0.0) & (diff_oth <= 20.0)
            cp_fast = np.sum(np.where(m_cp, np.exp(-np.clip(diff_oth, 0.0, 20.0) / 0.75), 0.0), axis=1)

            prc_cos = cp_fast * cos_b
            prc_sin = cp_fast * sin_b

            best_dt_a = np.full(len(grid), 1e9)
            kura_cos = np.zeros(len(grid))
            kura_sin = np.zeros(len(grid))
            for o in callers:
                if o == c:
                    continue
                dt_o, act_o, _, _, phi_o = phase_info[o]
                better = (act_o > 0.5) & (act_b > 0.5) & (dt_o < best_dt_a)
                best_dt_a = np.where(better, dt_o, best_dt_a)
                kura_cos = np.where(better, np.cos(phi_b - phi_o), kura_cos)
                kura_sin = np.where(better, np.sin(phi_b - phi_o), kura_sin)

            d_dict = {
                "date": date,
                "y": y,
                "f_refrac": f_refrac,
                "f_cadence": f_cadence,
                "k_own_fast": k_own_fast,
                "k_own_slow": k_own_slow,
                "act_b": act_b,
                "cos_b": cos_b,
                "sin_b": sin_b,
                "cp_fast": cp_fast,
                "prc_cos": prc_cos,
                "prc_sin": prc_sin,
                "kura_cos": kura_cos,
                "kura_sin": kura_sin,
            }
            if include_future:
                diff_fut = other_t[None, :] - (grid[:, None] + dt_bin)
                m_cf = (diff_fut > 0.0) & (diff_fut <= 20.0)
                d_dict["cf_fast"] = np.sum(
                    np.where(m_cf, np.exp(-np.clip(diff_fut, 0.0, 20.0) / 0.75), 0.0), axis=1
                )
            blocks.append(pd.DataFrame(d_dict))
    return pd.concat(blocks, ignore_index=True)


def fit_lodo_suite(data: pd.DataFrame, include_future: bool = False):
    m0_simple = ["f_refrac", "f_cadence", "k_own_fast", "k_own_slow"]
    m0_phase = m0_simple + ["act_b", "cos_b", "sin_b"]
    models = {
        "M0_own_phase": m0_phase,
        "M1_hawkes": m0_phase + ["cp_fast"],
        "M2_prc": m0_phase + ["cp_fast", "prc_cos", "prc_sin"],
        "M3_kuramoto": m0_phase + ["cp_fast", "kura_cos", "kura_sin"],
    }
    if include_future:
        models["M0_simple"] = m0_simple
        models["S_cp_fast"] = m0_simple + ["cp_fast"]
        models["S_cf_fast"] = m0_simple + ["cf_fast"]

    out: dict[str, dict[str, float]] = {m: {} for m in models}
    prc_coefs = []
    for d in sorted(data["date"].unique()):
        tr = data[data["date"] != d]
        te = data[data["date"] == d]
        n_ev = float(te["y"].sum())
        if n_ev < 5:
            continue
        y_tr, y_te = tr["y"].to_numpy(), te["y"].to_numpy()
        for m, cols in models.items():
            X_tr = np.column_stack([np.ones(len(tr))] + [tr[c].to_numpy() for c in cols])
            X_te = np.column_stack([np.ones(len(te))] + [te[c].to_numpy() for c in cols])
            ll, w = fit_poisson_ll(X_tr, y_tr, X_te, y_te)
            out[m][d] = ll / n_ev
            if m == "M2_prc":
                prc_coefs.append(w[-3:])
    return out, (np.mean(prc_coefs, axis=0) if prc_coefs else None)


def print_pair_line(name: str, f_map: dict[str, float], r_map: dict[str, float], dates: list[str]) -> None:
    f_arr = np.array([f_map[d] for d in dates])
    r_arr = np.array([r_map[d] for d in dates])
    diff = f_arr - r_arr
    lo, hi = lodo_range(diff)
    print(
        f"  {name:26s}: Fwd={f_arr.mean():+.5f} (p={exact_flip_p(f_arr):.4f}, {(f_arr>0).sum()}/{len(dates)}) | "
        f"Rev={r_arr.mean():+.5f} (p={exact_flip_p(r_arr):.4f}) | "
        f"ARROW(F-R)={diff.mean():+.5f} (p={exact_flip_p(diff):.4f}, {(diff>0).sum()}/{len(dates)}, "
        f"LODO=[{lo:+.5f},{hi:+.5f}])"
    )


def run_synthetic_proof() -> None:
    print("=== SYNTHETIC CONTROL: 100% TIME-SYMMETRIC REFRACTORY PAIRS (10 dates) ===")
    rng = np.random.default_rng(20261224)
    rows = []
    for d_idx in range(10):
        for ep_idx in range(5):
            t = 0.0
            for _ in range(30):
                t += max(1.6, float(rng.gamma(6.0, 0.6)))
                rows.append({"date": f"D{d_idx:02d}", "rec": f"D{d_idx}_{ep_idx}", "caller": "1", "t": t + float(rng.normal(0.0, 0.25))})
                rows.append({"date": f"D{d_idx:02d}", "rec": f"D{d_idx}_{ep_idx}", "caller": "2", "t": t + float(rng.normal(0.0, 0.25))})
    syn_df = pd.DataFrame(rows).sort_values(["rec", "t"]).reset_index(drop=True)

    g_fwd = build_phase_grid(syn_df, reverse_time=False, include_future=True)
    g_rev = build_phase_grid(syn_df, reverse_time=True, include_future=False)
    print(f"  Grid bins (fwd): {len(g_fwd):,}, events: {int(g_fwd['y'].sum()):,}")
    m_fwd, _ = fit_lodo_suite(g_fwd, include_future=True)
    m_rev, _ = fit_lodo_suite(g_rev, include_future=False)
    dates = sorted(set(m_fwd["M0_simple"]) & set(m_rev["M0_own_phase"]))

    # Invalid naive mirror
    sp = np.array([m_fwd["S_cp_fast"][d] - m_fwd["M0_simple"][d] for d in dates])
    sf = np.array([m_fwd["S_cf_fast"][d] - m_fwd["M0_simple"][d] for d in dates])
    sa = sp - sf
    print(
        f"  NAIVE (invalid!) mirror   : PAST={sp.mean():+.5f} | FUT={sf.mean():+.5f} | "
        f"SPURIOUS PAST-FUT={sa.mean():+.5f} (p={exact_flip_p(sa):.4f}, {(sa>0).sum()}/{len(dates)})"
    )
    # Valid full time-reversal
    print_pair_line(
        "VALID M1 Hawkes (t vs -t)",
        {d: m_fwd["M1_hawkes"][d] - m_fwd["M0_own_phase"][d] for d in dates},
        {d: m_rev["M1_hawkes"][d] - m_rev["M0_own_phase"][d] for d in dates},
        dates,
    )


def survival_prc(df: pd.DataFrame, reverse_time: bool = False):
    out = {}
    for phi0 in (0.25, 0.50, 0.75):
        by_date: dict[str, tuple[list[float], list[float]]] = {}
        n_tr = n_ct = 0
        for _, g in df.groupby("rec"):
            callers = sorted(g["caller"].unique())
            if len(callers) < 2:
                continue
            t_arr = g["t"].to_numpy(dtype=float)
            if reverse_time:
                t_arr = (float(t_arr.max()) + float(t_arr.min())) - t_arr
            c_arr = g["caller"].to_numpy()
            date = g["date"].iloc[0]
            times_by_c = {c: np.sort(t_arr[c_arr == c]) for c in callers}
            for c in callers:
                own = times_by_c[c]
                if len(own) < 3:
                    continue
                oth = np.sort(np.concatenate([times_by_c[o] for o in callers if o != c]))
                for k in range(1, len(own) - 1):
                    t_prev = own[k] - own[k - 1]
                    t_next = own[k + 1] - own[k]
                    if not (1.5 <= t_prev <= 15.0) or t_next > 30.0:
                        continue
                    t_land = own[k] + phi0 * t_prev
                    if own[k + 1] <= t_land:
                        continue
                    lo = own[k] + max(0.05, (phi0 - 0.15) * t_prev)
                    has_a = bool(np.any((oth >= lo) & (oth < t_land)))
                    rem = (t_next / t_prev) - phi0
                    ent = by_date.setdefault(date, ([], []))
                    if has_a:
                        ent[0].append(float(rem))
                        n_tr += 1
                    else:
                        ent[1].append(float(rem))
                        n_ct += 1
        dmap = {d: float(np.mean(tr) - np.mean(ct)) for d, (tr, ct) in sorted(by_date.items()) if tr and ct}
        out[phi0] = (n_tr, n_ct, dmap)
    return out


def run_corpus(label: str, df: pd.DataFrame, show_naive: bool = False) -> None:
    print(f"\n=== {label} (surviving calls={len(df)}, dates={df['date'].nunique()}) ===")
    g_fwd = build_phase_grid(df, reverse_time=False, include_future=show_naive)
    g_rev = build_phase_grid(df, reverse_time=True, include_future=False)
    print(f"  Grid bins (fwd): {len(g_fwd):,}, events: {int(g_fwd['y'].sum()):,}")
    m_fwd, c_fwd = fit_lodo_suite(g_fwd, include_future=show_naive)
    m_rev, c_rev = fit_lodo_suite(g_rev, include_future=False)
    dates = sorted(set(m_fwd["M0_own_phase"]) & set(m_rev["M0_own_phase"]))
    print(f"  Dates scored: {len(dates)}")

    if show_naive:
        sp = np.array([m_fwd["S_cp_fast"][d] - m_fwd["M0_simple"][d] for d in dates])
        sf = np.array([m_fwd["S_cf_fast"][d] - m_fwd["M0_simple"][d] for d in dates])
        sa = sp - sf
        print(
            f"  NAIVE (invalid!) mirror   : PAST={sp.mean():+.5f} (p={exact_flip_p(sp):.4f}) | "
            f"FUT={sf.mean():+.5f} (p={exact_flip_p(sf):.4f}) | "
            f"SPURIOUS PAST-FUT={sa.mean():+.5f} (p={exact_flip_p(sa):.4f}, {(sa>0).sum()}/{len(dates)})"
        )

    print_pair_line(
        "M1 Hawkes vs M0_own_phase",
        {d: m_fwd["M1_hawkes"][d] - m_fwd["M0_own_phase"][d] for d in dates},
        {d: m_rev["M1_hawkes"][d] - m_rev["M0_own_phase"][d] for d in dates},
        dates,
    )
    print_pair_line(
        "M2 +PRC vs M1_hawkes",
        {d: m_fwd["M2_prc"][d] - m_fwd["M1_hawkes"][d] for d in dates},
        {d: m_rev["M2_prc"][d] - m_rev["M1_hawkes"][d] for d in dates},
        dates,
    )
    print_pair_line(
        "M3 +Kuramoto vs M1_hawkes",
        {d: m_fwd["M3_kuramoto"][d] - m_fwd["M1_hawkes"][d] for d in dates},
        {d: m_rev["M3_kuramoto"][d] - m_rev["M1_hawkes"][d] for d in dates},
        dates,
    )
    if c_fwd is not None and c_rev is not None:
        print(f"  M2 PRC weights (Fwd): cp_fast={c_fwd[0]:+.3f}, cp*cos(thB)={c_fwd[1]:+.3f}, cp*sin(thB)={c_fwd[2]:+.3f}")
        print(f"  M2 PRC weights (Rev): cp_fast={c_rev[0]:+.3f}, cp*cos(thB)={c_rev[1]:+.3f}, cp*sin(thB)={c_rev[2]:+.3f}")

    # Survival-conditioned PRC (Forward vs Reversed)
    print("  Survival-Conditioned PRC (zero length bias, cycles):")
    s_fwd = survival_prc(df, reverse_time=False)
    s_rev = survival_prc(df, reverse_time=True)
    for phi0 in (0.25, 0.50, 0.75):
        ntr_f, nct_f, dm_f = s_fwd[phi0]
        ntr_r, nct_r, dm_r = s_rev[phi0]
        vf = np.array([dm_f[d] for d in sorted(dm_f)])
        vr = np.array([dm_r[d] for d in sorted(dm_r)])
        ds = sorted(set(dm_f) & set(dm_r))
        diff = np.array([dm_f[d] - dm_r[d] for d in ds])
        print(
            f"    phi0={phi0:.2f}: Fwd(tr={ntr_f:3d},ct={nct_f:4d},d={len(vf):2d})={vf.mean():+.4f} "
            f"(p={exact_flip_p(vf):.4f}, {(vf>0).sum()}+/{(vf<0).sum()}-) | "
            f"Rev(tr={ntr_r:3d},ct={nct_r:4d},d={len(vr):2d})={vr.mean():+.4f} "
            f"(p={exact_flip_p(vr):.4f}, {(vr>0).sum()}+/{(vr<0).sum()}-) | "
            f"F-R={diff.mean():+.4f} (p={exact_flip_p(diff):.4f}, d={len(ds)})"
        )


def main() -> int:
    ap = argparse.ArgumentParser(description="T-2369 Hawkes & Bipolar PRC time-reversal analysis")
    ap.add_argument("--s01", type=Path, required=True, help="Path to S01 sperm-whale-dialogues.csv")
    ap.add_argument("--s19a", type=Path, required=True, help="Path to S19A retag.csv")
    ap.add_argument("--hawaii", type=Path, required=True, help="Path to experiments/near-join-calls.csv")
    args = ap.parse_args()

    df_s19a, tag_to_date = load_s19a(args.s19a)
    df_s01 = load_s01(args.s01, tag_to_date)
    df_hw = load_hawaii(args.hawaii)

    run_synthetic_proof()
    run_corpus("DOMINICA S01", df_s01, show_naive=True)
    run_corpus("DOMINICA S19A", df_s19a, show_naive=True)
    run_corpus("HAWAII S08 (2.0 ms bearing tracks)", df_hw, show_naive=False)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
