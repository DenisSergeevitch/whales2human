#!/usr/bin/env python3
"""Independent stdlib-only verifier for experiments/within-type-tempo-bimodality.

ZERO imports from score.py. Reads the three raw CSVs directly, checks SHA-256
hashes, independently recomputes all hygiene filters, GMM Delta_BIC, Ashman D,
pi_min, Sarle BC, Silverman critical-bandwidth bootstrap p_unimodal, single-date
guards, S02 timing-grid guards, and verdict, and compares against results.json.
"""

from __future__ import annotations

import argparse
import csv
import datetime
import hashlib
import json
import math
import os
import random
import sys
from pathlib import Path

PINS = {
    "S02": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
    "S782M": "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
    "S01": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
}


def digest_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        while True:
            b = fh.read(65536)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def to_num(s: str) -> float | None:
    t = (s or "").strip()
    if not t or t.upper() in ("NA", "#N/A", "NAN", "INF", "-INF"):
        return None
    try:
        v = float(t)
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def clean_type(s: str) -> str | None:
    t = (s or "").strip()
    u = t.upper()
    if not t or u in ("#N/A", "NA", "NAN", "?") or "NOISE" in u or "UNCLASS" in u:
        return None
    return t


def extract_icis(row: dict[str, str], ncl: int, dur: float) -> list[float] | None:
    if ncl < 3 or dur <= 0.0:
        return None
    vals: list[float] = []
    tot = 0.0
    for k in range(1, ncl):
        v = to_num(row.get(f"ICI{k}", ""))
        if v is None or v < 0.015:
            return None
        vals.append(v)
        tot += v
    if abs(tot - dur) > 0.010:
        return None
    return vals


def read_all(p_s02: Path, p_s782m: Path, p_s01: Path):
    for tag, p in (("S02", p_s02), ("S782M", p_s782m), ("S01", p_s01)):
        got = digest_file(p)
        if got != PINS[tag]:
            raise SystemExit(f"FAIL: {tag} SHA-256 mismatch: {got} != {PINS[tag]}")

    s02_clans = {"FP", "PALI", "PO", "REG", "RI", "SH", "SI"}
    s02_recs = []
    seen = set()
    s02_raw = 0
    s02_dups = 0
    with p_s02.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            s02_raw += 1
            cl = (r.get("clan_name") or "").strip()
            if cl not in s02_clans:
                continue
            ct = clean_type(r.get("coda_type") or "")
            if ct is None:
                continue
            ds = (r.get("date") or "").strip().split("-")
            if len(ds) != 3 or len(ds[0]) != 4:
                continue
            try:
                d = datetime.date(int(ds[0]), int(ds[1]), int(ds[2]))
            except ValueError:
                continue
            try:
                nc = int(float((r.get("nclicks") or "").strip()))
            except ValueError:
                continue
            dur = to_num(r.get("duration") or "")
            if dur is None:
                continue
            icis = extract_icis(r, nc, dur)
            if icis is None:
                continue
            k = (d.isoformat(), cl, ct, nc, tuple(round(x, 6) for x in icis))
            if k in seen:
                s02_dups += 1
                continue
            seen.add(k)
            s02_recs.append(("S02", cl, ct, d.isoformat(), d.year, icis, math.log(dur)))

    s782m_recs = []
    seen = set()
    s782m_raw = 0
    s782m_contam = 0
    s782m_dups_bal = 0
    s782m_dups_hel = 0
    with p_s782m.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            s782m_raw += 1
            loc = (r.get("loc") or "").strip()
            if loc not in ("BAL", "HEL"):
                continue
            if (r.get("codacontam") or "").strip() != "clean":
                s782m_contam += 1
                continue
            ct = clean_type(r.get("codatype") or "")
            if ct is None:
                continue
            try:
                d = datetime.date(int(r["year"]), int(r["month"]), int(r["day"]))
            except (ValueError, KeyError):
                continue
            try:
                nc = int(float((r.get("nclicks") or "").strip()))
            except ValueError:
                continue
            dur = to_num(r.get("duration") or "")
            if dur is None:
                continue
            icis = extract_icis(r, nc, dur)
            if icis is None:
                continue
            k = (d.isoformat(), loc, nc, tuple(round(x, 6) for x in icis))
            if k in seen:
                if loc == "BAL":
                    s782m_dups_bal += 1
                else:
                    s782m_dups_hel += 1
                continue
            seen.add(k)
            s782m_recs.append(("S782M", loc, ct, d.isoformat(), d.year, icis, math.log(dur)))

    s01_recs = []
    s01_whales: dict[tuple[str, str], list[float]] = {}
    seen = set()
    s01_raw = 0
    s01_dups = 0
    with p_s01.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            s01_raw += 1
            cl = (r.get("Clan") or "").strip()
            if cl not in ("EC1", "EC2"):
                continue
            ct = clean_type(r.get("CodaType") or "")
            if ct is None:
                continue
            ds = (r.get("Date") or "").strip().replace("-", "/").split("/")
            if len(ds) != 3:
                continue
            try:
                d = datetime.date(int(ds[2]), int(ds[1]), int(ds[0]))
            except ValueError:
                continue
            try:
                nc = int(float((r.get("nClicks") or "").strip()))
            except ValueError:
                continue
            dur = to_num(r.get("Duration") or "")
            if dur is None:
                continue
            icis = extract_icis(r, nc, dur)
            if icis is None:
                continue
            k = (d.isoformat(), cl, nc, tuple(round(x, 6) for x in icis))
            if k in seen:
                s01_dups += 1
                continue
            seen.add(k)
            whale = (r.get("IDN") or "").strip()
            if (cl, ct) == ("EC1", "1+1+3") and whale not in ("", "0", "NA", "#N/A"):
                s01_whales.setdefault((d.isoformat(), whale), []).append(math.log(dur))
            s01_recs.append(("S01", cl, ct, d.isoformat(), d.year, icis, math.log(dur)))

    hygiene = {
        "S02": {"raw_rows": s02_raw, "kept_rows": len(s02_recs), "exact_dups_dropped": s02_dups},
        "S782M": {
            "raw_rows": s782m_raw,
            "contam_dropped": s782m_contam,
            "exact_dups_dropped": s782m_dups_bal + s782m_dups_hel,
            "exact_dups_bal": s782m_dups_bal,
            "exact_dups_hel": s782m_dups_hel,
            "kept_rows": len(s782m_recs),
        },
        "S01": {"raw_rows": s01_raw, "kept_rows": len(s01_recs), "exact_dups_dropped": s01_dups},
    }
    return s02_recs, s782m_recs, s01_recs, hygiene, s01_whales


