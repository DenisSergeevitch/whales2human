#!/usr/bin/env python3
"""Independent stdlib-only verifier for bout-menzerath-compression.

Zero imports from score.py. Reads raw CSVs directly, verifies SHA-256 digests,
recomputes primary and sensitivity estimands, bootstrap CIs, permutation
p-values, LODO ranges, and verdict, and asserts exact agreement with results.json.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
import random
import sys
from pathlib import Path
from typing import Any

EXPECTED_FILES = {
    "S19A": (
        "S19A/dswp-2014-2016-retagged-maor-2025.csv",
        "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    ),
    "S01": (
        "S01/sperm-whale-dialogues.csv",
        "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    ),
    "S782M": (
        "S782M/data_MedSpermWhales_AnalysedCodas.csv",
        "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
    ),
    "S03": (
        "S03/codasp.galapagos.20260423.csv",
        "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d",
    ),
}

HEB_MONTH = {"מרץ": 3, "מאי": 5}


def locate_data_dir(arg_dir: str | None) -> Path:
    probe = EXPECTED_FILES["S19A"][0]
    trials: list[Path] = []
    if arg_dir:
        trials.append(Path(arg_dir))
    if os.environ.get("WHALES_DATA_DIR"):
        trials.append(Path(os.environ["WHALES_DATA_DIR"]))
    trials.extend([Path("whales2human-inputs"), Path("../whales2human-inputs"), Path("../../whales2human-inputs")])
    for p in trials:
        if (p / probe).is_file():
            return p
    raise SystemExit("ERROR: external input directory not found (use --data-dir or WHALES_DATA_DIR)")


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        while True:
            buf = fh.read(65536)
            if not buf:
                break
            h.update(buf)
    return h.hexdigest()


def to_num(raw: str | None) -> float | None:
    if raw is None:
        return None
    txt = raw.strip()
    if not txt or txt.upper() in ("NA", "#N/A", "NAN"):
        return None
    try:
        v = float(txt)
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def parse_s19a_iso(txt: str) -> str:
    d, m, y = txt.strip().split("-")
    mm = HEB_MONTH[m] if m in HEB_MONTH else int(m)
    return f"{int(y):04d}-{mm:02d}-{int(d):02d}"


def parse_mdy_iso(txt: str) -> str:
    m, d, y = txt.strip().split("/")
    return f"{int(y):04d}-{int(m):02d}-{int(d):02d}"


def quantile(vals: list[float], q: float) -> float:
    pos = q * (len(vals) - 1)
    i0 = int(math.floor(pos))
    i1 = int(math.ceil(pos))
    if i0 == i1:
        return vals[i0]
    w = pos - i0
    return vals[i0] * (1.0 - w) + vals[i1] * w


def run_ols_suite(
    records: list[dict[str, Any]],
    type_key: str,
    y_key: str,
    with_ci: bool,
    with_pos: bool = False,
) -> dict[str, Any]:
    buckets: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for rec in records:
        t = str(rec[type_key]).strip()
        if t:
            buckets.setdefault((rec["date"], t), []).append(rec)

    date_sxx: dict[str, float] = {}
    date_sxy: dict[str, float] = {}
    date_rows: dict[str, list[tuple[str, str, float]]] = {}
    bout_len_map: dict[str, int] = {}
    n_codas = 0
    n_strata = 0
    p_dx: list[float] = []
    p_dz: list[float] = []
    p_dy: list[float] = []

    for (dt, tp) in sorted(buckets):
        grp = buckets[(dt, tp)]
        if len(grp) < 2:
            continue
        lx = [math.log(r["L"]) for r in grp]
        ly = [math.log(r[y_key]) for r in grp]
        mx = sum(lx) / len(lx)
        my = sum(ly) / len(ly)
        dx = [v - mx for v in lx]
        dy = [v - my for v in ly]
        sxx = sum(a * a for a in dx)
        if sxx <= 1e-12:
            continue
        sxy = sum(a * b for a, b in zip(dx, dy))
        date_sxx[dt] = date_sxx.get(dt, 0.0) + sxx
        date_sxy[dt] = date_sxy.get(dt, 0.0) + sxy
        n_strata += 1
        n_codas += len(grp)

        if with_pos:
            lz = [r["pos"] for r in grp]
            mz = sum(lz) / len(lz)
            p_dx.extend(dx)
            p_dz.extend([v - mz for v in lz])
            p_dy.extend(dy)

        for r, d_y in zip(grp, dy):
            bout_len_map[r["bid"]] = r["L"]
            date_rows.setdefault(dt, []).append((tp, r["bid"], d_y))

    dates = sorted(d for d, v in date_sxx.items() if v > 1e-12)
    tot_x = sum(date_sxx[d] for d in dates)
    tot_y = sum(date_sxy[d] for d in dates)
    bp = tot_y / tot_x
    db = [date_sxy[d] / date_sxx[d] for d in dates]
    be = sum(db) / len(dates)

    used_bouts = sorted(bout_len_map[b] for b in bout_len_map)
    out: dict[str, Any] = {
        "n_codas": n_codas,
        "n_bouts": len(bout_len_map),
        "n_strata": n_strata,
        "n_dates": len(dates),
        "median_bout_len": quantile([float(v) for v in used_bouts], 0.5),
        "max_bout_len": max(used_bouts),
        "beta_pooled": round(bp, 6),
        "beta_eq_date": round(be, 6),
        "n_dates_neg": sum(1 for v in db if v < 0),
        "n_dates_pos": sum(1 for v in db if v > 0),
    }

    if with_pos:
        sxx = sum(a * a for a in p_dx)
        szz = sum(a * a for a in p_dz)
        sxz = sum(a * b for a, b in zip(p_dx, p_dz))
        sxy = sum(a * b for a, b in zip(p_dx, p_dy))
        szy = sum(a * b for a, b in zip(p_dz, p_dy))
        det = sxx * szz - sxz * sxz
        out["pos_controlled"] = {
            "beta_len_given_pos": round((szz * sxy - sxz * szy) / det, 6),
            "beta_pos_given_len": round((-sxz * sxy + sxx * szy) / det, 6),
        }

    if not with_ci:
        return out

    # Bootstrap
    D = len(dates)
    sx_arr = [date_sxx[d] for d in dates]
    sy_arr = [date_sxy[d] for d in dates]
    rng = random.Random(20261226)
    bp_draws = []
    be_draws = []
    for _ in range(4000):
        sn = 0.0
        sd = 0.0
        se = 0.0
        for _ in range(D):
            k = rng.randrange(D)
            sn += sy_arr[k]
            sd += sx_arr[k]
            se += db[k]
        bp_draws.append(sn / sd)
        be_draws.append(se / D)
    bp_draws.sort()
    be_draws.sort()
    out["boot_ci95_pooled"] = [round(quantile(bp_draws, 0.025), 6), round(quantile(bp_draws, 0.975), 6)]
    out["boot_ci95_eq_date"] = [round(quantile(be_draws, 0.025), 6), round(quantile(be_draws, 0.975), 6)]

    # Permutation
    perm_prep = []
    for d in dates:
        rows_d = date_rows[d]
        bs = sorted({r[1] for r in rows_d})
        bmap = {b: i for i, b in enumerate(bs)}
        bvals = [math.log(bout_len_map[b]) for b in bs]
        tgrp: dict[str, list[tuple[int, float]]] = {}
        for tp, bid, dy in rows_d:
            tgrp.setdefault(tp, []).append((bmap[bid], dy))
        perm_prep.append((bvals, [tgrp[k] for k in sorted(tgrp)]))

    prng = random.Random(20261227)
    cnt_p = 0
    cnt_e = 0
    for _ in range(4000):
        px = 0.0
        py = 0.0
        es = 0.0
        en = 0
        for bvals, tlists in perm_prep:
            shuf = list(bvals)
            prng.shuffle(shuf)
            dx_d = 0.0
            dy_d = 0.0
            for grp in tlists:
                mean_x = sum(shuf[bi] for bi, _ in grp) / len(grp)
                sxx = 0.0
                sxy = 0.0
                for bi, dy in grp:
                    dd = shuf[bi] - mean_x
                    sxx += dd * dd
                    sxy += dd * dy
                if sxx > 1e-12:
                    dx_d += sxx
                    dy_d += sxy
            if dx_d > 1e-12:
                px += dx_d
                py += dy_d
                es += dy_d / dx_d
                en += 1
        if px > 1e-12 and abs(py / px) >= abs(bp) - 1e-15:
            cnt_p += 1
        if en > 0 and abs(es / en) >= abs(be) - 1e-15:
            cnt_e += 1
    out["perm_p_pooled"] = round((1 + cnt_p) / 4001, 6)
    out["perm_p_eq_date"] = round((1 + cnt_e) / 4001, 6)

    # LODO
    lp = [(d, (tot_y - date_sxy[d]) / (tot_x - date_sxx[d])) for d in dates]
    le = [(d, (sum(db) - db[i]) / (D - 1)) for i, d in enumerate(dates)]
    lo_p = min(lp, key=lambda x: x[1])
    hi_p = max(lp, key=lambda x: x[1])
    lo_e = min(le, key=lambda x: x[1])
    hi_e = max(le, key=lambda x: x[1])
    out["lodo_pooled"] = {
        "min": round(lo_p[1], 6),
        "min_drop_date": lo_p[0],
        "max": round(hi_p[1], 6),
        "max_drop_date": hi_p[0],
        "all_same_sign": (lo_p[1] < 0 and hi_p[1] < 0) or (lo_p[1] > 0 and hi_p[1] > 0),
    }
    out["lodo_eq_date"] = {
        "min": round(lo_e[1], 6),
        "min_drop_date": lo_e[0],
        "max": round(hi_e[1], 6),
        "max_drop_date": hi_e[0],
        "all_same_sign": (lo_e[1] < 0 and hi_e[1] < 0) or (lo_e[1] > 0 and hi_e[1] > 0),
    }
    return out


def make_time_bouts(rows: list[dict[str, Any]], grp_key: str, thresh: float, onset: bool, min_l: int) -> list[dict[str, Any]]:
    by_g: dict[str, list[dict[str, Any]]] = {}
    for r in rows:
        by_g.setdefault(r[grp_key], []).append(r)
    res = []
    for gk in sorted(by_g):
        seq = sorted(by_g[gk], key=lambda x: (x["tsto"], x["idx"]))
        chunks: list[list[dict[str, Any]]] = []
        cur: list[dict[str, Any]] = []
        for item in seq:
            if not cur:
                cur = [item]
            else:
                prev = cur[-1]
                gap = (item["tsto"] - prev["tsto"]) if onset else (item["tsto"] - (prev["tsto"] + prev["dur"]))
                if gap <= thresh:
                    cur.append(item)
                else:
                    chunks.append(cur)
                    cur = [item]
        if cur:
            chunks.append(cur)
        for bi, ch in enumerate(chunks):
            L = len(ch)
            if L < min_l:
                continue
            bid = f"{gk}::b{bi}"
            for pi, item in enumerate(ch):
                copy = dict(item)
                copy["bid"] = bid
                copy["L"] = L
                copy["pos"] = (pi / (L - 1) - 0.5) if L > 1 else 0.0
                res.append(copy)
    return res


def make_id_bouts(rows: list[dict[str, Any]], key_fn, min_l: int) -> list[dict[str, Any]]:
    by_k: dict[str, list[dict[str, Any]]] = {}
    for r in rows:
        by_k.setdefault(key_fn(r), []).append(r)
    res = []
    for k in sorted(by_k):
        ch = by_k[k]
        L = len(ch)
        if L < min_l:
            continue
        for pi, item in enumerate(ch):
            copy = dict(item)
            copy["bid"] = k
            copy["L"] = L
            copy["pos"] = (pi / (L - 1) - 0.5) if L > 1 else 0.0
            res.append(copy)
    return res


def assert_close(path: str, got: Any, exp: Any, diffs: list[str]) -> None:
    if isinstance(exp, dict):
        for k, v in exp.items():
            if k not in got:
                diffs.append(f"MISSING {path}.{k}")
            else:
                assert_close(f"{path}.{k}", got[k], v, diffs)
    elif isinstance(exp, list):
        if len(got) != len(exp):
            diffs.append(f"LEN {path}: got {len(got)} != exp {len(exp)}")
        else:
            for i, (g, e) in enumerate(zip(got, exp)):
                assert_close(f"{path}[{i}]", g, e, diffs)
    elif isinstance(exp, bool) or isinstance(exp, str) or exp is None:
        if got != exp:
            diffs.append(f"MISMATCH {path}: got {got!r} != exp {exp!r}")
    elif isinstance(exp, (int, float)):
        if abs(float(got) - float(exp)) > 1e-6:
            diffs.append(f"NUM {path}: got {got} != exp {exp}")
    else:
        if got != exp:
            diffs.append(f"OTHER {path}: got {got!r} != exp {exp!r}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data-dir", default=None)
    ap.add_argument("--results", default="experiments/bout-menzerath-compression/results.json")
    args = ap.parse_args()

    data_dir = locate_data_dir(args.data_dir)
    expected = json.loads(Path(args.results).read_text(encoding="utf-8"))

    # 1. Verify SHA-256
    for cid, (rel, sha) in EXPECTED_FILES.items():
        got_sha = digest(data_dir / rel)
        if got_sha != sha:
            raise SystemExit(f"FAIL: SHA-256 mismatch on {cid}: {got_sha} != {sha}")
        if expected["verified_sha256"][cid] != sha:
            raise SystemExit(f"FAIL: results.json SHA-256 mismatch on {cid}")

    # 2. Load S19A
    s19_all = []
    tag_date: dict[str, str] = {}
    with (data_dir / EXPECTED_FILES["S19A"][0]).open(newline="", encoding="utf-8-sig") as fh:
        for idx, row in enumerate(csv.DictReader(fh)):
            tag = row["Tag"].strip()
            dt = parse_s19a_iso(row["Date"])
            tag_date[tag] = dt
            nc_f = to_num(row.get("nClicks"))
            dur = to_num(row.get("Duration"))
            ts = to_num(row.get("TsTo"))
            if nc_f is None or dur is None or ts is None or dur <= 0:
                continue
            nc = int(round(nc_f))
            if nc < 2 or nc - 1 > 40:
                continue
            icis = [to_num(row.get(f"ICI{k}")) for k in range(1, nc)]
            if any(v is None or v < 0.015 for v in icis):
                continue
            clean_icis = [v for v in icis if v is not None]
            if abs(sum(clean_icis) - dur) > 0.005:
                continue
            s19_all.append(
                {
                    "idx": idx,
                    "tag": tag,
                    "tday": tag[:-1],
                    "date": dt,
                    "tsto": ts,
                    "dur": dur,
                    "mici": dur / (nc - 1),
                    "nc": nc,
                    "icis": clean_icis,
                    "focal": row.get("Focal", "").strip() in ("1", "1.0"),
                    "guy": row.get("guy_coda_type", "").strip(),
                    "dt": row.get("decision_tree_coda_type", "").strip(),
                    "nbout": row.get("Bout", "").strip(),
                    "unit": row.get("Unit", "").strip(),
                }
            )
    s19_focal = [r for r in s19_all if r["focal"]]
    # Cross-tag dedup
    by_td: dict[str, list[dict[str, Any]]] = {}
    for r in s19_focal:
        by_td.setdefault(r["tday"], []).append(r)
    drop_ct: set[int] = set()
    for grp in by_td.values():
        for i in range(len(grp)):
            for j in range(i + 1, len(grp)):
                a, b = grp[i], grp[j]
                if a["tag"] != b["tag"] and a["nc"] == b["nc"]:
                    if all(abs(x - y) <= 0.002 for x, y in zip(a["icis"], b["icis"])):
                        drop_ct.add(a["idx"])
                        drop_ct.add(b["idx"])
    s19_dedup = [r for r in s19_focal if r["idx"] not in drop_ct]

    # 3. Load S01
    s01_focal = []
    seen_s01: set[tuple[Any, ...]] = set()
    with (data_dir / EXPECTED_FILES["S01"][0]).open(newline="", encoding="utf-8-sig") as fh:
        for idx, row in enumerate(csv.DictReader(fh)):
            rec = row["REC"].strip()
            tag = rec[:6]
            if tag not in tag_date or row.get("Whale", "").strip() != "1":
                continue
            nc_f = to_num(row.get("nClicks"))
            dur = to_num(row.get("Duration"))
            ts = to_num(row.get("TsTo"))
            if nc_f is None or dur is None or ts is None or dur <= 0:
                continue
            nc = int(round(nc_f))
            if nc < 2 or nc - 1 > 28:
                continue
            icis = [to_num(row.get(f"ICI{k}")) for k in range(1, nc)]
            if any(v is None or v < 0.015 for v in icis):
                continue
            clean_icis = [v for v in icis if v is not None]
            if abs(sum(clean_icis) - dur) > 0.005:
                continue
            k = (tag, round(ts, 6), nc, tuple(round(v, 6) for v in clean_icis))
            if k in seen_s01:
                continue
            seen_s01.add(k)
            s01_focal.append(
                {
                    "idx": idx,
                    "tag": tag,
                    "rec": rec,
                    "date": tag_date[tag],
                    "tsto": ts,
                    "dur": dur,
                    "mici": dur / (nc - 1),
                    "nc": nc,
                }
            )

    # 4. Load S782M
    s78_dedup = []
    s78_allclean = []
    seen_78: set[tuple[Any, ...]] = set()
    with (data_dir / EXPECTED_FILES["S782M"][0]).open(newline="", encoding="utf-8-sig") as fh:
        for idx, row in enumerate(csv.DictReader(fh)):
            if row.get("codacontam", "").strip().lower() != "clean":
                continue
            nc_f = to_num(row.get("nclicks"))
            dur = to_num(row.get("duration"))
            if nc_f is None or dur is None or dur <= 0:
                continue
            nc = int(round(nc_f))
            if nc < 2 or nc - 1 > 9:
                continue
            icis = [to_num(row.get(f"ICI{k}")) for k in range(1, nc)]
            if any(v is None or v < 0.015 for v in icis):
                continue
            clean_icis = [v for v in icis if v is not None]
            if abs(sum(clean_icis) - dur) > 0.005:
                continue
            dt = parse_mdy_iso(row["date"])
            loc = row["loc"].strip()
            cmax = to_num(row.get("codamax"))
            obj = {
                "idx": idx,
                "date": dt,
                "loc": loc,
                "file": row.get("file", "").strip(),
                "ctype": row.get("codatype", "").strip(),
                "cmax": cmax if cmax is not None else -1.0,
                "dur": dur,
                "mici": dur / (nc - 1),
                "nc": nc,
            }
            s78_allclean.append(obj)
            k = (dt, loc, nc, tuple(round(v, 6) for v in clean_icis))
            if k in seen_78:
                continue
            seen_78.add(k)
            s78_dedup.append(obj)

    # Recompute core tables & compare against results.json
    b10 = make_time_bouts(s19_focal, "tag", 10.0, False, 2)
    b5 = make_time_bouts(s19_focal, "tag", 5.0, False, 2)
    b20 = make_time_bouts(s19_focal, "tag", 20.0, False, 2)
    b10_on = make_time_bouts(s19_focal, "tag", 10.0, True, 2)
    b10_m1 = make_time_bouts(s19_focal, "tag", 10.0, False, 1)
    bnat = make_id_bouts(s19_focal, lambda r: f"{r['tag']}::nb{r['nbout']}", 2)
    bded = make_time_bouts(s19_dedup, "tag", 10.0, False, 2)
    ball = make_time_bouts(s19_all, "tag", 10.0, False, 2)

    s01_10 = make_time_bouts(s01_focal, "tag", 10.0, False, 2)
    s01_5 = make_time_bouts(s01_focal, "tag", 5.0, False, 2)
    s01_20 = make_time_bouts(s01_focal, "tag", 20.0, False, 2)
    s01_rec = make_time_bouts(s01_focal, "rec", 10.0, False, 2)

    f78 = make_id_bouts(s78_dedup, lambda r: f"{r['date']}::{r['loc']}::{r['file']}", 2)
    f78_all = make_id_bouts(s78_allclean, lambda r: f"{r['date']}::{r['loc']}::{r['file']}", 2)
    f78_c80 = make_id_bouts([r for r in s78_dedup if r["cmax"] >= 0.80], lambda r: f"{r['date']}::{r['loc']}::{r['file']}", 2)

    recomputed = {
        "S19A_primary_duration": run_ols_suite(b10, "guy", "dur", True, True),
        "S19A_primary_mean_ici": run_ols_suite(b10, "guy", "mici", True, False),
        "S19A_sensitivities": {
            "T_bout_5s": run_ols_suite(b5, "guy", "dur", True),
            "T_bout_20s": run_ols_suite(b20, "guy", "dur", True),
            "onset_gap_10s": run_ols_suite(b10_on, "guy", "dur", True),
            "min_bout_len_1": run_ols_suite(b10_m1, "guy", "dur", True),
            "native_bout_col": run_ols_suite(bnat, "guy", "dur", True),
            "cross_tag_dedup": run_ols_suite(bded, "guy", "dur", True),
            "decision_tree_type": run_ols_suite(b10, "dt", "dur", True),
            "nClicks_stratum": run_ols_suite(b10, "nc", "dur", True),
            "all_whales_10s": run_ols_suite(ball, "guy", "dur", True),
        },
        "S01_overlap_check": {
            "primary_10s_nClicks": run_ols_suite(s01_10, "nc", "dur", True),
            "T_bout_5s_nClicks": run_ols_suite(s01_5, "nc", "dur", True),
            "T_bout_20s_nClicks": run_ols_suite(s01_20, "nc", "dur", True),
            "within_REC_10s_nClicks": run_ols_suite(s01_rec, "nc", "dur", True),
        },
        "S782M_coarse_file_proxy": {
            "primary_file_codatype": run_ols_suite(f78, "ctype", "dur", True),
            "primary_file_mean_ici": run_ols_suite(f78, "ctype", "mici", True),
            "file_nClicks": run_ols_suite(f78, "nc", "dur", True),
            "file_codamax_ge_080": run_ols_suite(f78_c80, "ctype", "dur", True),
            "file_without_dedup": run_ols_suite(f78_all, "ctype", "dur", True),
            "BAL_file_codatype": run_ols_suite([r for r in f78 if r["loc"] == "BAL"], "ctype", "dur", True),
            "HEL_file_codatype": run_ols_suite([r for r in f78 if r["loc"] == "HEL"], "ctype", "dur", True),
        },
    }

    diffs: list[str] = []
    for section, val in recomputed.items():
        assert_close(section, val, expected[section], diffs)

    # Verify verdict independently
    p19 = recomputed["S19A_primary_duration"]
    s19_sens = recomputed["S19A_sensitivities"]
    p78 = recomputed["S782M_coarse_file_proxy"]["primary_file_codatype"]
    neg19 = (
        p19["beta_pooled"] <= -0.02
        and p19["boot_ci95_pooled"][1] < 0.0
        and p19["perm_p_pooled"] < 0.05
        and p19["beta_eq_date"] < 0.0
        and s19_sens["T_bout_5s"]["beta_pooled"] < 0.0
        and s19_sens["T_bout_20s"]["beta_pooled"] < 0.0
        and s19_sens["cross_tag_dedup"]["beta_pooled"] < 0.0
        and p19["lodo_pooled"]["all_same_sign"]
    )
    pos19 = (
        p19["beta_pooled"] >= 0.02
        and p19["boot_ci95_pooled"][0] > 0.0
        and p19["perm_p_pooled"] < 0.05
        and p19["beta_eq_date"] > 0.0
        and s19_sens["T_bout_5s"]["beta_pooled"] > 0.0
        and s19_sens["T_bout_20s"]["beta_pooled"] > 0.0
        and s19_sens["cross_tag_dedup"]["beta_pooled"] > 0.0
        and p19["lodo_pooled"]["all_same_sign"]
    )
    neg78 = p78["beta_pooled"] < 0.0 and p78["boot_ci95_pooled"][1] < 0.0 and p78["perm_p_pooled"] < 0.05
    verdict = "SUPPORTED_CROSS_OCEAN" if (neg19 and neg78) else ("REVERSED" if pos19 else "HETEROGENEOUS_OR_NULL")
    if verdict != expected["verdict"]:
        diffs.append(f"VERDICT: got {verdict} != exp {expected['verdict']}")

    if diffs:
        for d in diffs[:30]:
            print(d, file=sys.stderr)
        raise SystemExit(f"FAIL: {len(diffs)} mismatches found")

    print(
        f"PASS: independent check verified 4 SHA-256 digests, all primary/sensitivity "
        f"estimands, CIs, permutation p-values, LODO ranges, and verdict={verdict}."
    )


if __name__ == "__main__":
    main()
