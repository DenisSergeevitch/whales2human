#!/usr/bin/env python3
"""Independent stdlib-only verifier for S03 vowel-switch gap localization.

Zero imports from score.py. Independently parses codasp.galapagos.20260423.csv,
recomputes all hygiene counts, observed metrics, within-coda permutations,
equal-date cluster bootstrap 95% CIs, LODO ranges, diagnostics, and verdicts,
and asserts agreement with experiments/s03-vowel-switch-gaps/results.json.
"""
from __future__ import annotations

import argparse
import csv
import datetime
import hashlib
import json
import math
import random
import sys
from pathlib import Path

PINNED_SHA256 = "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"
TOL = 1e-9
PLAN_COMMIT = "7ca2402b9"
MIN_GAP, MAX_GAP, COPY_TOL = 0.015, 5.0, 0.002


def verify_sha256(path: Path) -> str:
    hasher = hashlib.sha256()
    with path.open("rb") as fh:
        while True:
            buf = fh.read(65536)
            if not buf:
                break
            hasher.update(buf)
    digest = hasher.hexdigest()
    if digest != PINNED_SHA256:
        raise AssertionError(f"SHA-256 mismatch: {digest} != {PINNED_SHA256}")
    return digest


def check_close(label: str, got: float, exp: float, tol: float = TOL) -> None:
    if abs(got - exp) > tol:
        raise AssertionError(f"Mismatch on {label}: got={got:.12g}, expected={exp:.12g}")


def interp_quantile(sorted_xs: list[float], q: float) -> float:
    idx = q * (len(sorted_xs) - 1)
    lo = int(idx)
    hi = min(lo + 1, len(sorted_xs) - 1)
    frac = idx - lo
    return sorted_xs[lo] * (1.0 - frac) + sorted_xs[hi] * frac


def compare(label: str, got, exp) -> None:
    """Every key, count and number in got must equal exp, and exp may hold nothing more."""
    if isinstance(got, dict):
        if not isinstance(exp, dict) or set(got) != set(exp):
            raise AssertionError(f"Keys differ on {label}")
        for k in got:
            compare(f"{label}.{k}", got[k], exp[k])
    elif isinstance(got, float) and isinstance(exp, (int, float)):
        check_close(label, got, exp)
    elif got != exp:
        raise AssertionError(f"Mismatch on {label}: got={got}, expected={exp}")


def gap_rows(records: list[tuple]) -> list[tuple]:
    """One row per gap: ln gap, switch or not, slot, last slot, direction."""
    return [
        (r[4][k], r[7][k] != r[7][k + 1], k, r[2] - 2, r[7][k] + "->" + r[7][k + 1])
        for r in records for k in range(r[2] - 1)
    ]


def avg(xs) -> float:
    xs = list(xs)
    return sum(xs) / len(xs)


def switch_rates(records: list[tuple]) -> dict[str, float]:
    g = [x for x in gap_rows(records) if x[3] >= 2]
    return {
        "p_edge": avg(x[1] for x in g if x[2] in (0, x[3])),
        "p_first": avg(x[1] for x in g if x[2] == 0),
        "p_last": avg(x[1] for x in g if x[2] == x[3]),
        "p_int": avg(x[1] for x in g if 0 < x[2] < x[3]),
    }


