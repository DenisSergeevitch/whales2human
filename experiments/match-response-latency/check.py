#!/usr/bin/env python3
"""Independent stdlib-only verifier for experiments/match-response-latency/results.json.

ZERO imports from score.py. Reads raw S19A CSV, tools/coda-pairs.csv, and
tools/no_answer.py null worlds directly, recomputes all estimands (using
independent QR / active-column Gaussian elimination), bootstrap 95% CIs,
within-date permutation p-values, LODO bounds, sensitivities, null-world
false-alarm counts, and final verdict, and asserts exact agreement with
results.json.
"""
from __future__ import annotations

import argparse
import csv
import datetime
import hashlib
import json
import math
import os
import random
import re
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
PAIRS_FILE = REPO_ROOT / "tools" / "coda-pairs.csv"
NULL_GEN = REPO_ROOT / "tools" / "no_answer.py"
DEFAULT_JSON = REPO_ROOT / "experiments" / "match-response-latency" / "results.json"

PIN_S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
PIN_DIALOGUES = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
PIN_DOMINICA = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"

TOL = 1e-9

MONTH_LOOKUP = {
    "01": 1, "1": 1, "ינו": 1, "ינואר": 1, "jan": 1, "january": 1,
    "02": 2, "2": 2, "פבר": 2, "פברואר": 2, "feb": 2, "february": 2,
    "03": 3, "3": 3, "מרץ": 3, "מרס": 3, "mar": 3, "march": 3,
    "04": 4, "4": 4, "אפר": 4, "אפריל": 4, "apr": 4, "april": 4,
    "05": 5, "5": 5, "מאי": 5, "may": 5,
    "06": 6, "6": 6, "יונ": 6, "יוני": 6, "jun": 6, "june": 6,
    "07": 7, "7": 7, "יול": 7, "יולי": 7, "jul": 7, "july": 7,
    "08": 8, "8": 8, "אוג": 8, "אוגוסט": 8, "aug": 8, "august": 8,
    "09": 9, "9": 9, "ספט": 9, "ספטמבר": 9, "sep": 9, "sept": 9, "september": 9,
    "10": 10, "אוק": 10, "אוקטובר": 10, "oct": 10, "october": 10,
    "11": 11, "נוב": 11, "נובמבר": 11, "nov": 11, "november": 11,
    "12": 12, "דצמ": 12, "דצמבר": 12, "dec": 12, "december": 12,
}


def canonical_iso_date(text: str) -> str:
    """Independently normalize DD-MM-YYYY / DD-<Hebrew>-YYYY / YYYY-MM-DD to ISO YYYY-MM-DD."""
    tokens = re.split(r"[-/]", text.strip())
    if len(tokens) != 3:
        raise ValueError(f"Bad date token count: {text!r}")
    a, b, c = tokens
    if len(a) == 4 and a.isdigit():
        yr, mo_tok, dy = int(a), b.strip().lower(), int(c)
    else:
        dy, mo_tok, yr = int(a), b.strip().lower(), int(c)
    if mo_tok not in MONTH_LOOKUP:
        raise ValueError(f"Unknown month {mo_tok!r} in {text!r}")
    return datetime.date(yr, MONTH_LOOKUP[mo_tok], dy).isoformat()


def check_each_tag_single_day(records: list[dict]) -> tuple[int, int, int]:
    """Assert every tag deployment maps to exactly one calendar date; return (n_tags, n_raw, n_iso)."""
    by_tag: dict[str, set[str]] = {}
    raw_set: set[str] = set()
    iso_set: set[str] = set()
    for r in records:
        by_tag.setdefault(r["tag"], set()).add(r["date"])
        raw_set.add(r["raw_date"])
        iso_set.add(r["date"])
    bad = {t: sorted(ds) for t, ds in by_tag.items() if len(ds) != 1}
    assert not bad, f"Tag(s) span multiple calendar dates: {bad}"
    return len(by_tag), len(raw_set), len(iso_set)


def digest_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def resolve_data_dir(arg: Path | None) -> Path:
    if arg is not None:
        return arg
    env = os.environ.get("WHALES_DATA_DIR")
    if env:
        return Path(env)
    cand = Path.home() / "whales2human-inputs"
    if cand.exists():
        return cand
    return REPO_ROOT.parent / "whales2human-inputs"


def read_drop_lines(pairs_csv: Path) -> set[int]:
    dropped: set[int] = set()
    with pairs_csv.open(encoding="utf-8", newline="") as fh:
        for rec in csv.DictReader(fh):
            if rec["table"] == "S19A":
                ct = rec["click_twice"].strip()
                dropped.add(int(ct) if ct else max(int(rec["line"]), int(rec["other_line"])))
    return dropped


