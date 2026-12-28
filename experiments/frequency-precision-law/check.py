#!/usr/bin/env python3
"""Independent stdlib-only verifier for T-3550 (frequency-precision-law).

ZERO imports from score.py. Independently parses S02, S782M, and S01, verifies
pinned SHA-256 checksums, recomputes all rarefied timing spreads, partial
correlations (via Gram-Schmidt orthogonalization rather than normal equations),
unadjusted correlations, permutation p-values, sign tests, date-balanced
sensitivity checks, and compares them with results.json. The verdicts are derived
from the recomputed values with the rule in plan.md.

--without-s01 is for a reader who has no S01 file. The per-type values of S01 are
then read from results.json, and the date-balanced p_meta is not checked.
It does not check added.json.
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
import statistics

PINNED_SHA = {
    "S02": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
    "S782M": "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
    "S01": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
}

COHORTS = [
    ("S01:EC1", "Caribbean"),
    ("S01:EC2", "Caribbean"),
    ("S02:FP", "Pacific"),
    ("S02:PALI", "Pacific"),
    ("S02:PO", "Pacific"),
    ("S02:REG", "Pacific"),
    ("S02:RI", "Pacific"),
    ("S02:SH", "Pacific"),
    ("S02:SI", "Pacific"),
    ("S782M:BAL", "Mediterranean"),
    ("S782M:HEL", "Mediterranean"),
]


def file_sha256(p: pathlib.Path) -> str:
    digest = hashlib.sha256()
    with p.open("rb") as fh:
        while True:
            buf = fh.read(1 << 16)
            if not buf:
                break
            digest.update(buf)
    return digest.hexdigest()


def valid_label(lbl: str) -> bool:
    t = lbl.strip().upper()
    return t not in ("", "NA", "#N/A", "UNK", "NOISE") and not t.endswith("-NOISE")


def extract_gaps(row: dict[str, str], nc: int) -> tuple[float, ...] | None:
    out = []
    for idx in range(1, nc):
        raw = row.get(f"ICI{idx}", "").strip()
        if not raw:
            return None
        try:
            v = float(raw)
        except ValueError:
            return None
        if not math.isfinite(v) or v < 0.015:
            return None
        out.append(v)
    return tuple(out)


def dedup_stream(rows: list[tuple[str, str, str, int, tuple[float, ...]]]) -> list[tuple[str, str, str, int, tuple[float, ...]]]:
    seen: dict[tuple[str, str, int], list[tuple[float, ...]]] = {}
    out = []
    for item in rows:
        cohort, dt, ctype, nc, gaps = item
        bucket = seen.setdefault((dt, cohort, nc), [])
        dup = False
        for prev in bucket:
            if max(abs(x - y) for x, y in zip(gaps, prev)) <= 0.002:
                dup = True
                break
        if not dup:
            bucket.append(gaps)
            out.append(item)
    return out


def read_all(s02_p: pathlib.Path, s782m_p: pathlib.Path, s01_p: pathlib.Path | None) -> dict[str, list[tuple[str, str, int, float, tuple[float, ...]]]]:
    by_cohort: dict[str, list[tuple[str, str, int, float, tuple[float, ...]]]] = {c: [] for c, _ in COHORTS}

    # S02
    s02_raw = []
    with s02_p.open("r", encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh):
            ds = r.get("date", "").strip()
            if len(ds) != 10 or ds[4] != "-" or ds[7] != "-":
                continue
            try:
                dt = datetime.date(int(ds[:4]), int(ds[5:7]), int(ds[8:10])).isoformat()
            except ValueError:
                continue
            clan = r.get("clan_name", "").strip()
            if clan not in {"FP", "PALI", "PO", "REG", "RI", "SH", "SI"}:
                continue
            ct = r.get("coda_type", "").strip()
            if not valid_label(ct):
                continue
            try:
                nc = int(r.get("nclicks", "").strip())
            except ValueError:
                continue
            if nc < 3:
                continue
            g = extract_gaps(r, nc)
            if g is None:
                continue
            s02_raw.append((f"S02:{clan}", dt, ct, nc, g))
    for cohort, dt, ct, nc, g in dedup_stream(s02_raw):
        d = sum(g)
        by_cohort[cohort].append((dt, ct, nc, math.log(d), tuple(x / d for x in g)))

    # S782M
    s782m_raw = []
    with s782m_p.open("r", encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh):
            try:
                dt = datetime.date(int(r["year"]), int(r["month"]), int(r["day"])).isoformat()
            except (KeyError, ValueError):
                continue
            loc = r.get("loc", "").strip()
            if loc not in {"BAL", "HEL"}:
                continue
            if r.get("codacontam", "").strip().lower() != "clean":
                continue
            ct = r.get("codatype", "").strip()
            if not valid_label(ct):
                continue
            try:
                nc = int(r.get("nclicks", "").strip())
            except ValueError:
                continue
            if nc < 3:
                continue
            g = extract_gaps(r, nc)
            if g is None:
                continue
            s782m_raw.append((f"S782M:{loc}", dt, ct, nc, g))
    for cohort, dt, ct, nc, g in dedup_stream(s782m_raw):
        d = sum(g)
        by_cohort[cohort].append((dt, ct, nc, math.log(d), tuple(x / d for x in g)))

    # S01
    if s01_p is None:
        return by_cohort
    s01_raw = []
    with s01_p.open("r", encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh):
            ds = r.get("Date", "").strip()
            sep = "/" if "/" in ds else ("-" if "-" in ds else "")
            if not sep:
                continue
            parts = ds.split(sep)
            if len(parts) != 3:
                continue
            try:
                dt = datetime.date(int(parts[2]), int(parts[1]), int(parts[0])).isoformat()
            except ValueError:
                continue
            clan = r.get("Clan", "").strip()
            if clan not in {"EC1", "EC2"}:
                continue
            ct = r.get("CodaType", "").strip()
            if not valid_label(ct):
                continue
            try:
                nc = int(r.get("nClicks", "").strip())
            except ValueError:
                continue
            if nc < 3:
                continue
            g = extract_gaps(r, nc)
            if g is None:
                continue
            s01_raw.append((f"S01:{clan}", dt, ct, nc, g))
    for cohort, dt, ct, nc, g in dedup_stream(s01_raw):
        d = sum(g)
        by_cohort[cohort].append((dt, ct, nc, math.log(d), tuple(x / d for x in g)))

    return by_cohort


def calc_mad(xs: list[float]) -> float:
    m = statistics.median(xs)
    return 1.4826 * statistics.median([abs(v - m) for v in xs])


def calc_l2(vs: list[tuple[float, ...]]) -> float:
    k = len(vs)
    acc = 0.0
    for i in range(k - 1):
        vi = vs[i]
        for j in range(i + 1, k):
            vj = vs[j]
            acc += math.hypot(*(a - b for a, b in zip(vi, vj)))
    return acc / (k * (k - 1) / 2)


def orthonormal_basis(cols: list[list[float]]) -> list[list[float]]:
    """Modified Gram-Schmidt orthogonalization."""
    basis: list[list[float]] = []
    for col in cols:
        v = col[:]
        for q in basis:
            dot = sum(a * b for a, b in zip(v, q))
            v = [a - dot * b for a, b in zip(v, q)]
        norm = math.sqrt(sum(a * a for a in v))
        if norm > 1e-12:
            basis.append([a / norm for a in v])
    return basis


def project_residual(vec: list[float], basis: list[list[float]]) -> list[float]:
    r = vec[:]
    for q in basis:
        dot = sum(a * b for a, b in zip(r, q))
        r = [a - dot * b for a, b in zip(r, q)]
    return r


def corr(a: list[float], b: list[float]) -> float:
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    if na <= 1e-15 or nb <= 1e-15:
        return 0.0
    return max(-1.0, min(1.0, sum(x * y for x, y in zip(a, b)) / (na * nb)))


def assert_close(label: str, got: float, exp: float, tol: float = 1e-9) -> None:
    if abs(got - exp) > tol:
        raise AssertionError(f"{label}: got {got!r}, expected {exp!r} (diff={abs(got - exp):.3e})")


def ranks(xs: list[float]) -> list[float]:
    return [sum(w < v for w in xs) + (sum(w == v for w in xs) + 1) / 2 for v in xs]


def check_synthesis(label: str, got: list[tuple[str, float, float]], pmat: list[list[float]] | None, syn: dict) -> dict:
    """Pool (ocean, r, p) of every cohort and compare each pooled number with results.json."""
    rs = [r for _, r, _ in got]
    n = len(rs)
    mean_r = sum(rs) / n
    n_pos = sum(1 for r in rs if r > 0)
    n_neg = sum(1 for r in rs if r < 0)
    k = min(n_pos, n_neg)
    out = {
        "mean_r_partial": mean_r,
        "median_r_partial": statistics.median(rs),
        "n_cohorts": n,
        "n_positive": n_pos,
        "n_negative": n_neg,
        "n_sig_pos_p05": sum(1 for _, r, p in got if r > 0 and p < 0.05),
        "n_sig_neg_p05": sum(1 for _, r, p in got if r < 0 and p < 0.05),
        "p_sign_two_sided": min(1.0, 2.0 * sum(math.comb(n_pos + n_neg, i) for i in range(k + 1)) * 0.5 ** (n_pos + n_neg)),
    }
    if pmat is not None:
        ge = sum(1 for b in range(999) if abs(sum(row[b] for row in pmat) / n) >= abs(mean_r) - 1e-15)
        out["p_meta_perm_two_sided"] = (1 + ge) / 1000.0
    for name, val in out.items():
        assert_close(f"{label} {name}", val, syn[name])
    oceans: dict[str, list[float]] = {}
    for oc, r, _ in got:
        oceans.setdefault(oc, []).append(r)
    out["ocean_means"] = {oc: sum(v) / len(v) for oc, v in oceans.items()}
    assert set(out["ocean_means"]) == set(syn["ocean_means"]), f"{label} oceans"
    for oc, v in out["ocean_means"].items():
        assert_close(f"{label} {oc} mean", v, syn["ocean_means"][oc])
    return out


def plan_verdict(first: dict, second: dict) -> str:
    """Decision rule of plan.md, with p_sign < 0.05 as the sign condition."""
    for sign, name in ((-1, "MOTOR_PRACTICE"), (1, "PHONETIC_REDUCTION")):
        if (
            sign * first["mean_r_partial"] > 0.15
            and first["p_meta_perm_two_sided"] < 0.05
            and first["p_sign_two_sided"] < 0.05
            and sign * (first["n_positive"] - first["n_negative"]) > 0
            and len(first["ocean_means"]) == 3
            and all(sign * v > 0 for v in first["ocean_means"].values())
            and sign * second["mean_r_partial"] > 0
            and second["p_meta_perm_two_sided"] < 0.05
        ):
            return name
    return "NULL_OR_MIXED"


def main() -> None:
    inputs_root = pathlib.Path(os.environ.get("INPUTS_DIR", str(pathlib.Path.home() / "whales2human-inputs")))
    ap = argparse.ArgumentParser(description="Independent verifier for T-3550 results.json")
    ap.add_argument("--s02", type=pathlib.Path, default=inputs_root / "S02/pacific_coda_data.csv")
    ap.add_argument("--s782m", type=pathlib.Path, default=inputs_root / "S782M/data_MedSpermWhales_AnalysedCodas.csv")
    ap.add_argument("--s01", type=pathlib.Path, default=inputs_root / "S01/DominicaCodas.csv")
    ap.add_argument("--results", type=pathlib.Path, default=pathlib.Path("experiments/frequency-precision-law/results.json"))
    ap.add_argument("--without-s01", action="store_true", help="partial check: take the S01 values from results.json")
    args = ap.parse_args()

    res = json.loads(args.results.read_text(encoding="utf-8"))

    # 1. Verify SHA-256 digests
    for sid, p in (("S02", args.s02), ("S782M", args.s782m), ("S01", args.s01)):
        if args.without_s01 and sid == "S01":
            continue
        h = file_sha256(p)
        assert h == PINNED_SHA[sid], f"{sid} SHA mismatch"
        assert res["inputs"][sid]["sha256"] == h, f"{sid} JSON SHA mismatch"

    by_cohort = read_all(args.s02, args.s782m, None if args.without_s01 else args.s01)
    assert len(res["cohorts"]) == len(COHORTS)

    perm_store: dict[str, list[list[float]]] = {
        "ln_count_vs_tempo_mad": [],
        "ln_count_vs_rhythm_l2": [],
        "date_prevalence_vs_tempo_mad": [],
        "date_prevalence_vs_rhythm_l2": [],
    }
    db_perm_store: dict[str, list[list[float]]] = {
        "ln_count_vs_tempo_mad": [],
        "ln_count_vs_rhythm_l2": [],
    }

    got: dict[str, list[tuple[str, float, float]]] = {k: [] for k in perm_store}
    db_got: dict[str, list[tuple[str, float, float]]] = {k: [] for k in db_perm_store}

    for idx, (cid, ocean) in enumerate(COHORTS):
        calls = by_cohort[cid]
        crec = res["cohorts"][idx]
        assert crec["cohort_id"] == cid
        assert crec["ocean"] == ocean
        stored = args.without_s01 and cid.startswith("S01:")
        if stored:
            trows = [dict(t, nclicks=float(t["nclicks"])) for t in crec["types"]]
        else:
            assert crec["n_calls_kept"] == len(calls), f"{cid} call count mismatch"
            n_dates = len({c[0] for c in calls})
            assert crec["n_dates_kept"] == n_dates, f"{cid} date count mismatch"

            grouped: dict[tuple[str, int], list[tuple[str, str, int, float, tuple[float, ...]]]] = {}
            for c in calls:
                grouped.setdefault((c[1], c[2]), []).append(c)
            assert crec["n_types_total"] == len(grouped)

            elig_keys = sorted(k for k, v in grouped.items() if len(v) >= 15)
            assert crec["n_types_eligible"] == len(elig_keys)

            rng_r = random.Random(20261226)
            trows = []
            for ct, nc in elig_keys:
                tc = grouped[(ct, nc)]
                n = len(tc)
                lns = [c[3] for c in tc]
                rvs = [c[4] for c in tc]
                pool = list(range(n))
                s_mad = 0.0
                s_l2 = 0.0
                for _ in range(200):
                    picks = rng_r.sample(pool, 10)
                    s_mad += calc_mad([lns[i] for i in picks])
                    s_l2 += calc_l2([rvs[i] for i in picks])
                trows.append(
                    {
                        "ln_count": math.log(n),
                        "date_prevalence": len({c[0] for c in tc}) / n_dates,
                        "nclicks": float(nc),
                        "mean_ln_dur": sum(lns) / n,
                        "tempo_mad": s_mad / 200.0,
                        "rhythm_l2": s_l2 / 200.0,
                    }
                )

            assert len(trows) == len(crec["types"])
            for t_got, t_exp in zip(trows, crec["types"]):
                for name in ("ln_count", "date_prevalence", "nclicks", "mean_ln_dur"):
                    assert_close(f"{cid} {name}", t_got[name], t_exp[name])
                assert_close(f"{cid} tempo_mad", t_got["tempo_mad"], t_exp["tempo_mad"])
                assert_close(f"{cid} rhythm_l2", t_got["rhythm_l2"], t_exp["rhythm_l2"])

        # Partial correlations via Gram-Schmidt
        cov_cols = [[1.0] * len(trows)]
        ncs = [t["nclicks"] for t in trows]
        durs = [t["mean_ln_dur"] for t in trows]
        if len(set(ncs)) > 1:
            cov_cols.append(ncs)
        if len(set(durs)) > 1:
            cov_cols.append(durs)
        basis = orthonormal_basis(cov_cols)
        flat = orthonormal_basis([[1.0] * len(trows)])

        for pred in ("ln_count", "date_prevalence"):
            xv = [t[pred] for t in trows]
            rx = project_residual(xv, basis)
            for outc in ("tempo_mad", "rhythm_l2"):
                yv = [t[outc] for t in trows]
                ry = project_residual(yv, basis)
                rp = corr(rx, ry)
                key = f"{pred}_vs_{outc}"
                assert_close(f"{cid} {key} r_partial", rp, crec["metrics"][key]["r_partial"])
                pear = corr(project_residual(xv, flat), project_residual(yv, flat))
                spear = corr(project_residual(ranks(xv), flat), project_residual(ranks(yv), flat))
                assert_close(f"{cid} {key} r_pearson", pear, crec["metrics"][key]["r_pearson"])
                assert_close(f"{cid} {key} rho_spearman", spear, crec["metrics"][key]["rho_spearman"])

                rng_p = random.Random(20261226 + idx)
                draws = []
                ge = 0
                for _ in range(999):
                    xp = xv[:]
                    rng_p.shuffle(xp)
                    r_b = corr(project_residual(xp, basis), ry)
                    draws.append(r_b)
                    if abs(r_b) >= abs(rp) - 1e-15:
                        ge += 1
                p_val = (1 + ge) / 1000.0
                assert_close(f"{cid} {key} p_perm", p_val, crec["metrics"][key]["p_perm"])
                perm_store[key].append(draws)
                got[key].append((ocean, rp, p_val))

        if stored:
            for key, m in crec["date_balanced_metrics"].items():
                db_got[key].append((ocean, m["r_partial"], m["p_perm"]))
            continue

        # Date-balanced rarefaction
        rng_db = random.Random(20261226)
        dbrows = []
        for ct, nc in elig_keys:
            tc = grouped[(ct, nc)]
            by_d: dict[str, list[tuple[str, str, int, float, tuple[float, ...]]]] = {}
            for c in tc:
                by_d.setdefault(c[0], []).append(c)
            sdates = sorted(by_d.keys())
            if len(sdates) < 5:
                continue
            s_mad = 0.0
            s_l2 = 0.0
            for _ in range(200):
                cd = rng_db.sample(sdates, 5)
                cc = [rng_db.choice(by_d[d]) for d in cd]
                s_mad += calc_mad([c[3] for c in cc])
                s_l2 += calc_l2([c[4] for c in cc])
            dbrows.append(
                {
                    "ln_count": math.log(len(tc)),
                    "nclicks": float(nc),
                    "mean_ln_dur": sum(c[3] for c in tc) / len(tc),
                    "tempo_mad": s_mad / 200.0,
                    "rhythm_l2": s_l2 / 200.0,
                }
            )
        assert crec["n_types_date_balanced"] == len(dbrows)
        db_cols = [[1.0] * len(dbrows)]
        db_ncs = [t["nclicks"] for t in dbrows]
        db_durs = [t["mean_ln_dur"] for t in dbrows]
        if len(set(db_ncs)) > 1:
            db_cols.append(db_ncs)
        if len(set(db_durs)) > 1:
            db_cols.append(db_durs)
        db_basis = orthonormal_basis(db_cols)
        xv_db = [t["ln_count"] for t in dbrows]
        rx_db = project_residual(xv_db, db_basis)
        for outc in ("tempo_mad", "rhythm_l2"):
            yv_db = [t[outc] for t in dbrows]
            ry_db = project_residual(yv_db, db_basis)
            rp_db = corr(rx_db, ry_db)
            key = f"ln_count_vs_{outc}"
            assert_close(f"{cid} db {key} r_partial", rp_db, crec["date_balanced_metrics"][key]["r_partial"])
            rng_p = random.Random(20261226 + 100 + idx)
            draws = []
            for _ in range(999):
                xp = xv_db[:]
                rng_p.shuffle(xp)
                draws.append(corr(project_residual(xp, db_basis), ry_db))
            db_perm_store[key].append(draws)
            p_db = (1 + sum(1 for r_b in draws if abs(r_b) >= abs(rp_db) - 1e-15)) / 1000.0
            assert_close(f"{cid} db {key} p_perm", p_db, crec["date_balanced_metrics"][key]["p_perm"])
            db_got[key].append((ocean, rp_db, p_db))

    # Pooled values and verdicts, from the recomputed cohort values
    pooled = {key: check_synthesis(f"cross {key}", got[key], perm_store[key], res["cross_cohort"][key]) for key in got}
    for key in db_got:
        pmat = None if args.without_s01 else db_perm_store[key]
        check_synthesis(f"db cross {key}", db_got[key], pmat, res["date_balanced_cross_cohort"][key])

    verdicts = {o: plan_verdict(pooled[f"ln_count_vs_{o}"], pooled[f"date_prevalence_vs_{o}"]) for o in ("tempo_mad", "rhythm_l2")}
    vt, vr = verdicts["tempo_mad"], verdicts["rhythm_l2"]
    verdicts["overall"] = vt if vt == vr else f"SPLIT_TEMPO_{vt}_RHYTHM_{vr}"
    assert verdicts == res["verdicts"], f"verdicts: got {verdicts}, expected {res['verdicts']}"
    if args.without_s01:
        print("PARTIAL CHECK PASS: S01 values taken from results.json, date-balanced p_meta not checked")
        return
    print("CHECK PASS")


if __name__ == "__main__":
    main()
