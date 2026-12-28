#!/usr/bin/env python3
"""Independent verification script for W2-2 rhythm-ratio quantization.

ZERO imports from score.py. Independently re-reads all 5 CSVs, verifies SHA-256
checksums, recomputes the kept and uneven coda counts, equal-date and pooled excesses,
per-target excesses, leave-largest-date-out sensitivity, S02 clan breakdowns,
half-width sensitivity, and the intervals and p values with the seed and the
number of draws of the plan, and compares them with results.json (within 1e-11).
Not compared: rows_total, tag_days_kept and the excluded rows by reason;
n_regular_codas and frac_regular_codas; n_codas of each test; equal_date_on,
equal_date_flank and equal_date_on_off_ratio; pooled_on and pooled_flank; the
densities; for each single target pooled_on, pooled_flank and the on/off ratio;
the labels and settings (protocol, source_id, file, basin, target, n_boot);
h1_pass_count, h2_pass_count and h2_pass_basins.

With --after it checks after_scoring.json, the analyses added after scoring:
scores and intervals within 1e-11, p values with another seed and 199 draws,
within four standard errors plus 0.01, means of the shuffles within four
standard errors plus 0.0001, planted shares within 0.03. Not compared there: the
planted scores, means and p values, dropped_codas without sw115, the number of
S19A codas ("of"), n_null, seed and note.

Usage:
    python3 -I experiments/rhythm-ratio-quantization/check.py \
        --inputs-dir "$INPUTS_DIR" \
        --results experiments/rhythm-ratio-quantization/results.json
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import math
import random
import statistics
from pathlib import Path

EPS = 1e-11
PLAN_SEED = 20261226
CHECK_SEED = 987654321  # for the analyses added after scoring

SHAS = {
    "S02": ("S02/pacific_coda_data.csv", "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"),
    "S782M": ("S782M/data_MedSpermWhales_AnalysedCodas.csv", "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"),
    "S01": ("S01/DominicaCodas.csv", "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"),
    "S03": ("S03/codasp.galapagos.20260423.csv", "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"),
    "S19A": ("S19A/dswp-2014-2016-retagged-maor-2025.csv", "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"),
}

HEB = {
    "ינואר": "01", "פברואר": "02", "מרץ": "03", "אפריל": "04",
    "מאי": "05", "יוני": "06", "יולי": "07", "אוגוסט": "08",
    "ספטמבר": "09", "אוקטובר": "10", "נובמבר": "11", "דצמבר": "12",
}


def digest(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        while True:
            b = fh.read(65536)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def to_num(s: str | None) -> float | None:
    if s is None:
        return None
    s = s.strip()
    if not s:
        return None
    try:
        x = float(s)
        return x if math.isfinite(x) else None
    except ValueError:
        return None


def to_int(s: str | None) -> int | None:
    x = to_num(s)
    if x is None or not x.is_integer():
        return None
    return int(x)


def dmy_iso(s: str) -> str | None:
    s = s.strip()
    for f in ("%d/%m/%Y", "%d-%m-%Y", "%Y-%m-%d"):
        try:
            return dt.datetime.strptime(s, f).date().isoformat()
        except ValueError:
            pass
    return None


def read_s02(p: Path) -> list[tuple[str, int, tuple[float, ...], str]]:
    out = []
    with p.open("r", encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh):
            d = (r.get("date") or "").strip()
            if len(d) != 10 or d[4] != "-" or d[7] != "-":
                continue
            try:
                dt.date.fromisoformat(d)
            except ValueError:
                continue
            clan = (r.get("clan_name") or "").strip()
            if not clan or clan.lower() in ("#n/a", "na"):
                continue
            nc = to_int(r.get("nclicks"))
            if nc is None or not (3 <= nc <= 31):
                continue
            vals = [to_num(r.get(f"ICI{k}")) for k in range(1, nc)]
            if any(v is None or v < 0.015 for v in vals):
                continue
            out.append((d, nc, tuple(vals), clan))
    return out


def read_s782m(p: Path) -> list[tuple[str, int, tuple[float, ...]]]:
    out = []
    buckets: dict[tuple[str, str, int], list[tuple[float, ...]]] = {}
    with p.open("r", encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh):
            if (r.get("codacontam") or "").strip().lower() != "clean":
                continue
            y, m, d = to_int(r.get("year")), to_int(r.get("month")), to_int(r.get("day"))
            if None in (y, m, d):
                continue
            try:
                iso = dt.date(y, m, d).isoformat()
            except ValueError:
                continue
            nc = to_int(r.get("nclicks"))
            if nc is None or not (3 <= nc <= 10):
                continue
            vals = [to_num(r.get(f"ICI{k}")) for k in range(1, nc)]
            if any(v is None or v < 0.015 for v in vals):
                continue
            tvals = tuple(vals)
            key = (iso, (r.get("loc") or "").strip(), nc)
            prevs = buckets.setdefault(key, [])
            if any(max(abs(a - b) for a, b in zip(tvals, pv)) <= 0.002 for pv in prevs):
                continue
            prevs.append(tvals)
            out.append((iso, nc, tvals))
    return out


def read_s01(p: Path) -> list[tuple[str, int, tuple[float, ...]]]:
    bad = {"", "noise", "-noise", "i", "na", "#n/a"}
    out = []
    with p.open("r", encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh):
            iso = dmy_iso(r.get("Date") or "")
            if iso is None:
                continue
            ct = (r.get("CodaType") or "").strip().lower()
            if ct in bad or ct.endswith("-noise"):
                continue
            nc = to_int(r.get("nClicks"))
            if nc is None or not (3 <= nc <= 10):
                continue
            vals = [to_num(r.get(f"ICI{k}")) for k in range(1, nc)]
            if any(v is None or v < 0.015 for v in vals):
                continue
            out.append((iso, nc, tuple(vals)))
    return out


def read_s03(p: Path) -> list[tuple[str, int, tuple[float, ...]]]:
    out = []
    with p.open("r", encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh):
            s = (r.get("date") or "").strip()
            if len(s) != 8 or not s.isdigit():
                continue
            try:
                iso = dt.date(int(s[:4]), int(s[4:6]), int(s[6:])).isoformat()
            except ValueError:
                continue
            vals = []
            ended = False
            ok = True
            for k in range(1, 26):
                raw = (r.get(f"ICI{k}") or "").strip()
                if not raw:
                    ended = True
                else:
                    if ended:
                        ok = False
                        break
                    v = to_num(raw)
                    if v is None or v < 0.015:
                        ok = False
                        break
                    vals.append(v)
            if not ok or len(vals) < 2:
                continue
            out.append((iso, len(vals) + 1, tuple(vals)))
    return out


def read_s19a(p: Path) -> list[tuple[str, int, tuple[float, ...], str]]:
    groups: dict[str, dict[str, list[tuple[str, int, tuple[float, ...], str]]]] = {}
    with p.open("r", encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh):
            fval = to_num(r.get("Focal"))
            if fval is None or abs(fval - 1.0) >= 1e-9:
                continue
            raw_d = (r.get("Date") or "").strip()
            for k, v in HEB.items():
                raw_d = raw_d.replace(k, v)
            iso = dmy_iso(raw_d)
            if iso is None:
                continue
            nc = to_int(r.get("nClicks"))
            if nc is None or not (3 <= nc <= 41):
                continue
            vals = [to_num(r.get(f"ICI{k}")) for k in range(1, nc)]
            if any(v is None or v < 0.015 for v in vals):
                continue
            tag = (r.get("Tag") or "").strip()
            td = tag[:-1] if len(tag) >= 2 and tag[-1].isalpha() else tag
            groups.setdefault(td, {}).setdefault(tag, []).append((td, nc, tuple(vals), iso))
    out = []
    for td in sorted(groups):
        best = sorted(groups[td].keys(), key=lambda t: (-len(groups[td][t]), t))[0]
        out.extend(groups[td][best])
    return out


def compute_metrics(rows: list[tuple[str, int, tuple[float, ...]]], targets: list[tuple[str, float]], delta: float = 0.020):
    by_d: dict[str, list[float]] = {}
    for d, _, icis in rows:
        lst = by_d.setdefault(d, [])
        for a, b in zip(icis, icis[1:]):
            lst.append(a / (a + b))
    dates = sorted(by_d)
    d_ex = []
    parts = []
    tot_r = 0
    tot_on = 0
    tot_fl = 0.0
    pt_d_ex = {name: [] for name, _ in targets}
    pt_on = {name: 0 for name, _ in targets}
    pt_fl = {name: 0.0 for name, _ in targets}
    for d in dates:
        rs = by_d[d]
        nr = len(rs)
        tot_r += nr
        on_c = 0
        fl_c = 0.0
        for name, t in targets:
            t_on = 0
            t_fl = 0.0
            for r in rs:
                if t - delta <= r <= t + delta:
                    t_on += 1
                if t - 1.0 / 24.0 - delta <= r <= t - 1.0 / 24.0 + delta:
                    t_fl += 0.5
                if t + 1.0 / 24.0 - delta <= r <= t + 1.0 / 24.0 + delta:
                    t_fl += 0.5
            on_c += t_on
            fl_c += t_fl
            pt_d_ex[name].append((t_on - t_fl) / nr)
            pt_on[name] += t_on
            pt_fl[name] += t_fl
        d_ex.append((on_c - fl_c) / nr)
        parts.append((nr, on_c, fl_c))
        tot_on += on_c
        tot_fl += fl_c
    per_target = {
        name: (sum(pt_d_ex[name]) / len(dates), (pt_on[name] - pt_fl[name]) / tot_r)
        for name, _ in targets
    }
    return len(dates), tot_r, sum(d_ex) / len(dates), (tot_on - tot_fl) / tot_r, parts, per_target


def null_check(rows: list[tuple[str, int, tuple[float, ...]]], targets: list[tuple[str, float]], n_null: int, seed: int) -> list[list[float]]:
    """For each shuffle the score of each ratio alone, then of their sum. The order of the random calls follows score.py: groups sorted by
    date and click count, then one shuffle for each gap position. The plan does not fix this order."""
    rng = random.Random(seed)
    strata: dict[tuple[str, int], list[tuple[float, ...]]] = {}
    dates = sorted({d for d, _, _ in rows})
    d_idx = {d: i for i, d in enumerate(dates)}
    r_cnt = [0] * len(dates)
    for d, nc, icis in rows:
        strata.setdefault((d, nc), []).append(icis)
        r_cnt[d_idx[d]] += nc - 2
    prepared = []
    for (d, nc) in sorted(strata):
        arr = strata[(d, nc)]
        cols = [[x[k] for x in arr] for k in range(nc - 1)]
        prepared.append((d_idx[d], len(arr), cols))
    delta = 0.020
    scores = []
    for _ in range(n_null):
        acc = [[0.0] * len(targets) for _ in dates]
        for di, m, cols in prepared:
            pcols = [c[:] for c in cols]
            if m >= 2:
                for c in pcols:
                    rng.shuffle(c)
            val = acc[di]
            for c1, c2 in zip(pcols, pcols[1:]):
                for a, b in zip(c1, c2):
                    r = a / (a + b)
                    for j, (_, t) in enumerate(targets):
                        if t - delta <= r <= t + delta:
                            val[j] += 1.0
                        if t - 1.0 / 24.0 - delta <= r <= t - 1.0 / 24.0 + delta:
                            val[j] -= 0.5
                        if t + 1.0 / 24.0 - delta <= r <= t + 1.0 / 24.0 + delta:
                            val[j] -= 0.5
        scores.append([sum(v[j] / n for v, n in zip(acc, r_cnt)) / len(dates) for j in range(len(targets))])
        scores[-1].append(sum(sum(v) / n for v, n in zip(acc, r_cnt)) / len(dates))
    return scores


def boot_check(parts: list[tuple[int, int, float]], seed: int) -> tuple[float, float, float, float]:
    """The planned 1000 draws of dates: both ends for the equal-date and the pooled score."""
    rng = random.Random(seed)
    eq, po = [], []
    for _ in range(1000):
        pick = [parts[rng.randrange(len(parts))] for _ in parts]
        eq.append(sum((on - fl) / nr for nr, on, fl in pick) / len(pick))
        po.append((sum(p[1] for p in pick) - sum(p[2] for p in pick)) / sum(p[0] for p in pick))
    eq.sort()
    po.sort()
    return eq[25], eq[975], po[25], po[975]


def check_planned(label: str, rows: list[tuple[str, int, tuple[float, ...]]], targets: list[tuple[str, float]], obs: float,
                  parts: list[tuple[int, int, float]], res: dict, limit: float) -> bool:
    """Intervals, shuffle and p value with the seed and the number of draws of the plan."""
    b = boot_check(parts, PLAN_SEED)
    for got, name in zip(b, ("eq_ci_lo", "eq_ci_hi", "pooled_ci_lo", "pooled_ci_hi")):
        assert_close(f"{label}.boot.{name}", got, res["bootstrap"][name])
    draws = sorted(x[-1] for x in null_check(rows, targets, 199, PLAN_SEED))
    n = res["cross_coda_null"]
    ge = sum(x >= obs for x in draws)
    p = (1 + ge) / 200
    assert n["n_null"] == 199 and n["ge_count"] == ge, f"{label} count of shuffles mismatch"
    assert_close(f"{label}.null.p", p, n["p_value"])
    assert_close(f"{label}.null.mean", sum(draws) / 199, n["null_mean"])
    assert_close(f"{label}.null.p95", draws[int(0.95 * 199)], n["null_p95"])
    assert_close(f"{label}.null.adjusted", obs - sum(draws) / 199, n["null_adjusted_excess"])
    assert_close(f"{label}.on_off", sum(x[1] for x in parts) / sum(x[2] for x in parts), res["pooled_on_off_ratio"])
    for d in (0.015, 0.025):
        alt = compute_metrics(rows, targets, d)
        assert_close(f"{label}.delta{d}.eq", alt[2], res["bandwidth_sensitivity"][f"delta_{d:.3f}"]["equal_date_excess"])
        assert_close(f"{label}.delta{d}.po", alt[3], res["bandwidth_sensitivity"][f"delta_{d:.3f}"]["pooled_excess"])
    ok = obs > limit and b[0] > 0.0 and p <= 0.05
    assert ok == res["pass"], f"{label} pass mismatch"
    return ok


def assert_close(label: str, got: float, exp: float, tol: float = EPS) -> None:
    if abs(got - exp) > tol:
        raise AssertionError(f"{label}: got {got!r} != expected {exp!r} (diff={abs(got - exp):.3e})")


def check_lodo(label: str, rows: list[tuple[str, int, tuple[float, ...]]], targets: list[tuple[str, float]], lodo_res: dict) -> None:
    counts: dict[str, int] = {}
    for d, _, _ in rows:
        counts[d] = counts.get(d, 0) + 1
    drop_d = min(counts.keys(), key=lambda d: (-counts[d], d))
    assert drop_d == lodo_res["dropped_date"], f"{label} dropped_date mismatch"
    assert counts[drop_d] == lodo_res["dropped_codas"], f"{label} dropped_codas mismatch"
    sub = [x for x in rows if x[0] != drop_d]
    nd, _, eq, po, _, _ = compute_metrics(sub, targets)
    assert nd == lodo_res["remaining_dates"]
    assert_close(f"{label}.lodo.eq", eq, lodo_res["equal_date_excess"])
    assert_close(f"{label}.lodo.po", po, lodo_res["pooled_excess"])


def check_after(res: dict, data: dict, t_all: list[tuple[str, float]], t_non: list[tuple[str, float]], s19a_dates: list[str]) -> None:
    """The analyses added after scoring."""

    def same_test(label: str, rows: list, targets: list, got: dict[str, dict]) -> None:
        draws = null_check(rows, targets, 199, CHECK_SEED)
        for j, sub in enumerate([[t] for t in targets] + [targets]):
            name = sub[0][0] if len(sub) == 1 else "sum"
            if name not in got:
                continue
            _, _, eq, _, parts, _ = compute_metrics(rows, sub)
            assert_close(f"{label}.{name}.eq", eq, got[name]["equal_date_excess"])
            if "ci" in got[name]:
                for a, b in zip(boot_check(parts, PLAN_SEED), got[name]["ci"]):
                    assert_close(f"{label}.{name}.ci", a, b)
            p = (1 + sum(x[j] >= eq - 1e-12 for x in draws)) / 200
            q = got[name]["p_value"]
            assert_close(f"{label}.{name}.p", p, q, 0.01 + 4 * math.sqrt(q * (1 - q) / 199))
            null = [x[j] for x in draws]
            se = statistics.stdev(null) * math.sqrt(1 / len(null) + 1 / got[name]["n_null"])
            assert_close(f"{label}.{name}.null_mean", statistics.fmean(null), got[name]["null_mean"], 0.0001 + 4 * se)
            if "meets_limits" in got[name]:
                ok = eq > (0.020 if name == "1:1" else 0.010) and got[name]["ci"][0] > 0 and q <= 0.05
                assert ok == got[name]["meets_limits"], f"{label}.{name} limits mismatch"

    uneven = {ds: [x for x in rows if max(x[2]) / min(x[2]) >= 1.3] for ds, rows in data.items()}
    for ds, rows in data.items():
        e = res["each_ratio"][ds]
        same_test(ds, rows, t_all, {"1:1": e["1:1"], "sum": e["h1_sum"]})
        same_test(ds, uneven[ds], t_non, {**{n: e[n] for n, _ in t_non}, "sum": e["h2_sum"]})
        each = [(on - fl) / nr for nr, on, fl in compute_metrics(uneven[ds], t_non)[4]]
        left = {d: (sum(each) - x) / (len(each) - 1) for x, d in zip(each, sorted({x[0] for x in uneven[ds]}))}
        for v, end in ((min(left.values()), "lowest"), (max(left.values()), "highest")):
            d, got = res["leave_each_date_out_h2"][ds][f"{end}_without"]
            assert_close(f"{ds}.left.{end}", v, got)
            assert_close(f"{ds}.left.{end} date", left[d], got)  # two dates can tie

    same_test("no_sw115", [x for x in uneven["S19A"] if x[0] != "sw115"], t_non, res["s19a_without_sw115_h2"])
    late = lambda rows: [x for x in rows if not "1992-06-01" <= x[0] <= "1993-04-30"]
    w = res["s02_without_1992_06_to_1993_04"]
    assert w["dropped_codas"] == len(data["S02"]) - len(late(data["S02"]))
    same_test("S02_window_h1", late(data["S02"]), t_all, {"sum": w["h1"]})
    same_test("S02_window_h2", late(uneven["S02"]), t_non, {"sum": w["h2"]})

    twins = sum(
        any(d == iso and n == nc and max(abs(a - b) for a, b in zip(g, icis)) <= 0.002 for d, n, g in data["S01"])
        for iso, (_, nc, icis) in zip(s19a_dates, data["S19A"])
    )
    assert twins == res["s19a_codas_also_in_s01"]["matched"], "S19A codas in S01 mismatch"

    rng = random.Random(CHECK_SEED)
    for label, got in res["planted_s782m"].items():
        gaps = (1, 1, 2) if label.startswith("1:1:2") else (1, 2)
        base = [x for x in uneven["S782M"] if x[1] == 4] if len(gaps) == 3 else uneven["S782M"]
        made = []
        for d, _, icis in base:
            t = sum(icis) if label.endswith("own durations") else math.exp(rng.gauss(0, int(label.split()[-1].rstrip("%")) / 100))
            made.append((d, len(gaps) + 1, tuple(t * g / sum(gaps) for g in gaps)))
        draws = [x[1] for x in null_check(made, t_non, 99, CHECK_SEED)]
        assert_close(f"planted {label}", sum(draws) / 99 / compute_metrics(made, [t_non[1]])[2], got["share_kept_by_null"], 0.03)
    print("CHECK PASS (added after scoring): scores and intervals within 1e-11, p values, means of the shuffles and planted shares within the stated tolerance")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--inputs-dir", type=Path, required=True)
    ap.add_argument("--results", type=Path, default=Path(__file__).resolve().parent / "results.json")
    ap.add_argument("--after", type=Path, help="Check this file of analyses added after scoring instead of the planned ones")
    args = ap.parse_args()

    res = json.loads(args.results.read_text(encoding="utf-8"))
    t_all = [("1:3", 0.25), ("1:2", 1.0 / 3.0), ("1:1", 0.5), ("2:1", 2.0 / 3.0), ("3:1", 0.75)]
    t_non = [("1:3", 0.25), ("1:2", 1.0 / 3.0), ("2:1", 2.0 / 3.0), ("3:1", 0.75)]

    readers = {
        "S02": read_s02,
        "S782M": read_s782m,
        "S01": read_s01,
        "S03": read_s03,
        "S19A": read_s19a,
    }

    if args.after:
        for ds, (rel, exp_sha) in SHAS.items():
            assert digest(args.inputs_dir / rel) == exp_sha, f"{ds} SHA mismatch"
        raw = {ds: readers[ds](args.inputs_dir / rel) for ds, (rel, _) in SHAS.items()}
        data = {ds: [(x[0], x[1], x[2]) for x in rows] for ds, rows in raw.items()}
        check_after(json.loads(args.after.read_text(encoding="utf-8")), data, t_all, t_non, [x[3] for x in raw["S19A"]])
        return

    h1_pass_check = []
    h2_pass_check = []
    for ds, (rel, exp_sha) in SHAS.items():
        fpath = args.inputs_dir / rel
        got_sha = digest(fpath)
        assert got_sha == exp_sha, f"{ds} SHA mismatch"
        assert res["datasets"][ds]["sha256"] == exp_sha, f"{ds} results SHA mismatch"

        raw_rows = readers[ds](fpath)
        rows = [(x[0], x[1], x[2]) for x in raw_rows]
        nonreg = [x for x in rows if max(x[2]) / min(x[2]) >= 1.3]

        ds_res = res["datasets"][ds]
        assert ds_res["cleaning"]["codas_kept"] == len(rows), f"{ds} codas_kept mismatch"
        assert ds_res["n_nonregular_codas"] == len(nonreg), f"{ds} nonreg mismatch"

        # H1 deterministic check
        nd1, nr1, eq1, po1, parts1, pt1 = compute_metrics(rows, t_all)
        assert ds_res["h1_all_5"]["n_dates"] == nd1
        assert ds_res["h1_all_5"]["n_ratios"] == nr1
        assert_close(f"{ds}.h1.eq", eq1, ds_res["h1_all_5"]["equal_date_excess"])
        assert_close(f"{ds}.h1.po", po1, ds_res["h1_all_5"]["pooled_excess"])
        for name, (pt_eq, pt_po) in pt1.items():
            assert_close(f"{ds}.h1.pt.{name}.eq", pt_eq, ds_res["h1_all_5"]["per_target"][name]["equal_date_excess"])
            assert_close(f"{ds}.h1.pt.{name}.po", pt_po, ds_res["h1_all_5"]["per_target"][name]["pooled_excess"])
        check_lodo(f"{ds}.h1", rows, t_all, ds_res["h1_all_5"]["leave_largest_date_out"])

        # H2 deterministic check
        nd2, nr2, eq2, po2, parts2, pt2 = compute_metrics(nonreg, t_non)
        assert ds_res["h2_noniso_4"]["n_dates"] == nd2
        assert ds_res["h2_noniso_4"]["n_ratios"] == nr2
        assert_close(f"{ds}.h2.eq", eq2, ds_res["h2_noniso_4"]["equal_date_excess"])
        assert_close(f"{ds}.h2.po", po2, ds_res["h2_noniso_4"]["pooled_excess"])
        for name, (pt_eq, pt_po) in pt2.items():
            assert_close(f"{ds}.h2.pt.{name}.eq", pt_eq, ds_res["h2_noniso_4"]["per_target"][name]["equal_date_excess"])
            assert_close(f"{ds}.h2.pt.{name}.po", pt_po, ds_res["h2_noniso_4"]["per_target"][name]["pooled_excess"])
        check_lodo(f"{ds}.h2", nonreg, t_non, ds_res["h2_noniso_4"]["leave_largest_date_out"])

        # S02 per-clan verification
        if ds == "S02":
            by_clan: dict[str, list[tuple[str, int, tuple[float, ...]]]] = {}
            for d, nc, icis, clan in raw_rows:
                by_clan.setdefault(clan, []).append((d, nc, icis))
            assert sorted(by_clan.keys()) == sorted(ds_res["s02_by_clan"].keys())
            for clan, crows in by_clan.items():
                cnon = [x for x in crows if max(x[2]) / min(x[2]) >= 1.3]
                _, _, c_eq1, _, _, _ = compute_metrics(crows, t_all)
                c_nd2, _, c_eq2, c_po2, _, _ = compute_metrics(cnon, t_non)
                cres = ds_res["s02_by_clan"][clan]
                assert cres["n_codas"] == len(crows)
                assert cres["n_nonregular_codas"] == len(cnon)
                assert cres["h2_n_dates"] == c_nd2
                assert_close(f"S02.{clan}.h1.eq", c_eq1, cres["h1_equal_date_excess"])
                assert_close(f"S02.{clan}.h2.eq", c_eq2, cres["h2_equal_date_excess"])
                assert_close(f"S02.{clan}.h2.po", c_po2, cres["h2_pooled_excess"])

        h1_ok = check_planned(f"{ds}.h1", rows, t_all, eq1, parts1, ds_res["h1_all_5"], 0.020)
        h2_ok = check_planned(f"{ds}.h2", nonreg, t_non, eq2, parts2, ds_res["h2_noniso_4"], 0.010)
        if h1_ok:
            h1_pass_check.append(ds)
        if h2_ok:
            h2_pass_check.append(ds)

    assert h1_pass_check == res["summary"]["h1_pass_datasets"]
    assert h2_pass_check == res["summary"]["h2_pass_datasets"]
    assert res["summary"]["overall_verdict"] == "ISOCHRONY_ONLY"
    print(f"CHECK PASS: 5/5 datasets, all compared values within 1e-11 (verdict={res['summary']['overall_verdict']}, H1={h1_pass_check}, H2={h2_pass_check})")


if __name__ == "__main__":
    main()