def qtile(arr: list[float], q: float) -> float:
    pos = q * (len(arr) - 1)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    return arr[lo] if lo == hi else arr[lo] * (1.0 - (pos - lo)) + arr[hi] * (pos - lo)


def fit_gmm(xs: list[float]):
    n = len(xs)
    mu = sum(xs) / n
    var = sum((v - mu) ** 2 for v in xs) / n
    sd = math.sqrt(var)
    ll1 = -0.5 * n * (math.log(2.0 * math.pi * var) + 1.0)
    bic1 = -2.0 * ll1 + 2.0 * math.log(n)
    srt = sorted(xs)
    vfloor = (0.05 * sd) ** 2
    vinit = max(vfloor, (0.5 * sd) ** 2)
    c2p = math.log(2.0 * math.pi)
    best = None
    for q1, q2 in ((0.20, 0.80), (0.25, 0.75), (0.33, 0.67), (0.15, 0.65), (0.35, 0.85)):
        w1 = 0.5
        m1, m2 = qtile(srt, q1), qtile(srt, q2)
        if abs(m2 - m1) < 1e-6 * sd:
            m1, m2 = mu - 0.5 * sd, mu + 0.5 * sd
        v1 = v2 = vinit
        prev = -1e300
        ll = -1e300
        for _ in range(200):
            lp1 = math.log(w1) - 0.5 * (c2p + math.log(v1))
            lp2 = math.log(1.0 - w1) - 0.5 * (c2p + math.log(v2))
            ll = 0.0
            n1 = n2 = sx1 = sx2 = sx1_2 = sx2_2 = 0.0
            for x in xs:
                a1 = lp1 - 0.5 * (x - m1) ** 2 / v1
                a2 = lp2 - 0.5 * (x - m2) ** 2 / v2
                if a1 >= a2:
                    e = math.exp(a2 - a1)
                    ll += a1 + math.log1p(e)
                    r1 = 1.0 / (1.0 + e)
                else:
                    e = math.exp(a1 - a2)
                    ll += a2 + math.log1p(e)
                    r1 = e / (1.0 + e)
                r2 = 1.0 - r1
                n1 += r1
                n2 += r2
                sx1 += r1 * x
                sx2 += r2 * x
                sx1_2 += r1 * x * x
                sx2_2 += r2 * x * x
            if abs(ll - prev) < 1e-9:
                break
            prev = ll
            w1 = min(1.0 - 1e-6, max(1e-6, n1 / n))
            if n1 > 1e-9:
                m1 = sx1 / n1
                v1 = max(vfloor, sx1_2 / n1 - m1 * m1)
            if n2 > 1e-9:
                m2 = sx2 / n2
                v2 = max(vfloor, sx2_2 / n2 - m2 * m2)
        if best is None or ll > best[0]:
            best = (ll, w1, m1, m2, v1, v2)
    ll2, w1, m1, m2, v1, v2 = best
    if m1 > m2:
        m1, m2, v1, v2, w1 = m2, m1, v2, v1, 1.0 - w1
    bic2 = -2.0 * ll2 + 5.0 * math.log(n)
    return bic1 - bic2, math.sqrt(2.0) * abs(m2 - m1) / math.sqrt(v1 + v2), min(w1, 1.0 - w1)