def parse_retag_csv(csv_path: Path, *, normalize_dates: bool = True) -> list[dict]:
    out = []
    with csv_path.open(encoding="utf-8", newline="") as fh:
        for line_no, rec in enumerate(csv.DictReader(fh), start=2):
            nc = int(float(rec["nClicks"]))
            kmax = min(nc, 41)
            gaps = [float(rec.get(f"ICI{k}") or 0.0) for k in range(1, kmax)]
            pos = [g for g in gaps if g > 0.0]
            has_ct = (len(pos) < kmax - 1) or (len(pos) > 0 and min(pos) < 0.015)
            t0 = float(rec["TsTo"])
            dur = float(rec["Duration"])
            raw_d = rec["Date"].strip()
            out.append(
                {
                    "line": line_no,
                    "cid": int(float(rec["codaNUM2018"])),
                    "tag": rec["Tag"].strip(),
                    "rec": rec["REC"].strip(),
                    "raw_date": raw_d,
                    "date": canonical_iso_date(raw_d) if normalize_dates else raw_d,
                    "t0": t0,
                    "t1": t0 + dur,
                    "focal": rec["Focal"].strip(),
                    "whale": rec["Whale"].strip(),
                    "nc": nc,
                    "guy": rec["guy_coda_type"].strip(),
                    "dt": rec["decision_tree_coda_type"].strip(),
                    "ct": has_ct,
                }
            )
    if normalize_dates:
        check_each_tag_single_day(out)
    return out


def find_single_tag_flags(records: list[dict]) -> tuple[int, int, set[int]]:
    grouped: dict[str, list[dict]] = {}
    for r in records:
        grouped.setdefault(r["tag"], []).append(r)
    near: set[int] = set()
    ct_set: set[int] = set()
    for grp in grouped.values():
        grp.sort(key=lambda r: (r["t0"], r["cid"]))
        for i, cur in enumerate(grp):
            if cur["ct"]:
                ct_set.add(cur["cid"])
            if i > 0 and (cur["t0"] - grp[i - 1]["t0"]) < 0.05 and cur["nc"] == grp[i - 1]["nc"]:
                near.add(grp[i - 1]["cid"])
                near.add(cur["cid"])
    return len(near), len(ct_set), near | ct_set


def extract_pairs(
    records: list[dict],
    drop_ids: set[int],
    *,
    max_lag: float = 10.0,
    mode: str = "offset_to_onset",
    tkey: str = "guy",
    diff_focal: bool = True,
    pre_drop: bool = False,
    excl_ids: set[int] | None = None,
) -> list[dict]:
    kept = [r for r in records if not (pre_drop and r["cid"] in drop_ids)]
    by_tag: dict[str, list[dict]] = {}
    for r in kept:
        by_tag.setdefault(r["tag"], []).append(r)

    result = []
    for tag in sorted(by_tag):
        seq = sorted(by_tag[tag], key=lambda r: (r["t0"], r["cid"]))
        seen: dict[tuple[str, str], list[tuple[float, str]]] = {}
        for idx, cur in enumerate(seq):
            if idx > 0:
                prv = seq[idx - 1]
                rec_ok = (not prv["rec"]) or (not cur["rec"]) or (prv["rec"] == cur["rec"])
                foc_ok = (
                    (prv["focal"] in ("0.0", "1.0") and cur["focal"] in ("0.0", "1.0") and prv["focal"] != cur["focal"])
                    if diff_focal
                    else True
                )
                whl_ok = prv["whale"] != cur["whale"]
                dup_ok = pre_drop or (cur["cid"] not in drop_ids)
                ex_ok = (excl_ids is None) or (prv["cid"] not in excl_ids and cur["cid"] not in excl_ids)
                if rec_ok and foc_ok and whl_ok and dup_ok and ex_ok:
                    d_off = cur["t0"] - prv["t1"]
                    d_on = cur["t0"] - prv["t0"]
                    if mode == "offset_to_onset":
                        ok, lag = (0.0 < d_off <= max_lag), d_off
                    elif mode == "onset_nonoverlap":
                        ok, lag = (d_off > 0.0 and 0.0 < d_on <= max_lag), d_on
                    elif mode == "onset_all":
                        ok, lag = (0.0 < d_on <= max_lag), d_on
                    else:
                        raise ValueError(mode)
                    if ok:
                        hist = seen.get((cur["whale"], cur["focal"]), [])
                        before_a = [
                            t
                            for t, rc in hist
                            if t < prv["t0"] and ((not rc) or (not cur["rec"]) or rc == cur["rec"])
                        ]
                        lpace = None
                        if len(before_a) >= 2:
                            dtp = before_a[-1] - before_a[-2]
                            if 0.0 < dtp <= 30.0:
                                lpace = math.log(dtp)
                        ta, tb = prv[tkey], cur[tkey]
                        result.append(
                            {
                                "date": cur["date"],
                                "tag": cur["tag"],
                                "ta": ta,
                                "tb": tb,
                                "m": 1 if ta == tb else 0,
                                "y": math.log(lag),
                                "lpace": lpace,
                            }
                        )
            seen.setdefault((cur["whale"], cur["focal"]), []).append((cur["t0"], cur["rec"]))
    return result


