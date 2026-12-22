"""Exploratory measurement, confounding, and data-integrity audit of S58B
coda vowels (a/i), S06 hydrostatic depth, and S82R ship-noise labels (URN).

Implements experiments/ship-noise-vowel-depth-plan.md (within-type 1+1+3 depth
transition split by development vs already-scored later dates and excluding
sw061b, leave-one-date-out cross-validation, BOTH_1 dual-focal separation,
date- and bout-clustered M2/M3 bootstraps, 1-tag-per-date deduplication, and
S58B direct parity verification).

Requires Python 3.11+, numpy, and scipy (parses Results.xlsx via stdlib
zipfile + xml.etree.ElementTree; no third-party Excel package needed).
"""
import argparse
import csv
import datetime
import hashlib
import json
import math
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.optimize import minimize
from scipy.stats import fisher_exact, mannwhitneyu, norm

RESULTS_XLSX_SHA256 = "eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29"
CODASP_URN_SHA256 = "7da160c79c1ce76984fddc12e499163bdbf60920612a7372ff4cb4943219f55a"
S58B_CODAMD_SHA256 = "e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899"

PAIRED_ACOUSTIC_OFFSETS = [
    ("2014-04-29", "sw119a", "sw119b", -1870.161),
    ("2015-03-19", "sw078a", "sw078c", -2466.838),
    ("2015-03-31", "sw090a", "sw090b", -1449.714),
    ("2015-04-01", "sw091a", "sw091b", -2000.201),
    ("2016-05-12", "sw133a", "sw133b",  -109.238),
]


def verify_sha256(path: Path, expected: str, label: str) -> None:
    got = hashlib.sha256(path.read_bytes()).hexdigest()
    if got != expected:
        raise ValueError(f"SHA-256 mismatch for {label} ({path.name}): got {got}, expected {expected}")