def compute_bc(xs: list[float]) -> float:
    n = len(xs)
    m = sum(xs) / n
    s = math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1))
    g1 = (n / ((n - 1) * (n - 2))) * sum(((x - m) / s) ** 3 for x in xs)
    c = 3.0 * (n - 1) ** 2 / ((n - 2) * (n - 3))
    g2 = (n * (n + 1) / ((n - 1) * (n - 2) * (n - 3))) * sum(((x - m) / s) ** 4 for x in xs) - c
    return (g1 * g1 + 1.0) / (g2 + c)


def kde_modes(xs: list[float], h: float) -> int:
    m_grid = 128
    n = len(xs)
    mean = sum(xs) / n
    sd = math.sqrt(sum((x - mean) ** 2 for x in xs) / n)
    if sd <= 1e-12:
        return 1
    lo = min(xs) - 0.5 * sd
    hi = max(xs) + 0.5 * sd
    dx = (hi - lo) / (m_grid - 1)
    bins = [0.0] * m_grid
    for x in xs:
        u = (x - lo) / dx
        if u <= 0.0:
            bins[0] += 1.0
        elif u >= m_grid - 1:
            bins[m_grid - 1] += 1.0
        else:
            idx = int(u)
            f = u - idx
            bins[idx] += 1.0 - f
            bins[idx + 1] += f
    rad = min(m_grid - 1, int(math.ceil(4.0 * h / dx)))
    ker = [math.exp(-0.5 * (d * dx / h) ** 2) for d in range(rad + 1)]
    dens = [0.0] * m_grid
    for i, c in enumerate(bins):
        if c == 0.0:
            continue
        dens[i] += c * ker[0]
        for j in range(max(0, i - rad), i):
            dens[j] += c * ker[i - j]
        for j in range(i + 1, min(m_grid, i + rad + 1)):
            dens[j] += c * ker[j - i]
    modes = 0
    direction = 0
    for i in range(1, m_grid):
        df = dens[i] - dens[i - 1]
        if df > 1e-15:
            direction = 1
        elif df < -1e-15:
            if direction == 1:
                modes += 1
            direction = -1
    return modes


def silverman_p(xs: list[float], key: str, boots: int = 200) -> tuple[float, float]:
    n = len(xs)
    mean = sum(xs) / n
    sd = math.sqrt(sum((x - mean) ** 2 for x in xs) / n)
    lo, hi = 0.05 * sd, 2.0 * sd
    for _ in range(30):
        mid = 0.5 * (lo + hi)
        if kde_modes(xs, mid) <= 1:
            hi = mid
        else:
            lo = mid
    h_crit = hi
    seed = int.from_bytes(hashlib.sha256(f"silverman:20261226:{key}".encode()).digest()[:8], "big")
    rng = random.Random(seed)
    sc = 1.0 / math.sqrt(1.0 + (h_crit / sd) ** 2)
    ge2 = 0
    for _ in range(boots):
        xb = [mean + (xs[rng.randrange(n)] - mean + h_crit * rng.gauss(0.0, 1.0)) * sc for _ in range(n)]
        if kde_modes(xb, h_crit) >= 2:
            ge2 += 1
    return h_crit, (1 + ge2) / (boots + 1.0)