def qr_ols_first_cols(X_rows: list[list[float]], y_vec: list[float], n_target: int) -> list[float | None]:
    """Independent Householder QR solver on full explicit design matrix (nuisance first, targets last)."""
    n = len(X_rows)
    p = len(X_rows[0])
    # Copy columns into row-major augmented matrix [X | y]
    A = [X_rows[i][:] + [y_vec[i]] for i in range(n)]
    active_cols: list[int] = []
    r = 0
    for c in range(p):
        # Compute norm below row r in column c
        s2 = sum(A[i][c] * A[i][c] for i in range(r, n))
        if s2 <= 1e-18:
            continue
        norm = math.sqrt(s2)
        sign = 1.0 if A[r][c] >= 0.0 else -1.0
        u0 = A[r][c] + sign * norm
        v = [0.0] * (n - r)
        v[0] = 1.0
        for i in range(r + 1, n):
            v[i - r] = A[i][c] / u0
        beta = 2.0 / sum(x * x for x in v)
        # Apply reflection to columns c..p
        for j in range(c, p + 1):
            dot = sum(v[i - r] * A[i][j] for i in range(r, n))
            if dot == 0.0:
                continue
            scale = beta * dot
            for i in range(r, n):
                A[i][j] -= scale * v[i - r]
        active_cols.append(c)
        r += 1
        if r == n:
            break
    # Back-substitution for active columns
    sol = [None] * p
    coef = [0.0] * len(active_cols)
    for k in range(len(active_cols) - 1, -1, -1):
        c = active_cols[k]
        rhs = A[k][p]
        for j in range(k + 1, len(active_cols)):
            rhs -= A[k][active_cols[j]] * coef[j]
        coef[k] = rhs / A[k][c]
        sol[c] = coef[k]
    return sol[p - n_target :]


def direct_qr_e3b_e4(pairs: list[dict]) -> tuple[float | None, float | None, float | None]:
    """Verify E3b and E4 via direct Householder QR on explicit indicator matrices (no Schur complement)."""
    dates = sorted({p["date"] for p in pairs})
    tas = sorted({p["ta"] for p in pairs})
    tbs = sorted({p["tb"] for p in pairs})
    id_d = {k: i for i, k in enumerate(dates)}
    id_a = {k: i for i, k in enumerate(tas)}
    id_b = {k: i for i, k in enumerate(tbs)}
    nd, na, nb = len(dates), len(tas), len(tbs)
    X = []
    y = []
    for p in pairs:
        row = [0.0] * (nd + na + nb + 1)
        row[id_d[p["date"]]] = 1.0
        row[nd + id_a[p["ta"]]] = 1.0
        row[nd + na + id_b[p["tb"]]] = 1.0
        row[nd + na + nb] = float(p["m"])
        X.append(row)
        y.append(p["y"])
    e3b_qr = qr_ols_first_cols(X, y, 1)[0]

    sub = [p for p in pairs if p["lpace"] is not None]
    if len(sub) < 10:
        return e3b_qr, None, None
    dates4 = sorted({p["date"] for p in sub})
    tas4 = sorted({p["ta"] for p in sub})
    tbs4 = sorted({p["tb"] for p in sub})
    id_d4 = {k: i for i, k in enumerate(dates4)}
    id_a4 = {k: i for i, k in enumerate(tas4)}
    id_b4 = {k: i for i, k in enumerate(tbs4)}
    nd4, na4, nb4 = len(dates4), len(tas4), len(tbs4)
    X4, y4 = [], []
    for p in sub:
        row = [0.0] * (nd4 + na4 + nb4 + 2)
        row[id_d4[p["date"]]] = 1.0
        row[nd4 + id_a4[p["ta"]]] = 1.0
        row[nd4 + na4 + id_b4[p["tb"]]] = 1.0
        row[nd4 + na4 + nb4] = float(p["m"])
        row[nd4 + na4 + nb4 + 1] = float(p["lpace"])
        X4.append(row)
        y4.append(p["y"])
    e4_qr, bp_qr = qr_ols_first_cols(X4, y4, 2)
    return e3b_qr, e4_qr, bp_qr


def solve_psd_normal(A: list[list[float]], b: list[float], n_nuis: int, n_targ: int) -> list[float | None]:
    """Independent LDL^T elimination on active columns for fast bootstrap/null verification."""
    dim = n_nuis + n_targ
    # Build augmented [A | b]
    M = [A[i][:] + [b[i]] for i in range(dim)]
    pivots = []
    for k in range(dim):
        piv = M[k][k]
        if piv <= 1e-10:
            continue
        pivots.append(k)
        inv_p = 1.0 / piv
        rk = M[k]
        nz = [j for j in range(k + 1, dim + 1) if rk[j] != 0.0]
        for idx_i, i in enumerate(nz):
            if i == dim:
                break
            fac = rk[i] * inv_p
            ri = M[i]
            for j in nz[idx_i:]:
                ri[j] -= fac * rk[j]
    # Check targets are active
    for t in range(n_nuis, dim):
        if t not in pivots:
            return [None] * n_targ
    x = [0.0] * dim
    for k in reversed(pivots):
        s = M[k][dim]
        for j in pivots:
            if j > k:
                s -= M[k][j] * x[j]
        x[k] = s / M[k][k]
    return x[n_nuis:dim]


