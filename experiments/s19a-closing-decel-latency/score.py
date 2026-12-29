#!/usr/bin/env python3
"""Score the pre-registered S19A closing-deceleration vs. response-latency test.

Strictly implements experiments/s19a-closing-decel-latency/plan.md using only
the Python standard library.
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import random
import statistics
from collections import Counter, defaultdict
from pathlib import Path

EXPECTED_SHA256 = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
SEED = 20261229
MIN_TURNS_PER_DATE = 8
MAX_GAP_S = 5.0
TAG_OFF_TAG = "sw14_106a"
TAG_OFF_TS = 30625.0
EXCLUDED_TAGS = {"sw133b"}
N_BOOTSTRAP = 10000
N_SHUFFLES = 200
ICI_COLS = [f"ICI{i}" for i in range(1, 41)]


def normalize_date(raw: str) -> str:
    s = raw.strip().replace("מרץ", "03").replace("מאי", "05").replace("/", "-")
    parts = s.split("-")
    if len(parts) == 3 and len(parts[0]) == 2 and len(parts[2]) == 4:
        return f"{parts[2]}-{parts[1].zfill(2)}-{parts[0].zfill(2)}"
    return s


def parse_float(val: str) -> float | None:
    if val is None:
        return None
    s = val.strip()
    if not s:
        return None
    try:
        x = float(s)
    except ValueError:
        return None
    if not math.isfinite(x):
        return None
    return x


def average_ranks(values: list[float]) -> list[float]:
    n = len(values)
    order = sorted(range(n), key=lambda i: values[i])
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i + 1
        while j < n and values[order[j]] == values[order[i]]:
            j += 1
        avg = (i + j - 1) / 2.0 + 1.0
        for k in range(i, j):
            ranks[order[k]] = avg
        i = j
    return ranks


def pearson(xs: list[float], ys: list[float]) -> float:
    n = len(xs)
    if n < 2:
        return 0.0
    mx = sum(xs) / n
    my = sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    dx = sum((x - mx) ** 2 for x in xs)
    dy = sum((y - my) ** 2 for y in ys)
    denom = math.sqrt(dx * dy)
    if denom == 0.0:
        return 0.0
    return num / denom


def spearman(xs: list[float], ys: list[float]) -> float:
    if len(xs) < 2:
        return 0.0
    return pearson(average_ranks(xs), average_ranks(ys))


def ols_residual(y: list[float], x: list[float]) -> list[float]:
    n = len(y)
    mx = sum(x) / n
    my = sum(y) / n
    sxx = sum((xi - mx) ** 2 for xi in x)
    if sxx == 0.0:
        return [yi - my for yi in y]
    slope = sum((xi - mx) * (yi - my) for xi, yi in zip(x, y)) / sxx
    intercept = my - slope * mx
    return [yi - (intercept + slope * xi) for xi, yi in zip(x, y)]


def sign_flip_pvalue(rs: list[float], seed: int = SEED) -> float:
    u = len(rs)
    if u == 0:
        return 1.0
    obs = abs(sum(rs) / u)
    if u <= 16:
        total = 1 << u
        ge = 0
        for mask in range(total):
            s = 0.0
            for i in range(u):
                s += rs[i] if (mask & (1 << i)) else -rs[i]
            if abs(s / u) >= obs - 1e-15:
                ge += 1
        return ge / total
    rng = random.Random(seed)
    draws = 100000
    ge = 0
    for _ in range(draws):
        s = sum(r if rng.getrandbits(1) else -r for r in rs)
        if abs(s / u) >= obs - 1e-15:
            ge += 1
    return (ge + 1) / (draws + 1)


def bootstrap_ci(rs: list[float], n_boot: int = N_BOOTSTRAP, seed: int = SEED) -> list[float]:
    u = len(rs)
    if u == 0:
        return [0.0, 0.0]
    rng = random.Random(seed)
    means = []
    for _ in range(n_boot):
        s = 0.0
        for _ in range(u):
            s += rs[rng.randrange(u)]
        means.append(s / u)
    means.sort()
    lo_idx = int(0.025 * (n_boot - 1))
    hi_idx = int(0.975 * (n_boot - 1))
    return [means[lo_idx], means[hi_idx]]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def check_coda_pairs(pairs_path: Path, kept_tags_by_date: dict[str, str], kept_lines: set[int]) -> dict:
    total_s19a_pairs = 0
    remaining_both_kept = 0
    with pairs_path.open(encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row.get("table", "").strip() != "S19A":
                continue
            total_s19a_pairs += 1
            l1 = int(row["line"])
            l2 = int(row["other_line"])
            if l1 in kept_lines and l2 in kept_lines:
                remaining_both_kept += 1
    return {
        "total_s19a_pairs_in_file": total_s19a_pairs,
        "remaining_both_kept_in_selected_views": remaining_both_kept,
    }


def load_rows(csv_path: Path) -> tuple[list[dict], dict]:
    counts = Counter()
    raw_rows = []
    with csv_path.open(encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for line_idx, row in enumerate(reader, start=2):
            counts["total_rows"] += 1
            tag = row.get("Tag", "").strip()
            t_start = parse_float(row.get("TsTo", ""))
            if tag in EXCLUDED_TAGS:
                counts["dropped_sw133b"] += 1
                continue
            if tag == TAG_OFF_TAG and t_start is not None and t_start >= TAG_OFF_TS:
                counts["dropped_tag_off_sw14_106a"] += 1
                continue
            norm_date = normalize_date(row.get("Date", ""))
            if t_start is None:
                counts["dropped_missing_tsto"] += 1
                continue

            # Parse ICIs
            icis: list[float] = []
            for col in ICI_COLS:
                v = parse_float(row.get(col, ""))
                if v is not None and v > 0.0:
                    icis.append(v)

            n_clicks_f = parse_float(row.get("nClicks", ""))
            n_clicks = int(n_clicks_f) if n_clicks_f is not None else -1
            k = len(icis)
            valid_ici = (k >= 3) and (k == n_clicks - 1)
            dur = sum(icis) if k > 0 else (parse_float(row.get("Duration", "")) or 0.0)
            t_end = t_start + dur
            rho_end = None
            ici_last = None
            ici_cv = None
            if valid_ici:
                ici_last = icis[-1]
                ici_prev_med = statistics.median(icis[:-1])
                if ici_prev_med > 0.0:
                    rho_end = math.log(ici_last / ici_prev_med)
                    mean_ici = sum(icis) / k
                    if mean_ici > 0.0 and k >= 2:
                        ici_cv = statistics.stdev(icis) / mean_ici
                else:
                    valid_ici = False

            focal_f = parse_float(row.get("Focal", ""))
            focal = 1 if focal_f == 1.0 else (0 if focal_f == 0.0 else -1)

            raw_rows.append(
                {
                    "csv_line": line_idx,
                    "tag": tag,
                    "date": norm_date,
                    "rec": row.get("REC", "").strip(),
                    "bout": row.get("Bout", "").strip(),
                    "whale": row.get("Whale", "").strip(),
                    "coda_type": row.get("guy_coda_type", "").strip(),
                    "focal": focal,
                    "t_start": t_start,
                    "t_end": t_end,
                    "dur": dur,
                    "k": k,
                    "valid_ici": valid_ici,
                    "ici_last": ici_last,
                    "rho_end": rho_end,
                    "ici_cv": ici_cv,
                }
            )
    counts["rows_after_tag_filters"] = len(raw_rows)
    return raw_rows, dict(counts)


def select_one_view_per_date(rows: list[dict]) -> tuple[list[dict], dict[str, str], dict[str, int]]:
    by_date_tag: dict[str, Counter] = defaultdict(Counter)
    for r in rows:
        by_date_tag[r["date"]][r["tag"]] += 1

    chosen: dict[str, str] = {}
    chosen_counts: dict[str, int] = {}
    for date in sorted(by_date_tag):
        tag_counter = by_date_tag[date]
        # Largest count; tie-break lexicographically smallest tag
        best_tag = min(tag_counter.keys(), key=lambda t: (-tag_counter[t], t))
        chosen[date] = best_tag
        chosen_counts[date] = tag_counter[best_tag]

    kept = [r for r in rows if chosen.get(r["date"]) == r["tag"]]
    return kept, chosen, chosen_counts


def extract_turns(rows: list[dict]) -> list[dict]:
    groups: dict[tuple[str, str, str, str], list[dict]] = defaultdict(list)
    for r in rows:
        groups[(r["date"], r["tag"], r["rec"], r["bout"])].append(r)

    turns = []
    for key in sorted(groups):
        grp = sorted(groups[key], key=lambda r: (r["t_start"], r["t_end"]))
        n = len(grp)
        for i in range(n - 1):
            a = grp[i]
            b = grp[i + 1]
            if not a["whale"] or not b["whale"] or a["whale"] == b["whale"]:
                continue
            if not a["valid_ici"] or a["rho_end"] is None or a["dur"] <= 0.0:
                continue
            gap = b["t_start"] - a["t_end"]
            if not (0.0 < gap <= MAX_GAP_S):
                continue
            onset_gap = b["t_start"] - a["t_start"]
            if onset_gap <= 0.0:
                continue

            # Find future-A placebo: first subsequent row of Whale_A in same (REC, Bout)
            # with t_start > t_B_start and valid rho_end
            a_next_rho = None
            for j in range(i + 2, n):
                c = grp[j]
                if c["whale"] == a["whale"] and c["t_start"] > b["t_start"] and c["valid_ici"] and c["rho_end"] is not None:
                    a_next_rho = c["rho_end"]
                    break

            turns.append(
                {
                    "date": a["date"],
                    "tag": a["tag"],
                    "rec": a["rec"],
                    "bout": a["bout"],
                    "whale_a": a["whale"],
                    "whale_b": b["whale"],
                    "coda_type_a": a["coda_type"],
                    "focal_b": b["focal"],
                    "rho_end_a": a["rho_end"],
                    "ln_dur_a": math.log(a["dur"]),
                    "ln_ici_last_a": math.log(a["ici_last"]),
                    "ln_gap": math.log(gap),
                    "ln_onset_gap": math.log(onset_gap),
                    "rho_end_a_next": a_next_rho,
                    "gap_s": gap,
                }
            )
    return turns


def summarize_arm(by_date_xy: dict[str, tuple[list[float], list[float]]], seed: int = SEED) -> dict:
    per_date = {}
    rs = []
    n_turns = 0
    for d in sorted(by_date_xy):
        xs, ys = by_date_xy[d]
        if len(xs) < MIN_TURNS_PER_DATE:
            continue
        r = spearman(xs, ys)
        per_date[d] = {"n": len(xs), "r": r}
        rs.append(r)
        n_turns += len(xs)

    u = len(rs)
    mean_r = sum(rs) / u if u > 0 else 0.0
    p_val = sign_flip_pvalue(rs, seed=seed) if u > 0 else 1.0
    ci = bootstrap_ci(rs, n_boot=N_BOOTSTRAP, seed=seed) if u > 0 else [0.0, 0.0]
    neg_dates = sum(1 for r in rs if r < 0)
    pos_dates = sum(1 for r in rs if r > 0)
    return {
        "n_dates": u,
        "n_turns": n_turns,
        "mean_r": mean_r,
        "sign_flip_p": p_val,
        "ci95": ci,
        "neg_dates": neg_dates,
        "pos_dates": pos_dates,
        "per_date": per_date,
    }


def shuffle_null_p1(by_date_xy: dict[str, tuple[list[float], list[float]]], obs_mean_r: float) -> dict:
    qual_dates = [d for d in sorted(by_date_xy) if len(by_date_xy[d][0]) >= MIN_TURNS_PER_DATE]
    rng = random.Random(SEED)
    null_means = []
    for _ in range(N_SHUFFLES):
        rs = []
        for d in qual_dates:
            xs, ys = by_date_xy[d]
            xs_shuf = list(xs)
            rng.shuffle(xs_shuf)
            rs.append(spearman(xs_shuf, ys))
        null_means.append(sum(rs) / len(rs) if rs else 0.0)
    null_mean = sum(null_means) / len(null_means) if null_means else 0.0
    ge = sum(1 for m in null_means if abs(m) >= abs(obs_mean_r) - 1e-15)
    p_shift = (ge + 1) / (N_SHUFFLES + 1)
    return {
        "n_shuffles": N_SHUFFLES,
        "null_mean_r": null_mean,
        "excess_mean_r": obs_mean_r - null_mean,
        "ge_count": ge,
        "p_shift": p_shift,
    }


def build_arms(turns: list[dict]) -> dict[str, dict]:
    by_date_turns: dict[str, list[dict]] = defaultdict(list)
    for t in turns:
        by_date_turns[t["date"]].append(t)

    # P1: rho_end_A vs ln(gap_AB)
    p1_xy = {d: ([t["rho_end_a"] for t in ts], [t["ln_gap"] for t in ts]) for d, ts in by_date_turns.items()}
    p1 = summarize_arm(p1_xy)
    shuf = shuffle_null_p1(p1_xy, p1["mean_r"])
    p1["shuffle"] = shuf

    # G1: rho_end_A vs OLS residual of ln(gap_AB) on ln(dur_A) within date
    g1_xy = {}
    for d, ts in by_date_turns.items():
        if len(ts) < MIN_TURNS_PER_DATE:
            continue
        xs = [t["rho_end_a"] for t in ts]
        ys = ols_residual([t["ln_gap"] for t in ts], [t["ln_dur_a"] for t in ts])
        g1_xy[d] = (xs, ys)
    g1 = summarize_arm(g1_xy)

    # G2: rho_end_A vs ln(t_B_start - t_A_start)
    g2_xy = {d: ([t["rho_end_a"] for t in ts], [t["ln_onset_gap"] for t in ts]) for d, ts in by_date_turns.items()}
    g2 = summarize_arm(g2_xy)

    # G3: exclude REC starting with sw061b00
    g3_xy = {}
    for d, ts in by_date_turns.items():
        sub = [t for t in ts if not t["rec"].startswith("sw061b00")]
        if sub:
            g3_xy[d] = ([t["rho_end_a"] for t in sub], [t["ln_gap"] for t in sub])
    g3 = summarize_arm(g3_xy)

    # G4: Focal_B == 1
    g4_xy = {}
    for d, ts in by_date_turns.items():
        sub = [t for t in ts if t["focal_b"] == 1]
        if sub:
            g4_xy[d] = ([t["rho_end_a"] for t in sub], [t["ln_gap"] for t in sub])
    g4 = summarize_arm(g4_xy)

    # G5: within-date guy_coda_type-demeaned rho_end_A vs ln(gap_AB)
    g5_xy = {}
    for d, ts in by_date_turns.items():
        if len(ts) < MIN_TURNS_PER_DATE:
            continue
        type_vals: dict[str, list[float]] = defaultdict(list)
        for t in ts:
            type_vals[t["coda_type_a"]].append(t["rho_end_a"])
        type_means = {ct: sum(vs) / len(vs) for ct, vs in type_vals.items()}
        xs = [t["rho_end_a"] - type_means[t["coda_type_a"]] for t in ts]
        ys = [t["ln_gap"] for t in ts]
        g5_xy[d] = (xs, ys)
    g5 = summarize_arm(g5_xy)

    # G6: matched subset with valid A_next (past vs future-A placebo)
    g6_past_xy = {}
    g6_fut_xy = {}
    for d, ts in by_date_turns.items():
        sub = [t for t in ts if t["rho_end_a_next"] is not None]
        if sub:
            g6_past_xy[d] = ([t["rho_end_a"] for t in sub], [t["ln_gap"] for t in sub])
            g6_fut_xy[d] = ([t["rho_end_a_next"] for t in sub], [t["ln_gap"] for t in sub])
    g6_past = summarize_arm(g6_past_xy)
    g6_future = summarize_arm(g6_fut_xy)

    # G7: residual of rho_end_A on ln(ICI_last_A) within date vs ln(gap_AB)
    g7_xy = {}
    for d, ts in by_date_turns.items():
        if len(ts) < MIN_TURNS_PER_DATE:
            continue
        xs = ols_residual([t["rho_end_a"] for t in ts], [t["ln_ici_last_a"] for t in ts])
        ys = [t["ln_gap"] for t in ts]
        g7_xy[d] = (xs, ys)
    g7 = summarize_arm(g7_xy)

    return {
        "P1": p1,
        "G1": g1,
        "G2": g2,
        "G3": g3,
        "G4": g4,
        "G5": g5,
        "G6_past": g6_past,
        "G6_future": g6_future,
        "G7": g7,
    }


def sign_val(x: float) -> int:
    if x > 0:
        return 1
    if x < 0:
        return -1
    return 0


def evaluate_decision(arms: dict[str, dict]) -> tuple[str, dict[str, bool]]:
    p1 = arms["P1"]
    req_arms = ["P1", "G1", "G3", "G4", "G5"]
    signs = [sign_val(arms[a]["mean_r"]) for a in req_arms]
    checks = {
        "same_sign_P1_G1_G3_G4_G5": (len(set(signs)) == 1 and signs[0] != 0),
        "P1_U_ge_6": p1["n_dates"] >= 6,
        "P1_sign_flip_p_lt_0.025": p1["sign_flip_p"] < 0.025,
        "P1_shuffle_p_lt_0.025": p1["shuffle"]["p_shift"] < 0.025,
        "G6_past_abs_gt_future_abs": abs(arms["G6_past"]["mean_r"]) > abs(arms["G6_future"]["mean_r"]),
    }
    verdict = "SUPPORTED" if all(checks.values()) else "NOT_SUPPORTED"
    return verdict, checks


def main() -> None:
    repo_root = Path(__file__).resolve().parents[2]
    data_path = repo_root.parent / "data" / "S19A.csv"
    pairs_path = repo_root / "tools" / "coda-pairs.csv"
    out_dir = Path(__file__).resolve().parent

    actual_sha = sha256_file(data_path)
    if actual_sha != EXPECTED_SHA256:
        raise RuntimeError(f"SHA-256 mismatch: {actual_sha} != {EXPECTED_SHA256}")

    raw_rows, row_counts = load_rows(data_path)
    kept_rows, chosen_views, chosen_counts = select_one_view_per_date(raw_rows)
    kept_lines = {r["csv_line"] for r in kept_rows}
    pair_audit = check_coda_pairs(pairs_path, chosen_views, kept_lines)
    turns = extract_turns(kept_rows)
    arms = build_arms(turns)
    verdict, checks = evaluate_decision(arms)

    results = {
        "experiment": "s19a-closing-decel-latency",
        "sha256_s19a": actual_sha,
        "seed": SEED,
        "row_counts": row_counts,
        "chosen_views": {d: {"tag": chosen_views[d], "rows": chosen_counts[d]} for d in sorted(chosen_views)},
        "pair_audit": pair_audit,
        "total_qualifying_turns": len(turns),
        "turns_with_future_a": sum(1 for t in turns if t["rho_end_a_next"] is not None),
        "arms": arms,
        "decision_checks": checks,
        "verdict": verdict,
    }

    (out_dir / "results.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")

    lines = [
        f"experiment: s19a-closing-decel-latency",
        f"sha256: {actual_sha}",
        f"rows_total: {row_counts['total_rows']} | dropped_sw133b: {row_counts.get('dropped_sw133b', 0)} | dropped_tag_off: {row_counts.get('dropped_tag_off_sw14_106a', 0)}",
        f"dates_total: {len(chosen_views)} | kept_rows: {len(kept_rows)} | coda_pairs_remaining: {pair_audit['remaining_both_kept_in_selected_views']} / {pair_audit['total_s19a_pairs_in_file']}",
        f"qualifying_turns: {len(turns)} | turns_with_future_A: {results['turns_with_future_a']}",
        "",
        "arm       | U  | turns | mean_r   | 95% CI               | sign-flip p | neg/pos",
        "----------+----+-------+----------+----------------------+-------------+--------",
    ]
    for name in ["P1", "G1", "G2", "G3", "G4", "G5", "G6_past", "G6_future", "G7"]:
        a = arms[name]
        lines.append(
            f"{name:<9} | {a['n_dates']:>2} | {a['n_turns']:>5} | {a['mean_r']:>+.5f} | "
            f"[{a['ci95'][0]:>+.4f}, {a['ci95'][1]:>+.4f}] | {a['sign_flip_p']:.6f}    | {a['neg_dates']}/{a['pos_dates']}"
        )

    sh = arms["P1"]["shuffle"]
    lines.extend(
        [
            "",
            f"P1 shuffle null ({sh['n_shuffles']} draws): null_mean_r={sh['null_mean_r']:+.5f}, excess={sh['excess_mean_r']:+.5f}, ge={sh['ge_count']}, p_shift={sh['p_shift']:.6f}",
            "",
            "decision checks:",
        ]
    )
    for k, v in checks.items():
        lines.append(f"  - {k}: {v}")
    lines.append(f"VERDICT: {verdict}")

    output_text = "\n".join(lines) + "\n"
    (out_dir / "output.txt").write_text(output_text, encoding="utf-8")
    print(output_text, end="")


if __name__ == "__main__":
    main()
