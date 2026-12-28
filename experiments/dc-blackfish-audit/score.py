#!/usr/bin/env python3
"""Primary scorer for the Norwegian 3S dc-as-blackfish & -7.5 min look-ahead audit.

Implements frozen plan `experiments/dc-blackfish-audit/plan.md` with explicit documentation
of post-freeze diagnostics and plan deviations:
  - Exploratory 2019 forensic recount (S2648R audit x S160W mtab)
  - C1: Cross-product raw-click ICI confirmation in S429C clall.txt (buzz-free screen,
        same-RC sensitivity, date-clustered permutation, LOTO for ICI & short fraction)
  - C2a: S160W Wensveen et al. (2025) refits across full 2x2 factorial + strict pkw
         (baseline + exposures, symmetric whale-intercept GLM + OLS + conservative df)
  - C2b: S2648R Burslem et al. (2026) segment-preserving mtabs.rd & dtabs.rd (dtab + base)
         reconstruction, unbiased look-ahead, <20 m zeroing confounding audit & >=20 m refits,
         Astra recon_pub / <20 m restoration counterexample, and corrected wild true-BF onsets
         with behavioral placebo and whale-clustered 95% CIs
  - C3: S148M Isojunno et al. (2020) 2005-2017 GMOO_tsince onset timing audit (all + null-prev)
  - C4: Repo-wide deterministic DW_2h-patched S160W replay across 7 merged predictive scripts (8 CLI
        modes: untouched original scripts on R0_published, temporary variant-pinned copies verified
        against replay-checksums.tsv on R1-R3 with no hashlib override, plus in-memory strict-coverage
        diagnostic scoring) + T-401 pairwise agreement + T-2611 future-peek audit (exact 450 s bound
        + exact 200-row sample overlap on the 3 scripts T-2611 tested)

Zero source rows, click timestamps, coordinates, or verbatim auditor notes are emitted to JSON.
"""

from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import importlib.util
import json
import math
import os
import re
import struct
import subprocess
import sys
import tempfile
import warnings
import zlib
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import pandas as pd
import rdata
from scipy import stats

warnings.filterwarnings("ignore", message='Missing constructor for R class "POSIX')

PINNED_SHA256 = {
    "Supplementary_data.Rdata": "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8",
    "experiment_clean.RData": "22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9",
    "mtabs.rd": "d400813cf6e4485c13ea6d9cfe15bb9f378a61cecac0a6ea0d19752641bfb0fe",
    "dtabs.rd": "8deb27c094070102bb224ca5d22990631bbb46f07fdc3ff39b21dfd85589771f",
    "clall.txt": "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2",
    "Manuscript_mtab_etab.Rd": "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb",
}

EXTRACT_SHA256 = {
    "s2648r_audit_dw.csv.gz": "17da3e260e2b504f2e50ad8a3574f667570c0ee73e7ef6c9f4ec541ba1580f60",
    "s2648r_audit_rc_buzz.csv.gz": "68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d",
    "s2648r_mtabs_c2b.csv.gz": "e4277e3ffa4b596f8182f6c03256f9ea474e1e279bdf199ca0366647d6e74c77",
    "s2648r_dtab_c2b.csv.gz": "b8665a492518cbf100c9175ad5ca3ef21ca01c9bc0cebf66ebac3ec14f5ff64b",
    "s2648r_base_c2b.csv.gz": "13d850f7c3be6349121cc4ed1736be7258a476949ad34d372bc41934c37ce603",
}

TRUE_BF_RAW = {"ORCA", "kw", "pkw", "pkw?", "pkw/dw?", "pw", "pw/sonar"}
TRUE_BF_STRICT = {"ORCA", "kw", "pkw", "pw"}
DELPHINID_RAW = {"dw", "dw?", "dcs", "dbz"}
PURE_DC_2019_TAGS = [
    "sw19_241a",
    "sw19_245a",
    "sw19_248b",
    "sw19_250a",
    "sw19_253b",
    "sw19_254a",
    "sw19_255d",
    "sw19_259a",
    "sw19_259b",
]
MERGED_2019_MAP = {
    "sw19_248ab": ["sw19_248a", "sw19_248b"],
    "sw19_250ab": ["sw19_250a", "sw19_250b"],
    "sw19_253abc": ["sw19_253a", "sw19_253b", "sw19_253c"],
    "sw19_255ab": ["sw19_255a", "sw19_255b"],
}