def eval_vec(xs: list[float], key: str) -> dict:
    dbic, ash_d, pimin = fit_gmm(xs)
    bc = compute_bc(xs)
    hc, p_uni = silverman_p(xs, key)
    return {
        "n": len(xs),
        "delta_bic": dbic,
        "ashman_d": ash_d,
        "pi_min": pimin,
        "sarle_bc": bc,
        "h_crit": hc,
        "p_unimodal": p_uni,
        "is_bimodal": dbic >= 10.0 and ash_d >= 2.0 and pimin >= 0.10 and p_uni < 0.05,
    }


def score_group(recs, prefix: str):
    nested: dict[tuple[str, str, str], dict[str, list[float]]] = {}
    for cat, coh, ct, iso, _yr, _icis, lnd in recs:
        nested.setdefault((cat, coh, ct), {}).setdefault(iso, []).append(lnd)
    prim = []
    sd_list = []
    for k in sorted(nested):
        dm = nested[k]
        qdates = {d: v for d, v in dm.items() if len(v) >= 3}
        ntot = sum(len(v) for v in qdates.values())
        if len(qdates) >= 5 and ntot >= 50:
            raw_v, dem_v, means_v = [], [], []
            for d in sorted(qdates):
                vs = qdates[d]
                mu_d = sum(vs) / len(vs)
                for v in vs:
                    raw_v.append(v)
                    dem_v.append(v - mu_d)
                    means_v.append(mu_d)
            rm = sum(raw_v) / len(raw_v)
            vt = sum((v - rm) ** 2 for v in raw_v) / len(raw_v)
            vb = sum((m - rm) ** 2 for m in means_v) / len(raw_v)
            r2 = vb / vt if vt > 1e-12 else 0.0
            cat, coh, ct = k
            prim.append(
                {
                    "key": k,
                    "n_calls": ntot,
                    "n_dates": len(qdates),
                    "r2_date": r2,
                    "dem": eval_vec(dem_v, f"{prefix}:DEM:{cat}:{coh}:{ct}"),
                    "raw": eval_vec(raw_v, f"{prefix}:RAW:{cat}:{coh}:{ct}"),
                }
            )
        for d in sorted(dm):
            if len(dm[d]) >= 30:
                cat, coh, ct = k
                sd_list.append(
                    {
                        "key": (cat, coh, ct, d),
                        "n_calls": len(dm[d]),
                        "metrics": eval_vec(dm[d], f"{prefix}:SD:{cat}:{coh}:{ct}:{d}"),
                    }
                )
    return prim, sd_list


def fit_ok(xs: list[float]) -> bool:
    dbic, ash_d, pimin = fit_gmm(xs)
    return dbic >= 10.0 and ash_d >= 2.0 and pimin >= 0.10


def two_modes(xs: list[float], key: str) -> bool:
    return fit_ok(xs) and silverman_p(xs, key)[1] < 0.05


def planted_days(sizes: list[int], d: float, mix: str, key: str) -> list[list[float]]:
    rng = random.Random(int.from_bytes(hashlib.sha256(f"planted:{key}".encode()).digest()[:8], "big"))
    low, high = {"0.5": (0.5, 0.5), "0.2 to 0.8": (0.2, 0.8), "0 to 1": (0.0, 1.0)}[mix]
    out = []
    for n in sizes:
        share = rng.uniform(low, high)
        day = []
        for _ in range(n):
            centre = d if rng.random() < share else 0.0
            day.append(centre + rng.gauss(0.0, 1.0))
        out.append(day)
    return out


def minus_day_means(days: list[list[float]]) -> list[float]:
    out = []
    for day in days:
        m = sum(day) / len(day)
        out.extend(v - m for v in day)
    return out


