#!/usr/bin/env python3
"""Score within-coda adjacent (lag-1) vs non-adjacent (lag-2) gap coupling.

Standard-library only. Implements the frozen plan in
experiments/within-coda-gap-coupling/plan.md on S02 (pacific_coda_data.csv)
and S01 (DominicaCodas.csv).
"""

from __future__ import annotations

import argparse
import csv
import datetime
import hashlib
import json
import math
import random
import statistics
import sys
from collections import defaultdict
from pathlib import Path

S02_SHA256 = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
S01_SHA256 = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"

BAD_TOKENS = {"", "#N/A", "NA", "N/A", "UNK", "UNKNOWN"}
MIN_ICI = 0.02
MAX_ICI = 3.0
MIN_PANEL_CODAS = 20
MIN_PANEL_DATES = 2
BOOT_MIN_CODAS = 10
BOOTSTRAP_B = 1000
PERM_B = 1000
SEED = 20261223


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_s02_date(raw: str) -> str | None:
    s = raw.strip()
    if len(s) != 10 or s[4] != "-" or s[7] != "-":
        return None
    try:
        datetime.date.fromisoformat(s)
        return s
    except ValueError:
        return None


def parse_s01_date(raw: str) -> str | None:
    s = raw.strip()
    if len(s) != 10:
        return None
    sep = "/" if "/" in s else ("-" if "-" in s else "")
    if not sep:
        return None
    parts = s.split(sep)
    if len(parts) != 3 or not all(p.isdigit() for p in parts):
        return None
    d, m, y = int(parts[0]), int(parts[1]), int(parts[2])
    try:
        return datetime.date(y, m, d).isoformat()
    except ValueError:
        return None


def extract_icis(row: dict[str, str], n_clicks: int, max_ici_col: int) -> tuple[float, ...] | None:
    m = n_clicks - 1
    if m < 4 or m > max_ici_col:
        return None
    icis: list[float] = []
    for k in range(1, m + 1):
        val_str = (row.get(f"ICI{k}") or "").strip()
        try:
            v = float(val_str)
        except ValueError:
            return None
        if not math.isfinite(v) or v <= MIN_ICI or v > MAX_ICI:
            return None
        icis.append(v)
    for k in range(m + 1, max_ici_col + 1):
        val_str = (row.get(f"ICI{k}") or "").strip()
        if val_str in ("", "0", "0.0"):
            continue
        try:
            if float(val_str) != 0.0:
                return None
        except ValueError:
            return None
    return tuple(icis)


def load_s02(path: Path) -> tuple[list[dict], dict[str, int]]:
    counts = defaultdict(int)
    seen: set[tuple] = set()
    rows: list[dict] = []
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            counts["total_rows"] += 1
            iso = parse_s02_date(row.get("date") or "")
            if iso is None:
                counts["drop_bad_date"] += 1
                continue
            clan = (row.get("clan_name") or "").strip()
            ctype = (row.get("coda_type") or "").strip()
            if clan.upper() in BAD_TOKENS or ctype.upper() in BAD_TOKENS or ctype.lower().endswith("-noise"):
                counts["drop_bad_label"] += 1
                continue
            try:
                nclicks = int((row.get("nclicks") or "").strip())
            except ValueError:
                counts["drop_bad_nclicks"] += 1
                continue
            if nclicks < 5:
                counts["drop_short_coda"] += 1
                continue
            icis = extract_icis(row, nclicks, 30)
            if icis is None:
                counts["drop_bad_ici"] += 1
                continue
            key = (iso, clan, ctype, nclicks, tuple(round(x, 6) for x in icis))
            if key in seen:
                counts["drop_exact_dup"] += 1
                continue
            seen.add(key)
            rows.append({"date": iso, "group": clan, "ctype": ctype, "nclicks": nclicks, "icis": icis})
    counts["kept_rows"] = len(rows)
    return rows, dict(counts)


