#!/usr/bin/env python3
"""Independent stdlib-only verifier for experiments/coda-click-count-transitions/results.json.

ZERO imports from score.py. Independently re-parses S19A, S782M, S02, and tools/coda-pairs.csv,
verifies every exact count, observed statistic, LODO range, exact p_rev, stochastic null/CI/p-value
(with an independent RNG seed), boolean gate, and overall verdict.
"""

from __future__ import annotations

import argparse
import collections
import csv
import datetime as dt
import hashlib
import itertools
import json
import math
import os
import pathlib
import random
import sys
from typing import Any

ROOT = pathlib.Path(__file__).resolve().parents[2]
PAIRS_FILE = ROOT / "tools" / "coda-pairs.csv"

EXPECTED_SHA = {
    "S19A": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "S782M": "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
    "S02": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
}

MED_DUP_IDS = {
    135, 136, 137, 138, 139, 140, 141, 142, 143, 144, 145, 146, 147, 148,
    278, 279, 1029, 1030, 1032, 1033, 1034, 1035, 1036, 1037, 1038,
    2976, 3090, 3091, 3092, 3095, 3096, 5917, 6101,
}

IND_SEED = 987654321
IND_PERMS = 1000
IND_BOOT = 1000
IND_REV_MC = 10000


def file_sha256(p: pathlib.Path) -> str:
    digest = hashlib.sha256()
    with p.open("rb") as fh:
        while True:
            buf = fh.read(65536)
            if not buf:
                break
            digest.update(buf)
    return digest.hexdigest()


def read_s19a_excluded_lines() -> set[int]:
    drop: set[int] = set()
    with PAIRS_FILE.open("r", encoding="utf-8", newline="") as fh:
        for rec in csv.DictReader(fh):
            if rec["table"] == "S19A":
                ct = int(rec["click_twice"]) if rec["click_twice"] else 0
                drop.add(ct if ct > 0 else max(int(rec["line"]), int(rec["other_line"])))
    return drop


def read_s19a_dual_focal_lines(csv_file: pathlib.Path) -> set[int]:
    foc: set[int] = set()
    with csv_file.open("r", encoding="utf-8-sig", newline="") as fh:
        for ln, rec in enumerate(csv.DictReader(fh), start=2):
            try:
                if float(rec["Focal"]) == 1.0:
                    foc.add(ln)
            except (ValueError, TypeError):
                continue
    both: set[int] = set()
    with PAIRS_FILE.open("r", encoding="utf-8", newline="") as fh:
        for rec in csv.DictReader(fh):
            if rec["table"] == "S19A":
                la, lb = int(rec["line"]), int(rec["other_line"])
                if la in foc and lb in foc:
                    both.add(la)
                    both.add(lb)
    return both


def extract_icis(rec: dict[str, str], n: int, cap: int) -> tuple[float, ...]:
    out = []
    for k in range(1, min(n - 1, cap) + 1):
        val = rec.get(f"ICI{k}", "")
        if val in ("", None, "NA", "#N/A"):
            out.append(0.0)
        else:
            try:
                out.append(float(val))
            except ValueError:
                out.append(0.0)
    return tuple(out)


