#!/usr/bin/env python3
"""Independent stdlib-only verifier for experiments/opening-tempo-within-whale.

ZERO imports from score.py. Independently re-parses S19A and S01 from scratch,
computes LODO M0 vs M1 and full-sample pooled within-cell OLS via direct naive
loops (no sufficient-statistic algebra), verifies all deterministic metrics in
results.json to < 1e-9, and verifies bootstrap CIs and shuffle nulls with
independent PRNG seeds.

Usage:
    python3 -I experiments/opening-tempo-within-whale/check.py \
        "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" \
        "$D/S01/DominicaCodas.csv" \
        --results experiments/opening-tempo-within-whale/results.json
"""
from __future__ import annotations

import argparse
import csv
import datetime
import hashlib
import json
import math
import random
from collections import defaultdict
from pathlib import Path

SHA_S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
SHA_S01 = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"

HEB_MAP = (
    ("ינואר", "01"),
    ("פברואר", "02"),
    ("מרץ", "03"),
    ("אפריל", "04"),
    ("מאי", "05"),
    ("יוני", "06"),
    ("יולי", "07"),
    ("אוגוסט", "08"),
    ("ספטמבר", "09"),
    ("אוקטובר", "10"),
    ("נובמבר", "11"),
    ("דצמבר", "12"),
)

BAD_TYPES = {"", "noise", "-noise", "i", "na", "#n/a"}


def file_sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        while True:
            buf = fh.read(65536)
            if not buf:
                break
            h.update(buf)
    return h.hexdigest().lower()


def to_float(s: str | None) -> float | None:
    if s is None:
        return None
    t = s.strip()
    if not t:
        return None
    try:
        v = float(t)
        return v if math.isfinite(v) else None
    except ValueError:
        return None


def to_int(s: str | None) -> int | None:
    v = to_float(s)
    if v is None:
        return None
    iv = round(v)
    return int(iv) if abs(v - iv) < 1e-9 else None


def clean_date(raw: str | None, hebrew: bool) -> str | None:
    if not raw:
        return None
    t = raw.strip()
    if hebrew:
        for k, v in HEB_MAP:
            if k in t:
                t = t.replace(k, v)
    t = t.replace("/", "-")
    bits = t.split("-")
    if len(bits) != 3:
        return None
    try:
        if len(bits[0]) == 4:
            y, m, d = int(bits[0]), int(bits[1]), int(bits[2])
        else:
            d, m, y = int(bits[0]), int(bits[1]), int(bits[2])
        return datetime.date(y, m, d).isoformat()
    except ValueError:
        return None


def bad_type(s: str | None) -> bool:
    t = (s or "").strip().lower()
    return t in BAD_TYPES or t.endswith("-noise")


def lin_pct(vals: list[float], q: float) -> float:
    s = sorted(vals)
    n = len(s)
    if n == 0:
        return math.nan
    if n == 1:
        return s[0]
    pos = q * (n - 1)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    return s[lo] + (pos - lo) * (s[hi] - s[lo])


def read_s19a(path: Path, skip_tag: str | None = None) -> list[dict]:
    out: list[dict] = []
    with path.open(newline="", encoding="utf-8-sig") as fh:
        for line_no, row in enumerate(csv.DictReader(fh), start=1):
            tag = (row.get("Tag") or "").strip()
            if skip_tag and tag.lower() == skip_tag:
                continue
            if to_float(row.get("Focal")) != 1.0:
                continue
            dt = clean_date(row.get("Date"), hebrew=True)
            if dt is None:
                continue
            nc = to_int(row.get("nClicks"))
            if nc is None or nc < 4 or nc > 10:
                continue
            ct = (row.get("guy_coda_type") or "").strip()
            if bad_type(ct):
                continue
            m = nc - 1
            icis = []
            ok = True
            for j in range(1, m + 1):
                g = to_float(row.get(f"ICI{j}"))
                if g is None or g < 0.015:
                    ok = False
                    break
                icis.append(g)
            if not ok:
                continue
            idn_v = to_int(row.get("IDN"))
            idn = idn_v if (idn_v is not None and idn_v > 0) else 0
            tday = tag[:-1] if (len(tag) >= 2 and tag[-1].isalpha()) else tag
            x = math.log(sum(icis[: m - 2]) / (m - 2))
            y = math.log(icis[m - 1])
            out.append(
                {
                    "idx": line_no,
                    "date": dt,
                    "tag": tag,
                    "tday": tday,
                    "idn": idn,
                    "ctype": ct,
                    "nc": nc,
                    "icis": tuple(icis),
                    "x": x,
                    "y": y,
                }
            )
    return out