def load_s01(path: Path) -> tuple[list[dict], dict[str, int]]:
    counts = defaultdict(int)
    seen: set[tuple] = set()
    rows: list[dict] = []
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            counts["total_rows"] += 1
            iso = parse_s01_date(row.get("Date") or "")
            if iso is None:
                counts["drop_bad_date"] += 1
                continue
            unit = (row.get("Unit") or "").strip()
            ctype = (row.get("CodaType") or "").strip()
            if unit.upper() in BAD_TOKENS or ctype.upper() in BAD_TOKENS or ctype.lower().endswith("-noise"):
                counts["drop_bad_label"] += 1
                continue
            try:
                nclicks = int((row.get("nClicks") or "").strip())
            except ValueError:
                counts["drop_bad_nclicks"] += 1
                continue
            if nclicks < 5:
                counts["drop_short_coda"] += 1
                continue
            icis = extract_icis(row, nclicks, 9)
            if icis is None:
                counts["drop_bad_ici"] += 1
                continue
            key = (iso, unit, ctype, nclicks, tuple(round(x, 6) for x in icis))
            if key in seen:
                counts["drop_exact_dup"] += 1
                continue
            seen.add(key)
            rows.append({"date": iso, "group": unit, "ctype": ctype, "nclicks": nclicks, "icis": icis})
    counts["kept_rows"] = len(rows)
    return rows, dict(counts)


def pearson(xs: list[float], ys: list[float]) -> float | None:
    n = len(xs)
    if n < 3:
        return None
    mx = sum(xs) / n
    my = sum(ys) / n
    sxx = 0.0
    syy = 0.0
    sxy = 0.0
    for x, y in zip(xs, ys):
        dx = x - mx
        dy = y - my
        sxx += dx * dx
        syy += dy * dy
        sxy += dx * dy
    if sxx <= 0.0 or syy <= 0.0:
        return None
    return sxy / math.sqrt(sxx * syy)


def panel_r1_r2(matrix: list[list[float]]) -> tuple[float, float, float] | None:
    """matrix is [m][n] of gap values (log or linear)."""
    m = len(matrix)
    if m < 4:
        return None
    r1s: list[float] = []
    r2s: list[float] = []
    for j in range(m - 1):
        r = pearson(matrix[j], matrix[j + 1])
        if r is None:
            return None
        r1s.append(r)
    for j in range(m - 2):
        r = pearson(matrix[j], matrix[j + 2])
        if r is None:
            return None
        r2s.append(r)
    r1 = sum(r1s) / len(r1s)
    r2 = sum(r2s) / len(r2s)
    return r1, r2, r1 - r2


def standardize_cols(matrix: list[list[float]]) -> list[list[float]] | None:
    """Return [n][m] standardized residuals per coda."""
    m = len(matrix)
    n = len(matrix[0])
    zcols: list[list[float]] = []
    for j in range(m):
        col = matrix[j]
        mu = sum(col) / n
        var = sum((x - mu) ** 2 for x in col) / n
        if var <= 0.0:
            return None
        sd = math.sqrt(var)
        zcols.append([(x - mu) / sd for x in col])
    return [[zcols[j][i] for j in range(m)] for i in range(n)]