def make_per_date_normal(pairs: list[dict], include_pace: bool) -> tuple[list[str], dict, int, int]:
    sub = [p for p in pairs if (not include_pace or p["lpace"] is not None)]
    dates = sorted({p["date"] for p in sub})
    tas = sorted({p["ta"] for p in sub})
    tbs = sorted({p["tb"] for p in sub})
    ia = {k: i for i, k in enumerate(tas)}
    ib = {k: i for i, k in enumerate(tbs)}
    na, nb = len(tas), len(tbs)
    n_nuis = na + nb
    n_targ = 2 if include_pace else 1
    dim = n_nuis + n_targ

    by_d: dict[str, list[dict]] = {}
    for p in sub:
        by_d.setdefault(p["date"], []).append(p)

    per_d = {}
    for d in dates:
        grp = by_d[d]
        nd = len(grp)
        mu = [0.0] * (dim + 1)
        vecs = []
        for p in grp:
            v = [0.0] * (dim + 1)
            v[ia[p["ta"]]] = 1.0
            v[na + ib[p["tb"]]] = 1.0
            v[n_nuis] = float(p["m"])
            if include_pace:
                v[n_nuis + 1] = float(p["lpace"])
                v[dim] = p["y"]
            else:
                v[dim] = p["y"]
            for j in range(dim + 1):
                mu[j] += v[j]
            vecs.append(v)
        mu = [x / nd for x in mu]
        A = [[0.0] * dim for _ in range(dim)]
        b = [0.0] * dim
        for v in vecs:
            dv = [v[j] - mu[j] for j in range(dim + 1)]
            dy = dv[dim]
            nz = [j for j in range(dim) if dv[j] != 0.0]
            for ii, i in enumerate(nz):
                vi = dv[i]
                b[i] += vi * dy
                row = A[i]
                for jj in range(ii, len(nz)):
                    j = nz[jj]
                    row[j] += vi * dv[j]
        sparse_a = [(i, j, A[i][j]) for i in range(dim) for j in range(i, dim) if A[i][j] != 0.0]
        per_d[d] = (sparse_a, b)
    return dates, per_d, n_nuis, n_targ


def solve_from_counts(per_d: dict, counts: dict[str, int], n_nuis: int, n_targ: int) -> list[float | None]:
    dim = n_nuis + n_targ
    A = [[0.0] * dim for _ in range(dim)]
    b = [0.0] * dim
    for d, k in counts.items():
        if k == 0:
            continue
        sa, bd = per_d[d]
        for i, j, v in sa:
            A[i][j] += k * v
        for i in range(dim):
            b[i] += k * bd[i]
    return solve_psd_normal(A, b, n_nuis, n_targ)


def linear_quantile(arr: list[float], q: float) -> float:
    s = sorted(arr)
    pos = q * (len(s) - 1)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    return s[lo] if lo == hi else s[lo] + (pos - lo) * (s[hi] - s[lo])