def dedup_s19a(rows: list[dict]) -> tuple[list[dict], list[dict]]:
    buckets: dict[tuple[str, int], list[int]] = defaultdict(list)
    for i, r in enumerate(rows):
        buckets[(r["tday"], r["nc"])].append(i)

    adj: dict[int, set[int]] = defaultdict(set)
    flagged: set[int] = set()
    for idxs in buckets.values():
        k = len(idxs)
        for a in range(k):
            ia = idxs[a]
            ra = rows[ia]
            for b in range(a + 1, k):
                ib = idxs[b]
                rb = rows[ib]
                if ra["tag"] == rb["tag"]:
                    continue
                if max(abs(u - v) for u, v in zip(ra["icis"], rb["icis"])) <= 0.002:
                    flagged.add(ia)
                    flagged.add(ib)
                    adj[ia].add(ib)
                    adj[ib].add(ia)

    # BFS connected components to keep minimum CSV row idx
    visited: set[int] = set()
    keep_indices: set[int] = set()
    for i in range(len(rows)):
        if i not in flagged:
            keep_indices.add(i)
            continue
        if i in visited:
            continue
        stack = [i]
        comp = []
        visited.add(i)
        while stack:
            cur = stack.pop()
            comp.append(cur)
            for nb in adj[cur]:
                if nb not in visited:
                    visited.add(nb)
                    stack.append(nb)
        best = min(comp, key=lambda idx: rows[idx]["idx"])
        keep_indices.add(best)

    keep_one = [rows[i] for i in range(len(rows)) if i in keep_indices]
    drop_both = [rows[i] for i in range(len(rows)) if i not in flagged]
    return keep_one, drop_both


def read_s01(path: Path) -> list[dict]:
    out: list[dict] = []
    with path.open(newline="", encoding="utf-8-sig") as fh:
        for line_no, row in enumerate(csv.DictReader(fh), start=1):
            dt = clean_date(row.get("Date"), hebrew=False)
            if dt is None:
                continue
            nc = to_int(row.get("nClicks"))
            if nc is None or nc < 4 or nc > 10:
                continue
            ct = (row.get("CodaType") or "").strip()
            if bad_type(ct):
                continue
            m = nc - 1
            icis = []
            ok = True
            for j in range(1, m + 1):
                g = to_float(row.get(f"ICI{j}"))
                if g is None or g < 0.015:
                    ok = False
                    break
                icis.append(g)
            if not ok:
                continue
            idn_v = to_int(row.get("IDN"))
            idn = idn_v if (idn_v is not None and idn_v > 0) else 0
            clan = (row.get("Clan") or "").strip().upper()
            x = math.log(sum(icis[: m - 2]) / (m - 2))
            y = math.log(icis[m - 1])
            out.append(
                {
                    "idx": line_no,
                    "date": dt,
                    "idn": idn,
                    "clan": clan,
                    "ctype": ct,
                    "nc": nc,
                    "x": x,
                    "y": y,
                }
            )
    return out


def naive_pooled_ols(pairs: list[tuple[str, float, float]]) -> tuple[float, dict[str, tuple[float, float]]]:
    by_c: dict[str, list[tuple[float, float]]] = defaultdict(list)
    for c, x, y in pairs:
        by_c[c].append((x, y))
    means: dict[str, tuple[float, float]] = {}
    sxx = 0.0
    sxy = 0.0
    for c, pts in by_c.items():
        if len(pts) < 2:
            continue
        xb = sum(p[0] for p in pts) / len(pts)
        yb = sum(p[1] for p in pts) / len(pts)
        means[c] = (xb, yb)
        for x, y in pts:
            dx = x - xb
            dy = y - yb
            sxx += dx * dx
            sxy += dx * dy
    beta = (sxy / sxx) if sxx > 1e-12 else 0.0
    return beta, means


