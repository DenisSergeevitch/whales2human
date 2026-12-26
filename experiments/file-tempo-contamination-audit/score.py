"""Pre-registered contamination, confidence, weighting, and dialect-LOO audit of T-1882.

Standard library only (Python 3.11+). Reads S782M analysed codas CSV, verifies its
frozen SHA-256 before parsing, reproduces T-1882 baseline metrics, evaluates all
pre-registered quality/dialect gates, runs the 1,000-draw within-(visit, codatype)
file-label permutation null (seed 20261225), and writes results.json.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import random
import sys
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal, InvalidOperation
from itertools import combinations
from pathlib import Path
from statistics import mean, median

EXPECTED_SHA256 = "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"
FROZEN_PLAN_COMMIT = "4fee126e1fc55c49c07dde42635b259019bbb8c7"
PERM_DRAWS = 1000
PERM_SEED = 20261225
BOOT_DRAWS = 10000
BOOT_SEED = 1882
CONF_THRESHOLD = Decimal("0.80")


def direction(x: Decimal, y: Decimal) -> int:
    return (x > y) - (x < y)


def parse_decimal_or_none(raw: str | None) -> Decimal | None:
    if raw is None:
        return None
    text = raw.strip()
    if not text:
        return None
    try:
        val = Decimal(text)
    except InvalidOperation:
        return None
    return val if val.is_finite() else None


def load_deduplicated_calls(csv_path: Path) -> tuple[list[dict], dict[str, int]]:
    digest = hashlib.sha256(csv_path.read_bytes()).hexdigest()
    if digest != EXPECTED_SHA256:
        raise SystemExit(f"SHA-256 mismatch: expected {EXPECTED_SHA256}, got {digest}")

    with csv_path.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))

    counts: Counter[str] = Counter(rows=len(rows))
    groups: dict[tuple[date, str, tuple[Decimal, ...]], list[dict]] = defaultdict(list)

    for row in rows:
        try:
            n = int(row["nclicks"])
        except (TypeError, ValueError):
            counts["length"] += 1
            continue
        if not (3 <= n <= 10):
            counts["length"] += 1
            continue
        try:
            day = date(int(row["year"]), int(row["month"]), int(row["day"]))
        except (TypeError, ValueError):
            counts["date"] += 1
            continue
        if not all(row.get(name) for name in ("loc", "grpvar", "file", "codatype")):
            counts["metadata"] += 1
            continue
        gaps_list: list[Decimal] = []
        ok_gaps = True
        for j in range(1, n):
            g = parse_decimal_or_none(row.get(f"ICI{j}"))
            if g is None or g <= 0:
                ok_gaps = False
                break
            gaps_list.append(g)
        if not ok_gaps:
            counts["intervals"] += 1
            continue
        gaps = tuple(gaps_list)
        groups[(day, row["loc"], gaps)].append(row)

    calls: list[dict] = []
    for (day, area, gaps), group in groups.items():
        if len(group) != 1:
            counts["duplicates"] += len(group)
            continue
        row = group[0]
        calls.append({
            "day": day,
            "loc": area,
            "grpvar": row["grpvar"],
            "file": row["file"],
            "codatype": row["codatype"],
            "nclicks": len(gaps) + 1,
            "span": sum(gaps, Decimal("0")),
            "codacontam": (row.get("codacontam") or "").strip().lower(),
            "codamax": parse_decimal_or_none(row.get("codamax")),
        })
        counts["calls"] += 1
        counts["clicks"] += len(gaps) + 1

    return calls, dict(counts)


def bootstrap_date_ci(daily_values: list[float]) -> tuple[float | None, float | None]:
    n = len(daily_values)
    if n < 2:
        return None, None
    rng = random.Random(BOOT_SEED)
    samples = []
    for _ in range(BOOT_DRAWS):
        total = 0.0
        for _ in range(n):
            total += daily_values[rng.randrange(n)]
        samples.append(total / n)
    samples.sort()
    return samples[250], samples[9750]


def evaluate_subset(calls: list[dict], *, guard: bool) -> dict:
    visits: dict[tuple[date, str, str], dict[str, dict[tuple[str, int], list[Decimal]]]] = defaultdict(
        lambda: defaultdict(lambda: defaultdict(list))
    )
    for c in calls:
        visit = (c["day"], c["loc"], c["grpvar"])
        label = (c["codatype"], c["nclicks"])
        visits[visit][c["file"]][label].append(c["span"])

    # Compute per-(visit, file, label) medians and build exact comparison topology.
    med_by_visit_file: dict[tuple[date, str, str], dict[str, dict[tuple[str, int], Decimal]]] = {}
    cell_files: dict[tuple[tuple[date, str, str], tuple[str, int]], list[str]] = defaultdict(list)
    cell_orig_meds: dict[tuple[tuple[date, str, str], tuple[str, int]], list[Decimal]] = defaultdict(list)

    for visit in sorted(visits):
        med_by_visit_file[visit] = {}
        for fname in sorted(visits[visit]):
            med_by_visit_file[visit][fname] = {}
            for label in sorted(visits[visit][fname]):
                mval = median(visits[visit][fname][label])
                med_by_visit_file[visit][fname][label] = mval
                cell_files[(visit, label)].append(fname)
                cell_orig_meds[(visit, label)].append(mval)

    # Precompute eligible file pairs and label pairs per file pair.
    # Structure: date_pairs[day] = list of (visit, f1, f2, [(u, v), ...])
    date_pairs: dict[date, list[tuple[tuple[date, str, str], str, str, list[tuple[tuple[str, int], tuple[str, int]]]]]] = defaultdict(list)
    used_visits: set[tuple[date, str, str]] = set()
    selected_cells: set[tuple[tuple[date, str, str], str, tuple[str, int]]] = set()
    excluded_pairs = 0
    total_files = 0

    for visit in sorted(visits):
        fnames = sorted(visits[visit])
        total_files += len(fnames)
        for f1, f2 in combinations(fnames, 2):
            shared = sorted(med_by_visit_file[visit][f1].keys() & med_by_visit_file[visit][f2].keys())
            label_pairs = [
                (u, v) for u, v in combinations(shared, 2)
                if not (guard and u[1] == v[1])
            ]
            if label_pairs:
                used_visits.add(visit)
                date_pairs[visit[0]].append((visit, f1, f2, label_pairs))
                for u, v in label_pairs:
                    selected_cells.add((visit, f1, u))
                    selected_cells.add((visit, f1, v))
                    selected_cells.add((visit, f2, u))
                    selected_cells.add((visit, f2, v))
            else:
                excluded_pairs += 1

    sorted_days = sorted(date_pairs.keys())

    def score_medians(med_map: dict[tuple[date, str, str], dict[str, dict[tuple[str, int], Decimal]]]) -> tuple[float | None, float | None, list[float], int, int, int, int]:
        if not sorted_days:
            return None, None, [], 0, 0, 0, 0
        daily_means: list[float] = []
        agree = 0
        opposite = 0
        tie = 0
        twice_sum = 0
        total_tp = 0
        for day in sorted_days:
            pair_means: list[float] = []
            for visit, f1, f2, lpairs in date_pairs[day]:
                a = med_map[visit][f1]
                b = med_map[visit][f2]
                pair_twice = 0
                for u, v in lpairs:
                    du = direction(a[u], b[u])
                    dv = direction(a[v], b[v])
                    prod = du * dv
                    if prod > 0:
                        agree += 1
                        pair_twice += 2
                    elif prod < 0:
                        opposite += 1
                    else:
                        tie += 1
                        pair_twice += 1
                total_tp += len(lpairs)
                twice_sum += pair_twice
                pair_means.append((pair_twice / 2.0) / len(lpairs))
            daily_means.append(sum(pair_means) / len(pair_means))
        eq_mean = sum(daily_means) / len(daily_means)
        pooled = (twice_sum / 2.0) / total_tp
        return eq_mean, pooled, daily_means, agree, opposite, tie, twice_sum

    obs_eq, obs_pooled, daily_means, agree, opposite, tie, obs_twice_sum = score_medians(med_by_visit_file)
    total_file_pairs = sum(len(v) for v in date_pairs.values())
    total_type_pairs = agree + opposite + tie
    calls_in_comp = sum(len(visits[v][f][u]) for v, f, u in selected_cells)
    clicks_in_comp = sum(u[1] * len(visits[v][f][u]) for v, f, u in selected_cells)

    if len(daily_means) >= 2:
        total_daily = sum(daily_means)
        omissions = [(total_daily - v) / (len(daily_means) - 1) for v in daily_means]
        lodo_min = min(omissions)
        lodo_max = max(omissions)
    else:
        lodo_min = None
        lodo_max = None

    boot_low, boot_high = bootstrap_date_ci(daily_means)

    # Exact within-(visit, label) file-label permutation null.
    sorted_cells = sorted(cell_files.keys())
    rng = random.Random(PERM_SEED)
    null_eq_vals: list[float] = []
    null_pooled_vals: list[float] = []
    ge_eq = 0
    ge_pooled = 0

    if sorted_days and obs_eq is not None and obs_pooled is not None:
        # Mutable copy of med_by_visit_file structure for fast in-place updates
        perm_map: dict[tuple[date, str, str], dict[str, dict[tuple[str, int], Decimal]]] = {
            visit: {fname: dict(labels) for fname, labels in fmap.items()}
            for visit, fmap in med_by_visit_file.items()
        }
        for _ in range(PERM_DRAWS):
            for cell in sorted_cells:
                visit, label = cell
                meds = list(cell_orig_meds[cell])
                rng.shuffle(meds)
                vmap = perm_map[visit]
                for fname, mval in zip(cell_files[cell], meds):
                    vmap[fname][label] = mval
            p_eq, p_pooled, _, _, _, _, p_twice = score_medians(perm_map)
            assert p_eq is not None and p_pooled is not None
            null_eq_vals.append(p_eq)
            null_pooled_vals.append(p_pooled)
            if p_eq >= obs_eq - 1e-12:
                ge_eq += 1
            if p_twice >= obs_twice_sum:
                ge_pooled += 1

        null_eq_mean = mean(null_eq_vals)
        null_eq_sd = math.sqrt(sum((x - null_eq_mean) ** 2 for x in null_eq_vals) / len(null_eq_vals))
        null_eq_p95 = sorted(null_eq_vals)[int(0.95 * len(null_eq_vals)) - 1]
        p_eq_val = (1 + ge_eq) / (PERM_DRAWS + 1)

        null_pool_mean = mean(null_pooled_vals)
        null_pool_sd = math.sqrt(sum((x - null_pool_mean) ** 2 for x in null_pooled_vals) / len(null_pooled_vals))
        null_pool_p95 = sorted(null_pooled_vals)[int(0.95 * len(null_pooled_vals)) - 1]
        p_pool_val = (1 + ge_pooled) / (PERM_DRAWS + 1)
    else:
        null_eq_mean = null_eq_sd = null_eq_p95 = p_eq_val = None
        null_pool_mean = null_pool_sd = null_pool_p95 = p_pool_val = None

    return {
        "guard_diff_clicks": guard,
        "retained_calls": len(calls),
        "retained_visits": len(visits),
        "retained_files": total_files,
        "dates": len(sorted_days),
        "used_visits": len(used_visits),
        "file_pairs": total_file_pairs,
        "excluded_file_pairs": excluded_pairs,
        "single_pair_dates": sum(1 for d in sorted_days if len(date_pairs[d]) == 1),
        "type_pairs": total_type_pairs,
        "agree": agree,
        "opposite": opposite,
        "tie": tie,
        "calls_in_comparisons": calls_in_comp,
        "clicks_in_comparisons": clicks_in_comp,
        "equal_date_mean": obs_eq,
        "pooled_mean": obs_pooled,
        "lodo_min": lodo_min,
        "lodo_max": lodo_max,
        "boot_ci95_low": boot_low,
        "boot_ci95_high": boot_high,
        "dates_above_50": sum(1 for v in daily_means if v > 0.5),
        "dates_below_50": sum(1 for v in daily_means if v < 0.5),
        "dates_at_50": sum(1 for v in daily_means if v == 0.5),
        "perm_draws": PERM_DRAWS,
        "perm_seed": PERM_SEED,
        "perm_equal_date_null_mean": null_eq_mean,
        "perm_equal_date_null_sd": null_eq_sd,
        "perm_equal_date_null_p95": null_eq_p95,
        "perm_equal_date_ge_count": ge_eq,
        "perm_equal_date_p": p_eq_val,
        "perm_pooled_null_mean": null_pool_mean,
        "perm_pooled_null_sd": null_pool_sd,
        "perm_pooled_null_p95": null_pool_p95,
        "perm_pooled_ge_count": ge_pooled,
        "perm_pooled_p": p_pool_val,
    }


def determine_verdict(subsets: dict[str, dict]) -> tuple[str, dict[str, bool]]:
    primary = subsets["CLEAN_AND_CONF80"]
    diff_c = subsets["CLEAN_AND_CONF80_DIFF_CLICKS"]
    bal = subsets["BAL_CLEAN_CONF80"]
    hel = subsets["HEL_CLEAN_CONF80"]

    c1_primary_eq = (
        primary["dates"] >= 10
        and primary["equal_date_mean"] is not None
        and primary["equal_date_mean"] >= 0.55
        and primary["perm_equal_date_p"] is not None
        and primary["perm_equal_date_p"] < 0.05
        and primary["lodo_min"] is not None
        and primary["lodo_min"] > 0.50
    )
    c2_primary_pooled = (
        primary["pooled_mean"] is not None
        and primary["pooled_mean"] > 0.50
        and primary["perm_pooled_p"] is not None
        and primary["perm_pooled_p"] < 0.05
    )
    c3_diff_clicks = (
        diff_c["dates"] >= 5
        and diff_c["equal_date_mean"] is not None
        and diff_c["equal_date_mean"] > 0.50
        and diff_c["perm_equal_date_p"] is not None
        and diff_c["perm_equal_date_p"] < 0.05
    )
    c4_both_dialects = (
        bal["dates"] >= 5
        and bal["equal_date_mean"] is not None
        and bal["equal_date_mean"] > 0.50
        and hel["dates"] >= 5
        and hel["equal_date_mean"] is not None
        and hel["equal_date_mean"] > 0.50
    )

    collapse_support = primary["dates"] < 10
    collapse_direction = (
        primary["equal_date_mean"] is None or primary["equal_date_mean"] <= 0.50
    )
    collapse_null = (
        primary["equal_date_mean"] is not None
        and primary["equal_date_mean"] < 0.55
        and (primary["perm_equal_date_p"] is None or primary["perm_equal_date_p"] >= 0.05)
        and (primary["perm_pooled_p"] is None or primary["perm_pooled_p"] >= 0.05)
    )

    if c1_primary_eq and c2_primary_pooled and c3_diff_clicks and c4_both_dialects:
        verdict = "SURVIVES_STRICT_GATES"
    elif collapse_support or collapse_direction or collapse_null:
        verdict = "COLLAPSES_UNDER_GATES"
    else:
        verdict = "PARTIAL_DIALECT_OR_WEIGHT"

    checks = {
        "c1_primary_equal_date_pass": c1_primary_eq,
        "c2_primary_pooled_pass": c2_primary_pooled,
        "c3_diff_clicks_pass": c3_diff_clicks,
        "c4_both_dialects_pass": c4_both_dialects,
        "collapse_support": collapse_support,
        "collapse_direction": collapse_direction,
        "collapse_null": collapse_null,
    }
    return verdict, checks


def main() -> int:
    parser = argparse.ArgumentParser(description="Score T-1882 contamination/confidence/dialect-LOO audit.")
    parser.add_argument("csv_path", type=Path, help="Path to S782M analysed codas CSV")
    parser.add_argument("--json-out", type=Path, default=None, help="Path to write results.json")
    args = parser.parse_args()

    calls, load_counts = load_deduplicated_calls(args.csv_path)

    contam_counts = Counter(c["codacontam"] or "<empty>" for c in calls)
    loc_counts = Counter(c["loc"] for c in calls)
    conf80_count = sum(1 for c in calls if c["codamax"] is not None and c["codamax"] >= CONF_THRESHOLD)
    clean_conf80_count = sum(
        1 for c in calls
        if c["codacontam"] == "clean" and c["codamax"] is not None and c["codamax"] >= CONF_THRESHOLD
    )

    subset_specs = [
        ("BASELINE_UNFILTERED", calls, False),
        ("BASELINE_UNFILTERED_DIFF_CLICKS", calls, True),
        ("CLEAN_ONLY", [c for c in calls if c["codacontam"] == "clean"], False),
        ("CONF80_ONLY", [c for c in calls if c["codamax"] is not None and c["codamax"] >= CONF_THRESHOLD], False),
        ("CLEAN_AND_CONF80", [c for c in calls if c["codacontam"] == "clean" and c["codamax"] is not None and c["codamax"] >= CONF_THRESHOLD], False),
        ("CLEAN_AND_CONF80_DIFF_CLICKS", [c for c in calls if c["codacontam"] == "clean" and c["codamax"] is not None and c["codamax"] >= CONF_THRESHOLD], True),
        ("BAL_CLEAN_CONF80", [c for c in calls if c["codacontam"] == "clean" and c["codamax"] is not None and c["codamax"] >= CONF_THRESHOLD and c["loc"] == "BAL"], False),
        ("HEL_CLEAN_CONF80", [c for c in calls if c["codacontam"] == "clean" and c["codamax"] is not None and c["codamax"] >= CONF_THRESHOLD and c["loc"] == "HEL"], False),
    ]

    subsets: dict[str, dict] = {}
    for name, sub_calls, guard in subset_specs:
        subsets[name] = evaluate_subset(sub_calls, guard=guard)

    verdict, verdict_checks = determine_verdict(subsets)

    output = {
        "schema_version": 1,
        "frozen_plan_commit": FROZEN_PLAN_COMMIT,
        "input_filename": args.csv_path.name,
        "input_sha256": EXPECTED_SHA256,
        "load_counts": load_counts,
        "dedup_breakdown": {
            "codacontam": dict(sorted(contam_counts.items())),
            "loc": dict(sorted(loc_counts.items())),
            "conf80_calls": conf80_count,
            "clean_and_conf80_calls": clean_conf80_count,
        },
        "subset_order": [name for name, _, _ in subset_specs],
        "subsets": subsets,
        "verdict": verdict,
        "verdict_checks": verdict_checks,
    }

    if args.json_out is not None:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    print(f"VERDICT: {verdict}")
    for name in output["subset_order"]:
        s = subsets[name]
        eq_s = f"{s['equal_date_mean']*100:.2f}%" if s["equal_date_mean"] is not None else "NA"
        po_s = f"{s['pooled_mean']*100:.2f}%" if s["pooled_mean"] is not None else "NA"
        pe_s = f"{s['perm_equal_date_p']:.4f}" if s["perm_equal_date_p"] is not None else "NA"
        pp_s = f"{s['perm_pooled_p']:.4f}" if s["perm_pooled_p"] is not None else "NA"
        print(
            f"{name:30s} dates={s['dates']:2d} fp={s['file_pairs']:3d} tp={s['type_pairs']:4d} "
            f"eq={eq_s:>7s} (p={pe_s}) pooled={po_s:>7s} (p={pp_s})"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
