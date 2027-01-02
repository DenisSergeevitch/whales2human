#!/usr/bin/env python3
"""Independent stdlib-only verifier for experiments/partner-bout-termination/results.json.

Zero imports from score.py. No hardcoded local user paths.
"""

from __future__ import annotations

import argparse
import collections
import csv
import hashlib
import json
import math
import os
import pathlib
import random
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
PAIRS_CSV = ROOT / "tools" / "coda-pairs.csv"
NO_ANSWER = ROOT / "tools" / "no_answer.py"
DEFAULT_JSON = ROOT / "experiments" / "partner-bout-termination" / "results.json"
DEFAULT_NULL_DIR = pathlib.Path("/tmp/partner_bout_termination_nulls")

BAD_TYPES = frozenset({"", "NA", "N/A", "NAN", "NONE", "NOISE"})
SW106A_CUTOFF_S = 30625.0  # tools/s06.py:31

_MONTH_NUM = {
    "ינו": 1, "ינואר": 1, "JAN": 1,
    "פבר": 2, "פברואר": 2, "FEB": 2,
    "מרץ": 3, "מרס": 3, "MAR": 3,
    "אפר": 4, "אפריל": 4, "APR": 4,
    "מאי": 5, "MAY": 5,
    "יונ": 6, "יוני": 6, "JUN": 6,
    "יול": 7, "יולי": 7, "JUL": 7,
    "אוג": 8, "אוגוסט": 8, "AUG": 8,
    "ספט": 9, "ספטמבר": 9, "SEP": 9,
    "אוק": 10, "אוקטובר": 10, "OCT": 10,
    "נוב": 11, "נובמבר": 11, "NOV": 11,
    "דצמ": 12, "דצמבר": 12, "DEC": 12,
}


def canonical_iso_date(raw: str) -> str:
    s = (raw or "").strip()
    if not s:
        return ""
    toks = s.split("-")
    if len(toks) != 3:
        raise ValueError(f"Bad date: {raw!r}")
    if len(toks[0]) == 4 and toks[0].isdigit():
        return f"{int(toks[0]):04d}-{int(toks[1]):02d}-{int(toks[2]):02d}"
    d_val = int(toks[0])
    m_raw = toks[1].strip()
    if m_raw.isdigit():
        m_val = int(m_raw)
    else:
        m_val = _MONTH_NUM.get(m_raw) or _MONTH_NUM.get(m_raw.upper()) or 0
        if not m_val:
            raise ValueError(f"Unknown month: {raw!r}")
    y_val = int(toks[2])
    return f"{y_val:04d}-{m_val:02d}-{d_val:02d}"


def find_data_dir(explicit: pathlib.Path | None) -> pathlib.Path:
    if explicit is not None:
        return explicit
    for env_key in ("DATA_DIR", "WHALES_DATA_DIR"):
        v = os.environ.get(env_key)
        if v:
            return pathlib.Path(v)
    for anc in (ROOT.parent, ROOT.parent.parent, pathlib.Path.home()):
        cand = anc / "whales2human-inputs"
        if (cand / "S19A" / "dswp-2014-2016-retagged-maor-2025.csv").is_file():
            return cand
    sys.exit("Could not locate external data directory; pass --data-dir or set DATA_DIR.")


def file_sha256(p: pathlib.Path) -> str:
    digest = hashlib.sha256()
    with p.open("rb") as fh:
        while True:
            buf = fh.read(65536)
            if not buf:
                break
            digest.update(buf)
    return digest.hexdigest()


def cholesky_solve(mat: list[list[float]], rhs: list[float]) -> list[float] | None:
    """Solve symmetric positive-definite system M x = b via Cholesky factorization."""
    n = len(rhs)
    chol = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1):
            acc = mat[i][j] - sum(chol[i][k] * chol[j][k] for k in range(j))
            if i == j:
                if acc <= 1e-12:
                    return None
                chol[i][j] = math.sqrt(acc)
            else:
                chol[i][j] = acc / chol[j][j]
    # Forward solve L y = rhs
    y = [0.0] * n
    for i in range(n):
        y[i] = (rhs[i] - sum(chol[i][k] * y[k] for k in range(i))) / chol[i][i]
    # Backward solve L^T x = y
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        x[i] = (y[i] - sum(chol[k][i] * x[k] for k in range(i + 1, n))) / chol[i][i]
    return x


