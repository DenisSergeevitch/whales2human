#!/usr/bin/env python3
"""Independent stdlib-only verifier for experiments/gap-entropy-scaling/results.json.

Zero imports from score.py. Re-reads all five source CSVs directly from disk,
verifies SHA-256 checksums, and recomputes every cohort metric, Monte Carlo null,
bootstrap CI, sign-flip p-value, heterogeneity rollup, and verdict.
"""

from __future__ import annotations

import argparse
import csv
import datetime
import hashlib
import json
import math
import os
import pathlib
import random
import sys


def file_sha256(p: pathlib.Path) -> str:
    digest = hashlib.sha256()
    with p.open("rb") as fh:
        while True:
            buf = fh.read(65536)
            if not buf:
                break
            digest.update(buf)
    return digest.hexdigest()


def shannon_evenness(gaps):
    k = len(gaps)
    s = sum(gaps)
    ent = 0.0
    for g in gaps:
        frac = g / s
        ent -= frac * math.log(frac)
    return ent / math.log(k)


def fit_slope(xs, ys):
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    num = 0.0
    den = 0.0
    for i in range(n):
        dx = xs[i] - mx
        num += dx * (ys[i] - my)
        den += dx * dx
    return num / den


def interp_pct(vals, q):
    idx = q * (len(vals) - 1)
    lo = int(idx)
    hi = lo if lo == idx else lo + 1
    if lo == hi:
        return vals[lo]
    w = idx - lo
    return vals[lo] * (1.0 - w) + vals[hi] * w


def check_close(label, got, exp, tol=1e-9):
    if exp is None and got is None:
        return
    if exp is None or got is None or abs(got - exp) > tol:
        raise AssertionError(f"MISMATCH {label}: check={got!r} vs results={exp!r}")


def parse_dmy(text, hebrew_ok=False):
    t = text.strip()
    if "/" in t:
        parts = t.split("/")
    elif "-" in t:
        parts = t.split("-")
    else:
        return None
    if len(parts) != 3:
        return None
    try:
        day = int(parts[0].strip())
        year = int(parts[2].strip())
    except ValueError:
        return None
    mstr = parts[1].strip()
    if hebrew_ok and mstr == "מרץ":
        mon = 3
    elif hebrew_ok and mstr == "מאי":
        mon = 5
    else:
        try:
            mon = int(mstr)
        except ValueError:
            return None
    try:
        return datetime.date(year, mon, day).isoformat()
    except ValueError:
        return None


def read_icis(row, m, max_k):
    out = []
    for j in range(1, m + 1):
        raw = row.get(f"ICI{j}", "").strip()
        if not raw:
            return None
        try:
            v = float(raw)
        except ValueError:
            return None
        if not math.isfinite(v) or v < 0.015:
            return None
        out.append(v)
    for j in range(m + 1, max_k + 1):
        raw = row.get(f"ICI{j}", "").strip()
        if raw:
            try:
                v = float(raw)
            except ValueError:
                return None
            if not math.isfinite(v) or abs(v) > 0.0:
                return None
    return tuple(out)


def locate_inputs():
    env = os.environ.get("WHALES2HUMAN_INPUTS")
    if env:
        return pathlib.Path(env)
    here = pathlib.Path(__file__).resolve()
    for anc in here.parents:
        cand = anc / "whales2human-inputs"
        if cand.is_dir():
            return cand
    return pathlib.Path("..") / "whales2human-inputs"