def check_added(saved: dict, s02, everything, whales) -> str:
    """Recompute every number in results.json["added_after_scoring"]."""
    js = saved["added_after_scoring"]

    def same(label, a, b):
        if a != b:
            raise SystemExit(f"FAIL: added after scoring, {label}: check={a} vs json={b}")

    days: dict[tuple[str, str, str], dict[str, list[float]]] = {}
    for cat, coh, ct, iso, _y, _i, lnd in everything:
        days.setdefault((cat, coh, ct), {}).setdefault(iso, []).append(lnd)

    big = sorted(k for k, v in whales.items() if len(v) >= 30)
    same("whale cells", big, [(c["iso_date"], c["idn"]) for c in js["by_whale_ec1_113"]])
    for (d, w), c in zip(big, js["by_whale_ec1_113"]):
        got = eval_vec(whales[(d, w)], f"WHALE:{d}:{w}")
        for metric in ("n", "delta_bic", "ashman_d", "pi_min", "p_unimodal"):
            assert_close(f"whale {w} {d} {metric}", got[metric], c["metrics"][metric])
        same(f"whale {w} {d}", got["is_bimodal"], c["metrics"]["is_bimodal"])

    counts = [0] * 20
    p4000 = []
    for k in sorted(days, key=lambda k: (("S02", "S782M", "S01").index(k[0]), k)):
        for d in sorted(days[k]):
            xs = days[k][d]
            if len(xs) < 30 or not fit_ok(xs):
                continue
            key = "PRIMARY:SD:" + ":".join(k) + ":" + d
            for j in range(20):
                counts[j] += silverman_p(xs, f"{key}:seed{j + 1}")[1] < 0.05
            p4000.append((":".join(k), d, round(silverman_p(xs, f"{key}:B4000", 4000)[1], 6)))
    same("counts over 20 seeds", counts, js["seed_counts_single_date"])
    same("4000 resamples", p4000, [(c["cell"], c["iso_date"], c["p_unimodal"]) for c in js["p_4000_resamples"]])

    kept: dict[tuple[str, ...], list[float]] = {}
    for cat, coh, ct, iso, _y, icis, lnd in s02:
        ms = [1000.0 * x for x in icis]
        in_months = iso[:7] in ("1992-06", "1992-07", "1992-08", "1992-09", "1992-10", "1992-11", "1992-12",
                                "1993-01", "1993-02", "1993-03", "1993-04")
        if in_months and all(abs(v - 5.0 * round(v / 5.0)) <= 0.051 for v in ms):
            continue
        kept.setdefault((cat, coh, ct, iso), []).append(lnd)
    cells = [(k, v) for k, v in kept.items() if len(v) >= 30]
    hits = sum(two_modes(v, "PRIMARY:SD:" + ":".join(k)) for k, v in cells)
    same("S02 without coarse rows", {"n_single_date_cells": len(cells), "n_bimodal_single_date": hits},
         js["s02_without_coarse_rows"])

    def sizes_of(k):
        return [len(days[k][d]) for d in sorted(days[k]) if len(days[k][d]) >= 3]

    for row in js["planted_two_modes"]:
        tag = f"D{row['d']:g}:{row['mix']}"
        dem = sd = 0
        for c in saved["primary_cells"]:
            k = (c["catalogue"], c["cohort"], c["coda_type"])
            key = f"{tag}:DEM:" + ":".join(k)
            dem += two_modes(minus_day_means(planted_days(sizes_of(k), row["d"], row["mix"], key)), key)
        for c in saved["single_date_cells"]:
            key = f"{tag}:SD:" + ":".join((c["catalogue"], c["cohort"], c["coda_type"], c["iso_date"]))
            sd += two_modes(planted_days([c["n_calls"]], row["d"], row["mix"], key)[0], key)
        same(f"planted {tag}", (dem, sd), (row["demeaned"], row["single_date"]))

    for i_row, row in enumerate(js["planted_ec1_113"]["draws"]):
        key = f"D5:EC1:1+1+3:{row['mix']}:{i_row % 4}"
        pd = planted_days(sizes_of(("S01", "EC1", "1+1+3")), 5.0, row["mix"], key)
        same(f"planted {key}", row, {
            "mix": row["mix"],
            "demeaned": two_modes(minus_day_means(pd), key + ":DEM"),
            "pooled_raw": two_modes([v for day in pd for v in day], key + ":RAW"),
            "single_date": sum(two_modes(v, f"{key}:SD{i}") for i, v in enumerate(pd) if len(v) >= 30),
        })
    return f"{len(big)} whale-and-date cells, 20 other seeds, coarse rows and planted modes"