# Pinned published R0 baselines from merged whales2human scripts (verified automatically on R0)
PINNED_R0_BASELINES = {
    "delayed_buzz": {"n": 3644, "brier_C": 0.12344544, "brier_F": 0.1233842},
    "buzz_recency": {"log_base": 0.37316697, "log_fixed": 0.37323296, "primary_excluded_signs": [1, -1]},
    "buzz_layer": {"n": 1737, "mse_C": 1323.685817, "mse_F": 1328.552055},
    "stroke_dip": {"n": 2603, "dips": 235, "brier_C": 0.08155218, "brier_F": 0.081740145},
    "buzz_time_direction": {"n": 1738, "pred_joint": 37.20422149223922, "pred_past": 37.26265841306707, "verdict": "FAILED"},
    "buzz_time_direction_strict": {"eligible_rows": 229, "eligible_pairs": 1},
    "buzz_issue_gates": {"n": 1766, "joint": 37.11283497, "past": 37.17302986, "wins": 2},
    "buzz_package_repeat": {"post_C": 0.168062493, "post_F": 0.167936476},
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_inputs(input_root: Path, extract_dir: Path | None = None) -> tuple[dict[str, Path], bool]:
    rel_map = {
        "Supplementary_data.Rdata": input_root / "S160W" / "Supplementary_data.Rdata",
        "experiment_clean.RData": input_root / "S2648R" / "experiment_clean.RData",
        "mtabs.rd": input_root / "S2648R" / "mtabs.rd",
        "dtabs.rd": input_root / "S2648R" / "dtabs.rd",
        "clall.txt": input_root / "S429C" / "clall.txt",
        "Manuscript_mtab_etab.Rd": input_root / "S148M" / "Manuscript_mtab_etab.Rd",
    }
    always_req = ("Supplementary_data.Rdata", "clall.txt", "Manuscript_mtab_etab.Rd")
    s2648_files = ("experiment_clean.RData", "mtabs.rd", "dtabs.rd")
    paths: dict[str, Path] = {}

    for name in always_req:
        default_p = rel_map[name]
        p = default_p if default_p.exists() else input_root / name
        if not p.exists():
            raise FileNotFoundError(f"Missing required input {name} under {input_root}")
        got = sha256_file(p)
        exp = PINNED_SHA256[name]
        if got != exp:
            raise ValueError(f"SHA-256 mismatch for {name}: got {got}, expected {exp}")
        paths[name] = p

    raw_s2648 = {}
    for name in s2648_files:
        default_p = rel_map[name]
        p = default_p if default_p.exists() else input_root / name
        if p.exists():
            raw_s2648[name] = p

    if len(raw_s2648) == len(s2648_files):
        for name, p in raw_s2648.items():
            got = sha256_file(p)
            exp = PINNED_SHA256[name]
            if got != exp:
                raise ValueError(f"SHA-256 mismatch for {name}: got {got}, expected {exp}")
            paths[name] = p
        return paths, False

    if raw_s2648:
        missing = [n for n in s2648_files if n not in raw_s2648]
        raise FileNotFoundError(
            f"Partial raw S2648R input set under {input_root}: found {sorted(raw_s2648)}, missing {missing}. "
            "Provide all 3 raw OSF files or none to use the committed CC BY 4.0 extract."
        )

    ext = extract_dir if extract_dir is not None else (Path(__file__).resolve().parent / "extract")
    for fn, exp in EXTRACT_SHA256.items():
        ep = ext / fn
        if not ep.exists():
            raise FileNotFoundError(
                f"Missing raw S2648R files {list(s2648_files)} under {input_root} and missing committed extract {ep}"
            )
        got = sha256_file(ep)
        if got != exp:
            raise ValueError(f"SHA-256 mismatch for committed extract {fn}: got {got}, expected {exp}")
        paths[fn] = ep
    return paths, True


def _read_csv_gz_exact(path: Path, str_cols: set[str]) -> pd.DataFrame:
    """Parse a gzipped CSV with Python's exact IEEE-754 float() (zero pandas float_precision warnings)."""
    cols: dict[str, list] = {}
    with gzip.open(path, "rt", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        assert reader.fieldnames is not None
        for fn in reader.fieldnames:
            cols[fn] = []
        for row in reader:
            for fn in reader.fieldnames:
                v = row[fn]
                if fn in str_cols:
                    cols[fn].append(v)
                else:
                    cols[fn].append(float("nan") if v == "" else float(v))
    return pd.DataFrame(cols)


def read_s2648r_extract(paths: dict[str, Path]) -> tuple[pd.DataFrame, dict, dict]:
    """Load credited CC BY 4.0 S2648R extract tables matching raw OSF schema."""
    dw = _read_csv_gz_exact(paths["s2648r_audit_dw.csv.gz"], {"ind", "label", "notes", "label_orig"})
    rc_bz = _read_csv_gz_exact(paths["s2648r_audit_rc_buzz.csv.gz"], {"ind", "label", "label_orig"})
    rc_bz["notes"] = ""
    audit = pd.concat(
        [dw[["ind", "sfromtot", "GMTtime", "duration", "label", "notes", "label_orig"]], rc_bz[["ind", "sfromtot", "GMTtime", "duration", "label", "notes", "label_orig"]]],
        ignore_index=True,
    )
    audit["duration"] = np.where(np.isfinite(audit["duration"]), audit["duration"], 0.0)

    mtab = _read_csv_gz_exact(paths["s2648r_mtabs_c2b.csv.gz"], {"ind", "Session"})
    dtab = _read_csv_gz_exact(paths["s2648r_dtab_c2b.csv.gz"], {"ind"})
    base = _read_csv_gz_exact(paths["s2648r_base_c2b.csv.gz"], {"ind"})
    return audit, {"mtab": mtab}, {"dtab": dtab, "base": base}


def read_s2648r_audit(path: Path) -> pd.DataFrame:
    """Read the 53,567 x 17 audit table directly from pinned experiment_clean.RData XDR slice."""
    base = 527381899
    with gzip.open(path, "rb") as stream:
        stream.seek(base)
        data = stream.read(534988661 - base + 1024)

    def read_strvec(pos: int, count: int) -> tuple[list[str], int]:
        out = []
        for _ in range(count):
            _, size = struct.unpack_from(">Ii", data, pos)
            pos += 8
            out.append(data[pos : pos + size].decode("utf-8", "replace") if size >= 0 else "")
            pos += max(size, 0)
        return out, pos

    n = 53567

    def vec(start: int, dtype: str) -> np.ndarray:
        return np.frombuffer(data, dtype, count=n, offset=(start - base) + 8).astype(
            np.float64 if "f" in dtype else np.int64
        )

    levels_pos = data.index(struct.pack(">II", 16, 44), 16 + 4 * n, 527596981 - base)
    tag_levels, _ = read_strvec(levels_pos + 8, 44)
    ids = vec(527381907, ">i4")
    sfromtot = vec(527596981, ">f8")
    gmttime = vec(528025525, ">f8")
    duration = vec(528454145, ">f8")
    labels, pos = read_strvec(528882689 - base + 8, n)
    notes, _ = read_strvec(pos + 8, n)
    label_orig, _ = read_strvec(531172005 - base + 8, n)
    ind = [tag_levels[i - 1] for i in ids]
    return pd.DataFrame(
        {
            "ind": ind,
            "sfromtot": sfromtot,
            "GMTtime": gmttime,
            "duration": np.where(np.isfinite(duration), duration, 0.0),
            "label": labels,
            "notes": notes,
            "label_orig": label_orig,
        }
    )


def exact_sign_flip_p(values: np.ndarray) -> float:
    """Exact two-sided sign-flip permutation p-value over all 2^G sign assignments (G <= 20)."""
    vals = np.asarray(values, dtype=float)
    vals = vals[np.isfinite(vals)]
    g = len(vals)
    if g == 0:
        return float("nan")
    obs = abs(float(vals.mean()))
    if g <= 20:
        idx = np.arange(1 << g, dtype=np.uint32)[:, None]
        bits = (idx >> np.arange(g, dtype=np.uint32)) & 1
        signs = np.where(bits == 1, 1.0, -1.0)
        means = np.abs((signs @ vals) / g)
        return float(np.mean(means >= obs - 1e-12))
    rng = np.random.default_rng(20261225)
    signs = rng.choice([-1.0, 1.0], size=(200000, g))
    means = np.abs((signs @ vals) / g)
    return float((np.sum(means >= obs - 1e-12) + 1) / (len(means) + 1))


def cluster_ols(y: np.ndarray, X: np.ndarray, clusters: np.ndarray, col_idx: int, df_override: int | None = None) -> dict:
    """OLS with Liang-Zeger CR1 cluster-robust SE using matrix_rank(X) and t-test."""
    y = np.asarray(y, dtype=float)
    X = np.asarray(X, dtype=float)
    n, p = X.shape
    rank = int(np.linalg.matrix_rank(X))
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    XtX_inv = np.linalg.pinv(X.T @ X)
    uniq = np.unique(clusters)
    G = len(uniq)
    meat = np.zeros((p, p), dtype=float)
    for c in uniq:
        m = clusters == c
        s = X[m].T @ resid[m]
        meat += np.outer(s, s)
    scale = (G / max(G - 1, 1)) * ((n - 1) / max(n - rank, 1))
    cov = scale * (XtX_inv @ meat @ XtX_inv)
    se = math.sqrt(max(float(cov[col_idx, col_idx]), 0.0))
    b = float(beta[col_idx])
    t_stat = b / se if se > 0 else float("nan")
    df_t = max(G - 1, 1)
    p_val = float(2 * stats.t.sf(abs(t_stat), df=df_t)) if np.isfinite(t_stat) else float("nan")
    p_val_cons = (
        float(2 * stats.t.sf(abs(t_stat), df=max(df_override, 1)))
        if (df_override is not None and np.isfinite(t_stat))
        else p_val
    )
    return {
        "beta": b,
        "se": se,
        "t": t_stat,
        "p": p_val,
        "p_df_both": p_val_cons,
        "n": int(n),
        "rank": rank,
        "n_clusters": int(G),
    }


def _compute_glm_cr2(
    X_cov: np.ndarray,
    w: np.ndarray,
    r: np.ndarray,
    clusters: np.ndarray,
    fe_clusters: np.ndarray,
    col_idx: int,
) -> tuple[float, float]:
    """Exact low-rank Pustejovsky-Tipton / Bell-McCaffrey CR2 SE on absorbed cluster intercepts.

    Absorbs `fe_clusters` intercepts by weighted demeaning of X_cov[:, 1:], then computes CR2
    over `clusters` using the O(k^3) identity U_g^T (I - U_g B U_g^T)^{-1/2} =
    B^{-1/2} (I_k - B^{1/2} (U_g^T U_g) B^{1/2})^{-1/2} B^{1/2} U_g^T.
    """
    Xc = X_cov[:, 1:].copy()
    k = Xc.shape[1]
    Xt = np.zeros_like(Xc)
    for tg in np.unique(fe_clusters):
        m = fe_clusters == tg
        wm = w[m]
        ws = float(wm.sum())
        if ws > 0:
            Xt[m] = Xc[m] - (wm[:, None] * Xc[m]).sum(axis=0) / ws
    B = np.linalg.pinv((Xt.T * w) @ Xt)
    eig_b, vec_b = np.linalg.eigh(B)
    eig_b = np.clip(eig_b, 1e-12, None)
    B_half = (vec_b * np.sqrt(eig_b)) @ vec_b.T
    B_invhalf = (vec_b * (1.0 / np.sqrt(eig_b))) @ vec_b.T

    cl_u = sorted(np.unique(clusters))
    G = len(cl_u)
    meat = np.zeros((k, k), dtype=float)
    for c in cl_u:
        m = clusters == c
        sg = Xt[m].T @ r[m]
        UgTUg = (Xt[m].T * w[m]) @ Xt[m]
        Mg = B_half @ UgTUg @ B_half
        ev, evec = np.linalg.eigh(Mg)
        ev = np.clip(ev, 0.0, 1.0 - 1e-9)
        inv_sqrt = (evec * (1.0 / np.sqrt(1.0 - ev))) @ evec.T
        sg_cr2 = B_invhalf @ (inv_sqrt @ (B_half @ sg))
        meat += np.outer(sg_cr2, sg_cr2)
    cov = B @ meat @ B
    se_cr2 = math.sqrt(max(float(cov[col_idx - 1, col_idx - 1]), 0.0))
    return se_cr2, G


def cluster_glm_sym(
    y: np.ndarray,
    X_cov: np.ndarray,
    clusters: np.ndarray,
    col_idx: int,
    family: str = "quasibinomial",
    ridge: float = 1e-6,
    fe_ridge: float = 1e-6,
    df_override: int | None = None,
    compute_cr2: bool = False,
    phys_clusters: np.ndarray | None = None,
) -> dict:
    """Symmetric whale-intercept IRLS GLM with CR1 (and optional exact CR2) cluster-robust SE.

    Includes an unpenalized global intercept (col 0) plus ALL G whale indicator columns
    equally penalized by `fe_ridge`. Strictly invariant to whale ordering / reference choice.
    """
    y = np.asarray(y, dtype=float)
    X_cov = np.asarray(X_cov, dtype=float)
    tags_u = sorted(np.unique(clusters))
    G = len(tags_u)
    fe_cols = np.column_stack([(clusters == tg).astype(float) for tg in tags_u])
    X = np.column_stack([X_cov, fe_cols])
    n, p = X.shape
    p_cov = X_cov.shape[1]

    beta = np.zeros(p, dtype=float)
    if family == "quasibinomial":
        mu0 = float(np.clip(np.mean(y), 1e-4, 1.0 - 1e-4))
        beta[0] = math.log(mu0 / (1.0 - mu0))
    elif family == "quasipoisson":
        mu0 = float(max(np.mean(y), 1e-4))
        beta[0] = math.log(mu0)
    else:
        raise ValueError(f"Unsupported family {family}")

    pen_diag = np.full(p, ridge, dtype=float)
    pen_diag[0] = 0.0
    pen_diag[col_idx] = 0.0
    pen_diag[p_cov:] = fe_ridge
    pen = np.diag(pen_diag)

    converged = False
    for _ in range(120):
        eta = np.clip(X @ beta, -18.0, 18.0)
        if family == "quasibinomial":
            mu = 1.0 / (1.0 + np.exp(-eta))
            w = np.clip(mu * (1.0 - mu), 1e-9, None)
        else:
            mu = np.exp(eta)
            w = np.clip(mu, 1e-9, 1e6)
        grad = X.T @ (y - mu) - pen @ beta
        H = (X.T * w) @ X + pen
        step = np.linalg.lstsq(H, grad, rcond=None)[0]
        mstep = float(np.max(np.abs(step)))
        if mstep > 3.0:
            step = step * (3.0 / mstep)
        beta += step
        if mstep < 1e-8:
            converged = True
            break

    separated = (not converged) or (abs(float(beta[col_idx])) > 20.0)
    if separated:
        return {
            "beta": None,
            "se": None,
            "t": None,
            "p": None,
            "p_df_both": None,
            "se_cr2": None,
            "p_cr2": None,
            "se_cr2_phys": None,
            "p_cr2_phys": None,
            "n": int(n),
            "n_clusters": int(G),
            "separated": True,
        }

    eta = np.clip(X @ beta, -18.0, 18.0)
    if family == "quasibinomial":
        mu = 1.0 / (1.0 + np.exp(-eta))
        w = np.clip(mu * (1.0 - mu), 1e-9, None)
    else:
        mu = np.exp(eta)
        w = np.clip(mu, 1e-9, 1e6)
    H_inv = np.linalg.pinv((X.T * w) @ X + pen)
    resid = y - mu
    meat = np.zeros((p, p), dtype=float)
    for c in tags_u:
        m = clusters == c
        s = X[m].T @ resid[m]
        meat += np.outer(s, s)
    scale = G / max(G - 1, 1)
    cov = scale * (H_inv @ meat @ H_inv)
    se = math.sqrt(max(float(cov[col_idx, col_idx]), 0.0))
    b = float(beta[col_idx])
    t_stat = b / se if se > 0 else float("nan")
    p_val = float(2 * stats.t.sf(abs(t_stat), df=max(G - 1, 1))) if np.isfinite(t_stat) else float("nan")
    p_val_cons = (
        float(2 * stats.t.sf(abs(t_stat), df=max(df_override, 1)))
        if (df_override is not None and np.isfinite(t_stat))
        else p_val
    )
    se_cr2 = p_cr2 = se_cr2_phys = p_cr2_phys = None
    if compute_cr2:
        se_cr2, g2 = _compute_glm_cr2(X_cov, w, resid, clusters, clusters, col_idx)
        p_cr2 = float(2 * stats.t.sf(abs(b / se_cr2), df=max(g2 - 1, 1))) if se_cr2 > 0 else float("nan")
        if phys_clusters is not None:
            se_cr2_phys, gp = _compute_glm_cr2(X_cov, w, resid, phys_clusters, clusters, col_idx)
            p_cr2_phys = float(2 * stats.t.sf(abs(b / se_cr2_phys), df=max(gp - 1, 1))) if se_cr2_phys > 0 else float("nan")
    return {
        "beta": b,
        "se": se,
        "t": t_stat,
        "p": p_val,
        "p_df_both": p_val_cons,
        "se_cr2": se_cr2,
        "p_cr2": p_cr2,
        "se_cr2_phys": se_cr2_phys,
        "p_cr2_phys": p_cr2_phys,
        "n": int(n),
        "n_clusters": int(G),
        "separated": False,
    }


def build_window_flag(
    dt: np.ndarray,
    events: list[tuple[float, float]],
    lo_s: float,
    hi_s: float,
    strict_lo: bool = False,
) -> np.ndarray:
    """Flag bins dt active if any event (st, en) satisfies dt >= st + lo_s (or >) and dt <= en + hi_s."""
    flag = np.zeros(len(dt), dtype=np.int32)
    for st, en in events:
        if strict_lo:
            m = (dt > st + lo_s) & (dt <= en + hi_s)
        else:
            m = (dt >= st + lo_s) & (dt <= en + hi_s)
        flag[m] = 1
    return flag


def build_tt_reco_series(
    times_s: np.ndarray,
    events: list[tuple[float, float]],
    pre_pad_s: float,
    post_pad_s: float,
    horizon_min: float = 900.0,
) -> np.ndarray:
    """Reconstruct Burslem et al. tt_reco_bf in minutes."""
    out = np.zeros(len(times_s), dtype=float)
    if not events:
        return out
    for st, en in events:
        t_start = st - pre_pad_s
        t_end = en + post_pad_s
        in_plat = (times_s >= t_start) & (times_s <= t_end)
        out = np.maximum(out, np.where(in_plat, horizon_min, 0.0))
        after = times_s > t_end
        rem = horizon_min - (times_s - t_end) / 60.0
        out = np.maximum(out, np.where(after & (rem > 0), rem, 0.0))
    return out


# =============================================================================
# SECTION 0: EXPLORATORY 2019 FORENSIC SUMMARY
# =============================================================================

def run_exploratory_2019(audit: pd.DataFrame, s160_raw: dict) -> dict:
    s160 = s160_raw["mtab"].copy()
    s160["ind"] = s160["ind"].astype(str)
    s160["dt"] = pd.to_numeric(s160["datetime"]).astype(float)
    s160["baseline"] = np.asarray(s160_raw["fitBool_baseline"], dtype=bool)
    s160["exposures"] = np.asarray(s160_raw["fitBool_exposures"], dtype=bool)

    aud19 = audit[audit["ind"].str.startswith("sw19_")].copy()
    aud_pre = audit[~audit["ind"].str.startswith("sw19_")].copy()

    dc = audit[(audit["label"] == "DW") & (audit["label_orig"] == "dc")]
    dc_notes = Counter(dc["notes"].tolist())

    # Aggregate note categories only (no verbatim auditor notes emitted to JSON)
    n_bare_dc = int(dc_notes.get("dc", 0))
    n_bf_mentions = int(
        sum(
            cnt
            for note, cnt in dc_notes.items()
            if re.search(r"blackfish|killer|orca|pilot|dolphin|pkw|kw\b|dw\b|whistle", note, re.I)
        )
    )
    n_stranger_notes = int(sum(cnt for note, cnt in dc_notes.items() if re.search(r"stranger", note, re.I)))
    n_tag_noise_notes = int(sum(cnt for note, cnt in dc_notes.items() if re.search(r"tag noise", note, re.I)))
    n_click_desc_notes = int(
        sum(cnt for note, cnt in dc_notes.items() if note != "dc" and re.search(r"click|hiccup|double|triple", note, re.I))
    )

    by_tag = defaultdict(list)
    for r in audit.itertuples(index=False):
        if np.isfinite(r.sfromtot):
            by_tag[r.ind].append((float(r.sfromtot), float(r.duration), r.label, r.label_orig))

    # Interpolate depth of 2019 dc events from S160W mtab depth_first
    dc_depths = []
    for tg, g in s160.groupby("ind"):
        g = g.sort_values("dt")
        dts = g["dt"].to_numpy(float)
        deps = g["depth_first"].to_numpy(float)
        sub_dc = dc[dc["ind"] == tg]
        for u in sub_dc["GMTtime"].to_numpy(float):
            if np.isfinite(u) and dts[0] - 60 <= u <= dts[-1] + 60:
                idx = int(np.argmin(np.abs(dts - u)))
                if np.isfinite(deps[idx]):
                    dc_depths.append(float(deps[idx]))

    context_groups = {}
    for gname, raw_set in [
        ("dc_2019", {"dc"}),
        ("true_bf", TRUE_BF_STRICT),
        ("delphinids", {"dw", "dcs", "dbz"}),
    ]:
        in_rc = bz10 = bz60 = tot = 0
        bz_dists = []
        durs = []
        for tg, evs in by_tag.items():
            rcs = [(e[0], e[0] + e[1]) for e in evs if e[2] == "RC"]
            bzs = np.array([e[0] for e in evs if e[2] == "BUZZ"], dtype=float)
            for e in evs:
                if e[2] == "DW" and e[3] in raw_set:
                    tot += 1
                    ts = e[0]
                    durs.append(e[1])
                    if any(a - 5.0 <= ts <= b + 5.0 for a, b in rcs):
                        in_rc += 1
                    if len(bzs):
                        d_bz = float(np.min(np.abs(bzs - ts)))
                        bz_dists.append(d_bz)
                        if d_bz <= 10.0:
                            bz10 += 1
                        if d_bz <= 60.0:
                            bz60 += 1
        context_groups[gname] = {
            "n": tot,
            "inside_rc_pm5s_n": in_rc,
            "inside_rc_pm5s_pct": round(100.0 * in_rc / tot, 2) if tot else None,
            "within_10s_buzz_pct": round(100.0 * bz10 / tot, 2) if tot else None,
            "within_60s_buzz_pct": round(100.0 * bz60 / tot, 2) if tot else None,
            "median_dist_buzz_s": round(float(np.median(bz_dists)), 2) if bz_dists else None,
            "median_dur_s": round(float(np.median(durs)), 3) if durs else None,
            "max_dur_s": round(float(np.max(durs)), 3) if durs else None,
        }

    # Exact reconstruction of S160W DW_2h + BUZZ_pres sync on 15 overlapping audited 2019 tags
    s160_tags = sorted(s160["ind"].unique())
    aud19_tags = sorted(aud19["ind"].unique())
    overlap_tags = sorted(set(s160_tags) & set(aud19_tags))

    match_tot = total_min = fp_tot = fn_tot = 0
    dw2h_ones = dc_only_min = truebf_overlap_min = strict_pkw_overlap_min = delph_only_min = 0
    per_tag = {}
    fn_lead_to_dwq_s = []

    for tg in s160_tags:
        g = s160[s160["ind"] == tg].sort_values("dt")
        dts = g["dt"].to_numpy(float)
        pub = (g["DW_2h"].to_numpy(float) == 1).astype(np.int32)
        in_aud = tg in overlap_tags
        if in_aud:
            sub_dw = aud19[(aud19["ind"] == tg) & (aud19["label"] == "DW") & np.isfinite(aud19["GMTtime"])]
            evs_all = [(float(r.GMTtime), float(r.GMTtime + r.duration)) for r in sub_dw.itertuples(index=False)]
            evs_dc = [(float(r.GMTtime), float(r.GMTtime + r.duration)) for r in sub_dw.itertuples(index=False) if r.label_orig == "dc"]
            evs_nodc = [(float(r.GMTtime), float(r.GMTtime + r.duration)) for r in sub_dw.itertuples(index=False) if r.label_orig != "dc"]
            evs_truebf = [(float(r.GMTtime), float(r.GMTtime + r.duration)) for r in sub_dw.itertuples(index=False) if r.label_orig in TRUE_BF_RAW]
            evs_strict_pkw = [(float(r.GMTtime), float(r.GMTtime + r.duration)) for r in sub_dw.itertuples(index=False) if r.label_orig == "pkw"]

            pred_all = build_window_flag(dts, evs_all, -510.0, 7590.0)
            pred_dc = build_window_flag(dts, evs_dc, -510.0, 7590.0)
            pred_nodc = build_window_flag(dts, evs_nodc, -510.0, 7590.0)
            pred_truebf = build_window_flag(dts, evs_truebf, -510.0, 7590.0)
            pred_strict_pkw = build_window_flag(dts, evs_strict_pkw, -510.0, 7590.0)

            # BUZZ start-in-bin clock sync check
            bz_pub = g["BUZZ_pres"].to_numpy(float)
            aud_bz = aud19[(aud19["ind"] == tg) & (aud19["label"] == "BUZZ") & np.isfinite(aud19["GMTtime"])]
            pred_bz = np.zeros(len(dts), dtype=np.int32)
            for r in aud_bz.itertuples(index=False):
                st = float(r.GMTtime)
                pred_bz |= ((dts <= st) & (st < dts + 60.0)).astype(np.int32)
            valid_bz = np.isfinite(bz_pub)
            bz_acc_valid = round(100.0 * float(np.mean(pred_bz[valid_bz] == bz_pub[valid_bz])), 2) if valid_bz.any() else None
            bz_acc_na0 = round(100.0 * float(np.mean(pred_bz == np.where(valid_bz, bz_pub, 0.0))), 2)

            # Record FN lead times to nearest DW?
            sub_dwq = aud19[(aud19["ind"] == tg) & (aud19["label"] == "DW?") & np.isfinite(aud19["GMTtime"])]
            for fn_i in np.where((pred_all == 0) & (pub == 1))[0]:
                if len(sub_dwq):
                    nearest = min(float(r.GMTtime) - float(dts[fn_i]) for r in sub_dwq.itertuples(index=False))
                    fn_lead_to_dwq_s.append(round(nearest, 2))

            match_tot += int(np.sum(pred_all == pub))
            total_min += len(dts)
            fp_tot += int(np.sum((pred_all == 1) & (pub == 0)))
            fn_tot += int(np.sum((pred_all == 0) & (pub == 1)))

            dw2h_ones += int(np.sum(pub == 1))
            dc_only_min += int(np.sum((pub == 1) & (pred_dc == 1) & (pred_nodc == 0)))
            truebf_overlap_min += int(np.sum((pub == 1) & (pred_truebf == 1)))
            strict_pkw_overlap_min += int(np.sum((pub == 1) & (pred_strict_pkw == 1)))
            delph_only_min += int(np.sum((pub == 1) & (pred_truebf == 0) & (pred_nodc == 1)))

            per_tag[tg] = {
                "in_audit": True,
                "n_min": int(len(dts)),
                "pub_dw2h_min": int(pub.sum()),
                "n_dc_ev": len(evs_dc),
                "n_truebf_ev": len(evs_truebf),
                "n_strict_pkw_ev": len(evs_strict_pkw),
                "n_delph_ev": len(evs_nodc) - len(evs_truebf),
                "dc_only_min": int(np.sum((pub == 1) & (pred_dc == 1) & (pred_nodc == 0))),
                "truebf_overlap_min": int(np.sum((pub == 1) & (pred_truebf == 1))),
                "strict_pkw_overlap_min": int(np.sum((pub == 1) & (pred_strict_pkw == 1))),
                "recon_match": int(np.sum(pred_all == pub)),
                "buzz_sync_valid_pct": bz_acc_valid,
                "buzz_sync_na0_pct": bz_acc_na0,
            }
        else:
            per_tag[tg] = {
                "in_audit": False,
                "n_min": int(len(dts)),
                "pub_dw2h_min": int(pub.sum()),
                "n_dc_ev": 0,
                "n_truebf_ev": 0,
                "n_strict_pkw_ev": 0,
                "n_delph_ev": 0,
                "dc_only_min": 0,
                "truebf_overlap_min": 0,
                "strict_pkw_overlap_min": 0,
                "recon_match": None,
                "buzz_sync_valid_pct": None,
                "buzz_sync_na0_pct": None,
            }

    # 9 pure-dc tags baseline & strictly pre-event lead-in summaries
    sub9 = s160[s160["ind"].isin(PURE_DC_2019_TAGS)].copy()
    sub9_b = sub9[sub9["baseline"]]
    lead_first8, lead_strict_pre, lead_strict_pre_base = [], [], []
    for tg, g in sub9.groupby("ind"):
        g = g.sort_values("dt").reset_index(drop=True)
        dts = g["dt"].to_numpy(float)
        dw = g["DW_2h"].to_numpy(float) == 1
        evs = sorted(float(r.GMTtime) for r in aud19[(aud19["ind"] == tg) & (aud19["label"] == "DW") & np.isfinite(aud19["GMTtime"])].itertuples(index=False))
        for i in range(len(dw)):
            if dw[i] and (i == 0 or not dw[i - 1]):
                blk = g.iloc[i : i + 8]
                lead_first8.append(blk)
                trig = next((e for e in evs if e >= dts[i] - 60.0), None)
                if trig is not None:
                    sb = blk[blk["dt"] + 60.0 <= trig]
                    lead_strict_pre.append(sb)
                    lead_strict_pre_base.append(sb[sb["baseline"]])
    lead8_df = pd.concat(lead_first8, ignore_index=True)
    lead_pre_df = pd.concat(lead_strict_pre, ignore_index=True)
    lead_pre_b_df = pd.concat(lead_strict_pre_base, ignore_index=True)

    pre_dw = aud_pre[aud_pre["label"] == "DW"]["label_orig"].tolist()
    pre_dw_cnt = dict(Counter(pre_dw))
    pre_truebf_n = sum(v for k, v in pre_dw_cnt.items() if k in TRUE_BF_RAW)
    pre_delph_n = sum(v for k, v in pre_dw_cnt.items() if k in DELPHINID_RAW)

    return {
        "n_dc_total": int(len(dc)),
        "n_dc_2019": int((dc["ind"].str.startswith("sw19_")).sum()),
        "n_dc_pre2019": int((~dc["ind"].str.startswith("sw19_")).sum()),
        "n_dc_tags_2019": int(dc["ind"].nunique()),
        "dc_notes_summary": {
            "n_unique_notes": int(len(dc_notes)),
            "n_bare_dc": n_bare_dc,
            "n_click_or_hiccup_descriptions": n_click_desc_notes,
            "n_stranger_notes": n_stranger_notes,
            "n_tag_noise_notes": n_tag_noise_notes,
            "n_mentioning_blackfish_or_dolphin": n_bf_mentions,
        },
        "dc_depth_n": len(dc_depths),
        "dc_depth_median_m": round(float(np.median(dc_depths)), 2),
        "dc_depth_iqr_m": [round(float(np.percentile(dc_depths, 25)), 2), round(float(np.percentile(dc_depths, 75)), 2)],
        "dc_depth_ge500_pct": round(100.0 * float(np.mean(np.array(dc_depths) >= 500.0)), 2),
        "dw_label_counts_2019": dict(Counter(aud19[aud19["label"] == "DW"]["label_orig"].tolist())),
        "dw_label_counts_pre2019": pre_dw_cnt,
        "dw_pre2019_summary": {
            "n_total_dw": int(len(pre_dw)),
            "n_true_bf": int(pre_truebf_n),
            "n_delphinids": int(pre_delph_n),
            "n_dc": int(pre_dw_cnt.get("dc", 0)),
        },
        "physical_context": context_groups,
        "s160w_reconstruction": {
            "n_overlap_tags": len(overlap_tags),
            "match_min": match_tot,
            "total_min": total_min,
            "match_pct": round(100.0 * match_tot / total_min, 4),
            "fp": fp_tot,
            "fn": fn_tot,
            "fn_lead_to_dwq_s": fn_lead_to_dwq_s,
            "pub_dw2h_ones": dw2h_ones,
            "dc_only_min": dc_only_min,
            "dc_only_pct": round(100.0 * dc_only_min / dw2h_ones, 2),
            "truebf_overlap_min": truebf_overlap_min,
            "truebf_overlap_pct": round(100.0 * truebf_overlap_min / dw2h_ones, 2),
            "strict_pkw_overlap_min": strict_pkw_overlap_min,
            "strict_pkw_overlap_pct": round(100.0 * strict_pkw_overlap_min / dw2h_ones, 2),
            "delph_only_min": delph_only_min,
            "tags_with_zero_truebf": int(sum(1 for t in overlap_tags if per_tag[t]["n_truebf_ev"] == 0)),
            "tags_with_zero_strict_pkw": int(sum(1 for t in overlap_tags if per_tag[t]["n_strict_pkw_ev"] == 0)),
            "tags_with_zero_real_dw": int(
                sum(1 for t in overlap_tags if per_tag[t]["n_truebf_ev"] == 0 and per_tag[t]["n_delph_ev"] == 0)
            ),
        },
        "s160w_per_tag": per_tag,
        "pure_dc_9tags_summary": {
            "baseline_dw0_n": int((sub9_b["DW_2h"] == 0).sum()),
            "baseline_dw1_n": int((sub9_b["DW_2h"] == 1).sum()),
            "baseline_dw0_depth_m": round(float(sub9_b[sub9_b["DW_2h"] == 0]["depth_first"].mean()), 2),
            "baseline_dw1_depth_m": round(float(sub9_b[sub9_b["DW_2h"] == 1]["depth_first"].mean()), 2),
            "baseline_dw0_buzz_pct": round(100.0 * float(sub9_b[sub9_b["DW_2h"] == 0]["BUZZ_pres"].mean()), 2),
            "baseline_dw1_buzz_pct": round(100.0 * float(sub9_b[sub9_b["DW_2h"] == 1]["BUZZ_pres"].mean()), 2),
            "baseline_dw0_nf_prob": round(float(sub9_b[sub9_b["DW_2h"] == 0]["NF_prob"].mean()), 4),
            "baseline_dw1_nf_prob": round(float(sub9_b[sub9_b["DW_2h"] == 1]["NF_prob"].mean()), 4),
            "leadin_strict_pre_baseline_n": int(len(lead_pre_b_df)),
            "leadin_strict_pre_baseline_depth_m": round(float(lead_pre_b_df["depth_first"].mean()), 2),
            "leadin_strict_pre_baseline_buzz_pct": round(100.0 * float(lead_pre_b_df["BUZZ_pres"].mean()), 2),
            "leadin_strict_pre_baseline_nf_prob": round(float(lead_pre_b_df["NF_prob"].mean()), 4),
            "leadin_strict_pre_all_n": int(len(lead_pre_df)),
            "leadin_strict_pre_all_depth_m": round(float(lead_pre_df["depth_first"].mean()), 2),
            "leadin_strict_pre_all_buzz_pct": round(100.0 * float(lead_pre_df["BUZZ_pres"].mean()), 2),
            "leadin_strict_pre_all_nf_prob": round(float(lead_pre_df["NF_prob"].mean()), 4),
            "leadin_first8_all_n": int(len(lead8_df)),
            "leadin_first8_all_depth_m": round(float(lead8_df["depth_first"].mean()), 2),
            "leadin_first8_all_buzz_pct": round(100.0 * float(lead8_df["BUZZ_pres"].mean()), 2),
            "leadin_first8_all_nf_prob": round(float(lead8_df["NF_prob"].mean()), 4),
        },
    }


# =============================================================================
# TEST C1: CROSS-PRODUCT RAW-CLICK CONFIRMATION IN S429C clall.txt
# =============================================================================

def load_s429c_clicks(path: Path, target_tags: set[str]) -> dict[str, np.ndarray]:
    clicks = defaultdict(list)
    with path.open("r", encoding="utf-8") as f:
        header = [h.strip('"') for h in f.readline().strip().split()]
        assert header[:2] == ["sss", "tag"], f"Unexpected header: {header}"
        n_hdr = len(header)
        for line in f:
            if "sw19_" not in line:
                continue
            parts = line.split()
            off = 1 if len(parts) == n_hdr + 1 else 0
            tg = parts[off + 1].strip('"')
            if tg in target_tags:
                clicks[tg].append(float(parts[off]))
    return {tg: np.sort(np.unique(np.array(vals, dtype=float))) for tg, vals in clicks.items()}


def window_ici_stats(clicks: np.ndarray, lo: float, hi: float) -> tuple[int, float | None, int | None]:
    i0 = int(np.searchsorted(clicks, lo, side="left"))
    i1 = int(np.searchsorted(clicks, hi, side="right"))
    sub = clicks[i0:i1]
    if len(sub) < 2:
        return int(len(sub)), None, None
    icis = np.diff(sub)
    m_ici = float(np.min(icis))
    return int(len(sub)), m_ici, int(m_ici <= 0.30)


def intervals_overlap(a0: float, a1: float, intervals: list[tuple[float, float]]) -> bool:
    for b0, b1 in intervals:
        if a0 <= b1 and b0 <= a1:
            return True
    return False


def point_in_intervals(x: float, intervals: list[tuple[float, float]]) -> bool:
    for b0, b1 in intervals:
        if b0 <= x <= b1:
            return True
    return False


def containing_interval(x: float, intervals: list[tuple[float, float]]) -> tuple[float, float] | None:
    for b0, b1 in intervals:
        if b0 <= x <= b1:
            return (b0, b1)
    return None


def _overlap_within_tol(a: np.ndarray, b: np.ndarray, tol_s: float = 0.002, shift_s: float = 0.0) -> int:
    if len(a) == 0 or len(b) == 0:
        return 0
    bs = b + shift_s
    idx = np.searchsorted(bs, a)
    d = np.full(len(a), np.inf, dtype=float)
    m1 = idx < len(bs)
    d[m1] = np.minimum(d[m1], np.abs(bs[idx[m1]] - a[m1]))
    m2 = idx > 0
    d[m2] = np.minimum(d[m2], np.abs(bs[idx[m2] - 1] - a[m2]))
    return int(np.sum(d <= tol_s))


def run_test_c1(audit: pd.DataFrame, clall_path: Path) -> dict:
    aud19 = audit[audit["ind"].str.startswith("sw19_")].copy()
    aud19_tags = set(aud19["ind"].unique())
    clicks_by_tag = load_s429c_clicks(clall_path, aud19_tags)
    overlap_tags = sorted(set(clicks_by_tag.keys()) & aud19_tags)

    # Cross-tag 2 ms duplicate click-list screen (post-review fix for S429C sw19_243a == sw19_241a)
    dup_info: dict[str, dict] = {}
    for a in overlap_tags:
        best_frac, best_b, best_k = 0.0, None, 0
        for b in overlap_tags:
            if a == b:
                continue
            k = _overlap_within_tol(clicks_by_tag[a], clicks_by_tag[b], tol_s=0.002, shift_s=0.0)
            frac = k / max(len(clicks_by_tag[a]), 1)
            if frac > best_frac:
                best_frac, best_b, best_k = frac, b, k
        if best_frac > 0.10 and best_b is not None:
            # Among a duplicated pair, exclude whichever tag has lower 50 ms RC-start alignment;
            # fail loudly on an exact tie rather than silently keeping both.
            sub_a = aud19[(aud19["ind"] == a) & (aud19["label"] == "RC") & np.isfinite(aud19["sfromtot"])]
            sub_b = aud19[(aud19["ind"] == best_b) & (aud19["label"] == "RC") & np.isfinite(aud19["sfromtot"])]
            rc_a = sub_a["sfromtot"].to_numpy(float)
            rc_b = sub_b["sfromtot"].to_numpy(float)
            hit_a = _overlap_within_tol(rc_a, clicks_by_tag[a], tol_s=0.050, shift_s=0.0) / max(len(rc_a), 1)
            hit_b = _overlap_within_tol(rc_b, clicks_by_tag[best_b], tol_s=0.050, shift_s=0.0) / max(len(rc_b), 1)
            if hit_a == hit_b:
                raise RuntimeError(
                    f"Ambiguous duplicate click-list pair ({a}, {best_b}) with equal 50 ms RC-start alignment {hit_a:.4f}"
                )
            if hit_a < hit_b:
                k7 = _overlap_within_tol(clicks_by_tag[a], clicks_by_tag[best_b], tol_s=0.002, shift_s=7.0)
                dup_info[a] = {
                    "duplicate_of": best_b,
                    "n_clicks": int(len(clicks_by_tag[a])),
                    "n_within_2ms": int(best_k),
                    "pct_within_2ms": round(100.0 * best_frac, 2),
                    "n_within_2ms_plus7s": int(k7),
                    "pct_within_2ms_plus7s": round(100.0 * k7 / max(len(clicks_by_tag[a]), 1), 2),
                }
    # Recompute max pair overlap among clean tags only (excluding flagged duplicates)
    clean_tags = [tg for tg in overlap_tags if tg not in dup_info]
    max_clean_pair_pct = 0.0
    max_clean_pair = None
    for a in clean_tags:
        for b in clean_tags:
            if a == b:
                continue
            k = _overlap_within_tol(clicks_by_tag[a], clicks_by_tag[b], tol_s=0.002, shift_s=0.0)
            pct = 100.0 * k / max(len(clicks_by_tag[a]), 1)
            if pct > max_clean_pair_pct:
                max_clean_pair_pct = pct
                max_clean_pair = [a, b]

    clock_gate = {}
    per_tag_results = {}
    excluded_dup_controls = {}
    raw_d_ici_by_tag = {}
    raw_d_short_by_tag = {}
    pooled_dc_bf = []
    pooled_ctrl_bf = []
    pooled_dc_same_rc = []
    pooled_ctrl_same_rc = []
    same_rc_by_tag = {}
    pooled_dc_all = []
    pooled_real_dw_bf = []
    total_clicks_12tags = 0
    total_clicks_13tags = 0

    for tg in overlap_tags:
        is_dup = tg in dup_info
        clk = clicks_by_tag[tg]
        total_clicks_13tags += len(clk)
        if not is_dup:
            total_clicks_12tags += len(clk)
        icis_all = np.diff(clk)
        sub = aud19[(aud19["ind"] == tg) & np.isfinite(aud19["sfromtot"])]
        rcs = [(float(r.sfromtot), float(r.sfromtot + r.duration)) for r in sub[sub["label"] == "RC"].itertuples(index=False)]
        rc_starts = np.array([a for a, _ in rcs], dtype=float)
        rc_50ms_pct = round(100.0 * _overlap_within_tol(rc_starts, clk, tol_s=0.050, shift_s=0.0) / max(len(rc_starts), 1), 2)
        rc_50ms_7s_pct = round(100.0 * _overlap_within_tol(rc_starts, clk, tol_s=0.050, shift_s=-7.0) / max(len(rc_starts), 1), 2)
        rc_diffs = []
        for rc_st, _ in rcs:
            idx = int(np.searchsorted(clk, rc_st))
            cands = []
            if idx < len(clk):
                cands.append(clk[idx] - rc_st)
            if idx > 0:
                cands.append(clk[idx - 1] - rc_st)
            if cands:
                best = min(cands, key=abs)
                if abs(best) <= 30.0:
                    rc_diffs.append(float(best))
        delta_tag = float(np.median(rc_diffs)) if rc_diffs else float("nan")
        med_resid = float(np.median(np.abs(np.array(rc_diffs) - delta_tag))) if rc_diffs else float("nan")
        gate_ok = bool(np.isfinite(delta_tag) and abs(delta_tag) <= 5.0 and med_resid <= 1.0)
        clock_gate[tg] = {
            "n_clicks": int(len(clk)),
            "ici_min_s": round(float(np.min(icis_all)), 5) if len(icis_all) else None,
            "ici_p01_s": round(float(np.percentile(icis_all, 1)), 5) if len(icis_all) else None,
            "ici_p05_s": round(float(np.percentile(icis_all, 5)), 5) if len(icis_all) else None,
            "frac_ici_le030": round(float(np.mean(icis_all <= 0.30)), 5) if len(icis_all) else None,
            "n_rc_matched": len(rc_diffs),
            "delta_tag_s": round(delta_tag, 4),
            "median_abs_resid_s": round(med_resid, 4),
            "rc_start_within_50ms_pct": rc_50ms_pct,
            "rc_start_within_50ms_plus7s_pct": rc_50ms_7s_pct,
            "excluded_duplicate": is_dup,
            "passed": gate_ok and (not is_dup),
        }
        if not gate_ok:
            continue

        rc_iv = [(a + delta_tag, b + delta_tag) for a, b in rcs]
        bz_iv = [
            (float(r.sfromtot) + delta_tag - 2.0, float(r.sfromtot + r.duration) + delta_tag + 2.0)
            for r in sub[sub["label"] == "BUZZ"].itertuples(index=False)
        ]
        dc_rows = sub[(sub["label"] == "DW") & (sub["label_orig"] == "dc")]
        dc_iv = [
            (float(r.sfromtot) + delta_tag - 2.0, float(r.sfromtot + r.duration) + delta_tag + 2.0)
            for r in dc_rows.itertuples(index=False)
        ]

        tag_dc_bf, tag_ctrl_bf, tag_dc_short, tag_ctrl_short = [], [], [], []
        tag_same_rc_diffs = []
        n_dc_tot = n_dc_buzzfree = n_dc_paired = n_dc_all_short = 0
        for r in dc_rows.itertuples(index=False):
            n_dc_tot += 1
            t_ev = float(r.sfromtot) + delta_tag
            dur = float(r.duration)
            w0, w1 = t_ev - 2.0, t_ev + dur + 2.0
            _, m_ici_all, s_all = window_ici_stats(clk, w0, w1)
            if s_all == 1:
                n_dc_all_short += 1
            if (not is_dup) and m_ici_all is not None:
                pooled_dc_all.append((m_ici_all, s_all))
            if intervals_overlap(w0, w1, bz_iv):
                continue
            n_dc_buzzfree += 1
            if m_ici_all is None:
                continue

            # Primary control: any RC interval (plan.md)
            ctrl_vals = []
            for offset in (15.0, 30.0):
                for sign in (-1.0, 1.0):
                    tc = t_ev + sign * offset
                    c0, c1 = tc - 2.0, tc + dur + 2.0
                    if (
                        point_in_intervals(tc, rc_iv)
                        and not intervals_overlap(c0, c1, bz_iv)
                        and not intervals_overlap(c0, c1, dc_iv)
                    ):
                        _, cm, cs = window_ici_stats(clk, c0, c1)
                        if cm is not None:
                            ctrl_vals.append((cm, cs))
                if ctrl_vals:
                    break
            if ctrl_vals:
                n_dc_paired += 1
                c_ici = float(np.mean([v[0] for v in ctrl_vals]))
                c_short = float(np.mean([v[1] for v in ctrl_vals]))
                tag_dc_bf.append(m_ici_all)
                tag_ctrl_bf.append(c_ici)
                tag_dc_short.append(float(s_all))
                tag_ctrl_short.append(c_short)
                if not is_dup:
                    pooled_dc_bf.append((m_ici_all, float(s_all)))
                    pooled_ctrl_bf.append((c_ici, c_short))

            # Sensitivity control: strictly inside the EXACT SAME RC interval as t_ev
            if not is_dup:
                ev_rc = containing_interval(t_ev, rc_iv)
                if ev_rc is not None:
                    same_vals = []
                    for offset in (15.0, 30.0):
                        for sign in (-1.0, 1.0):
                            tc = t_ev + sign * offset
                            c0, c1 = tc - 2.0, tc + dur + 2.0
                            if (
                                ev_rc[0] <= tc <= ev_rc[1]
                                and not intervals_overlap(c0, c1, bz_iv)
                                and not intervals_overlap(c0, c1, dc_iv)
                            ):
                                _, cm, cs = window_ici_stats(clk, c0, c1)
                                if cm is not None:
                                    same_vals.append((cm, cs))
                        if same_vals:
                            break
                    if same_vals:
                        sc_ici = float(np.mean([v[0] for v in same_vals]))
                        sc_short = float(np.mean([v[1] for v in same_vals]))
                        tag_same_rc_diffs.append(sc_ici - m_ici_all)
                        pooled_dc_same_rc.append((m_ici_all, float(s_all)))
                        pooled_ctrl_same_rc.append((sc_ici, sc_short))

        if not is_dup:
            real_dw_rows = sub[(sub["label"] == "DW") & (sub["label_orig"] != "dc")]
            for r in real_dw_rows.itertuples(index=False):
                t_ev = float(r.sfromtot) + delta_tag
                dur = float(r.duration)
                w0, w1 = t_ev - 2.0, t_ev + dur + 2.0
                if point_in_intervals(t_ev, rc_iv) and not intervals_overlap(w0, w1, bz_iv):
                    _, rm, rs = window_ici_stats(clk, w0, w1)
                    if rm is not None:
                        pooled_real_dw_bf.append((rm, float(rs), r.label_orig))

        if n_dc_paired >= 1:
            d_ici = float(np.mean(np.array(tag_ctrl_bf) - np.array(tag_dc_bf)))
            d_short = float(np.mean(np.array(tag_dc_short) - np.array(tag_ctrl_short)))
        else:
            d_ici = float("nan")
            d_short = float("nan")

        row_summary = {
            "n_dc_total": n_dc_tot,
            "n_dc_all_le030": n_dc_all_short,
            "n_dc_buzzfree": n_dc_buzzfree,
            "n_dc_paired": n_dc_paired,
            "mean_dc_min_ici_s": round(float(np.mean(tag_dc_bf)), 5) if n_dc_paired else None,
            "mean_ctrl_min_ici_s": round(float(np.mean(tag_ctrl_bf)), 5) if n_dc_paired else None,
            "delta_ici_s": round(d_ici, 5) if np.isfinite(d_ici) else None,
            "frac_dc_le030": round(float(np.mean(tag_dc_short)), 4) if n_dc_paired else None,
            "frac_ctrl_le030": round(float(np.mean(tag_ctrl_short)), 4) if n_dc_paired else None,
            "delta_short": round(d_short, 4) if np.isfinite(d_short) else None,
        }
        if is_dup:
            excluded_dup_controls[tg] = {
                **dup_info[tg],
                "rc_start_within_50ms_pct": rc_50ms_pct,
                "rc_start_within_50ms_plus7s_pct": rc_50ms_7s_pct,
                **row_summary,
            }
        else:
            if n_dc_paired >= 1:
                raw_d_ici_by_tag[tg] = d_ici
                raw_d_short_by_tag[tg] = d_short
            if tag_same_rc_diffs:
                same_rc_by_tag[tg] = float(np.mean(tag_same_rc_diffs))
            per_tag_results[tg] = row_summary

    qual_tags = [tg for tg in clean_tags if tg in raw_d_ici_by_tag]
    d_ici_vec = np.array([raw_d_ici_by_tag[tg] for tg in qual_tags], dtype=float)
    d_short_vec = np.array([raw_d_short_by_tag[tg] for tg in qual_tags], dtype=float)
    p_ici = exact_sign_flip_p(d_ici_vec)
    p_short = exact_sign_flip_p(d_short_vec)

    # Date-clustered sensitivity (8 deployment dates after dropping sw19_243a) + overlapping-recording 7-cluster sensitivity
    by_date_ici = defaultdict(list)
    by_date_short = defaultdict(list)
    by_ov_ici = defaultdict(list)
    by_ov_short = defaultdict(list)
    for tg in qual_tags:
        dt_key = tg[:-1]  # e.g., sw19_253
        ov_key = "sw19_254_255" if dt_key in ("sw19_254", "sw19_255") else dt_key
        by_date_ici[dt_key].append(raw_d_ici_by_tag[tg])
        by_date_short[dt_key].append(raw_d_short_by_tag[tg])
        by_ov_ici[ov_key].append(raw_d_ici_by_tag[tg])
        by_ov_short[ov_key].append(raw_d_short_by_tag[tg])
    date_keys = sorted(by_date_ici.keys())
    date_ici_vec = np.array([float(np.mean(by_date_ici[d])) for d in date_keys], dtype=float)
    date_short_vec = np.array([float(np.mean(by_date_short[d])) for d in date_keys], dtype=float)
    ov_keys = sorted(by_ov_ici.keys())
    ov_ici_vec = np.array([float(np.mean(by_ov_ici[d])) for d in ov_keys], dtype=float)
    ov_short_vec = np.array([float(np.mean(by_ov_short[d])) for d in ov_keys], dtype=float)

    dc_bf_arr = np.array([x[0] for x in pooled_dc_bf], dtype=float)
    ctrl_bf_arr = np.array([x[0] for x in pooled_ctrl_bf], dtype=float)
    dc_bf_short = np.array([x[1] for x in pooled_dc_bf], dtype=float)
    ctrl_bf_short = np.array([x[1] for x in pooled_ctrl_bf], dtype=float)

    # Leave-one-tag-out for BOTH delta_ici and delta_short (using unrounded vectors)
    loto_ici_max_p = max(exact_sign_flip_p(np.delete(d_ici_vec, i)) for i in range(len(qual_tags))) if qual_tags else None
    loto_short_max_p = max(exact_sign_flip_p(np.delete(d_short_vec, i)) for i in range(len(qual_tags))) if qual_tags else None

    G = len(qual_tags)
    n_paired_tot = len(pooled_dc_bf)
    med_dc = float(np.median(dc_bf_arr)) if n_paired_tot else float("nan")
    med_ctrl = float(np.median(ctrl_bf_arr)) if n_paired_tot else float("nan")
    mean_d_ici = float(d_ici_vec.mean()) if G else float("nan")

    if G < 8 or n_paired_tot < 30:
        verdict = "INCONCLUSIVE"
    elif mean_d_ici > 0 and p_ici < 0.05 and med_dc < 0.35 and med_ctrl > 0.45:
        verdict = "CONFIRMED"
    else:
        verdict = "DISCONFIRMED"

    same_rc_vec = np.array([same_rc_by_tag[tg] for tg in sorted(same_rc_by_tag)], dtype=float)

    return {
        "verdict": verdict,
        "n_clicks_total_12tags": int(total_clicks_12tags),
        "n_clicks_total_13tags_raw": int(total_clicks_13tags),
        "n_overlap_tags_raw": len(overlap_tags),
        "n_excluded_duplicate_tags": len(excluded_dup_controls),
        "max_clean_pair_2ms_pct": round(max_clean_pair_pct, 2),
        "max_clean_pair_2ms": max_clean_pair,
        "n_clock_passed": int(sum(1 for v in clock_gate.values() if v["passed"])),
        "n_qualifying_tags": G,
        "n_paired_buzzfree_dc": n_paired_tot,
        "n_positive_tags_ici": int(np.sum(d_ici_vec > 0)),
        "n_positive_tags_short": int(np.sum(d_short_vec > 0)),
        "mean_tag_delta_ici_s": round(mean_d_ici, 5) if np.isfinite(mean_d_ici) else None,
        "exact_sign_flip_p_ici": round(p_ici, 6) if np.isfinite(p_ici) else None,
        "mean_tag_delta_short": round(float(d_short_vec.mean()), 4) if G else None,
        "exact_sign_flip_p_short": round(p_short, 6) if np.isfinite(p_short) else None,
        "loto_max_p_ici": round(loto_ici_max_p, 6) if loto_ici_max_p is not None else None,
        "loto_max_p_short": round(loto_short_max_p, 6) if loto_short_max_p is not None else None,
        "date_clustered_sensitivity": {
            "n_dates": len(date_keys),
            "n_positive_dates_ici": int(np.sum(date_ici_vec > 0)),
            "mean_date_delta_ici_s": round(float(date_ici_vec.mean()), 5),
            "exact_sign_flip_p_ici": round(exact_sign_flip_p(date_ici_vec), 6),
            "exact_sign_flip_p_short": round(exact_sign_flip_p(date_short_vec), 6),
        },
        "overlapping_group_sensitivity": {
            "n_groups": len(ov_keys),
            "n_positive_groups_ici": int(np.sum(ov_ici_vec > 0)),
            "mean_group_delta_ici_s": round(float(ov_ici_vec.mean()), 5),
            "exact_sign_flip_p_ici": round(exact_sign_flip_p(ov_ici_vec), 6),
            "exact_sign_flip_p_short": round(exact_sign_flip_p(ov_short_vec), 6),
        },
        "same_rc_interval_sensitivity": {
            "n_tags": int(len(same_rc_vec)),
            "n_paired_events": int(len(pooled_dc_same_rc)),
            "median_dc_min_ici_s": round(float(np.median([x[0] for x in pooled_dc_same_rc])), 5),
            "median_ctrl_min_ici_s": round(float(np.median([x[0] for x in pooled_ctrl_same_rc])), 5),
            "frac_dc_le030": round(float(np.mean([x[1] for x in pooled_dc_same_rc])), 4),
            "frac_ctrl_le030": round(float(np.mean([x[1] for x in pooled_ctrl_same_rc])), 4),
            "mean_tag_delta_ici_s": round(float(same_rc_vec.mean()), 5),
            "exact_sign_flip_p_ici": round(exact_sign_flip_p(same_rc_vec), 6),
        },
        "pooled_dc_buzzfree": {
            "n": n_paired_tot,
            "quantiles_p10_p25_p50_p75_s": [round(float(q), 5) for q in np.percentile(dc_bf_arr, [10, 25, 50, 75])]
            if n_paired_tot
            else None,
            "frac_le030": round(float(dc_bf_short.mean()), 4) if n_paired_tot else None,
        },
        "pooled_ctrl_buzzfree": {
            "n": n_paired_tot,
            "quantiles_p10_p25_p50_p75_s": [round(float(q), 5) for q in np.percentile(ctrl_bf_arr, [10, 25, 50, 75])]
            if n_paired_tot
            else None,
            "frac_le030": round(float(ctrl_bf_short.mean()), 4) if n_paired_tot else None,
        },
        "pooled_all_dc_incl_buzz": {
            "n": len(pooled_dc_all),
            "median_min_ici_s": round(float(np.median([x[0] for x in pooled_dc_all])), 5) if pooled_dc_all else None,
            "frac_le030": round(float(np.mean([x[1] for x in pooled_dc_all])), 4) if pooled_dc_all else None,
        },
        "secondary_real_dw_in_rc_buzzfree": {
            "n": len(pooled_real_dw_bf),
            "median_min_ici_s": round(float(np.median([x[0] for x in pooled_real_dw_bf])), 5)
            if pooled_real_dw_bf
            else None,
            "frac_le030": round(float(np.mean([x[1] for x in pooled_real_dw_bf])), 4) if pooled_real_dw_bf else None,
            "raw_counts": dict(Counter(x[2] for x in pooled_real_dw_bf)),
        },
        "excluded_duplicate_controls": excluded_dup_controls,
        "clock_gate": clock_gate,
        "per_tag": per_tag_results,
    }


# =============================================================================
# TEST C2a: S160W WENSVEEN ET AL. (2025) REFITS (FULL 2x2 FACTORIAL + STRICT PKW)
# =============================================================================

def build_s160w_repaired_columns(audit: pd.DataFrame, s160: pd.DataFrame) -> pd.DataFrame:
    df = s160.copy()
    df["ind"] = df["ind"].astype(str)
    df["dt"] = pd.to_numeric(df["datetime"]).astype(float)
    aud19 = audit[audit["ind"].str.startswith("sw19_") & (audit["label"] == "DW") & np.isfinite(audit["GMTtime"])]
    aud19_tags = set(audit[audit["ind"].str.startswith("sw19_")]["ind"].unique())

    df["DW_2h_pub"] = (df["DW_2h"].to_numpy(float) == 1).astype(np.int32)
    for col in (
        "DW_2h_all_nopre",
        "DW_2h_all_causal",
        "DW_2h_dc_only",
        "DW_2h_dc_only_causal",
        "DW_2h_nodc_pubwin",
        "DW_2h_nodc_causal",
        "DW_2h_truebf_causal",
        "DW_2h_strict_pkw_causal",
    ):
        df[col] = 0

    for tg, idx in df.groupby("ind").groups.items():
        if tg not in aud19_tags:
            continue
        dts = df.loc[idx, "dt"].to_numpy(float)
        sub = aud19[aud19["ind"] == tg]
        evs_all = [(float(r.GMTtime), float(r.GMTtime + r.duration)) for r in sub.itertuples(index=False)]
        evs_dc = [(float(r.GMTtime), float(r.GMTtime + r.duration)) for r in sub.itertuples(index=False) if r.label_orig == "dc"]
        evs_nodc = [(float(r.GMTtime), float(r.GMTtime + r.duration)) for r in sub.itertuples(index=False) if r.label_orig != "dc"]
        evs_truebf = [(float(r.GMTtime), float(r.GMTtime + r.duration)) for r in sub.itertuples(index=False) if r.label_orig in TRUE_BF_RAW]
        evs_strict = [(float(r.GMTtime), float(r.GMTtime + r.duration)) for r in sub.itertuples(index=False) if r.label_orig == "pkw"]

        # Remove ONLY the -7.5 min future look-ahead while keeping the published +127.5 min trailing bound
        df.loc[idx, "DW_2h_all_nopre"] = build_window_flag(dts, evs_all, -60.0, 7590.0, strict_lo=True)
        df.loc[idx, "DW_2h_all_causal"] = build_window_flag(dts, evs_all, -60.0, 7200.0, strict_lo=True)
        df.loc[idx, "DW_2h_dc_only"] = build_window_flag(dts, evs_dc, -510.0, 7590.0)
        df.loc[idx, "DW_2h_dc_only_causal"] = build_window_flag(dts, evs_dc, -60.0, 7200.0, strict_lo=True)
        df.loc[idx, "DW_2h_nodc_pubwin"] = build_window_flag(dts, evs_nodc, -510.0, 7590.0)
        df.loc[idx, "DW_2h_nodc_causal"] = build_window_flag(dts, evs_nodc, -60.0, 7200.0, strict_lo=True)
        df.loc[idx, "DW_2h_truebf_causal"] = build_window_flag(dts, evs_truebf, -60.0, 7200.0, strict_lo=True)
        df.loc[idx, "DW_2h_strict_pkw_causal"] = build_window_flag(dts, evs_strict, -60.0, 7200.0, strict_lo=True)

    return df


def _build_s160w_cov_matrix(sub: pd.DataFrame, target: str, bf_col: str, mode: str) -> np.ndarray:
    bf = sub[bf_col].to_numpy(float)
    ang = 2.0 * np.pi * sub["solarnoon"].to_numpy(float) / 24.0
    cols = [np.ones(len(sub)), bf, np.sin(ang), np.cos(ang), np.sin(2 * ang), np.cos(2 * ang)]
    if target == "BUZZ_pres":
        d = (sub["depth_first"].to_numpy(float) - sub["depth_first"].mean()) / max(float(sub["depth_first"].std()), 1.0)
        cols.extend([d, d**2, d**3])
    if target == "fluken":
        st_vals = sorted(sub["state"].astype(str).unique())[1:]
        for sv in st_vals:
            cols.append((sub["state"].astype(str).to_numpy() == sv).astype(float))
    if mode == "exposures":
        sel = (sub["SEL_max_incr"].to_numpy(float) - sub["SEL_max_incr"].mean()) / max(float(sub["SEL_max_incr"].std()), 1.0)
        dist = (sub["SL_hrange_min"].to_numpy(float) - sub["SL_hrange_min"].mean()) / max(float(sub["SL_hrange_min"].std()), 1.0)
        pr = (sub["prev_hrange"].to_numpy(float) - sub["prev_hrange"].mean()) / max(float(sub["prev_hrange"].std()), 1.0)
        pp = (sub["prev_hrange_post"].to_numpy(float) - sub["prev_hrange_post"].mean()) / max(float(sub["prev_hrange_post"].std()), 1.0)
        cols.extend([sel, dist, sel * dist, pr, pp])
    return np.column_stack(cols)


def fit_s160w_variant(df: pd.DataFrame, mask: np.ndarray, target: str, bf_col: str, mode: str) -> dict:
    sub = df.loc[mask].copy()
    sub = sub[np.isfinite(sub[target]) & np.isfinite(sub["solarnoon"]) & np.isfinite(sub[bf_col])].copy()
    if target == "BUZZ_pres":
        sub = sub[np.isfinite(sub["depth_first"])].copy()
    if mode == "exposures":
        for c in ("SEL_max_incr", "SL_hrange_min", "prev_hrange", "prev_hrange_post"):
            sub = sub[np.isfinite(sub[c])].copy()

    wh_diffs = []
    wh_names = []
    for tg, g in sub.groupby("ind"):
        g0 = g[g[bf_col] == 0][target].to_numpy(float)
        g1 = g[g[bf_col] == 1][target].to_numpy(float)
        if len(g0) >= 1 and len(g1) >= 1:
            wh_diffs.append(float(g1.mean() - g0.mean()))
            wh_names.append(tg)

    bf = sub[bf_col].to_numpy(float)
    y = sub[target].to_numpy(float)
    clusters = sub["ind"].to_numpy(str)
    # 14 physical whales: collapse retagged sw19_253b + sw19_253c into one physical whale cluster
    phys_clusters = np.where(np.isin(clusters, ["sw19_253b", "sw19_253c"]), "sw19_253bc", clusters)
    tags_sorted = sorted(sub["ind"].unique())
    X_cov = _build_s160w_cov_matrix(sub, target, bf_col, mode)
    X_ols = np.column_stack([X_cov] + [(clusters == tg).astype(float) for tg in tags_sorted[1:]])

    df_both = max(len(wh_diffs) - 1, 1)
    fam = "quasipoisson" if target == "fluken" else "quasibinomial"
    glm = cluster_glm_sym(
        y, X_cov, clusters, col_idx=1, family=fam, ridge=1e-6, fe_ridge=1e-6, df_override=df_both, compute_cr2=True, phys_clusters=phys_clusters
    )
    ols = cluster_ols(y, X_ols, clusters, col_idx=1, df_override=df_both)

    lowo_betas = []
    for tg in wh_names:
        m = clusters != tg
        if np.sum(bf[m] == 1) > 0 and np.sum(bf[m] == 0) > 0:
            sub_m = sub.loc[m]
            c_m = sub_m["ind"].to_numpy(str)
            y_m = sub_m[target].to_numpy(float)
            X_cov_m = _build_s160w_cov_matrix(sub_m, target, bf_col, mode)
            g_m = cluster_glm_sym(y_m, X_cov_m, c_m, col_idx=1, family=fam, ridge=1e-6, fe_ridge=1e-6)
            if g_m["beta"] is not None:
                lowo_betas.append(g_m["beta"])

    return {
        "n_rows": int(len(sub)),
        "n_bf1": int(np.sum(bf == 1)),
        "n_whales_total": int(len(tags_sorted)),
        "n_whales_with_both": int(len(wh_diffs)),
        "whales_with_both": wh_names,
        "within_whale_mean_diff": round(float(np.mean(wh_diffs)), 5) if wh_diffs else None,
        "within_whale_sign_flip_p": round(exact_sign_flip_p(np.array(wh_diffs)), 6) if wh_diffs else None,
        "glm_beta": round(glm["beta"], 5) if glm["beta"] is not None else None,
        "glm_se_cluster": round(glm["se"], 5) if glm["se"] is not None else None,
        "glm_t": round(glm["t"], 4) if glm["t"] is not None else None,
        "glm_p_cluster": round(glm["p"], 6) if glm["p"] is not None else None,
        "glm_p_cluster_df_both": round(glm["p_df_both"], 6) if glm["p_df_both"] is not None else None,
        "glm_se_cr2": round(glm["se_cr2"], 5) if glm["se_cr2"] is not None else None,
        "glm_p_cr2": round(glm["p_cr2"], 6) if glm["p_cr2"] is not None else None,
        "glm_se_cr2_phys14": round(glm["se_cr2_phys"], 5) if glm["se_cr2_phys"] is not None else None,
        "glm_p_cr2_phys14": round(glm["p_cr2_phys"], 6) if glm["p_cr2_phys"] is not None else None,
        "ols_beta": round(ols["beta"], 5),
        "ols_se_cluster": round(ols["se"], 5),
        "ols_p_cluster": round(ols["p"], 6),
        "ols_p_cluster_df_both": round(ols["p_df_both"], 6),
        "lowo_glm_beta_range": [round(min(lowo_betas), 5), round(max(lowo_betas), 5)] if lowo_betas else None,
    }


def _eval_c2a_rule(pub: dict, nodc: dict, tbf: dict, p_key: str = "glm_p_cr2") -> str:
    """Apply pre-registered plan.md:70-74 C2a decision rule to a single (baseline or exposures) panel."""
    pub_neg = pub["glm_beta"] < 0 and pub[p_key] < 0.05
    tbf_disconf = (
        tbf["glm_beta"] is not None
        and tbf["glm_beta"] < 0
        and tbf[p_key] < 0.05
        and abs(tbf["glm_beta"]) >= 0.5 * abs(pub["glm_beta"])
    )
    nodc_disconf = (
        nodc["glm_beta"] is not None
        and nodc["glm_beta"] < 0
        and nodc[p_key] < 0.05
        and abs(nodc["glm_beta"]) >= 0.5 * abs(pub["glm_beta"])
    )
    tbf_collapses = tbf["glm_beta"] is not None and (
        tbf["glm_beta"] >= 0 or (tbf[p_key] >= 0.05 and abs(tbf["glm_beta"]) < 0.5 * abs(pub["glm_beta"]))
    )
    nodc_collapses = nodc["glm_beta"] is not None and (
        nodc["glm_beta"] >= 0 or (nodc[p_key] >= 0.05 and abs(nodc["glm_beta"]) < 0.5 * abs(pub["glm_beta"]))
    )
    if tbf_disconf or nodc_disconf:
        return "DISCONFIRMED"
    if pub_neg and tbf_collapses and nodc_collapses:
        return "CONFIRMED"
    return "INCONCLUSIVE"


def run_test_c2a(audit: pd.DataFrame, s160_raw: dict) -> dict:
    df = build_s160w_repaired_columns(audit, s160_raw["mtab"])
    aud19_tags = set(audit[audit["ind"].str.startswith("sw19_")]["ind"].unique())
    in_aud = df["ind"].isin(aud19_tags).to_numpy(bool)
    b_mask = np.asarray(s160_raw["fitBool_baseline"], dtype=bool) & in_aud
    e_mask = np.asarray(s160_raw["fitBool_exposures"], dtype=bool) & in_aud
    st_str = df["state"].astype(str).to_numpy()
    df["NF_bin"] = (st_str == "NF Active").astype(float)

    variants = (
        "DW_2h_pub",
        "DW_2h_all_nopre",
        "DW_2h_all_causal",
        "DW_2h_dc_only",
        "DW_2h_dc_only_causal",
        "DW_2h_nodc_pubwin",
        "DW_2h_nodc_causal",
        "DW_2h_truebf_causal",
        "DW_2h_strict_pkw_causal",
    )
    out = {"baseline": {}, "exposures": {}}
    for mode, base_m in (("baseline", b_mask), ("exposures", e_mask)):
        for target, extra_m in [
            ("NF_prob", np.ones(len(df), dtype=bool)),
            ("NF_bin", np.ones(len(df), dtype=bool)),
            ("fluken", st_str != "Surface"),
            ("BUZZ_pres", ~np.isin(st_str, ["Surface", "Resting", "NF Active"])),
        ]:
            out[mode][target] = {}
            for v in variants:
                out[mode][target][v] = fit_s160w_variant(df, base_m & extra_m, target, v, mode)

    v_exp_cr2 = _eval_c2a_rule(out["exposures"]["NF_prob"]["DW_2h_pub"], out["exposures"]["NF_prob"]["DW_2h_nodc_causal"], out["exposures"]["NF_prob"]["DW_2h_truebf_causal"], "glm_p_cr2")
    v_base_cr2 = _eval_c2a_rule(out["baseline"]["NF_prob"]["DW_2h_pub"], out["baseline"]["NF_prob"]["DW_2h_nodc_causal"], out["baseline"]["NF_prob"]["DW_2h_truebf_causal"], "glm_p_cr2")
    v_base_cr2_p14 = _eval_c2a_rule(out["baseline"]["NF_prob"]["DW_2h_pub"], out["baseline"]["NF_prob"]["DW_2h_nodc_causal"], out["baseline"]["NF_prob"]["DW_2h_truebf_causal"], "glm_p_cr2_phys14")
    v_exp_cr1 = _eval_c2a_rule(out["exposures"]["NF_prob"]["DW_2h_pub"], out["exposures"]["NF_prob"]["DW_2h_nodc_causal"], out["exposures"]["NF_prob"]["DW_2h_truebf_causal"], "glm_p_cluster")
    v_base_cr1 = _eval_c2a_rule(out["baseline"]["NF_prob"]["DW_2h_pub"], out["baseline"]["NF_prob"]["DW_2h_nodc_causal"], out["baseline"]["NF_prob"]["DW_2h_truebf_causal"], "glm_p_cluster")

    return {
        "verdict_cr2_exposures": v_exp_cr2,
        "verdict_cr2_baseline": v_base_cr2,
        "verdict_cr2_baseline_phys14": v_base_cr2_p14,
        "verdict_cr1_exposures": v_exp_cr1,
        "verdict_cr1_baseline": v_base_cr1,
        "summary_nf_prob_exposures": {v: out["exposures"]["NF_prob"][v] for v in variants},
        "summary_nf_prob_baseline": {v: out["baseline"]["NF_prob"][v] for v in variants},
        "summary_fluken_exposures_2x2": {
            v: out["exposures"]["fluken"][v]
            for v in ("DW_2h_pub", "DW_2h_all_nopre", "DW_2h_all_causal", "DW_2h_nodc_pubwin", "DW_2h_nodc_causal", "DW_2h_dc_only", "DW_2h_truebf_causal", "DW_2h_strict_pkw_causal")
        },
        "models": out,
        "power_note_truebf_whales": {
            "baseline_whales_with_both_truebf": out["baseline"]["NF_prob"]["DW_2h_truebf_causal"]["n_whales_with_both"],
            "exposures_whales_with_both_truebf": out["exposures"]["NF_prob"]["DW_2h_truebf_causal"]["n_whales_with_both"],
            "baseline_whales_with_both_strict_pkw": out["baseline"]["NF_prob"]["DW_2h_strict_pkw_causal"]["n_whales_with_both"],
            "exposures_whales_with_both_strict_pkw": out["exposures"]["NF_prob"]["DW_2h_strict_pkw_causal"]["n_whales_with_both"],
        },
    }


# =============================================================================
# TEST C2b: S2648R BURSLEM ET AL. (2026) mtabs.rd & dtabs.rd (2009-2019)
# =============================================================================

def split_monotonic_segments(g: pd.DataFrame) -> list[pd.DataFrame]:
    """Split a whale's mtab rows wherever sfromtot resets backward (e.g. sw19_253abc = 253b + 253c)."""
    sf = g["sfromtot"].to_numpy(float)
    cuts = [0] + (np.where(np.diff(sf) < 0)[0] + 1).tolist() + [len(g)]
    return [g.iloc[cuts[k] : cuts[k + 1]] for k in range(len(cuts) - 1)]


def align_segment_audit_events(audit: pd.DataFrame, ind_name: str, seg: pd.DataFrame) -> tuple[list[tuple], dict]:
    """Align a single monotonic mtab segment to its best-matching component audit tag (1-second precision)."""
    comp_tags = MERGED_2019_MAP.get(ind_name, [ind_name])
    aud_sub = audit[audit["ind"].isin(comp_tags) & np.isfinite(audit["sfromtot"])]
    if len(aud_sub) == 0:
        return [], {"matched_tag": None, "shift_s": 0.0, "buzz_match": None}

    mt_t = seg["sfromtot"].to_numpy(float)
    bz_mt = mt_t[seg["nBUZZ"].to_numpy(float) > 0]

    # Single non-merged tag: verify 0 s alignment directly
    if len(comp_tags) == 1:
        ctg = comp_tags[0]
        sub_c = aud_sub[aud_sub["ind"] == ctg]
        c_bz = sub_c[sub_c["label"] == "BUZZ"]["sfromtot"].to_numpy(float)
        m0 = float(np.mean([np.any((bz_mt <= b) & (bz_mt + 60.0 > b)) for b in c_bz])) if (len(c_bz) >= 3 and len(bz_mt) >= 3) else None
        evs = [(float(r.sfromtot), float(r.sfromtot + r.duration), r.label_orig, ctg) for r in sub_c[sub_c["label"] == "DW"].itertuples(index=False)]
        return evs, {"matched_tag": ctg, "shift_s": 0.0, "buzz_match": round(m0, 4) if m0 is not None else None}

    # Merged double/triple tag: check 0-s shift across components first; if one matches >=0.7, select best at 0 s
    zero_scores = []
    for ctg in comp_tags:
        sub_c = aud_sub[aud_sub["ind"] == ctg]
        c_bz = sub_c[sub_c["label"] == "BUZZ"]["sfromtot"].to_numpy(float)
        if len(c_bz) >= 3 and len(bz_mt) >= 3:
            m0 = float(np.mean([np.any((bz_mt <= b) & (bz_mt + 60.0 > b)) for b in c_bz]))
            zero_scores.append((m0, ctg, 0.0))
    best_zero = max(zero_scores, default=(0.0, None, 0.0))
    if best_zero[0] >= 0.7:
        best_m, best_ctg, best_sh = best_zero
    else:
        # Coarse 10-min -> 1-min -> 1-sec search across components (e.g. sw19_250ab -> sw19_250a at -559 s)
        best_m, best_ctg, best_sh = best_zero
        for ctg in comp_tags:
            sub_c = aud_sub[aud_sub["ind"] == ctg]
            c_bz = sub_c[sub_c["label"] == "BUZZ"]["sfromtot"].to_numpy(float)
            if len(c_bz) < 3 or len(bz_mt) < 3:
                continue
            cm, csh = 0.0, 0.0
            for sh_min in range(-2160, 2161, 10):
                sh = sh_min * 60.0
                mc = float(np.mean([np.any((bz_mt <= b + sh) & (bz_mt + 60.0 > b + sh)) for b in c_bz]))
                if mc > cm:
                    cm, csh = mc, sh
            for sh_min in range(int(csh // 60) - 15, int(csh // 60) + 16):
                sh = sh_min * 60.0
                mc = float(np.mean([np.any((bz_mt <= b + sh) & (bz_mt + 60.0 > b + sh)) for b in c_bz]))
                if mc > cm:
                    cm, csh = mc, sh
            for sh in range(int(csh) - 60, int(csh) + 61):
                mc = float(np.mean([np.any((bz_mt <= b + sh) & (bz_mt + 60.0 > b + sh)) for b in c_bz]))
                if mc > cm:
                    cm, csh = mc, float(sh)
            if cm > best_m:
                best_m, best_ctg, best_sh = cm, ctg, csh

    if best_ctg is None or best_m < 0.7:
        return [], {"matched_tag": None, "shift_s": 0.0, "buzz_match": round(best_m, 4)}
    sub_c = aud_sub[aud_sub["ind"] == best_ctg]
    evs = [
        (float(r.sfromtot) + best_sh, float(r.sfromtot + r.duration) + best_sh, r.label_orig, best_ctg)
        for r in sub_c[sub_c["label"] == "DW"].itertuples(index=False)
    ]
    return evs, {"matched_tag": best_ctg, "shift_s": float(best_sh), "buzz_match": round(best_m, 4)}


def match_dtab_to_mtab_dives_no_fallback(g_m_all: pd.DataFrame, g_d: pd.DataFrame) -> list[tuple | None]:
    """Monotonic dive alignment preserving mtab segment order; returns None for unmapped dives (never positional fallback)."""
    m_dives = []
    for seg_i, seg in enumerate(split_monotonic_segments(g_m_all)):
        for dv, gg in seg[seg["dive"] > 0].groupby("dive", sort=True):
            ts = gg["sfromtot"].to_numpy(float)
            ds = gg["depth_mean"].to_numpy(float)
            tt = gg["tt_reco_bf"].to_numpy(float)
            m_dives.append((seg_i, float(ts.min()), float(ts.max()) + 60.0, float(ds.max()), float(ts.max() - ts.min() + 60.0), float(tt.mean()), float(tt.max())))
    nd, nm = len(g_d), len(m_dives)
    d_rows = [(float(r.dur), float(r.Max_depth)) for r in g_d.itertuples(index=False)]
    INF = 1e18
    if nm == 0 or nd == 0:
        return [None] * nd
    if nm >= nd:
        dp = np.full((nd + 1, nm + 1), INF, dtype=float)
        par = np.full((nd + 1, nm + 1), -1, dtype=int)
        dp[0, :] = 0.0
        for i in range(1, nd + 1):
            dur, mxd = d_rows[i - 1]
            bp, bk = INF, -1
            for j in range(i, nm - (nd - i) + 1):
                if dp[i - 1, j - 1] < bp:
                    bp, bk = dp[i - 1, j - 1], j - 1
                _, _, _, md, mdur, _, _ = m_dives[j - 1]
                cost = abs(mdur - dur) / max(dur, 60.0) + abs(md - mxd) / max(mxd, 50.0)
                dp[i, j] = bp + cost
                par[i, j] = bk
        j_end = int(np.argmin(dp[nd, 1:])) + 1
        out: list[tuple | None] = [None] * nd
        cj = j_end
        for i in range(nd, 0, -1):
            out[i - 1] = m_dives[cj - 1]
            cj = int(par[i, cj])
        return out
    else:
        dp = np.full((nm + 1, nd + 1), INF, dtype=float)
        par = np.full((nm + 1, nd + 1), -1, dtype=int)
        dp[0, :] = 0.0
        for i in range(1, nm + 1):
            _, _, _, md, mdur, _, _ = m_dives[i - 1]
            bp, bk = INF, -1
            for j in range(i, nd - (nm - i) + 1):
                if dp[i - 1, j - 1] < bp:
                    bp, bk = dp[i - 1, j - 1], j - 1
                dur, mxd = d_rows[j - 1]
                cost = abs(mdur - dur) / max(dur, 60.0) + abs(md - mxd) / max(mxd, 50.0)
                dp[i, j] = bp + cost
                par[i, j] = bk
        j_end = int(np.argmin(dp[nm, 1:])) + 1
        out = [None] * nd
        cj = j_end
        for i in range(nm, 0, -1):
            out[cj - 1] = m_dives[i - 1]
            cj = int(par[i, cj])
        return out


def _fit_dive_table_model(sub_df: pd.DataFrame, target: str, bf_col: str, include_sonar: bool = True) -> dict:
    s = sub_df[
        np.isfinite(sub_df[target])
        & np.isfinite(sub_df[bf_col])
        & np.isfinite(sub_df["Bathy"])
        & np.isfinite(sub_df["BD.mean"])
        & np.isfinite(sub_df["ts_solno"])
    ].copy()
    x_bf = s[bf_col].to_numpy(float) / 900.0
    y = s[target].to_numpy(float)
    cl = s["ind"].to_numpy(str)
    ang = 2.0 * np.pi * s["ts_solno"].to_numpy(float) / 24.0
    bathy = (s["Bathy"].to_numpy(float) - s["Bathy"].mean()) / max(float(s["Bathy"].std()), 1.0)
    bd = (s["BD.mean"].to_numpy(float) - s["BD.mean"].mean()) / max(float(s["BD.mean"].std()), 1.0)
    # Note: BD.mean is whale-constant (collinear with whale fixed effects); retained in X_cov with rank-aware OLS
    cov_cols = [np.ones(len(s)), x_bf, np.sin(ang), np.cos(ang), bathy, bd]
    if include_sonar and "SEL_cum_prev" in s.columns:
        sel = np.where(np.isfinite(s["SEL_cum_prev"]), s["SEL_cum_prev"].to_numpy(float), 0.0)
        if sel.std() > 0:
            cov_cols.append((sel - sel.mean()) / sel.std())
    X_cov = np.column_stack(cov_cols)
    tags_u = sorted(s["ind"].unique())
    X_ols = np.column_stack([X_cov] + [(cl == tg).astype(float) for tg in tags_u[1:]])

    wdiffs = []
    for tg, g in s.groupby("ind"):
        g0 = g[g[bf_col] == 0][target].to_numpy(float)
        g1 = g[g[bf_col] > 0][target].to_numpy(float)
        if len(g0) >= 1 and len(g1) >= 1:
            wdiffs.append(float(g1.mean() - g0.mean()))
    df_both = max(len(wdiffs) - 1, 1)

    ols = cluster_ols(y, X_ols, cl, col_idx=1, df_override=df_both)
    glm = None
    if target in ("p_deepgi", "non_foraging"):
        # Symmetric whale-intercept ridge (invariant to whale ordering; drop whale-constant bd from penalized GLM covs)
        X_cov_glm = np.delete(X_cov, 5, axis=1)
        glm = cluster_glm_sym(
            np.clip(y, 0.0, 1.0), X_cov_glm, cl, col_idx=1, family="quasibinomial", ridge=1e-6, fe_ridge=0.05, df_override=df_both
        )

    return {
        "n_dives": int(len(s)),
        "n_bf_pos": int((s[bf_col] > 0).sum()),
        "n_whales": int(len(tags_u)),
        "n_whales_both": int(len(wdiffs)),
        "within_whale_mean_diff": round(float(np.mean(wdiffs)), 4) if wdiffs else None,
        "within_whale_sign_flip_p": round(exact_sign_flip_p(np.array(wdiffs)), 6) if wdiffs else None,
        "ols_beta_per_900m": round(ols["beta"], 4),
        "ols_se_cluster": round(ols["se"], 4),
        "ols_t": round(ols["t"], 4),
        "ols_p_cluster": round(ols["p"], 6),
        "ols_p_cluster_df_both": round(ols["p_df_both"], 6),
        "ols_rank": int(ols["rank"]),
        "glm_beta_per_900m": round(glm["beta"], 4) if (glm and glm["beta"] is not None) else None,
        "glm_se_cluster": round(glm["se"], 4) if (glm and glm["se"] is not None) else None,
        "glm_p_cluster": round(glm["p"], 6) if (glm and glm["p"] is not None) else None,
        "glm_p_cluster_df_both": round(glm["p_df_both"], 6) if (glm and glm["p_df_both"] is not None) else None,
        "glm_separated": bool(glm.get("separated", False)) if glm else None,
    }


def _reconstruct_dtab_and_link_base(
    dtab: pd.DataFrame, base: pd.DataFrame, mtab: pd.DataFrame, seg_evs_map: dict[str, list[list[tuple]]]
) -> tuple[pd.DataFrame, pd.DataFrame, dict, dict]:
    """Reconstruct dive-start exposures on dtab with depth-quality filtering, then inherit identically onto base via 1-to-1 dive linkage."""
    df = dtab.copy()
    recon_cols = (
        "tt_reco_bf_recon_pub_divestart",
        "tt_reco_bf_recon_pub_zero_lt20",
        "tt_reco_bf_nodc_causal",
        "tt_reco_bf_truebf_causal",
        "tt_reco_bf_truebf_causal_zero_lt20",
        "tt_reco_bf_truebf_diveend",
        "mtab_dive_tt_mean",
        "mtab_dive_tt_max",
    )
    for col in recon_cols:
        df[col] = np.nan

    n_unmapped = 0
    n_quality_rejected = 0
    for ind_name, idx in df.groupby("ind", sort=False).groups.items():
        g_m = mtab[mtab["ind"] == ind_name]
        g_d = df.loc[idx]
        matched = match_dtab_to_mtab_dives_no_fallback(g_m, g_d)
        for row_idx, m_info in zip(idx, matched):
            if m_info is None:
                n_unmapped += 1
                continue
            seg_i, sf0, sf1, m_maxd, _, tt_mean, tt_max = m_info
            d_maxd = float(df.loc[row_idx, "Max_depth"])
            # Reject impossible dive pairings where minute-mean depth exceeds dive Max_depth by >100 m
            if m_maxd > d_maxd + 100.0:
                n_quality_rejected += 1
                continue
            evs = seg_evs_map[ind_name][seg_i]
            evs_all = [(e[0], e[1]) for e in evs]
            evs_nodc = [(e[0], e[1]) for e in evs if e[2] != "dc"]
            evs_truebf = [(e[0], e[1]) for e in evs if e[2] in TRUE_BF_RAW]

            # dtab uses dive-start time without +-7.5m padding (and zeros Max_depth < 20 m)
            r_pub = float(build_tt_reco_series(np.array([sf0]), evs_all, pre_pad_s=0.0, post_pad_s=0.0)[0])
            r_nodc = float(build_tt_reco_series(np.array([sf0]), evs_nodc, pre_pad_s=0.0, post_pad_s=0.0)[0])
            r_tbf = float(build_tt_reco_series(np.array([sf0]), evs_truebf, pre_pad_s=0.0, post_pad_s=0.0)[0])
            r_tbf_end = float(build_tt_reco_series(np.array([sf1]), evs_truebf, pre_pad_s=0.0, post_pad_s=0.0)[0])

            is_lt20 = d_maxd < 20.0
            df.loc[row_idx, "tt_reco_bf_recon_pub_divestart"] = r_pub
            df.loc[row_idx, "tt_reco_bf_recon_pub_zero_lt20"] = 0.0 if is_lt20 else r_pub
            df.loc[row_idx, "tt_reco_bf_nodc_causal"] = r_nodc
            df.loc[row_idx, "tt_reco_bf_truebf_causal"] = r_tbf
            df.loc[row_idx, "tt_reco_bf_truebf_causal_zero_lt20"] = 0.0 if is_lt20 else r_tbf
            df.loc[row_idx, "tt_reco_bf_truebf_diveend"] = r_tbf_end
            df.loc[row_idx, "mtab_dive_tt_mean"] = tt_mean
            df.loc[row_idx, "mtab_dive_tt_max"] = tt_max

    # Exact 1-to-1 linkage of every base dive -> unique dtab dive so base inherits identical exposures
    dtab_key_to_row = {
        (str(r.ind), round(float(r.dur), 4), round(float(r.Max_depth), 4), round(float(r.tt_reco_bf), 4)): i
        for i, r in enumerate(df.itertuples(index=False))
    }
    assert len(dtab_key_to_row) == len(df), "Duplicate (ind, dur, Max_depth, tt_reco_bf) keys in dtab!"
    bf = base.copy()
    for col in recon_cols:
        bf[col] = np.nan
    linked_rows = set()
    for b_idx, r in enumerate(bf.itertuples(index=False)):
        k = (str(r.ind), round(float(r.dur), 4), round(float(r.Max_depth), 4), round(float(r.tt_reco_bf), 4))
        d_i = dtab_key_to_row.get(k)
        assert d_i is not None and d_i not in linked_rows, f"Failed unique 1-to-1 base->dtab linkage for {k}"
        linked_rows.add(d_i)
        for col in recon_cols:
            bf.loc[b_idx, col] = df.loc[d_i, col]

    def _stats(tbl_f: pd.DataFrame, unm: int | None = None, qrej: int | None = None) -> dict:
        mapped = tbl_f[np.isfinite(tbl_f["tt_reco_bf_recon_pub_divestart"])]
        obs = mapped["tt_reco_bf"].to_numpy(float)
        denom = float(np.sum((obs - obs.mean()) ** 2))
        r2_fn = lambda col: round(float(1.0 - np.sum((obs - mapped[col].to_numpy(float)) ** 2) / denom), 6)
        corr_fn = lambda col: round(float(np.corrcoef(obs, mapped[col].to_numpy(float))[0, 1]), 6)
        st = {
            "n_dives_total": int(len(tbl_f)),
            "n_dives_mapped_clean": int(len(mapped)),
            "nz_dives_published": int((tbl_f["tt_reco_bf"] > 0).sum()),
            "nz_dives_truebf_causal_mapped": int((mapped["tt_reco_bf_truebf_causal"] > 0).sum()),
            "r2_vs_published_divestart_raw": r2_fn("tt_reco_bf_recon_pub_divestart"),
            "corr_vs_published_divestart_raw": corr_fn("tt_reco_bf_recon_pub_divestart"),
            "r2_vs_published_divestart_zero_lt20": r2_fn("tt_reco_bf_recon_pub_zero_lt20"),
            "corr_vs_published_divestart_zero_lt20": corr_fn("tt_reco_bf_recon_pub_zero_lt20"),
            "r2_vs_published_mtab_mean": r2_fn("mtab_dive_tt_mean"),
            "r2_vs_published_mtab_max": r2_fn("mtab_dive_tt_max"),
        }
        if unm is not None:
            st["n_dives_unmapped_short"] = int(unm)
            st["n_dives_quality_rejected_depth100m"] = int(qrej or 0)
        return st

    return df, bf, _stats(df, n_unmapped, n_quality_rejected), _stats(bf)


def run_test_c2b(audit: pd.DataFrame, mtabs_raw: dict, dtabs_raw: dict) -> dict:
    mtab = mtabs_raw["mtab"].reset_index(drop=True).copy()
    mtab["ind"] = mtab["ind"].astype(str)
    dtab = dtabs_raw["dtab"].reset_index(drop=True).copy()
    dtab["ind"] = dtab["ind"].astype(str)
    dtab = dtab[np.isfinite(dtab["BD.mean"])].reset_index(drop=True)
    base = dtabs_raw["base"].reset_index(drop=True).copy()
    base["ind"] = base["ind"].astype(str)
    base = base[np.isfinite(base["BD.mean"])].reset_index(drop=True)

    # Step 1: Segment-preserving mtabs.rd reconstruction & unbiased nearest-event look-ahead
    mtab["tt_reco_bf_recon_pub"] = 0.0
    mtab["tt_reco_bf_nodc_causal"] = 0.0
    mtab["tt_reco_bf_truebf_causal"] = 0.0

    lookahead_pre = []
    lookahead_2019 = []
    lookahead_by_tag: dict[str, list[float]] = {}
    n_nonedge_transitions_total = 0
    n_nonedge_transitions_unmatched = 0
    seg_evs_map: dict[str, list[list[tuple]]] = {}
    merged_alignment_info: dict[str, list[dict]] = {}

    for ind_name, idx in mtab.groupby("ind", sort=False).groups.items():
        g_all = mtab.loc[idx]  # Preserve original segment order (do NOT sort across sfromtot resets!)
        segs = split_monotonic_segments(g_all)
        seg_evs_map[ind_name] = []
        tag_las = []
        for seg in segs:
            evs, info = align_segment_audit_events(audit, ind_name, seg)
            seg_evs_map[ind_name].append(evs)
            if ind_name in MERGED_2019_MAP:
                merged_alignment_info.setdefault(ind_name, []).append(info)
            ts = seg["sfromtot"].to_numpy(float)
            pub_tt = seg["tt_reco_bf"].to_numpy(float)

            evs_all = [(e[0], e[1]) for e in evs]
            evs_nodc = [(e[0], e[1]) for e in evs if e[2] != "dc"]
            evs_truebf = [(e[0], e[1]) for e in evs if e[2] in TRUE_BF_RAW]

            recon_pub = build_tt_reco_series(ts, evs_all, pre_pad_s=510.0, post_pad_s=390.0, horizon_min=900.0)
            nodc_c = build_tt_reco_series(ts, evs_nodc, pre_pad_s=59.999, post_pad_s=0.0, horizon_min=900.0)
            truebf_c = build_tt_reco_series(ts, evs_truebf, pre_pad_s=59.999, post_pad_s=0.0, horizon_min=900.0)

            seg_pos = seg.index.to_numpy()
            mtab.loc[seg_pos, "tt_reco_bf_recon_pub"] = recon_pub
            mtab.loc[seg_pos, "tt_reco_bf_nodc_causal"] = nodc_c
            mtab.loc[seg_pos, "tt_reco_bf_truebf_causal"] = truebf_c

            # Unbiased nearest-event look-ahead (count total transitions including unmatched like sw17_184a)
            ev_starts = np.array(sorted([e[0] for e in evs_all]), dtype=float)
            for i in range(1, len(pub_tt)):
                if pub_tt[i] > 0 and pub_tt[i - 1] == 0:
                    n_nonedge_transitions_total += 1
                    if len(ev_starts):
                        diffs = (ts[i] - ev_starts) / 60.0
                        best_d = float(diffs[np.argmin(np.abs(diffs))])
                        tag_las.append(best_d)
                        if ind_name.startswith("sw19_"):
                            lookahead_2019.append(best_d)
                        else:
                            lookahead_pre.append(best_d)
                    else:
                        n_nonedge_transitions_unmatched += 1
        if tag_las:
            lookahead_by_tag[ind_name] = [round(x, 2) for x in tag_las]

    pub_vec = mtab["tt_reco_bf"].to_numpy(float)
    rec_vec = mtab["tt_reco_bf_recon_pub"].to_numpy(float)
    r2_mtab = float(1.0 - np.sum((pub_vec - rec_vec) ** 2) / np.sum((pub_vec - pub_vec.mean()) ** 2))
    corr_mtab = float(np.corrcoef(pub_vec, rec_vec)[0, 1])

    # Contamination shares (report all 3 exact definitions cleanly!)
    inds_7_strict_puredc = {"sw19_241a", "sw19_245a", "sw19_248ab", "sw19_250ab", "sw19_254a", "sw19_259a", "sw19_259b"}
    inds_8_no_truebf_excl_255ab = inds_7_strict_puredc | {"sw19_253abc"}
    inds_9_no_truebf_all = inds_8_no_truebf_excl_255ab | {"sw19_255ab"}
    mtab_nz_all = int((mtab["tt_reco_bf"] > 0).sum())
    mtab_nz_7 = int((mtab["ind"].isin(inds_7_strict_puredc) & (mtab["tt_reco_bf"] > 0)).sum())
    mtab_nz_8 = int((mtab["ind"].isin(inds_8_no_truebf_excl_255ab) & (mtab["tt_reco_bf"] > 0)).sum())
    mtab_nz_9 = int((mtab["ind"].isin(inds_9_no_truebf_all) & (mtab["tt_reco_bf"] > 0)).sum())

    # Step 2: Reconstruct dtab with quality filter and inherit 1-to-1 onto base
    dtab, base, dtab_rec_stats, base_rec_stats = _reconstruct_dtab_and_link_base(dtab, base, mtab, seg_evs_map)
    for tbl in (dtab, base):
        denom = tbl["mid_active"].to_numpy(float) + tbl["shallow_sparse"].to_numpy(float) + tbl["deep"].to_numpy(float)
        tbl["p_deepgi"] = np.where(denom > 0, tbl["deep"].to_numpy(float) / denom, np.nan)
        tbl["is_2019"] = tbl["ind"].str.startswith("sw19_")

    dtab_rec_stats["nz_dives_7_strict_puredc"] = int((dtab["ind"].isin(inds_7_strict_puredc) & (dtab["tt_reco_bf"] > 0)).sum())
    dtab_rec_stats["nz_dives_8_no_truebf_excl_255ab"] = int((dtab["ind"].isin(inds_8_no_truebf_excl_255ab) & (dtab["tt_reco_bf"] > 0)).sum())
    dtab_rec_stats["nz_dives_9_no_truebf_all"] = int((dtab["ind"].isin(inds_9_no_truebf_all) & (dtab["tt_reco_bf"] > 0)).sum())

    # Fit dtab models (ALL dives, >=20 m dives, excl. sw19_244a sensitivity, Astra counterexample)
    dtab_models = {}
    for target in ("p_deepgi", "Max_depth", "non_foraging"):
        dtab_models[target] = {
            "all29_published": _fit_dive_table_model(dtab, target, "tt_reco_bf", True),
            "all29_ge20m_published": _fit_dive_table_model(dtab[dtab["Max_depth"] >= 20.0], target, "tt_reco_bf", True),
            "all28_excl_244a_published": _fit_dive_table_model(dtab[dtab["ind"] != "sw19_244a"], target, "tt_reco_bf", True),
            "all28_excl_244a_ge20m_published": _fit_dive_table_model(dtab[(dtab["ind"] != "sw19_244a") & (dtab["Max_depth"] >= 20.0)], target, "tt_reco_bf", True),
            "y2019_published": _fit_dive_table_model(dtab[dtab["is_2019"]], target, "tt_reco_bf", True),
            "y2019_ge20m_published": _fit_dive_table_model(dtab[dtab["is_2019"] & (dtab["Max_depth"] >= 20.0)], target, "tt_reco_bf", True),
            "pre2019_published": _fit_dive_table_model(dtab[~dtab["is_2019"]], target, "tt_reco_bf", True),
            "pre2019_ge20m_published": _fit_dive_table_model(dtab[(~dtab["is_2019"]) & (dtab["Max_depth"] >= 20.0)], target, "tt_reco_bf", True),
            "mapped_recon_pub_keeps_dc": _fit_dive_table_model(dtab, target, "tt_reco_bf_recon_pub_divestart", True),
            "mapped_recon_pub_zero_lt20": _fit_dive_table_model(dtab, target, "tt_reco_bf_recon_pub_zero_lt20", True),
            "mapped_nodc_causal": _fit_dive_table_model(dtab, target, "tt_reco_bf_nodc_causal", True),
            "mapped_truebf_causal": _fit_dive_table_model(dtab, target, "tt_reco_bf_truebf_causal", True),
            "mapped_truebf_causal_zero_lt20": _fit_dive_table_model(dtab, target, "tt_reco_bf_truebf_causal_zero_lt20", True),
            "mapped_ge20m_truebf_causal": _fit_dive_table_model(dtab[dtab["Max_depth"] >= 20.0], target, "tt_reco_bf_truebf_causal", True),
            "pre2019_mapped_truebf_causal": _fit_dive_table_model(dtab[~dtab["is_2019"]], target, "tt_reco_bf_truebf_causal", True),
        }

    # Fit base models (baseline-only dive table from dtabs.rd, per plan.md:81; full parity with dtab)
    base_models = {}
    for target in ("p_deepgi", "Max_depth", "non_foraging"):
        base_models[target] = {
            "all29_published": _fit_dive_table_model(base, target, "tt_reco_bf", False),
            "all29_ge20m_published": _fit_dive_table_model(base[base["Max_depth"] >= 20.0], target, "tt_reco_bf", False),
            "all28_excl_244a_published": _fit_dive_table_model(base[base["ind"] != "sw19_244a"], target, "tt_reco_bf", False),
            "all28_excl_244a_ge20m_published": _fit_dive_table_model(base[(base["ind"] != "sw19_244a") & (base["Max_depth"] >= 20.0)], target, "tt_reco_bf", False),
            "y2019_ge20m_published": _fit_dive_table_model(base[base["is_2019"] & (base["Max_depth"] >= 20.0)], target, "tt_reco_bf", False),
            "pre2019_ge20m_published": _fit_dive_table_model(base[(~base["is_2019"]) & (base["Max_depth"] >= 20.0)], target, "tt_reco_bf", False),
            "mapped_nodc_causal": _fit_dive_table_model(base, target, "tt_reco_bf_nodc_causal", False),
            "mapped_truebf_causal": _fit_dive_table_model(base, target, "tt_reco_bf_truebf_causal", False),
            "pre2019_mapped_truebf_causal": _fit_dive_table_model(base[~base["is_2019"]], target, "tt_reco_bf_truebf_causal", False),
        }

    # Post-hoc <20 m zeroing diagnostics on BOTH dtab and base (incl. post-sonar SEL_cum_prev/ts_prev wipe)
    def _lt20_counts(tbl: pd.DataFrame, include_sonar_diag: bool = False) -> dict:
        lt20 = tbl[tbl["Max_depth"] < 20.0]
        d20_50 = tbl[(tbl["Max_depth"] >= 20.0) & (tbl["Max_depth"] < 50.0)]
        ge50 = tbl[tbl["Max_depth"] >= 50.0]
        sandwiched = []
        ps_lt20, ps_ge20 = [], []
        for ind_n, g in tbl.groupby("ind", sort=False):
            g = g.reset_index(drop=True)
            seen_sonar = False
            for i in range(len(g)):
                if 0 < i < len(g) - 1:
                    if g.loc[i, "Max_depth"] < 20.0 and g.loc[i - 1, "tt_reco_bf"] > 0 and g.loc[i + 1, "tt_reco_bf"] > 0:
                        sandwiched.append(ind_n)
                if include_sonar_diag:
                    sel_v = float(g.loc[i, "SEL_cum_prev"]) if np.isfinite(g.loc[i, "SEL_cum_prev"]) else float("nan")
                    ts_v = float(g.loc[i, "ts_prev"]) if np.isfinite(g.loc[i, "ts_prev"]) else float("nan")
                    up_v = float(g.loc[i, "tt_reco_UPAS"]) if np.isfinite(g.loc[i, "tt_reco_UPAS"]) else 0.0
                    if seen_sonar:
                        rec = (sel_v == 0.0, ts_v == 54000.0, up_v > 0.0)
                        (ps_lt20 if g.loc[i, "Max_depth"] < 20.0 else ps_ge20).append(rec)
                    if (np.isfinite(sel_v) and sel_v > 0.0) or (np.isfinite(ts_v) and ts_v < 54000.0):
                        seen_sonar = True
        out = {
            "lt20m_n": int(len(lt20)),
            "lt20m_bf_pos": int((lt20["tt_reco_bf"] > 0).sum()),
            "lt20m_sw19_244a_n": int((lt20["ind"] == "sw19_244a").sum()),
            "20_to_50m_n": int(len(d20_50)),
            "20_to_50m_bf_pos": int((d20_50["tt_reco_bf"] > 0).sum()),
            "ge50m_n": int(len(ge50)),
            "ge50m_bf_pos": int((ge50["tt_reco_bf"] > 0).sum()),
            "min_depth_with_bf_pos_m": round(float(tbl[tbl["tt_reco_bf"] > 0]["Max_depth"].min()), 2),
            "sandwiched_lt20m_count": int(len(sandwiched)),
            "sandwiched_lt20m_by_ind": dict(Counter(sandwiched)),
        }
        if include_sonar_diag:
            out.update({
                "post_sonar_lt20m_n": int(len(ps_lt20)),
                "post_sonar_lt20m_sel_zero": int(sum(1 for x in ps_lt20 if x[0])),
                "post_sonar_lt20m_tsprev_54000": int(sum(1 for x in ps_lt20 if x[1])),
                "post_sonar_lt20m_upas_pos": int(sum(1 for x in ps_lt20 if x[2])),
                "post_sonar_ge20m_n": int(len(ps_ge20)),
                "post_sonar_ge20m_sel_zero": int(sum(1 for x in ps_ge20 if x[0])),
                "post_sonar_ge20m_tsprev_54000": int(sum(1 for x in ps_ge20 if x[1])),
            })
        return out

    # Step 3: Corrected strictly causal wild true-blackfish onset & behavioral placebo (mtabs.rd Baseline)
    onset_records = []
    onset_records_strict_obs60 = []
    placebo_pub_plateau = 0
    placebo_causal_plateau = 0
    placebo_pub_gt0 = 0
    placebo_causal_gt0 = 0
    placebo_total_min = 0
    placebo_zero15h_min = 0
    placebo_zero15h_pub_pos = 0
    placebo_zero15h_causal_pos = 0

    for ind_name, idx in mtab.groupby("ind", sort=False).groups.items():
        g_all = mtab.loc[idx]
        segs = split_monotonic_segments(g_all)
        for seg, evs in zip(segs, seg_evs_map[ind_name]):
            ts = seg["sfromtot"].to_numpy(float)
            sess = seg["Session"].astype(str).to_numpy()
            nbz = (seg["nBUZZ"].to_numpy(float) > 0).astype(float)
            nfa = seg["NF Active"].to_numpy(float)
            pub_tt = seg["tt_reco_bf"].to_numpy(float)
            cau_tt = seg["tt_reco_bf_truebf_causal"].to_numpy(float)

            # All true-BF events (check gap against EVERY previous event end/start, NOT previous accepted onset!)
            evs_strict = sorted([(e[0], e[1]) for e in evs if e[2] in TRUE_BF_STRICT])
            for k, (t_ev, _) in enumerate(evs_strict):
                if k > 0 and (t_ev - evs_strict[k - 1][1]) < 3600.0:
                    continue
                pre_m = (ts >= t_ev - 1800.0) & (ts < t_ev - 60.0)
                post_m = (ts >= t_ev) & (ts <= t_ev + 1800.0)
                if pre_m.sum() < 15 or post_m.sum() < 15:
                    continue
                if not (np.all(sess[pre_m] == "Baseline") and np.all(sess[post_m] == "Baseline")):
                    continue

                # Pre-onset look-ahead placebo window [-15, -1] min strictly before t_ev (t + 60 <= t_ev)
                pl_m = (ts >= t_ev - 900.0) & (ts <= t_ev - 60.0)
                pl_ref = (ts >= t_ev - 2700.0) & (ts <= t_ev - 960.0)  # [-45, -16] min behavioral placebo reference
                placebo_total_min += int(pl_m.sum())
                placebo_pub_plateau += int((pub_tt[pl_m] == 900.0).sum())
                placebo_causal_plateau += int((cau_tt[pl_m] == 900.0).sum())
                placebo_pub_gt0 += int((pub_tt[pl_m] > 0.0).sum())
                placebo_causal_gt0 += int((cau_tt[pl_m] > 0.0).sum())

                # Require ACTUAL observed 15 h pre-history in mtab AND no prior true-BF in 15 h!
                has_obs_15h = (t_ev - ts[0]) >= 54000.0
                no_prev_15h = (k == 0) or ((t_ev - evs_strict[k - 1][1]) >= 54000.0)
                if has_obs_15h and no_prev_15h:
                    placebo_zero15h_min += int(pl_m.sum())
                    placebo_zero15h_pub_pos += int((pub_tt[pl_m] > 0).sum())
                    placebo_zero15h_causal_pos += int((cau_tt[pl_m] > 0).sum())

                rec = {
                    "ind": ind_name,
                    "d_buzz": float(nbz[post_m].mean() - nbz[pre_m].mean()),
                    "d_nfa": float(nfa[post_m].mean() - nfa[pre_m].mean()),
                    "pl_d_buzz": float(nbz[pl_m].mean() - nbz[pl_ref].mean()) if (pl_m.sum() >= 5 and pl_ref.sum() >= 10 and np.all(sess[pl_ref] == "Baseline")) else np.nan,
                    "pl_d_nfa": float(nfa[pl_m].mean() - nfa[pl_ref].mean()) if (pl_m.sum() >= 5 and pl_ref.sum() >= 10 and np.all(sess[pl_ref] == "Baseline")) else np.nan,
                }
                onset_records.append(rec)
                if (t_ev - ts[0]) >= 3600.0:
                    onset_records_strict_obs60.append(rec)

    def _summarize_onsets(recs: list[dict]) -> dict:
        if not recs:
            return {"n_clean_onsets": 0, "n_whales": 0, "verdict": "INCONCLUSIVE"}
        odf = pd.DataFrame(recs)
        wh = odf.groupby("ind")[["d_buzz", "d_nfa", "pl_d_buzz", "pl_d_nfa"]].mean()
        g = int(len(wh))

        def _ci95(arr: np.ndarray) -> list[float] | None:
            v = arr[np.isfinite(arr)]
            if len(v) < 2:
                return None
            m = float(v.mean())
            se = float(v.std(ddof=1) / math.sqrt(len(v)))
            tcrit = float(stats.t.ppf(0.975, df=len(v) - 1))
            return [round(m - tcrit * se, 4), round(m + tcrit * se, 4)]

        ci_bz = _ci95(wh["d_buzz"].to_numpy(float))
        ci_nf = _ci95(wh["d_nfa"].to_numpy(float))
        # plan.md:97: INCONCLUSIVE if <6 whales OR CI spans null and meaningful +-0.10 shift
        spans_null_and_010 = lambda ci: (ci is None) or (ci[0] <= 0.0 <= ci[1] and (ci[1] >= 0.10 or ci[0] <= -0.10))
        verd = "INCONCLUSIVE" if (g < 6 or (spans_null_and_010(ci_bz) and spans_null_and_010(ci_nf))) else "SCORED"

        pl_bz = wh["pl_d_buzz"].dropna().to_numpy(float)
        pl_nf = wh["pl_d_nfa"].dropna().to_numpy(float)
        return {
            "n_clean_onsets": int(len(odf)),
            "n_whales": g,
            "whales": sorted(wh.index.tolist()),
            "mean_whale_d_buzz": round(float(wh["d_buzz"].mean()), 4),
            "ci95_whale_d_buzz": ci_bz,
            "p_sign_flip_buzz": round(exact_sign_flip_p(wh["d_buzz"].to_numpy(float)), 6),
            "mean_whale_d_nfa": round(float(wh["d_nfa"].mean()), 4),
            "ci95_whale_d_nfa": ci_nf,
            "p_sign_flip_nfa": round(exact_sign_flip_p(wh["d_nfa"].to_numpy(float)), 6),
            "behavioral_placebo_m15_m1_vs_m45_m16": {
                "n_whales": int(len(pl_bz)),
                "mean_whale_d_buzz": round(float(pl_bz.mean()), 4) if len(pl_bz) else None,
                "p_sign_flip_buzz": round(exact_sign_flip_p(pl_bz), 6) if len(pl_bz) else None,
                "mean_whale_d_nfa": round(float(pl_nf.mean()), 4) if len(pl_nf) else None,
                "p_sign_flip_nfa": round(exact_sign_flip_p(pl_nf), 6) if len(pl_nf) else None,
            },
            "verdict": verd,
        }

    onset_primary = _summarize_onsets(onset_records)
    onset_primary.update(
        {
            "strict_observed_60m_prehistory_n_onsets": len(onset_records_strict_obs60),
            "strict_observed_60m_prehistory_n_whales": len({r["ind"] for r in onset_records_strict_obs60}),
            "placebo_pre15m_total_min": placebo_total_min,
            "placebo_pub_plateau900_min": placebo_pub_plateau,
            "placebo_pub_plateau900_pct": round(100.0 * placebo_pub_plateau / max(placebo_total_min, 1), 2),
            "placebo_causal_plateau900_min": placebo_causal_plateau,
            "placebo_pub_gt0_min": placebo_pub_gt0,
            "placebo_causal_gt0_min": placebo_causal_gt0,
            "placebo_verified_obs15h_min": placebo_zero15h_min,
            "placebo_verified_obs15h_pub_pos": placebo_zero15h_pub_pos,
            "placebo_verified_obs15h_causal_pos": placebo_zero15h_causal_pos,
        }
    )

    # Algorithmic C2b verdict computation from fitted metrics & plan criteria (zero hardcoded verdict literals)
    dtab_lt20_diag = _lt20_counts(dtab, include_sonar_diag=True)
    base_lt20_diag = _lt20_counts(base, include_sonar_diag=False)
    pub_deep = dtab_models["p_deepgi"]["all29_published"]
    pub_mxd = dtab_models["Max_depth"]["all29_published"]
    pre_tbf = dtab_models["p_deepgi"]["pre2019_mapped_truebf_causal"]
    all_tbf = dtab_models["p_deepgi"]["mapped_truebf_causal"]
    ge20_deep = dtab_models["p_deepgi"]["all29_ge20m_published"]
    rec_pub_deep = dtab_models["p_deepgi"]["mapped_recon_pub_keeps_dc"]

    recon_ok = bool(r2_mtab >= 0.99 and dtab_rec_stats["r2_vs_published_divestart_zero_lt20"] >= 0.99)
    confounded_lt20 = bool(
        dtab_lt20_diag["lt20m_bf_pos"] == 0
        and (ge20_deep["glm_p_cluster"] is None or ge20_deep["glm_p_cluster"] >= 0.05)
        and (rec_pub_deep["glm_p_cluster"] is None or rec_pub_deep["glm_p_cluster"] >= 0.05)
    )
    plan_checks = {
        "mtab_r2_ge_099": bool(r2_mtab >= 0.99),
        "dtab_r2_ge_099": bool(dtab_rec_stats["r2_vs_published_divestart_zero_lt20"] >= 0.99),
        "pub_p_deepgi_ols_p_lt_005": bool(pub_deep["ols_p_cluster"] < 0.05),
        "pub_max_depth_ols_p_lt_005": bool(pub_mxd["ols_p_cluster"] < 0.05),
        "confounded_by_lt20m_zeroing": confounded_lt20,
        "recon_pub_with_dc_already_collapses_glm": bool(
            (rec_pub_deep["glm_p_cluster"] or 1.0) >= 0.05
        ),
    }

    def _compute_c2b_verdict(use_glm: bool) -> str:
        if not recon_ok or confounded_lt20:
            return "INCONCLUSIVE"
        pk = "glm_p_cluster" if use_glm else "ols_p_cluster"
        bk = "glm_beta_per_900m" if use_glm else "ols_beta_per_900m"
        if pre_tbf[bk] is not None and pre_tbf[bk] > 0 and pre_tbf[pk] < 0.05:
            return "DISCONFIRMED"
        pub_ok = (pub_deep[bk] is not None and pub_deep[bk] > 0 and pub_deep[pk] < 0.05) and (
            pub_mxd["ols_beta_per_900m"] > 0 and pub_mxd["ols_p_cluster"] < 0.05
        )
        tbf_gone = (all_tbf[bk] is None or all_tbf[bk] <= 0 or all_tbf[pk] >= 0.05) and (
            pre_tbf[bk] is None or pre_tbf[bk] <= 0 or pre_tbf[pk] >= 0.05
        )
        return "CONFIRMED" if (pub_ok and tbf_gone) else "INCONCLUSIVE"

    verdict_c2b_ols = _compute_c2b_verdict(False)
    verdict_c2b_glm = _compute_c2b_verdict(True)

    return {
        "verdict_dive_paradox": verdict_c2b_ols,
        "verdict_dive_paradox_glm_reading": verdict_c2b_glm,
        "plan_criteria_check": plan_checks,
        "mtab_reconstruction": {
            "r2_vs_published": round(r2_mtab, 6),
            "corr_vs_published": round(corr_mtab, 6),
            "merged_2019_alignments": merged_alignment_info,
            "nz_rows_published": mtab_nz_all,
            "nz_rows_7_strict_puredc": mtab_nz_7,
            "share_7_strict_puredc_pct": round(100.0 * mtab_nz_7 / max(mtab_nz_all, 1), 2),
            "nz_rows_8_no_truebf_excl_255ab": mtab_nz_8,
            "share_8_no_truebf_excl_255ab_pct": round(100.0 * mtab_nz_8 / max(mtab_nz_all, 1), 2),
            "nz_rows_9_no_truebf_all": mtab_nz_9,
            "share_9_no_truebf_all_pct": round(100.0 * mtab_nz_9 / max(mtab_nz_all, 1), 2),
            "nz_rows_nodc_causal": int((mtab["tt_reco_bf_nodc_causal"] > 0).sum()),
            "nz_rows_truebf_causal": int((mtab["tt_reco_bf_truebf_causal"] > 0).sum()),
            "nonedge_transitions_total": n_nonedge_transitions_total,
            "nonedge_transitions_matched": len(lookahead_pre) + len(lookahead_2019),
            "nonedge_transitions_unmatched": n_nonedge_transitions_unmatched,
            "lookahead_pre2019_n": len(lookahead_pre),
            "lookahead_pre2019_median_min": round(float(np.median(lookahead_pre)), 2) if lookahead_pre else None,
            "lookahead_pre2019_range_min": [round(min(lookahead_pre), 2), round(max(lookahead_pre), 2)] if lookahead_pre else None,
            "lookahead_2019_n": len(lookahead_2019),
            "lookahead_2019_median_min": round(float(np.median(lookahead_2019)), 2) if lookahead_2019 else None,
            "lookahead_2019_range_min": [round(min(lookahead_2019), 2), round(max(lookahead_2019), 2)] if lookahead_2019 else None,
            "lookahead_by_tag_min": lookahead_by_tag,
        },
        "dtab_reconstruction": dtab_rec_stats,
        "base_reconstruction": base_rec_stats,
        "dtab_lt20m_zeroing_diag": dtab_lt20_diag,
        "base_lt20m_zeroing_diag": base_lt20_diag,
        "dive_models_dtab": dtab_models,
        "dive_models_base": base_models,
        "wild_truebf_onset_and_placebo": onset_primary,
    }


# =============================================================================
# TEST C3: STRICTLY UNSEEN S148M (2005-2017) GMOO_tsince AUDIT
# =============================================================================

def run_test_c3(audit: pd.DataFrame, s148_path: Path) -> dict:
    s148 = rdata.read_rda(s148_path)["mtab"].copy()
    s148["Tag_ID"] = s148["Tag_ID"].astype(str)

    aud_tags = set(audit["ind"].unique())
    s148_tags = sorted(s148["Tag_ID"].unique())
    overlap = sorted(set(s148_tags) & aud_tags)
    n_dc_s148 = int(((audit["ind"].isin(overlap)) & (audit["label_orig"] == "dc")).sum())

    all_deltas = []
    all_plats = []
    null_prev_deltas = []
    strict_bf_deltas = []
    per_tag_deltas = defaultdict(list)
    per_tag_plats = defaultdict(list)
    buzz_sync = {}
    n_raw_resets = 0
    n_null_prev_raw = 0

    for tg in overlap:
        g = s148[s148["Tag_ID"] == tg].sort_values("sfromtot").reset_index(drop=True)
        ts = g["sfromtot"].to_numpy(float)
        gmoo = g["GMOO_tsince"].to_numpy(float)
        nbz = g["nBUZZ"].to_numpy(float) > 0

        aud_tg = audit[(audit["ind"] == tg) & np.isfinite(audit["sfromtot"])]
        bz_t = aud_tg[aud_tg["label"] == "BUZZ"]["sfromtot"].to_numpy(float)
        if len(bz_t) >= 5:
            m0 = np.zeros(len(ts), dtype=bool)
            for b in bz_t:
                m0 |= (ts <= b) & (ts + 60.0 > b)
            buzz_sync[tg] = round(100.0 * float(np.mean(m0 == nbz)), 2)

        dw_rows = aud_tg[aud_tg["label"] == "DW"]
        dw_t = np.sort(dw_rows["sfromtot"].to_numpy(float))
        bf_t = np.sort(dw_rows[dw_rows["label_orig"].isin(TRUE_BF_RAW)]["sfromtot"].to_numpy(float))

        for i in range(1, len(gmoo)):
            if np.isfinite(gmoo[i]) and gmoo[i] == 0.0 and (not np.isfinite(gmoo[i - 1]) or gmoo[i - 1] > 0.0):
                n_raw_resets += 1
                if not np.isfinite(gmoo[i - 1]):
                    n_null_prev_raw += 1
                if len(dw_t) == 0:
                    continue
                diffs = (ts[i] - dw_t) / 60.0
                idx = int(np.argmin(np.abs(diffs)))
                if abs(diffs[idx]) <= 30.0:
                    d_min = float(diffs[idx])
                    run_len = int(
                        next((k for k in range(len(gmoo) - i) if not (np.isfinite(gmoo[i + k]) and gmoo[i + k] == 0.0)), len(gmoo) - i)
                    )
                    all_deltas.append(d_min)
                    all_plats.append(float(run_len))
                    per_tag_deltas[tg].append(d_min)
                    per_tag_plats[tg].append(float(run_len))
                    if not np.isfinite(gmoo[i - 1]):
                        null_prev_deltas.append(d_min)
                if len(bf_t) > 0:
                    diffs_bf = (ts[i] - bf_t) / 60.0
                    idx_bf = int(np.argmin(np.abs(diffs_bf)))
                    if abs(diffs_bf[idx_bf]) <= 30.0:
                        strict_bf_deltas.append(float(diffs_bf[idx_bf]))

    med_d = float(np.median(all_deltas)) if all_deltas else float("nan")
    if len(all_deltas) < 3:
        classification = "uncertain"
    elif med_d <= -2.0:
        classification = "leaked_pre2019"
    elif abs(med_d) <= 1.0:
        classification = "causal_in_S148M"
    else:
        classification = "uncertain"

    per_tag_summary = {
        tg: {
            "n_onsets": len(ds),
            "median_delta_min": round(float(np.median(ds)), 2),
            "range_delta_min": [round(min(ds), 2), round(max(ds), 2)],
            "median_plateau_min": round(float(np.median(per_tag_plats[tg])), 1),
        }
        for tg, ds in sorted(per_tag_deltas.items())
    }

    return {
        "classification": classification,
        "n_s148m_tags": len(s148_tags),
        "n_overlap_audit_tags": len(overlap),
        "n_dc_in_s148m_overlap": n_dc_s148,
        "n_raw_gmoo_resets": n_raw_resets,
        "n_nonedge_gmoo_onsets": len(all_deltas),
        "n_in_m8p5_to_m7p5_min": int(sum(1 for d in all_deltas if -8.5 <= d <= -7.5)),
        "unique_tags_with_onsets": sorted(per_tag_deltas.keys()),
        "median_delta_onset_min": round(med_d, 2) if np.isfinite(med_d) else None,
        "range_delta_onset_min": [round(min(all_deltas), 2), round(max(all_deltas), 2)] if all_deltas else None,
        "median_zero_plateau_min": round(float(np.median(all_plats)), 1) if all_plats else None,
        "null_prev_subset": {
            "n_raw": n_null_prev_raw,
            "n": len(null_prev_deltas),
            "n_in_m8p5_to_m7p5_min": int(sum(1 for d in null_prev_deltas if -8.5 <= d <= -7.5)),
            "median_delta_onset_min": round(float(np.median(null_prev_deltas)), 2) if null_prev_deltas else None,
            "range_delta_onset_min": [round(min(null_prev_deltas), 2), round(max(null_prev_deltas), 2)] if null_prev_deltas else None,
        },
        "true_bf_only_subset": {
            "n": len(strict_bf_deltas),
            "median_delta_onset_min": round(float(np.median(strict_bf_deltas)), 2) if strict_bf_deltas else None,
            "range_delta_onset_min": [round(min(strict_bf_deltas), 2), round(max(strict_bf_deltas), 2)] if strict_bf_deltas else None,
        },
        "buzz_clock_sync_pct_median": round(float(np.median(list(buzz_sync.values()))), 2) if buzz_sync else None,
        "per_tag_summary": per_tag_summary,
    }


REPLAY_CHECKSUMS_PATH = Path(__file__).resolve().parent / "replay-checksums.tsv"

# =============================================================================
# TEST C4: REPO-WIDE BINARY-PATCHED S160W REPLAY + T-2611 FUTURE-PEEK AUDIT
# =============================================================================

def deterministic_gzip_stored(data: bytes) -> bytes:
    """Write a byte-deterministic RFC 1952 / RFC 1951 stored-block gzip stream (mtime=0, OS=255).

    Uses uncompressed (type-0) deflate blocks so output bytes and SHA-256 digests are invariant
    across zlib implementations, Python versions, operating systems, and wall-clock time.
    """
    out = bytearray(b"\x1f\x8b\x08\x00\x00\x00\x00\x00\x00\xff")
    n = len(data)
    if n == 0:
        out.extend(b"\x01\x00\x00\xff\xff")
    else:
        for off in range(0, n, 65535):
            chunk = data[off : off + 65535]
            clen = len(chunk)
            out.append(1 if off + clen == n else 0)
            out.extend(struct.pack("<HH", clen, clen ^ 0xFFFF))
            out.extend(chunk)
    out.extend(struct.pack("<II", zlib.crc32(data) & 0xFFFFFFFF, n & 0xFFFFFFFF))
    return bytes(out)


def load_replay_checksums(path: Path = REPLAY_CHECKSUMS_PATH) -> dict[str, dict]:
    """Read separately documented per-variant SHA-256 checksums for S160W C4 replays."""
    if not path.exists():
        raise FileNotFoundError(f"Missing replay checksum manifest: {path}")
    pins: dict[str, dict] = {}
    with path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t")
        for row in reader:
            v = row["variant"].strip()
            sha = row["sha256"].strip().lower()
            raw_sha = row["raw_rdx3_sha256"].strip().lower()
            nbytes = int(row["bytes"])
            assert re.fullmatch(r"[0-9a-f]{64}", sha), f"Invalid sha256 for {v}: {sha}"
            assert re.fullmatch(r"[0-9a-f]{64}", raw_sha), f"Invalid raw_rdx3_sha256 for {v}: {raw_sha}"
            pins[v] = {
                "filename": row["filename"].strip(),
                "sha256": sha,
                "raw_rdx3_sha256": raw_sha,
                "bytes": nbytes,
                "description": row["description"].strip(),
            }
    expected_variants = {"R0_published", "R1_nodc_causal", "R2_truebf_causal", "R3_zero"}
    assert set(pins.keys()) == expected_variants, f"Unexpected replay variants: {sorted(pins.keys())}"
    assert pins["R0_published"]["sha256"] == PINNED_SHA256["Supplementary_data.Rdata"]
    assert len({p["sha256"] for p in pins.values()}) == len(expected_variants), "Duplicate replay SHA-256s"
    return pins


def patch_s160w_dw2h(orig_rdata_path: Path, new_dw2h: np.ndarray, out_path: Path) -> tuple[str, str]:
    """Create a deterministic stored-gzip RDX3 S160W file replacing ONLY the 17,710-int32 DW_2h vector."""
    raw = gzip.decompress(orig_rdata_path.read_bytes())
    orig_dw = np.asarray(rdata.read_rda(orig_rdata_path)["mtab"]["DW_2h"], dtype=">i4").tobytes()
    if raw.count(orig_dw) != 1:
        raise AssertionError("Expected unique byte occurrence of DW_2h vector in S160W")
    off = raw.find(orig_dw)
    new_bytes = np.asarray(new_dw2h, dtype=">i4").tobytes()
    if len(new_bytes) != len(orig_dw):
        raise AssertionError("Patched DW_2h byte length mismatch")
    patched_raw = raw[:off] + new_bytes + raw[off + len(orig_dw) :]
    gz_bytes = deterministic_gzip_stored(patched_raw)
    out_path.write_bytes(gz_bytes)
    disk_bytes = out_path.read_bytes()
    if gzip.decompress(disk_bytes) != patched_raw:
        raise AssertionError(f"Stored-gzip roundtrip verification failed for {out_path}")
    return sha256_file(out_path), hashlib.sha256(patched_raw).hexdigest()


def stage_replay_scripts(repo_root: Path, orig_sha: str, variant_sha: str, stage_dir: Path) -> dict[str, Path]:
    """Stage temporary copies of the 7 replayed scripts (+ buzz_rdx.py) pinned explicitly to `variant_sha`.

    Preserves the original repo scripts on disk untouched and avoids any hashlib override: each
    staged script executes its real SHA-256 check against `variant_sha` (distinct from `orig_sha`).
    """
    if variant_sha == orig_sha:
        raise AssertionError("Refusing to stage replay scripts with unchanged original SHA-256")
    stage_dir.mkdir(parents=True, exist_ok=True)
    exp_dir = repo_root / "experiments"

    def _copy_with_pin(name: str, old_hex: str, new_hex: str) -> Path:
        src = (exp_dir / name).read_text(encoding="utf-8")
        if src.count(old_hex) != 1:
            raise AssertionError(f"Expected unique occurrence of {old_hex} in experiments/{name}")
        dst = stage_dir / name
        dst.write_text(src.replace(old_hex, new_hex, 1), encoding="utf-8")
        return dst

    staged: dict[str, Path] = {}
    for name in ("delayed_buzz.py", "buzz_recency.py", "buzz_layer.py", "stroke_dip.py"):
        staged[f"experiments/{name}"] = _copy_with_pin(name, orig_sha, variant_sha)

    # Scripts sharing buzz_rdx.py: pin buzz_rdx.py to variant_sha, copy buzz_time_direction.py and
    # buzz_package_repeat.py verbatim, and update only PINS["buzz_rdx.py"] in buzz_issue_gates.py
    orig_rdx_sha = sha256_file(exp_dir / "buzz_rdx.py")
    staged_rdx = _copy_with_pin("buzz_rdx.py", orig_sha, variant_sha)
    staged_rdx_sha = sha256_file(staged_rdx)
    if staged_rdx_sha == orig_rdx_sha:
        raise AssertionError("Staged buzz_rdx.py SHA-256 did not change")

    for name in ("buzz_time_direction.py", "buzz_package_repeat.py"):
        dst = stage_dir / name
        dst.write_bytes((exp_dir / name).read_bytes())
        staged[f"experiments/{name}"] = dst

    staged["experiments/buzz_issue_gates.py"] = _copy_with_pin("buzz_issue_gates.py", orig_rdx_sha, staged_rdx_sha)
    return staged


def run_repo_script(repo_root: Path, script_path: Path, script_args: list[str]) -> tuple[int, str, str]:
    """Run a script directly in a clean subprocess without any hashlib or checksum override."""
    cmd = [sys.executable, "-B", str(script_path), *script_args]
    env = os.environ.copy()
    env.pop("PYTHONOPTIMIZE", None)
    env["OPENBLAS_NUM_THREADS"] = "1"
    proc = subprocess.run(cmd, cwd=str(repo_root), capture_output=True, text=True, env=env, timeout=180)
    return proc.returncode, proc.stdout, proc.stderr


def parse_script_metrics(name: str, out: str) -> dict:
    """Extract canonical scalar summary metrics from each replayed script's stdout (zero source rows)."""
    m: dict = {}
    lines = out.splitlines()
    if name == "delayed_buzz":
        for l in lines:
            if l.startswith("primary n "):
                parts = l.split()
                m["n"] = int(parts[2])
                m["brier_C"] = float(parts[7])
                m["brier_F"] = float(parts[8])
                m["gain"] = float(parts[-1])
            elif l.startswith("runs movable "):
                m["rotation_tail"] = float(l.split()[-1])
            elif l.startswith("four depths >=100 m "):
                parts = l.split()
                m["deep100_n"] = int(parts[5])
                m["deep100_gain"] = float(parts[-1])
    elif name == "buzz_recency":
        in_prim = False
        excl = []
        for l in lines:
            if l.strip() == "primary":
                in_prim = True
                continue
            if not in_prim:
                continue
            if l.startswith("B only") or l.startswith("deep") or l.startswith("short "):
                in_prim = False
                continue
            if l.startswith("log ") and "log_base" not in m:
                nums = [float(x) for x in re.findall(r"[-+]?\d*\.\d+(?:[eE][-+]?\d+)?", l)]
                m["log_base"], m["log_fixed"] = nums[0], nums[1]
                m["log_gain"] = round(nums[0] - nums[1], 8)
            elif l.startswith("Brier ") and "brier_base" not in m:
                nums = [float(x) for x in re.findall(r"[-+]?\d*\.\d+(?:[eE][-+]?\d+)?", l)]
                m["brier_base"], m["brier_fixed"] = nums[0], nums[1]
            elif l.startswith("Excluded sign "):
                excl.append(int(l.split()[-1]))
        m["primary_excluded_signs"] = excl
    elif name == "buzz_layer":
        for l in lines:
            if l.startswith("all "):
                parts = l.split()
                m["n"] = int(parts[1])
                m["mse_H"] = float(parts[7])
                m["mse_C"] = float(parts[8])
                m["mse_F"] = float(parts[9])
                m["saving"] = float(parts[12])
            elif l.startswith("rotation blocks,"):
                m["rotation_tail"] = float(l.split()[10])
    elif name == "stroke_dip":
        for l in lines:
            if l.startswith("test 0 n/dips/starts "):
                parts = l.split()
                m["n"] = int(parts[3])
                m["dips"] = int(parts[4])
                m["brier_C"] = float(parts[10])
                m["brier_F"] = float(parts[11])
                m["gain"] = float(parts[13])
            elif l.startswith("rotation "):
                m["rotation_tail"] = float(l.split()[-1])
    elif name == "buzz_time_direction":
        for l in lines:
            if l.startswith("Overall "):
                m["n"] = int(l.split()[1])
                for key in ("pred_own", "pred_joint", "pred_past", "pred_future", "pred_rotated"):
                    mm = re.search(rf"'{key}':\s*([-+]?\d*\.\d+)", l)
                    if mm:
                        m[key] = float(mm.group(1))
                mg = re.search(r"relative gain\s+([-+]?\d*\.\d+(?:[eE][-+]?\d+)?)", l)
                if mg:
                    m["relative_gain"] = float(mg.group(1))
                ms = re.search(r"sign flip\s+([-+]?\d*\.\d+)", l)
                if ms:
                    m["sign_flip_p"] = float(ms.group(1))
            elif l.startswith("Verdict:"):
                m["verdict"] = l.split(":", 1)[1].strip()
    elif name == "buzz_time_direction_strict":
        for l in lines:
            if "eligible rows on" in l:
                mm = re.search(r"(\d+)\s+eligible rows on\s+(\d+)\s+pairs", l)
                if mm:
                    m["eligible_rows"] = int(mm.group(1))
                    m["eligible_pairs"] = int(mm.group(2))
    elif name == "buzz_issue_gates":
        in_pooled_enlarged = False
        for l in lines:
            if l.strip() == "POOLED enlarged":
                in_pooled_enlarged = True
                continue
            if in_pooled_enlarged and l.startswith("all_ ") and "n" not in m:
                mm_n = re.match(r"all_\s+(\d+)\s+", l)
                if mm_n:
                    m["n"] = int(mm_n.group(1))
                for key in ("own", "joint", "past", "rotated", "gain"):
                    mm = re.search(rf"{key}=([-+]?\d*\.\d+(?:[eE][-+]?\d+)?)", l)
                    if mm:
                        m[key] = float(mm.group(1))
                in_pooled_enlarged = False
            elif l.startswith("candidate "):
                parts = l.split()
                m["candidate"] = parts[1] == "True"
                m["wins"] = int(parts[-1])
    elif name == "buzz_package_repeat":
        eq_lines = [l for l in lines if l.startswith("Equal pairs H/C/F ")]
        for lab, l in zip(("post", "matched_post", "matched_pre"), eq_lines):
            nums = [float(x) for x in re.findall(r"[-+]?\d*\.\d+", l)]
            if len(nums) >= 4:
                m[f"{lab}_H"], m[f"{lab}_C"], m[f"{lab}_F"], m[f"{lab}_C_minus_F"] = nums[:4]
    return m


def _verify_r0_baseline(name: str, metrics: dict) -> None:
    expected = PINNED_R0_BASELINES.get(name, {})
    for k, exp_v in expected.items():
        if k not in metrics:
            raise AssertionError(f"Missing R0 baseline key {name}.{k}")
        got_v = metrics[k]
        if isinstance(exp_v, float):
            if abs(float(got_v) - exp_v) > 1e-6:
                raise AssertionError(f"R0 mismatch on {name}.{k}: got={got_v}, expected={exp_v}")
        elif got_v != exp_v:
            raise AssertionError(f"R0 mismatch on {name}.{k}: got={got_v!r}, expected={exp_v!r}")


def _diagnostic_score_strict_btd(repo_root: Path, orig_rdata: Path, new_dw2h: np.ndarray | None) -> dict:
    """In-memory diagnostic scoring of T01/#1038 --strict-coverage rows using unmodified buzz_time_direction functions."""
    exp_dir = str(repo_root / "experiments")
    if exp_dir not in sys.path:
        sys.path.insert(0, exp_dir)
    spec = importlib.util.spec_from_file_location("btd_diag", repo_root / "experiments" / "buzz_time_direction.py")
    btd = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(btd)
    tbl = btd.read_table(orig_rdata)
    if new_dw2h is not None:
        tbl["DW_2h"] = np.asarray(new_dw2h, dtype=float)
    events, _ = btd.select(tbl, strict=True)
    n_pairs = len({e["pair"] for e in events})
    if n_pairs < 2:
        return {"n": len(events), "n_pairs": n_pairs, "scorable": False}
    slopes = btd.score(events)
    rmse_joint = math.sqrt(btd.weights_mse(events, "pred_joint"))
    rmse_past = math.sqrt(btd.weights_mse(events, "pred_past"))
    rmse_own = math.sqrt(btd.weights_mse(events, "pred_own"))
    rmse_last = math.sqrt(btd.weights_mse(events, "last"))
    rmse_future = math.sqrt(btd.weights_mse(events, "pred_future"))
    rmse_rot = math.sqrt(btd.weights_mse(events, "pred_rotated"))
    gain = 1.0 - rmse_past / rmse_joint
    support = []
    gains = []
    for pair in btd.PAIRS:
        rows = [e for e in events if e["pair"] == pair]
        if not rows:
            support.append(False)
            continue
        p = sum(e["past"] for e in rows)
        f = sum(e["future"] for e in rows)
        support.append(len(rows) >= 30 and min(p, len(rows) - p, f, len(rows) - f) >= 5)
        gains.append(btd.weights_mse(rows, "pred_joint") - btd.weights_mse(rows, "pred_past"))
    largest = max(btd.PAIRS, key=lambda p: sum(e["pair"] == p for e in events))
    without = [e for e in events if e["pair"] != largest]
    drop_past = math.sqrt(btd.weights_mse(without, "pred_past"))
    drop_joint = math.sqrt(btd.weights_mse(without, "pred_joint"))
    # Full pass_rule matching experiments/buzz_time_direction.py:169-173
    pass_rule = (
        gain >= 0.05
        and rmse_past < min(rmse_own, rmse_last, rmse_future, rmse_rot)
        and sum(g > 0 for g in gains) > len(btd.PAIRS) / 2
        and sum(v > 0 for (p0, m), v in slopes.items() if m == "past") > len(btd.PAIRS) / 2
        and drop_past < drop_joint
    )
    verdict = "INCONCLUSIVE" if not all(support) else ("CANDIDATE" if pass_rule else "FAILED")
    return {
        "n": len(events),
        "n_pairs": n_pairs,
        "scorable": True,
        "rmse_own": round(rmse_own, 6),
        "rmse_joint": round(rmse_joint, 6),
        "rmse_past": round(rmse_past, 6),
        "rmse_future": round(rmse_future, 6),
        "rmse_rotated": round(rmse_rot, 6),
        "relative_gain": round(gain, 6),
        "verdict": verdict,
    }


def summarize_leaks(
    row_ids: list[int],
    prev_one_set: set[int],
    leaked_map: dict[int, tuple],
    t2611_tested: bool,
    t2611_sample_ids: list[int] | None = None,
) -> dict:
    n_tot = len(row_ids)
    n_prev1 = sum(1 for r in row_ids if r in prev_one_set)
    leaked = [leaked_map[r] for r in row_ids if r in leaked_map]
    out = {
        "t2611_tested": t2611_tested,
        "n_scored_rows": n_tot,
        "n_dw2h_prev_eq_1": n_prev1,
        "n_future_leaked_rows": len(leaked),
        "pct_of_dw2h_prev1_leaked": round(100.0 * len(leaked) / n_prev1, 2) if n_prev1 else 0.0,
        "raw_label_counts": dict(Counter(x[2] for x in leaked)),
        "max_future_lead_s": max((x[1] for x in leaked), default=None),
    }
    if t2611_sample_ids is not None:
        s_leaked = [leaked_map[r] for r in t2611_sample_ids if r in leaked_map]
        out["t2611_200row_sample_n"] = len(t2611_sample_ids)
        out["t2611_200row_sample_leaked"] = len(s_leaked)
    return out


def audit_t2611_future_peeks(audit: pd.DataFrame, s160_raw: dict, repo_root: Path, orig_rdata: Path) -> dict:
    """Count exact future-leaked recipient rows across all 7 predictive scripts (exact 450 s bound).

    At prediction time t = datetime[j], bin j-1 starts at t - 60 s.
    Under the published S160W window dt >= ev_start - 510 s, bin j-1 fires for a future event iff:
      t < ev_start <= (t - 60) + 510 = t + 450 s  (and zero prior DW events in [t - 7650 s, t]).
    Also computes exact overlap with T-2611's deterministic 200-row SHA-256 sample on the 3 tested scripts.
    """
    s160 = s160_raw["mtab"].copy()
    s160["ind"] = s160["ind"].astype(str)
    s160["dt"] = pd.to_numeric(s160["datetime"]).astype(float)
    s160["pos_id"] = np.arange(1, len(s160) + 1)
    s160["r_rowname"] = np.asarray(s160.index, dtype=int)

    aud19 = audit[audit["ind"].str.startswith("sw19_") & (audit["label"] == "DW") & np.isfinite(audit["GMTtime"])]

    leaked_by_pos = {}
    dw2h_prev1_pos = set()
    leaked_by_rname = {}
    dw2h_prev1_rname = set()

    # Also build tag-local 0-based index -> pos_id map for T-2611 adapter 11 (delayed_buzz)
    local_idx_to_pos = {}
    for tg, g in s160.groupby("ind"):
        g = g.sort_values("dt").reset_index(drop=True)
        dts = g["dt"].to_numpy(float)
        pids = g["pos_id"].to_numpy(int)
        rnms = g["r_rowname"].to_numpy(int)
        pub = g["DW_2h"].to_numpy(float) == 1
        short_tg = tg.removeprefix("sw19_")
        for loc_i, pid in enumerate(pids):
            local_idx_to_pos[(short_tg, loc_i)] = int(pid)
            local_idx_to_pos[(tg, loc_i)] = int(pid)

        sub = aud19[aud19["ind"] == tg]
        evs = [(float(r.GMTtime), float(r.GMTtime + r.duration), r.label_orig) for r in sub.itertuples(index=False)]
        for j in range(1, len(g)):
            if not pub[j - 1]:
                continue
            dw2h_prev1_pos.add(int(pids[j]))
            dw2h_prev1_rname.add(int(rnms[j]))
            t_pred = dts[j]
            has_past = any((st <= t_pred) and (t_pred - 60.0 <= en + 7590.0) for st, en, _ in evs)
            # Exact bound: (t_pred - 60) >= ev_start - 510  <=>  ev_start <= t_pred + 450.0
            future_evs = [(st - t_pred, raw) for st, _, raw in evs if t_pred < st <= t_pred + 450.0]
            if (not has_past) and future_evs:
                lead_s, raw_lbl = min(future_evs, key=lambda x: x[0])
                rec = (tg, round(float(lead_s), 2), raw_lbl)
                leaked_by_pos[int(pids[j])] = rec
                leaked_by_rname[int(rnms[j])] = rec

    program_leaks = {}
    with tempfile.TemporaryDirectory() as td:
        td_p = Path(td)

        # 1. delayed_buzz.py (T-95/#160) — TESTED by T-2611 (adapter 11)
        rc, out, err = run_repo_script(repo_root, repo_root / "experiments/delayed_buzz.py", [str(orig_rdata), "--transfer", "--details"])
        assert rc == 0, err
        db_pairs = []
        pos_to_tag_local = {}
        for tg, g in s160.groupby("ind"):
            g = g.sort_values("dt").reset_index(drop=True)
            for loc_i, pid in enumerate(g["pos_id"].to_numpy(int)):
                pos_to_tag_local[int(pid)] = (tg, loc_i)
        rows_db = []
        for line in out.splitlines():
            if line.startswith("case "):
                parts = line.split()
                pid = int(parts[2])
                rows_db.append(pid)
                b_tg, loc_i = pos_to_tag_local[pid]
                fid = f"{b_tg.removeprefix('sw19_')}:{loc_i}"
                db_pairs.append((hashlib.sha256(fid.encode()).hexdigest(), pid))
        db_pairs.sort(key=lambda x: x[0])
        db_sample = [pid for _, pid in db_pairs[:200]]
        program_leaks["delayed_buzz (T-95/#160)"] = summarize_leaks(rows_db, dw2h_prev1_pos, leaked_by_pos, True, db_sample)

        # 2. buzz_recency.py (T-95/#374) — TESTED by T-2611 (adapter 73)
        rec_csv = td_p / "recency.csv"
        rc, out, err = run_repo_script(repo_root, repo_root / "experiments/buzz_recency.py", [str(orig_rdata), "--rows", str(rec_csv)])
        assert rc == 0, err
        key_to_pos = {(r.ind.removeprefix("sw19_"), int(round(r.dt * 10))): int(r.pos_id) for r in s160.itertuples(index=False)}
        rec_df = pd.read_csv(rec_csv)
        rec_prim = rec_df[rec_df["variant"] == "primary"] if "variant" in rec_df.columns else rec_df
        rows_br = []
        br_pairs = []
        for r in rec_prim.itertuples(index=False):
            pid = key_to_pos[(str(r.recipient), int(r.target_ds))]
            rows_br.append(pid)
            fid = f"{int(r.group)}:{r.recipient}:{int(r.target_ds)}"
            br_pairs.append((hashlib.sha256(fid.encode()).hexdigest(), pid))
        br_pairs.sort(key=lambda x: x[0])
        br_sample = [pid for _, pid in br_pairs[:200]]
        program_leaks["buzz_recency (T-95/#374)"] = summarize_leaks(rows_br, dw2h_prev1_pos, leaked_by_pos, True, br_sample)

        # 3. buzz_layer.py (T-163) — NOT tested by T-2611
        rc, out, err = run_repo_script(repo_root, repo_root / "experiments/buzz_layer.py", [str(orig_rdata), "--details"])
        assert rc == 0, err
        lines = out.splitlines()
        hdr_idx = next(idx for idx, l in enumerate(lines) if l.startswith("group,b,i,"))
        bl_path = td_p / "bl.csv"
        bl_path.write_text("\n".join(lines[hdr_idx:]), encoding="utf-8")
        rows_bl = [int(x) for x in pd.read_csv(bl_path)["i"].tolist()]
        program_leaks["buzz_layer (T-163)"] = summarize_leaks(rows_bl, dw2h_prev1_rname, leaked_by_rname, False)

        # 4. stroke_dip.py (T-228) — TESTED by T-2611 (adapter 31)
        rc, out, err = run_repo_script(repo_root, repo_root / "experiments/stroke_dip.py", [str(orig_rdata), "--pairs", "--details"])
        assert rc == 0, err
        rows_sd = []
        sd_pairs = []
        for line in out.splitlines():
            if line.startswith("case 0 "):
                parts = line.split()
                tg_s = parts[3]
                pid = int(parts[4])
                rows_sd.append(pid)
                fid = f"{tg_s}-{pid}"
                sd_pairs.append((hashlib.sha256(fid.encode()).hexdigest(), pid))
        sd_pairs.sort(key=lambda x: x[0])
        sd_sample = [pid for _, pid in sd_pairs[:200]]
        program_leaks["stroke_dip (T-228)"] = summarize_leaks(rows_sd, dw2h_prev1_pos, leaked_by_pos, True, sd_sample)

        # 5. buzz_time_direction.py (T01/#1038) — NOT tested by T-2611
        btd_csv = td_p / "btd.csv"
        rc, out, err = run_repo_script(repo_root, repo_root / "experiments/buzz_time_direction.py", [str(orig_rdata), "--events", str(btd_csv)])
        assert rc == 0, err
        rows_btd = [int(x) for x in pd.read_csv(btd_csv)["Brow"].tolist()]
        program_leaks["buzz_time_direction (T01/#1038)"] = summarize_leaks(rows_btd, dw2h_prev1_rname, leaked_by_rname, False)

        # 6. buzz_issue_gates.py (T01/#1296) — NOT tested by T-2611; filter out 1 censored issued row (y is NaN -> 1,766 scored!)
        big_csv = td_p / "big.csv"
        rc, out, err = run_repo_script(repo_root, repo_root / "experiments/buzz_issue_gates.py", [str(orig_rdata), "--details", str(big_csv)])
        assert rc == 0, err
        big_df = pd.read_csv(big_csv)
        big_scored = big_df[pd.notna(big_df["y"])]
        rows_big = [int(x) for x in big_scored["Brow"].tolist()]
        program_leaks["buzz_issue_gates (T01/#1296)"] = summarize_leaks(rows_big, dw2h_prev1_rname, leaked_by_rname, False)

        # 7. buzz_package_repeat.py (T01/#1495) — NOT tested by T-2611
        bpr_csv = td_p / "bpr.csv"
        rc, out, err = run_repo_script(repo_root, repo_root / "experiments/buzz_package_repeat.py", [str(orig_rdata), "--details", str(bpr_csv)])
        assert rc == 0, err
        rows_bpr = [int(x) for x in pd.read_csv(bpr_csv)["b_first"].tolist()]
        program_leaks["buzz_package_repeat (T01/#1495)"] = summarize_leaks(rows_bpr, dw2h_prev1_rname, leaked_by_rname, False)

    return {
        "exact_bound_s": 450.0,
        "s160w_all_rows_with_future_leaked_prev_dw2h": len(leaked_by_pos),
        "s160w_future_leaked_prev_dw2h_raw_counts": dict(Counter(v[2] for v in leaked_by_pos.values())),
        "s160w_future_leaked_lead_s_max": max((v[1] for v in leaked_by_pos.values()), default=None),
        "t2611_scope_note": "T-2611 tested 3 of these 7 scripts (delayed_buzz, stroke_dip, buzz_recency); recipient-only counts are lower bounds because 6 of 7 scripts also read donor DW_2h.",
        "by_program": program_leaks,
    }


def run_test_c4(audit: pd.DataFrame, s160_raw: dict, orig_rdata: Path, repo_root: Path) -> dict:
    df = build_s160w_repaired_columns(audit, s160_raw["mtab"])
    orig_sha = PINNED_SHA256["Supplementary_data.Rdata"]
    replay_pins = load_replay_checksums()

    orig_bytes = orig_rdata.read_bytes()
    orig_raw_sha = hashlib.sha256(gzip.decompress(orig_bytes)).hexdigest()
    assert hashlib.sha256(orig_bytes).hexdigest() == replay_pins["R0_published"]["sha256"]
    assert orig_raw_sha == replay_pins["R0_published"]["raw_rdx3_sha256"]
    assert len(orig_bytes) == replay_pins["R0_published"]["bytes"]

    variants = {
        "R0_published": None,
        "R1_nodc_causal": df["DW_2h_nodc_causal"].to_numpy(np.int32),
        "R2_truebf_causal": df["DW_2h_truebf_causal"].to_numpy(np.int32),
        "R3_zero": np.zeros(len(df), dtype=np.int32),
    }

    replays = {}
    strict_btd_diag = {}
    verified_replay_checksums = {
        "R0_published": {
            "filename": replay_pins["R0_published"]["filename"],
            "sha256": replay_pins["R0_published"]["sha256"],
            "raw_rdx3_sha256": orig_raw_sha,
            "bytes": len(orig_bytes),
        }
    }
    with tempfile.TemporaryDirectory() as td:
        td_p = Path(td)
        var_paths = {"R0_published": orig_rdata}
        staged_scripts: dict[str, dict[str, Path]] = {}
        for vname, vec in variants.items():
            if vec is not None:
                pin = replay_pins[vname]
                vp = td_p / pin["filename"]
                gz_sha, raw_sha = patch_s160w_dw2h(orig_rdata, vec, vp)
                if gz_sha != pin["sha256"] or raw_sha != pin["raw_rdx3_sha256"] or vp.stat().st_size != pin["bytes"]:
                    raise ValueError(
                        f"Replay input checksum mismatch for {vname}: "
                        f"got ({gz_sha}, {raw_sha}, {vp.stat().st_size}), "
                        f"expected ({pin['sha256']}, {pin['raw_rdx3_sha256']}, {pin['bytes']})"
                    )
                var_paths[vname] = vp
                staged_scripts[vname] = stage_replay_scripts(repo_root, orig_sha, gz_sha, td_p / f"scripts_{vname}")
                verified_replay_checksums[vname] = {
                    "filename": pin["filename"],
                    "sha256": gz_sha,
                    "raw_rdx3_sha256": raw_sha,
                    "bytes": vp.stat().st_size,
                }

        scripts = [
            ("delayed_buzz", "experiments/delayed_buzz.py", lambda p, o: [str(p), "--transfer"], "Check the supplementary release"),
            ("buzz_recency", "experiments/buzz_recency.py", lambda p, o: [str(p)], "Supplementary_data.Rdata"),
            ("buzz_layer", "experiments/buzz_layer.py", lambda p, o: [str(p)], "Supplementary_data.Rdata"),
            ("stroke_dip", "experiments/stroke_dip.py", lambda p, o: [str(p), "--pairs"], "Unexpected supplementary file"),
            ("buzz_time_direction", "experiments/buzz_time_direction.py", lambda p, o: [str(p), "--events", str(o)], "hashlib.sha256(raw).hexdigest()"),
            ("buzz_time_direction_strict", "experiments/buzz_time_direction.py", lambda p, o: [str(p), "--strict-coverage", "--events", str(o)], "hashlib.sha256(raw).hexdigest()"),
            ("buzz_issue_gates", "experiments/buzz_issue_gates.py", lambda p, o: [str(p), "--details", str(o)], "hashlib.sha256(raw).hexdigest()"),
            ("buzz_package_repeat", "experiments/buzz_package_repeat.py", lambda p, o: [str(p), "--details", str(o)], "hashlib.sha256(raw).hexdigest()"),
        ]

        # Full negative verification across all 7 unique scripts:
        #   (a) untouched original scripts reject modified R1 input with rc==1 and expected SHA error,
        #   (b) R1-pinned copies reject original R0 input with rc==1 and expected SHA error,
        #   (c) R1-pinned copies reject distinct modified R2 input with rc==1 and expected SHA error.
        neg_checked = set()
        n_neg_orig_vs_r1 = 0
        n_neg_r1_vs_r0 = 0
        n_neg_r1_vs_r2 = 0
        for sname, srel, arg_fn, err_token in scripts:
            if srel in neg_checked:
                continue
            neg_checked.add(srel)
            neg_out = td_p / f"neg_{sname}.csv"
            for label, script_p, bad_in in (
                ("orig_vs_R1", repo_root / srel, var_paths["R1_nodc_causal"]),
                ("R1_vs_R0", staged_scripts["R1_nodc_causal"][srel], orig_rdata),
                ("R1_vs_R2", staged_scripts["R1_nodc_causal"][srel], var_paths["R2_truebf_causal"]),
            ):
                rc_neg, _, err_neg = run_repo_script(repo_root, script_p, arg_fn(bad_in, neg_out))
                if rc_neg != 1 or err_token not in err_neg:
                    raise AssertionError(
                        f"Negative SHA check {label} failed on {srel}: rc={rc_neg}, expected token={err_token!r}, stderr={err_neg!r}"
                    )
            n_neg_orig_vs_r1 += 1
            n_neg_r1_vs_r0 += 1
            n_neg_r1_vs_r2 += 1

        for sname, srel, arg_fn, _ in scripts:
            replays[sname] = {}
            for vname, vp in var_paths.items():
                tmp_out = td_p / f"{sname}_{vname}.csv"
                script_to_run = (repo_root / srel) if vname == "R0_published" else staged_scripts[vname][srel]
                actual_disk_sha = sha256_file(vp)
                if actual_disk_sha != verified_replay_checksums[vname]["sha256"]:
                    raise AssertionError(f"On-disk SHA-256 drift for {vp}")
                rc, out, err = run_repo_script(repo_root, script_to_run, arg_fn(vp, tmp_out))
                if rc != 0:
                    raise RuntimeError(f"Replay script {sname} failed on {vname} (rc={rc}): {err}")
                metrics = parse_script_metrics(sname, out)
                if vname == "R0_published":
                    _verify_r0_baseline(sname, metrics)
                replays[sname][vname] = {
                    "returncode": rc,
                    "input_sha256": actual_disk_sha,
                    "metrics": metrics,
                }

        for vname, vec in variants.items():
            strict_btd_diag[vname] = _diagnostic_score_strict_btd(repo_root, orig_rdata, vec)

    # T-401 (norway_pair_separation.py) ALL 11 2019 pairs (PAIRS_2019) across R0/R1/R2/R3
    # Note: unmodified norway_pair_separation.py also requires 5 external PDF/report files on R0
    # and raises IndexError on .iloc[0] of empty 259a/b only_a when DW_2h==0 under R1/R2/R3.
    t401_pairs = [
        ("sw19_248a", "sw19_248b"),
        ("sw19_250a", "sw19_250b"),
        ("sw19_241a", "sw19_241b"),
        ("sw19_244a", "sw19_245a"),
        ("sw19_255b", "sw19_255c"),
        ("sw19_259a", "sw19_259b"),
        ("sw19_255b", "sw19_255d"),
        ("sw19_255c", "sw19_255d"),
        ("sw19_254a", "sw19_255b"),
        ("sw19_254a", "sw19_255c"),
        ("sw19_254a", "sw19_255d"),
    ]
    df["DW_2h_zero"] = 0
    t401_table = {}
    for a_tag, b_tag in t401_pairs:
        ga = df[df["ind"] == a_tag].sort_values("dt").reset_index(drop=True)
        gb = df[df["ind"] == b_tag].sort_values("dt").reset_index(drop=True)
        ta = ga["dt"].to_numpy(float)
        tb = gb["dt"].to_numpy(float)
        ia, ib = [], []
        for i, t in enumerate(ta):
            j = int(np.argmin(np.abs(tb - t)))
            if abs(tb[j] - t) <= 30.0:
                ia.append(i)
                ib.append(j)
        pair_key = f"{a_tag}/{b_tag}"
        t401_table[pair_key] = {"n_overlap_min": len(ia)}
        for vcol, vlab in [
            ("DW_2h_pub", "R0_published"),
            ("DW_2h_nodc_causal", "R1_nodc_causal"),
            ("DW_2h_truebf_causal", "R2_truebf_causal"),
            ("DW_2h_zero", "R3_zero"),
        ]:
            va = ga[vcol].to_numpy(int)[ia]
            vb = gb[vcol].to_numpy(int)[ib]
            t401_table[pair_key][vlab] = {
                "a_dw2h": int(va.sum()),
                "b_dw2h": int(vb.sum()),
                "agree_pct": round(100.0 * float(np.mean(va == vb)), 2) if len(ia) else None,
            }

    t2611_peeks = audit_t2611_future_peeks(audit, s160_raw, repo_root, orig_rdata)

    return {
        "n_scripts_replayed": 7,
        "n_cli_modes_replayed": 8,
        "r0_pinned_baselines_verified": True,
        "replay_input_checksums": verified_replay_checksums,
        "replay_checksum_verification": {
            "manifest": "experiments/dc-blackfish-audit/replay-checksums.tsv",
            "hashlib_override_removed": True,
            "n_orig_scripts_rejected_r1_with_sha_error": n_neg_orig_vs_r1,
            "n_r1_scripts_rejected_r0_with_sha_error": n_neg_r1_vs_r0,
            "n_r1_scripts_rejected_r2_with_sha_error": n_neg_r1_vs_r2,
        },
        "replays": replays,
        "t1038_strict_coverage_diagnostic_scoring": strict_btd_diag,
        "t401_pair_dw2h": t401_table,
        "t401_unmodified_replay_blocker": "Unmodified norway_pair_separation.py requires 5 external PDF/report inputs (s101t/s164f/s95t/s299r/wensveen) not in this audit's 6 pinned archives, and lines 807-821 index .iloc[0] on empty 259a/b only_a when DW_2h==0 under R1/R2/R3; all 11 PAIRS_2019 DW_2h agreement rows are therefore recomputed directly on exact nearest-minute alignment (259a/b timeline omitted on R1-R3).",
        "t2611_future_peeks": t2611_peeks,
    }


# =============================================================================
# SELF-TEST (SYNTHETIC VERIFICATION)
# =============================================================================

def run_self_test() -> None:
    # 1. Exact sign-flip permutation test
    assert abs(exact_sign_flip_p(np.ones(10)) - 2.0 / 1024.0) < 1e-12
    assert abs(exact_sign_flip_p(np.array([1.0, -1.0, 2.0, -2.0])) - 1.0) < 1e-12

    # 2. Synthetic double-click vs regular click ICI discrimination
    rng = np.random.default_rng(42)
    base_clicks = np.cumsum(rng.uniform(0.65, 0.90, size=200))
    dc_time = float(base_clicks[100])
    clicks = np.sort(np.append(base_clicks, dc_time + 0.11))
    _, m_dc, s_dc = window_ici_stats(clicks, dc_time - 2.0, dc_time + 2.0)
    _, m_ct, s_ct = window_ici_stats(clicks, dc_time - 17.0, dc_time - 13.0)
    assert m_dc is not None and abs(m_dc - 0.11) < 1e-9 and s_dc == 1
    assert m_ct is not None and m_ct >= 0.65 and s_ct == 0

    # 3. Causal bin-end window vs -7.5 min look-ahead & exact 450 s leak bound
    dts = np.arange(0.0, 10000.0, 60.0)
    ev = [(1200.0, 1200.5)]
    pub_f = build_window_flag(dts, ev, -510.0, 7590.0)
    cau_f = build_window_flag(dts, ev, -60.0, 7200.0, strict_lo=True)
    assert pub_f[dts == 720.0][0] == 1 and cau_f[dts == 720.0][0] == 0
    assert cau_f[dts == 1140.0][0] == 0 and cau_f[dts == 1200.0][0] == 1
    # At t_pred = dt[j] = 780, bin j-1 (dt=720) is active with ev_start - t_pred = 420 <= 450 s!
    assert pub_f[dts == 720.0][0] == 1 and (1200.0 - 780.0) <= 450.0
    # At t_pred = 720, bin j-1 (dt=660) is NOT active (660 < 1200 - 510 = 690); ev_start - t_pred = 480 > 450 s!
    assert pub_f[dts == 660.0][0] == 0 and (1200.0 - 720.0) > 450.0

    # 4. Symmetric whale-intercept GLM MUST be strictly invariant to whale label permutation!
    n = 300
    cl1 = np.repeat([f"w{i:02d}" for i in range(10)], 30)
    cl2 = np.repeat([f"z{9 - i:02d}" for i in range(10)], 30)  # reversed lexicographic order!
    x = rng.normal(size=n)
    X_cov = np.column_stack([np.ones(n), x])
    p_true = 1.0 / (1.0 + np.exp(-(-0.3 + 1.1 * x + np.repeat(rng.normal(scale=0.8, size=10), 30))))
    y_bin = (rng.uniform(size=n) < p_true).astype(float)
    g1 = cluster_glm_sym(y_bin, X_cov, cl1, 1, family="quasibinomial", fe_ridge=0.05)
    g2 = cluster_glm_sym(y_bin, X_cov, cl2, 1, family="quasibinomial", fe_ridge=0.05)
    assert abs(g1["beta"] - g2["beta"]) < 1e-10 and abs(g1["p"] - g2["p"]) < 1e-10, "Symmetric GLM not order-invariant!"

    # 4b. Low-rank CR2 identity verified directly against brute-force full N x N Bell-McCaffrey / Pustejovsky-Tipton matrix
    cl_t = np.repeat([f"g{i}" for i in range(6)], 4)
    Xt_raw = np.column_stack([np.ones(24), rng.normal(size=24), rng.normal(size=24)])
    w_t = rng.uniform(0.1, 0.9, size=24)
    r_t = rng.normal(size=24)
    se_lr, _ = _compute_glm_cr2(Xt_raw, w_t, r_t, cl_t, cl_t, col_idx=1)
    Xc = Xt_raw[:, 1:].copy()
    Xd = np.zeros_like(Xc)
    for g in np.unique(cl_t):
        m = cl_t == g
        Xd[m] = Xc[m] - (w_t[m, None] * Xc[m]).sum(axis=0) / w_t[m].sum()
    U = Xd * np.sqrt(w_t)[:, None]
    B = np.linalg.inv(U.T @ U)
    H_full = U @ B @ U.T
    meat_f = np.zeros((2, 2))
    for g in np.unique(cl_t):
        idx = np.where(cl_t == g)[0]
        M_gg = np.eye(len(idx)) - H_full[np.ix_(idx, idx)]
        ev, evec = np.linalg.eigh(M_gg)
        Ag = (evec * (1.0 / np.sqrt(np.clip(ev, 1e-9, None)))) @ evec.T
        sg = U[idx].T @ (Ag @ (r_t[idx] / np.sqrt(w_t[idx])))
        meat_f += np.outer(sg, sg)
    se_full = math.sqrt(float((B @ meat_f @ B)[0, 0]))
    assert abs(se_lr - se_full) < 1e-10, f"Low-rank CR2 mismatch vs full N x N matrix: {se_lr} vs {se_full}"

    # 5. Rank-aware OLS invariance to redundant whale-constant column
    y_lin = 2.0 + 1.5 * x + rng.normal(scale=0.1, size=n)
    w_const = np.repeat(np.arange(10, dtype=float), 30)
    fe_dummies = np.column_stack([(cl1 == f"w{i:02d}").astype(float) for i in range(1, 10)])
    o_full = cluster_ols(y_lin, np.column_stack([X_cov, fe_dummies]), cl1, 1)
    o_collin = cluster_ols(y_lin, np.column_stack([X_cov, w_const, fe_dummies]), cl1, 1)
    assert o_full["rank"] == o_collin["rank"]
    assert abs(o_full["beta"] - o_collin["beta"]) < 1e-10 and abs(o_full["se"] - o_collin["se"]) < 1e-10

    # 6. Duplicate click-list screen shift-sign convention & committed S2648R extract loader
    a_sig = np.array([10.0, 20.0, 30.0, 40.0])
    b_dup = np.array([10.001, 20.001, 30.001, 40.001])
    b_shifted = np.array([3.0, 13.0, 23.0, 33.0])  # b_shifted + 7.0 == a_sig
    rc_sig = np.array([10.0, 20.0, 30.0, 40.0])
    clk_plus7 = np.array([17.0, 27.0, 37.0, 47.0])  # rc_sig + 7.0 == clk_plus7 => clk_plus7 + (-7.0) == rc_sig
    assert _overlap_within_tol(a_sig, b_dup, tol_s=0.002, shift_s=0.0) == 4
    assert _overlap_within_tol(a_sig, b_dup, tol_s=0.002, shift_s=7.0) == 0
    assert _overlap_within_tol(a_sig, b_shifted, tol_s=0.002, shift_s=7.0) == 4
    assert _overlap_within_tol(rc_sig, clk_plus7, tol_s=0.050, shift_s=-7.0) == 4
    assert _overlap_within_tol(rc_sig, clk_plus7, tol_s=0.050, shift_s=7.0) == 0

    ext_dir = Path(__file__).resolve().parent / "extract"
    if ext_dir.exists():
        ext_paths = {}
        for fn, exp_sha in EXTRACT_SHA256.items():
            ep = ext_dir / fn
            assert ep.exists() and sha256_file(ep) == exp_sha, f"Committed extract mismatch for {fn}"
            ext_paths[fn] = ep
        ext_aud, ext_mt, ext_dt = read_s2648r_extract(ext_paths)
        assert len(ext_aud) == 1602 + 37663
        assert len(ext_mt["mtab"]) == 28358 and len(ext_dt["dtab"]) == 704 and len(ext_dt["base"]) == 363

    # 7. Deterministic stored-gzip writer + replay-checksums.tsv schema & distinct-hash invariant
    payload = b"RDX3\nX\n" + bytes(range(256)) * 600
    gz1 = deterministic_gzip_stored(payload)
    gz2 = deterministic_gzip_stored(payload)
    assert gz1 == gz2 and gzip.decompress(gz1) == payload
    if REPLAY_CHECKSUMS_PATH.exists():
        rpins = load_replay_checksums(REPLAY_CHECKSUMS_PATH)
        assert len(rpins) == 4 and rpins["R0_published"]["sha256"] != rpins["R1_nodc_causal"]["sha256"]

    print("SELF-TEST PASSED: sign-flip, double-click ICI, 450 s causal bound, order-invariant symGLM, rank-aware OLS, duplicate shift, extract loader & deterministic replay checksums.")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--self-test", action="store_true", help="Run synthetic unit tests and exit")
    ap.add_argument("--inputs", type=Path, help="Root directory holding S160W/, S2648R/, S429C/, S148M/")
    ap.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[2])
    ap.add_argument("--out", type=Path, help="Path to write derived JSON summary")
    args = ap.parse_args()

    if args.self_test:
        run_self_test()
        return
    if not args.inputs:
        ap.error("--inputs is required unless --self-test is passed")

    run_self_test()
    paths, used_extract = verify_inputs(args.inputs)
    if used_extract:
        print("Verified S160W/S429C/S148M SHA-256s + committed CC BY 4.0 S2648R extract SHA-256s.")
        audit, mtabs_raw, dtabs_raw = read_s2648r_extract(paths)
    else:
        print("All 6 pinned SHA-256 input checksums verified.")
        audit = read_s2648r_audit(paths["experiment_clean.RData"])
        mtabs_raw = rdata.read_rda(paths["mtabs.rd"])
        dtabs_raw = rdata.read_rda(paths["dtabs.rd"])
    s160_raw = rdata.read_rda(paths["Supplementary_data.Rdata"])

    results = {
        "pinned_sha256": PINNED_SHA256,
        "s2648r_extract_sha256": EXTRACT_SHA256,
        "exploratory_2019": run_exploratory_2019(audit, s160_raw),
        "test_c1_s429c_clicks": run_test_c1(audit, paths["clall.txt"]),
        "test_c2a_s160w_wensveen": run_test_c2a(audit, s160_raw),
        "test_c2b_s2648r_burslem": run_test_c2b(audit, mtabs_raw, dtabs_raw),
        "test_c3_s148m_gmoo": run_test_c3(audit, paths["Manuscript_mtab_etab.Rd"]),
        "test_c4_repo_replays": run_test_c4(audit, s160_raw, paths["Supplementary_data.Rdata"], args.repo_root),
    }

    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
        print(f"Wrote results to {args.out}")

    c1 = results["test_c1_s429c_clicks"]
    c2a = results["test_c2a_s160w_wensveen"]
    c2b = results["test_c2b_s2648r_burslem"]
    c3 = results["test_c3_s148m_gmoo"]
    c4 = results["test_c4_repo_replays"]
    print("\n=== SUMMARY OF FOUR PRE-REGISTERED CONFIRMATORY TESTS ===")
    print(f"C1 (S429C clicks): {c1['verdict']} | G={c1['n_qualifying_tags']}, n={c1['n_paired_buzzfree_dc']}, p={c1['exact_sign_flip_p_ici']} | same_RC n={c1['same_rc_interval_sensitivity']['n_paired_events']}, p={c1['same_rc_interval_sensitivity']['exact_sign_flip_p_ici']} | date p={c1['date_clustered_sensitivity']['exact_sign_flip_p_ici']}")
    print(f"C2a (S160W): CR2(exp={c2a['verdict_cr2_exposures']}, base={c2a['verdict_cr2_baseline']}, base_p14={c2a['verdict_cr2_baseline_phys14']}) | CR1(exp={c2a['verdict_cr1_exposures']}, base={c2a['verdict_cr1_baseline']})")
    for v in ("DW_2h_pub", "DW_2h_all_nopre", "DW_2h_all_causal", "DW_2h_nodc_pubwin", "DW_2h_nodc_causal", "DW_2h_truebf_causal", "DW_2h_strict_pkw_causal"):
        fe = c2a["models"]["exposures"]["fluken"][v]
        ne = c2a["models"]["exposures"]["NF_prob"][v]
        nb = c2a["models"]["baseline"]["NF_prob"][v]
        print(f"  {v:24s}: fluken_exp={fe['glm_beta']:+.4f}(p={fe['glm_p_cluster']:.4f}) | NF_exp={ne['glm_beta']:+.4f}(cr2={ne['glm_p_cr2']:.4f}) | NF_base={nb['glm_beta']:+.4f}(cr1={nb['glm_p_cluster']:.4f}, cr2={nb['glm_p_cr2']:.4f}, p14={nb['glm_p_cr2_phys14']:.4f})")
    print(f"C2b (S2648R): verdict={c2b['verdict_dive_paradox']} (glm={c2b['verdict_dive_paradox_glm_reading']}) | mtabs R2={c2b['mtab_reconstruction']['r2_vs_published']} | dtabs R2 raw/z20/mean/max={c2b['dtab_reconstruction']['r2_vs_published_divestart_raw']}/{c2b['dtab_reconstruction']['r2_vs_published_divestart_zero_lt20']}/{c2b['dtab_reconstruction']['r2_vs_published_mtab_mean']}/{c2b['dtab_reconstruction']['r2_vs_published_mtab_max']}")
    print(f"  look-ahead pre2019 med={c2b['mtab_reconstruction']['lookahead_pre2019_median_min']}m (n={c2b['mtab_reconstruction']['lookahead_pre2019_n']}) | 2019 med={c2b['mtab_reconstruction']['lookahead_2019_median_min']}m (n={c2b['mtab_reconstruction']['lookahead_2019_n']})")
    for k in ("all29_published", "all29_ge20m_published", "mapped_recon_pub_keeps_dc", "mapped_truebf_causal", "mapped_truebf_causal_zero_lt20"):
        m = c2b["dive_models_dtab"]["p_deepgi"][k]
        print(f"  dtab p_deepgi {k:32s}: OLS={m['ols_beta_per_900m']:+.4f}(p={m['ols_p_cluster']:.4f}) GLM={m['glm_beta_per_900m']}(p={m['glm_p_cluster']})")
    print(f"  onsets: {c2b['wild_truebf_onset_and_placebo']['n_clean_onsets']}/{c2b['wild_truebf_onset_and_placebo']['n_whales']} whales, verdict={c2b['wild_truebf_onset_and_placebo']['verdict']}, obs15h={c2b['wild_truebf_onset_and_placebo']['placebo_verified_obs15h_pub_pos']}/{c2b['wild_truebf_onset_and_placebo']['placebo_verified_obs15h_min']} vs {c2b['wild_truebf_onset_and_placebo']['placebo_verified_obs15h_causal_pos']}")
    print(f"C3 (S148M): {c3['classification']} | all n={c3['n_nonedge_gmoo_onsets']} med={c3['median_delta_onset_min']}m | null_prev n={c3['null_prev_subset']['n']} med={c3['null_prev_subset']['median_delta_onset_min']}m")
    print(f"C4 (T-2611): S160W leaked={c4['t2611_future_peeks']['s160w_all_rows_with_future_leaked_prev_dw2h']} (max={c4['t2611_future_peeks']['s160w_future_leaked_lead_s_max']}s) | strict BTD diag={c4['t1038_strict_coverage_diagnostic_scoring']}")


if __name__ == "__main__":
    main()
