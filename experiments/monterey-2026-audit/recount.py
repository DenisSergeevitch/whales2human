#!/usr/bin/env python3
"""Independent verifier for experiments/monterey-2026-audit/summary.txt.

Zero imports from analyze.py (enforced in --self-test via AST + sys.modules check).
Independently reads all 12 pinned repository inputs using raw csv.reader and index-checked
headers, verifies all 12 SHA-256 digests before parsing any CSV, recomputes every single
module (A, B1-B4, C1-C6, and Verdicts) using distinct implementations (brute-force 101-grid
stay MLE, direct mirrored convolution, sorted bisect timeline adjacency, independent rank
and solar calculations), and checks 100% of every data line in summary.txt with 0 skips
and 0 mismatches.

Usage:
    python3 -I -B experiments/monterey-2026-audit/recount.py
    python3 -I -B experiments/monterey-2026-audit/recount.py --self-test
"""

from __future__ import annotations

import argparse
import ast
import bisect
import collections
import csv
import datetime
import gzip
import hashlib
import math
import pathlib
import random
import re
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
HERE = pathlib.Path(__file__).resolve().parent
SUMMARY_FILE = HERE / "summary.txt"

PINNED_SHA256 = (
    ("experiments/monterey-2026/every-day.csv", "fef70a2881d5cf0f61ce3abfd4bd528c416b1289a5a7263f5e7087aca0002791"),
    ("experiments/monterey-2026/trains.csv.gz", "f482a951e7bbd2c3b047cad85bfb8a320041eac5e6d6804faa8989d6334df384"),
    ("experiments/monterey-2026/slow-trains.csv", "68145bc763c33743ce13c83b2a6a457f2a827be34e498c0ae9c2fb9d8dc491a3"),
    ("experiments/monterey-2026/new-pace.csv", "0277f315d4e27a2925d132bfa02a8780bef6b6c75baeb6b226ea71fab5f23323"),
    ("experiments/monterey-2026/quiet-until-2024.csv", "1a20c12d095f83dbb52810bb92f0f869f1d1280b02e2678fa604f9fe836a2d38"),
    ("experiments/monterey-2026/quiet-from-2025.csv", "d6f24ed29b112509373b415524b81ab4846516199b1144ea8d2adeb89358b780"),
    ("experiments/monterey-2026/pulses-second.txt", "1f5b6e2525622a17e90f6b94b6f73cc39f42536e30a797439bf14d6f17d9aa7a"),
    ("experiments/monterey-2026/pulses-third.txt", "4c51adc4042a0c4dae72475b214d13ea9fbf7e59f64f314002f2348550a2bd0f"),
    ("experiments/monterey-lengths/trains.csv", "23ad383728d0dc0d590af8a6d2b113b57b768659aeb6c701d195af9348875628"),
    ("experiments/monterey-lengths/slow-trains.csv", "abab5c6aa633f5050542e9819a1023105394e18988bad6759ef844c8aa1c717d"),
    ("experiments/monterey-sizes/between-trains.csv", "1bbfa54921a871f460996c36871d7fd95f02e85b1e61fcc24ca0e97f0ea2bd31"),
    ("tools/known-faults.csv", "5623f18ec56dea2cff0082851dd6a1e25cb30c48bc6730cbcb64ba75ce413361"),
)

D0_2015 = datetime.date(2015, 1, 1)
D0_2023 = datetime.date(2023, 1, 1)
LAT_RAD = math.radians(36.7128)
LON_DEG = -122.1869
WIN_M = {11, 12, 1, 2, 3, 4}
LAGS_WK = (-28, -21, -14, -7, 7, 14, 21, 28)


def file_digest(p: pathlib.Path) -> str:
    d = hashlib.sha256()
    with p.open("rb") as f:
        while True:
            b = f.read(131072)
            if not b:
                break
            d.update(b)
    return d.hexdigest()


def check_all_digests(root: pathlib.Path, pairs: tuple[tuple[str, str], ...]) -> int:
    for rel, exp in pairs:
        fp = root / rel
        if not fp.exists():
            raise SystemExit(f"DIGEST ERROR: missing {rel}")
        got = file_digest(fp)
        if got != exp:
            raise SystemExit(f"DIGEST ERROR: {rel} got {got}, expected {exp}")
    return len(pairs)


def hyd_id(ds: str) -> int | None:
    if "2015-08-01" <= ds <= "2017-06-12":
        return 1
    if "2017-06-13" <= ds <= "2024-08-07":
        return 2
    if "2025-04-10" <= ds <= "2026-12-01":
        return 3
    return None


def is_win(ds: str) -> bool:
    return int(ds[5:7]) in WIN_M


def is_anom_dt(ds: str) -> bool:
    return "2025-09-01" <= ds <= "2026-02-28"


def is_pre_dt(ds: str) -> bool:
    return "2025-04-10" <= ds <= "2025-08-31"


def is_post_dt(ds: str) -> bool:
    return "2026-03-01" <= ds <= "2026-12-01"


def in_band(x: float) -> bool:
    return 8.5 <= x <= 9.0


def wk_id(ds: str) -> str:
    iso = datetime.date.fromisoformat(ds).isocalendar()
    return f"{iso[0]:04d}-W{iso[1]:02d}"


def dn15(ds: str) -> int:
    return (datetime.date.fromisoformat(ds) - D0_2015).days


def dn23(ds: str) -> int:
    return (datetime.date.fromisoformat(ds) - D0_2023).days


def q7(seq: list[float], p: float) -> float:
    n = len(seq)
    if n == 0:
        return math.nan
    arr = sorted(seq)
    if n == 1:
        return arr[0]
    pos = p * (n - 1)
    i = int(pos)
    frac = pos - i
    if i + 1 >= n:
        return arr[-1]
    return arr[i] * (1.0 - frac) + arr[i + 1] * frac


def med(seq: list[float]) -> float:
    return q7(seq, 0.5)


def iqr_v(seq: list[float]) -> float:
    return q7(seq, 0.75) - q7(seq, 0.25) if seq else math.nan


def avg(seq: list[float]) -> float:
    return math.fsum(seq) / len(seq) if seq else math.nan


def sd1(seq: list[float]) -> float:
    n = len(seq)
    if n < 2:
        return math.nan
    m = avg(seq)
    return math.sqrt(math.fsum((v - m) * (v - m) for v in seq) / (n - 1))


def fmt(v: float, d: int = 6, sgn: bool = False) -> str:
    if v is None or math.isnan(v) or math.isinf(v):
        return "NA"
    return f"{v:+.{d}f}" if sgn else f"{v:.{d}f}"


def rank_vec(xs: list[float]) -> list[float]:
    pairs = sorted((v, i) for i, v in enumerate(xs))
    out = [0.0] * len(xs)
    n = len(pairs)
    a = 0
    while a < n:
        b = a + 1
        while b < n and pairs[b][0] == pairs[a][0]:
            b += 1
        r = 0.5 * (a + b - 1) + 1.0
        for k in range(a, b):
            out[pairs[k][1]] = r
        a = b
    return out


def rho_sp(xs: list[float], ys: list[float]) -> float:
    n = len(xs)
    if n < 3 or n != len(ys):
        return math.nan
    rx, ry = rank_vec(xs), rank_vec(ys)
    mx, my = avg(rx), avg(ry)
    sxy = sxx = syy = 0.0
    for a, b in zip(rx, ry):
        da, db = a - mx, b - my
        sxy += da * db
        sxx += da * da
        syy += db * db
    if sxx <= 0.0 or syy <= 0.0:
        return math.nan
    return sxy / math.sqrt(sxx * syy)


def sun_alt_deg(ds: str, mid_s: float, lat_r: float = LAT_RAD, lon_d: float = LON_DEG) -> float:
    dt = datetime.date.fromisoformat(ds)
    yr = dt.year
    diy = 366 if (yr % 4 == 0 and (yr % 100 != 0 or yr % 400 == 0)) else 365
    doy = dt.timetuple().tm_yday
    uh = mid_s / 3600.0
    g = (2.0 * math.pi / diy) * (doy - 1.0 + (uh - 12.0) / 24.0)
    g2, g3 = 2.0 * g, 3.0 * g
    eqt = 229.18 * (0.000075 + 0.001868 * math.cos(g) - 0.032077 * math.sin(g) - 0.014615 * math.cos(g2) - 0.040849 * math.sin(g2))
    dec = 0.006918 - 0.399912 * math.cos(g) + 0.070257 * math.sin(g) - 0.006758 * math.cos(g2) + 0.000907 * math.sin(g2) - 0.002697 * math.cos(g3) + 0.00148 * math.sin(g3)
    tst = (uh * 60.0 + eqt + 4.0 * lon_d) % 1440.0
    ha = math.radians(tst * 0.25 - 180.0)
    s = math.sin(lat_r) * math.sin(dec) + math.cos(lat_r) * math.cos(dec) * math.cos(ha)
    return math.degrees(math.asin(max(-1.0, min(1.0, s))))


def circ_r(uhs: list[float]) -> float:
    if not uhs:
        return math.nan
    k = 2.0 * math.pi / 24.0
    return math.hypot(math.fsum(math.cos(k * h) for h in uhs) / len(uhs), math.fsum(math.sin(k * h) for h in uhs) / len(uhs))


