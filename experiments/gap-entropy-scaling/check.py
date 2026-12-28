#!/usr/bin/env python3
"""Second program for experiments/gap-entropy-scaling/results.json, standard library only.

Imports nothing from score.py. Re-reads the source CSVs, verifies their SHA-256,
recomputes the cohort metrics with the seeds of the plan, the roll-ups and the
verdict, and compares them within 1e-9. NOT_CHECKED names what it does not compare.
With --sources it reads only the named sources. The roll-ups then take the
recorded values of the cohorts that were not read.
"""

from __future__ import annotations

import argparse
import csv
import datetime
import hashlib
import io
import json
import math
import os
import pathlib
import random
import sys


REG_FIELDS = (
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
)
NOT_CHECKED = (
    "dataset_stats total_rows, excluded and duplicates",
    "the parameters block",
    "the plan commit",
)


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
            tot += slopes[rb.randrange(nd)]  # a refit on the same date gives the same slope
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


COHORTS = [
    "S02_REG", "S02_SH", "S02_FP", "S02_PALI", "S02_PO", "S02_RI", "S02_SI",
    "S782M_BAL", "S782M_HEL", "S01_EC1", "S01_EC2", "S03_GAL", "S19A_FOCAL",
]


def open_table(files, sid):
    if sid not in files:
        return io.StringIO("")
    return files[sid].open("r", encoding="utf-8-sig", newline="")


def load_cohorts(files):
    data = {c: [] for c in COHORTS}
    seen = {c: set() for c in COHORTS}

    # S02
    with open_table(files, "S02") as f:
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
    with open_table(files, "S782M") as f:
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
    with open_table(files, "S01") as f:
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
    with open_table(files, "S03") as f:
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
    with open_table(files, "S19A") as f:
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

    return data