def verify_world(pairs: list[dict], cfg: dict, *, check_qr: bool = False) -> dict:
    dates = sorted({p["date"] for p in pairs})
    n_pairs = len(pairs)
    n_match = sum(p["m"] for p in pairs)

    # E1 & E2 per-date stats
    by_dt: dict[tuple[str, str], list[tuple[int, float]]] = {}
    for p in pairs:
        by_dt.setdefault((p["date"], p["tag"]), []).append((p["m"], p["y"]))
    e1_d = {}
    for d in dates:
        num = den = 0.0
        for (dd, _), lst in by_dt.items():
            if dd != d:
                continue
            ms = [y for m, y in lst if m == 1]
            us = [y for m, y in lst if m == 0]
            if ms and us:
                w = len(ms) * len(us) / (len(ms) + len(us))
                num += w * (sum(ms) / len(ms) - sum(us) / len(us))
                den += w
        e1_d[d] = (num, den)
    tot_num1 = sum(v[0] for v in e1_d.values())
    tot_den1 = sum(v[1] for v in e1_d.values())
    e1 = tot_num1 / tot_den1 if tot_den1 > 0 else None
    d_vals = [v[0] / v[1] for v in e1_d.values() if v[1] > 0]
    e2 = sum(d_vals) / len(d_vals) if d_vals else None

    # E3a per-date stats
    by_dc: dict[tuple[str, str], list[tuple[int, float]]] = {}
    for p in pairs:
        by_dc.setdefault((p["date"], p["tb"]), []).append((p["m"], p["y"]))
    e3a_d = {}
    for d in dates:
        num = den = 0.0
        for (dd, _), lst in by_dc.items():
            if dd != d:
                continue
            ms = [y for m, y in lst if m == 1]
            us = [y for m, y in lst if m == 0]
            if ms and us:
                w = len(ms) * len(us) / (len(ms) + len(us))
                num += w * (sum(ms) / len(ms) - sum(us) / len(us))
                den += w
        e3a_d[d] = (num, den)
    tot_num3a = sum(v[0] for v in e3a_d.values())
    tot_den3a = sum(v[1] for v in e3a_d.values())
    e3a = tot_num3a / tot_den3a if tot_den3a > 0 else None

    d3b, per3b, nn3b, nt3b = make_per_date_normal(pairs, False)
    e3b = solve_from_counts(per3b, {d: 1 for d in d3b}, nn3b, nt3b)[0]

    pace_sub = [p for p in pairs if p["lpace"] is not None]
    if len(pace_sub) >= 10:
        d4, per4, nn4, nt4 = make_per_date_normal(pairs, True)
        e4, bp = solve_from_counts(per4, {d: 1 for d in d4}, nn4, nt4)
    else:
        d4, per4, nn4, nt4 = [], {}, 0, 2
        e4, bp = None, None

    if check_qr:
        q3b, q4, qbp = direct_qr_e3b_e4(pairs)
        assert abs(q3b - e3b) < TOL, f"QR vs LDL mismatch E3b: {q3b} vs {e3b}"
        if e4 is not None:
            assert abs(q4 - e4) < TOL, f"QR vs LDL mismatch E4: {q4} vs {e4}"
            assert abs(qbp - bp) < TOL, f"QR vs LDL mismatch beta_pace: {qbp} vs {bp}"

    # LODO
    lodo3b = []
    for d in d3b:
        v = solve_from_counts(per3b, {dd: (0 if dd == d else 1) for dd in d3b}, nn3b, nt3b)[0]
        if v is not None:
            lodo3b.append(v)
    lodo_same = bool(lodo3b) and all((v > 0) == (e3b > 0) and v != 0.0 for v in lodo3b)

    # Bootstrap
    rng_b = random.Random(cfg["seed_boot"])
    b1, b2, b3a, b3b, b4 = [], [], [], [], []
    nd = len(dates)
    for _ in range(cfg["B_boot"]):
        cnt: dict[str, int] = {}
        for _ in range(nd):
            d = dates[rng_b.randrange(nd)]
            cnt[d] = cnt.get(d, 0) + 1
        n1 = d1 = s2 = c2 = n3 = d3 = 0.0
        for d, k in cnt.items():
            x1, y1 = e1_d[d]
            n1 += k * x1
            d1 += k * y1
            if y1 > 0:
                s2 += k * (x1 / y1)
                c2 += k
            x3, y3 = e3a_d[d]
            n3 += k * x3
            d3 += k * y3
        if d1 > 0:
            b1.append(n1 / d1)
        if c2 > 0:
            b2.append(s2 / c2)
        if d3 > 0:
            b3a.append(n3 / d3)
        v3 = solve_from_counts(per3b, cnt, nn3b, nt3b)[0]
        if v3 is not None:
            b3b.append(v3)
        if d4:
            c4 = {d: cnt[d] for d in d4 if d in cnt}
            if c4:
                v4 = solve_from_counts(per4, c4, nn4, nt4)[0]
                if v4 is not None:
                    b4.append(v4)

    ci3b = [linear_quantile(b3b, 0.025), linear_quantile(b3b, 0.975)]
    ci1 = [linear_quantile(b1, 0.025), linear_quantile(b1, 0.975)] if len(b1) >= 20 else None
    ci2 = [linear_quantile(b2, 0.025), linear_quantile(b2, 0.975)] if len(b2) >= 20 else None
    ci3a = [linear_quantile(b3a, 0.025), linear_quantile(b3a, 0.975)] if len(b3a) >= 20 else None
    ci4 = [linear_quantile(b4, 0.025), linear_quantile(b4, 0.975)] if len(b4) >= 20 else None

    # Permutations: compute exact FWL residual of M on [Date, type_a, type_b] via QR/normal
    tas = sorted({p["ta"] for p in pairs})
    tbs = sorted({p["tb"] for p in pairs})
    ia = {k: i for i, k in enumerate(tas)}
    ib = {k: i for i, k in enumerate(tbs)}
    na, nb = len(tas), len(tbs)
    nn = na + nb
    by_di: dict[str, list[int]] = {}
    for i, p in enumerate(pairs):
        by_di.setdefault(p["date"], []).append(i)
    Zt = [[0.0] * nn for _ in range(n_pairs)]
    mt = [0.0] * n_pairs
    for d in dates:
        idxs = by_di[d]
        mz = [0.0] * nn
        mm = 0.0
        for i in idxs:
            mz[ia[pairs[i]["ta"]]] += 1.0
            mz[na + ib[pairs[i]["tb"]]] += 1.0
            mm += pairs[i]["m"]
        inv = 1.0 / len(idxs)
        mz = [x * inv for x in mz]
        mm *= inv
        for i in idxs:
            r = [-x for x in mz]
            r[ia[pairs[i]["ta"]]] += 1.0
            r[na + ib[pairs[i]["tb"]]] += 1.0
            Zt[i] = r
            mt[i] = pairs[i]["m"] - mm
    # Solve (Zt^T Zt) theta = Zt^T mt
    G = [[0.0] * nn for _ in range(nn)]
    rhs = [0.0] * nn
    for i in range(n_pairs):
        zi = Zt[i]
        mi = mt[i]
        nz = [j for j, val in enumerate(zi) if val != 0.0]
        for ii, j in enumerate(nz):
            vj = zi[j]
            rhs[j] += vj * mi
            for jj in range(ii, len(nz)):
                k = nz[jj]
                G[j][k] += vj * zi[k]
    M_sys = [G[i][:] + [rhs[i]] for i in range(nn)]
    pivs = []
    for k in range(nn):
        if M_sys[k][k] <= 1e-10:
            continue
        pivs.append(k)
        invp = 1.0 / M_sys[k][k]
        rk = M_sys[k]
        nz = [j for j in range(k + 1, nn + 1) if rk[j] != 0.0]
        for idx_i, i in enumerate(nz):
            if i == nn:
                break
            fac = rk[i] * invp
            ri = M_sys[i]
            for j in nz[idx_i:]:
                ri[j] -= fac * rk[j]
    th = [0.0] * nn
    for k in reversed(pivs):
        s = M_sys[k][nn]
        for j in pivs:
            if j > k:
                s -= M_sys[k][j] * th[j]
        th[k] = s / M_sys[k][k]
    mp = [mt[i] - sum(Zt[i][j] * th[j] for j in pivs) for i in range(n_pairs)]
    n2 = sum(x * x for x in mp)
    fwl = [x / n2 for x in mp]

    # E1 & E2 linear weights
    w1 = [0.0] * n_pairs
    w2 = [0.0] * n_pairs
    by_dti: dict[tuple[str, str], list[int]] = {}
    for i, p in enumerate(pairs):
        by_dti.setdefault((p["date"], p["tag"]), []).append(i)
    qd2 = len([d for d in dates if e1_d[d][1] > 0])
    for (d, _), idxs in by_dti.items():
        mi = [i for i in idxs if pairs[i]["m"] == 1]
        ui = [i for i in idxs if pairs[i]["m"] == 0]
        if mi and ui:
            w = len(mi) * len(ui) / (len(mi) + len(ui))
            for i in mi:
                w1[i] += (w / tot_den1) / len(mi)
                w2[i] += (w / e1_d[d][1]) / (qd2 * len(mi))
            for i in ui:
                w1[i] -= (w / tot_den1) / len(ui)
                w2[i] -= (w / e1_d[d][1]) / (qd2 * len(ui))

    rng_p = random.Random(cfg["seed_perm"])
    y_all = [p["y"] for p in pairs]
    d_groups = [by_di[d] for d in dates]
    ge1 = ge2 = ge3b = 0
    for _ in range(cfg["B_perm"]):
        s1 = s2 = s3b = 0.0
        for idxs in d_groups:
            vals = [y_all[i] for i in idxs]
            rng_p.shuffle(vals)
            for idx, yv in zip(idxs, vals):
                s1 += w1[idx] * yv
                s2 += w2[idx] * yv
                s3b += fwl[idx] * yv
        if abs(s1) >= abs(e1) - 1e-12:
            ge1 += 1
        if abs(s2) >= abs(e2) - 1e-12:
            ge2 += 1
        if abs(s3b) >= abs(e3b) - 1e-12:
            ge3b += 1

    by_dci: dict[tuple[str, str], list[int]] = {}
    for i, p in enumerate(pairs):
        by_dci.setdefault((p["date"], p["tb"]), []).append(i)
    w3a = [0.0] * n_pairs
    dc_groups = []
    for key in sorted(by_dci):
        idxs = by_dci[key]
        mi = [i for i in idxs if pairs[i]["m"] == 1]
        ui = [i for i in idxs if pairs[i]["m"] == 0]
        if mi and ui and tot_den3a > 0:
            w = len(mi) * len(ui) / (len(mi) + len(ui))
            for i in mi:
                w3a[i] = (w / tot_den3a) / len(mi)
            for i in ui:
                w3a[i] = -(w / tot_den3a) / len(ui)
            dc_groups.append(idxs)
    ge3a = 0
    if dc_groups and e3a is not None:
        for _ in range(cfg["B_perm"]):
            s3a = 0.0
            for idxs in dc_groups:
                vals = [y_all[i] for i in idxs]
                rng_p.shuffle(vals)
                for idx, yv in zip(idxs, vals):
                    s3a += w3a[idx] * yv
            if abs(s3a) >= abs(e3a) - 1e-12:
                ge3a += 1
        p3a = (1 + ge3a) / (cfg["B_perm"] + 1)
    else:
        p3a = None

    p1 = (1 + ge1) / (cfg["B_perm"] + 1)
    p2 = (1 + ge2) / (cfg["B_perm"] + 1)
    p3b = (1 + ge3b) / (cfg["B_perm"] + 1)

    trig = (
        abs(e3b) >= 0.05
        and (ci3b[0] > 0.0 or ci3b[1] < 0.0)
        and p3b <= 0.05
        and lodo_same
        and (e3a is not None and (e3a > 0) == (e3b > 0) and e3a != 0.0)
    )
    return {
        "n_pairs": n_pairs,
        "n_match": n_match,
        "E1_pooled": e1,
        "E2_equal_date": e2,
        "E3a_date_typeB": e3a,
        "E3b_adj": e3b,
        "E4_pace_adj": e4,
        "E4_beta_pace": bp,
        "CI95_E1": ci1,
        "CI95_E2": ci2,
        "CI95_E3a": ci3a,
        "CI95_E3b": ci3b,
        "CI95_E4": ci4,
        "p_perm_E1": p1,
        "p_perm_E2": p2,
        "p_perm_E3a": p3a,
        "p_perm_E3b": p3b,
        "LODO_E3b_min": min(lodo3b),
        "LODO_E3b_max": max(lodo3b),
        "LODO_E3b_same_sign": lodo_same,
        "triggered": trig,
    }