def clean_json(obj):
    if isinstance(obj, float):
        return None if (math.isnan(obj) or math.isinf(obj)) else obj
    if isinstance(obj, dict):
        return {k: clean_json(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [clean_json(v) for v in obj]
    return obj


def load_results_xlsx(path: Path):
    verify_sha256(path, RESULTS_XLSX_SHA256, "Results.xlsx")
    with zipfile.ZipFile(path) as z:
        ns = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
        ss = [
            "".join(t.text or "" for t in si.findall(".//s:t", ns))
            for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("s:si", ns)
        ]
        rows = ET.fromstring(z.read("xl/worksheets/sheet1.xml")).findall(".//s:sheetData/s:row", ns)

    def parse_row(r):
        out = {}
        for c in r.findall("s:c", ns):
            col = "".join(ch for ch in c.attrib["r"] if ch.isalpha())
            t = c.attrib.get("t")
            v = c.find("s:v", ns)
            if v is not None:
                out[col] = ss[int(v.text)] if t == "s" else v.text
        return out

    hdr = parse_row(rows[0])
    inv = {h: col for col, h in hdr.items()}
    records = []
    for row_idx, r in enumerate(rows[1:], start=2):
        raw = parse_row(r)
        tag = raw.get(inv["Tag"], "")
        tsto_s = raw.get(inv["TsTo"], "")
        if not tag or not tsto_s:
            continue
        dt_serial = raw.get(inv["Date"], "")
        dt = (
            (datetime.date(1899, 12, 30) + datetime.timedelta(days=int(float(dt_serial)))).isoformat()
            if dt_serial
            else ""
        )
        cnum_raw = raw.get(inv["codaNUM2018"], "")
        cnum = str(int(float(cnum_raw))) if cnum_raw else ""
        ton_raw = raw.get(inv["TagOnTime"], "")
        ton_s = float(ton_raw) * 86400.0 if ton_raw and ton_raw not in ("-", "#NUM!") else None
        nc = int(float(raw[inv["nClicks"]]))
        icis = []
        for k in range(1, max(1, nc)):
            col_k = inv.get(f"ICI{k}")
            if col_k and raw.get(col_k):
                fv = float(raw[col_k])
                if math.isfinite(fv) and fv > 0:
                    icis.append(fv)
        records.append(
            {
                "row": row_idx,
                "cnum": cnum,
                "tag": tag,
                "date": dt,
                "name": raw.get(inv["Name"], ""),
                "bout": raw.get(inv["Bout"], ""),
                "whale": raw.get(inv["Whale"], ""),
                "focal": raw.get(inv["Focal"], ""),
                "urn": raw.get(inv["URN"], ""),
                "tsto": float(tsto_s),
                "dur": float(raw[inv["Duration"]]),
                "nc": nc,
                "icis": icis,
                "ton_s": ton_s,
                "tplus": raw.get(inv["Tag on + TsTo"], ""),
            }
        )
    return records


def load_codasp_urn(path: Path):
    verify_sha256(path, CODASP_URN_SHA256, "codasp_w_urn.csv")
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def verify_s58b_parity(s58b_path: Path, c_rows: list):
    verify_sha256(s58b_path, S58B_CODAMD_SHA256, "S58B codamd.csv")
    with open(s58b_path, newline="", encoding="utf-8") as f:
        s58_rows = list(csv.DictReader(f))
    by_id = {r["codanum"].strip(): r for r in s58_rows}
    overlap = 0
    handv_match = 0
    ctype_match = 0
    dur_match = 0
    for r in c_rows:
        cid = r["codanum"].strip()
        if cid in by_id:
            overlap += 1
            ref = by_id[cid]
            if r["handv"].strip() == ref["handv"].strip():
                handv_match += 1
            if r["codatype"].strip() == ref["codatype"].strip():
                ctype_match += 1
            if abs(float(r["Duration"]) - float(ref["Duration"])) <= 1e-6:
                dur_match += 1
    return {
        "s58b_rows": len(s58_rows),
        "overlap": overlap,
        "handv_exact_match": handv_match,
        "codatype_exact_match": ctype_match,
        "duration_exact_match": dur_match,
    }


def load_s06_cache(s06_dir: Path, by_tag: dict):
    cache = {}
    fs_audit = {}
    for tag, rs in sorted(by_tag.items()):
        yr = rs[0]["date"][2:4]
        cands = sorted(s06_dir.glob(f"sw{yr}_{tag[2:]}prh*.mat"))
        if not cands:
            continue
        m = loadmat(cands[0])
        fs = float(m["fs"].flat[0])
        p_arr = m["p"].flatten().astype(float)
        dp = np.gradient(p_arr, 1.0 / fs)
        cache[tag] = (fs, p_arr, dp, cands[0].name)
        fs_audit[cands[0].name] = fs
    return cache, fs_audit


def get_kin(cache: dict, tag: str, tsto: float):
    if tag not in cache:
        return None, None, None
    fs, p_arr, dp, _ = cache[tag]
    idx = int(round(tsto * fs))
    if 0 <= idx < len(p_arr) and np.isfinite(p_arr[idx]) and np.isfinite(dp[idx]):
        return float(p_arr[idx]), float(abs(dp[idx])), float(dp[idx])
    return None, None, None


def find_both1_cnums(by_tag: dict):
    """Identify identical shared codas marked Focal==1 on both simultaneous tags (<=2 ms ICI, <=0.15 s)."""
    both1_pairs = []
    both1_cnums = set()
    for _, ta, tb, off in PAIRED_ACOUSTIC_OFFSETS:
        ra = [r for r in by_tag[ta] if r["focal"] == "1"]
        rb = [r for r in by_tag[tb] if r["focal"] == "1"]
        used_b = set()
        for a in ra:
            best = None
            for b in rb:
                if b["cnum"] in used_b:
                    continue
                if a["nc"] != b["nc"] or len(a["icis"]) != len(b["icis"]) or not a["icis"]:
                    continue
                dt = abs(a["tsto"] - (b["tsto"] - off))
                if dt <= 0.15:
                    dici = max(abs(x - y) for x, y in zip(a["icis"], b["icis"]))
                    if dici <= 0.002 and (best is None or dici < best[0]):
                        best = (dici, dt, b)
            if best is not None:
                dici, dt, b = best
                used_b.add(b["cnum"])
                both1_cnums.add(a["cnum"])
                both1_cnums.add(b["cnum"])
                both1_pairs.append((ta, tb, a, b, dt, dici))
    return both1_cnums, both1_pairs


def fit_logit(X: np.ndarray, y: np.ndarray, l2: float = 1e-4):
    X = np.asarray(X, float)
    y = np.asarray(y, float)
    reg = np.ones(X.shape[1]) * l2
    reg[0] = 0.0

    def nll(b):
        z = np.clip(X @ b, -30.0, 30.0)
        return float(np.sum(np.logaddexp(0.0, z) - y * z) + 0.5 * np.sum(reg * b * b))

    def grad(b):
        z = np.clip(X @ b, -30.0, 30.0)
        p = 1.0 / (1.0 + np.exp(-z))
        return X.T @ (p - y) + reg * b

    res = minimize(nll, np.zeros(X.shape[1]), jac=grad, method="BFGS")
    b = res.x
    p = 1.0 / (1.0 + np.exp(-np.clip(X @ b, -30.0, 30.0)))
    H = (X.T * (p * (1.0 - p))) @ X + np.diag(reg)
    cov = np.linalg.inv(H)
    se = np.sqrt(np.maximum(np.diag(cov), 1e-18))
    z = b / se
    pval = 2.0 * norm.sf(np.abs(z))
    acc = float(np.mean((p >= 0.5) == y))
    ll = float(-np.sum(np.logaddexp(0.0, np.clip(X @ b, -30.0, 30.0)) - y * np.clip(X @ b, -30.0, 30.0)))
    return b, se, z, pval, acc, ll


def build_design(rows_in: list, mode: str, ycol: str = "handv"):
    y = np.array([1.0 if r[ycol] == "a" else 0.0 for r in rows_in], float)
    urn = np.array([1.0 if r["URN"] == "1" else 0.0 for r in rows_in], float)
    dep = np.array([max(0.0, r["depth"]) for r in rows_in], float)
    ldep = np.log1p(dep / 10.0)
    absv = np.array([r["abs_v"] for r in rows_in], float)
    sv = np.array([r["signed_v"] for r in rows_in], float)
    if mode == "m1":
        return np.column_stack([np.ones(len(y)), urn]), y, ["const", "URN"]
    if mode == "m2":
        return np.column_stack([np.ones(len(y)), urn, ldep, absv]), y, ["const", "URN", "log_depth", "abs_v"]
    if mode == "m2_depth_only":
        return np.column_stack([np.ones(len(y)), ldep]), y, ["const", "log_depth"]
    if mode == "m3":
        tags = sorted(set(r["tag"] for r in rows_in))
        cols = [np.ones(len(y)), urn, ldep, dep / 100.0, absv, sv]
        names = ["const", "URN", "log_depth", "depth_100m", "abs_v", "signed_v"]
        for t in tags[1:]:
            cols.append(np.array([1.0 if r["tag"] == t else 0.0 for r in rows_in], float))
            names.append(f"tag_{t}")
        return np.column_stack(cols), y, names
    raise ValueError(mode)


def lodo_depth_accuracy(rows_in: list, ycol: str = "handv"):
    """Leave-one-date-out cross-validation accuracy using only log(1 + depth/10)."""
    dates = sorted(set(r["date"] for r in rows_in))
    correct = 0
    total = 0
    per_date = {}
    for hold in dates:
        tr = [r for r in rows_in if r["date"] != hold]
        te = [r for r in rows_in if r["date"] == hold]
        X_tr, y_tr, _ = build_design(tr, "m2_depth_only", ycol)
        X_te, y_te, _ = build_design(te, "m2_depth_only", ycol)
        b, _, _, _, _, _ = fit_logit(X_tr, y_tr)
        preds = (X_te @ b >= 0.0).astype(float)
        c = int(np.sum(preds == y_te))
        correct += c
        total += len(y_te)
        per_date[hold] = {"correct": c, "n": len(y_te), "acc": c / len(y_te)}
    return {"correct": correct, "n": total, "pooled_acc": correct / total, "equal_date_acc": float(np.mean([v["acc"] for v in per_date.values()])), "per_date": per_date}


def cluster_bootstrap_logit(rows_in: list, mode: str, cluster_key, ycol: str, reps: int, seed: int):
    rng = np.random.default_rng(seed)
    groups = defaultdict(list)
    for r in rows_in:
        groups[cluster_key(r)].append(r)
    keys = sorted(groups)
    b_urn, b_dep = [], []
    for _ in range(reps):
        samp_keys = [keys[i] for i in rng.integers(0, len(keys), len(keys))]
        samp = [r for k in samp_keys for r in groups[k]]
        X, y, _ = build_design(samp, mode=mode, ycol=ycol)
        b, _, _, _, _, _ = fit_logit(X, y, l2=1e-3 if mode == "m3" else 1e-4)
        b_urn.append(float(b[1]))
        b_dep.append(float(b[2]))
    bu = np.array(b_urn)
    bd = np.array(b_dep)
    p_urn = float(2.0 * min(np.mean(bu <= 0.0), np.mean(bu >= 0.0)))
    return {
        "n_clusters": len(keys),
        "reps": reps,
        "beta_urn_med": float(np.median(bu)),
        "beta_urn_ci95": [float(np.percentile(bu, 2.5)), float(np.percentile(bu, 97.5))],
        "p_boot_urn": p_urn,
        "beta_logdepth_med": float(np.median(bd)),
        "beta_logdepth_ci95": [float(np.percentile(bd, 2.5)), float(np.percentile(bd, 97.5))],
    }


def cohen_kappa(n00: int, n01: int, n10: int, n11: int):
    tot = n00 + n01 + n10 + n11
    if tot == 0:
        return None
    po = (n00 + n11) / tot
    pe = ((n00 + n01) * (n00 + n10) + (n10 + n11) * (n01 + n11)) / (tot * tot)
    return float((po - pe) / (1.0 - pe)) if (1.0 - pe) > 0 else 0.0


def main():
    ap = argparse.ArgumentParser(description="Audit S58B vowels, S06 hydrostatic depth, and S82R ship-noise (URN).")
    ap.add_argument("--results-xlsx", required=True, type=Path, help="Path to S82R Results.xlsx")
    ap.add_argument("--codasp-urn", required=True, type=Path, help="Path to S82R codasp_w_urn.csv")
    ap.add_argument("--s06", required=True, type=Path, help="Directory with S06 v2 .mat files")
    ap.add_argument("--s58b", type=Path, default=None, help="Optional path to S58B codamd.csv for direct parity check")
    ap.add_argument("--boot-reps", type=int, default=1000, help="Bootstrap replicates (default 1000)")
    ap.add_argument("--json-out", type=Path, default=None, help="Optional JSON summary output path")
    args = ap.parse_args()

    x_rows = load_results_xlsx(args.results_xlsx)
    c_rows = load_codasp_urn(args.codasp_urn)
    by_tag = defaultdict(list)
    by_cnum = {}
    for r in x_rows:
        by_tag[r["tag"]].append(r)
        if r["cnum"]:
            by_cnum[r["cnum"]] = r

    s58b_parity = verify_s58b_parity(args.s58b, c_rows) if args.s58b else None
    s06_cache, fs_audit = load_s06_cache(args.s06, by_tag)
    both1_cnums, both1_pairs = find_both1_cnums(by_tag)

    joined = []
    for r in c_rows:
        cnum = r["codanum"].strip()
        if cnum not in by_cnum:
            continue
        x = by_cnum[cnum]
        dep, abs_v, signed_v = get_kin(s06_cache, x["tag"], x["tsto"])
        if dep is None:
            continue
        joined.append({**r, **x, "depth": dep, "abs_v": abs_v, "signed_v": signed_v, "is_both1": cnum in both1_cnums})

    print(f"Loaded S82R Results.xlsx ({len(x_rows)} tagged rows), codasp_w_urn.csv ({len(c_rows)} rows), joined with S06: {len(joined)}")
    if s58b_parity:
        print(f"S58B codamd.csv parity: overlap={s58b_parity['overlap']}/{s58b_parity['s58b_rows']}, handv={s58b_parity['handv_exact_match']}, codatype={s58b_parity['codatype_exact_match']}, duration={s58b_parity['duration_exact_match']}")
    print(f"Dual-focal identical shared codas (BOTH_1, <=2 ms ICI): {len(both1_pairs)} pairs ({len(both1_cnums)} rows)")

    # --- CHECK 1: HYDROSTATIC DEPTH VS VOWELS ---
    print("\n=== CHECK 1: HYDROSTATIC DEPTH VS VOWELS (S58B + S06) ===")
    all_handv = [r for r in joined if r["handv"] in ("a", "i")]
    sub = [r for r in joined if r["handv"] in ("a", "i") and r["URN"] in ("0", "1")]
    sub_auto = [r for r in joined if r["autovbycoda"] in ("a", "i") and r["URN"] in ("0", "1")]
    sub_nob1 = [r for r in sub if not r["is_both1"]]

    # 1-tag-per-date deduplication (first alphabetical tag per date)
    first_tag_by_date = {}
    for r in sorted(sub, key=lambda x: (x["date"], x["tag"])):
        first_tag_by_date.setdefault(r["date"], r["tag"])
    sub_1tpd = [r for r in sub if r["tag"] == first_tag_by_date[r["date"]]]

    a_all = [r for r in sub if r["handv"] == "a"]
    i_all = [r for r in sub if r["handv"] == "i"]
    p_dep_ai = float(mannwhitneyu([r["depth"] for r in a_all], [r["depth"] for r in i_all]).pvalue)
    p_vel_ai = float(mannwhitneyu([r["abs_v"] for r in a_all], [r["abs_v"] for r in i_all]).pvalue)
    X_do, y_do, _ = build_design(sub, "m2_depth_only", "handv")
    _, _, _, _, acc_do, _ = fit_logit(X_do, y_do)
    lodo_h = lodo_depth_accuracy(sub, "handv")
    lodo_a = lodo_depth_accuracy(sub_auto, "autovbycoda")
    sub_dev = [r for r in sub if r["date"] < "2015-04-01"]
    sub_lat = [r for r in sub if r["date"] >= "2015-04-01"]
    lodo_dev = lodo_depth_accuracy(sub_dev, "handv")
    dev_a = [r for r in sub_dev if r["handv"] == "a"]
    dev_i = [r for r in sub_dev if r["handv"] == "i"]
    lat_a = [r for r in sub_lat if r["handv"] == "a"]
    lat_i = [r for r in sub_lat if r["handv"] == "i"]
    print(f"handv (URN 0/1, n={len(sub)}, a={len(a_all)}, i={len(i_all)}): med depth a={np.median([r['depth'] for r in a_all]):.1f}m vs i={np.median([r['depth'] for r in i_all]):.1f}m (MW p={p_dep_ai:.3e})")
    print(f"  Development dates (<2015-04-01, 7 dates, n={len(sub_dev)}, a={len(dev_a)}, i={len(dev_i)}): med depth a={np.median([r['depth'] for r in dev_a]):.1f}m vs i={np.median([r['depth'] for r in dev_i]):.1f}m | LODO CV={lodo_dev['pooled_acc']:.3f} (equal-date={lodo_dev['equal_date_acc']:.3f})")
    print(f"  Later already-scored dates (>=2015-04-01, 5 dates, n={len(sub_lat)}, a={len(lat_a)}, i={len(lat_i)}): med depth a={np.median([r['depth'] for r in lat_a]):.1f}m vs i={np.median([r['depth'] for r in lat_i]):.1f}m")
    print(f"  Depth-only logistic acc (12 examined dates): in-sample={acc_do:.3f} | LODO CV handv={lodo_h['pooled_acc']:.3f} (equal-date={lodo_h['equal_date_acc']:.3f}) | LODO CV autovbycoda={lodo_a['pooled_acc']:.3f} (equal-date={lodo_a['equal_date_acc']:.3f})")

    # Within-coda-type 1+1+3 depth switch (eliminates coda-type confounding!)
    c113_subsets = {}
    print("Strictly within single coda type 1+1+3 (<20m vs >=40m):")
    for lbl, rows_src in [
        ("all_113", [r for r in sub if r["codatype"] == "1+1+3"]),
        ("dev_113", [r for r in sub if r["codatype"] == "1+1+3" and r["date"] < "2015-04-01"]),
        ("later_113", [r for r in sub if r["codatype"] == "1+1+3" and r["date"] >= "2015-04-01"]),
        ("no_sw061b_113", [r for r in sub if r["codatype"] == "1+1+3" and r["tag"] != "sw061b"]),
        ("dev_no61b_113", [r for r in sub if r["codatype"] == "1+1+3" and r["date"] < "2015-04-01" and r["tag"] != "sw061b"]),
        ("urn0_113", [r for r in sub if r["codatype"] == "1+1+3" and r["URN"] == "0"]),
        ("no_both1_113", [r for r in sub_nob1 if r["codatype"] == "1+1+3"]),
    ]:
        sh = [r for r in rows_src if r["depth"] < 20.0]
        dp = [r for r in rows_src if r["depth"] >= 40.0]
        ash = sum(r["handv"] == "a" for r in sh)
        adp = sum(r["handv"] == "a" for r in dp)
        _, fp = fisher_exact([[adp, len(dp) - adp], [ash, len(sh) - ash]])
        c113_subsets[lbl] = {"sh_a": ash, "sh_n": len(sh), "sh_pct": 100.0 * ash / len(sh), "dp_a": adp, "dp_n": len(dp), "dp_pct": 100.0 * adp / len(dp), "fisher_p": float(fp)}
        print(f"  {lbl:<14}: <20m {ash:3d}/{len(sh):3d} ({100.0*ash/len(sh):5.1f}% a) -> >=40m {adp:3d}/{len(dp):3d} ({100.0*adp/len(dp):5.1f}% a) | Fisher p={fp:.3e}")

    by_t_113 = defaultdict(list)
    for r in sub:
        if r["codatype"] == "1+1+3":
            by_t_113[r["tag"]].append(r)
    within_113_tags = []
    for tag in sorted(by_t_113):
        sh = [r for r in by_t_113[tag] if r["depth"] < 20.0]
        dp = [r for r in by_t_113[tag] if r["depth"] >= 40.0]
        if len(sh) >= 5 and len(dp) >= 5:
            p_sh = 100.0 * np.mean([r["handv"] == "a" for r in sh])
            p_dp = 100.0 * np.mean([r["handv"] == "a" for r in dp])
            within_113_tags.append({"tag": tag, "name": sh[0]["name"], "sh_a": sum(r["handv"] == "a" for r in sh), "sh_n": len(sh), "sh_pct": p_sh, "dp_a": sum(r["handv"] == "a" for r in dp), "dp_n": len(dp), "dp_pct": p_dp})
    print(f"  1+1+3 within-tag (<20m -> >=40m, >=5 each): {sum(x['dp_pct'] > x['sh_pct'] for x in within_113_tags)}/{len(within_113_tags)} tags")

    # Fine depth bins + 150-400m leave-out sw091a bout 13
    bins = [(0, 10), (10, 20), (20, 40), (40, 80), (80, 150), (150, 400)]
    bin_stats = []
    for lo, hi in bins:
        s = [r for r in sub if lo <= r["depth"] < hi]
        u0 = [r for r in s if r["URN"] == "0"]
        u1 = [r for r in s if r["URN"] == "1"]
        a0 = sum(r["handv"] == "a" for r in u0)
        a1 = sum(r["handv"] == "a" for r in u1)
        _, fp = fisher_exact([[a1, len(u1) - a1], [a0, len(u0) - a0]])
        bin_stats.append({"bin": f"{lo}-{hi}m", "u0_a": a0, "u0_n": len(u0), "u0_pct": 100.0 * a0 / len(u0), "u1_a": a1, "u1_n": len(u1), "u1_pct": 100.0 * a1 / len(u1), "fisher_p": float(fp)})
    deep150_no91b13 = [r for r in sub if 150 <= r["depth"] < 400 and not (r["tag"] == "sw091a" and r["bout"] == "13")]
    d150_u0 = [r for r in deep150_no91b13 if r["URN"] == "0"]
    d150_u1 = [r for r in deep150_no91b13 if r["URN"] == "1"]
    p_150_no91b13 = float(fisher_exact([[sum(r["handv"]=="a" for r in d150_u1), sum(r["handv"]=="i" for r in d150_u1)], [sum(r["handv"]=="a" for r in d150_u0), sum(r["handv"]=="i" for r in d150_u0)]])[1])
    print(f"  150-400m Fisher p={bin_stats[-1]['fisher_p']:.5f}; excluding sw091a bout 13: p={p_150_no91b13:.4f}")

    # Descent / Ascent / Level symmetry
    phase_stats = {}
    for pname, pred in [
        ("descending", lambda r: r["signed_v"] > 0.3),
        ("ascending", lambda r: r["signed_v"] < -0.3),
        ("level", lambda r: abs(r["signed_v"]) <= 0.3),
    ]:
        ps = [r for r in sub if pred(r)]
        sh = [r for r in ps if r["depth"] < 20.0]
        dp = [r for r in ps if r["depth"] >= 40.0]
        ash = sum(r["handv"] == "a" for r in sh)
        adp = sum(r["handv"] == "a" for r in dp)
        phase_stats[pname] = {"sh_a": ash, "sh_n": len(sh), "sh_pct": 100.0 * ash / len(sh), "dp_a": adp, "dp_n": len(dp), "dp_pct": 100.0 * adp / len(dp)}

    # Within-whale transition (all, URN=0, no BOTH_1, no BOTH_1 & URN=0)
    def within_tag_summary(rows_in):
        by_t = defaultdict(list)
        for r in rows_in:
            by_t[r["tag"]].append(r)
        res = []
        for tag in sorted(by_t):
            sh = [r for r in by_t[tag] if r["depth"] < 20.0]
            dp = [r for r in by_t[tag] if r["depth"] >= 40.0]
            if len(sh) >= 5 and len(dp) >= 5:
                p_sh = 100.0 * np.mean([r["handv"] == "a" for r in sh])
                p_dp = 100.0 * np.mean([r["handv"] == "a" for r in dp])
                res.append({"tag": tag, "name": sh[0]["name"], "sh_a": sum(r["handv"]=="a" for r in sh), "sh_n": len(sh), "sh_pct": p_sh, "dp_a": sum(r["handv"]=="a" for r in dp), "dp_n": len(dp), "dp_pct": p_dp})
        return res

    within_all = within_tag_summary(all_handv)
    within_u0 = within_tag_summary([r for r in all_handv if r["URN"] == "0"])
    within_nob1 = within_tag_summary([r for r in all_handv if not r["is_both1"]])
    within_nob1_u0 = within_tag_summary([r for r in all_handv if (not r["is_both1"]) and r["URN"] == "0"])
    unique_whales_all = sorted(set(x["name"] for x in within_all))
    print(f"  Within-tag transitions (<20m -> >=40m): ALL={len(within_all)}/{len(within_all)} tags ({len(unique_whales_all)} named whales: {unique_whales_all}), URN=0={len(within_u0)}/{len(within_u0)}, no-BOTH1={len(within_nob1)}/{len(within_nob1)}, no-BOTH1+URN=0={len(within_nob1_u0)}/{len(within_nob1_u0)}")

    deep_all = [r for r in sub if r["depth"] >= 40.0]
    deep_i = [r for r in deep_all if r["handv"] == "i"]
    deep_i_counts = Counter((r["tag"], r["bout"], r["URN"]) for r in deep_i)

    # --- CHECK 2: URN CONFOUNDING & SENSITIVITY ---
    print("\n=== CHECK 2: URN CONFOUNDING, LOGISTIC MODELS & BOOTSTRAPS ===")
    foc_x = []
    for r in x_rows:
        if r["focal"] == "1" and r["urn"] in ("0", "1"):
            dep, abs_v, _ = get_kin(s06_cache, r["tag"], r["tsto"])
            if dep is not None:
                foc_x.append({**r, "depth": dep, "abs_v": abs_v})
    fx0 = [r for r in foc_x if r["urn"] == "0"]
    fx1 = [r for r in foc_x if r["urn"] == "1"]
    p_urn_dep = float(mannwhitneyu([r["depth"] for r in fx0], [r["depth"] for r in fx1]).pvalue)
    p_urn_vel = float(mannwhitneyu([r["abs_v"] for r in fx0], [r["abs_v"] for r in fx1]).pvalue)
    p_urn_dur_foc = float(mannwhitneyu([r["dur"] for r in fx0], [r["dur"] for r in fx1]).pvalue)
    print(f"All focal S82R+S06 (n={len(foc_x)}): U0 med_d={np.median([r['depth'] for r in fx0]):.1f}m, med_|v|={np.median([r['abs_v'] for r in fx0]):.3f} | U1 med_d={np.median([r['depth'] for r in fx1]):.1f}m, med_|v|={np.median([r['abs_v'] for r in fx1]):.3f} | p_d={p_urn_dep:.3e}, p_|v|={p_urn_vel:.3e}, p_dur={p_urn_dur_foc:.3e}")

    strata_out = {}
    for lbl, rows_s in [
        ("all_handv", sub),
        ("shallow_lt25m", [r for r in sub if r["depth"] < 25.0]),
        ("mid_25_100m", [r for r in sub if 25.0 <= r["depth"] < 100.0]),
        ("deep_ge100m", [r for r in sub if r["depth"] >= 100.0]),
        ("slow_lt0.4", [r for r in sub if r["abs_v"] < 0.4]),
        ("fast_ge0.8", [r for r in sub if r["abs_v"] >= 0.8]),
    ]:
        u0 = [r for r in rows_s if r["URN"] == "0"]
        u1 = [r for r in rows_s if r["URN"] == "1"]
        a0 = sum(r["handv"] == "a" for r in u0)
        a1 = sum(r["handv"] == "a" for r in u1)
        p0, p1 = 100.0 * a0 / len(u0), 100.0 * a1 / len(u1)
        _, fp = fisher_exact([[a1, len(u1) - a1], [a0, len(u0) - a0]])
        strata_out[lbl] = {"u0_a": a0, "u0_n": len(u0), "u0_pct": p0, "u1_a": a1, "u1_n": len(u1), "u1_pct": p1, "diff_pp": p1 - p0, "fisher_p": float(fp)}

    logit_out = {}
    for ycol, rows_y in [("handv", sub), ("autovbycoda", sub_auto)]:
        logit_out[ycol] = {}
        for mode in ("m1", "m2", "m3"):
            X, y, _ = build_design(rows_y, mode, ycol)
            b, se, z, pval, acc, ll = fit_logit(X, y, l2=1e-3 if mode == "m3" else 1e-4)
            entry = {"n": len(y), "acc": acc, "loglik": ll, "beta_urn": float(b[1]), "se_urn": float(se[1]), "z_urn": float(z[1]), "p_urn": float(pval[1])}
            if mode != "m1":
                entry.update({"beta_logdepth": float(b[2]), "z_logdepth": float(z[2]), "p_logdepth": float(pval[2])})
            logit_out[ycol][mode] = entry

    boot_date_m2_h = cluster_bootstrap_logit(sub, "m2", lambda r: r["date"], "handv", args.boot_reps, seed=42)
    boot_bout_m2_h = cluster_bootstrap_logit(sub, "m2", lambda r: (r["tag"], r["bout"]), "handv", args.boot_reps, seed=43)
    boot_date_m3_h = cluster_bootstrap_logit(sub, "m3", lambda r: r["date"], "handv", args.boot_reps, seed=44)
    boot_bout_m3_h = cluster_bootstrap_logit(sub, "m3", lambda r: (r["tag"], r["bout"]), "handv", args.boot_reps, seed=45)
    boot_date_m3_a = cluster_bootstrap_logit(sub_auto, "m3", lambda r: r["date"], "autovbycoda", args.boot_reps, seed=46)
    boot_bout_m3_a = cluster_bootstrap_logit(sub_auto, "m3", lambda r: (r["tag"], r["bout"]), "autovbycoda", args.boot_reps, seed=47)
    boot_date_m3_nob1 = cluster_bootstrap_logit(sub_nob1, "m3", lambda r: r["date"], "handv", args.boot_reps, seed=48)
    boot_date_m3_1tpd = cluster_bootstrap_logit(sub_1tpd, "m3", lambda r: r["date"], "handv", args.boot_reps, seed=49)

    print(f"  Date-boot M2 handv:      beta_URN={boot_date_m2_h['beta_urn_med']:+.3f} CI95={boot_date_m2_h['beta_urn_ci95']} p={boot_date_m2_h['p_boot_urn']:.3f}")
    print(f"  Bout-boot M2 handv:      beta_URN={boot_bout_m2_h['beta_urn_med']:+.3f} CI95={boot_bout_m2_h['beta_urn_ci95']} p={boot_bout_m2_h['p_boot_urn']:.3f}")
    print(f"  Date-boot M3 handv:      beta_URN={boot_date_m3_h['beta_urn_med']:+.3f} CI95={boot_date_m3_h['beta_urn_ci95']} p={boot_date_m3_h['p_boot_urn']:.3f}")
    print(f"  Bout-boot M3 handv:      beta_URN={boot_bout_m3_h['beta_urn_med']:+.3f} CI95={boot_bout_m3_h['beta_urn_ci95']} p={boot_bout_m3_h['p_boot_urn']:.3f}")
    print(f"  Date-boot M3 handv noB1: beta_URN={boot_date_m3_nob1['beta_urn_med']:+.3f} CI95={boot_date_m3_nob1['beta_urn_ci95']} p={boot_date_m3_nob1['p_boot_urn']:.3f}")
    print(f"  Date-boot M3 handv 1tpd: beta_URN={boot_date_m3_1tpd['beta_urn_med']:+.3f} CI95={boot_date_m3_1tpd['beta_urn_ci95']} p={boot_date_m3_1tpd['p_boot_urn']:.3f}")
    print(f"  Date-boot M3 autov:      beta_URN={boot_date_m3_a['beta_urn_med']:+.3f} CI95={boot_date_m3_a['beta_urn_ci95']} p={boot_date_m3_a['p_boot_urn']:.3f}")
    print(f"  Bout-boot M3 autov:      beta_URN={boot_bout_m3_a['beta_urn_med']:+.3f} CI95={boot_bout_m3_a['beta_urn_ci95']} p={boot_bout_m3_a['p_boot_urn']:.3f}")

    # Pure bout-level test
    by_bout = defaultdict(list)
    for r in sub:
        by_bout[(r["tag"], r["bout"])].append(r)
    pure_bouts = []
    for (tag, bt), rs in sorted(by_bout.items()):
        urns = set(r["URN"] for r in rs)
        if len(urns) != 1:
            continue
        pure_bouts.append({
            "tag": tag, "bout": bt, "urn": int(next(iter(urns))), "n": len(rs),
            "a_frac": float(np.mean([r["handv"] == "a" for r in rs])),
            "med_depth": float(np.median([r["depth"] for r in rs])),
        })
    pb0, pb1 = [b for b in pure_bouts if b["urn"] == 0], [b for b in pure_bouts if b["urn"] == 1]
    pb_sh0, pb_sh1 = [b for b in pb0 if b["med_depth"] < 25.0], [b for b in pb1 if b["med_depth"] < 25.0]
    pb_dp0, pb_dp1 = [b for b in pb0 if b["med_depth"] >= 25.0], [b for b in pb1 if b["med_depth"] >= 25.0]
    bout_out = {
        "n_pure_u0": len(pb0), "n_pure_u1": len(pb1),
        "unadj_p_a": float(mannwhitneyu([b["a_frac"] for b in pb0], [b["a_frac"] for b in pb1]).pvalue),
        "shallow_u0_n": len(pb_sh0), "shallow_u0_mean_a": float(np.mean([b["a_frac"] for b in pb_sh0])),
        "shallow_u1_n": len(pb_sh1), "shallow_u1_mean_a": float(np.mean([b["a_frac"] for b in pb_sh1])),
        "shallow_p_a": float(mannwhitneyu([b["a_frac"] for b in pb_sh0], [b["a_frac"] for b in pb_sh1]).pvalue),
        "deep_u0_n": len(pb_dp0), "deep_u0_mean_a": float(np.mean([b["a_frac"] for b in pb_dp0])),
        "deep_u1_n": len(pb_dp1), "deep_u1_mean_a": float(np.mean([b["a_frac"] for b in pb_dp1])),
        "deep_p_a": float(mannwhitneyu([b["a_frac"] for b in pb_dp0], [b["a_frac"] for b in pb_dp1]).pvalue),
    }

    # Duration by codatype & depth
    dur_out = {}
    for ctype in ("1+1+3", "5R1", "5R3"):
        s = [r for r in joined if r["codatype"] == ctype and r["URN"] in ("0", "1")]
        u0, u1 = [r for r in s if r["URN"] == "0"], [r for r in s if r["URN"] == "1"]
        entry = {"n0": len(u0), "med0": float(np.median([r["dur"] for r in u0])), "n1": len(u1), "med1": float(np.median([r["dur"] for r in u1])), "p_all": float(mannwhitneyu([r["dur"] for r in u0], [r["dur"] for r in u1]).pvalue)}
        for slbl, lo, hi in [("shallow", -5, 25), ("deep", 25, 500)]:
            s0 = [r for r in u0 if lo <= r["depth"] < hi]
            s1 = [r for r in u1 if lo <= r["depth"] < hi]
            if len(s0) >= 3 and len(s1) >= 3:
                entry[slbl] = {"n0": len(s0), "med0": float(np.median([r["dur"] for r in s0])), "n1": len(s1), "med1": float(np.median([r["dur"] for r in s1])), "p": float(mannwhitneyu([r["dur"] for r in s0], [r["dur"] for r in s1]).pvalue)}
        dur_out[ctype] = entry
        print(f"  Duration {ctype}: all p={entry['p_all']:.4f}" + (f" | shallow p={entry['shallow']['p']:.4f}" if "shallow" in entry else "") + (f" | deep p={entry['deep']['p']:.5f} ({entry['deep']['med0']:.4f} vs {entry['deep']['med1']:.4f}s)" if "deep" in entry else ""))

    # Next recorded non-focal coda within 5s (both from onset and strictly post-offset)
    foc_events = []
    for tag, rs in sorted(by_tag.items()):
        if tag not in s06_cache:
            continue
        rs_s = sorted(rs, key=lambda x: x["tsto"])
        for i, r in enumerate(rs_s):
            if r["focal"] != "1" or r["urn"] not in ("0", "1"):
                continue
            dep, _, _ = get_kin(s06_cache, tag, r["tsto"])
            if dep is None:
                continue
            has_onset, lag_onset, overlap_flag = 0, None, 0
            has_post, lag_post = 0, None
            end_t = r["tsto"] + r["dur"]
            for j in range(i + 1, len(rs_s)):
                dt_on = rs_s[j]["tsto"] - r["tsto"]
                if dt_on > 5.0:
                    break
                if rs_s[j]["focal"] == "0":
                    if not has_onset:
                        has_onset, lag_onset = 1, dt_on
                        if rs_s[j]["tsto"] < end_t:
                            overlap_flag = 1
                    if not has_post and rs_s[j]["tsto"] >= end_t:
                        has_post, lag_post = 1, rs_s[j]["tsto"] - end_t
            foc_events.append({"urn": int(r["urn"]), "depth": dep, "has_onset": has_onset, "lag_onset": lag_onset, "overlap": overlap_flag, "has_post": has_post, "lag_post": lag_post})

    next_nonfocal_out = {"n_onset_hits": sum(e["has_onset"] for e in foc_events), "n_overlapping_before_end": sum(e["overlap"] for e in foc_events)}
    for lbl, sub_e in [("all", foc_events), ("shallow", [e for e in foc_events if e["depth"] < 25.0]), ("deep", [e for e in foc_events if e["depth"] >= 25.0])]:
        u0, u1 = [e for e in sub_e if e["urn"] == 0], [e for e in sub_e if e["urn"] == 1]
        r0, r1 = sum(e["has_onset"] for e in u0), sum(e["has_onset"] for e in u1)
        p0, p1 = sum(e["has_post"] for e in u0), sum(e["has_post"] for e in u1)
        _, fp_on = fisher_exact([[r1, len(u1) - r1], [r0, len(u0) - r0]])
        _, fp_po = fisher_exact([[p1, len(u1) - p1], [p0, len(u0) - p0]])
        l0 = [e["lag_onset"] for e in u0 if e["lag_onset"] is not None]
        l1 = [e["lag_onset"] for e in u1 if e["lag_onset"] is not None]
        lp = float(mannwhitneyu(l0, l1).pvalue)
        next_nonfocal_out[lbl] = {"u0_on": r0, "u0_n": len(u0), "u1_on": r1, "u1_n": len(u1), "p_onset": float(fp_on), "lag_p": lp, "u0_post": p0, "u1_post": p1, "p_post": float(fp_po)}
    print(f"  Next non-focal coda (<=5s): {next_nonfocal_out['n_onset_hits']} hits ({next_nonfocal_out['n_overlapping_before_end']} start before focal end); post-offset shallow p={next_nonfocal_out['shallow']['p_post']:.3f}, deep p={next_nonfocal_out['deep']['p_post']:.3f}")

    # --- CHECK 3: SIMULTANEOUS TWO-TAG URN AGREEMENT (SPLIT BY BOTH_1 vs DISTINCT CALLS) ---
    print("\n=== CHECK 3: SIMULTANEOUS TWO-TAG URN AGREEMENT (BOTH_1 vs DISTINCT CALLS) ===")
    both1_lookup = {(a["cnum"], b["cnum"]) for _, _, a, b, _, _ in both1_pairs}
    cross_tag_out = {}
    for win in (5.0, 15.0, 60.0):
        pooled_all = Counter()
        pooled_b1 = Counter()
        pooled_dist = Counter()
        uniq_b_cnums = set()
        per_pair = {}
        for _, ta, tb, off in PAIRED_ACOUSTIC_OFFSETS[:4]:
            ra = [r for r in by_tag[ta] if r["urn"] in ("0", "1")]
            rb = [r for r in by_tag[tb] if r["urn"] in ("0", "1")]
            mat_all, mat_b1, mat_dist = Counter(), Counter(), Counter()
            for a in ra:
                best = None
                for b in rb:
                    dt_s = abs(a["tsto"] - (b["tsto"] - off))
                    if dt_s <= win and (best is None or dt_s < best[0]):
                        best = (dt_s, b)
                if best:
                    b = best[1]
                    uniq_b_cnums.add(b["cnum"])
                    key = (a["urn"], b["urn"])
                    mat_all[key] += 1
                    pooled_all[key] += 1
                    if (a["cnum"], b["cnum"]) in both1_lookup:
                        mat_b1[key] += 1
                        pooled_b1[key] += 1
                    else:
                        mat_dist[key] += 1
                        pooled_dist[key] += 1
            def summarize_mat(m):
                n00, n01, n10, n11 = m[("0", "0")], m[("0", "1")], m[("1", "0")], m[("1", "1")]
                tot = n00 + n01 + n10 + n11
                dis = n01 + n10
                return {"n": tot, "n00": n00, "n01": n01, "n10": n10, "n11": n11, "disagree": dis, "disagree_pct": 100.0 * dis / tot if tot else None, "kappa": cohen_kappa(n00, n01, n10, n11)}
            per_pair[f"{ta}/{tb}"] = {"all": summarize_mat(mat_all), "both1": summarize_mat(mat_b1), "distinct": summarize_mat(mat_dist)}
        cross_tag_out[f"win_{int(win)}s"] = {
            "all": summarize_mat(pooled_all),
            "both1": summarize_mat(pooled_b1),
            "distinct": summarize_mat(pooled_dist),
            "unique_tag_b_rows": len(uniq_b_cnums),
            "pairs": per_pair,
        }
    w15 = cross_tag_out["win_15s"]
    print(f"  Window <=15s ALL:      disagree={w15['all']['disagree']}/{w15['all']['n']} ({w15['all']['disagree_pct']:.1f}%), kappa={w15['all']['kappa']:+.3f} (unique Tag-B rows={w15['unique_tag_b_rows']})")
    print(f"  Window <=15s BOTH_1:   disagree={w15['both1']['disagree']}/{w15['both1']['n']} ({w15['both1']['disagree_pct']:.1f}%), kappa={w15['both1']['kappa']:+.3f}")
    print(f"  Window <=15s DISTINCT: disagree={w15['distinct']['disagree']}/{w15['distinct']['n']} ({w15['distinct']['disagree_pct']:.1f}%), kappa={w15['distinct']['kappa']:+.3f}")

    # --- CHECK 4: TagOnTime 1-HOUR ERRORS, #NUM!, AND AIS_Data ---
    print("\n=== CHECK 4: TagOnTime 1-HOUR ERRORS, #NUM!, AND AIS_Data ===")
    clock_audit = []
    for dt, ta, tb, off in PAIRED_ACOUSTIC_OFFSETS:
        ton_a = by_tag[ta][0]["ton_s"]
        ton_b = by_tag[tb][0]["ton_s"]
        ton_diff = (ton_a - ton_b) if (ton_a is not None and ton_b is not None) else None
        err = (ton_diff - off) if ton_diff is not None else None
        clock_audit.append({"date": dt, "pair": f"{ta}/{tb}", "acoustic_off_s": off, "ton_diff_s": ton_diff, "discrepancy_s": err})

    # Confirmed shared-coda 1-hour example (6998 vs 7284)
    c6998, c7284 = by_cnum["6998"], by_cnum["7284"]
    dici_ex = max(abs(x - y) for x, y in zip(c6998["icis"], c7284["icis"]))
    print(f"  Confirmed shared coda 6998 ({c6998['tag']} {c6998['tplus']}) vs 7284 ({c7284['tag']} {c7284['tplus']}): max |dICI|={dici_ex*1000:.3f} ms")

    num_err = Counter(r["tag"] for r in x_rows if r["tplus"] == "#NUM!")
    ais_cross = Counter((r["URN"], r["AIS_Data"]) for r in joined)
    ais_valid = [r for r in sub if r["AIS_Data"] in ("0", "1", "1*")]
    ais_out = {}
    for lbl, s in [
        ("all", ais_valid),
        ("shallow", [r for r in ais_valid if r["depth"] < 25.0]),
        ("shallow_no_sw061b", [r for r in ais_valid if r["depth"] < 25.0 and r["tag"] != "sw061b"]),
        ("deep", [r for r in ais_valid if r["depth"] >= 100.0]),
    ]:
        c0 = [r for r in s if r["AIS_Data"] == "0"]
        c1 = [r for r in s if r["AIS_Data"] in ("1", "1*")]
        a0, a1 = sum(r["handv"] == "a" for r in c0), sum(r["handv"] == "a" for r in c1)
        _, fp = fisher_exact([[a1, len(c1) - a1], [a0, len(c0) - a0]])
        ais_out[lbl] = {"a0": a0, "n0": len(c0), "p0": 100.0 * a0 / len(c0), "a1": a1, "n1": len(c1), "p1": 100.0 * a1 / len(c1), "diff_pp": 100.0 * a1 / len(c1) - 100.0 * a0 / len(c0), "fisher_p": float(fp)}
        print(f"  AIS {lbl:<18}: AIS=0 {a0}/{len(c0)} ({100.0*a0/len(c0):.1f}%) vs AIS=1 {a1}/{len(c1)} ({100.0*a1/len(c1):.1f}%) | diff={ais_out[lbl]['diff_pp']:+.1f}pp | p={fp:.3e}")

    out = clean_json({
        "inputs": {"x_tagged_rows": len(x_rows), "codasp_urn_rows": len(c_rows), "joined_with_s06": len(joined), "s58b_parity": s58b_parity, "s06_fs": fs_audit, "both1_pairs": len(both1_pairs)},
        "check1_depth_vowel": {
            "n_handv_urn01": len(sub), "depth_a_med_m": float(np.median([r["depth"] for r in a_all])),
            "depth_i_med_m": float(np.median([r["depth"] for r in i_all])), "mw_p_depth": p_dep_ai, "mw_p_abs_v": p_vel_ai,
            "depth_only_insample_acc": acc_do, "lodo_handv": lodo_h, "lodo_dev_handv": lodo_dev, "lodo_autovbycoda": lodo_a,
            "dev_dates_n": len(sub_dev), "later_dates_n": len(sub_lat),
            "within_113": c113_subsets, "within_113_tags": within_113_tags, "bins": bin_stats, "p_150_400_no_sw091a_b13": p_150_no91b13,
            "ascent_descent_symmetry": phase_stats,
            "within_whale_all": within_all, "within_whale_named_count": len(unique_whales_all),
            "within_whale_urn0": within_u0, "within_whale_no_both1": within_nob1, "within_whale_no_both1_urn0": within_nob1_u0,
            "deep_i_count": len(deep_i), "deep_total": len(deep_all), "deep_i_top": [(list(k), v) for k, v in deep_i_counts.most_common(5)],
        },
        "check2_urn_confounding": {
            "focal_n": len(foc_x), "u0_med_depth": float(np.median([r["depth"] for r in fx0])), "u1_med_depth": float(np.median([r["depth"] for r in fx1])),
            "p_depth": p_urn_dep, "u0_med_v": float(np.median([r["abs_v"] for r in fx0])), "u1_med_v": float(np.median([r["abs_v"] for r in fx1])),
            "p_v": p_urn_vel, "p_dur_all_focal": p_urn_dur_foc, "strata": strata_out, "logit": logit_out,
            "boot_date_m2_handv": boot_date_m2_h, "boot_bout_m2_handv": boot_bout_m2_h,
            "boot_date_m3_handv": boot_date_m3_h, "boot_bout_m3_handv": boot_bout_m3_h,
            "boot_date_m3_handv_no_both1": boot_date_m3_nob1, "boot_date_m3_handv_1tpd": boot_date_m3_1tpd,
            "boot_date_m3_autov": boot_date_m3_a, "boot_bout_m3_autov": boot_bout_m3_a,
            "pure_bouts": bout_out, "duration": dur_out, "next_nonfocal": next_nonfocal_out,
        },
        "check3_cross_tag_urn": cross_tag_out,
        "check4_clock_and_ais": {
            "paired_clock_audit": clock_audit,
            "shared_coda_example": {"cnum_a": "6998", "tplus_a": c6998["tplus"], "cnum_b": "7284", "tplus_b": c7284["tplus"], "max_dici_ms": dici_ex * 1000.0},
            "num_errors": dict(num_err), "urn_x_ais": {f"{k[0]}_{k[1]}": v for k, v in sorted(ais_cross.items())}, "ais_vowel": ais_out,
        },
    })
    if args.json_out:
        args.json_out.write_text(json.dumps(out, indent=2, allow_nan=False), encoding="utf-8")
        print(f"\nWrote valid JSON (allow_nan=False) to {args.json_out}")


if __name__ == "__main__":
    main()