def naive_lodo(items: list[tuple[str, str, float, float]]) -> dict:
    by_date: dict[str, list[tuple[str, float, float]]] = defaultdict(list)
    for d, c, x, y in items:
        by_date[d].append((c, x, y))
    dates = sorted(by_date.keys())
    full_beta, _ = naive_pooled_ols([(c, x, y) for _d, c, x, y in items])

    mae0_list = []
    mae1_list = []
    delta_list = []
    won = 0
    scored_rows = 0
    abstained_rows = 0

    for d in dates:
        train = []
        for od in dates:
            if od != d:
                train.extend(by_date[od])
        beta_f, means_f = naive_pooled_ols(train)
        e0 = 0.0
        e1 = 0.0
        ns = 0
        for c, x, y in by_date[d]:
            if c not in means_f:
                abstained_rows += 1
                continue
            xb, yb = means_f[c]
            e0 += abs(y - yb)
            e1 += abs(y - (yb + beta_f * (x - xb)))
            ns += 1
        scored_rows += ns
        if ns > 0:
            m0 = e0 / ns
            m1 = e1 / ns
            dm = m0 - m1
            mae0_list.append(m0)
            mae1_list.append(m1)
            delta_list.append(dm)
            if dm > 0.0:
                won += 1

    return {
        "n_rows": len(items),
        "n_dates": len(dates),
        "n_cells": len({c for _d, c, _x, _y in items}),
        "n_dates_scored": len(delta_list),
        "n_rows_scored": scored_rows,
        "n_rows_abstained": abstained_rows,
        "lodo_mae_0": sum(mae0_list) / len(mae0_list),
        "lodo_mae_1": sum(mae1_list) / len(mae1_list),
        "lodo_delta_mae": sum(delta_list) / len(delta_list),
        "dates_won": won,
        "pooled_beta": full_beta,
        "delta_list": delta_list,
    }


def indep_cluster_refit_ci(items: list[tuple[str, str, float, float]], n_boot: int, seed: int) -> tuple[float, float]:
    by_date: dict[str, list[tuple[str, float, float]]] = defaultdict(list)
    for d, c, x, y in items:
        by_date[d].append((c, x, y))
    dates = sorted(by_date.keys())
    # Pre-aggregate raw sums per (date, cell) in shifted-by-zero? No, use date-level centered or direct list:
    # For speed in independent verifier, aggregate (n, sx, sy, sxx, sxy) with global mean shift
    gx = sum(x for _d, _c, x, _y in items) / len(items)
    gy = sum(y for _d, _c, _x, y in items) / len(items)
    d_aggs = []
    for d in dates:
        agg: dict[str, list[float]] = {}
        for c, x, y in by_date[d]:
            u = x - gx
            v = y - gy
            st = agg.get(c)
            if st is None:
                agg[c] = [1, u, v, u * u, u * v]
            else:
                st[0] += 1
                st[1] += u
                st[2] += v
                st[3] += u * u
                st[4] += u * v
        d_aggs.append(list(agg.items()))

    rng = random.Random(seed)
    nd = len(dates)
    betas = []
    for _ in range(n_boot):
        mult: dict[int, int] = defaultdict(int)
        for _ in range(nd):
            mult[rng.randrange(nd)] += 1
        cn: dict[str, int] = defaultdict(int)
        cu: dict[str, float] = defaultdict(float)
        cv: dict[str, float] = defaultdict(float)
        cuu: dict[str, float] = defaultdict(float)
        cuv: dict[str, float] = defaultdict(float)
        for idx, w in mult.items():
            for c, st in d_aggs[idx]:
                cn[c] += w * int(st[0])
                cu[c] += w * st[1]
                cv[c] += w * st[2]
                cuu[c] += w * st[3]
                cuv[c] += w * st[4]
        sxx = 0.0
        sxy = 0.0
        for c, n in cn.items():
            if n >= 2:
                sxx += cuu[c] - (cu[c] * cu[c]) / n
                sxy += cuv[c] - (cu[c] * cv[c]) / n
        if sxx > 1e-12:
            betas.append(sxy / sxx)
    return lin_pct(betas, 0.025), lin_pct(betas, 0.975)