def diagnostics(records: list[tuple], columns: list[tuple[str, str]]) -> dict:
    g = gap_rows(records)
    inner = [x for x in g if x[2] < x[3]]

    def directions(rows: list[tuple]) -> dict:
        out = {}
        for t in ("a->a", "i->i", "a->i", "i->a"):
            v = [x[0] for x in rows if x[4] == t]
            out[t] = {"n_gaps": len(v), "mean_ln_ici": avg(v), "geom_mean_ici_s": math.exp(avg(v))}
        return out

    def gap_diff(rows: list[tuple]) -> float:
        return avg(x[0] for x in rows if x[1]) - avg(x[0] for x in rows if not x[1])

    strata = {}
    for name, lo, hi in (("n3", 3, 3), ("n4_5", 4, 5), ("n6plus", 6, 99)):
        sub = [r for r in records if lo <= r[2] <= hi]
        sg = gap_rows(sub)
        p = switch_rates(sub) if lo > 3 else None
        strata[name] = {
            "n_codas": len(sub),
            "n_dates": len({r[0] for r in sub}),
            "n_switch_gaps": sum(x[1] for x in sg),
            "n_nonswitch_gaps": sum(not x[1] for x in sg),
            "pooled_lnici_full": gap_diff(sg),
            "pooled_lnici_nolast": gap_diff([x for x in sg if x[2] < x[3]]),
            "pooled_edge_excess": p and p["p_edge"] - p["p_int"],
            "pooled_first_excess": p and p["p_first"] - p["p_int"],
            "pooled_last_excess": p and p["p_last"] - p["p_int"],
        }
    last = avg(x[0] for x in g if x[2] == x[3])
    rest = avg(x[0] for x in inner)
    return {
        "transitions_full": directions(g),
        "transitions_nolast": directions(inner),
        "length_strata": strata,
        "terminal_lengthening_check": {
            "mean_ln_last_gap": last,
            "mean_ln_nonlast_gaps": rest,
            "diff_last_minus_nonlast_ln": last - rest,
            "geom_ratio_last_over_nonlast": math.exp(last - rest),
            "frac_codas_last_gap_longest": avg(max(r[3]) == r[3][-1] for r in records),
        },
        "autovbycoda_counts": {v: [c[0] for c in columns].count(v) for v in {c[0] for c in columns}},
        "mismatchN_counts": {v: [c[1] for c in columns].count(v) for v in {c[1] for c in columns}},
    }


def parse_rows(csv_path: Path) -> tuple[list[tuple], dict[str, int]]:
    stats = {
        "total_rows": 0,
        "dropped_bad_date": 0,
        "dropped_bad_ici": 0,
        "dropped_lt3_clicks": 0,
        "dropped_bad_vowel_str": 0,
        "dropped_dedup_2ms": 0,
        "excluded_pure_a": 0,
        "excluded_pure_i": 0,
    }
    seen: dict[tuple[str, int], list[list[float]]] = {}
    records: list[tuple] = []

    with csv_path.open("r", encoding="utf-8", newline="") as fh:
        rdr = csv.DictReader(fh)
        for line_no, rec in enumerate(rdr, start=1):
            stats["total_rows"] += 1
            raw_d = (rec.get("date") or "").strip()
            if len(raw_d) != 8 or not raw_d.isdigit():
                stats["dropped_bad_date"] += 1
                continue
            try:
                iso_d = datetime.date(int(raw_d[:4]), int(raw_d[4:6]), int(raw_d[6:8])).isoformat()
            except ValueError:
                stats["dropped_bad_date"] += 1
                continue

            gaps: list[float] = []
            blank_hit = False
            bad = False
            for j in range(1, 26):
                cell = (rec.get(f"ICI{j}") or "").strip()
                if not cell:
                    blank_hit = True
                    continue
                if blank_hit:
                    bad = True
                    break
                try:
                    x = float(cell)
                except ValueError:
                    bad = True
                    break
                if not math.isfinite(x) or not (MIN_GAP <= x <= MAX_GAP):
                    bad = True
                    break
                gaps.append(x)
            if bad:
                stats["dropped_bad_ici"] += 1
                continue
            if len(gaps) < 2:
                stats["dropped_lt3_clicks"] += 1
                continue

            n_clicks = len(gaps) + 1
            vs = (rec.get("autovpkcodastr") or "").strip().lower()
            if len(vs) != n_clicks or set(vs) - {"a", "i"}:
                stats["dropped_bad_vowel_str"] += 1
                continue

            bkey = (iso_d, n_clicks)
            prevs = seen.setdefault(bkey, [])
            dup = any(max(abs(u - v) for u, v in zip(gaps, p)) <= COPY_TOL for p in prevs)
            if dup:
                stats["dropped_dedup_2ms"] += 1
                continue
            prevs.append(gaps)

            uniq = set(vs)
            if uniq == {"a"}:
                stats["excluded_pure_a"] += 1
                continue
            if uniq == {"i"}:
                stats["excluded_pure_i"] += 1
                continue

            lns = [math.log(g) for g in gaps]
            mu_f = sum(lns) / len(lns)
            zf = [u - mu_f for u in lns]
            if len(lns) >= 3:
                mu_nl = sum(lns[:-1]) / (len(lns) - 1)
                znl = [u - mu_nl for u in lns[:-1]]
            else:
                znl = []
            cols = tuple((rec.get(c) or "").strip() for c in ("autovbycoda", "mismatchN"))
            records.append((iso_d, line_no, n_clicks, gaps, lns, zf, znl, vs, cols))

    records.sort(key=lambda r: (r[0], r[1]))
    stats["kept_mixed_codas"] = len(records)
    stats["kept_mixed_n4plus"] = sum(1 for r in records if r[2] >= 4)
    stats["kept_dates"] = len({r[0] for r in records})
    stats["kept_dates_n4plus"] = len({r[0] for r in records if r[2] >= 4})
    stats["total_gaps"] = sum(len(r[3]) for r in records)
    stats["nonterminal_gaps"] = sum(len(r[3]) - 1 for r in records)
    return records, stats