def read_second_lines(pairs_path: pathlib.Path) -> set[int]:
    out: set[int] = set()
    with pairs_path.open("r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            if r["table"] == "S19A":
                ct = int(r["click_twice"]) if r["click_twice"] else 0
                out.add(ct if ct else max(int(r["line"]), int(r["other_line"])))
    return out


def to_float(s: str | None) -> float | None:
    if s is None:
        return None
    t = s.strip()
    if not t:
        return None
    try:
        v = float(t)
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def clean_label(s: str | None) -> str | None:
    t = (s or "").strip()
    return None if t.upper() in BAD_TYPES else t


def read_and_clean(
    csv_path: pathlib.Path,
    second_lines: set[int] | None = None,
    drop_second_early: bool = False,
    normalize_dates: bool = True,
) -> tuple[list[dict], dict[str, int], set[tuple[str, float, float, int]]]:
    grouped: dict[str, list[dict]] = collections.defaultdict(list)
    total = 0
    valid = 0
    early_dropped = 0
    focal_second_keys: set[tuple[str, float, float, int]] = set()

    with csv_path.open("r", encoding="utf-8", newline="") as fh:
        for idx, row in enumerate(csv.DictReader(fh), start=2):
            total += 1
            tag = (row.get("Tag") or "").strip()
            raw_date = (row.get("Date") or "").strip()
            t0 = to_float(row.get("TsTo"))
            dur = to_float(row.get("Duration"))
            foc_f = to_float(row.get("Focal"))
            nc_f = to_float(row.get("nClicks"))
            if not tag or not raw_date or t0 is None or dur is None or dur <= 0.0 or foc_f not in (0.0, 1.0) or nc_f is None:
                continue
            date = canonical_iso_date(raw_date) if normalize_dates else raw_date
            foc = int(foc_f)
            nc = int(round(nc_f))
            in_sec = bool(second_lines is not None and idx in second_lines)
            key = (tag, round(t0, 4), round(dur, 6), nc)
            if in_sec and foc == 1:
                focal_second_keys.add(key)
            if drop_second_early and in_sec:
                early_dropped += 1
                continue
            gaps = []
            for j in range(1, min(max(nc - 1, 0), 40) + 1):
                g = to_float(row.get(f"ICI{j}"))
                if g is not None and g > 0.0:
                    gaps.append(g)
            grouped[tag].append(
                {
                    "idx": idx,
                    "tag": tag,
                    "date": date,
                    "t0": t0,
                    "dur": dur,
                    "foc": foc,
                    "nc": nc,
                    "gaps": gaps,
                    "guy": clean_label(row.get("guy_coda_type")),
                    "dt": clean_label(row.get("decision_tree_coda_type")),
                    "key": key,
                }
            )
            valid += 1

    kept_all: list[dict] = []
    single_dups = 0
    for tag in sorted(grouped):
        arr = sorted(grouped[tag], key=lambda item: (item["t0"], item["idx"]))
        kept: list[dict] = []
        for item in arr:
            if kept:
                p = kept[-1]
                exact = abs(item["t0"] - p["t0"]) <= 1e-9 and abs(item["dur"] - p["dur"]) <= 1e-9 and item["nc"] == p["nc"]
                near = (
                    abs(item["t0"] - p["t0"]) <= 0.15
                    and item["nc"] == p["nc"]
                    and len(item["gaps"]) == len(p["gaps"]) > 0
                    and all(abs(u - v) <= 0.005 for u, v in zip(item["gaps"], p["gaps"]))
                )
                if exact or near:
                    single_dups += 1
                    continue
            kept.append(item)
        kept_all.extend(kept)

    stats = {
        "total_csv_rows": total,
        "valid_rows": valid,
        "single_tag_dups_removed": single_dups,
        "cross_tag_pre_timeline_removed": early_dropped,
    }
    return kept_all, stats, focal_second_keys


def extract_events(
    rows: list[dict],
    focal_second_keys: set[tuple[str, float, float, int]],
    t_stop: float,
    win_max: float = 10.0,
) -> tuple[list[dict], dict[str, int]]:
    by_tag: dict[str, list[dict]] = collections.defaultdict(list)
    for r in rows:
        by_tag[r["tag"]].append(r)

    out: list[dict] = []
    c_foc = 0
    c_part = 0
    c_excl = 0
    c_stops = 0
    c_inf_stops = 0
    c_overlap = 0
    c_sw106a_post = 0

    for tag in sorted(by_tag):
        trows = by_tag[tag]
        focals = sorted((r for r in trows if r["foc"] == 1), key=lambda r: (r["t0"], r["idx"]))
        others = sorted((r for r in trows if r["foc"] == 0), key=lambda r: (r["t0"], r["idx"]))
        c_foc += len(focals)

        pos = 0
        for i, f in enumerate(focals):
            if i == 0 or (f["t0"] - focals[i - 1]["t0"]) > t_stop:
                pos = 1
            else:
                pos += 1
            t_next = focals[i + 1]["t0"] if i + 1 < len(focals) else math.inf
            stop = 1 if (t_next - f["t0"]) > t_stop else 0

            # Direct scan for earliest partner in (t0, min(t0 + win_max, t_next))
            partner = None
            for o in others:
                lag = o["t0"] - f["t0"]
                if lag <= 0.0:
                    continue
                if lag > win_max or o["t0"] >= t_next:
                    break
                partner = o
                break
            if partner is None:
                continue
            c_part += 1
            if f["key"] in focal_second_keys:
                c_excl += 1
                continue
            if stop == 1:
                c_stops += 1
                if math.isinf(t_next):
                    c_inf_stops += 1
            if t_next < partner["t0"] + partner["dur"]:
                c_overlap += 1
            if tag == "sw106a" and (f["t0"] >= SW106A_CUTOFF_S or partner["t0"] >= SW106A_CUTOFF_S):
                c_sw106a_post += 1
            lp = math.log(pos)
            out.append(
                {
                    "date": f["date"],
                    "stratum": (f["date"], tag),
                    "stop": float(stop),
                    "lp": lp,
                    "lp2": lp * lp,
                    "lag": partner["t0"] - f["t0"],
                    "ln_dur_f": math.log(f["dur"]),
                    "ln_dur_p": math.log(partner["dur"]),
                    "guy_f": f["guy"],
                    "guy_p": partner["guy"],
                    "dt_f": f["dt"],
                    "dt_p": partner["dt"],
                }
            )
    return out, {
        "n_focal_total": c_foc,
        "n_focal_with_partner": c_part,
        "n_focal_excluded_cross_tag": c_excl,
        "n_events_final": len(out),
        "n_stops_total": c_stops,
        "n_stops_final_annotation_inf_gap": c_inf_stops,
        "n_next_focal_precedes_partner_end": c_overlap,
        "n_sw106a_post_detachment": c_sw106a_post,
    }


def quantile(xs: list[float], q: float) -> float:
    k = q * (len(xs) - 1)
    lo = int(math.floor(k))
    hi = int(math.ceil(k))
    return xs[lo] if lo == hi else xs[lo] + (k - lo) * (xs[hi] - xs[lo])


def run_fe_ols_full(
    recs: list[tuple[str, tuple[str, str], float, list[float]]],
    seed_boot: int,
    seed_perm: int,
    n_boot: int,
    n_perm: int,
    alpha: float,
) -> dict:
    p = len(recs[0][3])
    dates = sorted({r[0] for r in recs})
    strata = sorted({r[1] for r in recs})

    # Demean within (Date, Tag) and aggregate per Date
    by_s: dict[tuple[str, str], list[tuple[str, float, list[float]]]] = collections.defaultdict(list)
    for d, st, y, xv in recs:
        by_s[st].append((d, y, xv))

    date_m: dict[str, list[list[float]]] = {d: [[0.0] * p for _ in range(p)] for d in dates}
    date_v: dict[str, list[float]] = {d: [0.0] * p for d in dates}
    all_m = [[0.0] * p for _ in range(p)]
    all_v = [0.0] * p

    strat_dm: list[tuple[list[float], list[float], list[list[float]]]] = []
    for st in strata:
        items = by_s[st]
        m = len(items)
        if m < 2:
            continue
        d = items[0][0]
        my = sum(it[1] for it in items) / m
        mx = [sum(it[2][j] for it in items) / m for j in range(p)]
        xd_col, yd_col, zd_cols = [], [], []
        for _, y, xv in items:
            yd = y - my
            xd = [xv[j] - mx[j] for j in range(p)]
            xd_col.append(xd[0])
            yd_col.append(yd)
            zd_cols.append(xd[1:])
            for i in range(p):
                date_v[d][i] += xd[i] * yd
                all_v[i] += xd[i] * yd
                for j in range(p):
                    prod = xd[i] * xd[j]
                    date_m[d][i][j] += prod
                    all_m[i][j] += prod
        strat_dm.append((xd_col, yd_col, zd_cols))

    obs_coef = cholesky_solve(all_m, all_v)
    beta_obs = obs_coef[0] if obs_coef is not None else None

    # Date-cluster bootstrap
    rb = random.Random(seed_boot)
    bvals: list[float] = []
    for _ in range(n_boot):
        picked = [rb.choice(dates) for _ in range(len(dates))]
        bm = [[0.0] * p for _ in range(p)]
        bv = [0.0] * p
        for d in picked:
            dm, dv = date_m[d], date_v[d]
            for i in range(p):
                bv[i] += dv[i]
                for j in range(p):
                    bm[i][j] += dm[i][j]
        c = cholesky_solve(bm, bv)
        if c is not None:
            bvals.append(c[0])
    bvals.sort()
    lo, hi = quantile(bvals, 0.025), quantile(bvals, 0.975)
    ci_ex = bool(lo > 0.0 or hi < 0.0)

    # LODO
    lodo: dict[str, float | None] = {}
    for d in dates:
        lm = [[all_m[i][j] - date_m[d][i][j] for j in range(p)] for i in range(p)]
        lv = [all_v[i] - date_v[d][i] for i in range(p)]
        c = cholesky_solve(lm, lv)
        lodo[d] = c[0] if c is not None else None
    lodo_ok = bool(beta_obs is not None and len(dates) >= 2 and all(v is not None and v * beta_obs > 0.0 for v in lodo.values()))

    # Within-stratum permutation
    rp = random.Random(seed_perm)
    zz = [[all_m[i][j] for j in range(1, p)] for i in range(1, p)]
    zy = [all_v[i] for i in range(1, p)]
    ex = 0
    vp = 0
    aobs = abs(beta_obs) if beta_obs is not None else math.inf
    for _ in range(n_perm):
        sxx = 0.0
        sxy = 0.0
        sxz = [0.0] * (p - 1)
        for xd_col, yd_col, zd_cols in strat_dm:
            xp = xd_col[:]
            rp.shuffle(xp)
            for u, yv, zv in zip(xp, yd_col, zd_cols):
                sxx += u * u
                sxy += u * yv
                for k in range(p - 1):
                    sxz[k] += u * zv[k]
        pm = [[0.0] * p for _ in range(p)]
        pm[0][0] = sxx
        for k in range(p - 1):
            pm[0][k + 1] = sxz[k]
            pm[k + 1][0] = sxz[k]
            for j in range(p - 1):
                pm[k + 1][j + 1] = zz[k][j]
        c = cholesky_solve(pm, [sxy] + zy)
        if c is not None:
            vp += 1
            if abs(c[0]) >= aobs - 1e-15:
                ex += 1
    p_perm = (1 + ex) / (vp + 1)

    return {
        "n_events": len(recs),
        "n_dates": len(dates),
        "n_strata": len(strata),
        "stop_rate": sum(r[2] for r in recs) / len(recs),
        "beta": beta_obs,
        "ci_95": [lo, hi],
        "ci_excludes_zero": ci_ex,
        "p_perm": p_perm,
        "lodo_same_sign": lodo_ok,
        "lodo_by_date": lodo,
        "passed_real_gate": bool(beta_obs is not None and ci_ex and p_perm < alpha and lodo_ok),
    }


def ridge_logit(recs: list[tuple[str, tuple[str, str], float, list[float]]], lam: float = 1e-4) -> dict:
    strata = sorted({r[1] for r in recs})
    s_idx = {st: i for i, st in enumerate(strata)}
    p = len(recs[0][3])
    dim = p + len(strata)
    w = [0.0] * dim
    conv = False
    for _ in range(35):
        h = [[0.0] * dim for _ in range(dim)]
        g = [0.0] * dim
        for i in range(dim):
            h[i][i] = lam
            g[i] = -lam * w[i]
        for _, st, y, xv in recs:
            si = p + s_idx[st]
            eta = max(-30.0, min(30.0, w[si] + sum(w[j] * xv[j] for j in range(p))))
            pr = 1.0 / (1.0 + math.exp(-eta))
            wt = max(pr * (1.0 - pr), 1e-9)
            err = y - pr
            g[si] += err
            h[si][si] += wt
            for j in range(p):
                g[j] += err * xv[j]
                h[j][si] += wt * xv[j]
                h[si][j] += wt * xv[j]
                for k in range(p):
                    h[j][k] += wt * xv[j] * xv[k]
        delta = cholesky_solve(h, g)
        if delta is None:
            return {"converged": False, "beta_logit": None}
        for i in range(dim):
            w[i] += delta[i]
        if max(abs(v) for v in delta) < 1e-8:
            conv = True
            break
    return {"converged": conv, "beta_logit": w[0]}


def build_pred_recs(events: list[dict], pred: str, use_dt: bool = False, extra: bool = False) -> list[tuple[str, tuple[str, str], float, list[float]]]:
    out = []
    for e in events:
        if pred == "ln_dur_partner":
            x = e["ln_dur_p"]
        else:
            tf = e["dt_f"] if use_dt else e["guy_f"]
            tp = e["dt_p"] if use_dt else e["guy_p"]
            if tf is None or tp is None:
                continue
            x = 1.0 if tf == tp else 0.0
        cov = [x, e["lp"], e["lp2"]]
        if extra:
            cov.extend([e["ln_dur_f"], e["lag"]])
        out.append((e["date"], e["stratum"], e["stop"], cov))
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description="Independent verifier for partner-bout-termination.")
    ap.add_argument("--data-dir", type=pathlib.Path, default=None)
    ap.add_argument("--null-dir", type=pathlib.Path, default=DEFAULT_NULL_DIR)
    ap.add_argument("--score-json", type=pathlib.Path, default=DEFAULT_JSON)
    args = ap.parse_args()

    data_dir = find_data_dir(args.data_dir)
    rep = json.loads(args.score_json.read_text(encoding="utf-8"))

    # 1. Verify hashes
    s19a = data_dir / "S19A" / "dswp-2014-2016-retagged-maor-2025.csv"
    s01_d = data_dir / "S01" / "sperm-whale-dialogues.csv"
    s01_dom = data_dir / "S01" / "DominicaCodas.csv"
    for key, path in (("S19A", s19a), ("S01_dialogues", s01_d), ("S01_dominica", s01_dom)):
        got = file_sha256(path)
        assert got == rep["sha256"][key], f"Hash mismatch for {key}"

    # Ensure null worlds exist
    for world in ("turned", "family"):
        if any(not (args.null_dir / f"{world}{s:02d}" / "retag.csv").is_file() for s in range(1, 21)):
            subprocess.run(
                [sys.executable, "-I", str(NO_ANSWER), str(args.null_dir), str(s19a), str(s01_d), str(s01_dom), "--world", world, "--tables", "20", "--first", "1"],
                check=True,
            )

    cfg = rep["config"]
    seeds = cfg["seeds"]
    max_diff = 0.0

    def chk_float(label: str, a: float, b: float, tol: float = 1e-10) -> None:
        nonlocal max_diff
        d = abs(a - b)
        if d > max_diff:
            max_diff = d
        assert d <= tol, f"Mismatch on {label}: check={a} vs report={b} (diff={d})"

    def chk_eval(label: str, got: dict, exp: dict) -> None:
        for k in ("n_events", "n_dates", "n_strata", "ci_excludes_zero", "lodo_same_sign", "passed_real_gate"):
            assert got[k] == exp[k], f"{label}.{k}: {got[k]} != {exp[k]}"
        chk_float(f"{label}.stop_rate", got["stop_rate"], exp["stop_rate"])
        chk_float(f"{label}.beta", got["beta"], exp["beta"])
        chk_float(f"{label}.ci_low", got["ci_95"][0], exp["ci_95"][0])
        chk_float(f"{label}.ci_high", got["ci_95"][1], exp["ci_95"][1])
        chk_float(f"{label}.p_perm", got["p_perm"], exp["p_perm"])
        if "lodo_by_date" in exp:
            for d, v in exp["lodo_by_date"].items():
                chk_float(f"{label}.lodo.{d}", got["lodo_by_date"][d], v)

    second_lines = read_second_lines(PAIRS_CSV)
    assert len(second_lines) == rep["coda_pairs_second_count"]

    real_rows, load_stats, fkeys = read_and_clean(s19a, second_lines=second_lines)
    assert load_stats == rep["real_load_stats"], f"Load stats mismatch: {load_stats} vs {rep['real_load_stats']}"
    assert len(fkeys) == rep["cross_tag_focal_keys_count"]

    # 2. Verify all 40 null worlds
    for world in ("turned", "family"):
        fa = {"ln_dur_partner": 0, "type_match": 0}
        for s in range(1, 21):
            w_csv = args.null_dir / f"{world}{s:02d}" / "retag.csv"
            w_rows, _, _ = read_and_clean(w_csv)
            w_ev, w_cnt = extract_events(w_rows, fkeys, t_stop=cfg["primary_t_stop_s"])
            w_rep = rep["null_calibration"][world]["worlds"][s - 1]
            assert w_rep["world"] == f"{world}{s:02d}"
            assert w_cnt["n_events_final"] == w_rep["n_events"]
            for pred in ("ln_dur_partner", "type_match"):
                recs = build_pred_recs(w_ev, pred)
                got = run_fe_ols_full(recs, seeds[pred]["boot"], seeds[pred]["perm"], cfg["n_boot"], cfg["n_perm"], cfg["bonferroni_alpha"])
                exp_w = w_rep["predictors"][pred]
                for k in ("n_events", "n_dates", "ci_excludes_zero", "lodo_same_sign", "passed_real_gate"):
                    assert got[k] == exp_w[k], f"{world}{s:02d}.{pred}.{k} mismatch"
                chk_float(f"{world}{s:02d}.{pred}.beta", got["beta"], exp_w["beta"])
                chk_float(f"{world}{s:02d}.{pred}.ci0", got["ci_95"][0], exp_w["ci_95"][0])
                chk_float(f"{world}{s:02d}.{pred}.ci1", got["ci_95"][1], exp_w["ci_95"][1])
                chk_float(f"{world}{s:02d}.{pred}.p_perm", got["p_perm"], exp_w["p_perm"])
                if got["passed_real_gate"]:
                    fa[pred] += 1
        assert fa == rep["null_calibration"][world]["false_alarms"], f"FA mismatch in {world}: {fa}"

    # 3. Verify real primary
    real_ev, real_cnt = extract_events(real_rows, fkeys, t_stop=cfg["primary_t_stop_s"])
    assert real_cnt == rep["real_event_counts"]
    for pred in ("ln_dur_partner", "type_match"):
        recs = build_pred_recs(real_ev, pred)
        got = run_fe_ols_full(recs, seeds[pred]["boot"], seeds[pred]["perm"], cfg["n_boot"], cfg["n_perm"], cfg["bonferroni_alpha"])
        chk_eval(f"real.{pred}", got, rep["real_primary"][pred])

    # 4. Verify sensitivities
    for t_alt in (15.0, 60.0):
        ev_a, cnt_a = extract_events(real_rows, fkeys, t_stop=t_alt)
        skey = f"t_stop_{int(t_alt)}s"
        assert cnt_a == rep["sensitivities"][skey]["event_counts"]
        for pred in ("ln_dur_partner", "type_match"):
            got = run_fe_ols_full(build_pred_recs(ev_a, pred), seeds[pred]["boot"], seeds[pred]["perm"], cfg["n_boot"], cfg["n_perm"], cfg["bonferroni_alpha"])
            chk_eval(f"{skey}.{pred}", got, rep["sensitivities"][skey]["predictors"][pred])

    got_dt = run_fe_ols_full(build_pred_recs(real_ev, "type_match", use_dt=True), seeds["type_match"]["boot"], seeds["type_match"]["perm"], cfg["n_boot"], cfg["n_perm"], cfg["bonferroni_alpha"])
    chk_eval("dt_type", got_dt, rep["sensitivities"]["decision_tree_coda_type"])

    for pred in ("ln_dur_partner", "type_match"):
        got_ex = run_fe_ols_full(build_pred_recs(real_ev, pred, extra=True), seeds[pred]["boot"], seeds[pred]["perm"], cfg["n_boot"], cfg["n_perm"], cfg["bonferroni_alpha"])
        chk_eval(f"extra.{pred}", got_ex, rep["sensitivities"]["extra_controls_focal_dur_and_lag"][pred])
        got_lg = ridge_logit(build_pred_recs(real_ev, pred))
        assert got_lg["converged"] == rep["sensitivities"]["ridge_logistic_irls"][pred]["converged"]
        chk_float(f"logit.{pred}", got_lg["beta_logit"], rep["sensitivities"]["ridge_logistic_irls"][pred]["beta_logit"], tol=1e-7)

    pre_rows, pre_stats, _ = read_and_clean(s19a, second_lines=second_lines, drop_second_early=True)
    pre_ev, pre_cnt = extract_events(pre_rows, set(), t_stop=cfg["primary_t_stop_s"])
    assert pre_stats == rep["sensitivities"]["pre_timeline_cross_tag_dedup"]["load_stats"]
    assert pre_cnt == rep["sensitivities"]["pre_timeline_cross_tag_dedup"]["event_counts"]
    for pred in ("ln_dur_partner", "type_match"):
        got_pre = run_fe_ols_full(build_pred_recs(pre_ev, pred), seeds[pred]["boot"], seeds[pred]["perm"], cfg["n_boot"], cfg["n_perm"], cfg["bonferroni_alpha"])
        chk_eval(f"pre_dedup.{pred}", got_pre, rep["sensitivities"]["pre_timeline_cross_tag_dedup"]["predictors"][pred])

    # 5. Verify gates & verdict
    supported_any = False
    for pred in ("ln_dur_partner", "type_match"):
        g = rep["gates"][pred]
        r_ok = rep["real_primary"][pred]["passed_real_gate"]
        fa_t = rep["null_calibration"]["turned"]["false_alarms"][pred]
        fa_f = rep["null_calibration"]["family"]["false_alarms"][pred]
        n_ok = (fa_t <= cfg["max_null_false_alarms"]) and (fa_f <= cfg["max_null_false_alarms"])
        assert g["real_gate_pass"] == r_ok
        assert g["null_turned_false_alarms"] == fa_t
        assert g["null_family_false_alarms"] == fa_f
        assert g["null_gate_pass"] == n_ok
        assert g["predictor_supported"] == (r_ok and n_ok)
        if r_ok and n_ok:
            supported_any = True
    exp_verdict = "SUPPORTED_PARTNER_TERMINATION" if supported_any else "NULL_OR_NO_ANSWER_ARTIFACT"
    assert rep["verdict"] == exp_verdict, f"Verdict mismatch: {rep['verdict']} vs {exp_verdict}"

    print(f"CHECK_PASS max_diff={max_diff:.3e} verdict={exp_verdict}")


if __name__ == "__main__":
    main()
