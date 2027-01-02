#!/usr/bin/env python3
"""Score post-overlap acoustic and coda-type perturbation in focal sperm whales (S19A).

Implements the frozen pre-registered plan in experiments/post-overlap-perturbation/plan.md.
Standard library only. Pre-calibrates on 20 turned and 20 family no_answer.py null worlds
before scoring real S19A.
"""

import argparse
import csv
import hashlib
import json
import math
import random
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

EXPECTED_SHA = {
    "S19A": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "dialogues": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    "DominicaCodas": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
}

BOOT_REPS = 2000
PERM_REPS = 2000
BOOT_SEED = 20261228
PERM_SEED = 20261229
ALPHA_BONF = 0.05 / 3.0
MAX_GAP_S = 10.0
ESTIMANDS = ("P1_Delta_tempo", "P2_Delta_abs_tempo", "P3_Delta_switch")
SW106A_CUTOFF_S = 30625.0

HEBREW_MONTHS = {
    "ינואר": "01",
    "פברואר": "02",
    "מרץ": "03",
    "אפריל": "04",
    "מאי": "05",
    "יוני": "06",
    "יולי": "07",
    "אוגוסט": "08",
    "ספטמבר": "09",
    "אוקטובר": "10",
    "נובמבר": "11",
    "דצמבר": "12",
}


def normalize_date(raw_date: str) -> str:
    """Normalize S19A Date strings (e.g. '02-מרץ-2015' -> '02-03-2015') to canonical DD-MM-YYYY."""
    s = raw_date.strip()
    parts = s.split("-")
    if len(parts) == 3 and len(parts[2]) == 4 and parts[2].isdigit():
        day, mon, yr = parts
        mon_num = HEBREW_MONTHS.get(mon, mon)
        if day.isdigit() and mon_num.isdigit():
            return f"{int(day):02d}-{int(mon_num):02d}-{yr}"
    return s


