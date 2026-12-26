#!/usr/bin/env python3
"""Independent verification script for W2-2 rhythm-ratio quantization.

ZERO imports from score.py. Independently re-reads all 5 CSVs, verifies SHA-256
checksums, recomputes all cleaning counts, equal-date and pooled excesses,
per-target excesses, leave-largest-date-out sensitivity, S02 clan breakdowns,
independent bootstrap CIs (different seed), and independent cross-coda null
(different seed), and checks exact numerical agreement with results.json.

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
from pathlib import Path

EPS = 1e-11
CHECK_SEED = 987654321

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


def read_s19a(p: Path) -> list[tuple[str, int, tuple[float, ...]]]:
    groups: dict[str, dict[str, list[tuple[str, int, tuple[float, ...]]]]] = {}
    with p.open("r", encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh):
            fval = to_num(r.get("Focal"))
            if fval is None or abs(fval - 1.0) >= 1e-9:
                continue
            raw_d = (r.get("Date") or "").strip()
            for k, v in HEB.items():
                raw_d = raw_d.replace(k, v)
            if dmy_iso(raw_d) is None:
                continue
            nc = to_int(r.get("nClicks"))
            if nc is None or not (3 <= nc <= 41):
                continue
            vals = [to_num(r.get(f"ICI{k}")) for k in range(1, nc)]
            if any(v is None or v < 0.015 for v in vals):
                continue
            tag = (r.get("Tag") or "").strip()
            td = tag[:-1] if len(tag) >= 2 and tag[-1].isalpha() else tag
            groups.setdefault(td, {}).setdefault(tag, []).append((td, nc, tuple(vals)))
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
        tot_on += on_c
        tot_fl += fl_c
    per_target = {
        name: (sum(pt_d_ex[name]) / len(dates), (pt_on[name] - pt_fl[name]) / tot_r)
        for name, _ in targets
    }
    return len(dates), tot_r, sum(d_ex) / len(dates), (tot_on - tot_fl) / tot_r, d_ex, per_target


def indep_null_p(rows: list[tuple[str, int, tuple[float, ...]]], targets: list[tuple[str, float]], obs: float) -> float:
    rng = random.Random(CHECK_SEED)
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
    ge = 0
    for _ in range(99):
        acc = [0.0] * len(dates)
        for di, m, cols in prepared:
            pcols = [rng.sample(c, m) if m >= 2 else c for c in cols]
            val = 0.0
            for c1, c2 in zip(pcols, pcols[1:]):
                for a, b in zip(c1, c2):
                    r = a / (a + b)
                    for _, t in targets:
                        if t - delta <= r <= t + delta:
                            val += 1.0
                        if t - 1.0 / 24.0 - delta <= r <= t - 1.0 / 24.0 + delta:
                            val -= 0.5
                        if t + 1.0 / 24.0 - delta <= r <= t + 1.0 / 24.0 + delta:
                            val -= 0.5
            acc[di] += val
        eq = sum(acc[i] / r_cnt[i] for i in range(len(dates))) / len(dates)
        if eq >= obs:
            ge += 1
    return (1 + ge) / 100.0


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


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--inputs-dir", type=Path, required=True)
    ap.add_argument("--results", type=Path, default=Path(__file__).resolve().parent / "results.json")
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
        nd1, nr1, eq1, po1, d_ex1, pt1 = compute_metrics(rows, t_all)
        assert ds_res["h1_all_5"]["n_dates"] == nd1
        assert ds_res["h1_all_5"]["n_ratios"] == nr1
        assert_close(f"{ds}.h1.eq", eq1, ds_res["h1_all_5"]["equal_date_excess"])
        assert_close(f"{ds}.h1.po", po1, ds_res["h1_all_5"]["pooled_excess"])
        for name, (pt_eq, pt_po) in pt1.items():
            assert_close(f"{ds}.h1.pt.{name}.eq", pt_eq, ds_res["h1_all_5"]["per_target"][name]["equal_date_excess"])
            assert_close(f"{ds}.h1.pt.{name}.po", pt_po, ds_res["h1_all_5"]["per_target"][name]["pooled_excess"])
        check_lodo(f"{ds}.h1", rows, t_all, ds_res["h1_all_5"]["leave_largest_date_out"])

        # H2 deterministic check
        nd2, nr2, eq2, po2, d_ex2, pt2 = compute_metrics(nonreg, t_non)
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

        # Independent bootstrap sign check + independent null p-value check
        p1 = indep_null_p(rows, t_all, eq1)
        p2 = indep_null_p(nonreg, t_non, eq2)
        rng = random.Random(CHECK_SEED)
        b1 = sorted(sum(rng.choice(d_ex1) for _ in range(nd1)) / nd1 for _ in range(500))
        b2 = sorted(sum(rng.choice(d_ex2) for _ in range(nd2)) / nd2 for _ in range(500))
        h1_ok = eq1 > 0.020 and b1[12] > 0.0 and p1 <= 0.05
        h2_ok = eq2 > 0.010 and b2[12] > 0.0 and p2 <= 0.05
        assert h1_ok == ds_res["h1_all_5"]["pass"], f"{ds} H1 pass mismatch ({h1_ok} vs {ds_res['h1_all_5']['pass']})"
        assert h2_ok == ds_res["h2_noniso_4"]["pass"], f"{ds} H2 pass mismatch ({h2_ok} vs {ds_res['h2_noniso_4']['pass']})"
        if h1_ok:
            h1_pass_check.append(ds)
        if h2_ok:
            h2_pass_check.append(ds)

    assert h1_pass_check == res["summary"]["h1_pass_datasets"]
    assert h2_pass_check == res["summary"]["h2_pass_datasets"]
    assert res["summary"]["overall_verdict"] == "ISOCHRONY_ONLY"
    print(f"CHECK PASS: 5/5 datasets verified exactly (verdict={res['summary']['overall_verdict']}, H1={h1_pass_check}, H2={h2_pass_check})")


if __name__ == "__main__":
    main()