def build_s19a(
    csv_file: pathlib.Path,
    gap_s: float,
    drop_dual_focal: bool = False,
) -> tuple[list[tuple[str, list[int]]], int, int]:
    excluded = read_s19a_excluded_lines()
    if drop_dual_focal:
        excluded = excluded | read_s19a_dual_focal_lines(csv_file)
    per_tag: dict[str, list[tuple[float, int, int, tuple[float, ...]]]] = collections.defaultdict(list)
    raw = 0
    with csv_file.open("r", encoding="utf-8-sig", newline="") as fh:
        for ln, rec in enumerate(csv.DictReader(fh), start=2):
            raw += 1
            try:
                if float(rec["Focal"]) != 1.0:
                    continue
            except (ValueError, TypeError):
                continue
            if ln in excluded:
                continue
            try:
                n = int(float(rec["nClicks"]))
                t = float(rec["TsTo"])
            except (ValueError, TypeError):
                continue
            tag = (rec.get("Tag") or "").strip()
            if n < 2 or not math.isfinite(t) or not tag:
                continue
            per_tag[tag].append((t, ln, n, extract_icis(rec, n, 40)))

    kept = 0
    seqs: list[tuple[str, list[int]]] = []
    for tag in sorted(per_tag):
        items = sorted(per_tag[tag], key=lambda x: (x[0], x[1]))
        clean = []
        for it in items:
            if clean:
                pt, _, pn, picis = clean[-1]
                if (it[2] == pn and abs(it[0] - pt) <= 0.05) or (
                    it[0] == pt
                    and len(it[3]) == len(picis)
                    and all(abs(a - b) <= 0.002 for a, b in zip(it[3], picis))
                ):
                    continue
            clean.append(it)
        kept += len(clean)
        if not clean:
            continue
        day = tag[:-1]
        cur = [clean[0][2]]
        for idx in range(1, len(clean)):
            if clean[idx][0] - clean[idx - 1][0] <= gap_s:
                cur.append(clean[idx][2])
            else:
                seqs.append((day, cur))
                cur = [clean[idx][2]]
        seqs.append((day, cur))
    return seqs, raw, kept


def build_s782m(
    csv_file: pathlib.Path,
    loc_only: str | None = None,
    min_cmax: float | None = None,
) -> tuple[list[tuple[str, list[int]]], int, int]:
    per_rec: dict[tuple[str, str, str], list[tuple[int, int, int, tuple[float, ...]]]] = collections.defaultdict(list)
    raw = 0
    with csv_file.open("r", encoding="utf-8-sig", newline="") as fh:
        for ln, rec in enumerate(csv.DictReader(fh), start=2):
            raw += 1
            if (rec.get("codacontam") or "").strip().lower() != "clean":
                continue
            loc = (rec.get("loc") or "").strip()
            if loc not in ("BAL", "HEL"):
                continue
            if loc_only is not None and loc != loc_only:
                continue
            if min_cmax is not None:
                try:
                    cm = float(rec["codamax"])
                except (ValueError, TypeError):
                    continue
                if not math.isfinite(cm) or cm < min_cmax:
                    continue
            try:
                cnum = int(float(rec["codanum"]))
                n = int(float(rec["nclicks"]))
                y, m, d = int(float(rec["year"])), int(float(rec["month"])), int(float(rec["day"]))
            except (ValueError, TypeError):
                continue
            if n < 2 or cnum in MED_DUP_IDS:
                continue
            dkey = f"{loc}:{y:04d}-{m:02d}-{d:02d}"
            fname = (rec.get("file") or "").strip()
            per_rec[(loc, dkey, fname)].append((cnum, ln, n, extract_icis(rec, n, 9)))

    kept = 0
    seqs: list[tuple[str, list[int]]] = []
    for k in sorted(per_rec):
        items = sorted(per_rec[k], key=lambda x: (x[0], x[1]))
        seen = set()
        s = []
        for _, _, n, icis in items:
            sig = (n, icis)
            if sig in seen:
                continue
            seen.add(sig)
            s.append(n)
        kept += len(s)
        if s:
            seqs.append((k[1], s))
    return seqs, raw, kept