def eval_strings(records: list[tuple], strings: list[str], dates: list[str]) -> tuple[dict[str, float], dict[str, dict[str, float | None]]]:
    dmap = {d: i for i, d in enumerate(dates)}
    nd = len(dates)

    # Pooled counters: [sum_sw, cnt_sw, sum_ns, cnt_ns]
    p_ln_f = [0.0, 0, 0.0, 0]
    p_z_f = [0.0, 0, 0.0, 0]
    p_ln_nl = [0.0, 0, 0.0, 0]
    p_z_nl = [0.0, 0, 0.0, 0]
    p_edge = [0, 0]
    p_first = [0, 0]
    p_last = [0, 0]
    p_int = [0, 0]

    d_ln_f = [[0.0, 0, 0.0, 0] for _ in range(nd)]
    d_z_f = [[0.0, 0, 0.0, 0] for _ in range(nd)]
    d_ln_nl = [[0.0, 0, 0.0, 0] for _ in range(nd)]
    d_z_nl = [[0.0, 0, 0.0, 0] for _ in range(nd)]
    d_edge = [[0, 0] for _ in range(nd)]
    d_first = [[0, 0] for _ in range(nd)]
    d_last = [[0, 0] for _ in range(nd)]
    d_int = [[0, 0] for _ in range(nd)]

    for (iso_d, _lno, n_clicks, _gaps, lns, zf, znl, _orig_s, _cols), s in zip(records, strings):
        di = dmap[iso_d]
        m = n_clicks - 1
        for k in range(m):
            sw = s[k] != s[k + 1]
            off = 0 if sw else 2
            p_ln_f[off] += lns[k]
            p_ln_f[off + 1] += 1
            p_z_f[off] += zf[k]
            p_z_f[off + 1] += 1
            d_ln_f[di][off] += lns[k]
            d_ln_f[di][off + 1] += 1
            d_z_f[di][off] += zf[k]
            d_z_f[di][off + 1] += 1
            if k < m - 1:
                p_ln_nl[off] += lns[k]
                p_ln_nl[off + 1] += 1
                d_ln_nl[di][off] += lns[k]
                d_ln_nl[di][off + 1] += 1
                if m >= 3:
                    p_z_nl[off] += znl[k]
                    p_z_nl[off + 1] += 1
                    d_z_nl[di][off] += znl[k]
                    d_z_nl[di][off + 1] += 1

        if m >= 3:
            s0 = 1 if s[0] != s[1] else 0
            sm = 1 if s[m - 1] != s[m] else 0
            p_first[0] += s0
            p_first[1] += 1
            p_last[0] += sm
            p_last[1] += 1
            p_edge[0] += s0 + sm
            p_edge[1] += 2
            d_first[di][0] += s0
            d_first[di][1] += 1
            d_last[di][0] += sm
            d_last[di][1] += 1
            d_edge[di][0] += s0 + sm
            d_edge[di][1] += 2
            for k in range(1, m - 1):
                sk = 1 if s[k] != s[k + 1] else 0
                p_int[0] += sk
                p_int[1] += 1
                d_int[di][0] += sk
                d_int[di][1] += 1

    def diff4(a: list) -> float | None:
        if a[1] == 0 or a[3] == 0:
            return None
        return a[0] / a[1] - a[2] / a[3]

    by_date: dict[str, dict[str, float | None]] = {
        k: {} for k in (
            "lnici_full", "centered_full", "lnici_nolast", "centered_nolast",
            "edge_excess", "first_excess", "last_excess",
        )
    }
    for di, d in enumerate(dates):
        by_date["lnici_full"][d] = diff4(d_ln_f[di])
        by_date["centered_full"][d] = diff4(d_z_f[di])
        by_date["lnici_nolast"][d] = diff4(d_ln_nl[di])
        by_date["centered_nolast"][d] = diff4(d_z_nl[di])
        if d_int[di][1] > 0:
            pi = d_int[di][0] / d_int[di][1]
            by_date["edge_excess"][d] = d_edge[di][0] / d_edge[di][1] - pi
            by_date["first_excess"][d] = d_first[di][0] / d_first[di][1] - pi
            by_date["last_excess"][d] = d_last[di][0] / d_last[di][1] - pi
        else:
            by_date["edge_excess"][d] = None
            by_date["first_excess"][d] = None
            by_date["last_excess"][d] = None

    def eq_mean(mp: dict[str, float | None]) -> float:
        vs = [v for v in mp.values() if v is not None]
        return sum(vs) / len(vs)

    p_int_rate = p_int[0] / p_int[1]
    out = {
        "pooled_lnici_full": diff4(p_ln_f),
        "pooled_centered_full": diff4(p_z_f),
        "pooled_lnici_nolast": diff4(p_ln_nl),
        "pooled_centered_nolast": diff4(p_z_nl),
        "pooled_edge_excess": p_edge[0] / p_edge[1] - p_int_rate,
        "pooled_first_excess": p_first[0] / p_first[1] - p_int_rate,
        "pooled_last_excess": p_last[0] / p_last[1] - p_int_rate,
        "equal_date_lnici_full": eq_mean(by_date["lnici_full"]),
        "equal_date_centered_full": eq_mean(by_date["centered_full"]),
        "equal_date_lnici_nolast": eq_mean(by_date["lnici_nolast"]),
        "equal_date_centered_nolast": eq_mean(by_date["centered_nolast"]),
        "equal_date_edge_excess": eq_mean(by_date["edge_excess"]),
        "equal_date_first_excess": eq_mean(by_date["first_excess"]),
        "equal_date_last_excess": eq_mean(by_date["last_excess"]),
    }
    return out, by_date


