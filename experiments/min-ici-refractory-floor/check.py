#!/usr/bin/env python3
"""Independent stdlib-only verifier for experiments/min-ici-refractory-floor/results.json.

Zero imports from score.py. Independently re-verifies SHA-256 digests, hygiene/dedup
counts, exact E_iid order-statistic expectations (computed via bottom-up suffix sums),
direct within-date demeaned OLS, LODO, date-cluster bootstrap CIs/SEs, sign-flip
p-values, DerSimonian-Laird random-effects meta-analysis (Q, I^2, tau^2, LOCO),
all sensitivities, and the pre-registered verdict and destination.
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
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

SEED = 20261228
BOOT_DRAWS = 2000
PERM_DRAWS = 10000
TOL = 1e-11

EXPECTED_FILES = {
    "S02": ("S02/pacific_coda_data.csv", "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"),
    "S782M": ("S782M/data_MedSpermWhales_AnalysedCodas.csv", "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"),
    "S01": ("S01/DominicaCodas.csv", "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"),
    "S03": ("S03/codasp.galapagos.20260423.csv", "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"),
    "S19A": ("S19A/dswp-2014-2016-retagged-maor-2025.csv", "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"),
}

T3340_SECOND_CODANUMS = frozenset(
    list(range(135, 149))
    + [278, 279, 1029, 1030]
    + list(range(1032, 1039))
    + [2976, 3090, 3091, 3092, 3095, 3096, 5917, 6101]
)


def default_data_dir() -> Path:
    env = os.environ.get("WHALES_DATA_DIR")
    return Path(env) if env else (Path.home() / "whales2human-inputs")


def file_digest(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        while True:
            buf = fh.read(65536)
            if not buf:
                break
            h.update(buf)
    return h.hexdigest()


def second_lines_from_pairs(pairs_path: Path, table: str) -> set[int]:
    out: set[int] = set()
    with pairs_path.open(encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            if r["table"] == table:
                ct = int(r["click_twice"]) if r["click_twice"].strip() else 0
                out.add(ct if ct else max(int(r["line"]), int(r["other_line"])))
    return out


def safe_float(s: str) -> float | None:
    t = s.strip()
    if not t or t.upper() in {"NA", "#N/A", "NAN"}:
        return None
    try:
        x = float(t)
    except ValueError:
        return None
    return x if math.isfinite(x) else None


def load_tables(data_dir: Path, pairs_path: Path) -> dict[str, list[tuple[str, int, bool, int, tuple[float, ...]]]]:
    """Return cohort -> list of (date_key, year, is_coarse, n, gaps)."""
    out: dict[str, list[tuple[str, int, bool, int, tuple[float, ...]]]] = defaultdict(list)

    # S02
    seen: set[tuple[Any, ...]] = set()
    with (data_dir / EXPECTED_FILES["S02"][0]).open(encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh):
            clan = r["clan_name"].strip()
            if clan not in {"FP", "PALI", "PO", "REG", "RI", "SH", "SI"}:
                continue
            m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", r["date"].strip())
            if not m:
                continue
            try:
                dt = datetime.date(int(m[1]), int(m[2]), int(m[3]))
            except ValueError:
                continue
            try:
                n = int(float(r["nclicks"]))
            except ValueError:
                continue
            if n < 4 or n > 10:
                continue
            gs = [safe_float(r[f"ICI{j}"]) for j in range(1, n)]
            if any(g is None or g < 0.015 for g in gs):
                continue
            gt = tuple(float(g) for g in gs)  # type: ignore[arg-type]
            key = (dt.isoformat(), clan, n, tuple(round(x, 6) for x in gt))
            if key in seen:
                continue
            seen.add(key)
            coarse = (
                datetime.date(1992, 6, 1) <= dt <= datetime.date(1993, 4, 30)
                and all(abs(x * 1000.0 - 5.0 * round(x * 1000.0 / 5.0)) < 0.051 for x in gt)
            )
            out[f"S02_{clan}"].append((dt.isoformat(), dt.year, coarse, n, gt))

    # S782M
    seen.clear()
    with (data_dir / EXPECTED_FILES["S782M"][0]).open(encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh):
            loc = r["loc"].strip()
            if loc not in {"BAL", "HEL"}:
                continue
            if r["codacontam"].strip().lower() != "clean":
                continue
            try:
                cn = int(r["codanum"].strip())
                dt = datetime.date(int(r["year"]), int(r["month"]), int(r["day"]))
                n = int(float(r["nclicks"]))
            except ValueError:
                continue
            if cn in T3340_SECOND_CODANUMS or n < 4 or n > 10:
                continue
            gs = [safe_float(r[f"ICI{j}"]) for j in range(1, n)]
            if any(g is None or g < 0.015 for g in gs):
                continue
            gt = tuple(float(g) for g in gs)  # type: ignore[arg-type]
            key = (dt.isoformat(), loc, n, tuple(round(x, 6) for x in gt))
            if key in seen:
                continue
            seen.add(key)
            out[f"S782M_{loc}"].append((dt.isoformat(), dt.year, False, n, gt))

    # S01
    seen.clear()
    s01_drop = second_lines_from_pairs(pairs_path, "DominicaCodas")
    with (data_dir / EXPECTED_FILES["S01"][0]).open(encoding="utf-8-sig", newline="") as fh:
        for lineno, r in enumerate(csv.DictReader(fh), start=2):
            if lineno in s01_drop:
                continue
            clan = r["Clan"].strip()
            if clan not in {"EC1", "EC2"}:
                continue
            if r["CodaType"].strip().upper().endswith("-NOISE"):
                continue
            m = re.fullmatch(r"(\d{1,2})[/-](\d{1,2})[/-](\d{4})", r["Date"].strip())
            if not m:
                continue
            try:
                dt = datetime.date(int(m[3]), int(m[2]), int(m[1]))
                n = int(float(r["nClicks"]))
            except ValueError:
                continue
            if n < 4 or n > 10:
                continue
            gs = [safe_float(r[f"ICI{j}"]) for j in range(1, n)]
            if any(g is None or g < 0.015 for g in gs):
                continue
            gt = tuple(float(g) for g in gs)  # type: ignore[arg-type]
            key = (dt.isoformat(), clan, n, tuple(round(x, 6) for x in gt))
            if key in seen:
                continue
            seen.add(key)
            out[f"S01_{clan}"].append((dt.isoformat(), dt.year, False, n, gt))

    # S03
    seen.clear()
    with (data_dir / EXPECTED_FILES["S03"][0]).open(encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh):
            m = re.fullmatch(r"(\d{4})(\d{2})(\d{2})", r["date"].strip())
            if not m:
                continue
            try:
                dt = datetime.date(int(m[1]), int(m[2]), int(m[3]))
            except ValueError:
                continue
            gs_raw: list[float] = []
            blank = False
            ok = True
            for j in range(1, 26):
                cell = r[f"ICI{j}"].strip()
                if not cell:
                    blank = True
                    continue
                if blank:
                    ok = False
                    break
                val = safe_float(cell)
                if val is None or val <= 0.0:
                    ok = False
                    break
                gs_raw.append(val)
            if not ok:
                continue
            n = len(gs_raw) + 1
            if n < 4 or n > 10 or any(g < 0.015 for g in gs_raw):
                continue
            gt = tuple(gs_raw)
            key = (dt.isoformat(), "GAL2023", n, tuple(round(x, 6) for x in gt))
            if key in seen:
                continue
            seen.add(key)
            out["S03_GAL2023"].append((dt.isoformat(), dt.year, False, n, gt))

    # S19A
    seen.clear()
    s19a_drop = second_lines_from_pairs(pairs_path, "S19A")
    with (data_dir / EXPECTED_FILES["S19A"][0]).open(encoding="utf-8-sig", newline="") as fh:
        for lineno, r in enumerate(csv.DictReader(fh), start=2):
            if lineno in s19a_drop or r["Focal"].strip() != "1.0":
                continue
            tag = r["Tag"].strip()
            if len(tag) < 2:
                continue
            tday = tag[:-1]
            try:
                n = int(float(r["nClicks"]))
            except ValueError:
                continue
            if n < 4 or n > 10:
                continue
            gs = [safe_float(r[f"ICI{j}"]) for j in range(1, n)]
            if any(g is None or g < 0.015 for g in gs):
                continue
            gt = tuple(float(g) for g in gs)  # type: ignore[arg-type]
            key = (tday, "S19A_FOCAL", n, tuple(round(x, 6) for x in gt))
            if key in seen:
                continue
            seen.add(key)
            out["S19A_FOCAL"].append((tday, 0, False, n, gt))

    return out


def e_iid_suffix(sorted_logs: list[float], counts: list[int], ks: tuple[int, ...]) -> dict[int, float]:
    """Independent bottom-up suffix-sum computation of exact E_iid[ln(min of k)]."""
    m = sum(counts)
    inv_m = 1.0 / m
    a2 = a3 = a4 = a5 = a6 = a7 = a8 = a9 = 0.0
    q2 = q3 = q4 = q5 = q6 = q7 = q8 = q9 = 0.0
    s_above = 0
    for idx in range(len(counts) - 1, -1, -1):
        c = counts[idx]
        if not c:
            continue
        s_above += c
        p = s_above * inv_m
        lv = sorted_logs[idx]
        p2 = p * p
        p3 = p2 * p
        p4 = p3 * p
        p5 = p4 * p
        p6 = p5 * p
        p7 = p6 * p
        p8 = p7 * p
        p9 = p8 * p
        a2 += lv * (p2 - q2); q2 = p2
        a3 += lv * (p3 - q3); q3 = p3
        a4 += lv * (p4 - q4); q4 = p4
        a5 += lv * (p5 - q5); q5 = p5
        a6 += lv * (p6 - q6); q6 = p6
        a7 += lv * (p7 - q7); q7 = p7
        a8 += lv * (p8 - q8); q8 = p8
        a9 += lv * (p9 - q9); q9 = p9
    all_e = {2: a2, 3: a3, 4: a4, 5: a5, 6: a6, 7: a7, 8: a8, 9: a9}
    return {k: all_e[k] for k in ks}


def direct_fe_slope(by_date_xy: dict[str, list[tuple[float, float]]]) -> float:
    """Direct demeaned fixed-effects OLS slope across dates."""
    num = 0.0
    den = 0.0
    for pts in by_date_xy.values():
        m = len(pts)
        mx = sum(x for x, _ in pts) / m
        my = sum(y for _, y in pts) / m
        for x, y in pts:
            dx = x - mx
            num += dx * (y - my)
            den += dx * dx
    return num / den


def make_rng(tag: str) -> random.Random:
    return random.Random(int.from_bytes(hashlib.sha256(f"{SEED}:{tag}".encode()).digest()[:8], "big"))


def pct(vals: list[float], q: float) -> float:
    i = q * (len(vals) - 1)
    lo = int(math.floor(i))
    hi = min(lo + 1, len(vals) - 1)
    return vals[lo] * (1.0 - (i - lo)) + vals[hi] * (i - lo)


def check_cohort(
    rows: list[tuple[str, int, bool, int, tuple[float, ...]]],
    cid: str,
    mode: str,
    reported: dict[str, Any],
    diffs: list[float],
) -> None:
    ks = (3, 4, 5, 6, 7, 8, 9) if mode == "full" else (2, 3, 4, 5, 6, 7, 8)
    by_date: dict[str, list[tuple[int, float, tuple[float, ...]]]] = defaultdict(list)
    all_vals: set[float] = set()
    for dkey, _yr, _coarse, _n, gt in rows:
        gs = gt if mode == "full" else gt[:-1]
        by_date[dkey].append((len(gs), math.log(min(gs)), gs))
        all_vals.update(gs)

    dates = sorted(by_date)
    assert reported["n_codas"] == len(rows), f"{cid}/{mode} n_codas mismatch"
    assert reported["n_dates"] == len(dates), f"{cid}/{mode} n_dates mismatch"
    if len(rows) == 0:
        assert reported["n_eff_dates"] == 0 and reported["qualifies"] is False
        return

    uniq = sorted(all_vals)
    v2i = {v: i for i, v in enumerate(uniq)}
    logs = [math.log(v) for v in uniq]
    full_c = [0] * len(uniq)
    d_counts: list[list[tuple[int, int]]] = []
    d_w: list[float] = []
    d_sraw: list[float] = []
    d_ak: list[dict[int, float]] = []
    for d in dates:
        items = by_date[d]
        xs = [math.log(k) for k, _, _ in items]
        xm = sum(xs) / len(xs)
        wd = 0.0
        sr = 0.0
        ak: dict[int, float] = defaultdict(float)
        gc = Counter()
        for (k, lm, gs), x in zip(items, xs):
            dx = x - xm
            wd += dx * dx
            sr += dx * lm
            ak[k] += dx
            for g in gs:
                idx = v2i[g]
                gc[idx] += 1
                full_c[idx] += 1
        d_w.append(wd)
        d_sraw.append(sr)
        d_ak.append(dict(ak))
        d_counts.append(list(gc.items()))

    e_map = e_iid_suffix(logs, full_c, ks)
    for k in ks:
        diffs.append(abs(e_map[k] - reported["e_iid_by_k"][str(k)]))

    # Direct demeaned OLS on raw codas
    xy_raw = {d: [(math.log(k), lm) for k, lm, _ in by_date[d]] for d in dates}
    xy_delta = {d: [(math.log(k), lm - e_map[k]) for k, lm, _ in by_date[d]] for d in dates}
    beta_raw = direct_fe_slope(xy_raw)
    beta_delta = direct_fe_slope(xy_delta)
    diffs.append(abs(beta_raw - reported["beta_raw"]))
    diffs.append(abs(beta_delta - reported["beta_delta"]))
    diffs.append(abs((beta_raw - beta_delta) - reported["beta_null"]))

    eff = [i for i, w in enumerate(d_w) if w > 1e-15]
    assert reported["n_eff_dates"] == len(eff), f"{cid}/{mode} n_eff_dates mismatch"

    # Bootstrap
    rb = make_rng(f"boot:{mode}:{cid}")
    bd: list[float] = []
    br: list[float] = []
    for _ in range(BOOT_DRAWS):
        mult: dict[int, int] = defaultdict(int)
        for _d in range(len(dates)):
            mult[rb.randrange(len(dates))] += 1
        ws = sum(m * d_w[i] for i, m in mult.items())
        if ws <= 1e-15:
            continue
        bc = [0] * len(uniq)
        for i, m in mult.items():
            for ui, cnt in d_counts[i]:
                bc[ui] += m * cnt
        es = e_iid_suffix(logs, bc, ks)
        sr_sum = sum(m * d_sraw[i] for i, m in mult.items())
        sn_sum = sum(m * sum(a * es[k] for k, a in d_ak[i].items()) for i, m in mult.items())
        br.append(sr_sum / ws)
        bd.append((sr_sum - sn_sum) / ws)
    bd.sort()
    br.sort()
    mu_d = sum(bd) / len(bd)
    se_d = math.sqrt(sum((x - mu_d) ** 2 for x in bd) / (len(bd) - 1))
    mu_r = sum(br) / len(br)
    se_r = math.sqrt(sum((x - mu_r) ** 2 for x in br) / (len(br) - 1))
    diffs.append(abs(se_d - reported["se_delta"]))
    diffs.append(abs(se_r - reported["se_raw"]))
    diffs.append(abs(pct(bd, 0.025) - reported["ci95_delta"][0]))
    diffs.append(abs(pct(bd, 0.975) - reported["ci95_delta"][1]))
    diffs.append(abs(pct(br, 0.025) - reported["ci95_raw"][0]))
    diffs.append(abs(pct(br, 0.975) - reported["ci95_raw"][1]))

    # Sign-flip
    rp = make_rng(f"perm:{mode}:{cid}")
    d_sd = [d_sraw[i] - sum(a * e_map[k] for k, a in d_ak[i].items()) for i in eff]
    d_sr = [d_sraw[i] for i in eff]
    obs_d = abs(sum(d_sd))
    obs_r = abs(sum(d_sr))
    gd = 0
    gr = 0
    for _ in range(PERM_DRAWS):
        td = 0.0
        tr = 0.0
        for sd, sr in zip(d_sd, d_sr):
            s = 1.0 if rp.getrandbits(1) else -1.0
            td += s * sd
            tr += s * sr
        if abs(td) >= obs_d - 1e-12:
            gd += 1
        if abs(tr) >= obs_r - 1e-12:
            gr += 1
    assert abs((1 + gd) / (PERM_DRAWS + 1) - reported["p_signflip_delta"]) <= 5e-4, f"{cid}/{mode} p_signflip_delta mismatch"
    assert abs((1 + gr) / (PERM_DRAWS + 1) - reported["p_signflip_raw"]) <= 5e-4, f"{cid}/{mode} p_signflip_raw mismatch"

    # LODO
    lodo_vals: list[float] = []
    tot_w = sum(d_w)
    tot_sr = sum(d_sraw)
    for di in eff:
        lc = full_c.copy()
        for ui, cnt in d_counts[di]:
            lc[ui] -= cnt
        el = e_iid_suffix(logs, lc, ks)
        sn = sum(sum(a * el[k] for k, a in d_ak[j].items()) for j in range(len(dates)) if j != di)
        lodo_vals.append(((tot_sr - d_sraw[di]) - sn) / (tot_w - d_w[di]))
    diffs.append(abs(min(lodo_vals) - reported["lodo_delta_range"][0]))
    diffs.append(abs(max(lodo_vals) - reported["lodo_delta_range"][1]))


def check_meta(entries: list[dict[str, Any]], bk: str, sk: str, reported: dict[str, Any], diffs: list[float]) -> None:
    valid = [e for e in entries if e["qualifies"]]
    k = len(valid)
    assert reported["k"] == k
    bs = [e[bk] for e in valid]
    ss = [e[sk] for e in valid]
    ws = [1.0 / (s * s) for s in ss]
    sw = sum(ws)
    bfe = sum(w * b for w, b in zip(ws, bs)) / sw
    q = sum(w * (b - bfe) ** 2 for w, b in zip(ws, bs))
    df = k - 1
    tau2 = max(0.0, (q - df) / (sw - sum(w * w for w in ws) / sw)) if (df > 0 and q > df) else 0.0
    i2 = 100.0 * (q - df) / q if (df > 0 and q > df) else 0.0
    wre = [1.0 / (s * s + tau2) for s in ss]
    swre = sum(wre)
    bre = sum(w * b for w, b in zip(wre, bs)) / swre
    sere = 1.0 / math.sqrt(swre)
    pre = math.erfc(abs(bre / sere) / math.sqrt(2.0))
    diffs.append(abs(bfe - reported["beta_fe"]))
    diffs.append(abs(q - reported["Q"]))
    diffs.append(abs(i2 - reported["I2_pct"]))
    diffs.append(abs(tau2 - reported["tau2"]))
    diffs.append(abs(bre - reported["beta_re"]))
    diffs.append(abs(sere - reported["se_re"]))
    diffs.append(abs(pre - reported["p_re"]))
    diffs.append(abs((bre - 1.96 * sere) - reported["ci95_re"][0]))
    diffs.append(abs((bre + 1.96 * sere) - reported["ci95_re"][1]))

    locos = []
    for drop in range(k):
        sub = [valid[j] for j in range(k) if j != drop]
        sbs = [e[bk] for e in sub]
        sss = [e[sk] for e in sub]
        sws = [1.0 / (s * s) for s in sss]
        ssw = sum(sws)
        sbfe = sum(w * b for w, b in zip(sws, sbs)) / ssw
        sq = sum(w * (b - sbfe) ** 2 for w, b in zip(sws, sbs))
        sdf = len(sub) - 1
        st2 = max(0.0, (sq - sdf) / (ssw - sum(w * w for w in sws) / ssw)) if (sdf > 0 and sq > sdf) else 0.0
        swre_s = [1.0 / (s * s + st2) for s in sss]
        locos.append(sum(w * b for w, b in zip(swre_s, sbs)) / sum(swre_s))
    diffs.append(abs(min(locos) - reported["loco_range"][0]))
    diffs.append(abs(max(locos) - reported["loco_range"][1]))


def main() -> None:
    ap = argparse.ArgumentParser(description="Independent verifier for min-ici-refractory-floor.")
    ap.add_argument("--data-dir", type=Path, default=None)
    ap.add_argument("--score-json", type=Path, default=None)
    args = ap.parse_args()

    data_dir = args.data_dir if args.data_dir is not None else default_data_dir()
    score_json = args.score_json if args.score_json is not None else (Path(__file__).resolve().parent / "results.json")
    pairs_path = Path(__file__).resolve().parents[2] / "tools" / "coda-pairs.csv"

    with score_json.open(encoding="utf-8") as fh:
        res = json.load(fh)

    # 1. Verify SHA-256 digests
    for key, (rel, exp) in EXPECTED_FILES.items():
        got = file_digest(data_dir / rel)
        assert got == exp, f"SHA mismatch on disk for {key}"
        assert res["verified_sha256"][key] == exp, f"SHA mismatch in JSON for {key}"

    tables = load_tables(data_dir, pairs_path)
    diffs: list[float] = []

    # 2. Primary cohorts (full) + terminal-excluded (no_last)
    for entry in res["primary_cohorts"]:
        check_cohort(tables[entry["cohort"]], entry["cohort"], "full", entry, diffs)
    for entry in res["sensitivity_no_last"]["cohorts"]:
        check_cohort(tables[entry["cohort"]], entry["cohort"], "no_last", entry, diffs)

    # 3. S02 fine-grid and post-1993 sensitivities
    for entry in res["sensitivity_s02_fine_grid"]["cohorts"]:
        cid = entry["cohort"]
        check_cohort([r for r in tables[cid] if not r[2]], cid, "full", entry, diffs)
    for entry in res["sensitivity_s02_post1993"]["cohorts"]:
        cid = entry["cohort"]
        check_cohort([r for r in tables[cid] if r[1] > 1993], cid, "full", entry, diffs)

    # 4. S19A_FOCAL validation
    check_cohort(tables["S19A_FOCAL"], "S19A_FOCAL", "full", res["validation_s19a_focal"]["full"], diffs)
    check_cohort(tables["S19A_FOCAL"], "S19A_FOCAL", "no_last", res["validation_s19a_focal"]["no_last"], diffs)

    # 5. Meta-analyses
    check_meta(res["primary_cohorts"], "beta_delta", "se_delta", res["meta_primary_delta"], diffs)
    check_meta(res["primary_cohorts"], "beta_raw", "se_raw", res["meta_primary_raw"], diffs)
    check_meta(res["sensitivity_no_last"]["cohorts"], "beta_delta", "se_delta", res["sensitivity_no_last"]["meta_delta"], diffs)
    check_meta(res["sensitivity_no_last"]["cohorts"], "beta_raw", "se_raw", res["sensitivity_no_last"]["meta_raw"], diffs)
    s02_full = [e for e in res["primary_cohorts"] if e["cohort"].startswith("S02_")]
    check_meta(s02_full, "beta_delta", "se_delta", res["sensitivity_s02_fine_grid"]["meta_s02_full_delta"], diffs)
    check_meta(res["sensitivity_s02_fine_grid"]["cohorts"], "beta_delta", "se_delta", res["sensitivity_s02_fine_grid"]["meta_s02_fine_delta"], diffs)
    check_meta(res["sensitivity_s02_post1993"]["cohorts"], "beta_delta", "se_delta", res["sensitivity_s02_post1993"]["meta_s02_post1993_delta"], diffs)

    # 6. Verdict and destination
    mp = res["meta_primary_delta"]
    mnl = res["sensitivity_no_last"]["meta_delta"]
    s02_ok = (res["sensitivity_s02_fine_grid"]["meta_s02_full_delta"]["beta_re"] * res["sensitivity_s02_fine_grid"]["meta_s02_fine_delta"]["beta_re"]) > 0.0
    thresh = math.ceil(2 * mp["k"] / 3)
    if (
        mp["beta_re"] < 0 and mp["ci95_re"][1] < 0 and mp["p_re"] < 0.01
        and mp["n_neg"] >= thresh and mp["loco_range"][1] < 0 and mnl["beta_re"] < 0 and s02_ok
    ):
        exp_v, exp_d = "COMPRESSES_BEYOND_IID", "theories/current/min-ici-refractory-floor.md"
    elif (
        mp["beta_re"] > 0 and mp["ci95_re"][0] > 0 and mp["p_re"] < 0.01
        and mp["n_pos"] >= thresh and mp["loco_range"][0] > 0 and mnl["beta_re"] > 0 and s02_ok
    ):
        exp_v, exp_d = "REFRACTORY_FLOOR_ABOVE_IID", "theories/current/min-ici-refractory-floor.md"
    else:
        exp_v, exp_d = "HETEROGENEOUS_OR_NULL", "theories/failed/min-ici-refractory-floor.md"

    assert res["verdict"] == exp_v, f"Verdict mismatch: {res['verdict']} vs {exp_v}"
    assert res["destination"] == exp_d, f"Destination mismatch: {res['destination']} vs {exp_d}"

    max_diff = max(diffs)
    assert max_diff < TOL, f"Numeric mismatch exceeded tolerance: max_diff={max_diff:.3e}"
    print(f"CHECK_PASS max_diff={max_diff:.3e} verdict={exp_v} destination={exp_d}")


if __name__ == "__main__":
    main()