def run_reg_check(by_date, boot_seed, flip_seed):
    dates = []
    slopes = []
    for d in sorted(by_date):
        pts = by_date[d]
        if len(pts) < 5:
            continue
        if len({x for x, _ in pts}) < 2:
            continue
        dates.append(d)
        slopes.append(fit_slope([x for x, _ in pts], [y for _, y in pts]))

    nd = len(dates)
    eq_mean = sum(slopes) / nd
    med = interp_pct(sorted(slopes), 0.5)
    fpos = sum(1 for s in slopes if s > 0.0) / nd

    num_p = 0.0
    den_p = 0.0
    ncodas = 0
    for d in dates:
        pts = by_date[d]
        ncodas += len(pts)
        mx = sum(x for x, _ in pts) / len(pts)
        my = sum(y for _, y in pts) / len(pts)
        for x, y in pts:
            dx = x - mx
            num_p += dx * (y - my)
            den_p += dx * dx
    pooled = num_p / den_p

    rb = random.Random(boot_seed)
    draws = []
    for _ in range(1000):
        tot = 0.0
        for _ in range(nd):
            d = dates[rb.randrange(nd)]
            pts = by_date[d]
            tot += fit_slope([x for x, _ in pts], [y for _, y in pts])
        draws.append(tot / nd)
    draws.sort()
    lo = interp_pct(draws, 0.025)
    hi = interp_pct(draws, 0.975)
    bm = sum(draws) / 1000
    se = math.sqrt(sum((v - bm) ** 2 for v in draws) / 999)

    rf = random.Random(flip_seed)
    abs_obs = abs(eq_mean)
    ge = 0
    for _ in range(10000):
        tot = 0.0
        for s in slopes:
            tot += s if rf.getrandbits(1) else -s
        if abs(tot / nd) >= abs_obs - 1e-15:
            ge += 1
    p_val = (1 + ge) / 10001

    if nd < 5:
        cls = "UNDERPOWERED"
    elif eq_mean > 0.0 and lo > 0.0 and p_val < 0.05:
        cls = "POSITIVE"
    elif eq_mean < 0.0 and hi < 0.0 and p_val < 0.05:
        cls = "NEGATIVE"
    else:
        cls = "NULL"

    return {
        "n_qualifying_dates": nd,
        "n_qualifying_codas": ncodas,
        "equal_date_slope": eq_mean,
        "median_date_slope": med,
        "frac_positive_dates": fpos,
        "pooled_within_date_slope": pooled,
        "boot_ci_low": lo,
        "boot_ci_high": hi,
        "boot_se": se,
        "p_sign_flip": p_val,
        "classification": cls,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Independent verifier for gap-entropy-scaling.")
    ap.add_argument("--inputs-dir", type=pathlib.Path, default=locate_inputs())
    ap.add_argument(
        "--results",
        type=pathlib.Path,
        default=pathlib.Path(__file__).resolve().parent / "results.json",
    )
    args = ap.parse_args()

    res = json.loads(args.results.read_text(encoding="utf-8"))

    # 1. Verify SHA-256 hashes
    files = {
        "S02": args.inputs_dir / "S02" / "pacific_coda_data.csv",
        "S782M": args.inputs_dir / "S782M" / "data_MedSpermWhales_AnalysedCodas.csv",
        "S01": args.inputs_dir / "S01" / "DominicaCodas.csv",
        "S03": args.inputs_dir / "S03" / "codasp.galapagos.20260423.csv",
        "S19A": args.inputs_dir / "S19A" / "dswp-2014-2016-retagged-maor-2025.csv",
    }
    expected_hashes = {
        "S02": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
        "S782M": "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
        "S01": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
        "S03": "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d",
        "S19A": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    }
    for sid, path in files.items():
        h = file_sha256(path)
        assert h == expected_hashes[sid], f"Hash mismatch for {sid}"
        assert res["inputs_sha256"][sid] == h, f"results.json hash mismatch for {sid}"

    cohorts = [
        "S02_REG", "S02_SH", "S02_FP", "S02_PALI", "S02_PO", "S02_RI", "S02_SI",
        "S782M_BAL", "S782M_HEL", "S01_EC1", "S01_EC2", "S03_GAL", "S19A_FOCAL",
    ]
    data = {c: [] for c in cohorts}
    seen = {c: set() for c in cohorts}

    # S02
    with files["S02"].open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            ds = row.get("date", "").strip()
            if len(ds) != 10:
                continue
            try:
                iso = datetime.date.fromisoformat(ds).isoformat()
            except ValueError:
                continue
            clan = row.get("clan_name", "").strip()
            if clan not in {"REG", "SH", "FP", "PALI", "PO", "RI", "SI"}:
                continue
            try:
                n = int(row.get("nclicks", "").strip())
            except ValueError:
                continue
            if not (4 <= n <= 12):
                continue
            icis = read_icis(row, n - 1, 30)
            if icis is None:
                continue
            cname = f"S02_{clan}"
            rnd = tuple(round(x, 6) for x in icis)
            k = (iso, n, rnd)
            if k not in seen[cname]:
                seen[cname].add(k)
                data[cname].append((iso, n, icis, rnd))

    # S782M
    with files["S782M"].open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            if row.get("codacontam", "").strip().lower() != "clean":
                continue
            try:
                iso = datetime.date(
                    int(row["year"].strip()),
                    int(row["month"].strip()),
                    int(row["day"].strip()),
                ).isoformat()
            except (ValueError, KeyError):
                continue
            loc = row.get("loc", "").strip()
            if loc not in {"BAL", "HEL"}:
                continue
            try:
                n = int(row.get("nclicks", "").strip())
            except ValueError:
                continue
            if not (4 <= n <= 10):
                continue
            icis = read_icis(row, n - 1, 9)
            if icis is None:
                continue
            cname = f"S782M_{loc}"
            rnd = tuple(round(x, 6) for x in icis)
            k = (iso, n, rnd)
            if k not in seen[cname]:
                seen[cname].add(k)
                data[cname].append((iso, n, icis, rnd))

    # S01
    with files["S01"].open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            iso = parse_dmy(row.get("Date", ""), hebrew_ok=False)
            if iso is None:
                continue
            clan = row.get("Clan", "").strip()
            if clan not in {"EC1", "EC2"}:
                continue
            ct = row.get("CodaType", "").strip().lower()
            if ct in {"", "na", "#n/a", "unk"} or ct.endswith("-noise"):
                continue
            try:
                n = int(row.get("nClicks", "").strip())
            except ValueError:
                continue
            if not (4 <= n <= 10):
                continue
            icis = read_icis(row, n - 1, 9)
            if icis is None:
                continue
            cname = f"S01_{clan}"
            rnd = tuple(round(x, 6) for x in icis)
            k = (iso, n, rnd)
            if k not in seen[cname]:
                seen[cname].add(k)
                data[cname].append((iso, n, icis, rnd))

    # S03
    with files["S03"].open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            ds = row.get("date", "").strip()
            if len(ds) != 8 or not ds.isdigit():
                continue
            try:
                iso = datetime.date(int(ds[:4]), int(ds[4:6]), int(ds[6:8])).isoformat()
            except ValueError:
                continue
            vals = [row.get(f"ICI{j}", "").strip() for j in range(1, 26)]
            m = 0
            empty_seen = False
            bad = False
            for v in vals:
                if v == "":
                    empty_seen = True
                else:
                    if empty_seen:
                        bad = True
                        break
                    m += 1
            if bad:
                continue
            n = m + 1
            if not (4 <= n <= 12):
                continue
            icis_l = []
            for j in range(m):
                try:
                    fv = float(vals[j])
                except ValueError:
                    bad = True
                    break
                if not math.isfinite(fv) or fv < 0.015:
                    bad = True
                    break
                icis_l.append(fv)
            if bad:
                continue
            icis = tuple(icis_l)
            rnd = tuple(round(x, 6) for x in icis)
            k = (iso, n, rnd)
            if k not in seen["S03_GAL"]:
                seen["S03_GAL"].add(k)
                data["S03_GAL"].append((iso, n, icis, rnd))

    # S19A
    with files["S19A"].open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            try:
                foc = float(row.get("Focal", "").strip())
            except ValueError:
                continue
            if foc != 1.0:
                continue
            iso = parse_dmy(row.get("Date", ""), hebrew_ok=True)
            if iso is None:
                continue
            try:
                n = int(row.get("nClicks", "").strip())
            except ValueError:
                continue
            if not (4 <= n <= 12):
                continue
            icis = read_icis(row, n - 1, 40)
            if icis is None:
                continue
            rnd = tuple(round(x, 6) for x in icis)
            k = (iso, n, rnd)
            if k not in seen["S19A_FOCAL"]:
                seen["S19A_FOCAL"].add(k)
                data["S19A_FOCAL"].append((iso, n, icis, rnd))

    # Recompute every cohort and verify against results.json
    p12_slopes = []
    p12_pos = 0
    p12_neg = 0
    p12_sig_pos = 0
    p12_sig_neg = 0
    g12_slopes = []
    g12_pos = 0
    g12_neg = 0
    g12_sig_pos = 0
    g12_sig_neg = 0

    for cidx, cname in enumerate(cohorts):
        rows = sorted(data[cname], key=lambda r: (r[0], r[1], r[3]))
        exp_c = res["cohorts"][cname]
        assert len(rows) == exp_c["n_unique_codas"], f"{cname} count mismatch"

        pool = []
        ns = sorted({r[1] for r in rows})
        for _, _, icis, _ in rows:
            pool.extend(icis)
        assert len(pool) == exp_c["full_pool_size"]

        e_iid = {}
        for n in ns:
            rng = random.Random(20261226 + cidx * 100 + n)
            m = n - 1
            tot = 0.0
            for _ in range(2000):
                tot += shannon_evenness([rng.choice(pool) for _ in range(m)])
            e_iid[n] = tot / 2000
            check_close(f"{cname}.E_iid[{n}]", e_iid[n], exp_c["by_n"][str(n)]["E_iid"])

        by_d_delta = {}
        by_d_raw = {}
        for iso, n, icis, _ in rows:
            e = shannon_evenness(icis)
            x = math.log(n - 1)
            by_d_delta.setdefault(iso, []).append((x, e - e_iid[n]))
            by_d_raw.setdefault(iso, []).append((x, e))

        got_p = run_reg_check(by_d_delta, 20261226 + 20000 + cidx, 20261226 + 40000 + cidx)
        for field in (
            "n_qualifying_dates",
            "n_qualifying_codas",
            "equal_date_slope",
            "median_date_slope",
            "frac_positive_dates",
            "pooled_within_date_slope",
            "boot_ci_low",
            "boot_ci_high",
            "boot_se",
            "p_sign_flip",
        ):
            check_close(f"{cname}.primary.{field}", got_p[field], exp_c["primary_Delta_E"][field])
        assert got_p["classification"] == exp_c["primary_Delta_E"]["classification"]

        got_raw = run_reg_check(by_d_raw, 20261226 + 20000 + cidx, 20261226 + 40000 + cidx)
        check_close(f"{cname}.raw.slope", got_raw["equal_date_slope"], exp_c["primary_raw_E"]["equal_date_slope"])

        # Guard: terminal gap excluded (n >= 5)
        rows5 = [r for r in rows if r[1] >= 5]
        assert len(rows5) == exp_c["n_unique_codas_ge5"]
        ipool = []
        ns5 = sorted({r[1] for r in rows5})
        for _, _, icis, _ in rows5:
            ipool.extend(icis[:-1])
        assert len(ipool) == exp_c["interior_pool_size"]

        e_iid_nl = {}
        for n in ns5:
            rng = random.Random(20261226 + 10000 + cidx * 100 + n)
            mp = n - 2
            tot = 0.0
            for _ in range(2000):
                tot += shannon_evenness([rng.choice(ipool) for _ in range(mp)])
            e_iid_nl[n] = tot / 2000
            check_close(f"{cname}.E_iid_nl[{n}]", e_iid_nl[n], exp_c["by_n_no_last"][str(n)]["E_iid_no_last"])

        by_d_nl = {}
        for iso, n, icis, _ in rows5:
            enl = shannon_evenness(icis[:-1])
            by_d_nl.setdefault(iso, []).append((math.log(n - 2), enl - e_iid_nl[n]))

        got_g = run_reg_check(by_d_nl, 20261226 + 30000 + cidx, 20261226 + 50000 + cidx)
        for field in (
            "n_qualifying_dates",
            "n_qualifying_codas",
            "equal_date_slope",
            "median_date_slope",
            "frac_positive_dates",
            "pooled_within_date_slope",
            "boot_ci_low",
            "boot_ci_high",
            "boot_se",
            "p_sign_flip",
        ):
            check_close(f"{cname}.guard.{field}", got_g[field], exp_c["guard_Delta_E_no_last"][field])
        assert got_g["classification"] == exp_c["guard_Delta_E_no_last"]["classification"]

        if cidx < 12:
            p12_slopes.append(got_p["equal_date_slope"])
            p12_pos += 1 if got_p["equal_date_slope"] > 0 else 0
            p12_neg += 1 if got_p["equal_date_slope"] < 0 else 0
            p12_sig_pos += 1 if got_p["classification"] == "POSITIVE" else 0
            p12_sig_neg += 1 if got_p["classification"] == "NEGATIVE" else 0

            g12_slopes.append(got_g["equal_date_slope"])
            g12_pos += 1 if got_g["equal_date_slope"] > 0 else 0
            g12_neg += 1 if got_g["equal_date_slope"] < 0 else 0
            g12_sig_pos += 1 if got_g["classification"] == "POSITIVE" else 0
            g12_sig_neg += 1 if got_g["classification"] == "NEGATIVE" else 0

    # Verify cross-cohort rollups and verdict
    exp_p12 = res["cross_cohort_12"]["primary_Delta_E"]
    exp_g12 = res["cross_cohort_12"]["guard_Delta_E_no_last"]
    assert exp_p12["n_positive_slope"] == p12_pos
    assert exp_p12["n_negative_slope"] == p12_neg
    assert exp_p12["n_sig_positive"] == p12_sig_pos
    assert exp_p12["n_sig_negative"] == p12_sig_neg
    check_close("p12.equal_cohort_mean", sum(p12_slopes) / 12, exp_p12["equal_cohort_mean"])

    assert exp_g12["n_positive_slope"] == g12_pos
    assert exp_g12["n_negative_slope"] == g12_neg
    assert exp_g12["n_sig_positive"] == g12_sig_pos
    assert exp_g12["n_sig_negative"] == g12_sig_neg
    check_close("g12.equal_cohort_mean", sum(g12_slopes) / 12, exp_g12["equal_cohort_mean"])

    prim_pos = p12_pos >= 9 and p12_sig_pos >= 6
    prim_neg = p12_neg >= 9 and p12_sig_neg >= 6
    guard_pos = g12_pos >= 9 and g12_sig_pos >= 6 and (sum(g12_slopes) / 12) > 0
    guard_neg = g12_neg >= 9 and g12_sig_neg >= 6 and (sum(g12_slopes) / 12) < 0
    if prim_pos and guard_pos:
        verdict = "CONSISTENT_POSITIVE"
    elif prim_neg and guard_neg:
        verdict = "CONSISTENT_NEGATIVE"
    elif (prim_pos and not guard_pos) or (prim_neg and not guard_neg):
        verdict = "TERMINAL_ARTIFACT"
    else:
        verdict = "HETEROGENEOUS_OR_NULL"
    assert verdict == res["verdict"], f"Verdict mismatch: {verdict} vs {res['verdict']}"

    print(
        f"CHECK PASS: 5 SHA-256 hashes, 13 cohorts, MC nulls, bootstrap CIs, "
        f"sign-flip p-values, heterogeneity rollups, and verdict ({verdict}) matched exactly."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