def rollup(blocks):
    slopes = [b["equal_date_slope"] for b in blocks]
    weights = [1.0 / b["boot_se"] ** 2 for b in blocks]
    k = len(slopes)
    mean = sum(slopes) / k
    ivw = sum(w * s for w, s in zip(weights, slopes)) / sum(weights)
    q = sum(w * (s - ivw) ** 2 for w, s in zip(weights, slopes))
    classes = [b["classification"] for b in blocks]
    return {
        "n_cohorts": k,
        "n_positive_slope": sum(s > 0 for s in slopes),
        "n_negative_slope": sum(s < 0 for s in slopes),
        "n_sig_positive": classes.count("POSITIVE"),
        "n_sig_negative": classes.count("NEGATIVE"),
        "n_underpowered": classes.count("UNDERPOWERED"),
        "equal_cohort_mean": mean,
        "equal_cohort_sd": math.sqrt(sum((s - mean) ** 2 for s in slopes) / (k - 1)),
        "ivw_mean": ivw,
        "cochrane_Q": q,
        "I2_percent": max(0.0, (q - (k - 1)) / q) * 100.0,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Second program for gap-entropy-scaling.")
    ap.add_argument("--inputs-dir", type=pathlib.Path, default=locate_inputs())
    ap.add_argument(
        "--results",
        type=pathlib.Path,
        default=pathlib.Path(__file__).resolve().parent / "results.json",
    )
    ap.add_argument("--sources", nargs="+", choices=["S02", "S782M", "S01", "S03", "S19A"],
                    default=["S02", "S782M", "S01", "S03", "S19A"])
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
    files = {sid: files[sid] for sid in args.sources}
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

    # Recompute every cohort that was read and compare with results.json
    data = load_cohorts(files)
    done = [c for c in COHORTS if c.split("_")[0] in files]
    keys = ("primary_Delta_E", "primary_raw_E", "guard_Delta_E_no_last",
            "guard_Delta_E_no_last_on_ln_n_minus_1", "guard_raw_E_no_last")
    blocks = {c: {k: res["cohorts"][c][k] for k in keys} for c in COHORTS}

    def compare(cname, key, by_date, boot_seed, flip_seed):
        got = run_reg_check(by_date, boot_seed, flip_seed)
        exp = res["cohorts"][cname][key]
        for field in REG_FIELDS:
            check_close(f"{cname}.{key}.{field}", got[field], exp[field])
        assert got["classification"] == exp["classification"], f"{cname}.{key} class"
        blocks[cname][key] = got

    for sid in files:
        kept = sum(len(data[c]) for c in COHORTS if c.split("_")[0] == sid)
        assert kept == res["dataset_stats"][sid]["retained_unique"], f"{sid} retained rows"

    for cname in done:
        cidx = COHORTS.index(cname)
        rows = sorted(data[cname], key=lambda r: (r[0], r[1], r[3]))
        exp_c = res["cohorts"][cname]
        assert len(rows) == exp_c["n_unique_codas"], f"{cname} count mismatch"
        assert len({r[0] for r in rows}) == exp_c["n_total_dates"], f"{cname} dates"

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

        compare(cname, "primary_Delta_E", by_d_delta, 20261226 + 20000 + cidx, 20261226 + 40000 + cidx)
        compare(cname, "primary_raw_E", by_d_raw, 20261226 + 20000 + cidx, 20261226 + 40000 + cidx)
        for n in ns:
            vals = [shannon_evenness(r[2]) for r in rows if r[1] == n]
            rec = exp_c["by_n"][str(n)]
            assert rec["count"] == len(vals)
            check_close(f"{cname}.mean_E[{n}]", sum(vals) / len(vals), rec["mean_E"])
            check_close(f"{cname}.mean_Delta_E[{n}]", sum(vals) / len(vals) - e_iid[n], rec["mean_Delta_E"])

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

        by_d_nl, by_d_nm1, by_d_rawnl = {}, {}, {}
        for iso, n, icis, _ in rows5:
            enl = shannon_evenness(icis[:-1])
            by_d_nl.setdefault(iso, []).append((math.log(n - 2), enl - e_iid_nl[n]))
            by_d_nm1.setdefault(iso, []).append((math.log(n - 1), enl - e_iid_nl[n]))
            by_d_rawnl.setdefault(iso, []).append((math.log(n - 2), enl))
        seeds = (20261226 + 30000 + cidx, 20261226 + 50000 + cidx)
        compare(cname, "guard_Delta_E_no_last", by_d_nl, *seeds)
        compare(cname, "guard_Delta_E_no_last_on_ln_n_minus_1", by_d_nm1, *seeds)
        compare(cname, "guard_raw_E_no_last", by_d_rawnl, *seeds)
        for n in ns5:
            vals = [shannon_evenness(r[2][:-1]) for r in rows5 if r[1] == n]
            rec = exp_c["by_n_no_last"][str(n)]
            assert rec["count"] == len(vals)
            check_close(f"{cname}.mean_E_nl[{n}]", sum(vals) / len(vals), rec["mean_E_no_last"])
            check_close(f"{cname}.mean_Delta_nl[{n}]", sum(vals) / len(vals) - e_iid_nl[n],
                        rec["mean_Delta_E_no_last"])

    # Roll-ups and verdict
    for name, group in (("cross_cohort_12", COHORTS[:12]), ("cross_cohort_13_incl_S19A", COHORTS)):
        for key, exp in res[name].items():
            if key == "cohort_names":
                assert exp == group
                continue
            got = rollup([blocks[c][key] for c in group])
            assert set(got) == set(exp)
            for field, value in got.items():
                check_close(f"{name}.{key}.{field}", value, exp[field])
    p12 = rollup([blocks[c]["primary_Delta_E"] for c in COHORTS[:12]])
    g12 = rollup([blocks[c]["guard_Delta_E_no_last"] for c in COHORTS[:12]])
    prim_pos = p12["n_positive_slope"] >= 9 and p12["n_sig_positive"] >= 6
    prim_neg = p12["n_negative_slope"] >= 9 and p12["n_sig_negative"] >= 6
    guard_pos = g12["n_positive_slope"] >= 9 and g12["n_sig_positive"] >= 6 and g12["equal_cohort_mean"] > 0
    guard_neg = g12["n_negative_slope"] >= 9 and g12["n_sig_negative"] >= 6 and g12["equal_cohort_mean"] < 0
    if prim_pos and guard_pos:
        verdict = "CONSISTENT_POSITIVE"
    elif prim_neg and guard_neg:
        verdict = "CONSISTENT_NEGATIVE"
    elif (prim_pos and not guard_pos) or (prim_neg and not guard_neg):
        verdict = "TERMINAL_ARTIFACT"
    else:
        verdict = "HETEROGENEOUS_OR_NULL"
    assert verdict == res["verdict"], f"Verdict mismatch: {verdict} vs {res['verdict']}"

    left = [c for c in COHORTS if c not in done]
    print(f"{'PARTIAL ' if left else ''}CHECK PASS within 1e-9: {len(files)} of 5 files, {len(done)} of 13 cohorts, "
          f"6 roll-ups, verdict {verdict}.")
    if left:
        print("Roll-ups and verdict use the recorded values of: " + ", ".join(left) + ".")
    print("Not checked: " + "; ".join(NOT_CHECKED) + ".")
    return 0


if __name__ == "__main__":
    sys.exit(main())