def build_s02(csv_file: pathlib.Path) -> tuple[list[tuple[str, list[int]]], int, int]:
    per_enc: dict[tuple[str, str, str], list[tuple[int, int, int, float, tuple[float, ...]]]] = collections.defaultdict(list)
    raw = 0
    with csv_file.open("r", encoding="utf-8-sig", newline="") as fh:
        for ln, rec in enumerate(csv.DictReader(fh), start=2):
            raw += 1
            ds = (rec.get("date") or "").strip()
            if len(ds) != 10 or ds[4] != "-" or ds[7] != "-":
                continue
            try:
                diso = dt.date.fromisoformat(ds).isoformat()
            except ValueError:
                continue
            loc = (rec.get("loc") or "").strip()
            grp = (rec.get("grpvar") or "").strip()
            try:
                n = int(float(rec["nclicks"]))
                cnum = int(float(rec["coda_number"]))
                dur = float(rec["duration"])
            except (ValueError, TypeError):
                continue
            if n < 2 or not math.isfinite(dur):
                continue
            dkey = f"{loc}:{diso}"
            per_enc[(dkey, loc, grp)].append((cnum, ln, n, dur, extract_icis(rec, n, 30)))

    kept = 0
    seqs: list[tuple[str, list[int]]] = []
    for k in sorted(per_enc):
        items = sorted(per_enc[k], key=lambda x: (x[0], x[1]))
        seen = set()
        s = []
        for _, _, n, dur, icis in items:
            sig = (n, dur, icis)
            if sig in seen:
                continue
            seen.add(sig)
            s.append(n)
        kept += len(s)
        if s:
            seqs.append((k[0], s))
    return seqs, raw, kept


def collapse(seq: list[int]) -> list[int]:
    res: list[int] = []
    for v in seq:
        if not res or res[-1] != v:
            res.append(v)
    return res


def valid_chain(arr: list[int]) -> bool:
    return all(arr[i] != arr[i + 1] for i in range(len(arr) - 1))


def mh_move(arr: list[int], rng: random.Random) -> None:
    n = len(arr)
    kind = rng.randrange(3)
    if kind == 0:
        a = rng.randrange(n)
        b = rng.randrange(n - 1)
        if b >= a:
            b += 1
        if a > b:
            a, b = b, a
        va, vb = arr[a], arr[b]
        if va == vb:
            return
        if b == a + 1:
            if (a > 0 and arr[a - 1] == vb) or (b + 1 < n and arr[b + 1] == va):
                return
        else:
            if (
                (a > 0 and arr[a - 1] == vb)
                or arr[a + 1] == vb
                or arr[b - 1] == va
                or (b + 1 < n and arr[b + 1] == va)
            ):
                return
        arr[a], arr[b] = vb, va
    elif kind == 1:
        a = rng.randrange(n)
        b = rng.randrange(n - 1)
        if b >= a:
            b += 1
        if a > b:
            a, b = b, a
        if (a > 0 and arr[a - 1] == arr[b]) or (b + 1 < n and arr[b + 1] == arr[a]):
            return
        arr[a : b + 1] = arr[a : b + 1][::-1]
    else:
        a = rng.randrange(n)
        b = rng.randrange(n - 1)
        if b >= a:
            b += 1
        if 0 < a < n - 1 and arr[a - 1] == arr[a + 1]:
            return
        val = arr[a]
        left = (arr[b - 1] if b - 1 < a else arr[b]) if b > 0 else None
        right = (arr[b] if b < a else arr[b + 1]) if b < n - 1 else None
        if left == val or right == val:
            return
        arr.pop(a)
        arr.insert(b, val)


def quant(sorted_xs: list[float], q: float) -> float:
    pos = (len(sorted_xs) - 1) * q
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return sorted_xs[lo]
    return sorted_xs[lo] * (1.0 - (pos - lo)) + sorted_xs[hi] * (pos - lo)