def assert_close(label: str, a: float, b: float, tol: float = 1e-3):
    if abs(a - b) > tol:
        raise SystemExit(f"FAIL: {label} mismatch: check={a} vs json={b} (tol={tol})")


def find_inputs_dir() -> Path:
    env = os.environ.get("WHALES_INPUTS_DIR")
    if env:
        return Path(env)
    for cand in (Path("../whales2human-inputs"), Path("../../whales2human-inputs")):
        if cand.exists():
            return cand
    return Path("../whales2human-inputs")


def main() -> None:
    default_root = find_inputs_dir()
    ap = argparse.ArgumentParser()
    ap.add_argument("--s02", type=Path, default=default_root / "S02/pacific_coda_data.csv")
    ap.add_argument("--s782m", type=Path, default=default_root / "S782M/data_MedSpermWhales_AnalysedCodas.csv")
    ap.add_argument("--s01", type=Path, default=default_root / "S01/DominicaCodas.csv")
    ap.add_argument(
        "--results",
        type=Path,
        default=Path("experiments/within-type-tempo-bimodality/results.json"),
    )
    args = ap.parse_args()

    saved = json.loads(args.results.read_text(encoding="utf-8"))
    s02, s782m, s01, hygiene, whales = read_all(args.s02, args.s782m, args.s01)

    if hygiene != saved["hygiene_stats"]:
        raise SystemExit(f"FAIL: hygiene mismatch:\ncheck={hygiene}\njson={saved['hygiene_stats']}")

    p_s02, sd_s02 = score_group(s02, "PRIMARY")
    p_s782m, sd_s782m = score_group(s782m, "PRIMARY")
    p_s01, sd_s01 = score_group(s01, "PRIMARY")
    all_p = p_s02 + p_s782m + p_s01
    all_sd = sd_s02 + sd_s782m + sd_s01

    if len(all_p) != len(saved["primary_cells"]):
        raise SystemExit(f"FAIL: primary cell count {len(all_p)} != {len(saved['primary_cells'])}")
    if len(all_sd) != len(saved["single_date_cells"]):
        raise SystemExit(f"FAIL: single-date cell count {len(all_sd)} != {len(saved['single_date_cells'])}")

    for c_chk, c_js in zip(all_p, saved["primary_cells"]):
        k_js = (c_js["catalogue"], c_js["cohort"], c_js["coda_type"])
        if c_chk["key"] != k_js or c_chk["n_calls"] != c_js["n_calls"] or c_chk["n_dates"] != c_js["n_dates"]:
            raise SystemExit(f"FAIL: primary cell identity mismatch {c_chk['key']} vs {k_js}")
        assert_close(f"{k_js} r2_date", c_chk["r2_date"], c_js["r2_date"], 1e-3)
        for mode, jfield in (("dem", "within_date_demeaned"), ("raw", "pooled_raw")):
            for metric in ("delta_bic", "ashman_d", "pi_min", "sarle_bc", "h_crit", "p_unimodal"):
                assert_close(f"{k_js} {mode} {metric}", c_chk[mode][metric], c_js[jfield][metric], 1e-3)
            if c_chk[mode]["is_bimodal"] != c_js[jfield]["is_bimodal"]:
                raise SystemExit(f"FAIL: {k_js} {mode} is_bimodal mismatch")

    for s_chk, s_js in zip(all_sd, saved["single_date_cells"]):
        k_js = (s_js["catalogue"], s_js["cohort"], s_js["coda_type"], s_js["iso_date"])
        if s_chk["key"] != k_js or s_chk["n_calls"] != s_js["n_calls"]:
            raise SystemExit(f"FAIL: single-date identity mismatch {s_chk['key']} vs {k_js}")
        for metric in ("delta_bic", "ashman_d", "pi_min", "sarle_bc", "h_crit", "p_unimodal"):
            assert_close(f"{k_js} {metric}", s_chk["metrics"][metric], s_js["metrics"][metric], 1e-3)
        if s_chk["metrics"]["is_bimodal"] != s_js["metrics"]["is_bimodal"]:
            raise SystemExit(f"FAIL: {k_js} is_bimodal mismatch")

    # S02 timing guards
    post93 = [r for r in s02 if r[4] >= 1994]
    by_dc: dict[tuple[str, str], list[float]] = {}
    for r in s02:
        by_dc.setdefault((r[3], r[1]), []).extend(r[5])
    coarse = {
        dc
        for dc, vals in by_dc.items()
        if vals and sum(1 for x in vals if abs(x * 100.0 - round(x * 100.0)) < 1e-4) / len(vals) >= 0.50
    }
    fine = [r for r in post93 if (r[3], r[1]) not in coarse]
    p_p93, sd_p93 = score_group(post93, "S02_POST1993")
    p_fg, sd_fg = score_group(fine, "S02_FINE_GRID")

    for name, p_list, sd_list in (("S02_POST1993", p_p93, sd_p93), ("S02_FINE_GRID", p_fg, sd_fg)):
        js_blk = saved["s02_timing_guards"][name]
        if len(p_list) != js_blk["n_primary_cells"]:
            raise SystemExit(f"FAIL: {name} primary count mismatch")
        if sum(1 for c in p_list if c["dem"]["is_bimodal"]) != js_blk["n_bimodal_demeaned"]:
            raise SystemExit(f"FAIL: {name} demeaned bimodal count mismatch")
        if sum(1 for c in p_list if c["raw"]["is_bimodal"]) != js_blk["n_bimodal_pooled_raw"]:
            raise SystemExit(f"FAIL: {name} pooled_raw bimodal count mismatch")
        if len(sd_list) != js_blk["n_single_date_cells"]:
            raise SystemExit(f"FAIL: {name} single-date count mismatch")
        if sum(1 for c in sd_list if c["metrics"]["is_bimodal"]) != js_blk["n_bimodal_single_date"]:
            raise SystemExit(f"FAIL: {name} single-date bimodal count mismatch")

    # Verdict check
    k_bi_dem = sum(1 for c in all_p if c["dem"]["is_bimodal"])
    k_bi_sd = sum(1 for c in all_sd if c["metrics"]["is_bimodal"])
    frac_dem = k_bi_dem / len(all_p)
    frac_sd = k_bi_sd / len(all_sd)
    oc_bi = sum(1 for pl in (p_s02, p_s782m, p_s01) if any(c["dem"]["is_bimodal"] for c in pl))
    fine_ok = any(c["dem"]["is_bimodal"] for c in p_fg) or (
        any(c["dem"]["is_bimodal"] for c in p_s782m) and any(c["dem"]["is_bimodal"] for c in p_s01)
    )
    if frac_dem >= 0.25 and oc_bi >= 2 and frac_sd >= 0.15 and fine_ok:
        verdict, dest = "DISCRETE_SUBMODES", "theories/current/within-type-tempo-bimodality.md"
    elif frac_dem < 0.10 and frac_sd < 0.10:
        verdict, dest = "UNIMODAL_RUBATO", "theories/failed/within-type-tempo-bimodality.md"
    else:
        verdict = "HETEROGENEOUS_OR_DATE_ARTIFACT"
        dest = (
            "theories/current/within-type-tempo-bimodality.md"
            if frac_dem >= 0.15
            else "theories/failed/within-type-tempo-bimodality.md"
        )
    if verdict != saved["verdict"] or dest != saved["destination"]:
        raise SystemExit(f"FAIL: verdict mismatch {verdict}/{dest} vs {saved['verdict']}/{saved['destination']}")

    added = check_added(saved, s02, s02 + s782m + s01, whales)

    print(
        f"PASS: verified all 3 SHA-256 hashes, hygiene counts, {len(all_p)} primary cells, "
        f"{len(all_sd)} single-date cells, S02 timing-grid guards, verdict {verdict} ({dest}), "
        f"and the checks added after scoring ({added})."
    )


if __name__ == "__main__":
    main()