def analyze_corpus(name: str, rows: list[dict], load_counts: dict[str, int]) -> dict:
    by_panel: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for r in rows:
        by_panel[(r["group"], r["ctype"])].append(r)

    kept_panels: list[dict] = []
    for (grp, ctype) in sorted(by_panel.keys()):
        prows = by_panel[(grp, ctype)]
        # Verify consistent gap count within panel; if a coda_type spans multiple nClicks, split by nClicks
        by_m: dict[int, list[dict]] = defaultdict(list)
        for r in prows:
            by_m[len(r["icis"])].append(r)
        for m in sorted(by_m.keys()):
            sub = by_m[m]
            dates = {r["date"] for r in sub}
            if len(sub) < MIN_PANEL_CODAS or len(dates) < MIN_PANEL_DATES:
                continue
            lin_mat = [[r["icis"][j] for r in sub] for j in range(m)]
            log_mat = [[math.log(r["icis"][j]) for r in sub] for j in range(m)]
            res_log = panel_r1_r2(log_mat)
            res_lin = panel_r1_r2(lin_mat)
            if res_log is None or res_lin is None:
                continue
            meds = [statistics.median(lin_mat[j]) for j in range(m)]
            template_ratio = max(meds) / min(meds)
            is_even = template_ratio <= 1.5

            res_int = None
            if m >= 5:
                res_int = panel_r1_r2(log_mat[:-1])

            kept_panels.append({
                "panel": f"{grp}|{ctype}|{m + 1}c",
                "group": grp,
                "ctype": ctype,
                "nclicks": m + 1,
                "m_gaps": m,
                "n_codas": len(sub),
                "n_dates": len(dates),
                "template_ratio": template_ratio,
                "is_even": is_even,
                "r1": res_log[0],
                "r2": res_log[1],
                "delta_r": res_log[2],
                "r1_lin": res_lin[0],
                "r2_lin": res_lin[1],
                "delta_r_lin": res_lin[2],
                "r1_int": res_int[0] if res_int else None,
                "r2_int": res_int[1] if res_int else None,
                "delta_r_int": res_int[2] if res_int else None,
                "_rows": sub,
                "_log_mat": log_mat,
            })

    if not kept_panels:
        raise RuntimeError(f"No kept panels in {name}")

    def mean_field(items: list[dict], key: str) -> float:
        return sum(x[key] for x in items) / len(items)

    obs_r1 = mean_field(kept_panels, "r1")
    obs_r2 = mean_field(kept_panels, "r2")
    obs_delta = mean_field(kept_panels, "delta_r")
    obs_delta_lin = mean_field(kept_panels, "delta_r_lin")
    n_pos = sum(1 for p in kept_panels if p["delta_r"] > 0)
    n_neg = sum(1 for p in kept_panels if p["delta_r"] < 0)

    even_panels = [p for p in kept_panels if p["is_even"]]
    int_panels = [p for p in kept_panels if p["delta_r_int"] is not None]

    # Group rollups (equal-clan for S02, equal-unit for S01)
    by_grp: dict[str, list[dict]] = defaultdict(list)
    for p in kept_panels:
        by_grp[p["group"]].append(p)
    group_summary = {}
    for grp in sorted(by_grp.keys()):
        gpanels = by_grp[grp]
        group_summary[grp] = {
            "n_panels": len(gpanels),
            "n_codas": sum(p["n_codas"] for p in gpanels),
            "r1": round(mean_field(gpanels, "r1"), 6),
            "r2": round(mean_field(gpanels, "r2"), 6),
            "delta_r": round(mean_field(gpanels, "delta_r"), 6),
            "n_pos": sum(1 for p in gpanels if p["delta_r"] > 0),
        }
    equal_group_delta = sum(v["delta_r"] for v in group_summary.values()) / len(group_summary)

    # Date-cluster bootstrap
    all_dates = sorted({r["date"] for p in kept_panels for r in p["_rows"]})
    # Pre-index per panel by date -> list of log_icis tuples
    panel_by_date: list[tuple[int, dict[str, list[tuple[float, ...]]]]] = []
    for p in kept_panels:
        dmap: dict[str, list[tuple[float, ...]]] = defaultdict(list)
        for r in p["_rows"]:
            dmap[r["date"]].append(tuple(math.log(x) for x in r["icis"]))
        panel_by_date.append((p["m_gaps"], dmap))

    rng = random.Random(SEED)
    boot_deltas: list[float] = []
    nd = len(all_dates)
    for _ in range(BOOTSTRAP_B):
        sampled = [all_dates[rng.randrange(nd)] for _ in range(nd)]
        date_mult: dict[str, int] = defaultdict(int)
        for d in sampled:
            date_mult[d] += 1
        p_deltas: list[float] = []
        for m, dmap in panel_by_date:
            mat = [[] for _ in range(m)]
            total_n = 0
            for d, mult in date_mult.items():
                pts = dmap.get(d)
                if not pts:
                    continue
                for pt in pts:
                    for _k in range(mult):
                        for j in range(m):
                            mat[j].append(pt[j])
                    total_n += mult
            if total_n < BOOT_MIN_CODAS:
                continue
            res = panel_r1_r2(mat)
            if res is not None:
                p_deltas.append(res[2])
        if p_deltas:
            boot_deltas.append(sum(p_deltas) / len(p_deltas))
    boot_deltas.sort()
    ci_lo = boot_deltas[int(0.025 * len(boot_deltas))]
    ci_hi = boot_deltas[int(0.975 * len(boot_deltas))]

    # Within-coda gap-order permutation test
    z_panels = [standardize_cols(p["_log_mat"]) for p in kept_panels]
    rng_perm = random.Random(SEED)
    ge_count = 0
    for _ in range(PERM_B):
        perm_deltas: list[float] = []
        for zp in z_panels:
            if zp is None:
                continue
            m = len(zp[0])
            mat = [[] for _ in range(m)]
            for row_z in zp:
                shuffled = list(row_z)
                rng_perm.shuffle(shuffled)
                for j in range(m):
                    mat[j].append(shuffled[j])
            res = panel_r1_r2(mat)
            if res is not None:
                perm_deltas.append(res[2])
        p_mean = sum(perm_deltas) / len(perm_deltas)
        if abs(p_mean) >= abs(obs_delta):
            ge_count += 1
    p_perm = (1 + ge_count) / (PERM_B + 1)

    # Strip private fields
    clean_panels = []
    for p in kept_panels:
        clean_panels.append({
            k: (round(v, 6) if isinstance(v, float) else v)
            for k, v in p.items()
            if not k.startswith("_")
        })

    return {
        "corpus": name,
        "load_counts": load_counts,
        "n_panels": len(kept_panels),
        "n_codas_in_panels": sum(p["n_codas"] for p in kept_panels),
        "n_dates_in_panels": len(all_dates),
        "r1": round(obs_r1, 6),
        "r2": round(obs_r2, 6),
        "delta_r": round(obs_delta, 6),
        "delta_r_ci95": [round(ci_lo, 6), round(ci_hi, 6)],
        "p_perm": round(p_perm, 6),
        "n_pos_panels": n_pos,
        "n_neg_panels": n_neg,
        "delta_r_lin": round(obs_delta_lin, 6),
        "equal_group_delta_r": round(equal_group_delta, 6),
        "even_subset": {
            "n_panels": len(even_panels),
            "n_codas": sum(p["n_codas"] for p in even_panels),
            "r1": round(mean_field(even_panels, "r1"), 6) if even_panels else None,
            "r2": round(mean_field(even_panels, "r2"), 6) if even_panels else None,
            "delta_r": round(mean_field(even_panels, "delta_r"), 6) if even_panels else None,
            "n_pos": sum(1 for p in even_panels if p["delta_r"] > 0),
        },
        "interior_subset": {
            "n_panels": len(int_panels),
            "n_codas": sum(p["n_codas"] for p in int_panels),
            "r1_int": round(mean_field(int_panels, "r1_int"), 6) if int_panels else None,
            "r2_int": round(mean_field(int_panels, "r2_int"), 6) if int_panels else None,
            "delta_r_int": round(mean_field(int_panels, "delta_r_int"), 6) if int_panels else None,
            "n_pos": sum(1 for p in int_panels if p["delta_r_int"] > 0),
        },
        "groups": group_summary,
        "panels": clean_panels,
    }