def load_s06_attachment_cutoffs(repo_root: Path) -> dict[str, float]:
    """Load tag attachment cutoffs from tools/s06.py END, mapped to S19A short Tag names (e.g. sw106a)."""
    import importlib.util

    s06_path = repo_root / "tools" / "s06.py"
    spec = importlib.util.spec_from_file_location("s06_cutoffs", s06_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Could not load {s06_path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    cutoffs: dict[str, float] = {}
    for full_tag, sec in mod.END.items():
        short = "sw" + full_tag.split("_", 1)[1] if "_" in full_tag else full_tag
        cutoffs[short] = float(sec)
    if cutoffs.get("sw106a") != SW106A_CUTOFF_S:
        raise RuntimeError(f"Expected sw106a cutoff {SW106A_CUTOFF_S}, got {cutoffs.get('sw106a')}")
    return cutoffs


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_excluded_coda_nums(s19a_path: Path, coda_pairs_path: Path) -> tuple[set[int], set[str]]:
    """Map tools/coda-pairs.csv S19A second-copy line numbers to stable codaNUM2018 IDs."""
    excluded_lines: set[int] = set()
    with coda_pairs_path.open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if r["table"] == "S19A":
                ct = int(r["click_twice"] or 0)
                line = int(r["line"])
                other = int(r["other_line"])
                excluded_lines.add(ct if ct else max(line, other))

    excluded_nums: set[str] = set()
    with s19a_path.open("r", encoding="utf-8", newline="") as f:
        for line_no, r in enumerate(csv.DictReader(f), start=2):
            if line_no in excluded_lines:
                excluded_nums.add(r["codaNUM2018"])
    return excluded_lines, excluded_nums


def parse_rows(csv_path: Path, normalize_dates: bool = True) -> list[dict]:
    rows = []
    with csv_path.open("r", encoding="utf-8", newline="") as f:
        for idx, r in enumerate(csv.DictReader(f)):
            tsto = float(r["TsTo"])
            dur = float(r["Duration"])
            date_val = normalize_date(r["Date"]) if normalize_dates else r["Date"]
            rows.append(
                {
                    "orig_idx": idx,
                    "Tag": r["Tag"],
                    "Date": date_val,
                    "Bout": r["Bout"],
                    "Whale": r["Whale"],
                    "Focal": r["Focal"].strip(),
                    "TsTo": tsto,
                    "Duration": dur,
                    "End": tsto + dur,
                    "nClicks": int(float(r["nClicks"])) if r["nClicks"] else 0,
                    "codaNUM2018": r["codaNUM2018"],
                    "guy_coda_type": r["guy_coda_type"].strip(),
                    "decision_tree_coda_type": r["decision_tree_coda_type"].strip(),
                    "overlap_pair": r.get("overlap_pair", "").strip(),
                }
            )
    return rows


def remove_single_tag_duplicates(rows: list[dict]) -> tuple[list[dict], int]:
    """Within each Tag, drop later row of near-identical single-tag duplicates."""
    by_tag: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        by_tag[r["Tag"]].append(r)

    dropped_ids: set[int] = set()
    for tag, tag_rows in by_tag.items():
        ordered = sorted(tag_rows, key=lambda x: (x["TsTo"], x["orig_idx"]))
        kept: list[dict] = []
        for r in ordered:
            is_dup = False
            for prev in reversed(kept):
                if r["TsTo"] - prev["TsTo"] >= 0.05:
                    break
                if (
                    r["Focal"] == prev["Focal"]
                    and r["Whale"] == prev["Whale"]
                    and r["nClicks"] == prev["nClicks"]
                    and abs(r["Duration"] - prev["Duration"]) < 0.05
                ):
                    is_dup = True
                    break
            if is_dup:
                dropped_ids.add(r["orig_idx"])
            else:
                kept.append(r)

    cleaned = [r for r in rows if r["orig_idx"] not in dropped_ids]
    return cleaned, len(dropped_ids)


def extract_transitions(
    rows: list[dict],
    excluded_nums: set[str],
    type_col: str = "guy_coda_type",
    max_gap_s: float = MAX_GAP_S,
    attachment_cutoffs: dict[str, float] | None = None,
) -> tuple[list[dict], dict]:
    """Compute timestamp overlaps on all tag rows, then extract deduplicated focal-role transitions."""
    post_detachment_rows_excluded = 0
    if attachment_cutoffs is not None:
        filtered = []
        for r in rows:
            cutoff = attachment_cutoffs.get(r["Tag"])
            if cutoff is not None and r["TsTo"] >= cutoff:
                post_detachment_rows_excluded += 1
                continue
            filtered.append(r)
        working_rows = filtered
    else:
        working_rows = rows

    cleaned, single_tag_dups = remove_single_tag_duplicates(working_rows)

    # Index non-focal annotation-role intervals by Tag (keeping all rows on tag T for acoustic overlap)
    nonfocal_by_tag: dict[str, list[tuple[float, float, int]]] = defaultdict(list)
    for r in cleaned:
        if r["Focal"] != "1.0":
            nonfocal_by_tag[r["Tag"]].append((r["TsTo"], r["End"], r["orig_idx"]))
    for tag in nonfocal_by_tag:
        nonfocal_by_tag[tag].sort()

    # Group focal-role rows with Duration > 0 by (Date, Tag, Bout, Whale)
    focal_groups: dict[tuple[str, str, str, str], list[dict]] = defaultdict(list)
    focal_total = 0
    for r in cleaned:
        if r["Focal"] == "1.0" and r["Duration"] > 0.0:
            focal_total += 1
            focal_groups[(r["Date"], r["Tag"], r["Bout"], r["Whale"])].append(r)

    transitions: list[dict] = []
    excluded_two_tag_transitions = 0
    overlap_pair_col_count = 0

    for key in sorted(focal_groups):
        seq = sorted(focal_groups[key], key=lambda x: (x["TsTo"], x["orig_idx"]))
        tag = key[1]
        nf_intervals = nonfocal_by_tag.get(tag, [])
        for a, b in zip(seq, seq[1:]):
            gap = b["TsTo"] - a["End"]
            if not (0.0 < gap <= max_gap_s):
                continue
            ct_a = a[type_col]
            ct_b = b[type_col]
            if not ct_a or not ct_b:
                continue
            if a["codaNUM2018"] in excluded_nums:
                excluded_two_tag_transitions += 1
                continue

            # Symmetric interval overlap with any non-focal coda on the same tag
            a_start, a_end, a_idx = a["TsTo"], a["End"], a["orig_idx"]
            overlapped = 0
            for nf_start, nf_end, nf_idx in nf_intervals:
                if nf_start >= a_end:
                    break
                if nf_idx != a_idx and nf_end > a_start:
                    overlapped = 1
                    break

            if a["overlap_pair"]:
                overlap_pair_col_count += 1

            d_tempo = math.log(b["Duration"]) - math.log(a["Duration"])
            transitions.append(
                {
                    "Date": a["Date"],
                    "Tag": a["Tag"],
                    "CodaType": ct_a,
                    "overlapped": overlapped,
                    "d_tempo": d_tempo,
                    "abs_tempo": abs(d_tempo),
                    "switch": 1.0 if ct_b != ct_a else 0.0,
                    "gap": gap,
                }
            )

    meta = {
        "total_rows": len(rows),
        "post_detachment_rows_excluded": post_detachment_rows_excluded,
        "single_tag_dups_removed": single_tag_dups,
        "focal_rows": focal_total,
        "excluded_two_tag_transitions": excluded_two_tag_transitions,
        "eligible_transitions": len(transitions),
        "overlapped_transitions": sum(t["overlapped"] for t in transitions),
        "non_overlapped_transitions": sum(1 - t["overlapped"] for t in transitions),
        "overlap_pair_col_count": overlap_pair_col_count,
    }
    return transitions, meta


def compute_stratified_estimates(transitions: list[dict]) -> tuple[dict[str, float | None], dict]:
    strata: dict[tuple[str, str, str], list[dict]] = defaultdict(list)
    for t in transitions:
        strata[(t["Date"], t["Tag"], t["CodaType"])].append(t)

    w_sum = 0.0
    num = [0.0, 0.0, 0.0]
    informative_strata = 0
    informative_transitions = 0
    informative_overlapped = 0
    informative_dates: set[str] = set()

    for key, items in strata.items():
        ov = [x for x in items if x["overlapped"] == 1]
        no = [x for x in items if x["overlapped"] == 0]
        n1, n0 = len(ov), len(no)
        if n1 == 0 or n0 == 0:
            continue
        w = (n1 * n0) / (n1 + n0)
        informative_strata += 1
        informative_transitions += n1 + n0
        informative_overlapped += n1
        informative_dates.add(key[0])
        w_sum += w
        num[0] += w * (sum(x["d_tempo"] for x in ov) / n1 - sum(x["d_tempo"] for x in no) / n0)
        num[1] += w * (sum(x["abs_tempo"] for x in ov) / n1 - sum(x["abs_tempo"] for x in no) / n0)
        num[2] += w * (sum(x["switch"] for x in ov) / n1 - sum(x["switch"] for x in no) / n0)

    if w_sum == 0.0:
        est = {k: None for k in ESTIMANDS}
    else:
        est = {k: num[i] / w_sum for i, k in enumerate(ESTIMANDS)}

    info = {
        "total_strata": len(strata),
        "informative_strata": informative_strata,
        "informative_transitions": informative_transitions,
        "informative_overlapped": informative_overlapped,
        "informative_non_overlapped": informative_transitions - informative_overlapped,
        "informative_dates": sorted(informative_dates),
        "n_informative_dates": len(informative_dates),
        "total_weight": w_sum,
    }
    return est, info


def percentile(sorted_vals: list[float], q: float) -> float:
    n = len(sorted_vals)
    pos = q * (n - 1)
    lo = math.floor(pos)
    hi = math.ceil(pos)
    if lo == hi:
        return sorted_vals[lo]
    return sorted_vals[lo] + (pos - lo) * (sorted_vals[hi] - sorted_vals[lo])


def date_cluster_bootstrap(transitions: list[dict], reps: int = BOOT_REPS, seed: int = BOOT_SEED) -> dict:
    """Resample all dates with >=1 eligible transition and refit stratified estimator."""
    all_dates = sorted({t["Date"] for t in transitions})
    strata_by_date: dict[str, list[tuple[float, float, float, float]]] = {d: [] for d in all_dates}

    strata: dict[tuple[str, str, str], list[dict]] = defaultdict(list)
    for t in transitions:
        strata[(t["Date"], t["Tag"], t["CodaType"])].append(t)

    for (d, tag, ct), items in strata.items():
        ov = [x for x in items if x["overlapped"] == 1]
        no = [x for x in items if x["overlapped"] == 0]
        n1, n0 = len(ov), len(no)
        if n1 == 0 or n0 == 0:
            continue
        w = (n1 * n0) / (n1 + n0)
        d0 = sum(x["d_tempo"] for x in ov) / n1 - sum(x["d_tempo"] for x in no) / n0
        d1 = sum(x["abs_tempo"] for x in ov) / n1 - sum(x["abs_tempo"] for x in no) / n0
        d2 = sum(x["switch"] for x in ov) / n1 - sum(x["switch"] for x in no) / n0
        strata_by_date[d].append((w, w * d0, w * d1, w * d2))

    # Per-date exact totals (algebraically identical to refitting on duplicated date clusters)
    date_totals = []
    for d in all_dates:
        s_list = strata_by_date[d]
        date_totals.append(
            (
                sum(x[0] for x in s_list),
                sum(x[1] for x in s_list),
                sum(x[2] for x in s_list),
                sum(x[3] for x in s_list),
            )
        )

    n_dates = len(all_dates)
    rng = random.Random(seed)
    draws: list[list[float]] = [[], [], []]
    valid = 0

    for _ in range(reps):
        w_tot = 0.0
        n0 = 0.0
        n1 = 0.0
        n2 = 0.0
        for _ in range(n_dates):
            wt, a0, a1, a2 = date_totals[rng.randrange(n_dates)]
            w_tot += wt
            n0 += a0
            n1 += a1
            n2 += a2
        if w_tot > 0.0:
            valid += 1
            draws[0].append(n0 / w_tot)
            draws[1].append(n1 / w_tot)
            draws[2].append(n2 / w_tot)

    out = {"n_dates_resampled": n_dates, "reps": reps, "valid_boot_draws": valid, "ci95": {}}
    for i, name in enumerate(ESTIMANDS):
        if valid == 0:
            out["ci95"][name] = [None, None]
        else:
            svals = sorted(draws[i])
            out["ci95"][name] = [percentile(svals, 0.025), percentile(svals, 0.975)]
    return out


def within_stratum_permutation(
    transitions: list[dict],
    obs_est: dict[str, float | None],
    reps: int = PERM_REPS,
    seed: int = PERM_SEED,
) -> dict:
    """Permute overlapped labels independently within each informative (Date, Tag, CodaType) stratum."""
    strata: dict[tuple[str, str, str], list[dict]] = defaultdict(list)
    for t in transitions:
        strata[(t["Date"], t["Tag"], t["CodaType"])].append(t)

    inf_strata = []
    w_sum = 0.0
    for key in sorted(strata):
        items = strata[key]
        n1 = sum(x["overlapped"] for x in items)
        n = len(items)
        n0 = n - n1
        if n1 == 0 or n0 == 0:
            continue
        w = (n1 * n0) / n
        w_sum += w
        ys = [(x["d_tempo"], x["abs_tempo"], x["switch"]) for x in items]
        t0 = sum(y[0] for y in ys)
        t1 = sum(y[1] for y in ys)
        t2 = sum(y[2] for y in ys)
        inf_strata.append((n, n1, n0, w, ys, t0, t1, t2))

    if w_sum == 0.0:
        return {"reps": reps, "p_perm": {k: None for k in ESTIMANDS}}

    rng = random.Random(seed)
    obs_abs = [abs(obs_est[k]) for k in ESTIMANDS]
    exceed = [0, 0, 0]

    for _ in range(reps):
        num0 = 0.0
        num1 = 0.0
        num2 = 0.0
        for n, n1, n0, w, ys, t0, t1, t2 in inf_strata:
            chosen = rng.sample(range(n), n1)
            s0 = 0.0
            s1 = 0.0
            s2 = 0.0
            for idx in chosen:
                y0, y1, y2 = ys[idx]
                s0 += y0
                s1 += y1
                s2 += y2
            # mean1 - mean0 = s/n1 - (t - s)/n0 = s*(1/n1 + 1/n0) - t/n0
            # w * (mean1 - mean0) = s - (n1 / n) * t
            frac = n1 / n
            num0 += s0 - frac * t0
            num1 += s1 - frac * t1
            num2 += s2 - frac * t2
        if abs(num0 / w_sum) >= obs_abs[0] - 1e-15:
            exceed[0] += 1
        if abs(num1 / w_sum) >= obs_abs[1] - 1e-15:
            exceed[1] += 1
        if abs(num2 / w_sum) >= obs_abs[2] - 1e-15:
            exceed[2] += 1

    return {
        "reps": reps,
        "p_perm": {k: (1 + exceed[i]) / (reps + 1) for i, k in enumerate(ESTIMANDS)},
    }


def lodo_sensitivity(transitions: list[dict], obs_est: dict[str, float | None], informative_dates: list[str]) -> dict:
    per_date = {}
    for d in informative_dates:
        sub = [t for t in transitions if t["Date"] != d]
        est, info = compute_stratified_estimates(sub)
        per_date[d] = {"estimates": est, "informative_strata": info["informative_strata"]}

    summary = {}
    for k in ESTIMANDS:
        vals = [per_date[d]["estimates"][k] for d in informative_dates if per_date[d]["estimates"][k] is not None]
        obs_val = obs_est[k]
        if not vals or obs_val is None:
            summary[k] = {"min": None, "max": None, "sign_preserved": False}
        else:
            if obs_val > 0:
                sign_ok = all(v > 0 for v in vals)
            elif obs_val < 0:
                sign_ok = all(v < 0 for v in vals)
            else:
                sign_ok = False
            summary[k] = {"min": min(vals), "max": max(vals), "sign_preserved": sign_ok}
    return {"per_date": per_date, "summary": summary}


def score_table(
    csv_path: Path,
    excluded_nums: set[str],
    type_col: str = "guy_coda_type",
    max_gap_s: float = MAX_GAP_S,
    run_lodo: bool = True,
    normalize_dates: bool = True,
    attachment_cutoffs: dict[str, float] | None = None,
) -> dict:
    rows = parse_rows(csv_path, normalize_dates=normalize_dates)
    transitions, meta = extract_transitions(
        rows,
        excluded_nums,
        type_col=type_col,
        max_gap_s=max_gap_s,
        attachment_cutoffs=attachment_cutoffs,
    )
    est, info = compute_stratified_estimates(transitions)
    boot = date_cluster_bootstrap(transitions)
    perm = within_stratum_permutation(transitions, est)
    res = {
        "meta": meta,
        "strata": info,
        "estimates": est,
        "bootstrap": boot,
        "permutation": perm,
    }
    if run_lodo:
        res["lodo"] = lodo_sensitivity(transitions, est, info["informative_dates"])
    return res


def ci_excludes_zero(ci: list[float | None]) -> bool:
    if ci[0] is None or ci[1] is None:
        return False
    return ci[0] > 0.0 or ci[1] < 0.0


def ensure_null_worlds(null_dir: Path, s19a: Path, dialogues: Path, dominica: Path, repo_root: Path) -> None:
    for world in ("turned", "family"):
        missing = [
            i for i in range(1, 21) if not (null_dir / f"{world}{i:02d}" / "retag.csv").exists()
        ]
        if missing:
            cmd = [
                sys.executable,
                "-I",
                str(repo_root / "tools" / "no_answer.py"),
                str(null_dir),
                str(s19a),
                str(dialogues),
                str(dominica),
                "--world",
                world,
                "--tables",
                "20",
                "--first",
                "1",
            ]
            subprocess.run(cmd, check=True)


def run_null_calibration(
    null_dir: Path,
    excluded_nums: set[str],
    normalize_dates: bool = True,
    attachment_cutoffs: dict[str, float] | None = None,
) -> dict:
    out = {}
    for world in ("turned", "family"):
        worlds_list = []
        alarms_by_est = {k: 0 for k in ESTIMANDS}
        any_alarm_worlds = 0
        vals_by_est = {k: [] for k in ESTIMANDS}

        for i in range(1, 21):
            w_name = f"{world}{i:02d}"
            retag_path = null_dir / w_name / "retag.csv"
            scored = score_table(
                retag_path,
                excluded_nums,
                run_lodo=False,
                normalize_dates=normalize_dates,
                attachment_cutoffs=attachment_cutoffs,
            )
            world_alarms = {}
            any_alarm = False
            for k in ESTIMANDS:
                est_val = scored["estimates"][k]
                p_val = scored["permutation"]["p_perm"][k]
                ci = scored["bootstrap"]["ci95"][k]
                alarm = (
                    est_val is not None
                    and p_val is not None
                    and p_val < ALPHA_BONF
                    and ci_excludes_zero(ci)
                )
                world_alarms[k] = alarm
                if alarm:
                    alarms_by_est[k] += 1
                    any_alarm = True
                if est_val is not None:
                    vals_by_est[k].append(est_val)
            if any_alarm:
                any_alarm_worlds += 1
            worlds_list.append(
                {
                    "world": w_name,
                    "eligible_transitions": scored["meta"]["eligible_transitions"],
                    "overlapped_transitions": scored["meta"]["overlapped_transitions"],
                    "informative_strata": scored["strata"]["informative_strata"],
                    "estimates": scored["estimates"],
                    "ci95": scored["bootstrap"]["ci95"],
                    "p_perm": scored["permutation"]["p_perm"],
                    "alarms": world_alarms,
                }
            )

        summary = {}
        for k in ESTIMANDS:
            vs = sorted(vals_by_est[k])
            summary[k] = {
                "false_alarms": alarms_by_est[k],
                "n_worlds": 20,
                "calibration_pass": alarms_by_est[k] <= 2,
                "median": percentile(vs, 0.5) if vs else None,
                "min": vs[0] if vs else None,
                "max": vs[-1] if vs else None,
                "abs_max": max(abs(x) for x in vs) if vs else None,
            }

        out[world] = {
            "any_estimand_false_alarms": any_alarm_worlds,
            "summary": summary,
            "worlds": worlds_list,
        }
    return out


def evaluate_decision(real_res: dict, null_cal: dict) -> dict:
    per_estimand = {}
    any_supported = False
    for k in ESTIMANDS:
        obs = real_res["estimates"][k]
        ci = real_res["bootstrap"]["ci95"][k]
        p_val = real_res["permutation"]["p_perm"][k]
        lodo_ok = real_res["lodo"]["summary"][k]["sign_preserved"]

        turned_cal_ok = null_cal["turned"]["summary"][k]["calibration_pass"]
        family_cal_ok = null_cal["family"]["summary"][k]["calibration_pass"]
        cal_ok = turned_cal_ok and family_cal_ok

        turned_ge = sum(
            1
            for w in null_cal["turned"]["worlds"]
            if w["estimates"][k] is not None and obs is not None and abs(w["estimates"][k]) >= abs(obs)
        )
        family_ge = sum(
            1
            for w in null_cal["family"]["worlds"]
            if w["estimates"][k] is not None and obs is not None and abs(w["estimates"][k]) >= abs(obs)
        )
        exceeds_nulls = (turned_ge <= 1) and (family_ge <= 1)
        perm_ok = p_val is not None and p_val < ALPHA_BONF
        ci_ok = ci_excludes_zero(ci)

        supported = cal_ok and perm_ok and ci_ok and exceeds_nulls and lodo_ok
        if supported:
            any_supported = True
        per_estimand[k] = {
            "calibration_pass": cal_ok,
            "turned_false_alarms": null_cal["turned"]["summary"][k]["false_alarms"],
            "family_false_alarms": null_cal["family"]["summary"][k]["false_alarms"],
            "perm_pass": perm_ok,
            "ci95_excludes_zero": ci_ok,
            "turned_abs_ge_real": turned_ge,
            "family_abs_ge_real": family_ge,
            "exceeds_95pct_nulls": exceeds_nulls,
            "lodo_sign_preserved": lodo_ok,
            "supported": supported,
        }

    verdict = "SUPPORTED_PERTURBATION" if any_supported else "NULL_OR_NO_ANSWER_ARTIFACT"
    destination = (
        "theories/current/post-overlap-perturbation.md"
        if any_supported
        else "theories/failed/post-overlap-perturbation.md"
    )
    return {
        "verdict": verdict,
        "destination": destination,
        "alpha_bonferroni": ALPHA_BONF,
        "per_estimand": per_estimand,
    }


def self_test() -> None:
    """Synthetic verification: (1) null signal gives ~0 and high p; (2) planted signal is recovered."""
    rng = random.Random(12345)
    # 1. Planted signal across 10 synthetic dates
    rows_sig = []
    idx = 0
    for d in range(10):
        date = f"01-01-201{d}"
        tag = f"sw00{d}a"
        t = 10.0
        for step in range(40):
            ov = 1 if (step % 4 == 0) else 0
            dur = 1.0
            # Next coda duration shifted up by +0.35 in log space after overlap
            rows_sig.append(
                {
                    "orig_idx": idx,
                    "Tag": tag,
                    "Date": date,
                    "Bout": "1",
                    "Whale": "1",
                    "Focal": "1.0",
                    "TsTo": t,
                    "Duration": dur if step == 0 else (math.exp(0.35) if (step - 1) % 4 == 0 else 1.0),
                    "End": t + (dur if step == 0 else (math.exp(0.35) if (step - 1) % 4 == 0 else 1.0)),
                    "nClicks": 5,
                    "codaNUM2018": str(idx + 1),
                    "guy_coda_type": "1+1+3",
                    "decision_tree_coda_type": "1+1+3",
                    "overlap_pair": "",
                }
            )
            idx += 1
            if ov:
                rows_sig.append(
                    {
                        "orig_idx": idx,
                        "Tag": tag,
                        "Date": date,
                        "Bout": "1",
                        "Whale": "2",
                        "Focal": "0.0",
                        "TsTo": t + 0.2,
                        "Duration": 0.5,
                        "End": t + 0.7,
                        "nClicks": 5,
                        "codaNUM2018": str(idx + 1),
                        "guy_coda_type": "5R1",
                        "decision_tree_coda_type": "5R1",
                        "overlap_pair": "",
                    }
                )
                idx += 1
            t += 3.0

    tr_sig, _ = extract_transitions(rows_sig, set())
    est_sig, info_sig = compute_stratified_estimates(tr_sig)
    boot_sig = date_cluster_bootstrap(tr_sig, reps=400, seed=1)
    perm_sig = within_stratum_permutation(tr_sig, est_sig, reps=400, seed=2)
    assert est_sig["P1_Delta_tempo"] is not None and est_sig["P1_Delta_tempo"] > 0.30
    assert perm_sig["p_perm"]["P1_Delta_tempo"] < 0.01
    assert ci_excludes_zero(boot_sig["ci95"]["P1_Delta_tempo"])

    # 2. Pure null signal
    rows_null = []
    idx = 0
    for d in range(10):
        date = f"02-01-201{d}"
        tag = f"sw10{d}a"
        t = 10.0
        for step in range(40):
            dur = math.exp(rng.gauss(0.0, 0.1))
            rows_null.append(
                {
                    "orig_idx": idx,
                    "Tag": tag,
                    "Date": date,
                    "Bout": "1",
                    "Whale": "1",
                    "Focal": "1.0",
                    "TsTo": t,
                    "Duration": dur,
                    "End": t + dur,
                    "nClicks": 5,
                    "codaNUM2018": str(idx + 1),
                    "guy_coda_type": "1+1+3",
                    "decision_tree_coda_type": "1+1+3",
                    "overlap_pair": "",
                }
            )
            idx += 1
            if rng.random() < 0.25:
                rows_null.append(
                    {
                        "orig_idx": idx,
                        "Tag": tag,
                        "Date": date,
                        "Bout": "1",
                        "Whale": "2",
                        "Focal": "0.0",
                        "TsTo": t + 0.1,
                        "Duration": 0.4,
                        "End": t + 0.5,
                        "nClicks": 5,
                        "codaNUM2018": str(idx + 1),
                        "guy_coda_type": "5R1",
                        "decision_tree_coda_type": "5R1",
                        "overlap_pair": "",
                    }
                )
                idx += 1
            t += 3.0

    tr_null, _ = extract_transitions(rows_null, set())
    est_null, _ = compute_stratified_estimates(tr_null)
    perm_null = within_stratum_permutation(tr_null, est_null, reps=400, seed=3)
    assert est_null["P1_Delta_tempo"] is not None and abs(est_null["P1_Delta_tempo"]) < 0.1
    assert perm_null["p_perm"]["P1_Delta_tempo"] > 0.05

    # 3. Date normalization and attachment cutoff checks
    assert normalize_date("02-מרץ-2015") == "02-03-2015"
    assert normalize_date("12-מאי-2016") == "12-05-2016"
    assert normalize_date("02-03-2015") == "02-03-2015"
    tr_cut, meta_cut = extract_transitions(rows_sig, set(), attachment_cutoffs={"sw000a": 50.0})
    assert meta_cut["post_detachment_rows_excluded"] > 0
    assert len(tr_cut) < len(tr_sig)
    print("SELF_TEST_PASS")


def main() -> None:
    parser = argparse.ArgumentParser(description="Score post-overlap perturbation in S19A.")
    parser.add_argument("--self-test", action="store_true", help="Run synthetic self-test and exit.")
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=None,
        help="Root directory containing S19A/ and S01/ published CSVs (used when explicit file paths are omitted).",
    )
    parser.add_argument("--s19a", type=Path, default=None)
    parser.add_argument("--dialogues", type=Path, default=None)
    parser.add_argument("--dominica", type=Path, default=None)
    parser.add_argument("--coda-pairs", type=Path, default=Path("tools/coda-pairs.csv"))
    parser.add_argument("--null-dir", type=Path, default=Path("/tmp/post-overlap-nulls"))
    parser.add_argument(
        "--json-out",
        type=Path,
        default=Path("experiments/post-overlap-perturbation/results.json"),
    )
    args = parser.parse_args()

    if args.self_test:
        self_test()
        return

    if args.data_dir is not None:
        if args.s19a is None:
            args.s19a = args.data_dir / "S19A" / "dswp-2014-2016-retagged-maor-2025.csv"
        if args.dialogues is None:
            args.dialogues = args.data_dir / "S01" / "sperm-whale-dialogues.csv"
        if args.dominica is None:
            args.dominica = args.data_dir / "S01" / "DominicaCodas.csv"
    if args.s19a is None or args.dialogues is None or args.dominica is None:
        sys.exit("Pass --data-dir DIR (containing S19A/ and S01/) or explicit --s19a, --dialogues, --dominica paths.")

    repo_root = Path(__file__).resolve().parents[2]
    coda_pairs_path = args.coda_pairs if args.coda_pairs.is_absolute() else repo_root / args.coda_pairs

    # 1. Verify pinned input SHA-256 hashes
    actual_sha = {
        "S19A": sha256_file(args.s19a),
        "dialogues": sha256_file(args.dialogues),
        "DominicaCodas": sha256_file(args.dominica),
    }
    for key, expected in EXPECTED_SHA.items():
        if actual_sha[key] != expected:
            sys.exit(f"SHA-256 mismatch for {key}: got {actual_sha[key]}, expected {expected}")

    # 2. Load two-tag deduplication set from tools/coda-pairs.csv mapped to codaNUM2018
    excluded_lines, excluded_nums = load_excluded_coda_nums(args.s19a, coda_pairs_path)
    s06_cutoffs = load_s06_attachment_cutoffs(repo_root)

    # 3. Pre-calibrate on 20 turned and 20 family no_answer.py null worlds BEFORE real data (normalized dates)
    ensure_null_worlds(args.null_dir, args.s19a, args.dialogues, args.dominica, repo_root)
    null_cal = run_null_calibration(args.null_dir, excluded_nums, normalize_dates=True)

    # 4. Score real S19A (primary, normalized calendar dates)
    real_res = score_table(
        args.s19a,
        excluded_nums,
        type_col="guy_coda_type",
        max_gap_s=MAX_GAP_S,
        run_lodo=True,
        normalize_dates=True,
    )

    # 5. Secondary pre-registered sensitivity checks (non-decisive, normalized dates)
    sens_dt = score_table(
        args.s19a,
        excluded_nums,
        type_col="decision_tree_coda_type",
        max_gap_s=MAX_GAP_S,
        run_lodo=False,
        normalize_dates=True,
    )
    sens_gap5 = score_table(
        args.s19a,
        excluded_nums,
        type_col="guy_coda_type",
        max_gap_s=5.0,
        run_lodo=False,
        normalize_dates=True,
    )

    # 6. Evaluate pre-registered decision rule (normalized dates)
    decision = evaluate_decision(real_res, null_cal)

    # 7. Post-hoc attachment-cutoff sensitivity (tools/s06.py END, sw106a TsTo < 30625.0 s) on BOTH real data & 40 null worlds
    att_null_cal = run_null_calibration(
        args.null_dir,
        excluded_nums,
        normalize_dates=True,
        attachment_cutoffs=s06_cutoffs,
    )
    att_real_res = score_table(
        args.s19a,
        excluded_nums,
        type_col="guy_coda_type",
        max_gap_s=MAX_GAP_S,
        run_lodo=True,
        normalize_dates=True,
        attachment_cutoffs=s06_cutoffs,
    )
    att_sens_dt = score_table(
        args.s19a,
        excluded_nums,
        type_col="decision_tree_coda_type",
        max_gap_s=MAX_GAP_S,
        run_lodo=False,
        normalize_dates=True,
        attachment_cutoffs=s06_cutoffs,
    )
    att_sens_gap5 = score_table(
        args.s19a,
        excluded_nums,
        type_col="guy_coda_type",
        max_gap_s=5.0,
        run_lodo=False,
        normalize_dates=True,
        attachment_cutoffs=s06_cutoffs,
    )
    att_decision = evaluate_decision(att_real_res, att_null_cal)

    # 8. Original unnormalized raw-date-string comparison (retained for transparency)
    raw_real_res = score_table(
        args.s19a,
        excluded_nums,
        type_col="guy_coda_type",
        max_gap_s=MAX_GAP_S,
        run_lodo=True,
        normalize_dates=False,
    )

    output = {
        "experiment": "post-overlap-perturbation",
        "inputs_sha256": actual_sha,
        "coda_pairs_excluded_lines": len(excluded_lines),
        "coda_pairs_excluded_coda_nums": len(excluded_nums),
        "parameters": {
            "max_gap_s": MAX_GAP_S,
            "boot_reps": BOOT_REPS,
            "perm_reps": PERM_REPS,
            "boot_seed": BOOT_SEED,
            "perm_seed": PERM_SEED,
            "alpha_bonferroni": ALPHA_BONF,
            "date_normalization": "canonical_dd_mm_yyyy_hebrew_to_numeric",
            "sw106a_attachment_cutoff_s": SW106A_CUTOFF_S,
        },
        "null_calibration": null_cal,
        "real_s19a": real_res,
        "sensitivity": {
            "decision_tree_coda_type": sens_dt,
            "max_gap_5s": sens_gap5,
        },
        "decision": decision,
        "attachment_screened": {
            "cutoff_source": "tools/s06.py:END (sw106a TsTo < 30625.0 s)",
            "sw106a_cutoff_s": SW106A_CUTOFF_S,
            "transitions_excluded_vs_primary": (
                real_res["meta"]["eligible_transitions"] - att_real_res["meta"]["eligible_transitions"]
            ),
            "null_calibration": att_null_cal,
            "real_s19a": att_real_res,
            "sensitivity": {
                "decision_tree_coda_type": att_sens_dt,
                "max_gap_5s": att_sens_gap5,
            },
            "decision": att_decision,
        },
        "raw_date_comparison": {
            "note": "Original 17-raw-date-string grouping retained for comparison (sw061b split across 02-03-2015 and 02-מרץ-2015).",
            "real_s19a": raw_real_res,
        },
    }

    args.json_out.parent.mkdir(parents=True, exist_ok=True)
    args.json_out.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {args.json_out}")
    print(f"Primary (normalized dates) Verdict: {decision['verdict']} -> {decision['destination']}")
    for k in ESTIMANDS:
        est = real_res["estimates"][k]
        ci = real_res["bootstrap"]["ci95"][k]
        pv = real_res["permutation"]["p_perm"][k]
        tf = null_cal["turned"]["summary"][k]["false_alarms"]
        ff = null_cal["family"]["summary"][k]["false_alarms"]
        print(
            f"  {k}: Delta={est:+.6f}, CI95=[{ci[0]:+.6f}, {ci[1]:+.6f}], "
            f"p_perm={pv:.4f}, turned_FA={tf}/20, family_FA={ff}/20"
        )
    print(f"Attachment-screened (sw106a < 30625 s) Verdict: {att_decision['verdict']}")
    for k in ESTIMANDS:
        est = att_real_res["estimates"][k]
        ci = att_real_res["bootstrap"]["ci95"][k]
        pv = att_real_res["permutation"]["p_perm"][k]
        tf = att_null_cal["turned"]["summary"][k]["false_alarms"]
        ff = att_null_cal["family"]["summary"][k]["false_alarms"]
        print(
            f"  {k}: Delta={est:+.6f}, CI95=[{ci[0]:+.6f}, {ci[1]:+.6f}], "
            f"p_perm={pv:.4f}, turned_FA={tf}/20, family_FA={ff}/20"
        )


if __name__ == "__main__":
    main()