def check_close(a, b, label: str, max_diff: list[float]) -> None:
    if a is None and b is None:
        return
    if isinstance(a, bool) or isinstance(b, bool):
        assert a == b, f"{label}: {a} != {b}"
        return
    if isinstance(a, int) and isinstance(b, int):
        assert a == b, f"{label}: {a} != {b}"
        return
    if isinstance(a, list) and isinstance(b, list):
        assert len(a) == len(b), f"{label}: len {len(a)} != {len(b)}"
        for i, (x, y) in enumerate(zip(a, b)):
            check_close(x, y, f"{label}[{i}]", max_diff)
        return
    diff = abs(float(a) - float(b))
    if diff > max_diff[0]:
        max_diff[0] = diff
    assert diff <= TOL, f"{label}: diff={diff:.3e} ({a} vs {b})"


def ensure_nulls(data_dir: Path, null_dir: Path, n_worlds: int) -> None:
    s19a = data_dir / "S19A" / "dswp-2014-2016-retagged-maor-2025.csv"
    extra = []
    for rel, pin in (
        ("S01/sperm-whale-dialogues.csv", PIN_DIALOGUES),
        ("S01/DominicaCodas.csv", PIN_DOMINICA),
    ):
        p = data_dir / rel
        if p.exists():
            assert digest_file(p) == pin, f"SHA mismatch on {rel}"
            extra.append(str(p))
    for w in ("turned", "family"):
        if all((null_dir / f"{w}{i:02d}" / "retag.csv").exists() for i in range(1, n_worlds + 1)):
            continue
        cmd = [sys.executable, "-I", str(NULL_GEN), str(null_dir), str(s19a), *extra, "--world", w, "--tables", str(n_worlds), "--first", "1"]
        res = subprocess.run(cmd, capture_output=True, text=True, check=False)
        assert res.returncode == 0, f"no_answer.py failed: {res.stderr}"


