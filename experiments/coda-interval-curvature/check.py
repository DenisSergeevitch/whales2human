#!/usr/bin/env python3
"""Independent stdlib-only verifier for experiments/coda-interval-curvature.

Zero imports from score.py. Independently reads all five CSVs and tools/coda-pairs.csv,
verifies SHA-256 checksums, recomputes orthogonal quadratic curvature (both full and interior),
per-cohort estimates, bootstrap CIs, exact/MC sign-flip p-values, LODO, DL RE + Hartung-Knapp
meta-analysis (including K=6 and K=4 grouped HK and 12 LOCO folds), all sensitivities, and
verdict against results.json.

Usage:
    python3 -I experiments/coda-interval-curvature/check.py --data-dir "$D"
"""
from __future__ import annotations

import argparse
import collections
import csv
import datetime
import hashlib
import json
import math
import os
import pathlib
import random
import sys
from typing import Any

SEED_BASE = 20270102
Z95 = 1.959963984540054

PINNED_HASHES = {
    "S02": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
    "S782M": "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
    "S01": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "S03": "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d",
    "S19A": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "coda_pairs_csv": "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b",
}

COHORT_ORDER = (
    "S02_REG",
    "S02_SH",
    "S02_FP",
    "S02_PALI",
    "S02_PO",
    "S02_RI",
    "S02_SI",
    "S782M_BAL",
    "S782M_HEL",
    "S01_EC1",
    "S01_EC2",
    "S03_GAL",
    "S19A_FOCAL",
)

HEBREW_MAP = {
    "ינואר": 1,
    "פברואר": 2,
    "מרץ": 3,
    "אפריל": 4,
    "מאי": 5,
    "יוני": 6,
    "יולי": 7,
    "אוגוסט": 8,
    "ספטמבר": 9,
    "אוקטובר": 10,
    "נובמבר": 11,
    "דצמבר": 12,
}

T3340_EXCLUDE = frozenset(
    list(range(135, 149))
    + [278, 279, 1029, 1030]
    + list(range(1032, 1039))
    + [2976, 3090, 3091, 3092, 3095, 3096, 5917, 6101]
)


def default_data_dir() -> pathlib.Path:
    env = os.environ.get("WHALES_DATA_DIR")
    if env:
        return pathlib.Path(env)
    return pathlib.Path.home() / "whales2human-inputs"


