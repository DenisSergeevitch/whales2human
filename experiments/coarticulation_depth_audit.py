#!/usr/bin/env python3
"""Standalone audit of Beguš et al. (2026, S58B) coda-vowel coarticulation vs. S06 depth, subtype flags, and bout context.

Verifies SHA-256 checksums for S58B (focal-coarticulation-metadata.csv, codamd.csv),
S81A (Shane_Annotations.xlsx), and 19 S06 v2 .mat sensor files; reproduces the
PhonologyCodaVowel.R binomial mixed model (lines 211 to 265); and tests survival
under subtype screening (including Overlap-only and Blend-kept sensitivity),
continuous hydrostatic depth and causal past-only posture, paired Last-Click
(exact McNemar) and backward controls, within-bout fixed effects on f1pk and specpk,
per-whale concentration, and development vs. later date splits.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
from numpy.polynomial.hermite import hermgauss
from scipy import stats
from scipy.io import loadmat
from scipy.optimize import minimize

EXPECTED_SHA256 = {
    "focal-coarticulation-metadata.csv": "2033d4a9eb7a008ce369b613d637b365f704a9b4295db989204623f019d90f22",
    "codamd.csv": "e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899",
    "Shane_Annotations.xlsx": "88f7651e170b5d067a11f1508b5aa2054669d64722a937ded53b099998f5918d",
    "sw14_106aprh10.mat": "22565bea4ff573ea949fd30f37bd0ce32a242f5a995c503c2feaa39929d7460c",
    "sw14_106bprh10.mat": "88b6b45e4ea385677e16b4f85fd9c6f33e454b238437f91028de92d14ac9d8ae",
    "sw14_114bprh10.mat": "f0a42b091984a804904e307dec6a76041d9007ec9c511731f23d9bd554a1fee6",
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
    "sw16_115bprh10.mat": "e15234d27247d4f55229e7116210c88b654761db105df60cff16fb31ef0fe274",
    "sw16_133aprh10.mat": "06f68cfe256c7cb2e5f8cc4cab128b8bb4d399bf58aebb8ddd2094a639066261",
    "sw16_134aprh13.mat": "c325460e2ad22bbdc32c7c736cf769d5f2fdedbf7959d04efdc71ea652349ed6",
}

R_FOUR_WHALES = ("ATWOOD", "FORK", "PINCHY", "TBB")
DEV_CUTOFF = "2015-04-01"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_sha256(path: Path, expected_name: str) -> None:
    expected = EXPECTED_SHA256[expected_name]
    actual = sha256_file(path)
    if actual != expected:
        raise ValueError(f"SHA-256 mismatch for {path}: got {actual}, expected {expected}")


def locate_file(root: Path, filename: str, subdirs: tuple[str, ...]) -> Path:
    for sub in subdirs:
        cand = root / sub / filename if sub else root / filename
        if cand.is_file():
            verify_sha256(cand, filename)
            return cand
    raise FileNotFoundError(f"Could not find {filename} under {root} (checked subdirs {subdirs})")


def load_shane_xlsx(path: Path) -> dict[int, dict[str, str]]:
    ns = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    with zipfile.ZipFile(path) as z:
        shared: list[str] = []
        if "xl/sharedStrings.xml" in z.namelist():
            sroot = ET.fromstring(z.read("xl/sharedStrings.xml"))
            for si in sroot.findall("m:si", ns):
                shared.append("".join(t.text or "" for t in si.findall(".//m:t", ns)))
        sheet = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
        parsed_rows: list[dict[int, str]] = []
        for row in sheet.findall(".//m:sheetData/m:row", ns):
            vals: dict[int, str] = {}
            for cell in row.findall("m:c", ns):
                col = re.match(r"[A-Z]+", cell.attrib["r"]).group(0)
                idx = 0
                for ch in col:
                    idx = idx * 26 + (ord(ch) - 64)
                ctype = cell.attrib.get("t")
                vel = cell.find("m:v", ns)
                if vel is None or vel.text is None:
                    vals[idx] = ""
                elif ctype == "s":
                    vals[idx] = shared[int(vel.text)]
                else:
                    vals[idx] = vel.text
            parsed_rows.append(vals)
    header = {k: v.strip() for k, v in parsed_rows[0].items()}
    out: dict[int, dict[str, str]] = {}
    for r in parsed_rows[1:]:
        rec = {header[k]: r.get(k, "") for k in header}
        if not rec.get("codaNUM2018"):
            continue
        out[int(float(rec["codaNUM2018"]))] = rec
    return out


def shane_to_s06_tag(rec_str: str, date_str: str) -> str:
    m = re.match(r"sw(\d{3}[a-z])", rec_str.strip())
    if not m:
        raise ValueError(f"Unrecognized REC identifier: {rec_str!r}")
    short = m.group(1)
    ds = date_str.strip()
    if re.match(r"\d{2}-\d{2}-\d{4}$", ds):
        yr = ds[-2:]
    else:
        dt = datetime(1899, 12, 30) + timedelta(days=int(float(ds)))
        yr = f"{dt.year % 100:02d}"
    return f"sw{yr}_{short}"


def shane_date_to_iso(date_str: str) -> str:
    ds = date_str.strip()
    if re.match(r"\d{2}-\d{2}-\d{4}$", ds):
        dd, mm, yyyy = ds.split("-")
        return f"{yyyy}-{mm}-{dd}"
    dt = datetime(1899, 12, 30) + timedelta(days=int(float(ds)))
    return dt.strftime("%Y-%m-%d")


def tag_to_true_date(tag: str) -> str:
    m = re.match(r"sw(\d{2})_(\d{3})([a-z])$", tag)
    if not m:
        raise ValueError(f"Invalid S06 tag id: {tag!r}")
    yr = 2000 + int(m.group(1))
    doy = int(m.group(2))
    return (datetime(yr, 1, 1) + timedelta(days=doy - 1)).strftime("%Y-%m-%d")


def load_s06_files(root: Path, tags: set[str]) -> dict[str, dict]:
    s06_map: dict[str, dict] = {}
    for fname in EXPECTED_SHA256:
        if not fname.endswith(".mat"):
            continue
        m = re.match(r"(sw\d+_\d+[a-z])prh\d+\.mat$", fname)
        if not m or m.group(1) not in tags:
            continue
        mat_path = locate_file(root, fname, ("S06", ""))
        data = loadmat(mat_path, squeeze_me=True)
        p = np.asarray(data["p"], dtype=float).ravel()
        fs = float(np.asarray(data["fs"]).ravel()[0])
        pitch = np.asarray(data["pitch"], dtype=float).ravel() if "pitch" in data else np.full_like(p, np.nan)
        s06_map[m.group(1)] = {"p": p, "fs": fs, "pitch": pitch, "file": fname}
    missing = sorted(tags - set(s06_map))
    if missing:
        raise FileNotFoundError(f"Missing S06 .mat files for tags: {missing}")
    return s06_map


def sample_s06_causal(s06: dict, t_sec: float) -> dict:
    """Strictly past-only causal extraction at idx = floor(t_sec * fs) with trailing 5 s dp/dt."""
    p = s06["p"]
    fs = s06["fs"]
    n = len(p)
    idx = int(math.floor(t_sec * fs))
    if idx < 0 or idx >= n:
        return {"depth": math.nan, "dpdt": math.nan, "pitch": math.nan, "in_bounds": False, "idx": idx}
    depth = float(p[idx])
    win = int(round(5.0 * fs))
    i0 = max(0, idx - win)
    dpdt = float((p[idx] - p[i0]) / ((idx - i0) / fs)) if idx > i0 else 0.0
    pitch_deg = float(math.degrees(s06["pitch"][idx])) if np.isfinite(s06["pitch"][idx]) else math.nan
    return {"depth": depth, "dpdt": dpdt, "pitch": pitch_deg, "in_bounds": True, "idx": idx}


def mismatch_flag(handv: str, numpks: int) -> float:
    if handv == "a" and numpks == 1:
        return 0.0
    if handv == "i" and numpks == 2:
        return 0.0
    if handv == "a" and numpks == 2:
        return 1.0
    if handv == "i" and numpks == 1:
        return 1.0
    return math.nan


def clean_float(val: float | np.floating | None) -> float | None:
    if val is None:
        return None
    f = float(val)
    if not math.isfinite(f):
        return None
    return f


def exact_mcnemar_p(b_c1_only: int, c_clast_only: int) -> float:
    n_disc = b_c1_only + c_clast_only
    if n_disc == 0:
        return 1.0
    return float(stats.binomtest(min(b_c1_only, c_clast_only), n_disc, 0.5, alternative="two-sided").pvalue)


def ols_fit(y: np.ndarray, X: np.ndarray):
    beta, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    n, k = X.shape
    df = max(n - k, 1)
    s2 = float(resid @ resid) / df
    cov = s2 * np.linalg.pinv(X.T @ X)
    se = np.sqrt(np.maximum(np.diag(cov), 0.0))
    tstat = np.where(se > 0, beta / se, np.nan)
    pval = 2.0 * stats.t.sf(np.abs(tstat), df=df)
    return beta, se, pval


def logit_fit(y: np.ndarray, X: np.ndarray, ridge: float = 1e-4, max_iter: int = 25):
    """Fast Newton-Raphson / IRLS logistic regression with L2 penalty on non-intercept terms."""
    k = X.shape[1]
    b = np.zeros(k)
    pen_diag = np.full(k, ridge)
    pen_diag[0] = 0.0
    for _ in range(max_iter):
        eta = np.clip(X @ b, -30.0, 30.0)
        p = 1.0 / (1.0 + np.exp(-eta))
        w = np.maximum(p * (1.0 - p), 1e-12)
        g = X.T @ (p - y) + pen_diag * b
        H = (X.T * w) @ X
        H[np.arange(k), np.arange(k)] += pen_diag
        try:
            step = np.linalg.solve(H, g)
        except np.linalg.LinAlgError:
            step = np.linalg.lstsq(H, g, rcond=None)[0]
        b_new = b - step
        if float(np.max(np.abs(step))) < 1e-8:
            b = b_new
            break
        b = b_new
    eta = np.clip(X @ b, -30.0, 30.0)
    p = 1.0 / (1.0 + np.exp(-eta))
    w = np.maximum(p * (1.0 - p), 1e-12)
    H = (X.T * w) @ X
    H[np.arange(k), np.arange(k)] += pen_diag
    cov = np.linalg.pinv(H)
    se = np.sqrt(np.maximum(np.diag(cov), 0.0))
    z = np.where(se > 0, b / se, np.nan)
    pval = 2.0 * stats.norm.sf(np.abs(z))
    return b, se, z, pval


def glmm_ri_logit(y: np.ndarray, X: np.ndarray, groups: list[str], n_gh: int = 101):
    """Exact binomial GLMM with random intercept (1 | group) via Gauss-Hermite quadrature.

    Uses full (k+1)x(k+1) inverse Hessian for fixed-effect covariance so uncertainty in
    log(sd_whale) propagates into fixed-effect SEs, and returns optimizer status.
    """
    uniq = sorted(set(groups))
    g_arr = np.array(groups)
    g_idx = [np.where(g_arr == u)[0] for u in uniq]
    nodes, weights = hermgauss(n_gh)
    gh_z = math.sqrt(2.0) * nodes
    log_gh_w = np.log(weights / math.sqrt(math.pi))
    k = X.shape[1]

    def nll_and_grad(params: np.ndarray) -> tuple[float, np.ndarray]:
        beta = params[:k]
        log_sd = float(np.clip(params[k], -8.0, 3.0))
        sd = math.exp(log_sd)
        eta_base = X @ beta
        total = 0.0
        grad_b = np.zeros(k)
        grad_lsd = 0.0
        for idx in g_idx:
            eta = np.clip(eta_base[idx, None] + sd * gh_z[None, :], -35.0, 35.0)
            p = 1.0 / (1.0 + np.exp(-eta))
            ll_g = np.sum(y[idx, None] * eta - np.logaddexp(0.0, eta), axis=0)
            lw = log_gh_w + ll_g
            m = float(np.max(lw))
            w_post = np.exp(lw - m)
            z_norm = float(np.sum(w_post))
            total -= m + math.log(z_norm)
            w_post /= z_norm
            diff = p - y[idx, None]
            w_diff = diff @ w_post
            grad_b += X[idx].T @ w_diff
            grad_lsd += sd * float(np.sum(w_post * gh_z * np.sum(diff, axis=0)))
        return total, np.concatenate([grad_b, [grad_lsd]])

    b0, _, _, _ = logit_fit(y, X, ridge=1e-3)
    bounds = [(None, None)] * k + [(-8.0, 3.0)]
    res = minimize(
        nll_and_grad,
        np.concatenate([b0, [-1.0]]),
        jac=True,
        method="L-BFGS-B",
        bounds=bounds,
        options={"ftol": 1e-13, "gtol": 1e-8, "maxiter": 400},
    )
    params = res.x
    eps = 1e-5
    H = np.zeros((k + 1, k + 1))
    for i in range(k + 1):
        ei = np.zeros(k + 1)
        ei[i] = eps
        _, gp = nll_and_grad(params + ei)
        _, gm = nll_and_grad(params - ei)
        H[:, i] = (gp - gm) / (2.0 * eps)
    H = 0.5 * (H + H.T)
    # Use full joint covariance when log_sd is interior; fall back to beta block at boundary
    if -7.9 < params[k] < 2.9:
        cov_full = np.linalg.pinv(H)
        cov = cov_full[:k, :k]
    else:
        cov = np.linalg.pinv(H[:k, :k])
    se = np.sqrt(np.maximum(np.diag(cov), 0.0))
    z = np.where(se > 0, params[:k] / se, np.nan)
    pval = 2.0 * stats.norm.sf(np.abs(z))
    return params[:k], se, z, pval, float(math.exp(float(np.clip(params[k], -8.0, 3.0)))), float(-res.fun), bool(res.success)


def zscore(arr: np.ndarray) -> np.ndarray:
    s = float(np.std(arr))
    return (arr - float(np.mean(arr))) / (s if s > 1e-12 else 1.0)


def cluster_bootstrap_stat(rows: list[dict], cluster_fn, stat_fn, reps: int, rng: np.random.Generator) -> dict:
    by_cl: dict = defaultdict(list)
    for r in rows:
        by_cl[cluster_fn(r)].append(r)
    keys = sorted(by_cl.keys())
    n_cl = len(keys)
    vals: list[float] = []
    for _ in range(reps):
        drawn = rng.integers(0, n_cl, size=n_cl)
        sample: list[dict] = []
        for k_idx in drawn:
            sample.extend(by_cl[keys[int(k_idx)]])
        v = stat_fn(sample)
        if v is not None and math.isfinite(v):
            vals.append(float(v))
    if len(vals) < 10:
        return {"n_valid": len(vals), "ci95": None, "p_two_sided": None}
    arr = np.array(vals)
    lo, hi = np.percentile(arr, [2.5, 97.5])
    p_two = 2.0 * min(float(np.mean(arr <= 0.0)), float(np.mean(arr >= 0.0)))
    return {
        "n_valid": len(vals),
        "mean": round(float(arr.mean()), 4),
        "ci95": [round(float(lo), 4), round(float(hi), 4)],
        "p_two_sided": round(float(min(1.0, p_two)), 4),
    }


def audit_row_date_swaps(rows: list[dict]) -> dict:
    """Row-by-row check of tagondt and codadt against true_date (S06 DOY / S81A calendar)."""
    by_tag: dict[str, dict] = {}
    total_tagondt_swapped = 0
    total_codadt_swapped = 0
    total_either_swapped = 0
    for r in rows:
        td = r["true_date"]
        t_sw = r["tagondt_csv"][:10] != td
        c_sw = r["codadt_csv"][:10] != td
        e_sw = t_sw or c_sw
        total_tagondt_swapped += int(t_sw)
        total_codadt_swapped += int(c_sw)
        total_either_swapped += int(e_sw)
        entry = by_tag.setdefault(
            r["tag"],
            {
                "tag": r["tag"],
                "whale": r["whale"],
                "true_date": td,
                "total_rows": 0,
                "swapped_rows": 0,
                "valid_rows": 0,
                "csv_dates_seen": set(),
            },
        )
        entry["total_rows"] += 1
        entry["csv_dates_seen"].add(r["tagondt_csv"][:10])
        if e_sw:
            entry["swapped_rows"] += 1
        else:
            entry["valid_rows"] += 1

    swapped_tags = []
    for tag, info in sorted(by_tag.items()):
        if info["swapped_rows"] > 0:
            swapped_tags.append({
                "tag": info["tag"],
                "whale": info["whale"],
                "true_date": info["true_date"],
                "csv_dates_seen": sorted(info["csv_dates_seen"]),
                "swapped_rows": info["swapped_rows"],
                "valid_rows": info["valid_rows"],
                "total_rows": info["total_rows"],
            })

    return {
        "swapped_tags_n": len(swapped_tags),
        "total_tags_n": len(by_tag),
        "swapped_rows_n": total_either_swapped,
        "tagondt_swapped_rows_n": total_tagondt_swapped,
        "codadt_swapped_rows_n": total_codadt_swapped,
        "swapped_rows_pct": round(100.0 * total_either_swapped / len(rows), 2) if rows else 0.0,
        "tags": swapped_tags,
    }


def build_dataset(root: Path) -> tuple[list[dict], dict]:
    coart_csv = locate_file(root, "focal-coarticulation-metadata.csv", ("S58B", "coda-vowel-phonology", ""))
    codamd_csv = locate_file(root, "codamd.csv", ("S58B", "coda-vowel-phonology", ""))
    shane_xlsx = locate_file(root, "Shane_Annotations.xlsx", ("S81A", "DSWP", ""))

    shane = load_shane_xlsx(shane_xlsx)
    codamd: dict[int, dict[str, str]] = {}
    with codamd_csv.open(newline="") as f:
        for r in csv.DictReader(f):
            codamd[int(r["codanum"])] = r

    raw_rows: list[dict[str, str]] = []
    with coart_csv.open(newline="") as f:
        for r in csv.DictReader(f):
            raw_rows.append(r)

    tags_needed: set[str] = set()
    for r in raw_rows:
        pc = shane[int(r["prevcodanum"])]
        cc = shane[int(r["codanum"])]
        tags_needed.add(shane_to_s06_tag(pc["REC"], pc["Date"]))
        tags_needed.add(shane_to_s06_tag(cc["REC"], cc["Date"]))

    s06_map = load_s06_files(root, tags_needed)

    rows: list[dict] = []
    dt_mismatch_max = 0.0
    shane_doy_date_mismatches = 0
    for idx, r in enumerate(raw_rows):
        pcid = int(r["prevcodanum"])
        cid = int(r["codanum"])
        ps = shane[pcid]
        cs = shane[cid]
        ptag = shane_to_s06_tag(ps["REC"], ps["Date"])
        tag = shane_to_s06_tag(cs["REC"], cs["Date"])
        t_cur = float(cs["TsTo"])
        t_prev_start = float(ps["TsTo"])
        t_prev_end = t_prev_start + float(ps["Duration"])
        t_cur_end = t_cur + float(cs["Duration"])
        deltasec = float(r["deltasec"])
        dt_mismatch_max = max(dt_mismatch_max, abs((t_cur - t_prev_end) - deltasec))

        cur_k = sample_s06_causal(s06_map[tag], t_cur)
        prev_k = sample_s06_causal(s06_map[ptag], t_prev_end)
        cur_end_k = sample_s06_causal(s06_map[tag], t_cur_end)

        true_date = tag_to_true_date(tag)
        if shane_date_to_iso(cs["Date"]) != true_date:
            shane_doy_date_mismatches += 1
        cur_cmd = codamd.get(cid, {})
        prev_cmd = codamd.get(pcid, {})
        numpks = int(r["numpks"])
        prevnumpks = int(r["prevnumpks"])

        def flt(v: str) -> float:
            return float(v) if v not in ("", None) else math.nan

        def extract_icis(srec: dict[str, str], ncl: int) -> list[float]:
            vals: list[float] = []
            for k in range(1, ncl):
                raw_v = srec.get(f"ICI{k}", "")
                if raw_v not in ("", None):
                    vals.append(float(raw_v))
            return vals

        ncl_cur = int(float(cs["nClicks"]))
        ncl_prev = int(float(ps["nClicks"]))

        rows.append({
            "row_idx": idx,
            "whale": r["whale"],
            "coart": r["coart"],
            "prevhandv": r["prevhandvcat"],
            "handv": r["handvcat"],
            "subtype": r["handvsubtype"].strip(),
            "prevcodanum": pcid,
            "codanum": cid,
            "prevclicknum": int(r["prevclicknum"]),
            "clicknum": int(r["clicknum"]),
            "deltasec": deltasec,
            "duration": float(cs["Duration"]),
            "tsto": t_cur,
            "prev_tsto": t_prev_start,
            "nclicks_s81a": ncl_cur,
            "prev_nclicks_s81a": ncl_prev,
            "icis": extract_icis(cs, ncl_cur),
            "prev_icis": extract_icis(ps, ncl_prev),
            "prevf1pk": flt(r["prevf1pk"]),
            "f1pk": flt(r["f1pk"]),
            "prevspecpk": flt(r["prevspecpk"]),
            "specpk": flt(r["specpk"]),
            "prevnumpks": prevnumpks,
            "numpks": numpks,
            "match": mismatch_flag(r["handvcat"], numpks),
            "prevmatch": mismatch_flag(r["prevhandvcat"], prevnumpks),
            "is_change": 1.0 if r["coart"] in ("ia", "ai") else 0.0,
            "tagondt_csv": r["tagondt"],
            "codadt_csv": r["codadt"],
            "tag": tag,
            "ptag": ptag,
            "true_date": true_date,
            "dev_split": true_date < DEV_CUTOFF,
            "bout": cs.get("Bout", "").strip(),
            "pbout": ps.get("Bout", "").strip(),
            "same_bout": (cs.get("Bout", "").strip() == ps.get("Bout", "").strip()) and (tag == ptag),
            "codatype": cur_cmd.get("codatype", ""),
            "prevcodatype": prev_cmd.get("codatype", ""),
            "same_113": (cur_cmd.get("codatype") == "1+1+3" and prev_cmd.get("codatype") == "1+1+3"),
            "depth": cur_k["depth"],
            "pdepth": prev_k["depth"],
            "clast_depth": cur_end_k["depth"],
            "ddepth": cur_k["depth"] - prev_k["depth"],
            "dpdt": cur_k["dpdt"],
            "pdpdt": prev_k["dpdt"],
            "clast_dpdt": cur_end_k["dpdt"],
            "pitch": cur_k["pitch"],
            "ppitch": prev_k["pitch"],
            "clast_pitch": cur_end_k["pitch"],
            "in_bounds": cur_k["in_bounds"] and prev_k["in_bounds"],
        })

    by_prevcid: dict[int, list[dict]] = defaultdict(list)
    by_cid: dict[int, dict] = {}
    for r in rows:
        by_prevcid[r["prevcodanum"]].append(r)
        by_cid[r["codanum"]] = r

    for r in rows:
        nxt = by_prevcid.get(r["codanum"], [])
        if len(nxt) == 1:
            r["clast_f1pk"] = nxt[0]["prevf1pk"]
            r["clast_specpk"] = nxt[0]["prevspecpk"]
            r["clast_numpks"] = nxt[0]["prevnumpks"]
            r["clast_clicknum"] = nxt[0]["prevclicknum"]
            r["clast_match"] = mismatch_flag(r["handv"], nxt[0]["prevnumpks"])
            r["c1_minus_clast"] = r["f1pk"] - r["clast_f1pk"]
            r["c1_minus_clast_specpk"] = r["specpk"] - r["clast_specpk"]
        else:
            r["clast_f1pk"] = math.nan
            r["clast_specpk"] = math.nan
            r["clast_numpks"] = -1
            r["clast_clicknum"] = -1
            r["clast_match"] = math.nan
            r["c1_minus_clast"] = math.nan
            r["c1_minus_clast_specpk"] = math.nan
        # Attach previous coda's subtype when prevcodanum itself appears as a codanum
        prev_row = by_cid.get(r["prevcodanum"])
        r["prev_subtype_known"] = prev_row is not None
        r["prev_subtype"] = prev_row["subtype"] if prev_row is not None else None

    r_exact = [r for r in rows if 0 < r["deltasec"] < 10 and r["whale"] in R_FOUR_WHALES]
    meta = {
        "n_rows": len(rows),
        "n_unique_codanum": len(set(r["codanum"] for r in rows)),
        "same_tag_always": all(r["tag"] == r["ptag"] for r in rows),
        "s06_in_bounds": sum(1 for r in rows if r["in_bounds"]),
        "deltasec_vs_s81a_max_abs_err_s": round(dt_mismatch_max, 9),
        "shane_vs_s06_doy_date_mismatches": shane_doy_date_mismatches,
        "n_tags": len(s06_map),
        "n_dates_all": len(set(r["true_date"] for r in rows)),
        "n_dev_dates_all": len(set(r["true_date"] for r in rows if r["dev_split"])),
        "n_later_dates_all": len(set(r["true_date"] for r in rows if not r["dev_split"])),
        "n_dates_r_exact": len(set(r["true_date"] for r in r_exact)),
        "n_dev_dates_r_exact": len(set(r["true_date"] for r in r_exact if r["dev_split"])),
        "n_later_dates_r_exact": len(set(r["true_date"] for r in r_exact if not r["dev_split"])),
        "n_switch_dates_r_exact": len(set(r["true_date"] for r in r_exact if r["is_change"] == 1.0)),
        "n_whales": len(set(r["whale"] for r in rows)),
        "s58b_prevclicknum_vs_s81a_nclicks_mismatches_all": sum(1 for r in rows if r["prevclicknum"] != r["prev_nclicks_s81a"]),
        "s58b_prevclicknum_vs_s81a_nclicks_mismatches_r": sum(1 for r in r_exact if r["prevclicknum"] != r["prev_nclicks_s81a"]),
        "s06_fs_hz": {t: s06_map[t]["fs"] for t in sorted(s06_map)},
    }
    return rows, meta


def audit_cross_tag_duplicates(rows: list[dict], ici_tol_s: float = 0.001) -> dict:
    """Detect physical codas recorded on two same-day tags and credited to two focal whales."""
    codas: dict[int, dict] = {}
    r_cns: set[int] = set()
    for r in rows:
        in_r = 0 < r["deltasec"] < 10 and r["whale"] in R_FOUR_WHALES
        for cn, tag, whale, hv, tsto, ncl, icis in [
            (r["prevcodanum"], r["ptag"], r["whale"], r["prevhandv"], r["prev_tsto"], r["prev_nclicks_s81a"], r["prev_icis"]),
            (r["codanum"], r["tag"], r["whale"], r["handv"], r["tsto"], r["nclicks_s81a"], r["icis"]),
        ]:
            if in_r:
                r_cns.add(cn)
            if cn not in codas:
                codas[cn] = {
                    "codanum": cn,
                    "tag": tag,
                    "whale": whale,
                    "handv": hv,
                    "true_date": r["true_date"],
                    "tsto": tsto,
                    "nclicks": ncl,
                    "icis": icis,
                }

    by_dn: dict[tuple[str, int], list[dict]] = defaultdict(list)
    for cn in sorted(codas):
        c = codas[cn]
        if c["nclicks"] >= 3 and len(c["icis"]) == c["nclicks"] - 1:
            by_dn[(c["true_date"], c["nclicks"])].append(c)

    matched_pairs: list[dict] = []
    for (td, _), grp in sorted(by_dn.items()):
        if len(grp) < 2:
            continue
        for i in range(len(grp)):
            for j in range(i + 1, len(grp)):
                a, b = grp[i], grp[j]
                if a["tag"] == b["tag"]:
                    continue
                max_diff = max(abs(x - y) for x, y in zip(a["icis"], b["icis"]))
                if max_diff <= ici_tol_s:
                    matched_pairs.append({
                        "true_date": td,
                        "tag_a": a["tag"],
                        "whale_a": a["whale"],
                        "codanum_a": a["codanum"],
                        "vowel_a": a["handv"],
                        "tag_b": b["tag"],
                        "whale_b": b["whale"],
                        "codanum_b": b["codanum"],
                        "vowel_b": b["handv"],
                        "tsto_offset_s": round(b["tsto"] - a["tsto"], 4),
                        "max_ici_diff_ms": round(max_diff * 1000.0, 4),
                        "both_in_r_exact": (a["codanum"] in r_cns) and (b["codanum"] in r_cns),
                    })

    # Group into tag-pair exchanges
    exchanges: list[dict] = []
    by_tp: dict[tuple[str, str, str], list[dict]] = defaultdict(list)
    for m in matched_pairs:
        by_tp[(m["true_date"], m["tag_a"], m["tag_b"])].append(m)
    all_dup_cns: set[int] = set()
    r_dup_cns: set[int] = set()
    for (td, ta, tb), items in sorted(by_tp.items()):
        cns_a = sorted(x["codanum_a"] for x in items)
        cns_b = sorted(x["codanum_b"] for x in items)
        offs = [x["tsto_offset_s"] for x in items]
        all_dup_cns.update(cns_a)
        all_dup_cns.update(cns_b)
        if any(x["both_in_r_exact"] for x in items):
            r_dup_cns.update(cns_a)
            r_dup_cns.update(cns_b)
        exchanges.append({
            "true_date": td,
            "tag_a": ta,
            "whale_a": items[0]["whale_a"],
            "codanums_a": cns_a,
            "vowels_a": [x["vowel_a"] for x in items],
            "tag_b": tb,
            "whale_b": items[0]["whale_b"],
            "codanums_b": cns_b,
            "vowels_b": [x["vowel_b"] for x in items],
            "n_codas": len(items),
            "offset_mean_s": round(float(np.mean(offs)), 4),
            "offset_span_ms": round(float((max(offs) - min(offs)) * 1000.0), 3),
            "max_ici_diff_ms": round(max(x["max_ici_diff_ms"] for x in items), 4),
            "both_in_r_exact": all(x["both_in_r_exact"] for x in items),
        })

    r_exact = [r for r in rows if 0 < r["deltasec"] < 10 and r["whale"] in R_FOUR_WHALES]
    n_aff_r = sum(1 for r in r_exact if r["prevcodanum"] in r_dup_cns or r["codanum"] in r_dup_cns)
    n_aff_all_r_exch = sum(1 for r in rows if r["prevcodanum"] in r_dup_cns or r["codanum"] in r_dup_cns)
    n_aff_all_both = sum(1 for r in rows if r["prevcodanum"] in all_dup_cns or r["codanum"] in all_dup_cns)
    return {
        "n_exchanges": len(exchanges),
        "n_duplicate_coda_pairs": len(matched_pairs),
        "exchanges": exchanges,
        "r_exact_dup_codanums": sorted(r_dup_cns),
        "all_dup_codanums": sorted(all_dup_cns),
        "affected_pairs_r_exact_760": n_aff_r,
        "affected_pairs_all_from_r_exchange": n_aff_all_r_exch,
        "affected_pairs_all_1097": n_aff_all_both,
    }


def integrity_audit(rows: list[dict]) -> dict:
    r_exact = [r for r in rows if 0 < r["deltasec"] < 10 and r["whale"] in R_FOUR_WHALES]
    dt_lt_10_all = [r for r in rows if 0 < r["deltasec"] < 10]
    date_swap_all = audit_row_date_swaps(rows)
    date_swap_r = audit_row_date_swaps(r_exact)

    xbout_all = [r for r in rows if not r["same_bout"]]
    xbout_by_coart = {}
    for c in ("aa", "ia", "ai", "ii"):
        tot = sum(1 for r in rows if r["coart"] == c)
        xb = sum(1 for r in xbout_all if r["coart"] == c)
        xbout_by_coart[c] = {"cross_bout": xb, "total": tot, "pct": round(100.0 * xb / tot, 2)}

    subtype_by_coart = {}
    for c in ("aa", "ia", "ai", "ii"):
        tot = sum(1 for r in rows if r["coart"] == c)
        flagged = [r for r in rows if r["coart"] == c and r["subtype"] != ""]
        clean = [r for r in rows if r["coart"] == c and r["subtype"] == ""]
        subtype_by_coart[c] = {
            "flagged": len(flagged),
            "total": tot,
            "pct_flagged": round(100.0 * len(flagged) / tot, 2),
            "mismatch_in_flagged": int(sum(r["match"] == 1 for r in flagged)),
            "mismatch_in_clean": int(sum(r["match"] == 1 for r in clean)),
            "clean_total": len(clean),
            "clean_mismatch_pct": round(100.0 * sum(r["match"] == 1 for r in clean) / len(clean), 2),
        }

    ia_mismatches = [
        {
            "whale": r["whale"],
            "tag": r["tag"],
            "same_bout": r["same_bout"],
            "deltasec": round(r["deltasec"], 2),
            "subtype": r["subtype"],
            "codatype_pair": f"{r['prevcodatype']}->{r['codatype']}",
            "pdepth_m": round(r["pdepth"], 1),
            "depth_m": round(r["depth"], 1),
        }
        for r in rows
        if r["coart"] == "ia" and r["match"] == 1
    ]

    ns_flag = [r for r in rows if r["coart"] in ("aa", "ii") and r["subtype"] != ""]
    ns_cln = [r for r in rows if r["coart"] in ("aa", "ii") and r["subtype"] == ""]
    k_nsf, n_nsf = int(sum(r["match"] == 1 for r in ns_flag)), len(ns_flag)
    k_nsc, n_nsc = int(sum(r["match"] == 1 for r in ns_cln)), len(ns_cln)
    p_proxy = float(stats.fisher_exact([[k_nsf, n_nsf - k_nsf], [k_nsc, n_nsc - k_nsc]]).pvalue)

    ai_flag = [r for r in rows if r["coart"] == "ai" and r["subtype"] != ""]
    ai_cln = [r for r in rows if r["coart"] == "ai" and r["subtype"] == ""]
    k_aif, n_aif = int(sum(r["match"] == 1 for r in ai_flag)), len(ai_flag)
    k_aic, n_aic = int(sum(r["match"] == 1 for r in ai_cln)), len(ai_cln)
    p_ai_flag = float(stats.fisher_exact([[k_aif, n_aif - k_aif], [k_aic, n_aic - k_aic]]).pvalue)

    sw_fr = sum(1 for r in r_exact if r["is_change"] == 1.0 and r["subtype"] != "")
    sw_nr = sum(1 for r in r_exact if r["is_change"] == 1.0)
    st_fr = sum(1 for r in r_exact if r["is_change"] == 0.0 and r["subtype"] != "")
    st_nr = sum(1 for r in r_exact if r["is_change"] == 0.0)
    p_enrich_r = float(stats.fisher_exact([[sw_fr, sw_nr - sw_fr], [st_fr, st_nr - st_fr]]).pvalue)

    return {
        "date_swap": date_swap_all,
        "date_swap_r_exact": {
            "swapped_rows_n": date_swap_r["swapped_rows_n"],
            "total_rows_n": len(r_exact),
            "swapped_rows_pct": date_swap_r["swapped_rows_pct"],
        },
        "cross_tag_duplicates": audit_cross_tag_duplicates(rows),
        "cross_bout": {
            "n": len(xbout_all),
            "pct": round(100.0 * len(xbout_all) / len(rows), 2),
            "max_deltasec_s": round(max(r["deltasec"] for r in xbout_all), 2),
            "by_coart": xbout_by_coart,
        },
        "subtypes": {
            "total_flagged_all_1097": sum(1 for r in rows if r["subtype"] != ""),
            "total_flagged_dt_lt_10_all_whales": sum(1 for r in dt_lt_10_all if r["subtype"] != ""),
            "n_dt_lt_10_all_whales": len(dt_lt_10_all),
            "total_flagged_r_exact_760": sum(1 for r in r_exact if r["subtype"] != ""),
            "counts": dict(Counter(r["subtype"] for r in rows if r["subtype"] != "")),
            "by_coart": subtype_by_coart,
            "outcome_proxy_non_switching_aa_ii": {
                "flagged_mismatch": k_nsf,
                "flagged_n": n_nsf,
                "flagged_pct": round(100.0 * k_nsf / n_nsf, 2),
                "clean_mismatch": k_nsc,
                "clean_n": n_nsc,
                "clean_pct": round(100.0 * k_nsc / n_nsc, 2),
                "fisher_p": clean_float(float(f"{p_proxy:.6g}")),
            },
            "ai_flagged_vs_clean": {
                "flagged_mismatch": k_aif,
                "flagged_n": n_aif,
                "clean_mismatch": k_aic,
                "clean_n": n_aic,
                "fisher_p": clean_float(float(f"{p_ai_flag:.6g}")),
            },
            "r_exact_switch_enrichment": {
                "change_flagged": sw_fr,
                "change_n": sw_nr,
                "nochange_flagged": st_fr,
                "nochange_n": st_nr,
                "fisher_p": clean_float(float(f"{p_enrich_r:.6g}")),
            },
            "all_ia_mismatches_in_dataset": ia_mismatches,
        },
    }


def concentration_audit(rows: list[dict]) -> dict:
    def summarize_switches(sub: list[dict]) -> dict:
        sw = [r for r in sub if r["is_change"] == 1.0]
        by_w = dict(Counter(r["whale"] for r in sw).most_common())
        pf = by_w.get("PINCHY", 0) + by_w.get("FORK", 0)
        return {
            "n_pairs": len(sub),
            "n_dates": len(set(r["true_date"] for r in sub)),
            "n_switches": len(sw),
            "ia": sum(1 for r in sw if r["coart"] == "ia"),
            "ai": sum(1 for r in sw if r["coart"] == "ai"),
            "pinchy_fork": pf,
            "pinchy_fork_pct": round(100.0 * pf / len(sw), 2) if sw else None,
            "other_whales_switches": len(sw) - pf,
            "by_whale": by_w,
        }

    r_sub = [r for r in rows if 0 < r["deltasec"] < 10 and r["whale"] in R_FOUR_WHALES]
    r_clean = [r for r in r_sub if r["subtype"] == "" and r["same_bout"]]
    s113 = [r for r in rows if r["same_113"]]
    return {
        "all_1097": summarize_switches(rows),
        "r_exact_760": summarize_switches(r_sub),
        "r_clean_745": summarize_switches(r_clean),
        "same_113_all": summarize_switches(s113),
        "same_113_dP_le_5m": summarize_switches([r for r in s113 if abs(r["ddepth"]) <= 5.0]),
        "same_113_dP_le_2m": summarize_switches([r for r in s113 if abs(r["ddepth"]) <= 2.0]),
        "same_113_dP_le_1m": summarize_switches([r for r in s113 if abs(r["ddepth"]) <= 1.0]),
        "same_113_both_ge_40m": summarize_switches([r for r in s113 if r["depth"] >= 40.0 and r["pdepth"] >= 40.0]),
        "date_splits": {
            "r_exact_dev": summarize_switches([r for r in r_sub if r["dev_split"]]),
            "r_exact_later": summarize_switches([r for r in r_sub if not r["dev_split"]]),
            "all_dev": summarize_switches([r for r in rows if r["dev_split"]]),
            "all_later": summarize_switches([r for r in rows if not r["dev_split"]]),
        },
    }


def fit_match_suite(
    sub: list[dict],
    ykey: str,
    dkey: str,
    dpkey: str,
    pkey: str,
    run_exact_r: bool,
    boot_reps: int,
    rng: np.random.Generator,
    bout_key: str = "bout",
) -> dict:
    sub_v = [r for r in sub if math.isfinite(r[ykey])]
    y = np.array([r[ykey] for r in sub_v])
    chg = np.array([r["is_change"] for r in sub_v])
    hv_i = np.array([1.0 if r["handv"] == "i" else 0.0 for r in sub_v])
    phv_i = np.array([1.0 if r["prevhandv"] == "i" else 0.0 for r in sub_v])
    v_target = phv_i if ykey == "prevmatch" else hv_i
    logp = zscore(np.log(np.maximum([r[dkey] for r in sub_v], 0.0) + 10.0))
    dep = zscore(np.array([r[dkey] for r in sub_v]))
    dpdt = zscore(np.array([r[dpkey] for r in sub_v]))
    pitch = zscore(np.array([r[pkey] for r in sub_v]))
    grps = [r["whale"] for r in sub_v]

    out: dict = {"n": len(sub_v), "n_change": int(chg.sum()), "n_mismatch": int(y.sum())}

    def pack_glmm(b, se, z, p, sd, ll, ok):
        return {
            "beta_change": round(float(b[1]), 4),
            "se": round(float(se[1]), 4),
            "wald_ci95": [round(float(b[1] - 1.96 * se[1]), 4), round(float(b[1] + 1.96 * se[1]), 4)],
            "z": round(float(z[1]), 3),
            "p": clean_float(float(f"{p[1]:.6g}")),
            "sd_whale": round(float(sd), 4),
            "loglik": round(float(ll), 4),
            "converged": ok,
        }

    if run_exact_r:
        XA = np.column_stack([np.ones(len(sub_v)), chg, hv_i, phv_i])
        out["glmm_exact_r_gh101"] = pack_glmm(*glmm_ri_logit(y, XA, grps, n_gh=101))
        out["glmm_exact_r_gh201"] = pack_glmm(*glmm_ri_logit(y, XA, grps, n_gh=201))
        XA_d = np.column_stack([np.ones(len(sub_v)), chg, hv_i, phv_i, logp, logp * v_target])
        out["glmm_exact_r_plus_depth"] = pack_glmm(*glmm_ri_logit(y, XA_d, grps, n_gh=101))
        XA_dp = np.column_stack([np.ones(len(sub_v)), chg, hv_i, phv_i, logp, dep, logp * v_target, dpdt, pitch])
        out["glmm_exact_r_plus_depth_linP_posture"] = pack_glmm(*glmm_ri_logit(y, XA_dp, grps, n_gh=101))

    XB = np.column_stack([np.ones(len(sub_v)), chg, v_target])
    out["glmm_pooled_raw_gh101"] = pack_glmm(*glmm_ri_logit(y, XB, grps, n_gh=101))
    out["glmm_pooled_raw_gh201"] = pack_glmm(*glmm_ri_logit(y, XB, grps, n_gh=201))
    XC = np.column_stack([np.ones(len(sub_v)), chg, v_target, logp, logp * v_target])
    out["glmm_pooled_plus_depth"] = pack_glmm(*glmm_ri_logit(y, XC, grps, n_gh=101))
    XD = np.column_stack([np.ones(len(sub_v)), chg, v_target, logp, dep, logp * v_target, dpdt, pitch])
    out["glmm_pooled_plus_depth_linP_posture"] = pack_glmm(*glmm_ri_logit(y, XD, grps, n_gh=101))

    if ykey == "prevmatch":
        a_chg = [r for r in sub_v if r["coart"] == "ai"]
        a_sty = [r for r in sub_v if r["coart"] == "aa"]
        i_chg = [r for r in sub_v if r["coart"] == "ia"]
        i_sty = [r for r in sub_v if r["coart"] == "ii"]
    else:
        a_chg = [r for r in sub_v if r["coart"] == "ia"]
        a_sty = [r for r in sub_v if r["coart"] == "aa"]
        i_chg = [r for r in sub_v if r["coart"] == "ai"]
        i_sty = [r for r in sub_v if r["coart"] == "ii"]

    def dir_summary(sw_r: list[dict], st_r: list[dict]) -> dict:
        k1 = int(sum(r[ykey] == 1 for r in sw_r))
        n1 = len(sw_r)
        k0 = int(sum(r[ykey] == 1 for r in st_r))
        n0 = len(st_r)
        fp = float(stats.fisher_exact([[k1, n1 - k1], [k0, n0 - k0]]).pvalue) if (n1 > 0 and n0 > 0) else math.nan
        comb = sw_r + st_r
        dep_b, dep_p = None, None
        if n1 >= 2 and n0 >= 2 and k1 > 0 and k1 < n1 and k0 > 0:
            yc = np.array([r[ykey] for r in comb])
            isc = np.array([1.0 if i < n1 else 0.0 for i in range(len(comb))])
            lp = zscore(np.log(np.maximum([r[dkey] for r in comb], 0.0) + 10.0))
            dp = zscore(np.array([r[dkey] for r in comb]))
            ws = sorted(set(r["whale"] for r in comb))
            Wc = np.column_stack([[1.0 if r["whale"] == w else 0.0 for r in comb] for w in ws[1:]]) if len(ws) > 1 else np.empty((len(comb), 0))
            Xc = np.column_stack([np.ones(len(comb)), isc, lp, dp, Wc])
            bc, _, _, pc = logit_fit(yc, Xc, ridge=1e-3)
            dep_b = round(float(bc[1]), 4)
            dep_p = clean_float(float(f"{pc[1]:.6g}"))
        return {
            "switch_mismatch": k1,
            "switch_n": n1,
            "switch_pct": round(100.0 * k1 / n1, 2) if n1 else None,
            "stay_mismatch": k0,
            "stay_n": n0,
            "stay_pct": round(100.0 * k0 / n0, 2) if n0 else None,
            "fisher_p": clean_float(float(f"{fp:.6g}")) if math.isfinite(fp) else None,
            "depth_linP_wfe_logit_beta": dep_b,
            "depth_linP_wfe_logit_p": dep_p,
        }

    out["a_vowel"] = dir_summary(a_chg, a_sty)
    out["i_vowel"] = dir_summary(i_chg, i_sty)

    if boot_reps > 0:
        def pooled_depth_wfe_ridge_stat(sample: list[dict]) -> float | None:
            ys = np.array([r[ykey] for r in sample])
            chgs = np.array([r["is_change"] for r in sample])
            if ys.sum() < 2 or chgs.sum() < 2 or (len(sample) - chgs.sum()) < 2:
                return None
            vt = np.array([1.0 if (r["prevhandv"] if ykey == "prevmatch" else r["handv"]) == "i" else 0.0 for r in sample])
            lp = zscore(np.log(np.maximum([r[dkey] for r in sample], 0.0) + 10.0))
            ws = sorted(set(r["whale"] for r in sample))
            W = np.column_stack([[1.0 if r["whale"] == w else 0.0 for r in sample] for w in ws[1:]]) if len(ws) > 1 else np.empty((len(sample), 0))
            X = np.column_stack([np.ones(len(sample)), chgs, vt, lp, lp * vt, W])
            b, _, _, _ = logit_fit(ys, X, ridge=1e-2)
            return float(b[1])

        out["boot_wfe_ridge001_pooled_plus_depth_by_date"] = cluster_bootstrap_stat(
            sub_v, lambda r: r["true_date"], pooled_depth_wfe_ridge_stat, boot_reps, rng
        )
        out["boot_wfe_ridge001_pooled_plus_depth_by_bout"] = cluster_bootstrap_stat(
            sub_v, lambda r: (r["tag"], r[bout_key]), pooled_depth_wfe_ridge_stat, boot_reps, rng
        )
    return out


def power_analysis_clean(r_clean: list[dict], r_clean_match_res: dict, n_sims: int, rng: np.random.Generator) -> dict:
    """Analytical upper bounds and parametric power simulation on the clean R subset (n = 745)."""
    p0_aa = 9.0 / 435.0
    odds0 = p0_aa / (1.0 - p0_aa)
    ub_19 = 1.0 - (0.025) ** (1.0 / 19.0)
    ub_40 = 1.0 - (0.025) ** (1.0 / 40.0)

    y = np.array([r["match"] for r in r_clean])
    hv = np.array([1.0 if r["handv"] == "i" else 0.0 for r in r_clean])
    chg = np.array([r["is_change"] for r in r_clean])
    lp = zscore(np.log(np.maximum([r["depth"] for r in r_clean], 0.0) + 10.0))
    whales = sorted(set(r["whale"] for r in r_clean))
    W = np.column_stack([[1.0 if r["whale"] == w else 0.0 for r in r_clean] for w in whales[1:]])

    # Baseline null probability model including depth*vowel + whale FE
    X0_d = np.column_stack([np.ones(len(r_clean)), hv, lp, lp * hv, W])
    b0_d, _, _, _ = logit_fit(y, X0_d, ridge=1e-4)
    eta0_d = X0_d @ b0_d

    X_pool_raw = np.column_stack([np.ones(len(r_clean)), chg, hv, W])
    X_pool_d = np.column_stack([np.ones(len(r_clean)), chg, hv, lp, lp * hv, W])
    idx_ia = np.array([r["coart"] == "ia" for r in r_clean])
    idx_aa = np.array([r["coart"] == "aa" for r in r_clean])
    idx_ai = np.array([r["coart"] == "ai" for r in r_clean])
    idx_ii = np.array([r["coart"] == "ii" for r in r_clean])

    sim_out = {}
    for label, beta_true in [("at_pooled_beta_1_033", 1.0333), ("at_exact_r_beta_1_306", 1.3062)]:
        p_imp = (odds0 * math.exp(beta_true)) / (1.0 + odds0 * math.exp(beta_true))
        p_sim = 1.0 / (1.0 + np.exp(-(eta0_d + beta_true * chg)))
        hit_raw = 0
        hit_depth = 0
        hit_joint = 0
        for _ in range(n_sims):
            ys = rng.binomial(1, p_sim).astype(float)
            br, _, _, pr = logit_fit(ys, X_pool_raw, ridge=1e-4)
            if br[1] > 0 and pr[1] < 0.05:
                hit_raw += 1
            bd, _, _, pd = logit_fit(ys, X_pool_d, ridge=1e-4)
            if bd[1] > 0 and pd[1] < 0.05:
                hit_depth += 1
            k_ia, n_ia = int(ys[idx_ia].sum()), int(idx_ia.sum())
            k_aa, n_aa = int(ys[idx_aa].sum()), int(idx_aa.sum())
            k_ai, n_ai = int(ys[idx_ai].sum()), int(idx_ai.sum())
            k_ii, n_ii = int(ys[idx_ii].sum()), int(idx_ii.sum())
            p_ia = stats.fisher_exact([[k_ia, n_ia - k_ia], [k_aa, n_aa - k_aa]]).pvalue
            p_ai = stats.fisher_exact([[k_ai, n_ai - k_ai], [k_ii, n_ii - k_ii]]).pvalue
            if (k_ia / n_ia > k_aa / n_aa) and (k_ai / n_ai > k_ii / n_ii) and p_ia < 0.05 and p_ai < 0.05:
                hit_joint += 1
        sim_out[label] = {
            "beta_true": beta_true,
            "implied_ia_rate_pct": round(100.0 * p_imp, 2),
            "prob_zero_of_19_ia": round((1.0 - p_imp) ** 19, 4),
            "power_pooled_raw_wfe_p05": round(hit_raw / n_sims, 3),
            "power_pooled_plus_depth_wfe_p05": round(hit_depth / n_sims, 3),
            "power_both_directions_fisher_p05": round(hit_joint / n_sims, 3),
        }

    b_raw = r_clean_match_res["glmm_pooled_raw_gh101"]["beta_change"]
    se_raw = r_clean_match_res["glmm_pooled_raw_gh101"]["se"]
    b_d = r_clean_match_res["glmm_pooled_plus_depth"]["beta_change"]
    se_d = r_clean_match_res["glmm_pooled_plus_depth"]["se"]
    return {
        "n_sims": n_sims,
        "clean_aa_rate_pct": round(100.0 * p0_aa, 2),
        "expected_ia_mismatches_in_19_under_null": round(19.0 * p0_aa, 3),
        "prob_zero_of_19_ia_under_null": round((1.0 - p0_aa) ** 19, 4),
        "clopper_pearson_95_upper_0_of_19_pct": round(100.0 * ub_19, 2),
        "clopper_pearson_95_upper_0_of_40_pct": round(100.0 * ub_40, 2),
        "r_clean_glmm_pooled_raw_wald95": [round(b_raw - 1.96 * se_raw, 4), round(b_raw + 1.96 * se_raw, 4)],
        "r_clean_glmm_pooled_plus_depth_wald95": [round(b_d - 1.96 * se_d, 4), round(b_d + 1.96 * se_d, 4)],
        "simulations": sim_out,
    }


def paired_c1_vs_clast_mcnemar(sub: list[dict]) -> dict:
    """Exact paired comparison (McNemar) of Click 1 vs Last Click mismatch on codas with both clicks."""
    paired = [r for r in sub if math.isfinite(r["match"]) and math.isfinite(r["clast_match"])]
    missing = [r for r in sub if math.isfinite(r["match"]) and not math.isfinite(r["clast_match"])]
    out = {
        "n_paired": len(paired),
        "n_missing": len(missing),
        "missing_by_coart": dict(Counter(r["coart"] for r in missing)),
        "by_coart": {},
    }
    for c in ("aa", "ia", "ai", "ii"):
        cs = [r for r in paired if r["coart"] == c]
        c1_only = sum(1 for r in cs if r["match"] == 1 and r["clast_match"] == 0)
        cl_only = sum(1 for r in cs if r["match"] == 0 and r["clast_match"] == 1)
        both_m = sum(1 for r in cs if r["match"] == 1 and r["clast_match"] == 1)
        both_0 = sum(1 for r in cs if r["match"] == 0 and r["clast_match"] == 0)
        out["by_coart"][c] = {
            "n": len(cs),
            "c1_mismatch": c1_only + both_m,
            "clast_mismatch": cl_only + both_m,
            "c1_only": c1_only,
            "clast_only": cl_only,
            "both_mismatch": both_m,
            "both_match": both_0,
            "exact_mcnemar_p": clean_float(float(f"{exact_mcnemar_p(c1_only, cl_only):.6g}")),
        }
    return out


def hydrostatic_scaling_audit(rows: list[dict]) -> dict:
    def spearman_block(sub: list[dict]) -> dict:
        dep = np.array([r["depth"] for r in sub])
        f1 = np.array([r["f1pk"] for r in sub])
        res = stats.spearmanr(dep, f1)
        sh = [r["f1pk"] for r in sub if r["depth"] < 20.0]
        dp = [r["f1pk"] for r in sub if r["depth"] >= 40.0]
        return {
            "n": len(sub),
            "spearman_rho": round(float(res.statistic), 4),
            "p": clean_float(float(f"{res.pvalue:.6g}")),
            "mean_lt20m_hz": round(float(np.mean(sh)), 1) if sh else None,
            "n_lt20m": len(sh),
            "mean_ge40m_hz": round(float(np.mean(dp)), 1) if dp else None,
            "n_ge40m": len(dp),
        }

    aa_all = [r for r in rows if r["coart"] == "aa"]
    ii_all = [r for r in rows if r["coart"] == "ii"]
    aa_113 = [r for r in aa_all if r["same_113"]]
    ii_113 = [r for r in ii_all if r["same_113"]]

    by_w = defaultdict(list)
    for r in aa_113:
        by_w[r["whale"]].append(r)
    within_whale = {}
    for w, rs in sorted(by_w.items()):
        deps = [r["depth"] for r in rs]
        if len(rs) >= 10 and (max(deps) - min(deps)) >= 20.0:
            res = stats.spearmanr(deps, [r["f1pk"] for r in rs])
            within_whale[w] = {
                "n": len(rs),
                "depth_span_m": round(max(deps) - min(deps), 1),
                "spearman_rho": round(float(res.statistic), 4),
                "p": clean_float(float(f"{res.pvalue:.6g}")),
            }

    lag1 = {}
    for c, pool in [("aa", aa_113), ("ii", ii_113)]:
        sub = [r for r in pool if abs(r["ddepth"]) <= 2.0 and r["same_bout"]]
        res = stats.spearmanr([r["prevf1pk"] for r in sub], [r["f1pk"] for r in sub])
        lag1[c] = {"n": len(sub), "spearman_rho": round(float(res.statistic), 4), "p": clean_float(float(f"{res.pvalue:.6g}"))}

    return {
        "all_aa": spearman_block(aa_all),
        "all_ii": spearman_block(ii_all),
        "same_113_aa_all": spearman_block(aa_113),
        "same_113_aa_dev": spearman_block([r for r in aa_113 if r["dev_split"]]),
        "same_113_aa_later": spearman_block([r for r in aa_113 if not r["dev_split"]]),
        "same_113_aa_excl_sw061b": spearman_block([r for r in aa_113 if r["tag"] != "sw15_061b"]),
        "same_113_aa_descending": spearman_block([r for r in aa_113 if r["dpdt"] > 0.1]),
        "same_113_aa_level": spearman_block([r for r in aa_113 if abs(r["dpdt"]) <= 0.1]),
        "same_113_aa_ascending": spearman_block([r for r in aa_113 if r["dpdt"] < -0.1]),
        "same_113_aa_within_whale": within_whale,
        "same_113_ii_all": spearman_block(ii_113),
        "lag1_const_depth_2m_113": lag1,
    }


def continuous_spectral_audit(rows: list[dict], boot_reps: int, rng: np.random.Generator) -> dict:
    def pair_ols_suite(
        sub: list[dict],
        c_sw: str,
        c_st: str,
        ycol: str,
        dcol: str,
        dpcol: str,
        pcol: str,
        bcol: str,
        do_boot: bool,
        add_dur_clicks: bool = False,
    ) -> dict:
        comb = [r for r in sub if r["coart"] in (c_sw, c_st)]
        sw = [r for r in comb if r["coart"] == c_sw]
        st = [r for r in comb if r["coart"] == c_st]
        if len(sw) < 2 or len(st) < 2:
            return {"n_sw": len(sw), "n_st": len(st)}
        y = np.array([r[ycol] for r in comb])
        is_sw = np.array([1.0 if r["coart"] == c_sw else 0.0 for r in comb])
        dep = np.array([r[dcol] for r in comb])
        logp = np.log(np.maximum(dep, 0.0) + 10.0)
        dpdt = np.array([r[dpcol] for r in comb])
        pitch = np.array([r[pcol] for r in comb])
        whales = sorted(set(r["whale"] for r in comb))
        W = np.column_stack([[1.0 if r["whale"] == w else 0.0 for r in comb] for w in whales[1:]]) if len(whales) > 1 else np.empty((len(comb), 0))

        b_raw, _, p_raw = ols_fit(y, np.column_stack([np.ones(len(comb)), is_sw]))
        b_d, se_d, p_d = ols_fit(y, np.column_stack([np.ones(len(comb)), is_sw, logp, dep]))
        b_dpw, se_dpw, p_dpw = ols_fit(y, np.column_stack([np.ones(len(comb)), is_sw, logp, dep, dpdt, pitch, W]))

        res = {
            "n_sw": len(sw),
            "n_st": len(st),
            "raw_hz": round(float(b_raw[1]), 1),
            "raw_p": clean_float(float(f"{p_raw[1]:.6g}")),
            "plus_depth_hz": round(float(b_d[1]), 1),
            "plus_depth_se": round(float(se_d[1]), 1),
            "plus_depth_p": clean_float(float(f"{p_d[1]:.6g}")),
            "plus_depth_post_wfe_hz": round(float(b_dpw[1]), 1),
            "plus_depth_post_wfe_se": round(float(se_dpw[1]), 1),
            "plus_depth_post_wfe_p": clean_float(float(f"{p_dpw[1]:.6g}")),
        }

        # Strict within-bout fixed effects grouped by the TARGET coda's bout (bcol: 'bout' or 'pbout')
        by_b = defaultdict(list)
        for r in comb:
            by_b[(r["tag"], r[bcol])].append(r)
        mixed = [r for _, rs in sorted(by_b.items()) if len(set(x["coart"] for x in rs)) == 2 for r in rs]
        bouts = sorted(set((r["tag"], r[bcol]) for r in mixed))
        if len(bouts) >= 1 and sum(1 for r in mixed if r["coart"] == c_sw) >= 2:
            ym = np.array([r[ycol] for r in mixed])
            is_swm = np.array([1.0 if r["coart"] == c_sw else 0.0 for r in mixed])
            depm = np.array([r[dcol] for r in mixed])
            logpm = np.log(np.maximum(depm, 0.0) + 10.0)
            Bm = np.column_stack([[1.0 if (r["tag"], r[bcol]) == b_ else 0.0 for r in mixed] for b_ in bouts[1:]]) if len(bouts) > 1 else np.empty((len(mixed), 0))
            Xm = np.column_stack([np.ones(len(mixed)), is_swm, logpm, depm, Bm])
            bm, sem, pm = ols_fit(ym, Xm)
            res["bout_fe_plus_depth"] = {
                "bout_key": bcol,
                "n_bouts": len(bouts),
                "n_sw": int(is_swm.sum()),
                "n_st": len(mixed) - int(is_swm.sum()),
                "beta_hz": round(float(bm[1]), 1),
                "se": round(float(sem[1]), 1),
                "p": clean_float(float(f"{pm[1]:.6g}")),
            }
            if add_dur_clicks:
                durm = np.array([r["duration"] for r in mixed])
                nclm = np.array([float(r["nclicks_s81a"]) for r in mixed])
                Xmdc = np.column_stack([np.ones(len(mixed)), is_swm, logpm, depm, durm, nclm, Bm])
                bmdc, semdc, pmdc = ols_fit(ym, Xmdc)
                res["bout_fe_plus_depth_dur_clicks"] = {
                    "beta_hz": round(float(bmdc[1]), 1),
                    "se": round(float(semdc[1]), 1),
                    "p": clean_float(float(f"{pmdc[1]:.6g}")),
                }
            if do_boot and boot_reps > 0:
                def bout_fe_stat(sample: list[dict]) -> float | None:
                    sb = defaultdict(list)
                    for rr in sample:
                        sb[(rr["tag"], rr[bcol])].append(rr)
                    mx = [rr for _, rs in sb.items() if len(set(x["coart"] for x in rs)) == 2 for rr in rs]
                    bs = sorted(set((rr["tag"], rr[bcol]) for rr in mx))
                    if len(bs) < 1 or sum(1 for rr in mx if rr["coart"] == c_sw) < 2:
                        return None
                    yy = np.array([rr[ycol] for rr in mx])
                    sws = np.array([1.0 if rr["coart"] == c_sw else 0.0 for rr in mx])
                    dd = np.array([rr[dcol] for rr in mx])
                    llp = np.log(np.maximum(dd, 0.0) + 10.0)
                    BB = np.column_stack([[1.0 if (rr["tag"], rr[bcol]) == b_ else 0.0 for rr in mx] for b_ in bs[1:]]) if len(bs) > 1 else np.empty((len(mx), 0))
                    XX = np.column_stack([np.ones(len(mx)), sws, llp, dd, BB])
                    bb, _, _ = ols_fit(yy, XX)
                    return float(bb[1])

                res["bout_fe_plus_depth"]["boot_by_bout"] = cluster_bootstrap_stat(
                    mixed, lambda r: (r["tag"], r[bcol]), bout_fe_stat, boot_reps, rng
                )
        if do_boot and boot_reps > 0:
            def dpw_stat(sample: list[dict]) -> float | None:
                sws = np.array([1.0 if rr["coart"] == c_sw else 0.0 for rr in sample])
                if sws.sum() < 2 or (len(sample) - sws.sum()) < 2:
                    return None
                yy = np.array([rr[ycol] for rr in sample])
                dd = np.array([rr[dcol] for rr in sample])
                llp = np.log(np.maximum(dd, 0.0) + 10.0)
                dpd = np.array([rr[dpcol] for rr in sample])
                pt = np.array([rr[pcol] for rr in sample])
                ws = sorted(set(rr["whale"] for rr in sample))
                WW = np.column_stack([[1.0 if rr["whale"] == w else 0.0 for rr in sample] for w in ws[1:]]) if len(ws) > 1 else np.empty((len(sample), 0))
                XX = np.column_stack([np.ones(len(sample)), sws, llp, dd, dpd, pt, WW])
                bb, _, _ = ols_fit(yy, XX)
                return float(bb[1])

            res["boot_dpw_by_date"] = cluster_bootstrap_stat(comb, lambda r: r["true_date"], dpw_stat, boot_reps, rng)
            res["boot_dpw_by_bout"] = cluster_bootstrap_stat(comb, lambda r: (r["tag"], r[bcol]), dpw_stat, boot_reps, rng)
        return res

    r_sub = [r for r in rows if 0 < r["deltasec"] < 10 and r["whale"] in R_FOUR_WHALES]
    r_clean = [r for r in r_sub if r["subtype"] == "" and r["same_bout"]]
    all_clean = [r for r in rows if r["subtype"] == "" and r["same_bout"]]
    clean_113 = [r for r in all_clean if r["same_113"]]

    def c1_clast_block(sub: list[dict]) -> dict:
        out = {}
        for c in ("aa", "ia", "ai", "ii"):
            cs = [r for r in sub if r["coart"] == c and math.isfinite(r["c1_minus_clast"])]
            vals = np.array([r["c1_minus_clast"] for r in cs])
            if len(vals) == 0:
                continue
            wp = float(stats.wilcoxon(vals).pvalue) if len(vals) >= 6 and np.any(vals != 0) else math.nan
            out[c] = {
                "n": len(vals),
                "mean_hz": round(float(vals.mean()), 1),
                "median_hz": round(float(np.median(vals)), 1),
                "wilcoxon_p": clean_float(float(f"{wp:.6g}")) if math.isfinite(wp) else None,
            }
        for sw_c, st_c in [("ia", "aa"), ("ai", "ii")]:
            v1 = [r["c1_minus_clast"] for r in sub if r["coart"] == sw_c and math.isfinite(r["c1_minus_clast"])]
            v0 = [r["c1_minus_clast"] for r in sub if r["coart"] == st_c and math.isfinite(r["c1_minus_clast"])]
            if len(v1) >= 2 and len(v0) >= 2:
                mw = stats.mannwhitneyu(v1, v0, alternative="two-sided")
                out[f"mw_{sw_c}_vs_{st_c}_p"] = clean_float(float(f"{mw.pvalue:.6g}"))
                out[f"diff_{sw_c}_minus_{st_c}_hz"] = round(float(np.mean(v1) - np.mean(v0)), 1)
        return out

    mixed_113_ia = []
    by_b = defaultdict(list)
    for r in clean_113:
        if r["coart"] in ("ia", "aa"):
            by_b[(r["tag"], r["bout"])].append(r)
    for _, rs in sorted(by_b.items()):
        if len(set(x["coart"] for x in rs)) == 2:
            mixed_113_ia.extend(rs)

    mixed_113_ai = []
    by_b2 = defaultdict(list)
    for r in clean_113:
        if r["coart"] in ("ai", "ii"):
            by_b2[(r["tag"], r["bout"])].append(r)
    for _, rs in sorted(by_b2.items()):
        if len(set(x["coart"] for x in rs)) == 2:
            mixed_113_ai.extend(rs)

    dt_bins = {}
    for bname, filt in [
        ("0_to_3s", lambda r: r["same_bout"] and r["subtype"] == "" and 0 < r["deltasec"] <= 3.0),
        ("3_to_6s", lambda r: r["same_bout"] and r["subtype"] == "" and 3.0 < r["deltasec"] <= 6.0),
        ("6_to_10s", lambda r: r["same_bout"] and r["subtype"] == "" and 6.0 < r["deltasec"] < 10.0),
        ("ge_10s_same_bout", lambda r: r["same_bout"] and r["subtype"] == "" and r["deltasec"] >= 10.0),
        ("cross_bout_clean", lambda r: (not r["same_bout"]) and r["subtype"] == ""),
    ]:
        bsub = [r for r in rows if filt(r)]
        dt_bins[bname] = {
            "ia_vs_aa": pair_ols_suite(bsub, "ia", "aa", "f1pk", "depth", "dpdt", "pitch", "bout", False),
            "ai_vs_ii": pair_ols_suite(bsub, "ai", "ii", "f1pk", "depth", "dpdt", "pitch", "bout", False),
        }

    return {
        "all_1097_forward": {
            "ia_vs_aa": pair_ols_suite(rows, "ia", "aa", "f1pk", "depth", "dpdt", "pitch", "bout", True),
            "ai_vs_ii": pair_ols_suite(rows, "ai", "ii", "f1pk", "depth", "dpdt", "pitch", "bout", True),
        },
        "all_1097_backward": {
            "ai_vs_aa_prev": pair_ols_suite(rows, "ai", "aa", "prevf1pk", "pdepth", "pdpdt", "ppitch", "pbout", False),
            "ia_vs_ii_prev": pair_ols_suite(rows, "ia", "ii", "prevf1pk", "pdepth", "pdpdt", "ppitch", "pbout", False),
        },
        "r_clean_745_forward": {
            "ia_vs_aa": pair_ols_suite(r_clean, "ia", "aa", "f1pk", "depth", "dpdt", "pitch", "bout", True, add_dur_clicks=True),
            "ai_vs_ii": pair_ols_suite(r_clean, "ai", "ii", "f1pk", "depth", "dpdt", "pitch", "bout", True, add_dur_clicks=True),
        },
        "r_clean_745_specpk_forward": {
            "ia_vs_aa": pair_ols_suite(r_clean, "ia", "aa", "specpk", "depth", "dpdt", "pitch", "bout", False),
            "ai_vs_ii": pair_ols_suite(r_clean, "ai", "ii", "specpk", "depth", "dpdt", "pitch", "bout", False),
        },
        "all_clean_same_bout_forward": {
            "ia_vs_aa": pair_ols_suite(all_clean, "ia", "aa", "f1pk", "depth", "dpdt", "pitch", "bout", True),
            "ai_vs_ii": pair_ols_suite(all_clean, "ai", "ii", "f1pk", "depth", "dpdt", "pitch", "bout", True),
        },
        "all_clean_same_bout_specpk_forward": {
            "ia_vs_aa": pair_ols_suite(all_clean, "ia", "aa", "specpk", "depth", "dpdt", "pitch", "bout", False),
            "ai_vs_ii": pair_ols_suite(all_clean, "ai", "ii", "specpk", "depth", "dpdt", "pitch", "bout", False),
        },
        "clean_113_same_bout_forward": {
            "ia_vs_aa": pair_ols_suite(clean_113, "ia", "aa", "f1pk", "depth", "dpdt", "pitch", "bout", True),
            "ai_vs_ii": pair_ols_suite(clean_113, "ai", "ii", "f1pk", "depth", "dpdt", "pitch", "bout", True),
        },
        "within_coda_c1_minus_clast": {
            "all_with_clast": c1_clast_block(rows),
            "r_clean_745": c1_clast_block(r_clean),
            "clean_same_bout": c1_clast_block(all_clean),
            "clean_113_dP_le_2m_all_bouts": c1_clast_block([r for r in clean_113 if abs(r["ddepth"]) <= 2.0]),
            "clean_113_mixed_bouts_ia_aa": c1_clast_block(mixed_113_ia),
            "clean_113_mixed_bouts_ai_ii": c1_clast_block(mixed_113_ai),
            "clean_113_mixed_bouts_ia_aa_dP_le_2m": c1_clast_block([r for r in mixed_113_ia if abs(r["ddepth"]) <= 2.0]),
            "clean_113_mixed_bouts_ai_ii_dP_le_2m": c1_clast_block([r for r in mixed_113_ai if abs(r["ddepth"]) <= 2.0]),
        },
        "deltasec_bins": dt_bins,
    }


def run_selftest() -> None:
    rng = np.random.default_rng(42)
    # 1. Verify causal indexing never reads sample > t_sec
    fake_s06 = {"p": np.arange(200, dtype=float), "fs": 10.0, "pitch": np.zeros(200)}
    sample = sample_s06_causal(fake_s06, 10.09)
    assert sample["idx"] == 100 and sample["depth"] == 100.0, f"Causal index failed: {sample}"
    assert abs(sample["dpdt"] - 10.0) < 1e-9, f"Causal dpdt failed: {sample}"

    # 2. Verify row-by-row date-swap audit handles mixed valid/swapped rows in a single tag
    mixed_tag_rows = [
        {"tag": "sw15_061b", "whale": "ATWOOD", "true_date": "2015-03-02", "tagondt_csv": "2015-02-03 11:20:26", "codadt_csv": "2015-02-03 11:29:02"},
        {"tag": "sw15_061b", "whale": "ATWOOD", "true_date": "2015-03-02", "tagondt_csv": "2015-03-02 11:20:26", "codadt_csv": "2015-03-02 12:00:00"},
        {"tag": "sw15_061b", "whale": "ATWOOD", "true_date": "2015-03-02", "tagondt_csv": "2015-03-02 11:20:26", "codadt_csv": "2015-02-03 12:05:00"},
    ]
    ds = audit_row_date_swaps(mixed_tag_rows)
    assert ds["swapped_rows_n"] == 2 and ds["tagondt_swapped_rows_n"] == 1 and ds["codadt_swapped_rows_n"] == 2, f"Mixed-tag swap test failed: {ds}"
    assert ds["tags"][0]["valid_rows"] == 1 and ds["tags"][0]["swapped_rows"] == 2, f"Per-tag mixed counts failed: {ds}"

    # 3. Verify cross-tag duplicate-coda detection catches matching ICIs across tags
    synth_dup_rows = [
        {"prevcodanum": 10, "codanum": 11, "ptag": "sw15_090a", "tag": "sw15_090a", "whale": "PINCHY",
         "prevhandv": "a", "handv": "a", "true_date": "2015-03-31", "deltasec": 4.0,
         "prev_tsto": 5300.0, "tsto": 5305.0, "prev_nclicks_s81a": 5, "nclicks_s81a": 5,
         "prev_icis": [0.35, 0.35, 0.17, 0.16], "icis": [0.36, 0.34, 0.18, 0.17]},
        {"prevcodanum": 20, "codanum": 21, "ptag": "sw15_090b", "tag": "sw15_090b", "whale": "FORK",
         "prevhandv": "a", "handv": "i", "true_date": "2015-03-31", "deltasec": 4.0,
         "prev_tsto": 3850.19, "tsto": 3855.19, "prev_nclicks_s81a": 5, "nclicks_s81a": 5,
         "prev_icis": [0.35002, 0.34999, 0.17001, 0.16000], "icis": [0.36001, 0.34000, 0.18002, 0.16999]},
    ]
    dup_chk = audit_cross_tag_duplicates(synth_dup_rows)
    assert dup_chk["n_duplicate_coda_pairs"] == 2 and dup_chk["affected_pairs_r_exact_760"] == 2, f"Duplicate audit failed: {dup_chk}"

    # 4. Verify exact McNemar helper
    assert abs(exact_mcnemar_p(4, 6) - 0.75390625) < 1e-8
    assert abs(exact_mcnemar_p(3, 5) - 0.7265625) < 1e-8

    # 4. Verify GLMM Gauss-Hermite quadrature converges (n_gh=101 vs 201) and recovers true beta
    n_groups = 6
    n_per = 120
    groups, xs, ys = [], [], []
    true_b0, true_b1, true_sd = -1.2, 0.9, 0.5
    for g in range(n_groups):
        u = rng.normal(0.0, true_sd)
        xg = rng.normal(0.0, 1.0, size=n_per)
        p = 1.0 / (1.0 + np.exp(-(true_b0 + true_b1 * xg + u)))
        yg = rng.binomial(1, p).astype(float)
        groups.extend([f"W{g}"] * n_per)
        xs.append(xg)
        ys.append(yg)
    X = np.column_stack([np.ones(n_groups * n_per), np.concatenate(xs)])
    y = np.concatenate(ys)
    b101, _, _, _, sd101, ll101, ok101 = glmm_ri_logit(y, X, groups, n_gh=101)
    b201, _, _, _, sd201, ll201, ok201 = glmm_ri_logit(y, X, groups, n_gh=201)
    assert ok101 and ok201, "GLMM failed to converge in selftest"
    assert abs(b101[1] - b201[1]) < 1e-5 and abs(ll101 - ll201) < 1e-4, f"Quadrature mismatch: {b101[1]} vs {b201[1]}, {ll101} vs {ll201}"
    assert abs(b101[1] - true_b1) < 0.25, f"GLMM beta recovery failed: {b101[1]}"

    # 5. Verify depth confounding creates spurious Change effect without depth and collapses with depth
    n_sim = 2400
    depth = np.concatenate([
        rng.uniform(10, 160, 1000),
        rng.uniform(4, 40, 200),
        rng.uniform(10, 80, 200),
        rng.uniform(2, 30, 1000),
    ])
    vowel_i = np.array([0] * 1200 + [1] * 1200, dtype=float)
    chg = np.array([0] * 1000 + [1] * 200 + [1] * 200 + [0] * 1000, dtype=float)
    logp = zscore(np.log(depth + 10.0))
    eta = -1.8 + 0.8 * vowel_i - 1.4 * logp * (1.0 - vowel_i) + 1.4 * logp * vowel_i
    y_sim = rng.binomial(1, 1.0 / (1.0 + np.exp(-eta))).astype(float)
    b_no_d, _, _, p_no_d = logit_fit(y_sim, np.column_stack([np.ones(n_sim), chg, vowel_i]))
    b_with_d, _, _, p_with_d = logit_fit(y_sim, np.column_stack([np.ones(n_sim), chg, vowel_i, logp, logp * vowel_i]))
    assert b_no_d[1] > 0.8 and p_no_d[1] < 0.001, f"Synthetic depth confound did not trigger: {b_no_d[1]}, {p_no_d[1]}"
    assert abs(b_with_d[1]) < 0.35 and p_with_d[1] > 0.10, f"Depth control did not remove synthetic confound: {b_with_d[1]}, {p_with_d[1]}"
    print("selftest passed")


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit S58B coda-vowel coarticulation against S06 depth, subtypes, and bout context.")
    ap.add_argument("--inputs-root", type=Path, help="Root directory containing S58B, S81A, and S06 inputs.")
    ap.add_argument("--boot-reps", type=int, default=1000, help="Cluster bootstrap replicates (default: 1000).")
    ap.add_argument("--seed", type=int, default=20261221, help="Deterministic RNG seed.")
    ap.add_argument("--json-out", type=Path, help="Optional path to write structured JSON results.")
    ap.add_argument("--selftest", action="store_true", help="Run synthetic unit tests without external files.")
    args = ap.parse_args()

    if args.selftest:
        run_selftest()
        return 0
    if not args.inputs_root:
        ap.error("--inputs-root is required unless --selftest is given.")

    rng = np.random.default_rng(args.seed)
    rows, meta = build_dataset(args.inputs_root)

    r_exact = [r for r in rows if 0 < r["deltasec"] < 10 and r["whale"] in R_FOUR_WHALES]
    r_excl_pinchy = [r for r in r_exact if r["whale"] != "PINCHY"]  # n = 644, all flags kept
    r_excl_fork = [r for r in r_exact if r["whale"] != "FORK"]  # n = 521, all flags kept
    r_excl_pinchy_fork = [r for r in r_exact if r["whale"] not in ("PINCHY", "FORK")]  # n = 405
    r_excl_atwood = [r for r in r_exact if r["whale"] != "ATWOOD"]  # n = 456 (identical to excl sw15_061b)
    r_excl_tbb = [r for r in r_exact if r["whale"] != "TBB"]  # n = 659
    r_shallow_lt20m = [r for r in r_exact if r["depth"] < 20.0]  # n = 434, non-parametric depth screen
    r_prev_unflagged = [r for r in r_exact if (not r["prev_subtype_known"]) or r["prev_subtype"] == ""]  # n = 740
    r_prev_known_clean = [r for r in r_exact if r["prev_subtype_known"] and r["prev_subtype"] == ""]  # n = 722
    r_no_overlap = [r for r in r_exact if r["subtype"] != "Overlap"]  # n = 759, keeping ALL Blend rows!
    r_sb_clean_or_blend = [r for r in r_exact if r["same_bout"] and r["subtype"] in ("", "Blend")]  # n = 753
    r_no_blend_overlap = [r for r in r_exact if r["subtype"] not in ("Blend", "Overlap")]  # n = 751
    r_clean = [r for r in r_exact if r["subtype"] == "" and r["same_bout"]]  # n = 745
    r_clean_both = [r for r in r_clean if r["prev_subtype_known"] and r["prev_subtype"] == ""]  # symmetric clean
    r_clean_113 = [r for r in r_clean if r["same_113"]]
    r_exact_paired = [r for r in r_exact if math.isfinite(r["clast_match"])]  # n = 741
    r_clean_paired = [r for r in r_clean if math.isfinite(r["clast_match"])]  # n = 726
    all_clean = [r for r in rows if r["subtype"] == "" and r["same_bout"]]

    depth_summary = {}
    for label, pool in [("all_1097", rows), ("r_exact_760", r_exact), ("r_clean_745", r_clean)]:
        ds = {}
        for c in ("aa", "ia", "ai", "ii"):
            ps = np.array([r["depth"] for r in pool if r["coart"] == c])
            dps = np.array([r["ddepth"] for r in pool if r["coart"] == c])
            ds[c] = {
                "n": len(ps),
                "median_m": round(float(np.median(ps)), 1),
                "iqr_m": [round(float(np.percentile(ps, 25)), 1), round(float(np.percentile(ps, 75)), 1)],
                "max_m": round(float(np.max(ps)), 1),
                "mean_dP_m": round(float(np.mean(dps)), 2),
            }
        depth_summary[label] = ds

    sensitivity_counts = {}
    for sname, sfilt in [
        ("r_exact_dev_lt_2015_04_01", lambda r: r["dev_split"] and 0 < r["deltasec"] < 10 and r["whale"] in R_FOUR_WHALES),
        ("r_exact_later_ge_2015_04_01", lambda r: (not r["dev_split"]) and 0 < r["deltasec"] < 10 and r["whale"] in R_FOUR_WHALES),
        ("r_exact_excl_pinchy", lambda r: 0 < r["deltasec"] < 10 and r["whale"] in ("FORK", "ATWOOD", "TBB")),
        ("r_exact_excl_pinchy_fork", lambda r: 0 < r["deltasec"] < 10 and r["whale"] in ("ATWOOD", "TBB")),
        ("r_exact_excl_sw15_061b", lambda r: 0 < r["deltasec"] < 10 and r["whale"] in R_FOUR_WHALES and r["tag"] != "sw15_061b"),
        ("all_dev_lt_2015_04_01", lambda r: r["dev_split"]),
        ("all_later_ge_2015_04_01", lambda r: not r["dev_split"]),
        ("all_excl_pinchy_fork", lambda r: r["whale"] not in ("PINCHY", "FORK")),
    ]:
        sub = [r for r in rows if sfilt(r) and math.isfinite(r["match"])]
        entry = {"n": len(sub), "n_dates": len(set(r["true_date"] for r in sub))}
        for c in ("aa", "ia", "ai", "ii"):
            cs = [r for r in sub if r["coart"] == c]
            entry[c] = {"mismatch": int(sum(r["match"] == 1 for r in cs)), "n": len(cs)}
        sensitivity_counts[sname] = entry

    per_whale_r = {}
    for label, pool in [("r_exact_760", r_exact), ("r_clean_745", r_clean)]:
        pw = {}
        for w in R_FOUR_WHALES:
            ws = [r for r in pool if r["whale"] == w]
            pw[w] = {
                "n": len(ws),
                **{c: {"mismatch": int(sum(r["match"] == 1 for r in ws if r["coart"] == c)), "n": sum(1 for r in ws if r["coart"] == c)} for c in ("aa", "ia", "ai", "ii")},
            }
        per_whale_r[label] = pw

    r_clean_fwd = fit_match_suite(r_clean, "match", "depth", "dpdt", "pitch", False, args.boot_reps, rng)
    power_clean = power_analysis_clean(r_clean, r_clean_fwd, 500, rng)
    integ = integrity_audit(rows)
    r_dup_set = set(integ["cross_tag_duplicates"]["r_exact_dup_codanums"])
    all_dup_set = set(integ["cross_tag_duplicates"]["all_dup_codanums"])
    r_excl_dup = [r for r in r_exact if r["prevcodanum"] not in r_dup_set and r["codanum"] not in r_dup_set]  # n = 752
    all_excl_dup = [r for r in rows if r["prevcodanum"] not in all_dup_set and r["codanum"] not in all_dup_set]  # n = 1074

    results = {
        "meta": meta,
        "boot_reps": args.boot_reps,
        "seed": args.seed,
        "integrity": integ,
        "concentration": concentration_audit(rows),
        "depth_summary": depth_summary,
        "per_whale_r": per_whale_r,
        "sensitivity_counts": sensitivity_counts,
        "paired_mcnemar": {
            "r_exact_741": paired_c1_vs_clast_mcnemar(r_exact),
            "r_clean_726": paired_c1_vs_clast_mcnemar(r_clean),
        },
        "power_clean": power_clean,
        "match_audit": {
            "r_exact_forward": fit_match_suite(r_exact, "match", "depth", "dpdt", "pitch", True, args.boot_reps, rng),
            "r_excl_pinchy_644_forward": fit_match_suite(r_excl_pinchy, "match", "depth", "dpdt", "pitch", False, 0, rng),
            "r_excl_fork_521_forward": fit_match_suite(r_excl_fork, "match", "depth", "dpdt", "pitch", True, 0, rng),
            "r_excl_pinchy_fork_405_forward": fit_match_suite(r_excl_pinchy_fork, "match", "depth", "dpdt", "pitch", False, 0, rng),
            "r_excl_atwood_sw061b_456_forward": fit_match_suite(r_excl_atwood, "match", "depth", "dpdt", "pitch", True, 0, rng),
            "r_excl_tbb_659_forward": fit_match_suite(r_excl_tbb, "match", "depth", "dpdt", "pitch", True, 0, rng),
            "r_excl_dup_8pairs_752_forward": fit_match_suite(r_excl_dup, "match", "depth", "dpdt", "pitch", True, 0, rng),
            "r_shallow_lt20m_434_forward": fit_match_suite(r_shallow_lt20m, "match", "depth", "dpdt", "pitch", True, 0, rng),
            "r_prev_unflagged_740_forward": fit_match_suite(r_prev_unflagged, "match", "depth", "dpdt", "pitch", True, 0, rng),
            "r_prev_known_clean_722_forward": fit_match_suite(r_prev_known_clean, "match", "depth", "dpdt", "pitch", True, 0, rng),
            "r_no_overlap_759_forward": fit_match_suite(r_no_overlap, "match", "depth", "dpdt", "pitch", True, 0, rng),
            "r_sb_clean_or_blend_753_forward": fit_match_suite(r_sb_clean_or_blend, "match", "depth", "dpdt", "pitch", True, 0, rng),
            "r_no_blend_overlap_751_forward": fit_match_suite(r_no_blend_overlap, "match", "depth", "dpdt", "pitch", False, 0, rng),
            "r_exact_paired_741_forward": fit_match_suite(r_exact_paired, "match", "depth", "dpdt", "pitch", True, 0, rng),
            "r_exact_within_coda_clast": fit_match_suite(r_exact, "clast_match", "clast_depth", "clast_dpdt", "clast_pitch", False, args.boot_reps, rng),
            "r_exact_backward_placebo": fit_match_suite(r_exact, "prevmatch", "pdepth", "pdpdt", "ppitch", True, args.boot_reps, rng, bout_key="pbout"),
            "r_clean_forward": r_clean_fwd,
            "r_clean_paired_726_forward": fit_match_suite(r_clean_paired, "match", "depth", "dpdt", "pitch", False, 0, rng),
            "r_clean_within_coda_clast": fit_match_suite(r_clean, "clast_match", "clast_depth", "clast_dpdt", "clast_pitch", False, args.boot_reps, rng),
            "r_clean_backward_placebo": fit_match_suite(r_clean, "prevmatch", "pdepth", "pdpdt", "ppitch", True, args.boot_reps, rng, bout_key="pbout"),
            "r_clean_both_codas_backward": fit_match_suite(r_clean_both, "prevmatch", "pdepth", "pdpdt", "ppitch", True, 0, rng, bout_key="pbout"),
            "r_clean_113_forward": fit_match_suite(r_clean_113, "match", "depth", "dpdt", "pitch", False, args.boot_reps, rng),
            "all_1097_forward": fit_match_suite(rows, "match", "depth", "dpdt", "pitch", True, args.boot_reps, rng),
            "all_excl_all_dups_1074_forward": fit_match_suite(all_excl_dup, "match", "depth", "dpdt", "pitch", True, 0, rng),
            "all_1097_backward_placebo": fit_match_suite(rows, "prevmatch", "pdepth", "pdpdt", "ppitch", True, 0, rng, bout_key="pbout"),
            "all_clean_same_bout_forward": fit_match_suite(all_clean, "match", "depth", "dpdt", "pitch", False, args.boot_reps, rng),
            "dt_ge_10s_all_negctrl": fit_match_suite([r for r in rows if r["deltasec"] >= 10.0], "match", "depth", "dpdt", "pitch", False, 0, rng),
        },
        "hydrostatic_scaling": hydrostatic_scaling_audit(rows),
        "continuous_spectral": continuous_spectral_audit(rows, args.boot_reps, rng),
    }

    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(results, indent=2, allow_nan=False) + "\n")

    ma = results["match_audit"]
    mc = results["paired_mcnemar"]
    ds_all = results["integrity"]["date_swap"]
    ds_r = results["integrity"]["date_swap_r_exact"]
    pw = results["power_clean"]
    print(f"Verified S58B+S81A+S06: {meta['n_rows']} pairs, {meta['n_tags']} tags, {meta['n_dates_all']} dates ({meta['n_dev_dates_all']} dev / {meta['n_later_dates_all']} later; R subset: {meta['n_dates_r_exact']} dates = {meta['n_dev_dates_r_exact']} dev / {meta['n_later_dates_r_exact']} later), max TsTo-deltasec err = {meta['deltasec_vs_s81a_max_abs_err_s']} s")
    print(f"Integrity: {ds_all['swapped_rows_n']}/{meta['n_rows']} ({ds_all['swapped_rows_pct']}%) date-swapped rows across {ds_all['swapped_tags_n']} tags ({ds_r['swapped_rows_n']}/{ds_r['total_rows_n']} in R subset); {results['integrity']['cross_bout']['n']} cross-bout pairs (max {results['integrity']['cross_bout']['max_deltasec_s']} s); {results['integrity']['subtypes']['total_flagged_all_1097']} subtype-flagged rows ({results['integrity']['subtypes']['total_flagged_r_exact_760']} in R).")
    dup_info = results["integrity"]["cross_tag_duplicates"]
    print(f"R exact (n=760) Exact-R GLMM: raw beta={ma['r_exact_forward']['glmm_exact_r_gh101']['beta_change']:+.4f} (p={ma['r_exact_forward']['glmm_exact_r_gh101']['p']}); +depth beta={ma['r_exact_forward']['glmm_exact_r_plus_depth']['beta_change']:+.4f} (p={ma['r_exact_forward']['glmm_exact_r_plus_depth']['p']})")
    print(
        f"R leave-outs (pooled raw / +depth): "
        f"-PINCHY {ma['r_excl_pinchy_644_forward']['glmm_pooled_raw_gh101']['beta_change']:+.4f} ({ma['r_excl_pinchy_644_forward']['glmm_pooled_raw_gh101']['p']}) / {ma['r_excl_pinchy_644_forward']['glmm_pooled_plus_depth']['beta_change']:+.4f} ({ma['r_excl_pinchy_644_forward']['glmm_pooled_plus_depth']['p']}); "
        f"-FORK {ma['r_excl_fork_521_forward']['glmm_pooled_raw_gh101']['beta_change']:+.4f} ({ma['r_excl_fork_521_forward']['glmm_pooled_raw_gh101']['p']}) / {ma['r_excl_fork_521_forward']['glmm_pooled_plus_depth']['beta_change']:+.4f} ({ma['r_excl_fork_521_forward']['glmm_pooled_plus_depth']['p']}); "
        f"-PINCHY-FORK {ma['r_excl_pinchy_fork_405_forward']['glmm_pooled_raw_gh101']['beta_change']:+.4f} ({ma['r_excl_pinchy_fork_405_forward']['glmm_pooled_raw_gh101']['p']}) / {ma['r_excl_pinchy_fork_405_forward']['glmm_pooled_plus_depth']['beta_change']:+.4f} ({ma['r_excl_pinchy_fork_405_forward']['glmm_pooled_plus_depth']['p']}); "
        f"-ATWOOD {ma['r_excl_atwood_sw061b_456_forward']['glmm_pooled_raw_gh101']['beta_change']:+.4f} ({ma['r_excl_atwood_sw061b_456_forward']['glmm_pooled_raw_gh101']['p']}) / {ma['r_excl_atwood_sw061b_456_forward']['glmm_pooled_plus_depth']['beta_change']:+.4f} ({ma['r_excl_atwood_sw061b_456_forward']['glmm_pooled_plus_depth']['p']}); "
        f"-TBB {ma['r_excl_tbb_659_forward']['glmm_pooled_raw_gh101']['beta_change']:+.4f} ({ma['r_excl_tbb_659_forward']['glmm_pooled_raw_gh101']['p']}) / {ma['r_excl_tbb_659_forward']['glmm_pooled_plus_depth']['beta_change']:+.4f} ({ma['r_excl_tbb_659_forward']['glmm_pooled_plus_depth']['p']})"
    )
    print(f"Cross-tag duplicates: {dup_info['n_exchanges']} exchanges ({dup_info['n_duplicate_coda_pairs']} coda pairs; {dup_info['affected_pairs_r_exact_760']} pairs in R -> n=752 pooled raw={ma['r_excl_dup_8pairs_752_forward']['glmm_pooled_raw_gh101']['beta_change']:+.4f} p={ma['r_excl_dup_8pairs_752_forward']['glmm_pooled_raw_gh101']['p']}, +depth={ma['r_excl_dup_8pairs_752_forward']['glmm_pooled_plus_depth']['beta_change']:+.4f} p={ma['r_excl_dup_8pairs_752_forward']['glmm_pooled_plus_depth']['p']}; {dup_info['affected_pairs_all_1097']} pairs in all 1097 -> n=1074 pooled raw={ma['all_excl_all_dups_1074_forward']['glmm_pooled_raw_gh101']['beta_change']:+.4f} p={ma['all_excl_all_dups_1074_forward']['glmm_pooled_raw_gh101']['p']})")
    print(f"R P<20m (n=434, no param depth) pooled GLMM: raw beta={ma['r_shallow_lt20m_434_forward']['glmm_pooled_raw_gh101']['beta_change']:+.4f} (p={ma['r_shallow_lt20m_434_forward']['glmm_pooled_raw_gh101']['p']}); exact-R raw={ma['r_shallow_lt20m_434_forward']['glmm_exact_r_gh101']['beta_change']:+.4f} (p={ma['r_shallow_lt20m_434_forward']['glmm_exact_r_gh101']['p']})")
    print(f"R prev-coda unflagged (n=740) pooled raw={ma['r_prev_unflagged_740_forward']['glmm_pooled_raw_gh101']['beta_change']:+.4f} (p={ma['r_prev_unflagged_740_forward']['glmm_pooled_raw_gh101']['p']}); excl 1 Overlap only (n=759) pooled raw={ma['r_no_overlap_759_forward']['glmm_pooled_raw_gh101']['beta_change']:+.4f} (p={ma['r_no_overlap_759_forward']['glmm_pooled_raw_gh101']['p']}), exact-R +depth={ma['r_no_overlap_759_forward']['glmm_exact_r_plus_depth']['beta_change']:+.4f} (p={ma['r_no_overlap_759_forward']['glmm_exact_r_plus_depth']['p']})")
    print(f"R clean (n=745) pooled: raw beta={ma['r_clean_forward']['glmm_pooled_raw_gh101']['beta_change']:+.4f} (p={ma['r_clean_forward']['glmm_pooled_raw_gh101']['p']}, 95% CI {pw['r_clean_glmm_pooled_raw_wald95']}); +depth beta={ma['r_clean_forward']['glmm_pooled_plus_depth']['beta_change']:+.4f} (p={ma['r_clean_forward']['glmm_pooled_plus_depth']['p']}, 95% CI {pw['r_clean_glmm_pooled_plus_depth_wald95']}); power(+depth p<0.05 at 1.033/1.306)={pw['simulations']['at_pooled_beta_1_033']['power_pooled_plus_depth_wfe_p05']}/{pw['simulations']['at_exact_r_beta_1_306']['power_pooled_plus_depth_wfe_p05']}")
    print(f"Paired McNemar ai C1 vs CLast: R exact {mc['r_exact_741']['by_coart']['ai']['c1_mismatch']}->{mc['r_exact_741']['by_coart']['ai']['clast_mismatch']}/22 (p={mc['r_exact_741']['by_coart']['ai']['exact_mcnemar_p']}); R clean {mc['r_clean_726']['by_coart']['ai']['c1_mismatch']}->{mc['r_clean_726']['by_coart']['ai']['clast_mismatch']}/16 (p={mc['r_clean_726']['by_coart']['ai']['exact_mcnemar_p']})")
    cs = results["continuous_spectral"]
    print(f"Continuous f1pk BoutFE+Depth R clean: ia={cs['r_clean_745_forward']['ia_vs_aa']['bout_fe_plus_depth']['beta_hz']:+.1f} Hz (p={cs['r_clean_745_forward']['ia_vs_aa']['bout_fe_plus_depth']['p']}), ai={cs['r_clean_745_forward']['ai_vs_ii']['bout_fe_plus_depth']['beta_hz']:+.1f} Hz (p={cs['r_clean_745_forward']['ai_vs_ii']['bout_fe_plus_depth']['p']}); specpk: ia={cs['r_clean_745_specpk_forward']['ia_vs_aa']['bout_fe_plus_depth']['beta_hz']:+.1f} Hz (p={cs['r_clean_745_specpk_forward']['ia_vs_aa']['bout_fe_plus_depth']['p']}), ai={cs['r_clean_745_specpk_forward']['ai_vs_ii']['bout_fe_plus_depth']['beta_hz']:+.1f} Hz (p={cs['r_clean_745_specpk_forward']['ai_vs_ii']['bout_fe_plus_depth']['p']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