def indep_shuffle_p(items: list[tuple[str, str, float, float]], obs_delta: float, r_draws: int, seed: int) -> tuple[float, float]:
    # Independent within-(date, cell) shuffle using global-mean-shifted sums
    by_dc: dict[tuple[str, str], list[tuple[float, float]]] = defaultdict(list)
    for d, c, x, y in items:
        by_dc[(d, c)].append((x, y))
    keys = sorted(by_dc.keys())
    gx = sum(x for _d, _c, x, _y in items) / len(items)
    gy = sum(y for _d, _c, _x, y in items) / len(items)

    # Precompute date -> list of keys
    by_date_keys: dict[str, list[int]] = defaultdict(list)
    for idx, (d, _c) in enumerate(keys):
        by_date_keys[d].append(idx)
    dates = sorted(by_date_keys.keys())

    # Precompute cell totals for x, y, xx (invariant under within-(date, cell) y-shuffle!)
    c_n: dict[str, int] = defaultdict(int)
    c_u: dict[str, float] = defaultdict(float)
    c_v: dict[str, float] = defaultdict(float)
    c_uu: dict[str, float] = defaultdict(float)
    dc_u: list[tuple[float, ...]] = []
    dc_v_orig: list[list[float]] = []
    dc_su: list[float] = []
    dc_sv: list[float] = []
    dc_suu: list[float] = []

    for d, c in keys:
        pts = by_dc[(d, c)]
        us = tuple(x - gx for x, _ in pts)
        vs = [y - gy for _, y in pts]
        su = sum(us)
        sv = sum(vs)
        suu = sum(u * u for u in us)
        c_n[c] += len(pts)
        c_u[c] += su
        c_v[c] += sv
        c_uu[c] += suu
        dc_u.append(us)
        dc_v_orig.append(vs)
        dc_su.append(su)
        dc_sv.append(sv)
        dc_suu.append(suu)

    # Precompute invariant fold sxx, train_means, mae0
    full_sxx = sum(c_uu[c] - (c_u[c] ** 2) / n for c, n in c_n.items() if n >= 2)
    cell_sxx = {c: (c_uu[c] - (c_u[c] ** 2) / n if n >= 2 else 0.0) for c, n in c_n.items()}
    cell_uv_corr = {c: ((c_u[c] * c_v[c]) / n if n >= 2 else 0.0) for c, n in c_n.items()}

    folds = []
    for d in dates:
        kidxs = by_date_keys[d]
        sxx_f = full_sxx
        touched = []
        e0 = 0.0
        ns = 0
        for ki in kidxs:
            _, c = keys[ki]
            ndc = len(dc_u[ki])
            nrem = c_n[c] - ndc
            sxx_f -= cell_sxx[c]
            if nrem >= 2:
                sur = c_u[c] - dc_su[ki]
                svr = c_v[c] - dc_sv[ki]
                suur = c_uu[c] - dc_suu[ki]
                sxx_f += suur - (sur * sur) / nrem
                ub = sur / nrem
                vb = svr / nrem
                du_list = tuple(u - ub for u in dc_u[ki])
                e0 += sum(abs(v - vb) for v in dc_v_orig[ki])
                ns += ndc
                touched.append((ki, c, nrem, sur, svr, vb, du_list))
            else:
                touched.append((ki, c, nrem, 0.0, 0.0, 0.0, ()))
        if ns > 0:
            folds.append((sxx_f, touched, ns, e0 / ns))

    rng = random.Random(seed)
    deltas = []
    ge = 0
    for _ in range(r_draws):
        dc_v_shuf = []
        dc_suv = [0.0] * len(keys)
        c_uv: dict[str, float] = defaultdict(float)
        for ki, (_d, c) in enumerate(keys):
            vs = list(dc_v_orig[ki])
            if len(vs) >= 2:
                rng.shuffle(vs)
            dc_v_shuf.append(vs)
            suv = sum(u * v for u, v in zip(dc_u[ki], vs))
            dc_suv[ki] = suv
            c_uv[c] += suv

        full_sxy = 0.0
        cell_sxy = {}
        for c, n in c_n.items():
            if n >= 2:
                val = c_uv[c] - cell_uv_corr[c]
                cell_sxy[c] = val
                full_sxy += val
            else:
                cell_sxy[c] = 0.0

        dsum = 0.0
        for sxx_f, touched, ns, m0 in folds:
            sxy_f = full_sxy
            for ki, c, nrem, sur, svr, _vb, _du in touched:
                sxy_f -= cell_sxy[c]
                if nrem >= 2:
                    sxy_f += (c_uv[c] - dc_suv[ki]) - (sur * svr) / nrem
            bf = (sxy_f / sxx_f) if sxx_f > 1e-12 else 0.0
            e1 = 0.0
            for ki, _c, nrem, _sur, _svr, vb, du_list in touched:
                if nrem < 2:
                    continue
                for du, v in zip(du_list, dc_v_shuf[ki]):
                    e1 += abs(v - (vb + bf * du))
            dsum += m0 - (e1 / ns)
        dm = dsum / len(folds)
        deltas.append(dm)
        if dm >= obs_delta - 1e-15:
            ge += 1
    return (1 + ge) / (r_draws + 1), sum(deltas) / len(deltas)