def sha256_digest(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        while True:
            chunk = fh.read(65536)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def close_check(label: str, got: float | None, exp: float | None, tol: float = 1e-9) -> None:
    if got is None and exp is None:
        return
    if got is None or exp is None or abs(got - exp) > tol:
        raise AssertionError(f"MISMATCH {label}: check={got!r} vs results={exp!r}")


def parse_float(s: str) -> float | None:
    t = (s or "").strip()
    if not t:
        return None
    try:
        v = float(t)
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def parse_int(s: str) -> int | None:
    t = (s or "").strip()
    if not t:
        return None
    try:
        return int(t)
    except ValueError:
        return None


def parse_gaps(row: dict[str, str], m: int, max_k: int) -> tuple[float, ...] | None:
    out = []
    for k in range(1, m + 1):
        v = parse_float(row.get(f"ICI{k}", ""))
        if v is None or v < 0.015:
            return None
        out.append(v)
    for k in range(m + 1, max_k + 1):
        raw = (row.get(f"ICI{k}") or "").strip()
        if raw:
            v = parse_float(raw)
            if v is None or abs(v) > 0.0:
                return None
    return tuple(out)


def parse_dmy(raw: str, hebrew: bool = False) -> str | None:
    t = (raw or "").strip().replace("/", "-")
    parts = t.split("-")
    if len(parts) != 3:
        return None
    if len(parts[0]) == 4 and parts[0].isdigit():
        y, m, d = parse_int(parts[0]), parse_int(parts[1]), parse_int(parts[2])
    else:
        d, y = parse_int(parts[0]), parse_int(parts[2])
        mr = parts[1].strip()
        m = parse_int(mr)
        if m is None and hebrew:
            m = HEBREW_MAP.get(mr)
    if y is None or m is None or d is None:
        return None
    try:
        return datetime.date(y, m, d).isoformat()
    except ValueError:
        return None


def quad_curvature_poly(log_gaps: list[float]) -> float:
    """Closed-form orthogonal polynomial evaluation: p2_k = u_k^2 - (L^2 - 1)/12."""
    L = len(log_gaps)
    if L < 3:
        raise ValueError(f"Need L >= 3, got {L}")
    half = 0.5 * (L + 1)
    u2_mean = (L * L - 1) / 12.0
    p2_sum2 = L * (L * L - 1) * (L * L - 4) / 180.0
    mean_y = sum(log_gaps) / L
    num = 0.0
    for idx, y in enumerate(log_gaps):
        u = (idx + 1) - half
        num += (u * u - u2_mean) * (y - mean_y)
    return ((L - 1) ** 2 / 4.0) * num / p2_sum2


def lin_quantile(sorted_vals: list[float], q: float) -> float:
    pos = q * (len(sorted_vals) - 1)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return sorted_vals[lo]
    w = pos - lo
    return sorted_vals[lo] * (1.0 - w) + sorted_vals[hi] * w


# Independent Student-t CDF via composite Simpson integration of t PDF on [0, |t|]
def student_t_cdf_prob_two_sided(t_val: float, df: int) -> float:
    at = abs(t_val)
    if at == 0.0:
        return 1.0
    log_c = math.lgamma(0.5 * (df + 1)) - math.lgamma(0.5 * df) - 0.5 * math.log(df * math.pi)
    c = math.exp(log_c)
    exp_pow = -0.5 * (df + 1)

    def pdf(x: float) -> float:
        return c * ((1.0 + (x * x) / df) ** exp_pow)

    # Split [0, at] for high accuracy even when at is large: integrate [0, min(at, 20)] + tail
    if at <= 20.0:
        n_steps = 4000
        h = at / n_steps
        s = pdf(0.0) + pdf(at)
        for i in range(1, n_steps):
            s += (4.0 if (i % 2 == 1) else 2.0) * pdf(i * h)
        integral = s * h / 3.0
        return max(0.0, min(1.0, 1.0 - 2.0 * integral))
    # Change of variables x = 1/u for tail integration on [0, 1/at]
    upper = 1.0 / at
    n_steps = 4000
    h = upper / n_steps
    def tail_integrand(u: float) -> float:
        if u == 0.0:
            return 0.0
        return pdf(1.0 / u) / (u * u)
    s = tail_integrand(0.0) + tail_integrand(upper)
    for i in range(1, n_steps):
        s += (4.0 if (i % 2 == 1) else 2.0) * tail_integrand(i * h)
    tail = s * h / 3.0
    return max(0.0, min(1.0, 2.0 * tail))


def student_t_q975(df: int) -> float:
    lo, hi = 1.0, 20.0
    while student_t_cdf_prob_two_sided(hi, df) > 0.05:
        hi *= 2.0
    for _ in range(70):
        mid = 0.5 * (lo + hi)
        if student_t_cdf_prob_two_sided(mid, df) > 0.05:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def read_pairs(path: pathlib.Path) -> tuple[str, dict[str, list[tuple[int, int, int]]]]:
    digest = sha256_digest(path)
    out: dict[str, list[tuple[int, int, int]]] = collections.defaultdict(list)
    with path.open("r", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            tbl = row["table"].strip()
            a = int(row["line"])
            b = int(row["other_line"])
            ct = row.get("click_twice", "").strip()
            behind = int(ct) if ct else max(a, b)
            out[tbl].append((a, b, behind))
    return digest, dict(out)


def parse_all(data_dir: pathlib.Path, pairs_by_tbl: dict[str, list[tuple[int, int, int]]]):
    records: dict[str, list[tuple[str, int, float, float, bool, bool]]] = {c: [] for c in COHORT_ORDER}
    counts: dict[str, int] = {}

    # 1. S02
    s02_seen = set()
    s02_coarse = 0
    with (data_dir / "S02" / "pacific_coda_data.csv").open("r", encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh):
            ds = (row.get("date") or "").strip()
            if len(ds) != 10:
                continue
            try:
                iso = datetime.date.fromisoformat(ds).isoformat()
            except ValueError:
                continue
            clan = (row.get("clan_name") or "").strip()
            if clan not in {"REG", "SH", "FP", "PALI", "PO", "RI", "SI"}:
                continue
            nc = parse_int(row.get("nclicks", ""))
            if nc is None or not (5 <= nc <= 10):
                continue
            if parse_int(row.get("coda_type", "")) is None:
                continue
            gaps = parse_gaps(row, nc - 1, 30)
            if gaps is None:
                continue
            cname = f"S02_{clan}"
            key = (cname, iso, nc, tuple(round(x, 6) for x in gaps))
            if key in s02_seen:
                continue
            s02_seen.add(key)
            coarse = ("1992-06-01" <= iso <= "1993-04-30") and all(
                abs(g - 0.005 * round(g / 0.005)) < 0.000051 for g in gaps
            )
            if coarse:
                s02_coarse += 1
            logs = [math.log(g) for g in gaps]
            records[cname].append((iso, nc, quad_curvature_poly(logs), quad_curvature_poly(logs[:-1]), coarse, (max(gaps) / min(gaps)) >= 1.3))
    counts["S02"] = sum(len(records[f"S02_{c}"]) for c in ("REG", "SH", "FP", "PALI", "PO", "RI", "SI"))
    counts["S02_coarse"] = s02_coarse

    # 2. S782M
    s7_seen = set()
    s7_t3340 = 0
    with (data_dir / "S782M" / "data_MedSpermWhales_AnalysedCodas.csv").open("r", encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh):
            if (row.get("codacontam") or "").strip().lower() != "clean":
                continue
            y, mo, da = parse_int(row.get("year", "")), parse_int(row.get("month", "")), parse_int(row.get("day", ""))
            if y is None or mo is None or da is None:
                continue
            try:
                iso = datetime.date(y, mo, da).isoformat()
            except ValueError:
                continue
            loc = (row.get("loc") or "").strip()
            if loc not in {"BAL", "HEL"}:
                continue
            if parse_int(row.get("codanum", "")) in T3340_EXCLUDE:
                s7_t3340 += 1
                continue
            nc = parse_int(row.get("nclicks", ""))
            if nc is None or not (5 <= nc <= 10):
                continue
            gaps = parse_gaps(row, nc - 1, 9)
            if gaps is None:
                continue
            cname = f"S782M_{loc}"
            key = (cname, iso, nc, tuple(round(x, 6) for x in gaps))
            if key in s7_seen:
                continue
            s7_seen.add(key)
            logs = [math.log(g) for g in gaps]
            records[cname].append((iso, nc, quad_curvature_poly(logs), quad_curvature_poly(logs[:-1]), False, (max(gaps) / min(gaps)) >= 1.3))
    counts["S782M"] = len(records["S782M_BAL"]) + len(records["S782M_HEL"])
    counts["S782M_t3340"] = s7_t3340

    # 3. S01
    bad_ct = {"", "na", "#n/a", "unk", "noise", "-noise", "i"}
    s01_elig = []
    with (data_dir / "S01" / "DominicaCodas.csv").open("r", encoding="utf-8-sig", newline="") as fh:
        for ln, row in enumerate(csv.DictReader(fh), 2):
            iso = parse_dmy(row.get("Date", ""), hebrew=False)
            if iso is None:
                continue
            clan = (row.get("Clan") or "").strip()
            if clan not in {"EC1", "EC2"}:
                continue
            ct = (row.get("CodaType") or "").strip().lower()
            if ct in bad_ct or ct.endswith("-noise"):
                continue
            nc = parse_int(row.get("nClicks", ""))
            if nc is None or not (5 <= nc <= 10):
                continue
            gaps = parse_gaps(row, nc - 1, 9)
            if gaps is None:
                continue
            s01_elig.append((f"S01_{clan}", ln, iso, nc, gaps))
    s01_lines = {item[1] for item in s01_elig}
    s01_drop = {b for a, o, b in pairs_by_tbl.get("DominicaCodas", []) if a in s01_lines and o in s01_lines}
    s01_seen = set()
    for cname, ln, iso, nc, gaps in s01_elig:
        if ln in s01_drop:
            continue
        key = (cname, iso, nc, tuple(round(x, 6) for x in gaps))
        if key in s01_seen:
            continue
        s01_seen.add(key)
        logs = [math.log(g) for g in gaps]
        records[cname].append((iso, nc, quad_curvature_poly(logs), quad_curvature_poly(logs[:-1]), False, (max(gaps) / min(gaps)) >= 1.3))
    counts["S01"] = len(records["S01_EC1"]) + len(records["S01_EC2"])

    # 4. S03
    s03_seen = set()
    with (data_dir / "S03" / "codasp.galapagos.20260423.csv").open("r", encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh):
            ds = (row.get("date") or "").strip()
            if len(ds) != 8 or not ds.isdigit():
                continue
            try:
                iso = datetime.date(int(ds[:4]), int(ds[4:6]), int(ds[6:8])).isoformat()
            except ValueError:
                continue
            raws = [(row.get(f"ICI{k}") or "").strip() for k in range(1, 26)]
            if any(raws[i] != "" and "" in raws[:i] for i in range(len(raws))):
                continue
            m = sum(1 for v in raws if v != "")
            nc = m + 1
            if not (5 <= nc <= 10):
                continue
            vals = [parse_float(v) for v in raws[:m]]
            if any(v is None or v < 0.015 for v in vals):
                continue
            gaps = tuple(v for v in vals if v is not None)
            key = ("S03_GAL", iso, nc, tuple(round(x, 6) for x in gaps))
            if key in s03_seen:
                continue
            s03_seen.add(key)
            logs = [math.log(g) for g in gaps]
            records["S03_GAL"].append((iso, nc, quad_curvature_poly(logs), quad_curvature_poly(logs[:-1]), False, (max(gaps) / min(gaps)) >= 1.3))
    counts["S03"] = len(records["S03_GAL"])

    # 5. S19A
    with (data_dir / "S19A" / "dswp-2014-2016-retagged-maor-2025.csv").open("r", encoding="utf-8-sig", newline="") as fh:
        all_s19 = list(enumerate(csv.DictReader(fh), 2))
    dates_all = set()
    tag_to_dates = collections.defaultdict(set)
    date_to_tags = collections.defaultdict(set)
    s19_elig = []
    for ln, row in all_s19:
        iso = parse_dmy(row.get("Date", ""), hebrew=True)
        if iso is None:
            raise AssertionError(f"S19A date parse failed line {ln}")
        tag = (row.get("Tag") or "").strip()
        dates_all.add(iso)
        tag_to_dates[tag[:-1]].add(iso)
        date_to_tags[iso].add(tag[:-1])
        foc = parse_float(row.get("Focal", ""))
        if foc is None or foc != 1.0:
            continue
        tsto = parse_float(row.get("TsTo", ""))
        if tsto is None or (tag == "sw106a" and tsto >= 30625.0):
            continue
        ct = (row.get("guy_coda_type") or "").strip().lower()
        if ct in bad_ct or ct.endswith("-noise"):
            continue
        nc = parse_int(row.get("nClicks", ""))
        if nc is None or not (5 <= nc <= 10):
            continue
        gaps = parse_gaps(row, nc - 1, 40)
        if gaps is None:
            continue
        s19_elig.append((ln, iso, nc, gaps))
    assert len(dates_all) == 14
    assert all(len(v) == 1 for v in tag_to_dates.values())
    assert all(len(v) == 1 for v in date_to_tags.values())

    s19_lines = {item[0] for item in s19_elig}
    s19_pairs = [(a, o, b) for a, o, b in pairs_by_tbl.get("S19A", []) if a in s19_lines and o in s19_lines]
    drop_once = {b for _, _, b in s19_pairs}
    drop_both = {x for a, o, _ in s19_pairs for x in (a, o)}

    s19_seen = set()
    for ln, iso, nc, gaps in s19_elig:
        if ln in drop_once:
            continue
        key = ("S19A_FOCAL", iso, nc, tuple(round(x, 6) for x in gaps))
        if key in s19_seen:
            continue
        s19_seen.add(key)
        logs = [math.log(g) for g in gaps]
        records["S19A_FOCAL"].append((iso, nc, quad_curvature_poly(logs), quad_curvature_poly(logs[:-1]), False, (max(gaps) / min(gaps)) >= 1.3))

    s19_both_recs = []
    s19_seen_b = set()
    for ln, iso, nc, gaps in s19_elig:
        if ln in drop_both:
            continue
        key = ("S19A_FOCAL", iso, nc, tuple(round(x, 6) for x in gaps))
        if key in s19_seen_b:
            continue
        s19_seen_b.add(key)
        logs = [math.log(g) for g in gaps]
        s19_both_recs.append((iso, nc, quad_curvature_poly(logs), quad_curvature_poly(logs[:-1]), False, (max(gaps) / min(gaps)) >= 1.3))

    counts["S19A"] = len(records["S19A_FOCAL"])
    counts["S19A_drop_both"] = len(s19_both_recs)
    return records, s19_both_recs, counts


def compute_cohort(recs: list[tuple[str, int, float, float, bool, bool]], ep_idx: int, c_idx: int, s_idx: int) -> dict[str, Any]:
    by_d: dict[str, list[tuple[int, float]]] = collections.defaultdict(list)
    for rec in recs:
        by_d[rec[0]].append((rec[1], rec[ep_idx]))
    dates = sorted(by_d.keys())
    nd = len(dates)
    dmeans = [sum(v for _, v in by_d[d]) / len(by_d[d]) for d in dates]
    per_n_dates: dict[int, list[float]] = collections.defaultdict(list)
    for d in dates:
        byn = collections.defaultdict(list)
        for nval, v in by_d[d]:
            byn[nval].append(v)
        for nval, vs in byn.items():
            per_n_dates[nval].append(sum(vs) / len(vs))
    per_n = {}
    for nval in range(5, 11):
        vs = [rec[ep_idx] for rec in recs if rec[1] == nval]
        dvs = per_n_dates.get(nval, [])
        per_n[str(nval)] = {
            "count": len(vs),
            "coda_mean": (sum(vs) / len(vs)) if vs else None,
            "equal_date_mean": (sum(dvs) / len(dvs)) if dvs else None,
            "qual_dates_present": len(dvs),
        }
    if nd == 0:
        return {"n_codas": 0, "n_qualifying_dates": 0, "equal_date_mean": None, "boot_ci_low": None, "boot_ci_high": None, "boot_se": None, "p_flip": None, "classification": "UNDERPOWERED", "per_n": per_n}
    eq = sum(dmeans) / nd
    med = lin_quantile(sorted(dmeans), 0.5)
    cmean = sum(rec[ep_idx] for rec in recs) / len(recs)
    npos = sum(1 for m in dmeans if m > 0.0)

    brng = random.Random(SEED_BASE + 1000 * s_idx + c_idx)
    bvals = []
    for _ in range(2000):
        bvals.append(sum(dmeans[brng.randrange(nd)] for _ in range(nd)) / nd)
    bsorted = sorted(bvals)
    cil = lin_quantile(bsorted, 0.025)
    cih = lin_quantile(bsorted, 0.975)
    bm = sum(bvals) / 2000
    bse = math.sqrt(sum((v - bm) ** 2 for v in bvals) / 1999)

    obs = abs(eq)
    if nd <= 16:
        ge = 0
        tot = 1 << nd
        for mask in range(tot):
            s = sum(dmeans[j] if ((mask >> j) & 1) else -dmeans[j] for j in range(nd))
            if abs(s / nd) >= obs - 1e-15:
                ge += 1
        pflip = ge / tot
    else:
        frng = random.Random(SEED_BASE + 100000 + 1000 * s_idx + c_idx)
        ge = 0
        for _ in range(10000):
            s = sum(dm if frng.getrandbits(1) else -dm for dm in dmeans)
            if abs(s / nd) >= obs - 1e-15:
                ge += 1
        pflip = (1 + ge) / 10001

    lmin = lmax = lsame = None
    if nd >= 2:
        tsum = sum(dmeans)
        lvals = [(tsum - dmeans[i]) / (nd - 1) for i in range(nd)]
        lmin, lmax = min(lvals), max(lvals)
        lsame = all(v > 0 for v in lvals) if eq > 0 else (all(v < 0 for v in lvals) if eq < 0 else False)

    if nd < 5:
        cls = "UNDERPOWERED"
    elif eq > 0 and cil > 0 and pflip < 0.05:
        cls = "U_SHAPED"
    elif eq < 0 and cih < 0 and pflip < 0.05:
        cls = "INVERTED_U"
    else:
        cls = "NULL"
    return {
        "n_codas": len(recs),
        "n_qualifying_dates": nd,
        "equal_date_mean": eq,
        "median_date_mean": med,
        "coda_weighted_mean": cmean,
        "n_positive_dates": npos,
        "boot_ci_low": cil,
        "boot_ci_high": cih,
        "boot_se": bse,
        "p_flip": pflip,
        "lodo_min": lmin,
        "lodo_max": lmax,
        "lodo_same_sign": lsame,
        "classification": cls,
        "per_n": per_n,
    }


def meta_dl_hk(items: list[tuple[str, float, float]]) -> dict[str, Any]:
    k = len(items)
    ws = [1.0 / (se * se) for _, _, se in items]
    sw = sum(ws)
    sw2 = sum(w * w for w in ws)
    mfe = sum(w * b for (_, b, _), w in zip(items, ws)) / sw
    q = sum(w * ((b - mfe) ** 2) for (_, b, _), w in zip(items, ws))
    df = k - 1
    i2 = max(0.0, (q - df) / q) * 100.0 if q > 0.0 else 0.0
    cden = sw - sw2 / sw
    t2 = max(0.0, (q - df) / cden) if cden > 0.0 else 0.0
    wre = [1.0 / (se * se + t2) for _, _, se in items]
    swre = sum(wre)
    mre = sum(w * b for (_, b, _), w in zip(items, wre)) / swre
    sere = math.sqrt(1.0 / swre)
    qhk = sum(w * ((b - mre) ** 2) for (_, b, _), w in zip(items, wre)) / df
    sehk = sere * math.sqrt(max(1.0, qhk))
    tcrit = student_t_q975(df)
    thk = mre / sehk
    phk = student_t_cdf_prob_two_sided(thk, df)
    return {
        "k": k,
        "fe_mean": mfe,
        "cochran_q": q,
        "i2_pct": i2,
        "tau2": t2,
        "re_mean": mre,
        "re_se": sere,
        "re_ci_low": mre - Z95 * sere,
        "re_ci_high": mre + Z95 * sere,
        "re_p": math.erfc(abs(mre / sere) / math.sqrt(2.0)),
        "q_hk": qhk,
        "se_hk": sehk,
        "t_crit_95": tcrit,
        "hk_ci_low": mre - tcrit * sehk,
        "hk_ci_high": mre + tcrit * sehk,
        "hk_t": thk,
        "hk_p": phk,
    }


def verify_cohort(label: str, got: dict[str, Any], exp: dict[str, Any]) -> None:
    assert got["n_codas"] == exp["n_codas"], f"{label} n_codas"
    assert got["n_qualifying_dates"] == exp["n_qualifying_dates"], f"{label} n_qualifying_dates"
    assert got["classification"] == exp["classification"], f"{label} cls"
    for field in ("equal_date_mean", "median_date_mean", "coda_weighted_mean", "boot_ci_low", "boot_ci_high", "boot_se", "p_flip", "lodo_min", "lodo_max"):
        if field in exp:
            close_check(f"{label}.{field}", got.get(field), exp.get(field))
    for nstr, pn_exp in exp["per_n"].items():
        pn_got = got["per_n"][nstr]
        assert pn_got["count"] == pn_exp["count"]
        close_check(f"{label}.per_n[{nstr}].coda_mean", pn_got["coda_mean"], pn_exp["coda_mean"])
        close_check(f"{label}.per_n[{nstr}].equal_date_mean", pn_got["equal_date_mean"], pn_exp["equal_date_mean"])


def verify_meta(label: str, got: dict[str, Any], exp: dict[str, Any]) -> None:
    assert got["k"] == exp["k"], f"{label}.k"
    for field in ("fe_mean", "cochran_q", "i2_pct", "tau2", "re_mean", "re_se", "re_ci_low", "re_ci_high", "re_p", "q_hk", "se_hk", "t_crit_95", "hk_ci_low", "hk_ci_high", "hk_t", "hk_p"):
        close_check(f"{label}.{field}", got[field], exp[field], tol=1e-7 if field in ("t_crit_95", "hk_ci_low", "hk_ci_high", "hk_p") else 1e-9)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=pathlib.Path, default=default_data_dir())
    parser.add_argument("--pairs-csv", type=pathlib.Path, default=pathlib.Path(__file__).resolve().parents[2] / "tools" / "coda-pairs.csv")
    parser.add_argument("--results", type=pathlib.Path, default=pathlib.Path(__file__).resolve().parent / "results.json")
    args = parser.parse_args()

    res = json.loads(args.results.read_text(encoding="utf-8"))

    # Verify SHA-256 digests
    rel_map = {
        "S02": args.data_dir / "S02" / "pacific_coda_data.csv",
        "S782M": args.data_dir / "S782M" / "data_MedSpermWhales_AnalysedCodas.csv",
        "S01": args.data_dir / "S01" / "DominicaCodas.csv",
        "S03": args.data_dir / "S03" / "codasp.galapagos.20260423.csv",
        "S19A": args.data_dir / "S19A" / "dswp-2014-2016-retagged-maor-2025.csv",
    }
    for sid, p in rel_map.items():
        d = sha256_digest(p)
        assert d == PINNED_HASHES[sid] == res["checksums"][sid], f"Hash mismatch {sid}"
    pairs_sha, pairs_by_tbl = read_pairs(args.pairs_csv)
    assert pairs_sha == PINNED_HASHES["coda_pairs_csv"] == res["checksums"]["coda_pairs_csv"]

    records, s19_both_recs, counts = parse_all(args.data_dir, pairs_by_tbl)
    assert counts["S02"] == res["dataset_stats"]["S02"]["retained_unique"]
    assert counts["S02_coarse"] == res["dataset_stats"]["S02"]["coarse_step_rows_retained"]
    assert counts["S782M"] == res["dataset_stats"]["S782M"]["retained_unique"]
    assert counts["S782M_t3340"] == res["dataset_stats"]["S782M"]["excluded"]["t3340_second"]
    assert counts["S01"] == res["dataset_stats"]["S01"]["retained_unique"]
    assert counts["S03"] == res["dataset_stats"]["S03"]["retained_unique"]
    assert counts["S19A"] == res["dataset_stats"]["S19A"]["retained_unique"]
    assert counts["S19A_drop_both"] == res["dataset_stats"]["S19A"]["retained_unique_drop_both"]

    ep_map = {"full": 2, "interior": 3}
    spec_indices = {
        ("primary", "full"): 0, ("primary", "interior"): 1,
        ("s02_fine_grid", "full"): 2, ("s02_fine_grid", "interior"): 3,
        ("s02_post1993", "full"): 4, ("s02_post1993", "interior"): 5,
        ("s02_reg_omit_2000_04_09", "full"): 6, ("s02_reg_omit_2000_04_09", "interior"): 7,
        ("regular_only", "full"): 8, ("regular_only", "interior"): 9,
        ("non_regular_only", "full"): 10, ("non_regular_only", "interior"): 11,
        ("n_ge_6", "full"): 12, ("n_ge_6", "interior"): 13,
        ("s19a_focal_drop_both", "full"): 14, ("s19a_focal_drop_both", "interior"): 15,
    }

    prim_cohorts = {"full": {}, "interior": {}}
    for ep, ep_idx in ep_map.items():
        s_idx = spec_indices[("primary", ep)]
        items = []
        for c_idx, cname in enumerate(COHORT_ORDER):
            got = compute_cohort(records[cname], ep_idx, c_idx, s_idx)
            verify_cohort(f"primary.{ep}.{cname}", got, res["primary"][ep]["cohorts"][cname])
            prim_cohorts[ep][cname] = got
            if c_idx < 12 and got["n_qualifying_dates"] >= 2 and got["boot_se"] > 0:
                items.append((cname, got["equal_date_mean"], got["boot_se"]))
        meta = meta_dl_hk(items)
        verify_meta(f"primary.{ep}.meta", meta, res["primary"][ep]["rollup_12"]["meta"])

        # Grouped HK (K=6, K=4)
        for gk, gfn in [("k6_s02_pooled", lambda n: "S02" if n.startswith("S02_") else n), ("k4_catalogue_pooled", lambda n: n.split("_", 1)[0])]:
            bkt = collections.defaultdict(list)
            for n, b, s in items:
                bkt[gfn(n)].append((n, b, s))
            gitems = []
            for gn in sorted(bkt):
                ms = bkt[gn]
                if len(ms) == 1:
                    gitems.append((gn, ms[0][1], ms[0][2]))
                else:
                    sub = meta_dl_hk(ms)
                    gitems.append((gn, sub["re_mean"], sub["re_se"]))
            verify_meta(f"primary.{ep}.{gk}", meta_dl_hk(gitems), res["primary"][ep]["rollup_12"]["grouped_hk"][gk])

        # LOCO
        for idx, (omit, _, _) in enumerate(items):
            sub = meta_dl_hk([it for j, it in enumerate(items) if j != idx])
            exp_l = res["primary"][ep]["rollup_12"]["loco"][omit]
            for fld in ("re_mean", "re_ci_low", "re_ci_high", "re_p", "hk_ci_low", "hk_ci_high", "hk_p", "cochran_q", "i2_pct", "tau2"):
                close_check(f"primary.{ep}.loco[{omit}].{fld}", sub[fld], exp_l[fld], tol=1e-7 if "hk" in fld else 1e-9)

    # Sensitivities
    for ep, ep_idx in ep_map.items():
        # s02_fine_grid & s02_post1993
        for sname, pred in [("s02_fine_grid", lambda r: not r[4]), ("s02_post1993", lambda r: r[0] >= "1994-01-01")]:
            s_idx = spec_indices[(sname, ep)]
            cdict = dict(prim_cohorts[ep])
            for c_idx, cname in enumerate(COHORT_ORDER[:7]):
                got = compute_cohort([r for r in records[cname] if pred(r)], ep_idx, c_idx, s_idx)
                verify_cohort(f"{sname}.{ep}.{cname}", got, res["sensitivities"][sname][ep]["cohorts"][cname])
                cdict[cname] = got
            items = [(cn, cdict[cn]["equal_date_mean"], cdict[cn]["boot_se"]) for cn in COHORT_ORDER[:12] if cdict[cn]["n_qualifying_dates"] >= 2 and cdict[cn]["boot_se"] > 0]
            verify_meta(f"{sname}.{ep}.meta", meta_dl_hk(items), res["sensitivities"][sname][ep]["rollup_12"]["meta"])

        # s02_reg_omit_2000_04_09
        s_idx = spec_indices[("s02_reg_omit_2000_04_09", ep)]
        cdict = dict(prim_cohorts[ep])
        got_reg = compute_cohort([r for r in records["S02_REG"] if r[0] != "2000-04-09"], ep_idx, 0, s_idx)
        verify_cohort(f"s02_reg_omit.{ep}.S02_REG", got_reg, res["sensitivities"]["s02_reg_omit_2000_04_09"][ep]["S02_REG"])
        cdict["S02_REG"] = got_reg
        items = [(cn, cdict[cn]["equal_date_mean"], cdict[cn]["boot_se"]) for cn in COHORT_ORDER[:12]]
        verify_meta(f"s02_reg_omit.{ep}.meta", meta_dl_hk(items), res["sensitivities"]["s02_reg_omit_2000_04_09"][ep]["rollup_12"]["meta"])

        # regular_only, non_regular_only, n_ge_6
        for sname, pred in [("regular_only", lambda r: not r[5]), ("non_regular_only", lambda r: r[5]), ("n_ge_6", lambda r: r[1] >= 6)]:
            s_idx = spec_indices[(sname, ep)]
            items = []
            for c_idx, cname in enumerate(COHORT_ORDER):
                got = compute_cohort([r for r in records[cname] if pred(r)], ep_idx, c_idx, s_idx)
                verify_cohort(f"{sname}.{ep}.{cname}", got, res["sensitivities"][sname][ep]["cohorts"][cname])
                if c_idx < 12 and got["n_qualifying_dates"] >= 2 and got["boot_se"] and got["boot_se"] > 0:
                    items.append((cname, got["equal_date_mean"], got["boot_se"]))
            verify_meta(f"{sname}.{ep}.meta", meta_dl_hk(items), res["sensitivities"][sname][ep]["rollup_12"]["meta"])

        # s19a_focal_drop_both
        s_idx = spec_indices[("s19a_focal_drop_both", ep)]
        got_b = compute_cohort(s19_both_recs, ep_idx, 12, s_idx)
        verify_cohort(f"s19a_drop_both.{ep}", got_b, res["sensitivities"]["s19a_focal_drop_both"][ep])

    # Verdict verification
    u_ok = all(res["gate_checks"]["u_shaped"][ep]["all_passed"] for ep in ("full", "interior"))
    inv_ok = all(res["gate_checks"]["inverted_u"][ep]["all_passed"] for ep in ("full", "interior"))
    exp_verdict = "CONSISTENT_CURVATURE" if (u_ok or inv_ok) else "HETEROGENEOUS_OR_TERMINAL_ONLY_OR_NULL"
    assert res["verdict"] == exp_verdict
    print(f"CHECK PASS: 5 CSVs + coda-pairs verified, all 13 cohorts x full/interior + 7 sensitivities + LOCO + HK matched (<1e-7); verdict={exp_verdict}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