def main() -> None:
    ap = argparse.ArgumentParser(description="Independent verifier for match-response-latency.")
    ap.add_argument("--data-dir", type=Path, default=None)
    ap.add_argument("--null-dir", type=Path, default=None)
    ap.add_argument("--results-json", type=Path, default=DEFAULT_JSON)
    args = ap.parse_args()

    res = json.loads(args.results_json.read_text(encoding="utf-8"))
    data_dir = resolve_data_dir(args.data_dir)
    s19a = data_dir / "S19A" / "dswp-2014-2016-retagged-maor-2025.csv"
    assert digest_file(s19a) == PIN_S19A == res["inputs"]["S19A_sha256"]

    drop_lines = read_drop_lines(PAIRS_FILE)
    real_recs = parse_retag_csv(s19a, normalize_dates=True)
    n_tags_all, n_raw_all, n_iso_all = check_each_tag_single_day(real_recs)
    dn = res["inputs"]["date_normalization"]
    assert n_tags_all == dn["n_tags_total"]
    assert n_raw_all == dn["n_raw_date_strings"]
    assert n_iso_all == dn["n_calendar_dates"] == 14
    assert dn["every_tag_single_calendar_date"] is True

    drop_ids = {r["cid"] for r in real_recs if r["line"] in drop_lines}
    assert len(real_recs) == res["inputs"]["n_s19a_rows"]
    assert len(drop_ids) == res["inputs"]["n_two_tag_second_rows"]

    n_near, n_ct, flag_ids = find_single_tag_flags(real_recs)
    assert n_near == res["inputs"]["n_single_tag_near_dup_rows"]
    assert n_ct == res["inputs"]["n_single_tag_click_twice_rows"]

    cfg = res["config"]
    max_diff = [0.0]

    # 1. Verify real primary (canonical calendar dates, including independent Householder QR check!)
    real_pairs = extract_pairs(real_recs, drop_ids, max_lag=10.0, mode="offset_to_onset")
    assert len({p["date"] for p in real_pairs}) == 14 == res["real_primary"]["n_dates"]
    got_real = verify_world(real_pairs, cfg, check_qr=True)
    for k, v in got_real.items():
        check_close(v, res["real_primary"][k], f"real_primary.{k}", max_diff)

    # 1b. Verify preserved original 17-raw-string real-data snapshot
    raw_recs = parse_retag_csv(s19a, normalize_dates=False)
    raw_pairs = extract_pairs(raw_recs, drop_ids, max_lag=10.0, mode="offset_to_onset")
    assert len({p["date"] for p in raw_pairs}) == 17 == res["original_raw_date_run"]["n_raw_date_strings"]
    got_raw = verify_world(raw_pairs, cfg, check_qr=False)
    for k in (
        "n_pairs",
        "E1_pooled",
        "E2_equal_date",
        "E3a_date_typeB",
        "E3b_adj",
        "CI95_E3b",
        "p_perm_E3b",
        "LODO_E3b_min",
        "LODO_E3b_max",
        "LODO_E3b_same_sign",
        "E4_pace_adj",
        "E4_beta_pace",
    ):
        check_close(got_raw[k], res["original_raw_date_run"][k], f"original_raw_date_run.{k}", max_diff)

    # 2. Verify all 8 sensitivities (with Householder QR check!)
    sens_specs = {
        "win_5s": dict(max_lag=5.0, mode="offset_to_onset"),
        "win_20s": dict(max_lag=20.0, mode="offset_to_onset"),
        "onset_lag_nonoverlap": dict(max_lag=10.0, mode="onset_nonoverlap"),
        "onset_lag_all": dict(max_lag=10.0, mode="onset_all"),
        "dt_type": dict(max_lag=10.0, mode="offset_to_onset", tkey="dt"),
        "all_diff_whale": dict(max_lag=10.0, mode="offset_to_onset", diff_focal=False),
        "pre_dedup": dict(max_lag=10.0, mode="offset_to_onset", pre_drop=True),
        "no_single_tag_dup": dict(max_lag=10.0, mode="offset_to_onset", excl_ids=flag_ids),
    }
    for name, kw in sens_specs.items():
        sp = extract_pairs(real_recs, drop_ids, **kw)
        got_s = verify_world(sp, cfg, check_qr=True)
        for k, v in got_s.items():
            check_close(v, res["sensitivities"][name][k], f"sens.{name}.{k}", max_diff)

    # 3. Verify all 40 no_answer.py null worlds
    null_dir = args.null_dir or (Path(tempfile.gettempdir()) / "match_response_latency_nulls")
    n_worlds = cfg["n_null_worlds_per_type"]
    ensure_nulls(data_dir, null_dir, n_worlds)

    fa_counts = {}
    more_neg_counts = {}
    more_pos_counts = {}
    for wname in ("turned", "family"):
        e3bs = []
        fas = 0
        for seed in range(1, n_worlds + 1):
            w_recs = parse_retag_csv(null_dir / f"{wname}{seed:02d}" / "retag.csv")
            w_pairs = extract_pairs(w_recs, drop_ids, max_lag=10.0, mode="offset_to_onset")
            got_w = verify_world(w_pairs, cfg, check_qr=False)
            exp_w = res["null_calibration"][wname]["worlds"][seed - 1]
            for k in ("n_pairs", "E1_pooled", "E3a_date_typeB", "E3b_adj", "CI95_E3b", "p_perm_E3b", "LODO_E3b_same_sign", "triggered"):
                check_close(got_w[k], exp_w[k], f"{wname}{seed:02d}.{k}", max_diff)
            e3bs.append(got_w["E3b_adj"])
            if got_w["triggered"]:
                fas += 1
        fa_counts[wname] = fas
        more_neg_counts[wname] = sum(1 for x in e3bs if got_real["E3b_adj"] < x)
        more_pos_counts[wname] = sum(1 for x in e3bs if got_real["E3b_adj"] > x)
        exp_sum = res["null_calibration"][wname]
        assert fas == exp_sum["false_alarms"]
        assert (fas <= 2) == exp_sum["calibration_pass"]
        assert more_neg_counts[wname] == exp_sum["real_more_negative_than"]
        assert more_pos_counts[wname] == exp_sum["real_more_positive_than"]
        check_close(sum(e3bs) / len(e3bs), exp_sum["E3b_mean"], f"{wname}.E3b_mean", max_diff)
        check_close(min(e3bs), exp_sum["E3b_min"], f"{wname}.E3b_min", max_diff)
        check_close(max(e3bs), exp_sum["E3b_max"], f"{wname}.E3b_max", max_diff)

    # 4. Verify verdict & destination independently
    cal_pass = (fa_counts["turned"] <= 2) and (fa_counts["family"] <= 2)
    assert cal_pass == res["calibration_pass"]
    e3b = got_real["E3b_adj"]
    ci3b = got_real["CI95_E3b"]
    p3b = got_real["p_perm_E3b"]
    e3a = got_real["E3a_date_typeB"]
    e4 = got_real["E4_pace_adj"]
    lodo_ok = got_real["LODO_E3b_same_sign"]
    verdict = "NULL_OR_NO_ANSWER_ARTIFACT"
    dest = "theories/failed/match-response-latency.md"
    if cal_pass and lodo_ok and p3b <= 0.05 and e3a is not None and e4 is not None:
        if e3b < -0.05 and ci3b[1] < 0.0 and e3a < 0.0 and e4 < 0.0 and more_neg_counts["family"] >= 19 and more_neg_counts["turned"] >= 18:
            verdict = "SUPPORTED_MATCH_FASTER"
            dest = "theories/current/match-response-latency.md"
        elif e3b > 0.05 and ci3b[0] > 0.0 and e3a > 0.0 and e4 > 0.0 and more_pos_counts["family"] >= 19 and more_pos_counts["turned"] >= 18:
            verdict = "REVERSED_SWITCH_FASTER"
            dest = "theories/current/match-response-latency.md"
    assert verdict == res["verdict"], (verdict, res["verdict"])
    assert dest == res["destination"], (dest, res["destination"])
    print(f"CHECK_PASS max_diff={max_diff[0]:.3e} verdict={verdict}")


if __name__ == "__main__":
    main()
