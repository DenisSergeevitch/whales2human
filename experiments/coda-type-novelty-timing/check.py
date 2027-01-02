#!/usr/bin/env python3
"""Independent stdlib-only verifier for experiments/coda-type-novelty-timing/results.json.

Zero imports from score.py. Independently reads raw S19A, S782M, and tools/coda-pairs.csv,
recomputes every count, point estimate, bootstrap 95% CI, permutation p-value, LODO range,
per-type estimate, and pre-registered verdict, and compares against results.json.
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
import sys
from collections import defaultdict
from pathlib import Path

EXPECTED_SHA_S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
EXPECTED_SHA_S782M = "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"

INVALID_LABELS = {"", "NA", "N/A", "#N/A", "UNK", "UNKNOWN", "NOISE", "UNCLASSIFIED"}
HEB_MONTH = {"מרץ": 3, "מאי": 5}
T3340_DROPS = frozenset(
    list(range(135, 149))
    + [278, 279, 1029, 1030]
    + list(range(1032, 1039))
    + [2976, 3090, 3091, 3092, 3095, 3096, 5917, 6101]
)

SEED = 20261228
BOOT_B = 2000
PERM_P = 2000
TOL = 1e-11


def file_sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        while True:
            buf = fh.read(65536)
            if not buf:
                break
            h.update(buf)
    return h.hexdigest()


def to_float(x: str | None) -> float | None:
    if x is None:
        return None
    s = x.strip()
    if not s:
        return None
    try:
        v = float(s)
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def norm_dom_date(raw: str | None) -> str | None:
    if not raw:
        return None
    toks = raw.strip().replace("/", "-").split("-")
    if len(toks) != 3:
        return None
    try:
        d = int(toks[0])
        m = HEB_MONTH[toks[1].strip()] if toks[1].strip() in HEB_MONTH else int(toks[1])
        y = int(toks[2])
        return datetime.date(y, m, d).isoformat()
    except Exception:
        return None


def norm_med_date(r: dict[str, str]) -> str | None:
    try:
        return datetime.date(
            int(float(r["year"].strip())),
            int(float(r["month"].strip())),
            int(float(r["day"].strip())),
        ).isoformat()
    except Exception:
        return None


def read_coda_pairs_excludes(pairs_path: Path) -> set[int]:
    excludes: set[int] = set()
    with pairs_path.open("r", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            if row.get("table", "").strip() != "S19A":
                continue
            l1 = int(row["line"])
            l2 = int(row["other_line"])
            ct = int(row["click_twice"]) if row.get("click_twice", "").strip() else 0
            excludes.add(ct if ct != 0 else (l1 if l1 > l2 else l2))
    return excludes


def read_coda_pairs_dual_focal(csv_path: Path, pairs_path: Path) -> tuple[set[int], int]:
    focals: set[int] = set()
    with csv_path.open("r", encoding="utf-8-sig", newline="") as fh:
        for lineno, r in enumerate(csv.DictReader(fh), start=2):
            if to_float(r.get("Focal")) == 1.0:
                focals.add(lineno)
    both: set[int] = set()
    npairs = 0
    with pairs_path.open("r", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            if row.get("table", "").strip() != "S19A":
                continue
            l1 = int(row["line"])
            l2 = int(row["other_line"])
            if l1 in focals and l2 in focals:
                npairs += 1
                both.add(l1)
                both.add(l2)
    return both, npairs


def read_s19a(
    csv_path: Path, pairs_path: Path, drop_both_dual_focal: bool = False
) -> tuple[list[dict], dict[str, int]]:
    assert file_sha256(csv_path) == EXPECTED_SHA_S19A, "S19A SHA-256 mismatch"
    drop_lines = read_coda_pairs_excludes(pairs_path)
    stats: dict[str, int] = defaultdict(int)
    if drop_both_dual_focal:
        dual_lines, npairs = read_coda_pairs_dual_focal(csv_path, pairs_path)
        stats["n_dual_focal_pairs"] = npairs
        drop_lines = drop_lines | dual_lines
    raw_items: list[dict] = []

    with csv_path.open("r", encoding="utf-8-sig", newline="") as fh:
        for lineno, r in enumerate(csv.DictReader(fh), start=2):
            stats["total_rows"] += 1
            if to_float(r.get("Focal")) != 1.0:
                stats["drop_non_focal"] += 1
                continue
            if lineno in drop_lines:
                stats["drop_coda_pairs_multitag"] += 1
                continue
            iso = norm_dom_date(r.get("Date"))
            if iso is None:
                stats["drop_bad_date"] += 1
                continue
            tag = (r.get("Tag") or "").strip()
            if not tag:
                stats["drop_missing_tag"] += 1
                continue
            tsto = to_float(r.get("TsTo"))
            if tsto is None:
                stats["drop_bad_tsto"] += 1
                continue
            nc_v = to_float(r.get("nClicks"))
            if nc_v is None or int(nc_v) < 3 or int(nc_v) > 41:
                stats["drop_bad_nclicks"] += 1
                continue
            nc = int(nc_v)
            lbl = (r.get("guy_coda_type") or "").strip()
            if lbl.upper() in INVALID_LABELS:
                stats["drop_bad_type"] += 1
                continue
            gaps = [to_float(r.get(f"ICI{j}")) for j in range(1, nc)]
            if any(g is None or g <= 0.0 for g in gaps):
                stats["drop_bad_ici"] += 1
                continue
            gaps_f = [float(g) for g in gaps]  # type: ignore[arg-type]
            dur = sum(gaps_f)
            if dur <= 0.0:
                stats["drop_bad_ici"] += 1
                continue
            raw_items.append({
                "line": lineno,
                "date": iso,
                "unit": tag,
                "tsto": tsto,
                "nc": nc,
                "ctype": lbl,
                "gaps": gaps_f,
                "ln_dur": math.log(dur),
                "rel": [g / dur for g in gaps_f],
            })

    grouped: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for item in raw_items:
        grouped[(item["date"], item["unit"])].append(item)

    out: list[dict] = []
    n_bouts = 0
    for k in sorted(grouped):
        ordered = sorted(grouped[k], key=lambda x: (x["tsto"], x["line"]))
        clean: list[dict] = []
        for item in ordered:
            dup = False
            for prev in reversed(clean):
                if item["tsto"] - prev["tsto"] > 1.0:
                    break
                if prev["nc"] == item["nc"] and all(
                    abs(a - b) <= 0.002 for a, b in zip(prev["gaps"], item["gaps"])
                ):
                    dup = True
                    break
            if dup:
                stats["drop_single_tag_dup"] += 1
                continue
            clean.append(item)

        prev_t = None
        prev_c = None
        pos = 0
        for item in clean:
            if prev_t is None or (item["tsto"] - prev_t) > 10.0:
                n_bouts += 1
                pos = 0
                prev_c = None
            else:
                pos += 1
            item["pos"] = pos
            item["first"] = pos == 0
            item["sw"] = (pos >= 1) and (item["ctype"] != prev_c)
            item["nov"] = (pos == 0) or (item["ctype"] != prev_c)
            item["rep"] = (pos >= 1) and (item["ctype"] == prev_c)
            prev_t = item["tsto"]
            prev_c = item["ctype"]
            out.append(item)

    stats["kept_rows"] = len(out)
    stats["n_bouts"] = n_bouts
    stats["n_dates"] = len({x["date"] for x in out})
    stats["n_tags"] = len({x["unit"] for x in out})
    return out, dict(stats)


def read_s782m(
    csv_path: Path,
    loc_only: str | None = None,
    min_cmax: float | None = None,
    use_t3340: bool = False,
) -> tuple[list[dict], dict[str, int]]:
    assert file_sha256(csv_path) == EXPECTED_SHA_S782M, "S782M SHA-256 mismatch"
    stats: dict[str, int] = defaultdict(int)
    raw_items: list[dict] = []

    with csv_path.open("r", encoding="utf-8-sig", newline="") as fh:
        for lineno, r in enumerate(csv.DictReader(fh), start=2):
            stats["total_rows"] += 1
            if (r.get("codacontam") or "").strip().lower() != "clean":
                stats["drop_contam"] += 1
                continue
            iso = norm_med_date(r)
            if iso is None:
                stats["drop_bad_date"] += 1
                continue
            loc = (r.get("loc") or "").strip().upper()
            if loc not in {"BAL", "HEL"}:
                stats["drop_bad_loc"] += 1
                continue
            if loc_only is not None and loc != loc_only:
                stats["drop_loc_filter"] += 1
                continue
            cmax = to_float(r.get("codamax"))
            if min_cmax is not None and (cmax is None or cmax < min_cmax):
                stats["drop_codamax"] += 1
                continue
            fid = (r.get("file") or "").strip()
            if not fid:
                stats["drop_missing_file"] += 1
                continue
            cnum_v = to_float(r.get("codanum"))
            if cnum_v is None:
                stats["drop_bad_codanum"] += 1
                continue
            cnum = int(cnum_v)
            if use_t3340 and cnum in T3340_DROPS:
                stats["drop_t3340_dup"] += 1
                continue
            nc_v = to_float(r.get("nclicks"))
            if nc_v is None or int(nc_v) < 3 or int(nc_v) > 10:
                stats["drop_bad_nclicks"] += 1
                continue
            nc = int(nc_v)
            lbl = (r.get("codatype") or "").strip()
            if lbl.upper() in INVALID_LABELS:
                stats["drop_bad_type"] += 1
                continue
            gaps = [to_float(r.get(f"ICI{j}")) for j in range(1, nc)]
            if any(g is None or g <= 0.0 for g in gaps):
                stats["drop_bad_ici"] += 1
                continue
            gaps_f = [float(g) for g in gaps]  # type: ignore[arg-type]
            dur = sum(gaps_f)
            if dur <= 0.0:
                stats["drop_bad_ici"] += 1
                continue
            raw_items.append({
                "line": lineno,
                "date": iso,
                "unit": f"{loc}:{fid}",
                "cnum": cnum,
                "nc": nc,
                "ctype": lbl,
                "gaps": gaps_f,
                "ln_dur": math.log(dur),
                "rel": [g / dur for g in gaps_f],
            })

    grouped: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for item in raw_items:
        grouped[(item["date"], item["unit"])].append(item)

    out: list[dict] = []
    n_files = 0
    for k in sorted(grouped):
        ordered = sorted(grouped[k], key=lambda x: (x["cnum"], x["line"]))
        seen: set[tuple[int, tuple[int, ...]]] = set()
        clean: list[dict] = []
        for item in ordered:
            sig = (item["nc"], tuple(round(g * 1_000_000) for g in item["gaps"]))
            if sig in seen:
                stats["drop_exact_dup"] += 1
                continue
            seen.add(sig)
            clean.append(item)
        if not clean:
            continue
        n_files += 1
        prev_c = None
        for pos, item in enumerate(clean):
            item["pos"] = pos
            item["first"] = pos == 0
            item["sw"] = (pos >= 1) and (item["ctype"] != prev_c)
            item["nov"] = (pos == 0) or (item["ctype"] != prev_c)
            item["rep"] = (pos >= 1) and (item["ctype"] == prev_c)
            prev_c = item["ctype"]
            out.append(item)

    stats["kept_rows"] = len(out)
    stats["n_files"] = n_files
    stats["n_dates"] = len({x["date"] for x in out})
    return out, dict(stats)


def seed_for(label: str) -> int:
    return int.from_bytes(hashlib.sha256(f"{SEED}:{label}".encode("utf-8")).digest()[:8], "big")


def quant(arr: list[float], q: float) -> float:
    s = sorted(arr)
    idx = q * (len(s) - 1)
    lo = int(math.floor(idx))
    hi = int(math.ceil(idx))
    if lo == hi:
        return s[lo]
    return s[lo] + (idx - lo) * (s[hi] - s[lo])


def ols2(x1x1: float, x1x2: float, x2x2: float, x1y: float, x2y: float) -> tuple[float | None, float | None]:
    d = x1x1 * x2x2 - x1x2 * x1x2
    if d <= 1e-12:
        return None, None
    return (x2x2 * x1y - x1x2 * x2y) / d, (x1x1 * x2y - x1x2 * x1y) / d


def compute_cell(
    rows: list[dict],
    dkey: str,
    contrast: str,
    outcome: str,
    centroid_mode: str = "contrast_specific",
) -> dict:
    full_ctrs: dict[tuple, list[float]] = {}
    if outcome == "rhythm_dev" and centroid_mode == "full_stratum":
        all_b: dict[tuple, list[dict]] = defaultdict(list)
        for r in rows:
            all_b[(r["date"], r["unit"], r["ctype"], r["nc"])].append(r)
        for sk, rs in all_b.items():
            m = len(rs[0]["rel"])
            full_ctrs[sk] = [sum(r["rel"][j] for r in rs) / len(rs) for j in range(m)]

    buckets: dict[tuple, list[tuple[int, dict]]] = defaultdict(list)
    for r in rows:
        if contrast == "A1_switch_in_within":
            if r["sw"]:
                grp = 1
            elif r["rep"]:
                grp = 0
            else:
                continue
        elif contrast == "A2_novel_all":
            if r["nov"]:
                grp = 1
            elif r["rep"]:
                grp = 0
            else:
                continue
        elif contrast == "A3_first_in_bout":
            if r["first"]:
                grp = 1
            elif r["rep"]:
                grp = 0
            else:
                continue
        else:
            raise ValueError(contrast)

        key = (r["date"], r["unit"], r["ctype"]) if outcome == "tempo" else (r["date"], r["unit"], r["ctype"], r["nc"])
        buckets[key].append((grp, r))

    strata = []
    for k in sorted(buckets):
        items = buckets[k]
        n1 = sum(1 for g, _ in items if g == 1)
        n0 = len(items) - n1
        if n1 < 1 or n0 < 1:
            continue
        if outcome == "rhythm_dev" and len(items) < 3:
            continue
        if outcome == "tempo":
            vals = [r["ln_dur"] for _, r in items]
        else:
            m = len(items[0][1]["rel"])
            if centroid_mode == "full_stratum":
                ctr = full_ctrs[k]
            else:
                ctr = [sum(r["rel"][j] for _, r in items) / len(items) for j in range(m)]
            vals = [math.sqrt(sum((r["rel"][j] - ctr[j]) ** 2 for j in range(m))) for _, r in items]

        n = len(items)
        lp = [math.log1p(r["pos"]) for _, r in items]
        linp = [float(r["pos"]) for _, r in items]
        my = sum(vals) / n
        mlp = sum(lp) / n
        mlinp = sum(linp) / n
        yc = [v - my for v in vals]
        lpc = [v - mlp for v in lp]
        linpc = [v - mlinp for v in linp]
        w = n1 * n0 / n
        m1 = sum(v for (g, _), v in zip(items, vals) if g == 1) / n1
        m0 = sum(v for (g, _), v in zip(items, vals) if g == 0) / n0
        strata.append({
            "date": k[0],
            "ctype": k[2],
            "n": n,
            "n1": n1,
            "n0": n0,
            "w": w,
            "diff": m1 - m0,
            "yc": yc,
            "lpc": lpc,
            "siy": sum(v for (g, _), v in zip(items, yc) if g == 1),
            "sig": sum(v for (g, _), v in zip(items, lpc) if g == 1),
            "sgg": sum(v * v for v in lpc),
            "sgy": sum(a * b for a, b in zip(lpc, yc)),
            "sig_l": sum(v for (g, _), v in zip(items, linpc) if g == 1),
            "sgg_l": sum(v * v for v in linpc),
            "sgy_l": sum(a * b for a, b in zip(linpc, yc)),
        })

    by_d: dict[str, dict[str, float]] = {}
    for s in strata:
        dd = by_d.setdefault(s["date"], {k: 0.0 for k in ("w", "wd", "siy", "sig", "sgg", "sgy", "sig_l", "sgg_l", "sgy_l")})
        dd["w"] += s["w"]
        dd["wd"] += s["w"] * s["diff"]
        for f in ("siy", "sig", "sgg", "sgy", "sig_l", "sgg_l", "sgy_l"):
            dd[f] += s[f]

    dkeys = sorted(by_d)
    dvals = [by_d[d] for d in dkeys]
    nd = len(dvals)
    tw = sum(x["w"] for x in dvals)
    twd = sum(x["wd"] for x in dvals)
    cmh = twd / tw
    dcmhs = [x["wd"] / x["w"] for x in dvals]
    eq_d = sum(dcmhs) / nd

    tsiy = sum(x["siy"] for x in dvals)
    tsig = sum(x["sig"] for x in dvals)
    tsgg = sum(x["sgg"] for x in dvals)
    tsgy = sum(x["sgy"] for x in dvals)
    blog, bpos = ols2(tw, tsig, tsgg, tsiy, tsgy)

    blin, bpos_l = ols2(
        tw,
        sum(x["sig_l"] for x in dvals),
        sum(x["sgg_l"] for x in dvals),
        tsiy,
        sum(x["sgy_l"] for x in dvals),
    )

    lodo_c = [(twd - x["wd"]) / (tw - x["w"]) for x in dvals]
    lodo_b = []
    for x in dvals:
        b, _ = ols2(tw - x["w"], tsig - x["sig"], tsgg - x["sgg"], tsiy - x["siy"], tsgy - x["sgy"])
        if b is not None:
            lodo_b.append(b)

    spfx = (
        f"{dkey}:{contrast}:{outcome}"
        if centroid_mode == "contrast_specific"
        else f"{dkey}:{contrast}:{outcome}:{centroid_mode}"
    )

    rb = random.Random(seed_for(f"{spfx}:boot"))
    bc, be, bb = [], [], []
    for _ in range(BOOT_B):
        sw = swd = seq = ssiy = ssig = ssgg = ssgy = 0.0
        for _ in range(nd):
            i = rb.randrange(nd)
            x = dvals[i]
            sw += x["w"]
            swd += x["wd"]
            seq += dcmhs[i]
            ssiy += x["siy"]
            ssig += x["sig"]
            ssgg += x["sgg"]
            ssgy += x["sgy"]
        bc.append(swd / sw)
        be.append(seq / nd)
        b_hat, _ = ols2(sw, ssig, ssgg, ssiy, ssgy)
        if b_hat is not None:
            bb.append(b_hat)

    rp = random.Random(seed_for(f"{spfx}:perm"))
    gc = gb = vb = 0
    for _ in range(PERM_P):
        psiy = psig = 0.0
        for s in strata:
            n, n1, yc, lpc = s["n"], s["n1"], s["yc"], s["lpc"]
            if n1 <= n - n1:
                for i in rp.sample(range(n), n1):
                    psiy += yc[i]
                    psig += lpc[i]
            else:
                for i in rp.sample(range(n), n - n1):
                    psiy -= yc[i]
                    psig -= lpc[i]
        if abs(psiy / tw) >= abs(cmh) - 1e-15:
            gc += 1
        if blog is not None:
            pb, _ = ols2(tw, psig, tsgg, psiy, tsgy)
            if pb is not None:
                vb += 1
                if abs(pb) >= abs(blog) - 1e-15:
                    gb += 1

    # Per-type
    by_t: dict[str, list[dict]] = defaultdict(list)
    for s in strata:
        by_t[s["ctype"]].append(s)
    pt = []
    for ct in sorted(by_t):
        arr = by_t[ct]
        td = len({x["date"] for x in arr})
        n1t = sum(x["n1"] for x in arr)
        n0t = sum(x["n0"] for x in arr)
        if td >= 2 and (n1t + n0t) >= 10:
            pt.append({
                "coda_type": ct,
                "n_dates": td,
                "n_strata": len(arr),
                "n_novel": n1t,
                "n_repeat": n0t,
                "n_tokens": n1t + n0t,
                "cmh": sum(x["w"] * x["diff"] for x in arr) / sum(x["w"] for x in arr),
            })
    pt.sort(key=lambda x: (-x["n_tokens"], x["coda_type"]))

    return {
        "n_dates": nd,
        "n_strata": len(strata),
        "n_novel": sum(s["n1"] for s in strata),
        "n_repeat": sum(s["n0"] for s in strata),
        "n_tokens": sum(s["n"] for s in strata),
        "cmh": {
            "estimate": cmh,
            "ci95": [quant(bc, 0.025), quant(bc, 0.975)],
            "perm_p": (1 + gc) / (PERM_P + 1),
            "lodo_range": [min(lodo_c), max(lodo_c)],
            "lodo_sign_stable": (min(lodo_c) > 0.0) if cmh > 0 else (max(lodo_c) < 0.0),
        },
        "eq_date": {
            "estimate": eq_d,
            "ci95": [quant(be, 0.025), quant(be, 0.975)],
        },
        "pos_ols_log": {
            "beta_novel": blog,
            "beta_pos": bpos,
            "ci95": [quant(bb, 0.025), quant(bb, 0.975)] if bb else None,
            "perm_p": ((1 + gb) / (vb + 1)) if (blog is not None and vb > 0) else None,
            "lodo_range": [min(lodo_b), max(lodo_b)] if lodo_b else None,
            "lodo_sign_stable": ((min(lodo_b) > 0.0) if blog > 0 else (max(lodo_b) < 0.0)) if (lodo_b and blog) else None,
        },
        "pos_ols_lin": {
            "beta_novel": blin,
            "beta_pos": bpos_l,
        },
        "per_type": pt,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data-dir", help="Directory containing S19A/ and S782M/")
    ap.add_argument(
        "--results-json",
        default=str(Path(__file__).resolve().with_name("results.json")),
        help="Path to results.json to verify",
    )
    args = ap.parse_args()

    repo_root = Path(__file__).resolve().parents[2]
    if args.data_dir:
        base = Path(args.data_dir)
    elif os.environ.get("WHALES2HUMAN_INPUTS"):
        base = Path(os.environ["WHALES2HUMAN_INPUTS"])
    else:
        base = Path.home() / "whales2human-inputs"

    s19a_p = base / "S19A" / "dswp-2014-2016-retagged-maor-2025.csv"
    s782m_p = base / "S782M" / "data_MedSpermWhales_AnalysedCodas.csv"
    pairs_p = repo_root / "tools" / "coda-pairs.csv"

    ref = json.loads(Path(args.results_json).read_text(encoding="utf-8"))
    max_diff = 0.0

    def chk_num(a: float | None, b: float | None, ctx: str) -> None:
        nonlocal max_diff
        if a is None or b is None:
            assert a is None and b is None, f"None mismatch at {ctx}: {a} vs {b}"
            return
        diff = abs(a - b)
        if diff > max_diff:
            max_diff = diff
        assert diff <= TOL, f"Value mismatch at {ctx}: {a} vs {b} (diff={diff})"

    def chk_cell(got: dict, exp: dict, ctx: str) -> None:
        for ik in ("n_dates", "n_strata", "n_novel", "n_repeat", "n_tokens"):
            assert got[ik] == exp[ik], f"Int mismatch {ctx}.{ik}: {got[ik]} vs {exp[ik]}"
        chk_num(got["cmh"]["estimate"], exp["cmh"]["estimate"], f"{ctx}.cmh.est")
        chk_num(got["cmh"]["ci95"][0], exp["cmh"]["ci95"][0], f"{ctx}.cmh.ci0")
        chk_num(got["cmh"]["ci95"][1], exp["cmh"]["ci95"][1], f"{ctx}.cmh.ci1")
        chk_num(got["cmh"]["perm_p"], exp["cmh"]["perm_p"], f"{ctx}.cmh.p")
        chk_num(got["cmh"]["lodo_range"][0], exp["cmh"]["lodo_range"][0], f"{ctx}.cmh.lodo0")
        chk_num(got["cmh"]["lodo_range"][1], exp["cmh"]["lodo_range"][1], f"{ctx}.cmh.lodo1")
        assert got["cmh"]["lodo_sign_stable"] == exp["cmh"]["lodo_sign_stable"], f"{ctx}.cmh.lodo_stable"

        chk_num(got["eq_date"]["estimate"], exp["eq_date"]["estimate"], f"{ctx}.eq.est")
        chk_num(got["eq_date"]["ci95"][0], exp["eq_date"]["ci95"][0], f"{ctx}.eq.ci0")
        chk_num(got["eq_date"]["ci95"][1], exp["eq_date"]["ci95"][1], f"{ctx}.eq.ci1")

        chk_num(got["pos_ols_log"]["beta_novel"], exp["pos_ols_log"]["beta_novel"], f"{ctx}.ols.bn")
        chk_num(got["pos_ols_log"]["beta_pos"], exp["pos_ols_log"]["beta_pos"], f"{ctx}.ols.bp")
        chk_num(got["pos_ols_log"]["ci95"][0], exp["pos_ols_log"]["ci95"][0], f"{ctx}.ols.ci0")
        chk_num(got["pos_ols_log"]["ci95"][1], exp["pos_ols_log"]["ci95"][1], f"{ctx}.ols.ci1")
        chk_num(got["pos_ols_log"]["perm_p"], exp["pos_ols_log"]["perm_p"], f"{ctx}.ols.p")
        chk_num(got["pos_ols_log"]["lodo_range"][0], exp["pos_ols_log"]["lodo_range"][0], f"{ctx}.ols.lodo0")
        chk_num(got["pos_ols_log"]["lodo_range"][1], exp["pos_ols_log"]["lodo_range"][1], f"{ctx}.ols.lodo1")
        assert got["pos_ols_log"]["lodo_sign_stable"] == exp["pos_ols_log"]["lodo_sign_stable"], f"{ctx}.ols.lodo_stable"

        chk_num(got["pos_ols_lin"]["beta_novel"], exp["pos_ols_lin"]["beta_novel"], f"{ctx}.lin.bn")
        chk_num(got["pos_ols_lin"]["beta_pos"], exp["pos_ols_lin"]["beta_pos"], f"{ctx}.lin.bp")

        exp_pt = exp["per_type"]["types"]
        assert len(got["per_type"]) == len(exp_pt), f"{ctx}.per_type len"
        for g_t, e_t in zip(got["per_type"], exp_pt):
            assert g_t["coda_type"] == e_t["coda_type"], f"{ctx}.pt.type"
            assert g_t["n_tokens"] == e_t["n_tokens"], f"{ctx}.pt.n"
            chk_num(g_t["cmh"], e_t["cmh"], f"{ctx}.pt.{g_t['coda_type']}")

    datasets = {
        "S19A": read_s19a(s19a_p, pairs_p),
        "S782M_ALL": read_s782m(s782m_p),
        "S782M_BAL": read_s782m(s782m_p, loc_only="BAL"),
        "S782M_HEL": read_s782m(s782m_p, loc_only="HEL"),
        "S782M_CODAMAX80": read_s782m(s782m_p, min_cmax=0.80),
        "S782M_T3340": read_s782m(s782m_p, use_t3340=True),
    }

    recomputed: dict[str, dict] = {}
    for dkey, (rows, counts) in datasets.items():
        assert counts == ref["counts"][dkey], f"Counts mismatch for {dkey}: {counts} vs {ref['counts'][dkey]}"
        recomputed[dkey] = {}
        for contrast in ("A1_switch_in_within", "A2_novel_all", "A3_first_in_bout"):
            recomputed[dkey][contrast] = {}
            for outcome in ("tempo", "rhythm_dev"):
                got = compute_cell(rows, dkey, contrast, outcome, centroid_mode="contrast_specific")
                exp = ref["results"][dkey][contrast][outcome]
                recomputed[dkey][contrast][outcome] = got
                chk_cell(got, exp, f"{dkey}.{contrast}.{outcome}")

    # Independently verify decision rules
    def ci_nonzero(ci: list[float], sgn: int) -> bool:
        return ci[0] > 0.0 if sgn > 0 else ci[1] < 0.0

    def eval_gates(table: dict[str, dict], outcome: str) -> dict[str, bool]:
        s19 = table["S19A"]["A1_switch_in_within"][outcome]
        s78 = table["S782M_ALL"]["A1_switch_in_within"][outcome]
        c80 = table["S782M_CODAMAX80"]["A1_switch_in_within"][outcome]
        bal = table["S782M_BAL"]["A1_switch_in_within"][outcome]
        hel = table["S782M_HEL"]["A1_switch_in_within"][outcome]
        e1, e2 = s19["cmh"]["estimate"], s78["cmh"]["estimate"]
        same = (e1 > 0 and e2 > 0) or (e1 < 0 and e2 < 0)
        sgn = 1 if (same and e1 > 0) else (-1 if same else 0)
        c2 = same and ci_nonzero(s19["cmh"]["ci95"], sgn) and ci_nonzero(s78["cmh"]["ci95"], sgn) and s19["cmh"]["perm_p"] < 0.01 and s78["cmh"]["perm_p"] < 0.01
        b1, b2 = s19["pos_ols_log"]["beta_novel"], s78["pos_ols_log"]["beta_novel"]
        c3 = same and b1 is not None and b2 is not None and (b1 * sgn > 0) and (b2 * sgn > 0) and ci_nonzero(s19["pos_ols_log"]["ci95"], sgn) and ci_nonzero(s78["pos_ols_log"]["ci95"], sgn)
        c4 = same and bool(s19["cmh"]["lodo_sign_stable"]) and bool(s78["cmh"]["lodo_sign_stable"])
        c5 = same and ci_nonzero(c80["cmh"]["ci95"], sgn) and not ci_nonzero(bal["cmh"]["ci95"], -sgn) and not ci_nonzero(hel["cmh"]["ci95"], -sgn)
        return {
            "c1_same_sign": same,
            "c2_boot_and_perm": c2,
            "c3_pos_guard": c3,
            "c4_lodo": c4,
            "c5_med_sub": c5,
            "supported": same and c2 and c3 and c4 and c5,
        }

    any_supported = False
    primary_gates: dict[str, dict[str, bool]] = {}
    for outcome in ("tempo", "rhythm_dev"):
        gates = eval_gates(recomputed, outcome)
        primary_gates[outcome] = gates
        for gk, gv in gates.items():
            assert gv == ref["decision"][outcome][gk], f"Decision mismatch for {outcome}.{gk}"
        if gates["supported"]:
            any_supported = True

    exp_verdict = "SUPPORTED_CROSS_OCEAN" if any_supported else "HETEROGENEOUS_OR_NULL"
    exp_dest = (
        "theories/current/coda-type-novelty-timing.md"
        if any_supported
        else "theories/failed/coda-type-novelty-timing.md"
    )
    assert ref["decision"]["verdict"] == exp_verdict, f"Verdict mismatch: {ref['decision']['verdict']} vs {exp_verdict}"
    assert ref["decision"]["destination"] == exp_dest, f"Destination mismatch: {ref['decision']['destination']} vs {exp_dest}"

    # Verify post-hoc sensitivity 1: full-stratum centroid
    ph = ref["post_hoc_sensitivities"]
    fs_ref = ph["full_stratum_centroid"]
    fs_recomputed: dict[str, dict] = {}
    for dkey, (rows, _) in datasets.items():
        fs_recomputed[dkey] = {}
        for contrast in ("A1_switch_in_within", "A2_novel_all", "A3_first_in_bout"):
            got = compute_cell(rows, dkey, contrast, "rhythm_dev", centroid_mode="full_stratum")
            exp = fs_ref["results"][dkey][contrast]["rhythm_dev"]
            fs_recomputed[dkey][contrast] = {"rhythm_dev": got}
            chk_cell(got, exp, f"full_stratum.{dkey}.{contrast}.rhythm_dev")

    fs_gates = eval_gates(fs_recomputed, "rhythm_dev")
    for gk, gv in fs_gates.items():
        assert gv == fs_ref["decision"]["rhythm_dev"][gk], f"Full-stratum gate mismatch {gk}"
    exp_fs_changed = [
        gk for gk in ("c1_same_sign", "c2_boot_and_perm", "c3_pos_guard", "c4_lodo", "c5_med_sub", "supported")
        if fs_gates[gk] != primary_gates["rhythm_dev"][gk]
    ]
    assert fs_ref["decision"]["gates_changed"] == exp_fs_changed, f"gates_changed mismatch: {fs_ref['decision']['gates_changed']} vs {exp_fs_changed}"

    # Verify post-hoc sensitivity 2: S19A drop-both dual-focal pairs
    db_ref = ph["s19a_drop_both_dual_focal"]
    db_rows, db_counts = read_s19a(s19a_p, pairs_p, drop_both_dual_focal=True)
    assert db_counts == db_ref["counts"], f"S19A drop-both counts mismatch: {db_counts} vs {db_ref['counts']}"
    db_cs_rec: dict[str, dict] = {}
    db_fs_rec: dict[str, dict] = {}
    for contrast in ("A1_switch_in_within", "A2_novel_all", "A3_first_in_bout"):
        db_cs_rec[contrast] = {}
        for outcome in ("tempo", "rhythm_dev"):
            got = compute_cell(db_rows, "S19A_DROP_BOTH", contrast, outcome, centroid_mode="contrast_specific")
            exp = db_ref["contrast_specific"][contrast][outcome]
            db_cs_rec[contrast][outcome] = got
            chk_cell(got, exp, f"s19a_drop_both.cs.{contrast}.{outcome}")
        got_fs = compute_cell(db_rows, "S19A_DROP_BOTH", contrast, "rhythm_dev", centroid_mode="full_stratum")
        exp_fs = db_ref["full_stratum"][contrast]["rhythm_dev"]
        db_fs_rec[contrast] = {"rhythm_dev": got_fs}
        chk_cell(got_fs, exp_fs, f"s19a_drop_both.fs.{contrast}.rhythm_dev")

    tbl_db_cs = dict(recomputed)
    tbl_db_cs["S19A"] = db_cs_rec
    for outcome in ("tempo", "rhythm_dev"):
        g = eval_gates(tbl_db_cs, outcome)
        for gk, gv in g.items():
            assert gv == db_ref["decision_contrast_specific"][outcome][gk], f"DB CS gate mismatch {outcome}.{gk}"

    tbl_db_fs = dict(fs_recomputed)
    tbl_db_fs["S19A"] = db_fs_rec
    g_fs = eval_gates(tbl_db_fs, "rhythm_dev")
    for gk, gv in g_fs.items():
        assert gv == db_ref["decision_full_stratum"]["rhythm_dev"][gk], f"DB FS gate mismatch rhythm_dev.{gk}"

    print(f"CHECK_PASS max_diff={max_diff:.3e} verdict={exp_verdict}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