def decide_verdict(s02: dict, s01: dict) -> str:
    s02_dr = s02["delta_r"]
    s01_dr = s01["delta_r"]
    s02_ev = s02["even_subset"]["delta_r"]
    s01_ev = s01["even_subset"]["delta_r"]
    if (
        s02_dr > 0.02 and s01_dr > 0.02
        and s02["delta_r_ci95"][0] > 0.0 and s01["delta_r_ci95"][0] > 0.0
        and s02["p_perm"] < 0.01 and s01["p_perm"] < 0.01
        and s02_ev is not None and s02_ev > 0.0
        and s01_ev is not None and s01_ev > 0.0
    ):
        return "DRIFT"
    if (
        s02_dr < -0.02 and s01_dr < -0.02
        and s02["delta_r_ci95"][1] < 0.0 and s01["delta_r_ci95"][1] < 0.0
        and s02["p_perm"] < 0.01 and s01["p_perm"] < 0.01
        and s02_ev is not None and s02_ev < 0.0
        and s01_ev is not None and s01_ev < 0.0
    ):
        return "JITTER"
    return "NULL_OR_MIXED"


def main() -> int:
    parser = argparse.ArgumentParser(description="Score within-coda lag-1 vs lag-2 gap coupling.")
    parser.add_argument("--s02", type=Path, required=True, help="Path to S02 pacific_coda_data.csv")
    parser.add_argument("--s01", type=Path, required=True, help="Path to S01 DominicaCodas.csv")
    parser.add_argument("--out", type=Path, default=None, help="Optional path to write JSON summary")
    args = parser.parse_args()

    h_s02 = sha256_file(args.s02)
    if h_s02 != S02_SHA256:
        print(f"SHA mismatch for S02: {h_s02} != {S02_SHA256}", file=sys.stderr)
        return 1
    h_s01 = sha256_file(args.s01)
    if h_s01 != S01_SHA256:
        print(f"SHA mismatch for S01: {h_s01} != {S01_SHA256}", file=sys.stderr)
        return 1

    s02_rows, s02_counts = load_s02(args.s02)
    s01_rows, s01_counts = load_s01(args.s01)

    s02_res = analyze_corpus("S02", s02_rows, s02_counts)
    s01_res = analyze_corpus("S01_DominicaCodas", s01_rows, s01_counts)
    verdict = decide_verdict(s02_res, s01_res)

    out = {"verdict": verdict, "S02": s02_res, "S01": s01_res}
    if args.out is not None:
        args.out.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")

    print(f"VERDICT: {verdict}")
    for key in ("S02", "S01"):
        r = out[key]
        print(
            f"{key}: panels={r['n_panels']} codas={r['n_codas_in_panels']} dates={r['n_dates_in_panels']} "
            f"r1={r['r1']:+.6f} r2={r['r2']:+.6f} delta_r={r['delta_r']:+.6f} "
            f"CI95=[{r['delta_r_ci95'][0]:+.6f}, {r['delta_r_ci95'][1]:+.6f}] p_perm={r['p_perm']:.4f} "
            f"pos={r['n_pos_panels']}/{r['n_panels']} lin={r['delta_r_lin']:+.6f} "
            f"eq_grp={r['equal_group_delta_r']:+.6f}"
        )
        ev = r["even_subset"]
        it = r["interior_subset"]
        print(
            f"  even: panels={ev['n_panels']} codas={ev['n_codas']} r1={ev['r1']:+.6f} r2={ev['r2']:+.6f} "
            f"delta_r={ev['delta_r']:+.6f} pos={ev['n_pos']}/{ev['n_panels']}"
        )
        print(
            f"  interior (nClicks>=6): panels={it['n_panels']} codas={it['n_codas']} "
            f"r1_int={it['r1_int']:+.6f} r2_int={it['r2_int']:+.6f} delta_r_int={it['delta_r_int']:+.6f} "
            f"pos={it['n_pos']}/{it['n_panels']}"
        )
        for g, gv in r["groups"].items():
            print(f"    group {g}: panels={gv['n_panels']} codas={gv['n_codas']} delta_r={gv['delta_r']:+.6f} pos={gv['n_pos']}/{gv['n_panels']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