def verify_block(
    label: str,
    reported: dict[str, Any],
    seqs: list[tuple[str, list[int]]],
    raw_rows: int,
    kept_rows: int,
    rng: random.Random,
) -> float:
    max_exact_diff = 0.0

    def chk_eq(field: str, got: Any, exp: Any) -> None:
        if got != exp:
            raise AssertionError(f"{label}.{field}: expected {exp}, got {got}")

    def chk_close(field: str, got: float, exp: float, tol: float, track_exact: bool = False) -> None:
        nonlocal max_exact_diff
        diff = abs(got - exp)
        if track_exact:
            max_exact_diff = max(max_exact_diff, diff)
        if diff > tol:
            raise AssertionError(f"{label}.{field}: |{got} - {exp}| = {diff} > tol {tol}")

    chk_eq("raw_rows", reported["load_stats"]["raw_rows"], raw_rows)
    chk_eq("kept_rows", reported["load_stats"]["kept_rows"], kept_rows)
    chk_eq("n_sequences", reported["n_sequences"], len(seqs))

    bouts = []
    for dkey, seq in seqs:
        c = collapse(seq)
        if len(c) >= 2:
            bouts.append((dkey, c))

    chk_eq("n_eligible_sequences", reported["n_eligible_sequences"], len(bouts))
    total_jumps = sum(len(c) - 1 for _, c in bouts)
    chk_eq("n_jumps", reported["n_jumps"], total_jumps)

    obs_step_sum = sum(abs(c[i + 1] - c[i]) for _, c in bouts for i in range(len(c) - 1))
    n_up = sum(1 for _, c in bouts for i in range(len(c) - 1) if c[i + 1] > c[i])
    n_down = total_jumps - n_up
    chk_eq("n_up", reported["n_up"], n_up)
    chk_eq("n_down", reported["n_down"], n_down)

    obs_mean = obs_step_sum / total_jumps
    a_up = (n_up - n_down) / total_jumps
    chk_close("obs_mean_abs_step", reported["obs_mean_abs_step"], obs_mean, 1e-12, track_exact=True)
    chk_close("a_up", reported["a_up"], a_up, 1e-12, track_exact=True)

    # Exact step-size fractions
    obs_f1 = sum(1 for _, c in bouts for i in range(len(c) - 1) if abs(c[i + 1] - c[i]) == 1) / total_jumps
    obs_f2 = sum(1 for _, c in bouts for i in range(len(c) - 1) if abs(c[i + 1] - c[i]) == 2) / total_jumps
    obs_f3 = sum(1 for _, c in bouts for i in range(len(c) - 1) if abs(c[i + 1] - c[i]) >= 3) / total_jumps
    chk_close("obs_frac_step1", reported["step_size_profile"]["obs_frac_step1"], obs_f1, 1e-12, track_exact=True)
    chk_close("obs_frac_step2", reported["step_size_profile"]["obs_frac_step2"], obs_f2, 1e-12, track_exact=True)
    chk_close("obs_frac_step3plus", reported["step_size_profile"]["obs_frac_step3plus"], obs_f3, 1e-12, track_exact=True)

    # Independent permutation null
    perm_totals = [0] * IND_PERMS
    bout_null_means: list[float] = []
    for _, c in bouts:
        L = len(c)
        if L == 2:
            s = abs(c[1] - c[0])
            for m in range(IND_PERMS):
                perm_totals[m] += s
            bout_null_means.append(float(s))
            continue
        arr = list(c)
        ok = False
        for _ in range(40):
            rng.shuffle(arr)
            if valid_chain(arr):
                ok = True
                break
        bsum = 0
        if ok:
            s0 = sum(abs(arr[i + 1] - arr[i]) for i in range(L - 1))
            perm_totals[0] += s0
            bsum += s0
            fallback = False
            for m in range(1, IND_PERMS):
                got_valid = False
                for _ in range(40):
                    rng.shuffle(arr)
                    if valid_chain(arr):
                        got_valid = True
                        break
                if not got_valid:
                    fallback = True
                    arr = list(c)
                    for m2 in range(m, IND_PERMS):
                        for _ in range(4 * L):
                            mh_move(arr, rng)
                        sm = sum(abs(arr[i + 1] - arr[i]) for i in range(L - 1))
                        perm_totals[m2] += sm
                        bsum += sm
                    break
                sm = sum(abs(arr[i + 1] - arr[i]) for i in range(L - 1))
                perm_totals[m] += sm
                bsum += sm
            _ = fallback
        else:
            arr = list(c)
            for m in range(IND_PERMS):
                for _ in range(4 * L):
                    mh_move(arr, rng)
                sm = sum(abs(arr[i + 1] - arr[i]) for i in range(L - 1))
                perm_totals[m] += sm
                bsum += sm
        bout_null_means.append(bsum / IND_PERMS)

    null_mean = sum(perm_totals) / (IND_PERMS * total_jumps)
    delta = obs_mean - null_mean
    # Tolerance scaled for independent Monte Carlo draw
    chk_close("null_mean_abs_step", reported["null_mean_abs_step"], null_mean, 0.02)
    chk_close("delta_step", reported["delta_step"], delta, 0.02)

    perm_means = [pt / total_jumps for pt in perm_totals]
    p_step = (1 + sum(1 for pm in perm_means if abs(pm - null_mean) >= abs(delta) - 1e-15)) / (IND_PERMS + 1)
    # Check p-value agreement (same side of 0.01 and within MC tolerance)
    chk_eq("p_step_lt_001", reported["p_step_two_sided"] < 0.01, p_step < 0.01)
    chk_close("p_step_two_sided", reported["p_step_two_sided"], p_step, 0.04)

    # Date-level aggregation
    by_date: dict[str, list[float]] = {}
    for (dkey, c), nm in zip(bouts, bout_null_means):
        if dkey not in by_date:
            by_date[dkey] = [0.0, 0.0, 0.0, 0.0]  # jumps, obs_s, null_s, ud
        j = len(c) - 1
        os_ = sum(abs(c[i + 1] - c[i]) for i in range(j))
        up_ = sum(1 for i in range(j) if c[i + 1] > c[i])
        by_date[dkey][0] += j
        by_date[dkey][1] += os_
        by_date[dkey][2] += nm
        by_date[dkey][3] += 2 * up_ - j

    dates = sorted(by_date)
    chk_eq("n_dates", reported["n_dates"], len(dates))

    # Exact A_up LODO check
    tot_ud = sum(by_date[d][3] for d in dates)
    a_lodo = [(tot_ud - by_date[d][3]) / (total_jumps - by_date[d][0]) for d in dates]
    chk_close("a_up_lodo_min", reported["a_up_lodo"][0], min(a_lodo), 1e-12, track_exact=True)
    chk_close("a_up_lodo_max", reported["a_up_lodo"][1], max(a_lodo), 1e-12, track_exact=True)

    # Delta LODO check (with MC tolerance for null_s)
    tot_obs = sum(by_date[d][1] for d in dates)
    tot_null = sum(by_date[d][2] for d in dates)
    d_lodo = [
        ((tot_obs - by_date[d][1]) - (tot_null - by_date[d][2])) / (total_jumps - by_date[d][0])
        for d in dates
    ]
    chk_close("delta_step_lodo_min", reported["delta_step_lodo"][0], min(d_lodo), 0.025)
    chk_close("delta_step_lodo_max", reported["delta_step_lodo"][1], max(d_lodo), 0.025)

    # Exact/MC within-date time-reversal sign-flip p_rev
    nz = [int(by_date[d][3]) for d in dates if int(by_date[d][3]) != 0]
    chk_eq("k_nonzero_dates", reported["k_nonzero_dates"], len(nz))
    obs_ud = abs(sum(nz))
    if len(nz) <= 20:
        # Independent brute-force bitmask enumeration for K <= 20
        ge = 0
        total_masks = 1 << len(nz)
        for mask in range(total_masks):
            s = 0
            for bit, val in enumerate(nz):
                s += val if (mask >> bit) & 1 else -val
            if abs(s) >= obs_ud:
                ge += 1
        p_rev = ge / total_masks
        chk_eq("p_rev_method", reported["p_rev_method"], "exact")
        chk_close("p_rev", reported["p_rev"], p_rev, 1e-12, track_exact=True)
    else:
        ge = 0
        for _ in range(IND_REV_MC):
            s = sum(v if rng.random() < 0.5 else -v for v in nz)
            if abs(s) >= obs_ud:
                ge += 1
        p_rev = (1 + ge) / (IND_REV_MC + 1)
        chk_eq("p_rev_method", reported["p_rev_method"], "mc")
        chk_close("p_rev", reported["p_rev"], p_rev, 0.025)
        chk_eq("p_rev_lt_001", reported["p_rev"] < 0.01, p_rev < 0.01)

    # Independent date-cluster bootstrap CI
    vals = [by_date[d] for d in dates]
    bd = []
    ba = []
    nd = len(vals)
    for _ in range(IND_BOOT):
        sj = so = sn = su = 0.0
        for _ in range(nd):
            j, o, n_, u = vals[rng.randrange(nd)]
            sj += j
            so += o
            sn += n_
            su += u
        bd.append((so - sn) / sj)
        ba.append(su / sj)
    bd.sort()
    ba.sort()
    d_ci = [quant(bd, 0.025), quant(bd, 0.975)]
    a_ci = [quant(ba, 0.025), quant(ba, 0.975)]
    # Check CI agreement within bootstrap MC tolerance
    ci_tol = 0.08 if nd < 20 else 0.025
    chk_close("delta_step_ci95_lo", reported["delta_step_ci95"][0], d_ci[0], ci_tol)
    chk_close("delta_step_ci95_hi", reported["delta_step_ci95"][1], d_ci[1], ci_tol)
    chk_close("a_up_ci95_lo", reported["a_up_ci95"][0], a_ci[0], ci_tol)
    chk_close("a_up_ci95_hi", reported["a_up_ci95"][1], a_ci[1], ci_tol)

    # Re-verify boolean gates strictly from reported numbers
    loc_rep = (
        reported["delta_step"] < 0.0
        and reported["p_step_two_sided"] < 0.01
        and reported["delta_step_ci95"][1] < 0.0
        and reported["delta_step_lodo"][1] < 0.0
    )
    a_lodo_ok = (
        (reported["a_up"] > 0.0 and reported["a_up_lodo"][0] > 0.0)
        or (reported["a_up"] < 0.0 and reported["a_up_lodo"][1] < 0.0)
    )
    asym_rep = (
        reported["p_rev"] < 0.01
        and (
            (reported["a_up"] > 0.0 and reported["a_up_ci95"][0] > 0.0)
            or (reported["a_up"] < 0.0 and reported["a_up_ci95"][1] < 0.0)
        )
        and a_lodo_ok
    )
    chk_eq("locality_replicated", reported["locality_replicated"], loc_rep)
    chk_eq("asymmetry_replicated", reported["asymmetry_replicated"], asym_rep)
    return max_exact_diff