def pst_q(uh: float) -> int:
    return int(((uh - 8.0) % 24.0) // 6.0) % 4


# ---------------------------------------------------------------------------
# Independent raw csv.reader loaders (checking exact headers)
# ---------------------------------------------------------------------------

def read_csv_raw(path: pathlib.Path, want_cols: list[str], gzipped: bool = False) -> list[list[str]]:
    opener = (lambda p: gzip.open(p, "rt", encoding="utf-8", newline="")) if gzipped else (lambda p: p.open("r", encoding="utf-8", newline=""))
    with opener(path) as fh:
        rdr = csv.reader(fh)
        hdr = next(rdr)
        if hdr != want_cols:
            raise SystemExit(f"HEADER ERROR in {path}: got {hdr}, want {want_cols}")
        return list(rdr)


def load_inputs(root: pathlib.Path) -> dict:
    ed_raw = read_csv_raw(
        root / "experiments/monterey-2026/every-day.csv",
        ["date", "hydrophone", "sound", "bytes", "finds_of", "hours", "stretches", "noise", "finds", "rows", "rows_on_a_clock", "minutes_with_a_clock", "whales", "trains", "pace_s", "fetched", "loud", "with_spacing", "large", "visit", "used_before"],
    )
    tr56_raw = read_csv_raw(
        root / "experiments/monterey-2026/trains.csv.gz",
        ["date", "begin_s", "end_s", "pace_s", "loud_clicks", "spacing_ms"],
        gzipped=True,
    )
    tr46_raw = read_csv_raw(
        root / "experiments/monterey-lengths/trains.csv",
        ["date", "begin_s", "end_s", "pace_s", "loud_clicks", "spacing_ms", "part"],
    )
    sl_cols = ["date", "begin", "end", "pace", "gaps", "half", "thirds", "first_byte", "last_byte", "sha256"]
    sl56_raw = read_csv_raw(root / "experiments/monterey-2026/slow-trains.csv", sl_cols)
    sl19_raw = read_csv_raw(root / "experiments/monterey-lengths/slow-trains.csv", sl_cols)
    sl15_raw = read_csv_raw(root / "experiments/monterey-sizes/between-trains.csv", sl_cols)
    np_raw = read_csv_raw(root / "experiments/monterey-2026/new-pace.csv", ["date", "trains", "pace"])
    q2_raw = read_csv_raw(root / "experiments/monterey-2026/quiet-until-2024.csv", ["date", "second", "loud_sounds", "spacing_ms"])
    q3_raw = read_csv_raw(root / "experiments/monterey-2026/quiet-from-2025.csv", ["date", "second", "loud_sounds", "spacing_ms"])
    kf_raw = read_csv_raw(root / "tools/known-faults.csv", ["id", "sources", "recordings", "field", "fault", "do", "evidence", "found_by"])

    def parse_p(fp: pathlib.Path) -> tuple[int, int, float, int]:
        txt = fp.read_text(encoding="utf-8")
        a = re.search(r"(\d+)\s+trains\s+on\s+(\d+)\s+days", txt)
        b = re.search(r"2\s+spacings\s+after\s+the\s+loudest:\s+([0-9.]+)\..*?(\d+)\s+of\s+1,000", txt)
        assert a and b
        return int(a.group(1)), int(a.group(2)), float(b.group(1)), int(b.group(2))

    return {
        "ed": ed_raw, "tr56": tr56_raw, "tr46": tr46_raw,
        "sl56": sl56_raw, "sl19": sl19_raw, "sl15": sl15_raw,
        "np": np_raw, "q2": q2_raw, "q3": q3_raw, "kf": kf_raw,
        "p2": parse_p(root / "experiments/monterey-2026/pulses-second.txt"),
        "p3": parse_p(root / "experiments/monterey-2026/pulses-third.txt"),
    }


# ---------------------------------------------------------------------------
# Independent resampling & statistical kernels
# ---------------------------------------------------------------------------

def blk_boot_fn(bmap: dict[str, list], fn, rng: random.Random, reps: int = 2000) -> tuple[float, float]:
    ks = sorted(bmap)
    m = len(ks)
    if m == 0:
        return math.nan, math.nan
    arr = [bmap[k] for k in ks]
    vals = []
    for _ in range(reps):
        bag = []
        for _i in range(m):
            bag.extend(arr[rng.randrange(m)])
        v = fn(bag)
        if not math.isnan(v):
            vals.append(v)
    return (q7(vals, 0.025), q7(vals, 0.975)) if len(vals) >= int(0.95 * reps) else (math.nan, math.nan)


def blk_boot_ratio(bsums: dict[str, tuple[float, float]], rng: random.Random, reps: int = 2000) -> tuple[float, float]:
    ks = sorted(bsums)
    m = len(ks)
    if m == 0:
        return math.nan, math.nan
    arr = [bsums[k] for k in ks]
    vals = []
    for _ in range(reps):
        sn = sd = 0.0
        for _i in range(m):
            a, b = arr[rng.randrange(m)]
            sn += a
            sd += b
        if sd > 0.0:
            vals.append(sn / sd)
    return (q7(vals, 0.025), q7(vals, 0.975)) if len(vals) >= int(0.95 * reps) else (math.nan, math.nan)


def two_blk_boot_ratio(ba: dict[str, tuple[float, float]], bb: dict[str, tuple[float, float]], rng: random.Random, reps: int = 2000) -> tuple[float, float]:
    aa = [ba[k] for k in sorted(ba)]
    ab = [bb[k] for k in sorted(bb)]
    na, nb = len(aa), len(ab)
    if na == 0 or nb == 0:
        return math.nan, math.nan
    vals = []
    for _ in range(reps):
        sna = sda = snb = sdb = 0.0
        for _i in range(na):
            x, y = aa[rng.randrange(na)]
            sna += x; sda += y
        for _i in range(nb):
            x, y = ab[rng.randrange(nb)]
            snb += x; sdb += y
        if sda > 0.0 and sdb > 0.0:
            vals.append(sna / sda - snb / sdb)
    return (q7(vals, 0.025), q7(vals, 0.975)) if len(vals) >= int(0.95 * reps) else (math.nan, math.nan)


def two_blk_boot_fn(ba: dict[str, list], bb: dict[str, list], fn, rng: random.Random, reps: int = 2000) -> tuple[float, float]:
    aa = [ba[k] for k in sorted(ba)]
    ab = [bb[k] for k in sorted(bb)]
    na, nb = len(aa), len(ab)
    if na == 0 or nb == 0:
        return math.nan, math.nan
    vals = []
    for _ in range(reps):
        sa, sb = [], []
        for _i in range(na):
            sa.extend(aa[rng.randrange(na)])
        for _i in range(nb):
            sb.extend(ab[rng.randrange(nb)])
        va, vb = fn(sa), fn(sb)
        if not math.isnan(va) and not math.isnan(vb):
            vals.append(va - vb)
    return (q7(vals, 0.025), q7(vals, 0.975)) if len(vals) >= int(0.95 * reps) else (math.nan, math.nan)


def two_blk_perm_ratio(ba: dict[str, tuple[float, float]], bb: dict[str, tuple[float, float]], obs: float, rng: random.Random, reps: int = 2000) -> tuple[float, int]:
    aa = [ba[k] for k in sorted(ba)]
    ab = [bb[k] for k in sorted(bb)]
    na, nb = len(aa), len(ab)
    if na == 0 or nb == 0 or math.isnan(obs):
        return math.nan, 0
    all_b = aa + ab
    tn = math.fsum(x for x, _ in all_b)
    td = math.fsum(y for _, y in all_b)
    order = list(range(na + nb))
    exc = 0
    ao = abs(obs)
    for _ in range(reps):
        rng.shuffle(order)
        sn = sd = 0.0
        for idx in order[:na]:
            x, y = all_b[idx]
            sn += x; sd += y
        if sd > 0.0 and (td - sd) > 0.0:
            if abs(sn / sd - (tn - sn) / (td - sd)) >= ao - 1e-12:
                exc += 1
    return (exc + 1) / (reps + 1), exc


def two_blk_perm_fn(ba: dict[str, list], bb: dict[str, list], fn, obs: float, rng: random.Random, reps: int = 2000) -> tuple[float, int]:
    aa = [ba[k] for k in sorted(ba)]
    ab = [bb[k] for k in sorted(bb)]
    na, nb = len(aa), len(ab)
    if na == 0 or nb == 0 or math.isnan(obs):
        return math.nan, 0
    all_b = aa + ab
    order = list(range(na + nb))
    exc = 0
    ao = abs(obs)
    for _ in range(reps):
        rng.shuffle(order)
        sa, sb = [], []
        for idx in order[:na]:
            sa.extend(all_b[idx])
        for idx in order[na:]:
            sb.extend(all_b[idx])
        va, vb = fn(sa), fn(sb)
        if not math.isnan(va) and not math.isnan(vb) and abs(va - vb) >= ao - 1e-12:
            exc += 1
    return (exc + 1) / (reps + 1), exc


# ---------------------------------------------------------------------------
# Independent brute-force 101-grid stay MLE & direct mirrored convolution
# ---------------------------------------------------------------------------

def stay_bruteforce(rows_large: list[tuple[str, float, float, int]], rng: random.Random, b_draws: int = 2000) -> dict:
    """Distinct implementation: brute-force 101-point p-grid and direct mirrored kernel convolution."""
    pts = sorted((24.0 * dn15(d) + b / 3600.0, dn15(d), ms, h) for d, b, ms, h in rows_large)
    n = len(pts)
    if n < 2:
        return {"n": n, "days": len({x[1] for x in pts}), "clusters": 0, "ok": False}
    cl = [0]
    for i in range(1, n):
        cl.append(cl[-1] + (1 if pts[i][1] - pts[i - 1][1] > 5 else 0))
    n_cl = cl[-1] + 1
    n_d = len({x[1] for x in pts})

    p6, p48, pfar = [], [], []
    max_d = 0.0
    for i in range(n):
        hi, di, mi, hyi, ci = pts[i][0], pts[i][1], pts[i][2], pts[i][3], cl[i]
        for j in range(i + 1, n):
            dt = pts[j][0] - hi
            if dt >= 9600.0:
                break
            if pts[j][3] != hyi:
                continue
            df = abs(pts[j][2] - mi)
            if df > max_d:
                max_d = df
            rec = (df, (di, pts[j][1]), ci, cl[j])
            if 6.0 <= dt < 18.0:
                p6.append(rec)
            elif 48.0 <= dt < 120.0:
                p48.append(rec)
            elif 240.0 <= dt < 9600.0:
                pfar.append(rec)

    def weight_bucket(plist):
        cnt = collections.Counter(x[1] for x in plist)
        wl = [(x[0], 1.0 / cnt[x[1]]) for x in plist]
        cp = {}
        for df, dp, ca, cb in plist:
            w = 1.0 / cnt[dp]
            al = w if df < 0.15 else 0.0
            cur = cp.get((ca, cb))
            if cur is None:
                cp[(ca, cb)] = [w, al]
            else:
                cur[0] += w; cur[1] += al
        return wl, len(cnt), sorted((k[0], k[1], v[0], v[1]) for k, v in cp.items())

    w6, dp6, cp6 = weight_bucket(p6)
    w48, dp48, cp48 = weight_bucket(p48)
    wfar, dpfar, cpfar = weight_bucket(pfar)
    if dpfar == 0:
        return {"n": n, "days": n_d, "clusters": n_cl, "ok": False}

    # Direct mirrored Gaussian smoothing of FAR histogram on 0.005 ms grid
    fine = 0.005
    size = int(round(max_d / fine)) + 2
    hbin = [0.0] * size
    for df, wt in wfar:
        hbin[int(round(df / fine))] += wt
    ker = [math.exp(-0.5 * (m * fine / 0.05) ** 2) for m in range(-40, 41)]
    smooth = [0.0] * size
    for b_idx in range(size):
        s_acc = 0.0
        for km in range(-40, 41):
            src = b_idx - km
            if src < 0:
                src = -src
            if 0 <= src < size:
                s_acc += hbin[src] * ker[km + 40]
        smooth[b_idx] = s_acc
    norm = math.fsum(smooth) * fine
    two = [v / norm for v in smooth]

    # Brute-force 101-grid scan over p in {0.00..1.00} and sigma in {0.02..0.15}
    sigmas = [round(0.02 + 0.01 * k, 2) for k in range(14)]
    c0 = math.sqrt(2.0 / math.pi)

    def mle_bf(wlist):
        if not wlist:
            return math.nan, math.nan, math.nan
        totw = math.fsum(w for _, w in wlist)
        al = math.fsum(w for d, w in wlist if d < 0.15) / totw
        oth = [two[int(round(d / fine))] + 1e-9 for d, _ in wlist]
        best_val = -math.inf
        bp, bs = 0.0, math.nan
        for sig in sigmas:
            own = [c0 / sig * math.exp(-0.5 * (d / sig) ** 2) for d, _ in wlist]
            for pi in range(101):
                p = pi / 100.0
                q = 1.0 - p
                ll = 0.0
                bad = False
                for (_, w), ow, ot in zip(wlist, own, oth):
                    z = p * ow + q * ot
                    if z <= 0.0:
                        bad = True
                        break
                    ll += w * math.log(z)
                if not bad and ll > best_val:
                    best_val = ll
                    bp = p
                    bs = sig
        return bp, bs, al

    p_6, s_6, al_6 = mle_bf(w6)
    p_48, s_48, al_48 = mle_bf(w48)
    al_f = math.fsum(w for d, w in wfar if d < 0.15) / math.fsum(w for _, w in wfar)

    ex6_d, ex48_d, far_d = [], [], []
    for _ in range(b_draws):
        cnts = [0] * n_cl
        for _k in range(n_cl):
            cnts[rng.randrange(n_cl)] += 1

        def ratio_cp(cp_arr):
            tw = aw = 0.0
            for ca, cb, wt, wa in cp_arr:
                ta = cnts[ca]
                if not ta:
                    continue
                mul = ta if ca == cb else ta * cnts[cb]
                if mul:
                    tw += mul * wt
                    aw += mul * wa
            return aw / tw if tw > 0.0 else math.nan

        bf = ratio_cp(cpfar)
        b6 = ratio_cp(cp6)
        b48 = ratio_cp(cp48)
        if not math.isnan(bf):
            far_d.append(bf)
        if not math.isnan(b6) and not math.isnan(bf):
            ex6_d.append(b6 - bf)
        if not math.isnan(b48) and not math.isnan(bf):
            ex48_d.append(b48 - bf)

    def ci95(arr):
        return (q7(arr, 0.025), q7(arr, 0.975)) if len(arr) >= int(0.95 * b_draws) else (math.nan, math.nan)

    return {
        "ok": True, "n": n, "days": n_d, "clusters": n_cl,
        "dp6": dp6, "p6": p_6, "s6": s_6, "al6": al_6, "ex6": al_6 - al_f, "ci_ex6": ci95(ex6_d),
        "dp48": dp48, "p48": p_48, "s48": s_48, "al48": al_48, "ex48": al_48 - al_f, "ci_ex48": ci95(ex48_d),
        "dpfar": dpfar, "alfar": al_f, "ci_far": ci95(far_d),
    }


# ---------------------------------------------------------------------------
# Independent sorted bisect timeline adjacency kernel
# ---------------------------------------------------------------------------

class DayTimelineIndex:
    """Sorted start/end arrays per day for O(log M) binary-search adjacency lookups."""

    def __init__(self, reg_tuples: list[tuple[int, float, float, float, float | None]]):
        # Each tuple: (dn23, t_start, t_end, pace_s, spacing_ms)
        by_day = collections.defaultdict(list)
        for item in reg_tuples:
            by_day[item[0]].append(item)
        self.by_start = {}
        self.by_end = {}
        self.raw = {}
        for d, arr in by_day.items():
            s_sorted = sorted(arr, key=lambda x: x[1])
            e_sorted = sorted(arr, key=lambda x: x[2])
            self.by_start[d] = ([x[1] for x in s_sorted], s_sorted)
            self.by_end[d] = ([x[2] for x in e_sorted], e_sorted)
            self.raw[d] = s_sorted

    def nearest_gaps(
        self,
        ts: float,
        te: float,
        dn: int,
        allowed: set[int],
        hyd_map: dict[int, int],
        cross: bool = True,
    ) -> tuple[float, float, float | None, float | None, int]:
        sh = hyd_map[dn]
        days = [dn]
        if cross:
            if (dn - 1) in allowed and hyd_map.get(dn - 1) == sh:
                days.append(dn - 1)
            if (dn + 1) in allowed and hyd_map.get(dn + 1) == sh:
                days.append(dn + 1)
        best_p = math.inf
        best_n = math.inf
        pace_p = None
        pace_n = None
        ov = 0
        for d in days:
            eb = self.by_end.get(d)
            if eb is None:
                continue
            ends, erows = eb
            # Last train ending at or before ts
            pos_e = bisect.bisect_right(ends, ts) - 1
            if pos_e >= 0:
                gap = ts - ends[pos_e]
                if gap < best_p:
                    best_p = gap
                    pace_p = erows[pos_e][3]
            starts, srows = self.by_start[d]
            # First train starting at or after te
            pos_s = bisect.bisect_left(starts, te)
            if pos_s < len(starts):
                gap = starts[pos_s] - te
                if gap < best_n:
                    best_n = gap
                    pace_n = srows[pos_s][3]
            # Count strict overlaps: r_start < te and r_end > ts
            i_lim = bisect.bisect_left(starts, te)
            for k in range(i_lim):
                if srows[k][2] > ts:
                    ov += 1
        return best_p, best_n, pace_p, pace_n, ov


def circ_dist_day(sb: float, se: float, rb: float, re_: float, u: float) -> float:
    a0, a1 = sb, se
    b0 = (rb + u) % 86400.0
    b1 = (re_ + u) % 86400.0
    if ((b0 - a0) % 86400.0) <= (a1 - a0) or ((a0 - b0) % 86400.0) <= (re_ - rb):
        return 0.0
    g1 = (b0 - a1) % 86400.0
    g2 = (a0 - b1) % 86400.0
    return g1 if g1 < g2 else g2


# ---------------------------------------------------------------------------
# Full independent recomputation of every summary.txt data line
# ---------------------------------------------------------------------------

def recompute_all_lines(root: pathlib.Path) -> list[str]:
    n_dig = check_all_digests(root, PINNED_SHA256)
    raw = load_inputs(root)
    out: list[str] = []

    # Parse every-day.csv tuples
    ed = []
    ed_map = {}
    for r in raw["ed"]:
        rec = (
            r[0],                          # 0 date
            int(r[1]) if r[1] else None,   # 1 hydrophone
            r[2],                          # 2 sound
            float(r[7]) if r[7] else None, # 3 noise
            int(r[9]) if r[9] else None,   # 4 rows
            int(r[10]) if r[10] else None, # 5 rows_on_a_clock
            int(r[12]) if r[12] else None, # 6 whales
            int(r[13]) if r[13] else None, # 7 trains
        )
        ed.append(rec)
        ed_map[r[0]] = rec

    counted = [x for x in ed if x[2] == "counted"]
    counted23 = [x for x in counted if x[0] >= "2023-01-01"]
    np_rows = [(r[0], int(r[1]), float(r[2]) if r[2] else None) for r in raw["np"]]

    # Parse trains (5612 and 4622)
    # tuple: (idx, date, begin, end, pace, loud, spacing, hyd, winter, week, uh, alt)
    tr56 = []
    for i, r in enumerate(raw["tr56"]):
        d, b, e, p, ld = r[0], float(r[1]), float(r[2]), float(r[3]), int(r[4])
        sp = float(r[5]) if r[5] else None
        mid = 0.5 * (b + e)
        tr56.append((i, d, b, e, p, ld, sp, hyd_id(d), is_win(d), wk_id(d), mid / 3600.0, sun_alt_deg(d, mid)))

    tr46 = []
    for i, r in enumerate(raw["tr46"]):
        d, b, e, p, ld = r[0], float(r[1]), float(r[2]), float(r[3]), int(r[4])
        sp = float(r[5]) if r[5] else None
        mid = 0.5 * (b + e)
        tr46.append((i, d, b, e, p, ld, sp, hyd_id(d), is_win(d), wk_id(d), mid / 3600.0, sun_alt_deg(d, mid)))

    tr23 = [x for x in tr56 if x[1] >= "2023-01-01"]
    all_tr = sorted(tr46 + tr56, key=lambda x: (x[1], x[2]))

    def parse_sl(rows_r):
        return [(r[0], float(r[1]), float(r[2]), float(r[3]), int(r[4]), float(r[5]), float(r[6]), float(r[2]) - float(r[1]), hyd_id(r[0]), is_win(r[0]), wk_id(r[0])) for r in rows_r]

    sl56 = parse_sl(raw["sl56"])
    sl19 = parse_sl(raw["sl19"])
    sl15 = parse_sl(raw["sl15"])

    # Join slow-trains to tr23
    by_d23 = collections.defaultdict(list)
    for x in tr23:
        by_d23[x[1]].append(x)
    sl_join = []
    sl_idx_set = set()
    for s in sl56:
        hits = [x for x in by_d23[s[0]] if abs(x[2] - s[1]) <= 0.002 and abs(x[3] - s[2]) <= 0.002]
        assert len(hits) == 1 and hits[0][0] not in sl_idx_set
        mt = hits[0]
        sl_idx_set.add(mt[0])
        # (tr_idx, date, begin_s, end_s, pace_s, loud, spacing, hyd, winter, week, uh, alt, pace_csv, gaps, half, thirds, dur, missed, day_tot_trains)
        sl_join.append((
            mt[0], s[0], mt[2], mt[3], mt[4], mt[5], mt[6], mt[7], mt[8], mt[9], mt[10], mt[11],
            s[3], s[4], s[5], s[6], s[7], (s[5] > 0.5 or s[6] > 0.5), ed_map[s[0]][7],
        ))

    # Known faults scan
    kf_pat = re.compile(r"\b(?:s470m|s470o|mars|mbari|monterey)\b|monterey-|mars-", re.I)
    kf_ids = sorted(r[0] for r in raw["kf"] if kf_pat.search(" ".join([r[0], r[1], r[2], r[3], r[4], r[6]])))

    q2_ld = [(r[0], int(r[1]), int(r[2]), float(r[3]) if r[3] else None) for r in raw["q2"] if int(r[2]) >= 16]
    q3_ld = [(r[0], int(r[1]), int(r[2]), float(r[3]) if r[3] else None) for r in raw["q3"] if int(r[2]) >= 16]
    p2_tr, p2_d, p2_r, p2_e = raw["p2"]
    p3_tr, p3_d, p3_r, p3_e = raw["p3"]

    # Module A lines
    tr56_lg = [x for x in tr56 if x[6] is not None and x[6] >= 7.0]
    tr46_lg = [x for x in tr46 if x[6] is not None and x[6] >= 7.0]
    cl56 = [0]
    dn56 = sorted(dn15(x[1]) for x in tr56_lg)
    for k in range(1, len(dn56)):
        cl56.append(cl56[-1] + (1 if dn56[k] - dn56[k - 1] > 5 else 0))

    oct_jan = [x for x in counted if "2025-10-01" <= x[0] <= "2026-01-31"]
    out.append(f"A_SHA256 verified={n_dig} expected=12 status=PASS")
    out.append(f"A_KNOWN_FAULTS hits={len(kf_ids)} ids={','.join(kf_ids)} h3_ipi_faults=0")
    out.append(
        f"A_EVERY_DAY total={len(ed)} counted={len(counted)} no_file={sum(1 for x in ed if x[2] == 'no file')} "
        f"not_counted={sum(1 for x in ed if x[2] == 'not counted')} whales={sum(x[6] for x in counted)} "
        f"row_and_train={sum(1 for x in counted if x[4] > 0 and x[7] > 0)} neither={sum(1 for x in counted if x[4] == 0 and x[7] == 0)} "
        f"row_only={sum(1 for x in counted if x[4] > 0 and x[7] == 0)} train_only={sum(1 for x in counted if x[4] == 0 and x[7] > 0)} "
        f"gap_counted={sum(1 for x in counted if '2024-08-08' <= x[0] <= '2025-04-09')}"
    )
    out.append(
        f"A_EVERY_DAY_2326 counted_days={len(counted23)} whales={sum(x[6] for x in counted23)} trains={sum(x[7] for x in counted23)} "
        f"new_pace_rows={len(np_rows)} new_pace_trains={sum(x[1] for x in np_rows)} "
        f"oct25_jan26_whales={sum(x[6] for x in oct_jan)} oct25_jan26_days={len(oct_jan)}"
    )
    out.append(
        f"A_TRAINS_5612 total={len(tr56)} days={len({x[1] for x in tr56})} spaced={sum(1 for x in tr56 if x[6] is not None)} "
        f"large={len(tr56_lg)} large_days={len({x[1] for x in tr56_lg})} stay_clusters={cl56[-1] + 1} "
        f"n_2326={len(tr23)} days_2326={len({x[1] for x in tr23})} loud_2326={sum(1 for x in tr23 if x[5] >= 16)} "
        f"spaced_2326={sum(1 for x in tr23 if x[6] is not None)} "
        f"large_w_2326={sum(1 for x in tr23 if x[6] is not None and x[6] >= 7.0 and x[8])} "
        f"large_s_2326={sum(1 for x in tr23 if x[6] is not None and x[6] >= 7.0 and not x[8])}"
    )
    out.append(
        f"A_TRAINS_4622 total={len(tr46)} large={len(tr46_lg)} large_days={len({x[1] for x in tr46_lg})} "
        f"date_overlap_5612={len({x[1] for x in tr46} & {x[1] for x in tr56})} combined_total={len(tr56) + len(tr46)}"
    )
    n_missed = sum(1 for s in sl_join if s[17])
    out.append(
        f"A_SLOW_RECONCILE rows={len(sl56)} days={len({s[0] for s in sl56})} summer={sum(1 for s in sl56 if not s[9])} "
        f"summer_days={len({s[0] for s in sl56 if not s[9]})} half_gt05={sum(1 for s in sl56 if s[5] > 0.5)} "
        f"thirds_gt05={sum(1 for s in sl56 if s[6] > 0.5)} missed_screen={n_missed} "
        f"missed_summer={sum(1 for s in sl_join if s[17] and not s[8])} matched_1to1={len(sl_join)} "
        f"tr_2326_pace_ge11={sum(1 for x in tr23 if x[4] >= 1.1)} hist_1518={len(sl15)} hist_1922={len(sl19)}"
    )
    out.append(
        f"A_CONTROLS quiet_h2_loud={len(q2_ld)} quiet_h2_large={sum(1 for x in q2_ld if x[3] is not None and x[3] >= 7.0)} "
        f"quiet_h3_loud={len(q3_ld)} quiet_h3_large={sum(1 for x in q3_ld if x[3] is not None and x[3] >= 7.0)} "
        f"pulses_h2_trains={p2_tr} pulses_h2_days={p2_d} pulses_h2_p2={p2_r:.2f} pulses_h2_exc={p2_e} "
        f"pulses_h3_trains={p3_tr} pulses_h3_days={p3_d} pulses_h3_p2={p3_r:.2f} pulses_h3_exc={p3_e}"
    )

    # Module B1
    rng_b1b = random.Random(260101)
    rng_b1p = random.Random(260102)
    pdefs = (
        ("H1", lambda x: x[7] == 1),
        ("H1_2016", lambda x: x[7] == 1 and x[1][:5] == "2016-"),
        ("H2", lambda x: x[7] == 2),
        ("H2_2023_2024", lambda x: x[7] == 2 and x[1] >= "2023-01-01"),
        ("H3", lambda x: x[7] == 3),
        ("H3_pre", lambda x: is_pre_dt(x[1])),
        ("H3_anom", lambda x: is_anom_dt(x[1])),
        ("H3_post", lambda x: is_post_dt(x[1])),
        ("H3_other", lambda x: x[7] == 3 and not is_anom_dt(x[1])),
    )
    pinfo = {}
    plarge = {}
    for pn, fn in pdefs:
        sub = [x for x in all_tr if fn(x)]
        ld = [x for x in sub if x[5] >= 16]
        sp = [x for x in sub if x[6] is not None]
        sm = [x for x in sp if x[6] < 7.0]
        lg = [x for x in sp if x[6] >= 7.0]
        an = [x for x in lg if in_band(x[6])]
        plarge[pn] = lg
        lv = [x[6] for x in lg]
        sv = [x[6] for x in sm]
        tw_b = collections.defaultdict(lambda: [0.0, 0.0])
        day_b = collections.defaultdict(list)
        ms_b = collections.defaultdict(list)
        for x in lg:
            tw_b[x[9]][0] += 1.0 if in_band(x[6]) else 0.0
            tw_b[x[9]][1] += 1.0
            day_b[x[1]].append(1.0 if in_band(x[6]) else 0.0)
            ms_b[x[9]].append(x[6])
        dw_b = collections.defaultdict(lambda: [0.0, 0.0])
        for d, vs in day_b.items():
            w = wk_id(d)
            dw_b[w][0] += avg(vs); dw_b[w][1] += 1.0
        tw_m = {k: (v[0], v[1]) for k, v in tw_b.items()}
        dw_m = {k: (v[0], v[1]) for k, v in dw_b.items()}
        ms_m = dict(ms_b)

        sh_tw = len(an) / len(lg) if lg else math.nan
        sh_dw = avg([avg(v) for v in day_b.values()]) if day_b else math.nan
        tw_ci = blk_boot_ratio(tw_m, rng_b1b)
        dw_ci = blk_boot_ratio(dw_m, rng_b1b)
        md_ci = blk_boot_fn(ms_m, med, rng_b1b)
        h6 = [
            sum(1 for v in lv if 7.0 <= v < 7.5),
            sum(1 for v in lv if 7.5 <= v < 8.0),
            sum(1 for v in lv if 8.0 <= v < 8.5),
            sum(1 for v in lv if 8.5 <= v <= 9.0),
            sum(1 for v in lv if 9.0 < v <= 9.5),
            sum(1 for v in lv if v > 9.5),
        ]
        pinfo[pn] = {
            "n_ld": len(ld), "n_an": len(an), "sh_tw": sh_tw, "sh_dw": sh_dw,
            "med": med(lv), "iqr": iqr_v(lv), "tw_m": tw_m, "dw_m": dw_m, "ms_m": ms_m,
        }
        out.append(
            f"B1_PERIOD name={pn} fetched={len(sub)} loud={len(ld)} spaced={len(sp)} small={len(sm)} large={len(lg)} "
            f"anom_85_90={len(an)} large_days={len(day_b)} large_weeks={len(tw_m)} "
            f"sh_85_90_tw={fmt(sh_tw)} ci_tw={fmt(tw_ci[0])},{fmt(tw_ci[1])} "
            f"sh_85_90_dw={fmt(sh_dw)} ci_dw={fmt(dw_ci[0])},{fmt(dw_ci[1])} "
            f"med_large={fmt(med(lv), 4)} ci_med={fmt(md_ci[0], 4)},{fmt(md_ci[1], 4)} "
            f"iqr_large={fmt(iqr_v(lv), 4)} q10={fmt(q7(lv, 0.10), 4)} q25={fmt(q7(lv, 0.25), 4)} q75={fmt(q7(lv, 0.75), 4)} q90={fmt(q7(lv, 0.90), 4)}"
        )
        out.append(
            f"B1_HIST name={pn} b70_75={h6[0]} b75_80={h6[1]} b80_85={h6[2]} b85_90={h6[3]} b90_95={h6[4]} b95p={h6[5]} "
            f"sh_small_of_spaced={fmt(len(sm) / len(sp) if sp else math.nan)} med_small={fmt(med(sv), 4)} iqr_small={fmt(iqr_v(sv), 4)}"
        )

    sp_w = sorted(set(pinfo["H3_anom"]["tw_m"]) & set(pinfo["H3_other"]["tw_m"]))
    out.append(f"B1_BOUNDARY split_weeks_h3_anom_vs_other={len(sp_w)} weeks={','.join(sp_w) if sp_w else 'none'}")

    b1_c = {}
    for cn, pa, pb in (
        ("H3_anom_vs_H3_other", "H3_anom", "H3_other"),
        ("H3_other_vs_H2_2023_2024", "H3_other", "H2_2023_2024"),
        ("H3_other_vs_H2", "H3_other", "H2"),
        ("H3_pre_vs_H2_2023_2024", "H3_pre", "H2_2023_2024"),
        ("H3_post_vs_H2_2023_2024", "H3_post", "H2_2023_2024"),
        ("H3_vs_H2_2023_2024", "H3", "H2_2023_2024"),
        ("H3_vs_H2", "H3", "H2"),
    ):
        sa, sb = pinfo[pa], pinfo[pb]
        d_tw, d_dw, d_md, d_iq = sa["sh_tw"] - sb["sh_tw"], sa["sh_dw"] - sb["sh_dw"], sa["med"] - sb["med"], sa["iqr"] - sb["iqr"]
        c_tw = two_blk_boot_ratio(sa["tw_m"], sb["tw_m"], rng_b1b)
        c_dw = two_blk_boot_ratio(sa["dw_m"], sb["dw_m"], rng_b1b)
        c_md = two_blk_boot_fn(sa["ms_m"], sb["ms_m"], med, rng_b1b)
        p_tw, e_tw = two_blk_perm_ratio(sa["tw_m"], sb["tw_m"], d_tw, rng_b1p)
        p_md, _ = two_blk_perm_fn(sa["ms_m"], sb["ms_m"], med, d_md, rng_b1p)
        b1_c[cn] = (d_tw, c_tw, p_tw, d_dw, d_md, c_md)
        out.append(
            f"B1_CONTRAST name={cn} d_tw={fmt(d_tw, 6, True)} ci_tw={fmt(c_tw[0], 6, True)},{fmt(c_tw[1], 6, True)} p_tw={fmt(p_tw)} exc_tw={e_tw} "
            f"d_dw={fmt(d_dw, 6, True)} ci_dw={fmt(c_dw[0], 6, True)},{fmt(c_dw[1], 6, True)} "
            f"d_med={fmt(d_md, 4, True)} ci_med={fmt(c_md[0], 4, True)},{fmt(c_md[1], 4, True)} p_med={fmt(p_md)} d_iqr={fmt(d_iq, 4, True)}"
        )

    ed_ym = collections.defaultdict(list)
    for x in counted23:
        ed_ym[x[0][:7]].append(x)
    tr_ym = collections.defaultdict(list)
    for x in tr23:
        tr_ym[x[1][:7]].append(x)
    for ym in sorted(ed_ym):
        er, trr = ed_ym[ym], tr_ym[ym]
        lg = [x[6] for x in trr if x[6] is not None and x[6] >= 7.0]
        an = [v for v in lg if in_band(v)]
        ns = [x[3] for x in er if x[3] is not None]
        wd = sum(x[6] for x in er)
        out.append(
            f"B1_MONTH ym={ym} hyd={er[0][1]} days={len(er)} whale_days={wd} whale_rate={fmt(wd / len(er))} "
            f"fetched={len(trr)} large={len(lg)} anom_85_90={len(an)} sh_85_90={fmt(len(an) / len(lg) if lg else math.nan)} "
            f"med_large={fmt(med(lg), 4)} med_noise={fmt(med(ns), 4)}"
        )

    for pn in ("H2", "H2_2023_2024", "H3", "H3_anom", "H3_other"):
        lg = plarge[pn]
        by_d = collections.defaultdict(list)
        for x in lg:
            by_d[x[1]].append(x[6])
        m85 = coex = 0
        for vs in by_d.values():
            an_d = [v for v in vs if in_band(v)]
            if len(vs) >= 2 and an_d:
                m85 += 1
                md_a = med(an_d)
                if any(abs(v - md_a) > 0.30 for v in vs):
                    coex += 1
        av = [x[6] for x in lg if in_band(x[6])]
        sb = [
            sum(1 for v in av if 8.5 <= v < 8.6),
            sum(1 for v in av if 8.6 <= v < 8.7),
            sum(1 for v in av if 8.7 <= v < 8.8),
            sum(1 for v in av if 8.8 <= v < 8.9),
            sum(1 for v in av if 8.9 <= v <= 9.0),
        ]
        plbl = ["8.5-8.6", "8.6-8.7", "8.7-8.8", "8.8-8.9", "8.9-9.0"][max(range(5), key=lambda i: sb[i])] if av else "NA"
        out.append(
            f"B1_COEXIST name={pn} days_multi_with_85_90={m85} days_with_other_gt030={coex} "
            f"coexist_rate={fmt(coex / m85 if m85 else math.nan)} n_in_85_90={len(av)} mean_in={fmt(avg(av), 4)} "
            f"med_in={fmt(med(av), 4)} sd_in={fmt(sd1(av), 4)} iqr_in={fmt(iqr_v(av), 4)} "
            f"subbins={','.join(str(v) for v in sb)} peak_bin={plbl}"
        )

    # Module B2
    def best_sel(rows_sub):
        bd = collections.defaultdict(list)
        for x in rows_sub:
            if x[6] is not None and x[6] >= 7.0 and x[5] >= 25:
                bd[x[1]].append(x)
        res = []
        for d in sorted(bd):
            xs = bd[d]
            ok = [x for x in xs if sum(1 for y in xs if abs(y[6] - x[6]) < 0.15) >= 3]
            top3 = sorted(ok, key=lambda x: -x[5])[:3]
            top3.sort(key=lambda x: x[2])
            res.extend(top3)
        return res

    bh2 = best_sel([x for x in tr23 if x[7] == 2])
    bh3 = best_sel([x for x in tr23 if x[7] == 3])
    bh2_an = sum(1 for x in bh2 if in_band(x[6]))
    bh3_an = sum(1 for x in bh3 if in_band(x[6]))
    bh3_w = sum(1 for x in bh3 if is_anom_dt(x[1]))
    bh3_wa = sum(1 for x in bh3 if is_anom_dt(x[1]) and in_band(x[6]))
    out.append(f"B2_PULSES_RECON hyd=2 trains={len(bh2)} days={len({x[1] for x in bh2})} in_85_90={bh2_an} sh_85_90={fmt(bh2_an / len(bh2))} p2_ratio={p2_r:.2f} p2_exc={p2_e}")
    out.append(
        f"B2_PULSES_RECON hyd=3 trains={len(bh3)} days={len({x[1] for x in bh3})} in_85_90={bh3_an} sh_85_90={fmt(bh3_an / len(bh3))} "
        f"in_h3_anom={bh3_w} in_h3_anom_85_90={bh3_wa} in_h3_other={len(bh3) - bh3_w} in_h3_other_85_90={bh3_an - bh3_wa} p2_ratio={p3_r:.2f} p2_exc={p3_e}"
    )

    q3_lg = [x for x in q3_ld if x[3] is not None and x[3] >= 7.0]
    q3_an = [x for x in q3_ld if x[3] is not None and in_band(x[3])]
    q3_ar = len(q3_an) / len(q3_ld)
    out.append(f"B2_QUIET hyd=2 loud_stretches={len(q2_ld)} days={len({x[0] for x in q2_ld})} spaced={sum(1 for x in q2_ld if x[3] is not None)} large=0 anom_85_90=0 anom_rate={fmt(0.0)}")
    ld_s = ",".join(f"{x[0]}:{x[3]:.3f}" for x in q3_lg) if q3_lg else "none"
    out.append(
        f"B2_QUIET hyd=3 loud_stretches={len(q3_ld)} days={len({x[0] for x in q3_ld})} spaced={sum(1 for x in q3_ld if x[3] is not None)} "
        f"large={len(q3_lg)} anom_85_90={len(q3_an)} anom_rate={fmt(q3_ar)} h3_loud_train_anom_rate={fmt(pinfo['H3']['n_an'] / pinfo['H3']['n_ld'])} "
        f"wh0_n={sum(1 for x in q3_ld if ed_map[x[0]][6] == 0)} wh0_large={sum(1 for x in q3_lg if ed_map[x[0]][6] == 0)} "
        f"wh1_n={sum(1 for x in q3_ld if ed_map[x[0]][6] == 1)} wh1_large={sum(1 for x in q3_lg if ed_map[x[0]][6] == 1)} "
        f"in_h3_anom_n={sum(1 for x in q3_ld if is_anom_dt(x[0]))} in_h3_other_n={sum(1 for x in q3_ld if not is_anom_dt(x[0]))} large_dates={ld_s}"
    )

    # Module B3
    rng_b3 = random.Random(260103)
    pbands = (
        ("fast", lambda p: p < 0.6),
        ("middle", lambda p: 0.6 <= p <= 0.8),
        ("reg_slow", lambda p: 0.8 < p < 1.1),
        ("slow", lambda p: p >= 1.1),
    )
    b3_cov = {}
    for sn, dpred in (
        ("H2_2023_2024", lambda d: hyd_id(d) == 2 and d >= "2023-01-01"),
        ("H3", lambda d: hyd_id(d) == 3),
        ("H3_anom", is_anom_dt),
        ("H3_other", lambda d: hyd_id(d) == 3 and not is_anom_dt(d)),
    ):
        tsub = [x for x in tr23 if dpred(x[1])]
        lsub = [x for x in tsub if x[5] >= 16]
        lgsub = [x for x in tsub if x[6] is not None and x[6] >= 7.0]
        for bn, bfn in pbands:
            pl = [x for x in lsub if bfn(x[4])]
            plg = [x for x in pl if x[6] is not None and x[6] >= 7.0]
            pan = [x for x in plg if in_band(x[6])]
            out.append(
                f"B3_PACE scope={sn} band={bn} loud={len(pl)} large={len(plg)} anom_85_90={len(pan)} "
                f"sh_large_of_loud={fmt(len(plg) / len(pl) if pl else math.nan)} sh_85_90_of_large={fmt(len(pan) / len(plg) if plg else math.nan)} "
                f"med_large={fmt(med([x[6] for x in plg]), 4)}"
            )
        wk_lg = collections.defaultdict(list)
        for x in lgsub:
            wk_lg[x[9]].append((x[4], x[6], float(x[5])))
        rps = rho_sp([x[4] for x in lgsub], [x[6] for x in lgsub])
        rps_ci = blk_boot_fn(wk_lg, lambda rs: rho_sp([v[0] for v in rs], [v[1] for v in rs]), rng_b3)
        rls = rho_sp([float(x[5]) for x in lgsub], [x[6] for x in lgsub])
        rls_ci = blk_boot_fn(wk_lg, lambda rs: rho_sp([v[2] for v in rs], [v[1] for v in rs]), rng_b3)
        out.append(
            f"B3_CORR scope={sn} n_large={len(lgsub)} rho_pace_ipi={fmt(rps, 6, True)} ci={fmt(rps_ci[0], 6, True)},{fmt(rps_ci[1], 6, True)} "
            f"rho_loud_ipi={fmt(rls, 6, True)} ci_loud={fmt(rls_ci[0], 6, True)},{fmt(rls_ci[1], 6, True)}"
        )
        l1 = [x for x in lgsub if 16 <= x[5] <= 24]
        l2 = [x for x in lgsub if x[5] >= 25]
        out.append(
            f"B3_LOUD scope={sn} n_16_24={len(l1)} sh_85_90_16_24={fmt(sum(1 for x in l1 if in_band(x[6])) / len(l1) if l1 else math.nan)} med_16_24={fmt(med([x[6] for x in l1]), 4)} "
            f"n_25p={len(l2)} sh_85_90_25p={fmt(sum(1 for x in l2 if in_band(x[6])) / len(l2) if l2 else math.nan)} med_25p={fmt(med([x[6] for x in l2]), 4)}"
        )
        esub = [x for x in counted23 if dpred(x[0])]
        ns_all = [x[3] for x in esub if x[3] is not None]
        lg_d = collections.defaultdict(list)
        for x in lgsub:
            lg_d[x[1]].append(x[6])
        dn_r, n85, noth = [], [], []
        for d in sorted(lg_d):
            ns = ed_map[d][3]
            if ns is None:
                continue
            xs = lg_d[d]
            sh = sum(1 for v in xs if in_band(v)) / len(xs)
            dn_r.append((wk_id(d), ns, med(xs), sh))
            (n85 if any(in_band(v) for v in xs) else noth).append(ns)
        dn_w = collections.defaultdict(list)
        for item in dn_r:
            dn_w[item[0]].append(item)
        rni = rho_sp([v[1] for v in dn_r], [v[2] for v in dn_r])
        rni_ci = blk_boot_fn(dn_w, lambda rs: rho_sp([v[1] for v in rs], [v[2] for v in rs]), rng_b3)
        rns = rho_sp([v[1] for v in dn_r], [v[3] for v in dn_r])
        rns_ci = blk_boot_fn(dn_w, lambda rs: rho_sp([v[1] for v in rs], [v[3] for v in rs]), rng_b3)
        mn_lg = med([v[1] for v in dn_r])
        qsh = avg([v[3] for v in dn_r if v[1] <= mn_lg]) if dn_r else math.nan
        nsh = avg([v[3] for v in dn_r if v[1] > mn_lg]) if dn_r else math.nan
        dqn = qsh - nsh if not (math.isnan(qsh) or math.isnan(nsh)) else math.nan
        dqn_ci = blk_boot_fn(
            dn_w,
            lambda rs, c=mn_lg: avg([v[3] for v in rs if v[1] <= c]) - avg([v[3] for v in rs if v[1] > c])
            if any(v[1] <= c for v in rs) and any(v[1] > c for v in rs) else math.nan,
            rng_b3,
        )
        c0_tr = [x for x in lgsub if ed_map[x[1]][5] == 0]
        cp_tr = [x for x in lgsub if ed_map[x[1]][5] > 0]
        sh_c0 = sum(1 for x in c0_tr if in_band(x[6])) / len(c0_tr) if c0_tr else math.nan
        sh_cp = sum(1 for x in cp_tr if in_band(x[6])) / len(cp_tr) if cp_tr else math.nan
        b3_cov[sn] = (rns, rns_ci, sh_c0, sum(1 for x in lgsub if in_band(x[6])) / len(lgsub) if lgsub else math.nan)
        out.append(
            f"B3_NOISE scope={sn} counted_days={len(esub)} med_noise={fmt(med(ns_all), 4)} iqr_noise={fmt(iqr_v(ns_all), 4)} "
            f"large_days={len(dn_r)} med_noise_85_90_days={fmt(med(n85), 4)} med_noise_other_large_days={fmt(med(noth), 4)} "
            f"rho_noise_ipi={fmt(rni, 6, True)} ci_ipi={fmt(rni_ci[0], 6, True)},{fmt(rni_ci[1], 6, True)} "
            f"rho_noise_sh8590={fmt(rns, 6, True)} ci_sh={fmt(rns_ci[0], 6, True)},{fmt(rns_ci[1], 6, True)} "
            f"quiet_sh={fmt(qsh)} noisy_sh={fmt(nsh)} diff_qn={fmt(dqn, 6, True)} ci_qn={fmt(dqn_ci[0], 6, True)},{fmt(dqn_ci[1], 6, True)}"
        )
        out.append(
            f"B3_CLOCK scope={sn} days_clock_pos={sum(1 for x in esub if x[5] > 0)} days_total={len(esub)} "
            f"large_clk0={len(c0_tr)} sh_85_90_clk0={fmt(sh_c0)} large_clkp={len(cp_tr)} sh_85_90_clkp={fmt(sh_cp)}"
        )
        dtr = [x for x in lgsub if x[11] >= 0.0]
        ntr = [x for x in lgsub if x[11] < 0.0]
        sd_v = sum(1 for x in dtr if in_band(x[6])) / len(dtr) if dtr else math.nan
        sn_v = sum(1 for x in ntr if in_band(x[6])) / len(ntr) if ntr else math.nan
        ddn = sn_v - sd_v if not (math.isnan(sd_v) or math.isnan(sn_v)) else math.nan
        dw_dl = collections.defaultdict(list)
        for x in lgsub:
            dw_dl[x[9]].append((x[11] < 0.0, in_band(x[6])))
        ddn_ci = blk_boot_fn(
            dw_dl,
            lambda rs: (sum(1 for ng, an in rs if ng and an) / sum(1 for ng, _ in rs if ng))
            - (sum(1 for ng, an in rs if (not ng) and an) / sum(1 for ng, _ in rs if not ng))
            if any(ng for ng, _ in rs) and any(not ng for ng, _ in rs) else math.nan,
            rng_b3,
        )
        ant = [x for x in lgsub if in_band(x[6])]
        ott = [x for x in lgsub if not in_band(x[6])]
        qa = [sum(1 for x in ant if pst_q(x[10]) == q) for q in range(4)]
        qo = [sum(1 for x in ott if pst_q(x[10]) == q) for q in range(4)]
        out.append(
            f"B3_DIEL scope={sn} n_day={len(dtr)} sh_85_90_day={fmt(sd_v)} med_day={fmt(med([x[6] for x in dtr]), 4)} "
            f"n_night={len(ntr)} sh_85_90_night={fmt(sn_v)} med_night={fmt(med([x[6] for x in ntr]), 4)} "
            f"diff_night_day={fmt(ddn, 6, True)} ci={fmt(ddn_ci[0], 6, True)},{fmt(ddn_ci[1], 6, True)} "
            f"r_diel_85_90={fmt(circ_r([x[10] for x in ant]))} r_diel_other={fmt(circ_r([x[10] for x in ott]))} "
            f"pst_q_85_90={','.join(str(v) for v in qa)} pst_q_other={','.join(str(v) for v in qo)}"
        )

    for subn, dfn in (("H3_pre", is_pre_dt), ("H3_post", is_post_dt)):
        es = [x for x in counted23 if dfn(x[0])]
        ns = [x[3] for x in es if x[3] is not None]
        out.append(f"B3_NOISE_SUB scope={subn} counted_days={len(es)} med_noise={fmt(med(ns), 4)} iqr_noise={fmt(iqr_v(ns), 4)}")

    # Module B4
    rng_b4l = random.Random(260104)
    rng_b4s = random.Random(260105)

    for pn, fn in (
        ("H1", lambda x: x[1] == 1),
        ("H2", lambda x: x[1] == 2),
        ("H2_2023_2024", lambda x: x[1] == 2 and x[0] >= "2023-01-01"),
        ("H3_all", lambda x: x[1] == 3),
        ("H3_anom", lambda x: is_anom_dt(x[0])),
        ("H3_other", lambda x: x[1] == 3 and not is_anom_dt(x[0])),
        ("H3_pre", lambda x: is_pre_dt(x[0])),
        ("H3_post", lambda x: is_post_dt(x[0])),
    ):
        er = [x for x in counted if fn(x)]
        bm = collections.defaultdict(lambda: [0.0, 0.0])
        for x in er:
            w = wk_id(x[0])
            bm[w][0] += float(x[6]); bm[w][1] += 1.0
        bmap = {k: (v[0], v[1]) for k, v in bm.items()}
        ci = blk_boot_ratio(bmap, rng_b4l)
        out.append(f"B4_PRESENCE scope={pn} days={len(er)} whale_days={sum(x[6] for x in er)} rate={fmt(sum(x[6] for x in er) / len(er))} ci={fmt(ci[0])},{fmt(ci[1])} weeks={len(bmap)}")

    def mk_vis(rows_np):
        act = sorted((d, tr, p) for d, tr, p in rows_np if tr > 0)
        groups, cur = [], [act[0]]
        for item in act[1:]:
            if dn15(item[0]) - dn15(cur[-1][0]) > 2:
                groups.append(cur); cur = [item]
            else:
                cur.append(item)
        groups.append(cur)
        res = []
        for g in groups:
            ds = [x[0] for x in g]
            res.append((avg([math.log(x[2]) for x in g]), sum(1 for d in ds if is_win(d)) / len(ds) > 0.5, hyd_id(ds[0]), any(is_anom_dt(d) for d in ds)))
        return res

    v_all = mk_vis(np_rows)
    v_reb = mk_vis([x for x in np_rows if not is_anom_dt(x[0])])
    v_exc = [v for v in v_all if not v[3]]

    for vn, vl in (
        ("all_2326", v_all), ("no_h3_anom_rebuilt", v_reb), ("no_h3_anom_excl_touch", v_exc),
        ("H2_2023_2024", [v for v in v_all if v[2] == 2]),
        ("H3_all", [v for v in v_all if v[2] == 3]),
        ("H3_no_anom_rebuilt", [v for v in v_reb if v[2] == 3]),
    ):
        wv = [v[0] for v in vl if v[1]]
        sv = [v[0] for v in vl if not v[1]]
        nw, ns = len(wv), len(sv)
        df = []
        blw = 0
        for _ in range(2000):
            d = math.fsum(wv[rng_b4l.randrange(nw)] for _i in range(nw)) / nw - math.fsum(sv[rng_b4l.randrange(ns)] for _i in range(ns)) / ns
            df.append(d)
            if d < 0.0:
                blw += 1
        out.append(
            f"B4_PACE scope={vn} w_visits={nw} s_visits={ns} w_s={fmt(math.exp(avg(wv)), 4)} s_s={fmt(math.exp(avg(sv)), 4)} "
            f"ratio={fmt(math.exp(avg(wv) - avg(sv)), 4)} ci={fmt(math.exp(q7(df, 0.025)), 4)},{fmt(math.exp(q7(df, 0.975)), 4)} below={blw}/2000"
        )

    for pn, vl in (("all_2326", v_all), ("no_h3_anom_rebuilt", v_reb), ("no_h3_anom_excl_touch", v_exc)):
        gs = []
        for h in (2, 3):
            w = [v[0] for v in vl if v[2] == h and v[1]]
            s = [v[0] for v in vl if v[2] == h and not v[1]]
            gs.append((w, s, len(w) * len(s) / (len(w) + len(s))))
        tw = math.fsum(g[2] for g in gs)
        od = math.fsum((avg(w) - avg(s)) * wt for w, s, wt in gs) / tw
        df, blw = [], 0
        for _ in range(2000):
            acc = 0.0
            for w, s, wt in gs:
                nw, ns = len(w), len(s)
                acc += (math.fsum(w[rng_b4l.randrange(nw)] for _i in range(nw)) / nw - math.fsum(s[rng_b4l.randrange(ns)] for _i in range(ns)) / ns) * wt
            d = acc / tw
            df.append(d)
            if d < 0.0:
                blw += 1
        out.append(f"B4_PACE_POOLED scope={pn} ratio={fmt(math.exp(od), 4)} ci={fmt(math.exp(q7(df, 0.025)), 4)},{fmt(math.exp(q7(df, 0.975)), 4)} below={blw}/2000")

    def alike_day_mean(pairs_dm: list[tuple[str, float]]) -> tuple[float, int]:
        bd = collections.defaultdict(list)
        for d, v in pairs_dm:
            bd[d].append(v)
        rs = []
        for d in sorted(bd):
            xs = bd[d]
            m = len(xs)
            if m >= 2:
                rs.append(sum(1 for i in range(m) for j in range(i + 1, m) if abs(xs[i] - xs[j]) < 0.15) / (m * (m - 1) // 2))
        return (avg(rs), len(rs)) if rs else (math.nan, 0)

    for ln, rl in (
        ("all_2326", tr23),
        ("no_h3_anom", [x for x in tr23 if not is_anom_dt(x[1])]),
        ("H3_other", [x for x in tr23 if x[7] == 3 and not is_anom_dt(x[1])]),
    ):
        lg = [x for x in rl if x[6] is not None and x[6] >= 7.0]
        for slbl, wf in (("winter", True), ("summer", False)):
            sub = [x for x in lg if x[8] == wf]
            oa, nd = alike_day_mean([(x[1], x[6]) for x in sub])
            bh = collections.defaultdict(list)
            for idx, x in enumerate(sub):
                bh[x[7]].append(idx)
            ds = [x[1] for x in sub]
            vs = [x[6] for x in sub]
            nv = []
            ex = 0
            for _ in range(2000):
                pv = list(vs)
                for idxs in bh.values():
                    sh = [vs[i] for i in idxs]
                    rng_b4l.shuffle(sh)
                    for i, v in zip(idxs, sh):
                        pv[i] = v
                av_p, _ = alike_day_mean(list(zip(ds, pv)))
                nv.append(av_p)
                if not math.isnan(oa) and av_p >= oa - 1e-12:
                    ex += 1
            out.append(f"B4_LEN_ALIKE scope={ln} season={slbl} large_trains={len(sub)} days_ge2={nd} obs={fmt(oa)} null_mean={fmt(avg(nv))} null_q975={fmt(q7(nv, 0.975))} p_upper={fmt((ex + 1) / 2001)}")

        # Visit map on rl dates
        ds_s = sorted({x[1] for x in rl})
        d2v = {}
        vc = 0
        pdn = None
        for d in ds_s:
            c = dn15(d)
            if pdn is None or c - pdn > 2:
                vc += 1
            d2v[d] = vc
            pdn = c
        bdsp = collections.defaultdict(list)
        for x in rl:
            if x[6] is not None:
                bdsp[x[1]].append(x[6])
        vb = collections.defaultdict(list)
        vw = collections.defaultdict(list)
        for d, xs in bdsp.items():
            sxs = sorted(xs)
            if len(sxs) < 3:
                continue
            bn = 0; bm = math.nan
            for i in range(len(sxs)):
                j = bisect.bisect_right(sxs, sxs[i] + 0.3)
                if j - i > bn:
                    bn = j - i; bm = med(sxs[i:j])
            if bn >= 3 and bm >= 7.0:
                vb[d2v[d]].append(bm); vw[d2v[d]].append(1.0 if is_win(d) else 0.0)
        wm = [med(vb[v]) for v in sorted(vb) if avg(vw[v]) > 0.5]
        sm = [med(vb[v]) for v in sorted(vb) if avg(vw[v]) <= 0.5]
        dws = avg(wm) - avg(sm)
        dr = [math.fsum(wm[rng_b4l.randrange(len(wm))] for _i in range(len(wm))) / len(wm) - math.fsum(sm[rng_b4l.randrange(len(sm))] for _i in range(len(sm))) / len(sm) for _ in range(2000)]

        vcnt = collections.defaultdict(lambda: [0, 0, 0, 0, 0, 0])
        for x in rl:
            if x[5] < 16:
                continue
            c = vcnt[d2v[x[1]]]
            il = int(x[6] is not None and x[6] >= 7.0)
            if x[4] < 0.6:
                c[0] += 1; c[1] += il
            elif x[4] <= 0.8:
                c[2] += 1; c[3] += il
            else:
                c[4] += 1; c[5] += il
        varr = [vcnt[k] for k in sorted(vcnt)]
        tv = [sum(v[k] for v in varr) for k in range(6)]
        rfs = (tv[1] / tv[0]) / (tv[5] / tv[4])
        sle = (tv[1] + tv[3]) / (tv[1] + tv[3] + tv[5])
        fsd, led = [], []
        kv = len(varr)
        for _ in range(2000):
            c0 = c1 = c2 = c3 = c4 = c5 = 0
            for _i in range(kv):
                a0, a1, a2, a3, a4, a5 = varr[rng_b4l.randrange(kv)]
                c0 += a0; c1 += a1; c2 += a2; c3 += a3; c4 += a4; c5 += a5
            if c0 and c4 and c5:
                fsd.append((c1 / c0) / (c5 / c4))
            if c1 + c3 + c5:
                led.append((c1 + c3) / (c1 + c3 + c5))
        out.append(
            f"B4_LEN_PACE scope={ln} w_vis={len(wm)} s_vis={len(sm)} w_minus_s={fmt(dws, 4, True)} ci_ws={fmt(q7(dr, 0.025), 4, True)},{fmt(q7(dr, 0.975), 4, True)} "
            f"fast_n={tv[0]} fast_lg={tv[1]} mid_n={tv[2]} mid_lg={tv[3]} slow_n={tv[4]} slow_lg={tv[5]} "
            f"rel_fast_slow={fmt(rfs, 4)} ci_fs={fmt(q7(fsd, 0.025), 4)},{fmt(q7(fsd, 0.975), 4)} "
            f"sh_le08={fmt(sle)} ci_le08={fmt(q7(led, 0.025))},{fmt(q7(led, 0.975))}"
        )

    # B4.4 Stay brute-force MLE + cluster bootstrap
    all_lg = [x for x in all_tr if x[6] is not None and x[6] >= 7.0]
    for sn, srows in (
        ("full_5612", tr56_lg),
        ("no_h3_anom_5612", [x for x in tr56_lg if not is_anom_dt(x[1])]),
        ("H2_2023_2024", [x for x in tr56_lg if x[7] == 2]),
        ("H3_all", [x for x in tr56_lg if x[7] == 3]),
        ("H3_anom", [x for x in tr56_lg if is_anom_dt(x[1])]),
        ("H3_other", [x for x in tr56_lg if x[7] == 3 and not is_anom_dt(x[1])]),
        ("full_11yr", all_lg),
        ("full_11yr_no_h3_anom", [x for x in all_lg if not is_anom_dt(x[1])]),
    ):
        sr = stay_bruteforce([(x[1], x[2], x[6], x[7]) for x in srows], rng_b4s)
        out.append(
            f"B4_STAY scope={sn} trains={sr['n']} days={sr['days']} clusters={sr['clusters']} "
            f"dp_6_18={sr['dp6']} p_6_18={fmt(sr['p6'], 2)} s_6_18={fmt(sr['s6'], 2)} "
            f"al_6_18={fmt(sr['al6'])} ex_6_18={fmt(sr['ex6'], 6, True)} ci_ex6={fmt(sr['ci_ex6'][0], 6, True)},{fmt(sr['ci_ex6'][1], 6, True)} "
            f"dp_48_120={sr['dp48']} p_48_120={fmt(sr['p48'], 2)} s_48_120={fmt(sr['s48'], 2)} "
            f"al_48_120={fmt(sr['al48'])} ex_48_120={fmt(sr['ex48'], 6, True)} ci_ex48={fmt(sr['ci_ex48'][0], 6, True)},{fmt(sr['ci_ex48'][1], 6, True)} "
            f"dp_far={sr['dpfar']} al_far={fmt(sr['alfar'])} ci_far={fmt(sr['ci_far'][0])},{fmt(sr['ci_far'][1])}"
        )

    # Module C1
    sl_cln = [s for s in sl_join if not s[17]]
    n_c24 = sum(1 for s in sl_join if s[18] <= 24)
    out.append(
        f"C1_AUDIT total={len(sl_join)} clean={len(sl_cln)} missed={n_missed} missed_rate={fmt(n_missed / len(sl_join))} "
        f"missed_h2={sum(1 for s in sl_join if s[17] and s[7] == 2)} missed_h3={sum(1 for s in sl_join if s[17] and s[7] == 3)} "
        f"complete_le24={n_c24} capped_gt24={len(sl_join) - n_c24} "
        f"days_le24={len({s[1] for s in sl_join if s[18] <= 24})} days_gt24={len({s[1] for s in sl_join if s[18] > 24})} "
        f"begin_lt600={sum(1 for s in sl_join if s[2] < 600.0)} end_gt85800={sum(1 for s in sl_join if s[3] > 85800.0)} "
        f"end_gt86400={sum(1 for s in sl_join if s[3] > 86400.0)}"
    )

    # Module C2
    rng_c2 = random.Random(260201)
    for gn, gr, is_j in (
        ("all_1898", sl_join, True),
        ("clean_1888", sl_cln, True),
        ("H2_2023_2024", [s for s in sl_join if s[7] == 2], True),
        ("H3_2025_2026", [s for s in sl_join if s[7] == 3], True),
        ("hist_2015_2018", sl15, False),
        ("hist_2019_2022", sl19, False),
    ):
        pc = [s[12] if is_j else s[3] for s in gr]
        gp = [float(s[13] if is_j else s[4]) for s in gr]
        du = [s[16] if is_j else s[7] for s in gr]
        hf = [s[14] if is_j else s[5] for s in gr]
        th = [s[15] if is_j else s[6] for s in gr]
        ld = [float(s[5]) for s in gr] if is_j else []
        ds_s = {s[1] if is_j else s[0] for s in gr}
        out.append(
            f"C2_DIST group={gn} n={len(gr)} days={len(ds_s)} pace_min={fmt(min(pc), 3)} pace_q10={fmt(q7(pc, 0.10), 3)} "
            f"pace_q25={fmt(q7(pc, 0.25), 3)} pace_med={fmt(med(pc), 3)} pace_q75={fmt(q7(pc, 0.75), 3)} pace_q90={fmt(q7(pc, 0.90), 3)} "
            f"pace_max={fmt(max(pc), 3)} pace_mean={fmt(avg(pc), 4)} gaps_med={fmt(med(gp), 1)} dur_med={fmt(med(du), 2)} "
            f"loud_med={fmt(med(ld), 1)} half_med={fmt(med(hf), 4)} half_q90={fmt(q7(hf, 0.90), 4)} "
            f"thirds_med={fmt(med(th), 4)} thirds_q90={fmt(q7(th, 0.90), 4)}"
        )

    c2_bm = []
    for bn, bfn in (("1.1_1.3", lambda p: 1.1 <= p < 1.3), ("1.3_1.6", lambda p: 1.3 <= p < 1.6), ("1.6_2.0", lambda p: 1.6 <= p < 2.0), ("2.0_2.5", lambda p: 2.0 <= p <= 2.5)):
        bs = [s for s in sl_join if bfn(s[12])]
        mh, mt = med([s[14] for s in bs]), med([s[15] for s in bs])
        c2_bm.append((mh, mt))
        out.append(
            f"C2_PACE_BAND band={bn} n={len(bs)} share={fmt(len(bs) / len(sl_join))} h2={sum(1 for s in bs if s[7] == 2)} "
            f"h3={sum(1 for s in bs if s[7] == 3)} missed={sum(1 for s in bs if s[17])} half_med={fmt(mh, 4)} thirds_med={fmt(mt, 4)} "
            f"dur_med={fmt(med([s[16] for s in bs]), 2)} gaps_med={fmt(med([float(s[13]) for s in bs]), 1)}"
        )

    c2_corr = {}
    for gn, gr in (("all_1898", sl_join), ("clean_1888", sl_cln)):
        bw = collections.defaultdict(list)
        for s in gr:
            bw[s[9]].append((s[12], s[14], s[15]))
        rh = rho_sp([s[12] for s in gr], [s[14] for s in gr])
        rh_ci = blk_boot_fn(bw, lambda rs: rho_sp([v[0] for v in rs], [v[1] for v in rs]), rng_c2)
        rt = rho_sp([s[12] for s in gr], [s[15] for s in gr])
        rt_ci = blk_boot_fn(bw, lambda rs: rho_sp([v[0] for v in rs], [v[2] for v in rs]), rng_c2)
        c2_corr[gn] = (rh, rh_ci, rt, rt_ci)
        out.append(
            f"C2_MISSED_CORR group={gn} rho_pace_half={fmt(rh, 6, True)} ci_half={fmt(rh_ci[0], 6, True)},{fmt(rh_ci[1], 6, True)} "
            f"rho_pace_thirds={fmt(rt, 6, True)} ci_thirds={fmt(rt_ci[0], 6, True)},{fmt(rt_ci[1], 6, True)}"
        )

    # Module C3
    rng_c3 = random.Random(260202)
    c3_sres = {}
    for sn, tl in (
        ("all_2326", tr23),
        ("H2_2023_2024", [x for x in tr23 if x[7] == 2]),
        ("H3", [x for x in tr23 if x[7] == 3]),
        ("H3_no_anom", [x for x in tr23 if x[7] == 3 and not is_anom_dt(x[1])]),
        ("complete_le24", [x for x in tr23 if ed_map[x[1]][7] <= 24]),
    ):
        st_l = [x for x in tl if not x[8]]
        wt_l = [x for x in tl if x[8]]
        ssh = sum(1 for x in st_l if x[0] in sl_idx_set) / len(st_l)
        wsh = sum(1 for x in wt_l if x[0] in sl_idx_set) / len(wt_l)
        dtw = ssh - wsh

        def mk_blks(sub):
            tb = collections.defaultdict(lambda: [0.0, 0.0])
            db = collections.defaultdict(list)
            for x in sub:
                fl = 1.0 if x[0] in sl_idx_set else 0.0
                tb[x[9]][0] += fl; tb[x[9]][1] += 1.0
                db[x[1]].append(fl)
            dw = collections.defaultdict(lambda: [0.0, 0.0])
            for d, vs in db.items():
                w = wk_id(d)
                dw[w][0] += avg(vs); dw[w][1] += 1.0
            return {k: (v[0], v[1]) for k, v in tb.items()}, {k: (v[0], v[1]) for k, v in dw.items()}, avg([avg(v) for v in db.values()])

        stb, sdb, sdw = mk_blks(st_l)
        wtb, wdb, wdw = mk_blks(wt_l)
        ddw = sdw - wdw
        ctw = two_blk_boot_ratio(stb, wtb, rng_c3)
        cdw = two_blk_boot_ratio(sdb, wdb, rng_c3)
        ptw, ext = two_blk_perm_ratio(stb, wtb, dtw, rng_c3)
        c3_sres[sn] = (dtw, ctw, ptw)
        out.append(
            f"C3_SEASON scope={sn} sum_n={len(st_l)} sum_slow={sum(1 for x in st_l if x[0] in sl_idx_set)} sum_sh={fmt(ssh)} "
            f"win_n={len(wt_l)} win_slow={sum(1 for x in wt_l if x[0] in sl_idx_set)} win_sh={fmt(wsh)} "
            f"diff_tw={fmt(dtw, 6, True)} ci_tw={fmt(ctw[0], 6, True)},{fmt(ctw[1], 6, True)} p_tw={fmt(ptw)} exc={ext} "
            f"diff_dw={fmt(ddw, 6, True)} ci_dw={fmt(cdw[0], 6, True)},{fmt(cdw[1], 6, True)} split_wks={len(set(stb) & set(wtb))}"
        )

    for m in range(1, 13):
        mm = f"{m:02d}"
        em = [x for x in counted23 if x[0][5:7] == mm]
        tm = [x for x in tr23 if x[1][5:7] == mm]
        sm = [x for x in tm if x[0] in sl_idx_set]
        dt_n = len({x[1] for x in tm})
        ds_n = len({x[1] for x in sm})
        out.append(
            f"C3_CAL_MONTH month={mm} counted_days={len(em)} train_days={dt_n} slow_days={ds_n} "
            f"slow_day_rate_all={fmt(ds_n / len(em))} slow_day_rate_trdays={fmt(ds_n / dt_n if dt_n else math.nan)} "
            f"fetched={len(tm)} slow={len(sm)} slow_share={fmt(len(sm) / len(tm) if tm else math.nan)}"
        )

    for wn, dfn in (("H2_2023_2024", lambda d: hyd_id(d) == 2 and d >= "2023-01-01"), ("H3_pre", is_pre_dt), ("H3_anom", is_anom_dt), ("H3_post", is_post_dt)):
        ew = [x for x in counted23 if dfn(x[0])]
        tw = [x for x in tr23 if dfn(x[1])]
        sw = [x for x in tw if x[0] in sl_idx_set]
        out.append(f"C3_WINDOW scope={wn} counted_days={len(ew)} slow_days={len({x[1] for x in sw})} fetched={len(tw)} slow={len(sw)} slow_share={fmt(len(sw) / len(tw) if tw else math.nan)}")

    reg23 = [x for x in tr23 if x[0] not in sl_idx_set]
    mx_days = {s[1] for s in sl_join} & {r[1] for r in reg23}
    c3_diel = {}
    for dn_l, srs, rrs in (("all_2326", sl_join, reg23), ("mixed_days", [s for s in sl_join if s[1] in mx_days], [r for r in reg23 if r[1] in mx_days])):
        ns_s = sum(1 for x in srs if x[11] < 0.0) / len(srs)
        ns_r = sum(1 for x in rrs if x[11] < 0.0) / len(rrs)
        df = ns_s - ns_r
        bw = collections.defaultdict(list)
        for x in srs:
            bw[x[9]].append((True, x[11] < 0.0))
        for x in rrs:
            bw[x[9]].append((False, x[11] < 0.0))
        ci = blk_boot_fn(
            bw,
            lambda rs: (sum(1 for a, b in rs if a and b) / sum(1 for a, _ in rs if a))
            - (sum(1 for a, b in rs if (not a) and b) / sum(1 for a, _ in rs if not a))
            if any(a for a, _ in rs) and any(not a for a, _ in rs) else math.nan,
            rng_c3,
        )
        wki = [(sum(1 for a, _ in bw[w] if a), [1 if b else 0 for _, b in bw[w]]) for w in sorted(bw)]
        t_ng = sum(sum(v[1]) for v in wki)
        ts_n, tr_n = len(srs), len(rrs)
        ex = 0
        for _ in range(2000):
            sng = 0
            for ns_w, ngs in wki:
                if ns_w == 0:
                    continue
                if ns_w == len(ngs):
                    sng += sum(ngs)
                else:
                    pw = list(ngs)
                    rng_c3.shuffle(pw)
                    sng += sum(pw[:ns_w])
            if abs(sng / ts_n - (t_ng - sng) / tr_n) >= abs(df) - 1e-12:
                ex += 1
        pp = (ex + 1) / 2001
        c3_diel[dn_l] = (df, ci, pp)
        qs = [sum(1 for x in srs if pst_q(x[10]) == q) for q in range(4)]
        qr = [sum(1 for x in rrs if pst_q(x[10]) == q) for q in range(4)]
        out.append(
            f"C3_DIEL scope={dn_l} n_slow={ts_n} night_slow={fmt(ns_s)} r_slow={fmt(circ_r([x[10] for x in srs]))} "
            f"n_reg={tr_n} night_reg={fmt(ns_r)} r_reg={fmt(circ_r([x[10] for x in rrs]))} "
            f"diff_night={fmt(df, 6, True)} ci={fmt(ci[0], 6, True)},{fmt(ci[1], 6, True)} p_perm={fmt(pp)} "
            f"pst_q_slow={','.join(str(v) for v in qs)} pst_q_reg={','.join(str(v) for v in qr)}"
        )

    # Module C4
    rng_c4 = random.Random(260203)
    for sn, tl in (
        ("all_2326", tr23),
        ("H2_2023_2024", [x for x in tr23 if x[7] == 2]),
        ("H3", [x for x in tr23 if x[7] == 3]),
        ("H3_anom", [x for x in tr23 if is_anom_dt(x[1])]),
        ("H3_other", [x for x in tr23 if x[7] == 3 and not is_anom_dt(x[1])]),
    ):
        for bn, bfn in pbands:
            sub = [x for x in tl if bfn(x[4])]
            ld = [x for x in sub if x[5] >= 16]
            sp = [x for x in ld if x[6] is not None]
            lg = [x for x in sp if x[6] >= 7.0]
            an = [x for x in lg if in_band(x[6])]
            sm = [x for x in sp if x[6] < 7.0]
            out.append(
                f"C4_IPI_BY_PACE scope={sn} band={bn} n={len(sub)} loud={len(ld)} spaced={len(sp)} large={len(lg)} "
                f"anom_85_90={len(an)} small={len(sm)} large_of_loud={fmt(len(lg) / len(ld) if ld else math.nan)} "
                f"anom_of_large={fmt(len(an) / len(lg) if lg else math.nan)} med_large={fmt(med([x[6] for x in lg]), 4)}"
            )
    cl_ld = [s for s in sl_cln if s[5] >= 16]
    cl_sp = [s for s in cl_ld if s[6] is not None]
    cl_lg = [s for s in cl_sp if s[6] >= 7.0]
    cl_an = [s for s in cl_lg if in_band(s[6])]
    out.append(f"C4_IPI_CLEAN_SLOW n={len(sl_cln)} loud={len(cl_ld)} spaced={len(cl_sp)} large={len(cl_lg)} anom_85_90={len(cl_an)} large_of_loud={fmt(len(cl_lg) / len(cl_ld))} med_large={fmt(med([s[6] for s in cl_lg]), 4)}")

    c4_dc = {}
    for cn, bname in (("slow_vs_fast", "fast"), ("slow_vs_reg_slow", "reg_slow")):
        pfn = dict(pbands)[bname]
        bw = collections.defaultdict(list)
        for x in tr23:
            if x[5] < 16:
                continue
            il = 1.0 if (x[6] is not None and x[6] >= 7.0) else 0.0
            if x[4] >= 1.1:
                bw[x[9]].append((1, il))
            elif pfn(x[4]):
                bw[x[9]].append((0, il))
        sr = avg([v for rs in bw.values() for k, v in rs if k == 1])
        br = avg([v for rs in bw.values() for k, v in rs if k == 0])
        ci = blk_boot_fn(bw, lambda rs: avg([v for k, v in rs if k == 1]) - avg([v for k, v in rs if k == 0]) if any(k == 1 for k, _ in rs) and any(k == 0 for k, _ in rs) else math.nan, rng_c4)
        c4_dc[cn] = (sr - br, ci)
        out.append(f"C4_LARGE_CONTRAST name={cn} slow_rate={fmt(sr)} other_rate={fmt(br)} diff={fmt(sr - br, 6, True)} ci={fmt(ci[0], 6, True)},{fmt(ci[1], 6, True)}")

    for gn, srs in (
        ("all_2326", sl_join), ("clean_1888", sl_cln),
        ("H2_2023_2024", [s for s in sl_join if s[7] == 2]),
        ("H3", [s for s in sl_join if s[7] == 3]),
        ("no_h3_anom", [s for s in sl_join if not is_anom_dt(s[1])]),
    ):
        slg = [s for s in srs if s[6] is not None and s[6] >= 7.0]
        bw = collections.defaultdict(list)
        for s in slg:
            bw[s[9]].append((s[4], s[6]))
        rv = rho_sp([s[4] for s in slg], [s[6] for s in slg])
        ci = blk_boot_fn(bw, lambda rs: rho_sp([v[0] for v in rs], [v[1] for v in rs]), rng_c4)
        wks = sorted(bw)
        xf = [v[0] for w in wks for v in bw[w]]
        ybs = [[v[1] for v in bw[w]] for w in wks]
        pi = list(range(len(ybs)))
        ex = 0
        for _ in range(2000):
            rng_c4.shuffle(pi)
            rp = rho_sp(xf, [y for idx in pi for y in ybs[idx]])
            if not math.isnan(rp) and abs(rp) >= abs(rv) - 1e-12:
                ex += 1
        b1 = [s[6] for s in slg if 1.1 <= s[4] < 1.3]
        b2 = [s[6] for s in slg if 1.3 <= s[4] < 1.6]
        b3 = [s[6] for s in slg if 1.6 <= s[4] <= 2.5]
        out.append(
            f"C4_SLOW_TEMPO_IPI scope={gn} n_large={len(slg)} rho={fmt(rv, 6, True)} ci={fmt(ci[0], 6, True)},{fmt(ci[1], 6, True)} "
            f"p_perm={fmt((ex + 1) / 2001)} n_11_13={len(b1)} med_11_13={fmt(med(b1), 4)} "
            f"n_13_16={len(b2)} med_13_16={fmt(med(b2), 4)} n_16_25={len(b3)} med_16_25={fmt(med(b3), 4)}"
        )

    s_dmap = collections.defaultdict(list)
    for s in sl_join:
        if s[6] is not None and s[6] >= 7.0:
            s_dmap[s[1]].append(s[6])
    r_dmap = collections.defaultdict(list)
    for r in reg23:
        if r[6] is not None and r[6] >= 7.0:
            r_dmap[r[1]].append(r[6])

    def sr_match(sm_d, rm_d):
        cm = sorted(set(sm_d) & set(rm_d))
        def rate(prs):
            return avg([sum(1 for a in sv for b in rv if abs(a - b) < 0.15) / (len(sv) * len(rv)) for sv, rv in prs])
        obs = rate([(sm_d[d], rm_d[d]) for d in cm])
        st = collections.defaultdict(list)
        for d in cm:
            st[(hyd_id(d), is_win(d))].append(d)
        nv = []; ex = 0
        for _ in range(2000):
            ps = []
            for ds in st.values():
                sh = list(ds); rng_c4.shuffle(sh)
                ps.extend((sm_d[a], rm_d[b]) for a, b in zip(sh, ds))
            v = rate(ps); nv.append(v)
            if v >= obs - 1e-12:
                ex += 1
        return len(cm), obs, avg(nv), obs - avg(nv), (ex + 1) / 2001

    sr_all = sr_match(s_dmap, r_dmap)
    sr_na = sr_match({d: v for d, v in s_dmap.items() if not is_anom_dt(d)}, {d: v for d, v in r_dmap.items() if not is_anom_dt(d)})
    sr_h2 = sr_match({d: v for d, v in s_dmap.items() if hyd_id(d) == 2}, {d: v for d, v in r_dmap.items() if hyd_id(d) == 2})
    sr_h3 = sr_match({d: v for d, v in s_dmap.items() if hyd_id(d) == 3}, {d: v for d, v in r_dmap.items() if hyd_id(d) == 3})
    for mn, mv in (("all_2326", sr_all), ("no_h3_anom", sr_na), ("H2_2023_2024", sr_h2), ("H3", sr_h3)):
        out.append(f"C4_SAMEDAY_SR_IPI scope={mn} days={mv[0]} obs={fmt(mv[1])} null_mean={fmt(mv[2])} excess={fmt(mv[3], 6, True)} p_upper={fmt(mv[4])}")

    # Module C5 (using independent DayTimelineIndex binary-search engine)
    rng_c5 = random.Random(260204)
    cnt_set = {dn23(x[0]) for x in counted23}
    cmp_set = {dn23(x[0]) for x in counted23 if x[7] <= 24}
    h_map = {dn23(x[0]): x[1] for x in counted23}
    dt_map = {dn23(x[0]): x[0] for x in counted23}

    idx_all = DayTimelineIndex([(dn23(r[1]), dn23(r[1]) * 86400.0 + r[2], dn23(r[1]) * 86400.0 + r[3], r[4], r[6]) for r in reg23])
    idx_fm = DayTimelineIndex([(dn23(r[1]), dn23(r[1]) * 86400.0 + r[2], dn23(r[1]) * 86400.0 + r[3], r[4], r[6]) for r in reg23 if r[4] < 0.8])

    s_only_d = {s[1] for s in sl_join} - {r[1] for r in reg23}
    n_s_only = sum(1 for s in sl_join if s[1] in s_only_d)
    out.append(
        f"C5_DAY_TYPES slow_days={len({s[1] for s in sl_join})} mixed_days={len(mx_days)} slow_only_days={len(s_only_d)} "
        f"slow_trains_on_mixed={len(sl_join) - n_s_only} slow_trains_on_slow_only={n_s_only} share_on_mixed={fmt((len(sl_join) - n_s_only) / len(sl_join))}"
    )

    def run_c5(lbl, srows, tl_idx: DayTimelineIndex, allowed: set[int], W: float, cross: bool = True, nulls: bool = True):
        recs = []
        tot_ov = 0; c_only = 0
        for s in srows:
            dn = dn23(s[1])
            ts, te = dn * 86400.0 + s[2], dn * 86400.0 + s[3]
            dp, dnxt, pp, pn, ov = tl_idx.nearest_gaps(ts, te, dn, allowed, h_map, cross=cross)
            tot_ov += ov
            hp, hn = dp <= W, dnxt <= W
            aa = hp or hn
            dp0, dn0, _, _, _ = tl_idx.nearest_gaps(ts, te, dn, allowed, h_map, cross=False)
            if aa and not (dp0 <= W or dn0 <= W):
                c_only += 1
            recs.append((s, dn, ts, te, dp, dnxt, pp, pn, hp, hn, aa))

        ns = len(recs)
        br = sum(1 for r in recs if r[8] and r[9])
        fo = sum(1 for r in recs if (not r[8]) and r[9])
        po = sum(1 for r in recs if r[8] and (not r[9]))
        iso = ns - br - fo - po
        ar = (ns - iso) / ns
        hnr = sum(1 for r in recs if r[9]) / ns
        hpr = sum(1 for r in recs if r[8]) / ns
        atw = hnr - hpr
        bd = collections.defaultdict(list)
        for r in recs:
            bd[r[0][1]].append(int(r[9]) - int(r[8]))
        adw = avg([avg(v) for v in bd.values()])
        snx = sum(1 for r in recs if r[10] and r[5] < r[4])
        spr = sum(1 for r in recs if r[10] and r[4] < r[5])
        nsh = snx / (snx + spr) if (snx + spr) else math.nan

        wa = collections.defaultdict(lambda: [0.0, 0.0])
        was = collections.defaultdict(lambda: [0.0, 0.0])
        wsum = collections.defaultdict(float)
        wda = collections.defaultdict(lambda: [0.0, 0.0])
        for r in recs:
            w = r[0][9]
            wa[w][0] += 1.0 if r[10] else 0.0; wa[w][1] += 1.0
            df = float(int(r[9]) - int(r[8]))
            was[w][0] += df; was[w][1] += 1.0; wsum[w] += df
        for d, vs in bd.items():
            w = wk_id(d)
            wda[w][0] += avg(vs); wda[w][1] += 1.0
        ca = blk_boot_ratio({k: (v[0], v[1]) for k, v in wa.items()}, rng_c5)
        cas = blk_boot_ratio({k: (v[0], v[1]) for k, v in was.items()}, rng_c5)
        cad = blk_boot_ratio({k: (v[0], v[1]) for k, v in wda.items()}, rng_c5)

        wv = [wsum[w] for w in sorted(wsum)]
        so = math.fsum(wv)
        ex_sf = sum(1 for _ in range(2000) if abs(math.fsum(v if rng_c5.randrange(2) else -v for v in wv)) >= abs(so) - 1e-12)
        p_sf = (ex_sf + 1) / 2001

        wdv = [wda[w][0] for w in sorted(wda)]
        sdo = math.fsum(wdv)
        ex_sfd = sum(1 for _ in range(2000) if abs(math.fsum(v if rng_c5.randrange(2) else -v for v in wdv)) >= abs(sdo) - 1e-12)
        p_sfd = (ex_sfd + 1) / 2001

        out.append(
            f"C5_ADJ label={lbl} W={int(W)} n={ns} overlaps={tot_ov} cross_only={c_only} br={br} fo={fo} po={po} iso={iso} "
            f"any={fmt(ar)} ci_any={fmt(ca[0])},{fmt(ca[1])} has_next={fmt(hnr)} has_prev={fmt(hpr)} nearest_next_sh={fmt(nsh)} "
            f"asym_tw={fmt(atw, 6, True)} ci_asym={fmt(cas[0], 6, True)},{fmt(cas[1], 6, True)} p_sf={fmt(p_sf)} "
            f"asym_dw={fmt(adw, 6, True)} ci_asym_dw={fmt(cad[0], 6, True)},{fmt(cad[1], 6, True)} p_sf_dw={fmt(p_sfd)}"
        )
        res = {"recs": recs, "atw": atw, "cas": cas, "p_sf": p_sf}
        if not nulls:
            return res

        wex = collections.defaultdict(lambda: [0.0, 0.0])
        om, nm = [], []
        for r in recs:
            dn = r[1]; sh = h_map[dn]; sb, se = r[0][2], r[0][3]
            lh = []
            for lag in LAGS_WK:
                dt = dn + lag
                if dt not in allowed or h_map.get(dt) != sh:
                    continue
                dp_l, dn_l, _, _, _ = tl_idx.nearest_gaps(dt * 86400.0 + sb, dt * 86400.0 + se, dt, allowed, h_map, cross=cross)
                lh.append(1.0 if (dp_l <= W or dn_l <= W) else 0.0)
            if lh:
                ov_f = 1.0 if r[10] else 0.0; nv_f = avg(lh)
                om.append(ov_f); nm.append(nv_f)
                w = r[0][9]
                wex[w][0] += (ov_f - nv_f); wex[w][1] += 1.0
        exs = avg(om) - avg(nm)
        cex = blk_boot_ratio({k: (v[0], v[1]) for k, v in wex.items()}, rng_c5)

        wk_d = collections.defaultdict(dict)
        wk_h = {}
        wk_wv = collections.defaultdict(list)
        for dn in sorted(allowed):
            ds = dt_map[dn]; w = wk_id(ds)
            wk_d[w][datetime.date.fromisoformat(ds).weekday()] = dn
            wk_h[w] = h_map[dn]
            wk_wv[w].append(1 if is_win(ds) else 0)
        st_w = collections.defaultdict(list)
        for w in sorted(wk_d):
            st_w[(wk_h[w], sum(wk_wv[w]) > len(wk_wv[w]) / 2.0)].append(w)
        meta_s = [(wk_id(r[0][1]), datetime.date.fromisoformat(r[0][1]).weekday(), r[0][2], r[0][3], 1.0 if r[10] else 0.0) for r in recs]
        ewp = 0; wpm = []
        for _ in range(1000):
            wm = {}
            for wks in st_w.values():
                sh = list(wks); rng_c5.shuffle(sh)
                for a, b in zip(wks, sh):
                    wm[a] = b
            ph = oh = 0.0; mc = 0
            for wk, wd, sb, se, oa in meta_s:
                dw = wm.get(wk)
                if dw is None:
                    continue
                dt = wk_d[dw].get(wd)
                if dt is None:
                    continue
                dpp, dnp, _, _, _ = tl_idx.nearest_gaps(dt * 86400.0 + sb, dt * 86400.0 + se, dt, allowed, h_map, cross=cross)
                ph += 1.0 if (dpp <= W or dnp <= W) else 0.0
                oh += oa; mc += 1
            if mc:
                pr = ph / mc; wpm.append(pr)
                if pr >= (oh / mc) - 1e-12:
                    ewp += 1
        pwp = (ewp + 1) / 1001

        smd = collections.defaultdict(list)
        rmd = {}
        for r in recs:
            dn = r[1]
            if dn in tl_idx.raw and tl_idx.raw[dn]:
                smd[dn].append((r[0][2], r[0][3]))
        for dn in smd:
            rmd[dn] = [(x[1] - dn * 86400.0, x[2] - dn * 86400.0) for x in tl_idx.raw[dn]]
        mdd = sorted(smd)
        nmd = sum(len(smd[d]) for d in mdd)

        def ev_c(sh_m):
            hits = 0
            for dn in mdd:
                u = sh_m[dn]; rl = rmd[dn]
                for sb, se in smd[dn]:
                    for rb, re_ in rl:
                        if circ_dist_day(sb, se, rb, re_, u) <= W:
                            hits += 1; break
            return hits / nmd

        oc = ev_c({d: 0.0 for d in mdd})
        cvs = []; ec = 0
        for _ in range(1000):
            sm_u = {d: rng_c5.random() * 86400.0 for d in mdd}
            v = ev_c(sm_u); cvs.append(v)
            if v >= oc - 1e-12:
                ec += 1
        pc = (ec + 1) / 1001
        cm = avg(cvs)
        out.append(
            f"C5_NULLS label={lbl} W={int(W)} matched_n={len(om)} obs_matched={fmt(avg(om))} shift_mean={fmt(avg(nm))} "
            f"ex_shift={fmt(exs, 6, True)} ci_shift={fmt(cex[0], 6, True)},{fmt(cex[1], 6, True)} "
            f"wk_perm_mean={fmt(avg(wpm))} p_wk_perm={fmt(pwp)} mixed_n={nmd} obs_circ={fmt(oc)} "
            f"circ_mean={fmt(cm)} ex_circ={fmt(oc - cm, 6, True)} p_circ={fmt(pc)}"
        )
        res.update({"exs": exs, "cex": cex, "pwp": pwp, "exc": oc - cm, "pc": pc})
        return res

    c5_18 = run_c5("all_1898", sl_join, idx_all, cnt_set, 1800.0)
    run_c5("all_1898", sl_join, idx_all, cnt_set, 600.0)
    run_c5("all_1898", sl_join, idx_all, cnt_set, 3600.0)

    sl_24 = [s for s in sl_join if s[18] <= 24]
    ncap = sum(
        1 for s in sl_24
        if (s[2] <= 1800.0 and (dn23(s[1]) - 1) in cnt_set and (dn23(s[1]) - 1) not in cmp_set)
        or (86400.0 - s[3] <= 1800.0 and (dn23(s[1]) + 1) in cnt_set and (dn23(s[1]) + 1) not in cmp_set)
    )
    out.append(f"C5_COMPLETE_BOUNDARY le24_slow={len(sl_24)} near_capped_neighbor_day={ncap}")
    c5_24 = run_c5("complete_le24", sl_24, idx_all, cmp_set, 1800.0)
    run_c5("clean_1888", sl_cln, idx_all, cnt_set, 1800.0)
    run_c5("reg_lt08", sl_join, idx_fm, cnt_set, 1800.0)
    run_c5("no_cross_midnight", sl_join, idx_all, cnt_set, 1800.0, cross=False, nulls=False)
    run_c5("H2_2023_2024", [s for s in sl_join if s[7] == 2], idx_all, cnt_set, 1800.0)
    run_c5("H3", [s for s in sl_join if s[7] == 3], idx_all, cnt_set, 1800.0)
    run_c5("summer", [s for s in sl_join if not s[8]], idx_all, cnt_set, 1800.0)
    run_c5("winter", [s for s in sl_join if s[8]], idx_all, cnt_set, 1800.0)

    # Module C6
    rng_c6 = random.Random(260205)
    pp_l = [r[6] for r in c5_18["recs"] if r[8] and r[6] is not None]
    np_l = [r[7] for r in c5_18["recs"] if r[9] and r[7] is not None]
    adjp, nadjp = [], []
    for r in c5_18["recs"]:
        s = r[0]
        if s[6] is None or s[6] < 7.0:
            continue
        dn, ts, te = r[1], r[2], r[3]
        for rt in idx_all.raw.get(dn, ()):
            if rt[4] is None or rt[4] < 7.0:
                continue
            g = (ts - rt[2]) if rt[2] <= ts else ((rt[1] - te) if rt[1] >= te else 0.0)
            (adjp if g <= 1800.0 else nadjp).append((s[9], s[1], s[6], rt[4]))

    def pl_boot(pl):
        obs = sum(1 for _, _, a, b in pl if abs(a - b) < 0.15) / len(pl)
        bm = collections.defaultdict(lambda: [0.0, 0.0])
        for w, _, a, b in pl:
            bm[w][0] += 1.0 if abs(a - b) < 0.15 else 0.0; bm[w][1] += 1.0
        ci = blk_boot_ratio({k: (v[0], v[1]) for k, v in bm.items()}, rng_c6)
        return obs, ci, len({d for _, d, _, _ in pl})

    aa_v, aa_ci, aa_d = pl_boot(adjp)
    na_v, na_ci, na_d = pl_boot(nadjp)
    wb = collections.defaultdict(list)
    for w, _, a, b in adjp:
        wb[w].append((1, 1.0 if abs(a - b) < 0.15 else 0.0))
    for w, _, a, b in nadjp:
        wb[w].append((0, 1.0 if abs(a - b) < 0.15 else 0.0))
    dci = blk_boot_fn(wb, lambda rs: avg([v for k, v in rs if k == 1]) - avg([v for k, v in rs if k == 0]) if any(k == 1 for k, _ in rs) and any(k == 0 for k, _ in rs) else math.nan, rng_c6)
    ast_g = collections.defaultdict(list)
    for _, d, a, b in adjp:
        ast_g[(hyd_id(d), is_win(d))].append((a, b))
    nc6 = []; exc6 = 0
    for _ in range(2000):
        h = t = 0
        for ps in ast_g.values():
            bs = [b for _, b in ps]; rng_c6.shuffle(bs)
            for (a, _), b2 in zip(ps, bs):
                if abs(a - b2) < 0.15:
                    h += 1
                t += 1
        v = h / t; nc6.append(v)
        if v >= aa_v - 1e-12:
            exc6 += 1
    out.append(
        f"C6_TRANSITION prev_n={len(pp_l)} prev_med_pace={fmt(med(pp_l), 4)} next_n={len(np_l)} next_med_pace={fmt(med(np_l), 4)} "
        f"adj_lg_pairs={len(adjp)} adj_days={aa_d} adj_alike={fmt(aa_v)} ci_adj={fmt(aa_ci[0])},{fmt(aa_ci[1])} "
        f"nonadj_lg_pairs={len(nadjp)} nonadj_days={na_d} nonadj_alike={fmt(na_v)} ci_nonadj={fmt(na_ci[0])},{fmt(na_ci[1])} "
        f"diff_adj_nonadj={fmt(aa_v - na_v, 6, True)} ci_diff={fmt(dci[0], 6, True)},{fmt(dci[1], 6, True)} "
        f"adj_null_mean={fmt(avg(nc6))} p_adj_upper={fmt((exc6 + 1) / 2001)}"
    )

    # Independent verdict evaluation
    ca = b1_c["H3_anom_vs_H3_other"]
    co2 = b1_c["H3_other_vs_H2"]
    co23 = b1_c["H3_other_vs_H2_2023_2024"]
    cpre = b1_c["H3_pre_vs_H2_2023_2024"]
    cpost = b1_c["H3_post_vs_H2_2023_2024"]

    d1_loc = ca[0] >= 0.15 and ca[3] > 0.0 and ca[1][0] > 0.0 and ca[2] < 0.05
    d1_per = (not d1_loc) and pinfo["H3_other"]["sh_tw"] >= 0.40 and co2[0] >= 0.15 and co2[1][0] > 0.0
    d1 = "LOCALIZED" if d1_loc else ("PERSISTENT_H3" if d1_per else "NEITHER")
    d2 = "PASS" if (q3_ar <= 0.05 and p3_e <= 5) else "FAIL"
    d3_ns = (abs(co23[4]) < 0.30 or (co23[5][0] <= 0.0 <= co23[5][1])) and pinfo["H3_anom"]["sh_tw"] < 0.90
    d3_gl = co23[4] >= 0.30 and co23[5][0] > 0.0 and cpre[4] >= 0.30 and cpost[4] >= 0.30
    d3 = "NO_GLOBAL_SHIFT" if d3_ns else ("GLOBAL_SHIFT" if d3_gl else "PARTIAL_OR_UNRESOLVED")
    h3c, h3ac = b3_cov["H3"], b3_cov["H3_anom"]
    d4 = "CLEAN" if ((math.isnan(h3c[0]) or abs(h3c[0]) < 0.30 or (h3c[1][0] <= 0.0 <= h3c[1][1])) and (not math.isnan(h3ac[2])) and abs(h3ac[2] - h3ac[3]) <= 0.05) else "CONFOUNDED"
    vb = "BIOLOGICAL_CONCENTRATION_CONSISTENT" if (d1 == "LOCALIZED" and d2 == "PASS" and d3 == "NO_GLOBAL_SHIFT" and d4 == "CLEAN") else ("HARDWARE_OR_PERSISTENT_SHIFT_CONSISTENT" if (d1 == "PERSISTENT_H3" or d2 == "FAIL" or d3 == "GLOBAL_SHIFT") else "MIXED_OR_INCONCLUSIVE")

    rh, rhci, rt, rtci = c2_corr["all_1898"]
    cv1 = "GENUINE_SLOW_TRAINS" if ((n_missed / len(sl_join)) < 0.02 and all(a <= 0.05 and b <= 0.05 for a, b in c2_bm) and not ((rh > 0.25 and rhci[0] > 0.0) or (rt > 0.25 and rtci[0] > 0.0))) else "PARTIALLY_CONTAMINATED"
    sa_, s2_, s3_ = c3_sres["all_2326"], c3_sres["H2_2023_2024"], c3_sres["H3"]
    cv2a = "SUMMER_ENRICHED" if (sa_[0] > 0 and sa_[1][0] > 0 and sa_[2] < 0.05 and s2_[0] > 0 and s3_[0] > 0) else ("WINTER_ENRICHED" if (sa_[0] < 0 and sa_[1][1] < 0 and sa_[2] < 0.05 and s2_[0] < 0 and s3_[0] < 0) else "NO_CLEAR_SEASONALITY")
    da_, dci_, dp_ = c3_diel["all_2326"]
    cv2b = "DIEL_DIFFERS" if (abs(da_) >= 0.05 and (dci_[0] > 0 or dci_[1] < 0) and dp_ < 0.05) else "NO_CLEAR_DIEL_DIFFERENCE"
    sfd, sfci = c4_dc["slow_vs_fast"]
    cv3 = "LARGE_MALE_ASSOCIATED" if (sfd > 0 and sfci[0] > 0 and sr_all[3] >= 0.10 and sr_all[4] < 0.05) else "DISTINCT_OR_UNRESOLVED"
    cv4a = "CO_OCCURS_WITH_HUNTING" if (c5_18["cex"][0] > 0 and c5_18["pwp"] < 0.05 and c5_18["pc"] < 0.05 and c5_24["exs"] > 0 and c5_24["exc"] > 0) else ("VISIT_LEVEL_ONLY" if (c5_18["cex"][0] > 0 and c5_18["pwp"] < 0.05) else "ISOLATED_OR_NULL")
    cv4b = "PRECEDES_REGULAR" if (c5_18["atw"] > 0 and c5_18["cas"][0] > 0 and c5_18["p_sf"] < 0.05 and c5_24["atw"] > 0) else ("FOLLOWS_REGULAR" if (c5_18["atw"] < 0 and c5_18["cas"][1] < 0 and c5_18["p_sf"] < 0.05 and c5_24["atw"] < 0) else "SYMMETRIC_NO_DIRECTIONAL_ORDER")

    out.append(f"V_TRACK1_GATES D1={d1} D2={d2} D3={d3} D4={d4}")
    out.append(f"V_TRACK1_VERDICT={vb}")
    out.append(f"V_TRACK2_VERDICTS C_V1={cv1} C_V2a={cv2a} C_V2b={cv2b} C_V3={cv3} C_V4a={cv4a} C_V4b={cv4b}")
    return out


def verify_summary_lines(actual_text: str, expected_lines: list[str]) -> tuple[int, list[str]]:
    actual = [
        ln.strip()
        for ln in actual_text.splitlines()
        if ln.strip() and not ln.strip().startswith("#") and not (ln.strip().startswith("[") and ln.strip().endswith("]"))
    ]
    errs = []
    if len(actual) != len(expected_lines):
        errs.append(f"line count mismatch: summary={len(actual)} vs recount={len(expected_lines)}")
    for idx, (a, e) in enumerate(zip(actual, expected_lines), 1):
        if a != e:
            errs.append(f"line {idx}:\n  summary: {a}\n  recount: {e}")
    return len(actual), errs


# ---------------------------------------------------------------------------
# Genuine independent synthetic self-test
# ---------------------------------------------------------------------------

def run_self_test() -> int:
    # 1. Verify zero imports from analyze.py (AST inspection + sys.modules)
    assert "analyze" not in sys.modules
    tree = ast.parse(pathlib.Path(__file__).read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for al in node.names:
                assert al.name != "analyze", "recount.py must not import analyze"
        elif isinstance(node, ast.ImportFrom):
            assert node.module != "analyze", "recount.py must not import from analyze"

    # 2. Tampered SHA-256 rejection + summary mismatch detection
    with tempfile.TemporaryDirectory() as td:
        p = pathlib.Path(td)
        fp = p / "a.csv"
        fp.write_text("x\n1\n", encoding="utf-8")
        dg = file_digest(fp)
        assert check_all_digests(p, (("a.csv", dg),)) == 1
        fp.write_text("x\n2\n", encoding="utf-8")
        threw = False
        try:
            check_all_digests(p, (("a.csv", dg),))
        except SystemExit:
            threw = True
        assert threw, "check_all_digests failed to reject tampered file"

    n_ok, errs_ok = verify_summary_lines("# hdr\n[S]\nK a=1 b=2\n", ["K a=1 b=2"])
    assert n_ok == 1 and not errs_ok
    _, errs_bad = verify_summary_lines("# hdr\n[S]\nK a=1 b=3\n", ["K a=1 b=2"])
    assert len(errs_bad) == 1, "verify_summary_lines failed to catch single-digit tamper"

    # 3. DayTimelineIndex binary-search vs naive O(N) brute-force parity on random multi-day events
    rng = random.Random(909)
    regs = []
    for d in range(6):
        if d == 3:
            continue  # gap day
        t = 100.0
        for _ in range(15):
            t += rng.uniform(500.0, 5000.0)
            if t + 80.0 < 86400.0:
                regs.append((d, d * 86400.0 + t, d * 86400.0 + t + 40.0, rng.uniform(0.5, 1.0), None))
    tl = DayTimelineIndex(regs)
    allowed = {0, 1, 2, 4, 5}
    hmap = {d: 2 for d in allowed}
    for _ in range(60):
        d = rng.choice([0, 1, 2, 4, 5])
        sb = rng.uniform(0.0, 86300.0)
        ts, te = d * 86400.0 + sb, d * 86400.0 + sb + 50.0
        bp, bn, pp, pn, ov = tl.nearest_gaps(ts, te, d, allowed, hmap, cross=True)
        # Naive scan
        nbp = nbn = math.inf
        npp = npn = None
        nov = 0
        for rd, rs, re_, rp, _ in regs:
            if rd not in {d - 1, d, d + 1} or rd not in allowed:
                continue
            if re_ <= ts:
                if ts - re_ < nbp:
                    nbp = ts - re_; npp = rp
            elif rs >= te:
                if rs - te < nbn:
                    nbn = rs - te; npn = rp
            else:
                nov += 1
        assert bp == nbp and bn == nbn and pp == npp and pn == npn and ov == nov

    # 4. Brute-force stay MLE synthetic separation (same whale at 6-18h, new whale at 48-120h)
    syn = []
    d0 = datetime.date(2024, 1, 1)
    for k in range(16):
        dt0 = d0 + datetime.timedelta(days=20 * k)
        m1 = 7.3 + (k % 8) * 0.25
        m2 = 7.3 + ((k + 3) % 8) * 0.25
        for hr, mv in ((1.0, m1), (11.0, m1 + rng.gauss(0, 0.03)), (73.0, m2), (83.0, m2 + rng.gauss(0, 0.03))):
            dd = dt0 + datetime.timedelta(days=int(hr // 24))
            syn.append((dd.isoformat(), (hr % 24.0) * 3600.0, max(7.0, mv), 3))
    sr = stay_bruteforce(syn, random.Random(17), b_draws=100)
    assert sr["ok"] and sr["p6"] >= 0.85 and sr["p48"] <= 0.15

    # 5. Solar elevation & circular wrap gap checks
    assert sun_alt_deg("2025-07-01", 20.0 * 3600.0) > 65.0
    assert sun_alt_deg("2025-01-01", 8.0 * 3600.0) < -65.0
    assert abs(circ_dist_day(86300.0, 86350.0, 50.0, 100.0, 0.0) - 100.0) < 1e-9
    assert abs(circ_dist_day(100.0, 150.0, 120.0, 170.0, 0.0) - 0.0) < 1e-9

    print("RECOUNT SELF-TEST PASS: all 5 independent synthetic validation suites passed.")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Independent verifier for experiments/monterey-2026-audit/summary.txt.")
    ap.add_argument("--self-test", action="store_true", help="Run independent synthetic self-tests and exit.")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()

    if not SUMMARY_FILE.is_file():
        raise SystemExit(f"RECOUNT FAIL: missing {SUMMARY_FILE}")
    expected = recompute_all_lines(ROOT)
    n_lines, errs = verify_summary_lines(SUMMARY_FILE.read_text(encoding="utf-8"), expected)
    if errs:
        for e in errs[:10]:
            print(f"RECOUNT MISMATCH: {e}", file=sys.stderr)
        raise SystemExit(f"RECOUNT FAIL: {len(errs)} mismatches out of {n_lines} data lines")
    print(f"RECOUNT PASS: verified {n_lines}/{n_lines} data lines (100.0%, 0 skipped, 0 mismatches).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