def main() -> None:
    ap = argparse.ArgumentParser(description="Independent check of S03 vowel-switch gap results.")
    ap.add_argument("--s03", required=True, help="Path to codasp.galapagos.20260423.csv")
    ap.add_argument(
        "--results",
        default="experiments/s03-vowel-switch-gaps/results.json",
        help="Path to results.json to verify",
    )
    args = ap.parse_args()

    s03_path = Path(args.s03)
    res_path = Path(args.results)

    verify_sha256(s03_path)
    expected = json.loads(res_path.read_text(encoding="utf-8"))

    own = {
        "sha256": PINNED_SHA256, "plan_commit": PLAN_COMMIT,
        "min_ici_s": MIN_GAP, "max_ici_s": MAX_GAP, "dedup_tol_s": COPY_TOL,
    }
    compare("metadata", own, {k: expected["metadata"].get(k) for k in own})

    records, stats = parse_rows(s03_path)
    for k, v in stats.items():
        if expected["hygiene_counts"][k] != v:
            raise AssertionError(f"Hygiene count mismatch on {k}: got={v}, exp={expected['hygiene_counts'][k]}")

    dates = sorted({r[0] for r in records})
    obs_strs = [r[7] for r in records]
    obs_sum, obs_by_date = eval_strings(records, obs_strs, dates)

    compare("pooled_rates", switch_rates(records), expected["pooled_rates"])
    compare("diagnostics", diagnostics(records, [r[8] for r in records]), expected["diagnostics"])

    # Added after scoring: 4+ clicks, one odd click against two or more
    rarer = [min(s.count("a"), s.count("i")) for s in obs_strs]
    groups = {
        "one_odd_click": [j for j, r in enumerate(records) if r[2] >= 4 and rarer[j] == 1],
        "two_or_more": [j for j, r in enumerate(records) if r[2] >= 4 and rarer[j] > 1],
    }

    def group_edge(js: list[int], strings: list[str]) -> float:
        by_d: dict[str, list[list[bool]]] = {}
        for j in js:
            s = strings[j]
            by_d.setdefault(records[j][0], []).append([x != y for x, y in zip(s, s[1:])])
        return avg(
            avg(v for w in ws for v in (w[0], w[-1])) - avg(v for w in ws for v in w[1:-1])
            for ws in by_d.values()
        )

    g_hist: dict[str, list[float]] = {k: [] for k in groups}

    # Random shuffles (999 draws, seed 20261226)
    n_perm = expected["metadata"]["n_perm"]
    seed = expected["metadata"]["seed"]
    rng = random.Random(seed)
    mkeys = list(obs_sum.keys())
    p_hist: dict[str, list[float]] = {k: [] for k in mkeys}
    dkeys = list(obs_by_date.keys())
    d_p_sum: dict[str, dict[str, float]] = {dk: {d: 0.0 for d in dates} for dk in dkeys}
    d_p_cnt: dict[str, dict[str, int]] = {dk: {d: 0 for d in dates} for dk in dkeys}

    for _ in range(n_perm):
        pstrs = []
        for r in records:
            arr = list(r[7])
            rng.shuffle(arr)
            pstrs.append("".join(arr))
        ps, pbd = eval_strings(records, pstrs, dates)
        for k, js in groups.items():
            g_hist[k].append(group_edge(js, pstrs))
        for k in mkeys:
            p_hist[k].append(ps[k])
        for dk in dkeys:
            for d, val in pbd[dk].items():
                if val is not None:
                    d_p_sum[dk][d] += val
                    d_p_cnt[dk][d] += 1

    for k in mkeys:
        obs_v = obs_sum[k]
        p_mu = sum(p_hist[k]) / len(p_hist[k])
        adj = obs_v - p_mu
        p_val = (1 + sum(1 for x in p_hist[k] if abs(x - p_mu) >= abs(adj))) / (n_perm + 1)
        exp_m = expected["metrics"][k]
        check_close(f"metrics.{k}.obs", obs_v, exp_m["obs"])
        check_close(f"metrics.{k}.perm_mean", p_mu, exp_m["perm_mean"])
        check_close(f"metrics.{k}.adj", adj, exp_m["adj"])
        check_close(f"metrics.{k}.p_perm", p_val, exp_m["p_perm"])

    split = {}
    for k, js in groups.items():
        ob, mu = group_edge(js, obs_strs), avg(g_hist[k])
        far = sum(1 for x in g_hist[k] if abs(x - mu) >= abs(ob - mu))
        split[k] = {
            "n_codas": len(js), "n_dates": len({records[j][0] for j in js}),
            "obs": ob, "perm_mean": mu, "adj": ob - mu, "p_perm": (1 + far) / (n_perm + 1),
        }
    compare("added_after_scoring", {
        "edge_excess_by_odd_clicks": split,
        "adj_needed_for_p01": {
            k: sorted(abs(x - avg(p_hist[k])) for x in p_hist[k])[-9]
            for k in ("equal_date_lnici_full", "equal_date_edge_excess")
        },
        "last_gap_ratio_paired_within_coda": math.exp(avg(r[4][-1] - avg(r[4][:-1]) for r in records)),
    }, expected["added_after_scoring"])

    table = []
    for d in dates:
        day = [r for r in records if r[0] == d]
        row = {
            "date": d, "n_codas": len(day), "n_codas_n4plus": sum(r[2] >= 4 for r in day),
            "n_gaps": sum(r[2] - 1 for r in day),
        }
        for dk in dkeys:
            row[dk] = obs_by_date[dk][d]
            row[f"{dk}_adj"] = obs_by_date[dk][d] - d_p_sum[dk][d] / d_p_cnt[dk][d]
        table.append(row)
    if len(table) != len(expected["per_date"]):
        raise AssertionError("per_date has a different number of dates")
    for row, exp_row in zip(table, expected["per_date"]):
        compare(f"per_date.{row['date']}", row, exp_row)

    # Equal-date cluster bootstrap (999 draws, seed 20261226) and LODO
    n_boot = expected["metadata"]["n_boot"]
    for dk in dkeys:
        raw_list = []
        adj_list = []
        for d in dates:
            ov = obs_by_date[dk][d]
            if ov is not None and d_p_cnt[dk][d] > 0:
                raw_list.append(ov)
                adj_list.append(ov - d_p_sum[dk][d] / d_p_cnt[dk][d])

        for mode, arr in (("raw", raw_list), ("adj", adj_list)):
            rb = random.Random(seed)
            n_d = len(arr)
            bmeans = sorted(sum(rb.choices(arr, k=n_d)) / n_d for _ in range(n_boot))
            ci = [interp_quantile(bmeans, 0.025), interp_quantile(bmeans, 0.975)]
            exp_b = expected["date_bootstrap"][dk]
            compare(f"boot.{dk}.n_dates", n_d, exp_b["n_dates"])
            compare(f"boot.{dk}.positive_{mode}", sum(x > 0 for x in arr), exp_b[f"dates_positive_{mode}"])
            check_close(f"boot.{dk}.{mode}_mean", sum(arr) / n_d, exp_b[f"{mode}_mean"])
            check_close(f"boot.{dk}.{mode}_ci_lo", ci[0], exp_b[f"{mode}_boot_ci95"][0])
            check_close(f"boot.{dk}.{mode}_ci_hi", ci[1], exp_b[f"{mode}_boot_ci95"][1])

            tot = sum(arr)
            lodos = [(tot - x) / (n_d - 1) for x in arr]
            check_close(f"lodo.{dk}.{mode}_min", min(lodos), expected["lodo"][dk][f"{mode}_min"])
            check_close(f"lodo.{dk}.{mode}_max", max(lodos), expected["lodo"][dk][f"{mode}_max"])

    # Independent verdict verification
    fm = expected["metrics"]["equal_date_lnici_full"]
    fci = expected["date_bootstrap"]["lnici_full"]["adj_boot_ci95"]
    nm = expected["metrics"]["equal_date_lnici_nolast"]
    nci = expected["date_bootstrap"]["lnici_nolast"]["adj_boot_ci95"]
    f_pos = fm["adj"] > 0 and fm["p_perm"] < 0.01 and fci[0] > 0
    f_neg = fm["adj"] < 0 and fm["p_perm"] < 0.01 and fci[1] < 0
    n_pos = nm["adj"] > 0 and nm["p_perm"] < 0.05 and nci[0] > 0
    n_neg = nm["adj"] < 0 and nm["p_perm"] < 0.05 and nci[1] < 0
    if f_pos and n_pos:
        gv = "LONGER_SWITCH_GAPS"
    elif f_neg and n_neg:
        gv = "SHORTER_SWITCH_GAPS"
    elif f_pos or f_neg:
        gv = "TERMINAL_CONFOUNDED"
    else:
        gv = "NULL"

    em = expected["metrics"]["equal_date_edge_excess"]
    eci = expected["date_bootstrap"]["edge_excess"]["raw_boot_ci95"]
    fim = expected["metrics"]["equal_date_first_excess"]
    fici = expected["date_bootstrap"]["first_excess"]["raw_boot_ci95"]
    e_pass = em["p_perm"] < 0.01 and (eci[0] > 0 or eci[1] < 0)
    fi_pass = fim["p_perm"] < 0.05 and (
        (em["obs"] > 0 and fici[0] > 0) or (em["obs"] < 0 and fici[1] < 0)
    )
    if e_pass and fi_pass:
        ev = "EDGE_LOCALIZED"
    elif e_pass:
        ev = "CLOSING_EDGE_ONLY"
    else:
        ev = "NULL"

    if gv != expected["verdict"]["gap_duration"]:
        raise AssertionError(f"gap_duration verdict mismatch: {gv} != {expected['verdict']['gap_duration']}")
    if ev != expected["verdict"]["edge_localization"]:
        raise AssertionError(f"edge_localization verdict mismatch: {ev} != {expected['verdict']['edge_localization']}")

    print(
        f"CHECK PASS (codas={stats['kept_mixed_codas']}, dates={stats['kept_dates']}, "
        f"gap_duration={gv}, edge_localization={ev})"
    )


if __name__ == "__main__":
    try:
        main()
    except AssertionError as exc:
        print(f"CHECK FAIL: {exc}", file=sys.stderr)
        sys.exit(1)