def verify_exact_block(
    label: str,
    reported: dict[str, Any],
    seqs: list[tuple[str, list[int]]],
    raw_rows: int,
    kept_rows: int,
    rng: random.Random,
) -> float:
    max_exact_diff = 0.0
    if reported["load_stats"]["raw_rows"] != raw_rows or reported["load_stats"]["kept_rows"] != kept_rows:
        raise AssertionError(f"{label}: row counts mismatch")
    bouts = []
    for dk, seq in seqs:
        c = collapse(seq)
        if len(c) >= 2:
            bouts.append((dk, c))
    if reported["n_eligible_sequences"] != len(bouts):
        raise AssertionError(f"{label}: n_eligible_sequences mismatch")
    total_jumps = sum(len(c) - 1 for _, c in bouts)
    if reported["n_jumps"] != total_jumps:
        raise AssertionError(f"{label}: n_jumps mismatch")

    obs_sum = 0.0
    null_sum = 0.0
    by_date: dict[str, list[float]] = {}
    for dk, c in bouts:
        L = len(c)
        j = L - 1
        os_ = sum(abs(c[i + 1] - c[i]) for i in range(j))
        if L == 2:
            ns_ = float(os_)
        else:
            v_cnt = 0
            v_sum = 0
            for perm in itertools.permutations(c):
                if all(perm[i] != perm[i + 1] for i in range(j)):
                    v_cnt += 1
                    v_sum += sum(abs(perm[i + 1] - perm[i]) for i in range(j))
            ns_ = v_sum / v_cnt
        obs_sum += os_
        null_sum += ns_
        if dk not in by_date:
            by_date[dk] = [0.0, 0.0, 0.0]
        by_date[dk][0] += j
        by_date[dk][1] += os_
        by_date[dk][2] += ns_

    obs_mean = obs_sum / total_jumps
    null_mean = null_sum / total_jumps
    delta = obs_mean - null_mean
    for field, got, exp in [
        ("obs_mean_abs_step", reported["obs_mean_abs_step"], obs_mean),
        ("exact_null_mean_abs_step", reported["exact_null_mean_abs_step"], null_mean),
        ("delta_step", reported["delta_step"], delta),
    ]:
        diff = abs(got - exp)
        max_exact_diff = max(max_exact_diff, diff)
        if diff > 1e-12:
            raise AssertionError(f"{label}.{field}: |{got} - {exp}| = {diff} > 1e-12")

    dates = sorted(by_date)
    lodo = [
        ((obs_sum - by_date[d][1]) - (null_sum - by_date[d][2])) / (total_jumps - by_date[d][0])
        for d in dates
    ]
    for idx, exp in enumerate([min(lodo), max(lodo)]):
        diff = abs(reported["delta_step_lodo"][idx] - exp)
        max_exact_diff = max(max_exact_diff, diff)
        if diff > 1e-12:
            raise AssertionError(f"{label}.lodo[{idx}]: diff={diff}")

    vals = [by_date[d] for d in dates]
    nd = len(vals)
    bd = []
    for _ in range(IND_BOOT):
        sj = so = sn = 0.0
        for _ in range(nd):
            j, o, n_ = vals[rng.randrange(nd)]
            sj += j
            so += o
            sn += n_
        bd.append((so - sn) / sj)
    bd.sort()
    ci = [quant(bd, 0.025), quant(bd, 0.975)]
    if abs(reported["delta_step_ci95"][0] - ci[0]) > 0.08 or abs(reported["delta_step_ci95"][1] - ci[1]) > 0.08:
        raise AssertionError(f"{label}.ci95 mismatch: reported={reported['delta_step_ci95']} vs {ci}")
    if reported["ci95_excludes_zero"] != (reported["delta_step_ci95"][1] < 0.0):
        raise AssertionError(f"{label}.ci95_excludes_zero mismatch")
    return max_exact_diff


