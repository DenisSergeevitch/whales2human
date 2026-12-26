"""Independent stdlib-only verifier for T-1882 file-tempo contamination audit.

ZERO imports from score.py. Uses exact integer nanosecond (Fraction) arithmetic,
twice-median integer comparisons, and reversed traversal (label pairs before
shared files) to independently verify results.json and T-1882 baseline targets.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import random
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from statistics import mean

PINNED_SHA256 = "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"
CONF_CUTOFF = Fraction(4, 5)
N_PERM = 1000
SEED_PERM = 20261225
N_BOOT = 10000
SEED_BOOT = 1882


def to_nanos(token: str) -> int | None:
    s = (token or "").strip()
    if not s:
        return None
    try:
        q = Fraction(s) * 10**9
    except (ValueError, ZeroDivisionError):
        return None
    if q.denominator != 1:
        return None
    return int(q)


def to_fraction(token: str | None) -> Fraction | None:
    s = (token or "").strip()
    if not s:
        return None
    try:
        return Fraction(s)
    except (ValueError, ZeroDivisionError):
        return None


def twice_median(vals: list[int]) -> int:
    s = sorted(vals)
    k = len(s) // 2
    return s[k] + s[-k - 1]


def check_close(label: str, got: float | None, exp: float | None, tol: float = 1e-12) -> None:
    if got is None and exp is None:
        return
    if got is None or exp is None or abs(got - exp) > tol:
        raise AssertionError(f"Mismatch for {label}: got={got!r}, expected={exp!r}")


def read_clean_table(csv_path: Path) -> list[dict]:
    actual_hash = hashlib.sha256(csv_path.read_bytes()).hexdigest()
    if actual_hash != PINNED_SHA256:
        raise SystemExit(f"Wrong input SHA-256: {actual_hash}")

    with csv_path.open(encoding="utf-8-sig", newline="") as fh:
        raw_rows = list(csv.DictReader(fh))

    staged = []
    for row in raw_rows:
        try:
            nclicks = int(row["nclicks"])
            day_key = (int(row["year"]), int(row["month"]), int(row["day"]))
        except (TypeError, ValueError):
            continue
        if not (3 <= nclicks <= 10):
            continue
        # Basic calendar check via day/month bounds matching datetime.date
        y, m, d = day_key
        if not (1 <= m <= 12 and 1 <= d <= 31 and y >= 1):
            continue
        if not (row.get("loc") and row.get("grpvar") and row.get("file") and row.get("codatype")):
            continue
        icis = []
        valid_ici = True
        for idx in range(1, nclicks):
            ns = to_nanos(row.get(f"ICI{idx}", ""))
            if ns is None or ns <= 0:
                valid_ici = False
                break
            icis.append(ns)
        if not valid_ici:
            continue
        staged.append(((day_key, row["loc"], tuple(icis)), row))

    freq = Counter(k for k, _ in staged)
    records = []
    for (day_key, loc, icis), row in staged:
        if freq[(day_key, loc, icis)] != 1:
            continue
        records.append({
            "day": day_key,
            "loc": loc,
            "grpvar": row["grpvar"],
            "file": row["file"],
            "codatype": row["codatype"],
            "nclicks": len(icis) + 1,
            "span_ns": sum(icis),
            "contam": (row.get("codacontam") or "").strip().lower(),
            "codamax": to_fraction(row.get("codamax")),
        })
    return records


def verify_subset(name: str, records: list[dict], diff_clicks_only: bool, expected: dict) -> dict:
    # Build library[visit][label][file] -> list of span_ns (reversed hierarchy vs score.py)
    library: dict[tuple, dict[tuple, dict[str, list[int]]]] = defaultdict(
        lambda: defaultdict(lambda: defaultdict(list))
    )
    for rec in records:
        visit = (rec["day"], rec["loc"], rec["grpvar"])
        label = (rec["codatype"], rec["nclicks"])
        library[visit][label][rec["file"]].append(rec["span_ns"])

    # Compute twice-median per (visit, label, file)
    tm_lib: dict[tuple, dict[tuple, dict[str, int]]] = {}
    cells: list[tuple[tuple, tuple, list[str], list[int]]] = []
    for visit in sorted(library):
        tm_lib[visit] = {}
        for label in sorted(library[visit]):
            fmap = library[visit][label]
            fnames = sorted(fmap)
            tvals = [twice_median(fmap[f]) for f in fnames]
            tm_lib[visit][label] = dict(zip(fnames, tvals))
            cells.append((visit, label, fnames, tvals))

    # Reversed traversal: iterate label pairs first, then shared files!
    def evaluate_tm(tm_map: dict[tuple, dict[tuple, dict[str, int]]]) -> tuple[float | None, float | None, list[float], int, int, int, int, int, int]:
        pair_scores: dict[tuple, list[int]] = defaultdict(list)  # store 2*score in {0, 1, 2}
        used_v: set[tuple] = set()
        agree = opp = tie = 0
        for visit, forms in tm_map.items():
            sorted_forms = sorted(forms)
            for u, v in combinations(sorted_forms, 2):
                if diff_clicks_only and u[1] == v[1]:
                    continue
                shared_files = sorted(forms[u].keys() & forms[v].keys())
                for fa, fb in combinations(shared_files, 2):
                    du = forms[u][fa] - forms[u][fb]
                    dv = forms[v][fa] - forms[v][fb]
                    prod = du * dv
                    if prod > 0:
                        pair_scores[(visit, fa, fb)].append(2)
                        agree += 1
                    elif prod < 0:
                        pair_scores[(visit, fa, fb)].append(0)
                        opp += 1
                    else:
                        pair_scores[(visit, fa, fb)].append(1)
                        tie += 1
                    used_v.add(visit)

        if not pair_scores:
            return None, None, [], 0, 0, 0, 0, 0, 0

        by_day: dict[tuple, list[float]] = defaultdict(list)
        twice_total = 0
        tp_total = 0
        for (visit, _fa, _fb), sc_list in pair_scores.items():
            s2 = sum(sc_list)
            twice_total += s2
            tp_total += len(sc_list)
            by_day[visit[0]].append((s2 / 2.0) / len(sc_list))

        daily = [mean(by_day[d]) for d in sorted(by_day)]
        eq_val = mean(daily)
        pooled_val = (twice_total / 2.0) / tp_total
        return eq_val, pooled_val, daily, len(used_v), len(pair_scores), agree, opp, tie, twice_total

    obs_eq, obs_pooled, daily, used_visits, file_pairs, agree, opp, tie, obs_twice = evaluate_tm(tm_lib)
    type_pairs = agree + opp + tie

    assert len(records) == expected["retained_calls"], f"{name}: retained_calls mismatch"
    assert len(daily) == expected["dates"], f"{name}: dates mismatch ({len(daily)} vs {expected['dates']})"
    assert used_visits == expected["used_visits"], f"{name}: used_visits mismatch"
    assert file_pairs == expected["file_pairs"], f"{name}: file_pairs mismatch"
    assert type_pairs == expected["type_pairs"], f"{name}: type_pairs mismatch"
    assert agree == expected["agree"], f"{name}: agree mismatch"
    assert opp == expected["opposite"], f"{name}: opposite mismatch"
    assert tie == expected["tie"], f"{name}: tie mismatch"
    check_close(f"{name}.equal_date_mean", obs_eq, expected["equal_date_mean"])
    check_close(f"{name}.pooled_mean", obs_pooled, expected["pooled_mean"])

    if len(daily) >= 2:
        lodo = [(sum(daily) - v) / (len(daily) - 1) for v in daily]
        lodo_min, lodo_max = min(lodo), max(lodo)
        rng_b = random.Random(SEED_BOOT)
        boots = sorted(mean(daily[rng_b.randrange(len(daily))] for _ in range(len(daily))) for _ in range(N_BOOT))
        b_lo, b_hi = boots[250], boots[9750]
    else:
        lodo_min = lodo_max = b_lo = b_hi = None

    check_close(f"{name}.lodo_min", lodo_min, expected["lodo_min"])
    check_close(f"{name}.lodo_max", lodo_max, expected["lodo_max"])
    check_close(f"{name}.boot_ci95_low", b_lo, expected["boot_ci95_low"])
    check_close(f"{name}.boot_ci95_high", b_hi, expected["boot_ci95_high"])

    # Independent permutation null replay
    rng_p = random.Random(SEED_PERM)
    ge_eq = 0
    ge_pool = 0
    null_eqs: list[float] = []
    null_pools: list[float] = []
    if daily and obs_eq is not None:
        perm_tm = {
            v: {lbl: dict(fmap) for lbl, fmap in forms.items()}
            for v, forms in tm_lib.items()
        }
        for _ in range(N_PERM):
            for visit, label, fnames, orig_vals in cells:
                vals = list(orig_vals)
                rng_p.shuffle(vals)
                target = perm_tm[visit][label]
                for f, val in zip(fnames, vals):
                    target[f] = val
            peq, ppool, _, _, _, _, _, _, ptwice = evaluate_tm(perm_tm)
            assert peq is not None and ppool is not None
            null_eqs.append(peq)
            null_pools.append(ppool)
            if peq >= obs_eq - 1e-12:
                ge_eq += 1
            if ptwice >= obs_twice:
                ge_pool += 1

        p_eq = (1 + ge_eq) / (N_PERM + 1)
        p_pool = (1 + ge_pool) / (N_PERM + 1)
        assert ge_eq == expected["perm_equal_date_ge_count"], f"{name}: perm_equal_date_ge_count mismatch"
        assert ge_pool == expected["perm_pooled_ge_count"], f"{name}: perm_pooled_ge_count mismatch"
        check_close(f"{name}.perm_equal_date_p", p_eq, expected["perm_equal_date_p"])
        check_close(f"{name}.perm_pooled_p", p_pool, expected["perm_pooled_p"])
        check_close(f"{name}.perm_equal_date_null_mean", mean(null_eqs), expected["perm_equal_date_null_mean"])
        check_close(f"{name}.perm_pooled_null_mean", mean(null_pools), expected["perm_pooled_null_mean"])
    else:
        p_eq = p_pool = None

    return {
        "dates": len(daily),
        "equal_date_mean": obs_eq,
        "pooled_mean": obs_pooled,
        "lodo_min": lodo_min,
        "perm_equal_date_p": p_eq,
        "perm_pooled_p": p_pool,
    }


def independent_verdict(res: dict[str, dict]) -> str:
    p = res["CLEAN_AND_CONF80"]
    dc = res["CLEAN_AND_CONF80_DIFF_CLICKS"]
    b = res["BAL_CLEAN_CONF80"]
    h = res["HEL_CLEAN_CONF80"]

    survives = (
        p["dates"] >= 10
        and p["equal_date_mean"] is not None and p["equal_date_mean"] >= 0.55
        and p["perm_equal_date_p"] is not None and p["perm_equal_date_p"] < 0.05
        and p["lodo_min"] is not None and p["lodo_min"] > 0.50
        and p["pooled_mean"] is not None and p["pooled_mean"] > 0.50
        and p["perm_pooled_p"] is not None and p["perm_pooled_p"] < 0.05
        and dc["dates"] >= 5
        and dc["equal_date_mean"] is not None and dc["equal_date_mean"] > 0.50
        and dc["perm_equal_date_p"] is not None and dc["perm_equal_date_p"] < 0.05
        and b["dates"] >= 5 and b["equal_date_mean"] is not None and b["equal_date_mean"] > 0.50
        and h["dates"] >= 5 and h["equal_date_mean"] is not None and h["equal_date_mean"] > 0.50
    )
    if survives:
        return "SURVIVES_STRICT_GATES"
    collapses = (
        p["dates"] < 10
        or p["equal_date_mean"] is None
        or p["equal_date_mean"] <= 0.50
        or (
            p["equal_date_mean"] < 0.55
            and (p["perm_equal_date_p"] is None or p["perm_equal_date_p"] >= 0.05)
            and (p["perm_pooled_p"] is None or p["perm_pooled_p"] >= 0.05)
        )
    )
    return "COLLAPSES_UNDER_GATES" if collapses else "PARTIAL_DIALECT_OR_WEIGHT"


def main() -> int:
    parser = argparse.ArgumentParser(description="Independent verifier for T-1882 file-tempo contamination audit.")
    parser.add_argument("csv_path", type=Path, help="Path to S782M analysed codas CSV")
    parser.add_argument("--results", type=Path, required=True, help="Path to results.json produced by score.py")
    args = parser.parse_args()

    payload = json.loads(args.results.read_text(encoding="utf-8"))
    assert payload["input_sha256"] == PINNED_SHA256, "results.json SHA-256 mismatch"

    records = read_clean_table(args.csv_path)
    assert len(records) == 5252, f"Expected 5252 deduplicated T-1882 calls, got {len(records)}"

    # Verify exact T-1882 published baseline targets in results.json
    b0 = payload["subsets"]["BASELINE_UNFILTERED"]
    assert (b0["dates"], b0["file_pairs"], b0["type_pairs"], b0["agree"], b0["opposite"], b0["tie"]) == (57, 308, 1153, 616, 535, 2)
    assert round(b0["equal_date_mean"], 8) == 0.64349871
    assert round(b0["pooled_mean"], 8) == round(617 / 1153, 8)

    b1 = payload["subsets"]["BASELINE_UNFILTERED_DIFF_CLICKS"]
    assert (b1["dates"], b1["file_pairs"], b1["type_pairs"], b1["agree"], b1["opposite"], b1["tie"]) == (47, 174, 690, 378, 312, 0)
    assert round(b1["equal_date_mean"], 8) == 0.59165757
    assert round(b1["pooled_mean"], 8) == round(378 / 690, 8)

    filters = [
        ("BASELINE_UNFILTERED", records, False),
        ("BASELINE_UNFILTERED_DIFF_CLICKS", records, True),
        ("CLEAN_ONLY", [r for r in records if r["contam"] == "clean"], False),
        ("CONF80_ONLY", [r for r in records if r["codamax"] is not None and r["codamax"] >= CONF_CUTOFF], False),
        ("CLEAN_AND_CONF80", [r for r in records if r["contam"] == "clean" and r["codamax"] is not None and r["codamax"] >= CONF_CUTOFF], False),
        ("CLEAN_AND_CONF80_DIFF_CLICKS", [r for r in records if r["contam"] == "clean" and r["codamax"] is not None and r["codamax"] >= CONF_CUTOFF], True),
        ("BAL_CLEAN_CONF80", [r for r in records if r["contam"] == "clean" and r["codamax"] is not None and r["codamax"] >= CONF_CUTOFF and r["loc"] == "BAL"], False),
        ("HEL_CLEAN_CONF80", [r for r in records if r["contam"] == "clean" and r["codamax"] is not None and r["codamax"] >= CONF_CUTOFF and r["loc"] == "HEL"], False),
    ]

    rechecked: dict[str, dict] = {}
    for name, sub_recs, diff_only in filters:
        rechecked[name] = verify_subset(name, sub_recs, diff_only, payload["subsets"][name])

    verdict = independent_verdict(rechecked)
    assert verdict == payload["verdict"], f"Verdict mismatch: check={verdict}, results={payload['verdict']}"

    print(f"CHECK PASS ({len(filters)} subsets verified, verdict={verdict})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