def indep_het(items: list[tuple[str, str, float, float]]) -> dict:
    by_c: dict[str, list[tuple[float, float]]] = defaultdict(list)
    for _d, c, x, y in items:
        by_c[c].append((x, y))
    betas = []
    for c, pts in by_c.items():
        if len(pts) < 10:
            continue
        xb = sum(p[0] for p in pts) / len(pts)
        yb = sum(p[1] for p in pts) / len(pts)
        sxx = sum((p[0] - xb) ** 2 for p in pts)
        if sxx <= 1e-8:
            continue
        sxy = sum((p[0] - xb) * (p[1] - yb) for p in pts)
        betas.append(sxy / sxx)
    betas.sort()
    return {
        "n_qualifying_cells": len(betas),
        "n_pos_beta": sum(1 for b in betas if b > 0.0),
        "median_beta": lin_pct(betas, 0.50),
        "q25_beta": lin_pct(betas, 0.25),
        "q75_beta": lin_pct(betas, 0.75),
        "min_beta": betas[0],
        "max_beta": betas[-1],
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Independent verifier for T6.")
    ap.add_argument("s19a_csv", type=Path)
    ap.add_argument("s01_csv", type=Path)
    ap.add_argument("--results", type=Path, default=Path("experiments/opening-tempo-within-whale/results.json"))
    args = ap.parse_args()

    assert file_sha256(args.s19a_csv) == SHA_S19A, "S19A SHA mismatch"
    assert file_sha256(args.s01_csv) == SHA_S01, "S01 SHA mismatch"

    res = json.loads(args.results.read_text(encoding="utf-8"))

    s19a_all = read_s19a(args.s19a_csv, skip_tag=None)
    s19a_k1, s19a_db = dedup_s19a(s19a_all)
    s19a_no133b_all = read_s19a(args.s19a_csv, skip_tag="sw133b")
    s19a_no133b_k1, _ = dedup_s19a(s19a_no133b_all)

    s01_all = read_s01(args.s01_csv)

    subsets = {
        "S19A_FOCAL_BY_IDN_TYPE": [(r["date"], f"{r['idn']}|{r['ctype']}", r["x"], r["y"]) for r in s19a_k1 if r["idn"] > 0],
        "S19A_FOCAL_DROP_BOTH_DUPS": [(r["date"], f"{r['idn']}|{r['ctype']}", r["x"], r["y"]) for r in s19a_db if r["idn"] > 0],
        "S19A_FOCAL_NO_SW133B": [(r["date"], f"{r['idn']}|{r['ctype']}", r["x"], r["y"]) for r in s19a_no133b_k1 if r["idn"] > 0],
        "S01_NAMED_BY_IDN_TYPE": [(r["date"], f"{r['idn']}|{r['ctype']}", r["x"], r["y"]) for r in s01_all if r["idn"] > 0],
        "S01_EC1_BY_TYPE": [(r["date"], r["ctype"], r["x"], r["y"]) for r in s01_all if r["clan"] == "EC1"],
        "S01_EC2_BY_TYPE": [(r["date"], r["ctype"], r["x"], r["y"]) for r in s01_all if r["clan"] == "EC2"],
    }

    max_det_diff = 0.0
    for sid, items in subsets.items():
        ref = res["subsets"][sid]
        got = naive_lodo(items)
        for key in ("n_rows", "n_dates", "n_cells", "n_dates_scored", "n_rows_scored", "n_rows_abstained", "dates_won"):
            assert got[key] == ref[key], f"{sid} {key}: {got[key]} != {ref[key]}"
        for key in ("lodo_mae_0", "lodo_mae_1", "lodo_delta_mae", "pooled_beta"):
            diff = abs(got[key] - ref[key])
            max_det_diff = max(max_det_diff, diff)
            assert diff < 1e-9, f"{sid} {key}: diff={diff} ({got[key]} vs {ref[key]})"

        # Independent heterogeneity check
        hgot = indep_het(items)
        href = ref["cell_heterogeneity"]
        for key in ("n_qualifying_cells", "n_pos_beta"):
            assert hgot[key] == href[key], f"{sid} het {key}: {hgot[key]} != {href[key]}"
        for key in ("median_beta", "q25_beta", "q75_beta", "min_beta", "max_beta"):
            diff = abs(hgot[key] - href[key])
            max_det_diff = max(max_det_diff, diff)
            assert diff < 1e-9, f"{sid} het {key}: diff={diff}"

        # Independent date-bootstrap CI for Delta_MAE (different seed)
        rng = random.Random(991101)
        dlist = got["delta_list"]
        nd = len(dlist)
        bmeans = [sum(dlist[rng.randrange(nd)] for _ in range(nd)) / nd for _ in range(1000)]
        d_lo, d_hi = lin_pct(bmeans, 0.025), lin_pct(bmeans, 0.975)
        assert abs(d_lo - ref["delta_mae_ci95"][0]) < 0.015, f"{sid} delta_ci lo mismatch: {d_lo} vs {ref['delta_mae_ci95'][0]}"
        assert abs(d_hi - ref["delta_mae_ci95"][1]) < 0.015, f"{sid} delta_ci hi mismatch: {d_hi} vs {ref['delta_mae_ci95'][1]}"
        assert (d_lo > 0.0) == (ref["delta_mae_ci95"][0] > 0.0), f"{sid} delta_ci sign mismatch"

        # Independent date-cluster refit bootstrap CI for beta (different seed)
        b_lo, b_hi = indep_cluster_refit_ci(items, 1000, 991102)
        assert abs(b_lo - ref["beta_cluster_refit_ci95"][0]) < 0.035, f"{sid} beta_ci lo mismatch: {b_lo} vs {ref['beta_cluster_refit_ci95'][0]}"
        assert abs(b_hi - ref["beta_cluster_refit_ci95"][1]) < 0.035, f"{sid} beta_ci hi mismatch: {b_hi} vs {ref['beta_cluster_refit_ci95'][1]}"
        assert (b_lo > 0.0) == (ref["beta_cluster_refit_ci95"][0] > 0.0), f"{sid} beta_ci sign mismatch"

        # Independent 199-draw within-(date, cell) shuffle null (different seed)
        p_ind, mean_ind = indep_shuffle_p(items, got["lodo_delta_mae"], 199, 991103)
        assert (p_ind <= 0.025) == (ref["shuffle_null"]["p_null"] <= 0.025), f"{sid} p_null gate mismatch: {p_ind} vs {ref['shuffle_null']['p_null']}"
        assert abs(mean_ind - ref["shuffle_null"]["null_mean"]) < 0.005, f"{sid} null_mean mismatch: {mean_ind} vs {ref['shuffle_null']['null_mean']}"

    # Independently verify verdict
    def passes(s: dict) -> bool:
        return (
            s["lodo_delta_mae"] > 0.0
            and s["delta_mae_ci95"][0] > 0.0
            and s["pooled_beta"] > 0.0
            and s["beta_cluster_refit_ci95"][0] > 0.0
            and s["shuffle_null"]["p_null"] <= 0.025
        )

    s19a_ok = (
        passes(res["subsets"]["S19A_FOCAL_BY_IDN_TYPE"])
        and res["subsets"]["S19A_FOCAL_DROP_BOTH_DUPS"]["lodo_delta_mae"] > 0.0
        and res["subsets"]["S19A_FOCAL_DROP_BOTH_DUPS"]["pooled_beta"] > 0.0
        and res["subsets"]["S19A_FOCAL_NO_SW133B"]["lodo_delta_mae"] > 0.0
        and res["subsets"]["S19A_FOCAL_NO_SW133B"]["pooled_beta"] > 0.0
    )
    s01_ok = passes(res["subsets"]["S01_NAMED_BY_IDN_TYPE"])
    exp_v = "REPLICATED_BOTH" if (s19a_ok and s01_ok) else ("PARTIAL_ONE" if (s19a_ok or s01_ok) else "NULL_BOTH")
    assert exp_v == res["verdict"]["verdict"], f"Verdict mismatch: {exp_v} != {res['verdict']['verdict']}"

    print(
        f"CHECK PASS: 6/6 subsets verified (max_det_diff={max_det_diff:.3e} < 1e-9; "
        f"independent bootstrap CIs, date-cluster refits, and 199-draw shuffle nulls all agree; verdict={exp_v})."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