def main() -> None:
    ap = argparse.ArgumentParser(description="Independent verifier for coda click-count transitions.")
    ap.add_argument(
        "--data-dir",
        type=pathlib.Path,
        default=pathlib.Path(os.environ.get("WHALES2HUMAN_INPUTS", str(pathlib.Path.home() / "whales2human-inputs"))),
    )
    ap.add_argument(
        "--results",
        type=pathlib.Path,
        default=pathlib.Path(__file__).resolve().with_name("results.json"),
    )
    args = ap.parse_args()

    res = json.loads(args.results.read_text(encoding="utf-8"))

    p_s19a = args.data_dir / "S19A" / "dswp-2014-2016-retagged-maor-2025.csv"
    p_s782m = args.data_dir / "S782M" / "data_MedSpermWhales_AnalysedCodas.csv"
    p_s02 = args.data_dir / "S02" / "pacific_coda_data.csv"

    for key, path in [("S19A", p_s19a), ("S782M", p_s782m), ("S02", p_s02)]:
        h = file_sha256(path)
        if h != EXPECTED_SHA[key] or res["inputs_sha256"][key] != h:
            raise AssertionError(f"SHA mismatch for {key}: {h}")

    rng = random.Random(IND_SEED)
    max_diff = 0.0

    s19a_10 = build_s19a(p_s19a, 10.0)
    s782m_all = build_s782m(p_s782m)
    s782m_bal = build_s782m(p_s782m, loc_only="BAL")
    s782m_hel = build_s782m(p_s782m, loc_only="HEL")

    checks = [
        ("S19A", res["primary"]["S19A"], s19a_10),
        ("S19A_gap5s", res["sensitivity"]["S19A_gap5s"], build_s19a(p_s19a, 5.0)),
        ("S19A_gap20s", res["sensitivity"]["S19A_gap20s"], build_s19a(p_s19a, 20.0)),
        ("S782M", res["primary"]["S782M"], s782m_all),
        ("S782M_BAL", res["sensitivity"]["S782M_BAL"], s782m_bal),
        ("S782M_HEL", res["sensitivity"]["S782M_HEL"], s782m_hel),
        ("S782M_codamax_ge_080", res["sensitivity"]["S782M_codamax_ge_080"], build_s782m(p_s782m, min_cmax=0.80)),
        ("S02", res["secondary"]["S02"], build_s02(p_s02)),
    ]

    if "posthoc_sensitivities" in res:
        ph = res["posthoc_sensitivities"]
        checks.extend(
            [
                ("PH:S19A_drop_dual_focal", ph["S19A_drop_dual_focal"], build_s19a(p_s19a, 10.0, drop_dual_focal=True)),
                ("PH:S19A_robust_null", ph["S19A_robust_null"], s19a_10),
                ("PH:S782M_robust_null", ph["S782M_robust_null"], s782m_all),
                ("PH:S782M_BAL_robust_null", ph["S782M_BAL_robust_null"], s782m_bal),
                ("PH:S782M_HEL_robust_null", ph["S782M_HEL_robust_null"], s782m_hel),
            ]
        )

    for label, rep_block, (seqs, raw_n, kept_n) in checks:
        d = verify_block(label, rep_block, seqs, raw_n, kept_n, rng)
        max_diff = max(max_diff, d)

    n_blocks = len(checks)
    if "posthoc_sensitivities" in res and "S19A_exact_null" in res["posthoc_sensitivities"]:
        d_ex = verify_exact_block(
            "PH:S19A_exact_null", res["posthoc_sensitivities"]["S19A_exact_null"], s19a_10[0], s19a_10[1], s19a_10[2], rng
        )
        max_diff = max(max_diff, d_ex)
        n_blocks += 1

    # Re-verify overall verdict & destination
    s19a_ok = res["primary"]["S19A"]["locality_replicated"]
    s782m_ok = res["primary"]["S782M"]["locality_replicated"]
    if not (s19a_ok and s782m_ok):
        exp_v, exp_d = "HETEROGENEOUS_OR_NULL", "theories/failed/coda-click-count-transitions.md"
    else:
        same_sign = (
            (res["primary"]["S19A"]["a_up"] > 0 and res["primary"]["S782M"]["a_up"] > 0)
            or (res["primary"]["S19A"]["a_up"] < 0 and res["primary"]["S782M"]["a_up"] < 0)
        )
        if res["primary"]["S19A"]["asymmetry_replicated"] and res["primary"]["S782M"]["asymmetry_replicated"] and same_sign:
            exp_v, exp_d = "LOCAL_ASYMMETRIC", "theories/current/coda-click-count-transitions.md"
        else:
            exp_v, exp_d = "LOCAL_SYMMETRIC", "theories/current/coda-click-count-transitions.md"

    if res["verdict"] != exp_v or res["destination"] != exp_d:
        raise AssertionError(f"Verdict/destination mismatch: got ({res['verdict']}, {res['destination']}), expected ({exp_v}, {exp_d})")

    print(f"CHECK_PASS verdict={res['verdict']} max_exact_diff={max_diff:.3e} blocks={n_blocks}")


if __name__ == "__main__":
    main()
