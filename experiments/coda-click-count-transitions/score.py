#!/usr/bin/env python3
"""Pre-registered scorer for coda click-count jump locality and up-vs-down asymmetry.

Standard library only (Python 3.11+). Implements the frozen plan in
experiments/coda-click-count-transitions/plan.md.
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

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
CODA_PAIRS_CSV = REPO_ROOT / "tools" / "coda-pairs.csv"

PINNED_SHA256 = {
    "S19A": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "S782M": "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
    "S02": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
}

# T-3340 second-view codanum list for S782M (includes all 19 exact-duplicate Balearic rows
# plus 14 near-duplicate re-marked rows, preserving the first row of each pair).
T3340_SECOND_CODANUMS: frozenset[int] = frozenset(
    list(range(135, 149))
    + [278, 279, 1029, 1030]
    + list(range(1032, 1039))
    + [2976, 3090, 3091, 3092, 3095, 3096, 5917, 6101]
)

SEED = 20261228
N_PERMS = 2000
N_BOOT = 2000
N_REV_MC = 20000
REJECTION_TRIES = 50


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_sha(path: pathlib.Path, expected: str, label: str) -> str:
    actual = sha256_file(path)
    if actual != expected:
        raise ValueError(f"SHA-256 mismatch for {label} ({path}): expected {expected}, got {actual}")
    return actual


def load_s19a_second_lines(coda_pairs_path: pathlib.Path = CODA_PAIRS_CSV) -> set[int]:
    """Return 1-indexed file line numbers to exclude for S19A (header = line 1)."""
    second: set[int] = set()
    with coda_pairs_path.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            if row["table"] != "S19A":
                continue
            ct = int(row["click_twice"] or 0)
            line_a = int(row["line"])
            line_b = int(row["other_line"])
            second.add(ct if ct else max(line_a, line_b))
    return second


def load_s19a_dual_focal_lines(
    csv_path: pathlib.Path,
    coda_pairs_path: pathlib.Path = CODA_PAIRS_CSV,
) -> tuple[set[int], int]:
    """Return (all 1-indexed lines in S19A pairs where BOTH rows have Focal == 1, pair count)."""
    focal_lines: set[int] = set()
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        for line_no, row in enumerate(csv.DictReader(f), start=2):
            try:
                if float(row["Focal"]) == 1.0:
                    focal_lines.add(line_no)
            except (ValueError, TypeError):
                continue
    dual_lines: set[int] = set()
    n_pairs = 0
    with coda_pairs_path.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            if row["table"] != "S19A":
                continue
            la = int(row["line"])
            lb = int(row["other_line"])
            if la in focal_lines and lb in focal_lines:
                n_pairs += 1
                dual_lines.add(la)
                dual_lines.add(lb)
    return dual_lines, n_pairs


def parse_ici_tuple(row: dict[str, str], nclicks: int, max_cols: int) -> tuple[float, ...]:
    vals: list[float] = []
    limit = min(nclicks - 1, max_cols)
    for k in range(1, limit + 1):
        raw = row.get(f"ICI{k}", "")
        try:
            v = float(raw) if raw not in ("", None, "NA", "#N/A") else 0.0
        except ValueError:
            v = 0.0
        vals.append(v)
    return tuple(vals)


def load_s19a_sequences(
    csv_path: pathlib.Path,
    gap_threshold_s: float = 10.0,
    drop_dual_focal: bool = False,
) -> tuple[list[tuple[str, list[int]]], dict[str, int]]:
    """Load S19A focal codas, deduplicate cross-tag & single-tag, segment bouts."""
    second_lines = load_s19a_second_lines()
    dual_focal_lines: set[int] = set()
    n_dual_pairs = 0
    if drop_dual_focal:
        dual_focal_lines, n_dual_pairs = load_s19a_dual_focal_lines(csv_path)
    stats = {
        "raw_rows": 0,
        "dropped_non_focal": 0,
        "dropped_cross_tag_dup": 0,
        "dropped_invalid_fields": 0,
        "dropped_single_tag_dup": 0,
        "kept_rows": 0,
    }
    if drop_dual_focal:
        stats["dropped_dual_focal_first_copy"] = 0
        stats["n_dual_focal_pairs"] = n_dual_pairs
    by_tag: dict[str, list[dict[str, Any]]] = collections.defaultdict(list)
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for line_no, row in enumerate(reader, start=2):
            stats["raw_rows"] += 1
            try:
                focal = float(row["Focal"])
            except (ValueError, TypeError):
                stats["dropped_non_focal"] += 1
                continue
            if focal != 1.0:
                stats["dropped_non_focal"] += 1
                continue
            if line_no in second_lines:
                stats["dropped_cross_tag_dup"] += 1
                continue
            if drop_dual_focal and line_no in dual_focal_lines:
                stats["dropped_dual_focal_first_copy"] += 1
                continue
            try:
                nclicks = int(float(row["nClicks"]))
                tsto = float(row["TsTo"])
            except (ValueError, TypeError):
                stats["dropped_invalid_fields"] += 1
                continue
            if nclicks < 2 or not math.isfinite(tsto):
                stats["dropped_invalid_fields"] += 1
                continue
            tag = (row.get("Tag") or "").strip()
            if not tag:
                stats["dropped_invalid_fields"] += 1
                continue
            icis = parse_ici_tuple(row, nclicks, 40)
            by_tag[tag].append(
                {
                    "line": line_no,
                    "tag": tag,
                    "date_key": tag[:-1],
                    "tsto": tsto,
                    "n": nclicks,
                    "icis": icis,
                }
            )

    sequences: list[tuple[str, list[int]]] = []
    for tag in sorted(by_tag):
        rows = sorted(by_tag[tag], key=lambda r: (r["tsto"], r["line"]))
        deduped: list[dict[str, Any]] = []
        for r in rows:
            is_dup = False
            if deduped:
                prev = deduped[-1]
                dt_s = abs(r["tsto"] - prev["tsto"])
                if r["n"] == prev["n"] and dt_s <= 0.05:
                    is_dup = True
                elif (
                    r["tsto"] == prev["tsto"]
                    and len(r["icis"]) == len(prev["icis"])
                    and all(abs(a - b) <= 0.002 for a, b in zip(r["icis"], prev["icis"]))
                ):
                    is_dup = True
            if is_dup:
                stats["dropped_single_tag_dup"] += 1
            else:
                deduped.append(r)
        stats["kept_rows"] += len(deduped)
        if not deduped:
            continue
        cur_bout: list[int] = [deduped[0]["n"]]
        date_key = deduped[0]["date_key"]
        for i in range(1, len(deduped)):
            if deduped[i]["tsto"] - deduped[i - 1]["tsto"] <= gap_threshold_s:
                cur_bout.append(deduped[i]["n"])
            else:
                sequences.append((date_key, cur_bout))
                cur_bout = [deduped[i]["n"]]
        sequences.append((date_key, cur_bout))

    return sequences, stats


def load_s782m_sequences(
    csv_path: pathlib.Path,
    loc_filter: str | None = None,
    min_codamax: float | None = None,
) -> tuple[list[tuple[str, list[int]]], dict[str, int]]:
    """Load S782M clean codas, deduplicate T-3340 + exact dups, group by recording file."""
    stats = {
        "raw_rows": 0,
        "dropped_contaminated": 0,
        "dropped_loc_filter": 0,
        "dropped_codamax_filter": 0,
        "dropped_t3340_dup": 0,
        "dropped_exact_dup": 0,
        "dropped_invalid_fields": 0,
        "kept_rows": 0,
    }
    by_file: dict[tuple[str, str, str], list[dict[str, Any]]] = collections.defaultdict(list)
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for line_no, row in enumerate(reader, start=2):
            stats["raw_rows"] += 1
            if (row.get("codacontam") or "").strip().lower() != "clean":
                stats["dropped_contaminated"] += 1
                continue
            loc = (row.get("loc") or "").strip()
            if loc not in ("BAL", "HEL"):
                stats["dropped_invalid_fields"] += 1
                continue
            if loc_filter is not None and loc != loc_filter:
                stats["dropped_loc_filter"] += 1
                continue
            if min_codamax is not None:
                try:
                    cmax = float(row["codamax"])
                except (ValueError, TypeError):
                    stats["dropped_codamax_filter"] += 1
                    continue
                if not math.isfinite(cmax) or cmax < min_codamax:
                    stats["dropped_codamax_filter"] += 1
                    continue
            try:
                codanum = int(float(row["codanum"]))
                nclicks = int(float(row["nclicks"]))
                yr = int(float(row["year"]))
                mo = int(float(row["month"]))
                dy = int(float(row["day"]))
            except (ValueError, TypeError):
                stats["dropped_invalid_fields"] += 1
                continue
            if nclicks < 2:
                stats["dropped_invalid_fields"] += 1
                continue
            if codanum in T3340_SECOND_CODANUMS:
                stats["dropped_t3340_dup"] += 1
                continue
            date_iso = f"{yr:04d}-{mo:02d}-{dy:02d}"
            date_key = f"{loc}:{date_iso}"
            rec_file = (row.get("file") or "").strip()
            icis = parse_ici_tuple(row, nclicks, 9)
            by_file[(loc, date_key, rec_file)].append(
                {
                    "line": line_no,
                    "codanum": codanum,
                    "n": nclicks,
                    "icis": icis,
                }
            )

    sequences: list[tuple[str, list[int]]] = []
    for key in sorted(by_file):
        _, date_key, _ = key
        rows = sorted(by_file[key], key=lambda r: (r["codanum"], r["line"]))
        seen_exact: set[tuple[int, tuple[float, ...]]] = set()
        seq: list[int] = []
        for r in rows:
            sig = (r["n"], r["icis"])
            if sig in seen_exact:
                stats["dropped_exact_dup"] += 1
                continue
            seen_exact.add(sig)
            seq.append(r["n"])
        stats["kept_rows"] += len(seq)
        if seq:
            sequences.append((date_key, seq))

    return sequences, stats


def valid_iso_date(s: str) -> str | None:
    s = (s or "").strip()
    if len(s) != 10 or s[4] != "-" or s[7] != "-":
        return None
    try:
        parsed = dt.date.fromisoformat(s)
    except ValueError:
        return None
    return parsed.isoformat()


def load_s02_sequences(
    csv_path: pathlib.Path,
) -> tuple[list[tuple[str, list[int]]], dict[str, int]]:
    """Load S02 Pacific codas (encounter-order without timestamps), exact-deduplicated."""
    stats = {
        "raw_rows": 0,
        "dropped_bad_date": 0,
        "dropped_invalid_fields": 0,
        "dropped_exact_dup": 0,
        "kept_rows": 0,
    }
    by_enc: dict[tuple[str, str, str], list[dict[str, Any]]] = collections.defaultdict(list)
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for line_no, row in enumerate(reader, start=2):
            stats["raw_rows"] += 1
            date_iso = valid_iso_date(row.get("date", ""))
            if date_iso is None:
                stats["dropped_bad_date"] += 1
                continue
            loc = (row.get("loc") or "").strip()
            grpvar = (row.get("grpvar") or "").strip()
            try:
                nclicks = int(float(row["nclicks"]))
                coda_num = int(float(row["coda_number"]))
                duration = float(row["duration"])
            except (ValueError, TypeError):
                stats["dropped_invalid_fields"] += 1
                continue
            if nclicks < 2 or not math.isfinite(duration):
                stats["dropped_invalid_fields"] += 1
                continue
            icis = parse_ici_tuple(row, nclicks, 30)
            date_key = f"{loc}:{date_iso}"
            by_enc[(date_key, loc, grpvar)].append(
                {
                    "line": line_no,
                    "coda_number": coda_num,
                    "n": nclicks,
                    "duration": duration,
                    "icis": icis,
                }
            )

    sequences: list[tuple[str, list[int]]] = []
    for key in sorted(by_enc):
        date_key = key[0]
        rows = sorted(by_enc[key], key=lambda r: (r["coda_number"], r["line"]))
        seen_exact: set[tuple[int, float, tuple[float, ...]]] = set()
        seq: list[int] = []
        for r in rows:
            sig = (r["n"], r["duration"], r["icis"])
            if sig in seen_exact:
                stats["dropped_exact_dup"] += 1
                continue
            seen_exact.add(sig)
            seq.append(r["n"])
        stats["kept_rows"] += len(seq)
        if seq:
            sequences.append((date_key, seq))

    return sequences, stats


def run_collapse(seq: list[int]) -> list[int]:
    if not seq:
        return []
    out = [seq[0]]
    for x in seq[1:]:
        if x != out[-1]:
            out.append(x)
    return out


def has_no_adjacent_equal(seq: list[int]) -> bool:
    for i in range(len(seq) - 1):
        if seq[i] == seq[i + 1]:
            return False
    return True


def mcmc_step_valid_jump_chain(state: list[int], rng: random.Random) -> None:
    """One symmetric MH step preserving uniform stationary distribution on valid jump chains."""
    L = len(state)
    move = rng.randrange(3)
    if move == 0:
        # Swap two distinct indices i < j
        i = rng.randrange(L)
        j = rng.randrange(L - 1)
        if j >= i:
            j += 1
        if i > j:
            i, j = j, i
        a, b = state[i], state[j]
        if a == b:
            return
        if j == i + 1:
            if i > 0 and state[i - 1] == b:
                return
            if j + 1 < L and state[j + 1] == a:
                return
        else:
            if i > 0 and state[i - 1] == b:
                return
            if state[i + 1] == b:
                return
            if state[j - 1] == a:
                return
            if j + 1 < L and state[j + 1] == a:
                return
        state[i], state[j] = b, a
    elif move == 1:
        # Reverse subarray [i..j]
        i = rng.randrange(L)
        j = rng.randrange(L - 1)
        if j >= i:
            j += 1
        if i > j:
            i, j = j, i
        if i > 0 and state[i - 1] == state[j]:
            return
        if j + 1 < L and state[j + 1] == state[i]:
            return
        state[i : j + 1] = reversed(state[i : j + 1])
    else:
        # Remove index i and reinsert so it sits at index p != i
        i = rng.randrange(L)
        p = rng.randrange(L - 1)
        if p >= i:
            p += 1
        # Check removal site doesn't create adjacent equal
        if 0 < i < L - 1 and state[i - 1] == state[i + 1]:
            return
        val = state[i]
        # Determine neighbors at target position p after removing i
        # In the shortened list of length L-1, element will be inserted at index p.
        # Left neighbor in shortened list is index p-1; right neighbor is index p.
        def short_at(idx: int) -> int:
            return state[idx] if idx < i else state[idx + 1]

        if p > 0 and short_at(p - 1) == val:
            return
        if p < L - 1 and short_at(p) == val:
            return
        state.pop(i)
        state.insert(p, val)


def sum_abs_steps(chain: list[int]) -> int:
    return sum(abs(chain[i + 1] - chain[i]) for i in range(len(chain) - 1))


def step_size_counts(chain: list[int]) -> tuple[int, int, int]:
    c1 = c2 = c3p = 0
    for i in range(len(chain) - 1):
        d = abs(chain[i + 1] - chain[i])
        if d == 1:
            c1 += 1
        elif d == 2:
            c2 += 1
        else:
            c3p += 1
    return c1, c2, c3p


def simulate_bout_null_sums(
    chain: list[int],
    n_perms: int,
    rng: random.Random,
) -> tuple[list[int], bool, tuple[float, float, float]]:
    """Return length-n_perms list of null sum(|step|) for one bout, whether MCMC was used,
    and mean null counts of (|d|==1, |d|==2, |d|>=3)."""
    L = len(chain)
    if L == 2:
        s = abs(chain[1] - chain[0])
        c1, c2, c3p = step_size_counts(chain)
        return [s] * n_perms, False, (float(c1), float(c2), float(c3p))

    # Quick feasibility probe for exact rejection sampling
    work = list(chain)
    use_mcmc = False
    probe_ok = False
    for _ in range(REJECTION_TRIES):
        rng.shuffle(work)
        if has_no_adjacent_equal(work):
            probe_ok = True
            break
    if not probe_ok:
        use_mcmc = True

    sums: list[int] = [0] * n_perms
    tot_c1 = tot_c2 = tot_c3p = 0

    if not use_mcmc:
        # First draw already succeeded in probe
        sums[0] = sum_abs_steps(work)
        c1, c2, c3p = step_size_counts(work)
        tot_c1 += c1
        tot_c2 += c2
        tot_c3p += c3p
        for m in range(1, n_perms):
            found = False
            for _ in range(REJECTION_TRIES):
                rng.shuffle(work)
                if has_no_adjacent_equal(work):
                    found = True
                    break
            if not found:
                # Fall back to MCMC for remaining draws on this bout
                use_mcmc = True
                state = list(chain)
                steps_per_draw = 4 * L
                for m2 in range(m, n_perms):
                    for _ in range(steps_per_draw):
                        mcmc_step_valid_jump_chain(state, rng)
                    sums[m2] = sum_abs_steps(state)
                    c1, c2, c3p = step_size_counts(state)
                    tot_c1 += c1
                    tot_c2 += c2
                    tot_c3p += c3p
                break
            sums[m] = sum_abs_steps(work)
            c1, c2, c3p = step_size_counts(work)
            tot_c1 += c1
            tot_c2 += c2
            tot_c3p += c3p
    else:
        state = list(chain)
        steps_per_draw = 4 * L
        for m in range(n_perms):
            for _ in range(steps_per_draw):
                mcmc_step_valid_jump_chain(state, rng)
            sums[m] = sum_abs_steps(state)
            c1, c2, c3p = step_size_counts(state)
            tot_c1 += c1
            tot_c2 += c2
            tot_c3p += c3p

    return sums, use_mcmc, (tot_c1 / n_perms, tot_c2 / n_perms, tot_c3p / n_perms)


def simulate_bout_null_sums_robust(
    chain: list[int],
    n_perms: int,
    rng: random.Random,
    max_tries: int = 500,
    burn_mult: int = 40,
    thin_mult: int = 8,
    n_restarts: int = 4,
) -> tuple[list[int], bool, tuple[float, float, float]]:
    """Post-hoc robust null sampler: up to 500 rejection tries per draw (never switching the
    remaining bout on one failure) when an initial 50-try probe succeeds; otherwise 4 independent
    restarts with 40*L burn-in and 8*L thinning per draw."""
    L = len(chain)
    if L == 2:
        s = abs(chain[1] - chain[0])
        c1, c2, c3p = step_size_counts(chain)
        return [s] * n_perms, False, (float(c1), float(c2), float(c3p))

    work = list(chain)
    probe_ok = False
    for _ in range(REJECTION_TRIES):
        rng.shuffle(work)
        if has_no_adjacent_equal(work):
            probe_ok = True
            break

    sums: list[int] = [0] * n_perms
    tot_c1 = tot_c2 = tot_c3p = 0
    used_mcmc = False

    if probe_ok:
        sums[0] = sum_abs_steps(work)
        c1, c2, c3p = step_size_counts(work)
        tot_c1 += c1
        tot_c2 += c2
        tot_c3p += c3p
        for m in range(1, n_perms):
            found = False
            for _ in range(max_tries):
                rng.shuffle(work)
                if has_no_adjacent_equal(work):
                    found = True
                    break
            if not found:
                # Per-draw fallback with independent burn-in; never permanently switches remaining draws.
                used_mcmc = True
                state = list(chain)
                for _ in range(burn_mult * L):
                    mcmc_step_valid_jump_chain(state, rng)
                work[:] = state
            sums[m] = sum_abs_steps(work)
            c1, c2, c3p = step_size_counts(work)
            tot_c1 += c1
            tot_c2 += c2
            tot_c3p += c3p
    else:
        used_mcmc = True
        per_restart = n_perms // n_restarts
        rem = n_perms % n_restarts
        idx = 0
        burn_steps = burn_mult * L
        thin_steps = thin_mult * L
        for r in range(n_restarts):
            draws = per_restart + (1 if r < rem else 0)
            state = list(chain)
            for _ in range(burn_steps):
                mcmc_step_valid_jump_chain(state, rng)
            for _ in range(draws):
                for _ in range(thin_steps):
                    mcmc_step_valid_jump_chain(state, rng)
                sums[idx] = sum_abs_steps(state)
                c1, c2, c3p = step_size_counts(state)
                tot_c1 += c1
                tot_c2 += c2
                tot_c3p += c3p
                idx += 1

    return sums, used_mcmc, (tot_c1 / n_perms, tot_c2 / n_perms, tot_c3p / n_perms)


def exact_bout_null_mean(chain: list[int]) -> float:
    """Exact mean sum(|step|) over all valid permutations of a short bout (L <= 9)."""
    L = len(chain)
    if L == 2:
        return float(abs(chain[1] - chain[0]))
    if L > 9:
        raise ValueError(f"Exact enumeration only supported for L <= 9, got {L}")
    tot_valid = 0
    tot_sum = 0
    for perm in itertools.permutations(chain):
        valid = True
        for i in range(L - 1):
            if perm[i] == perm[i + 1]:
                valid = False
                break
        if valid:
            tot_valid += 1
            tot_sum += sum(abs(perm[i + 1] - perm[i]) for i in range(L - 1))
    return tot_sum / tot_valid


def percentile(sorted_vals: list[float], p: float) -> float:
    if not sorted_vals:
        return float("nan")
    n = len(sorted_vals)
    pos = (n - 1) * p
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return sorted_vals[lo]
    frac = pos - lo
    return sorted_vals[lo] * (1.0 - frac) + sorted_vals[hi] * frac


def time_reversal_sign_flip_p(
    date_diffs: list[int],
    rng: random.Random,
    n_mc: int = N_REV_MC,
) -> tuple[float, str, int]:
    """Exact (K <= 20) or Monte Carlo (K > 20) within-date time-reversal sign-flip p-value."""
    nonzero = [d for d in date_diffs if d != 0]
    k = len(nonzero)
    obs = abs(sum(nonzero))
    if k == 0:
        return 1.0, "exact", 0
    if k <= 20:
        total = 1 << k
        # Meet-in-the-middle or direct recursion; 2^20 = 1,048,576 is fast in Python with DP/sums
        # Actually, since values are integers, we can compute exact subset-sum counts via Counter!
        # Wait: Counter over sums of +/- d_i is O(k * sum(|d_i|)), which is instantaneous and 100% exact!
        counts: dict[int, int] = {0: 1}
        for d in nonzero:
            nxt: dict[int, int] = collections.defaultdict(int)
            for s, cnt in counts.items():
                nxt[s + d] += cnt
                nxt[s - d] += cnt
            counts = nxt
        ge = sum(cnt for s, cnt in counts.items() if abs(s) >= obs)
        return ge / total, "exact", k
    else:
        ge = 0
        for _ in range(n_mc):
            tot = 0
            for d in nonzero:
                if rng.getrandbits(1):
                    tot += d
                else:
                    tot -= d
            if abs(tot) >= obs:
                ge += 1
        return (1 + ge) / (n_mc + 1), "mc", k


def analyze_corpus(
    name: str,
    sequences: list[tuple[str, list[int]]],
    load_stats: dict[str, int],
    seed: int = SEED,
    n_perms: int = N_PERMS,
    n_boot: int = N_BOOT,
    null_sampler: str = "original_approx",
) -> dict[str, Any]:
    rng = random.Random(seed)

    # Collapse runs and keep bouts with L >= 2
    bouts: list[dict[str, Any]] = []
    for date_key, raw_seq in sequences:
        chain = run_collapse(raw_seq)
        if len(chain) < 2:
            continue
        jumps = len(chain) - 1
        obs_s = sum_abs_steps(chain)
        n_up = sum(1 for i in range(jumps) if chain[i + 1] > chain[i])
        n_down = jumps - n_up
        c1, c2, c3p = step_size_counts(chain)
        bouts.append(
            {
                "date": date_key,
                "chain": chain,
                "jumps": jumps,
                "obs_s": obs_s,
                "n_up": n_up,
                "n_down": n_down,
                "obs_counts": (c1, c2, c3p),
            }
        )

    n_sequences = len(sequences)
    n_eligible = len(bouts)
    total_jumps = sum(b["jumps"] for b in bouts)
    if total_jumps == 0:
        raise ValueError(f"No eligible jumps in {name}")

    # Permutation null across all bouts
    perm_total_sums = [0] * n_perms
    n_mcmc_bouts = 0
    null_c1 = null_c2 = null_c3p = 0.0

    for b in bouts:
        if null_sampler == "robust_restarts":
            b_sums, used_mcmc, (mc1, mc2, mc3p) = simulate_bout_null_sums_robust(
                b["chain"], n_perms, rng
            )
        else:
            b_sums, used_mcmc, (mc1, mc2, mc3p) = simulate_bout_null_sums(
                b["chain"], n_perms, rng
            )
        if used_mcmc:
            n_mcmc_bouts += 1
        b["null_s_mean"] = sum(b_sums) / n_perms
        null_c1 += mc1
        null_c2 += mc2
        null_c3p += mc3p
        for m in range(n_perms):
            perm_total_sums[m] += b_sums[m]

    obs_mean_abs_step = sum(b["obs_s"] for b in bouts) / total_jumps
    perm_means = [s / total_jumps for s in perm_total_sums]
    null_mean_abs_step = sum(perm_means) / n_perms
    delta_step = obs_mean_abs_step - null_mean_abs_step

    ge_two_sided = sum(
        1 for pm in perm_means if abs(pm - null_mean_abs_step) >= abs(delta_step) - 1e-15
    )
    le_one_sided = sum(1 for pm in perm_means if pm <= obs_mean_abs_step + 1e-15)
    p_step_two_sided = (1 + ge_two_sided) / (n_perms + 1)
    p_step_one_sided_local = (1 + le_one_sided) / (n_perms + 1)

    total_up = sum(b["n_up"] for b in bouts)
    total_down = sum(b["n_down"] for b in bouts)
    a_up = (total_up - total_down) / total_jumps

    # Aggregate by date cluster
    date_agg: dict[str, dict[str, float]] = {}
    for b in bouts:
        d = b["date"]
        if d not in date_agg:
            date_agg[d] = {
                "jumps": 0.0,
                "obs_s": 0.0,
                "null_s": 0.0,
                "diff_ud": 0.0,
            }
        date_agg[d]["jumps"] += b["jumps"]
        date_agg[d]["obs_s"] += b["obs_s"]
        date_agg[d]["null_s"] += b["null_s_mean"]
        date_agg[d]["diff_ud"] += b["n_up"] - b["n_down"]

    dates = sorted(date_agg.keys())
    n_dates = len(dates)

    # Exact / MC within-date time-reversal sign-flip p-value
    date_diffs = [int(date_agg[d]["diff_ud"]) for d in dates]
    p_rev, p_rev_method, k_nonzero_dates = time_reversal_sign_flip_p(date_diffs, rng, N_REV_MC)

    # Date-cluster bootstrap 95% CI (refit ratio estimators on every draw)
    boot_delta: list[float] = []
    boot_a_up: list[float] = []
    agg_list = [date_agg[d] for d in dates]
    for _ in range(n_boot):
        s_j = 0.0
        s_obs = 0.0
        s_null = 0.0
        s_ud = 0.0
        for _ in range(n_dates):
            item = agg_list[rng.randrange(n_dates)]
            s_j += item["jumps"]
            s_obs += item["obs_s"]
            s_null += item["null_s"]
            s_ud += item["diff_ud"]
        boot_delta.append((s_obs - s_null) / s_j)
        boot_a_up.append(s_ud / s_j)
    boot_delta.sort()
    boot_a_up.sort()
    delta_ci95 = [percentile(boot_delta, 0.025), percentile(boot_delta, 0.975)]
    a_up_ci95 = [percentile(boot_a_up, 0.025), percentile(boot_a_up, 0.975)]

    # Leave-One-Date-Out (LODO) sensitivity
    tot_obs_s = sum(date_agg[d]["obs_s"] for d in dates)
    tot_null_s = sum(date_agg[d]["null_s"] for d in dates)
    tot_ud = sum(date_agg[d]["diff_ud"] for d in dates)
    lodo_deltas: list[float] = []
    lodo_a_ups: list[float] = []
    if n_dates > 1:
        for d in dates:
            rem_j = total_jumps - date_agg[d]["jumps"]
            if rem_j <= 0:
                continue
            rem_delta = ((tot_obs_s - date_agg[d]["obs_s"]) - (tot_null_s - date_agg[d]["null_s"])) / rem_j
            rem_a = (tot_ud - date_agg[d]["diff_ud"]) / rem_j
            lodo_deltas.append(rem_delta)
            lodo_a_ups.append(rem_a)
    else:
        lodo_deltas = [delta_step]
        lodo_a_ups = [a_up]

    delta_lodo_min, delta_lodo_max = min(lodo_deltas), max(lodo_deltas)
    a_up_lodo_min, a_up_lodo_max = min(lodo_a_ups), max(lodo_a_ups)

    delta_lodo_sign_preserved = (
        (delta_step < 0 and delta_lodo_max < 0) or (delta_step > 0 and delta_lodo_min > 0)
    )
    a_up_lodo_sign_preserved = (
        (a_up < 0 and a_up_lodo_max < 0) or (a_up > 0 and a_up_lodo_min > 0)
    )

    locality_replicated = bool(
        delta_step < 0.0
        and p_step_two_sided < 0.01
        and delta_ci95[1] < 0.0
        and delta_lodo_max < 0.0
    )
    asymmetry_replicated = bool(
        p_rev < 0.01
        and ((a_up > 0.0 and a_up_ci95[0] > 0.0) or (a_up < 0.0 and a_up_ci95[1] < 0.0))
        and a_up_lodo_sign_preserved
    )

    obs_c1 = sum(b["obs_counts"][0] for b in bouts)
    obs_c2 = sum(b["obs_counts"][1] for b in bouts)
    obs_c3p = sum(b["obs_counts"][2] for b in bouts)

    return {
        "name": name,
        "load_stats": load_stats,
        "n_dates": n_dates,
        "n_sequences": n_sequences,
        "n_eligible_sequences": n_eligible,
        "n_mcmc_bouts": n_mcmc_bouts,
        "n_jumps": total_jumps,
        "n_up": total_up,
        "n_down": total_down,
        "obs_mean_abs_step": obs_mean_abs_step,
        "null_mean_abs_step": null_mean_abs_step,
        "delta_step": delta_step,
        "delta_step_ci95": delta_ci95,
        "p_step_two_sided": p_step_two_sided,
        "p_step_one_sided_local": p_step_one_sided_local,
        "delta_step_lodo": [delta_lodo_min, delta_lodo_max],
        "delta_step_lodo_sign_preserved": delta_lodo_sign_preserved,
        "locality_replicated": locality_replicated,
        "a_up": a_up,
        "a_up_ci95": a_up_ci95,
        "p_rev": p_rev,
        "p_rev_method": p_rev_method,
        "k_nonzero_dates": k_nonzero_dates,
        "a_up_lodo": [a_up_lodo_min, a_up_lodo_max],
        "a_up_lodo_sign_preserved": a_up_lodo_sign_preserved,
        "asymmetry_replicated": asymmetry_replicated,
        "step_size_profile": {
            "obs_frac_step1": obs_c1 / total_jumps,
            "null_frac_step1": null_c1 / total_jumps,
            "obs_frac_step2": obs_c2 / total_jumps,
            "null_frac_step2": null_c2 / total_jumps,
            "obs_frac_step3plus": obs_c3p / total_jumps,
            "null_frac_step3plus": null_c3p / total_jumps,
        },
    }


def evaluate_verdict(s19a: dict[str, Any], s782m: dict[str, Any]) -> tuple[str, str]:
    if not (s19a["locality_replicated"] and s782m["locality_replicated"]):
        return "HETEROGENEOUS_OR_NULL", "theories/failed/coda-click-count-transitions.md"
    same_sign = (s19a["a_up"] > 0 and s782m["a_up"] > 0) or (s19a["a_up"] < 0 and s782m["a_up"] < 0)
    if s19a["asymmetry_replicated"] and s782m["asymmetry_replicated"] and same_sign:
        return "LOCAL_ASYMMETRIC", "theories/current/coda-click-count-transitions.md"
    return "LOCAL_SYMMETRIC", "theories/current/coda-click-count-transitions.md"


def run_self_test() -> None:
    rng = random.Random(12345)
    # 1. Synthetic local + upward-asymmetric chain across 12 dates
    local_seqs: list[tuple[str, list[int]]] = []
    for d in range(12):
        # Sawtooth ascending ramps (3,4,5,6,7,3,4,5,6,7) -> small steps + strongly upward
        seq = [3, 4, 5, 6, 7, 3, 4, 5, 6, 7, 3, 4, 5, 6, 7]
        local_seqs.append((f"D{d:02d}", seq))
    res_local = analyze_corpus("SYNTH_LOCAL_UP", local_seqs, {}, seed=111, n_perms=400, n_boot=400)
    assert res_local["locality_replicated"], f"Expected locality_replicated: {res_local}"
    assert res_local["asymmetry_replicated"] and res_local["a_up"] > 0, f"Expected upward asymmetry: {res_local}"
    assert res_local["p_rev_method"] == "exact"

    # 2. Synthetic random valid jump chains -> should NOT trigger locality or asymmetry
    rand_seqs: list[tuple[str, list[int]]] = []
    states = [3, 4, 5, 6, 7, 8]
    for d in range(15):
        s = [rng.choice(states)]
        for _ in range(25):
            nxt = rng.choice([x for x in states if x != s[-1]])
            s.append(nxt)
        rand_seqs.append((f"R{d:02d}", s))
    res_null = analyze_corpus("SYNTH_NULL", rand_seqs, {}, seed=222, n_perms=400, n_boot=400)
    assert not res_null["locality_replicated"], f"Unexpected locality on null: {res_null}"
    assert not res_null["asymmetry_replicated"], f"Unexpected asymmetry on null: {res_null}"

    # 3. Verify MCMC preserves multiset and no-adjacent-equal invariant on alternating chain
    alt = [4, 5, 4, 6, 4, 7, 4, 5, 4, 6, 4, 8, 4, 5]
    state = list(alt)
    for _ in range(500):
        mcmc_step_valid_jump_chain(state, rng)
        assert has_no_adjacent_equal(state), "MCMC produced adjacent equal!"
        assert sorted(state) == sorted(alt), "MCMC altered multiset!"

    print("SELF_TEST_PASS")


def analyze_exact_null(
    name: str,
    sequences: list[tuple[str, list[int]]],
    load_stats: dict[str, int],
    seed: int = SEED + 230,
    n_boot: int = 10000,
) -> dict[str, Any]:
    """Post-hoc exact valid-permutation expectation for short bouts (max L <= 9) + date bootstrap."""
    rng = random.Random(seed)
    bouts: list[dict[str, Any]] = []
    for date_key, raw_seq in sequences:
        chain = run_collapse(raw_seq)
        if len(chain) < 2:
            continue
        jumps = len(chain) - 1
        obs_s = sum_abs_steps(chain)
        null_s = exact_bout_null_mean(chain)
        bouts.append({"date": date_key, "jumps": jumps, "obs_s": obs_s, "null_s": null_s})

    total_jumps = sum(b["jumps"] for b in bouts)
    obs_mean = sum(b["obs_s"] for b in bouts) / total_jumps
    null_mean = sum(b["null_s"] for b in bouts) / total_jumps
    delta_step = obs_mean - null_mean

    date_agg: dict[str, dict[str, float]] = {}
    for b in bouts:
        d = b["date"]
        if d not in date_agg:
            date_agg[d] = {"jumps": 0.0, "obs_s": 0.0, "null_s": 0.0}
        date_agg[d]["jumps"] += b["jumps"]
        date_agg[d]["obs_s"] += b["obs_s"]
        date_agg[d]["null_s"] += b["null_s"]

    dates = sorted(date_agg.keys())
    n_dates = len(dates)
    agg_list = [date_agg[d] for d in dates]
    boot_delta: list[float] = []
    for _ in range(n_boot):
        sj = so = sn = 0.0
        for _ in range(n_dates):
            it = agg_list[rng.randrange(n_dates)]
            sj += it["jumps"]
            so += it["obs_s"]
            sn += it["null_s"]
        boot_delta.append((so - sn) / sj)
    boot_delta.sort()
    delta_ci95 = [percentile(boot_delta, 0.025), percentile(boot_delta, 0.975)]

    tot_obs = sum(date_agg[d]["obs_s"] for d in dates)
    tot_null = sum(date_agg[d]["null_s"] for d in dates)
    lodo_deltas = [
        ((tot_obs - date_agg[d]["obs_s"]) - (tot_null - date_agg[d]["null_s"]))
        / (total_jumps - date_agg[d]["jumps"])
        for d in dates
    ]
    return {
        "name": name,
        "method": "exact_valid_permutation_enumeration",
        "n_boot": n_boot,
        "load_stats": load_stats,
        "n_dates": n_dates,
        "n_eligible_sequences": len(bouts),
        "n_jumps": total_jumps,
        "obs_mean_abs_step": obs_mean,
        "exact_null_mean_abs_step": null_mean,
        "delta_step": delta_step,
        "delta_step_ci95": delta_ci95,
        "delta_step_lodo": [min(lodo_deltas), max(lodo_deltas)],
        "ci95_excludes_zero": bool(delta_ci95[1] < 0.0),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Score coda click-count jump transitions across oceans.")
    parser.add_argument(
        "--data-dir",
        type=pathlib.Path,
        default=pathlib.Path(os.environ.get("WHALES2HUMAN_INPUTS", str(pathlib.Path.home() / "whales2human-inputs"))),
        help="Root directory containing S19A/, S782M/, S02/ inputs.",
    )
    parser.add_argument(
        "--out",
        type=pathlib.Path,
        default=pathlib.Path(__file__).resolve().with_name("results.json"),
        help="Output JSON path.",
    )
    parser.add_argument("--self-test", action="store_true", help="Run synthetic offline self-test.")
    args = parser.parse_args()

    if args.self_test:
        run_self_test()
        return

    s19a_path = args.data_dir / "S19A" / "dswp-2014-2016-retagged-maor-2025.csv"
    s782m_path = args.data_dir / "S782M" / "data_MedSpermWhales_AnalysedCodas.csv"
    s02_path = args.data_dir / "S02" / "pacific_coda_data.csv"

    hashes = {
        "S19A": verify_sha(s19a_path, PINNED_SHA256["S19A"], "S19A"),
        "S782M": verify_sha(s782m_path, PINNED_SHA256["S782M"], "S782M"),
        "S02": verify_sha(s02_path, PINNED_SHA256["S02"], "S02"),
    }

    # Primary 1: S19A (10 s primary + 5 s / 20 s sensitivity)
    s19a_seqs, s19a_stats = load_s19a_sequences(s19a_path, gap_threshold_s=10.0)
    s19a_res = analyze_corpus("S19A", s19a_seqs, s19a_stats, seed=SEED)

    s19a_5s_seqs, s19a_5s_stats = load_s19a_sequences(s19a_path, gap_threshold_s=5.0)
    s19a_5s_res = analyze_corpus("S19A_gap5s", s19a_5s_seqs, s19a_5s_stats, seed=SEED + 1)

    s19a_20s_seqs, s19a_20s_stats = load_s19a_sequences(s19a_path, gap_threshold_s=20.0)
    s19a_20s_res = analyze_corpus("S19A_gap20s", s19a_20s_seqs, s19a_20s_stats, seed=SEED + 2)

    # Primary 2: S782M pooled + BAL + HEL + codamax >= 0.80
    s782m_seqs, s782m_stats = load_s782m_sequences(s782m_path)
    s782m_res = analyze_corpus("S782M", s782m_seqs, s782m_stats, seed=SEED + 10)

    s782m_bal_seqs, s782m_bal_stats = load_s782m_sequences(s782m_path, loc_filter="BAL")
    s782m_bal_res = analyze_corpus("S782M_BAL", s782m_bal_seqs, s782m_bal_stats, seed=SEED + 11)

    s782m_hel_seqs, s782m_hel_stats = load_s782m_sequences(s782m_path, loc_filter="HEL")
    s782m_hel_res = analyze_corpus("S782M_HEL", s782m_hel_seqs, s782m_hel_stats, seed=SEED + 12)

    s782m_cm80_seqs, s782m_cm80_stats = load_s782m_sequences(s782m_path, min_codamax=0.80)
    s782m_cm80_res = analyze_corpus("S782M_codamax_ge_080", s782m_cm80_seqs, s782m_cm80_stats, seed=SEED + 13)

    # Secondary: S02 (encounter-order without timestamps)
    s02_seqs, s02_stats = load_s02_sequences(s02_path)
    s02_res = analyze_corpus("S02", s02_seqs, s02_stats, seed=SEED + 20)

    verdict, destination = evaluate_verdict(s19a_res, s782m_res)

    # Post-hoc sensitivities (added after review; pre-registered primary/secondary/sensitivity above are untouched)
    s19a_drop_dual_seqs, s19a_drop_dual_stats = load_s19a_sequences(
        s19a_path, gap_threshold_s=10.0, drop_dual_focal=True
    )
    s19a_drop_dual_res = analyze_corpus(
        "S19A_drop_dual_focal", s19a_drop_dual_seqs, s19a_drop_dual_stats, seed=SEED + 100
    )
    s19a_exact_res = analyze_exact_null(
        "S19A_exact_null", s19a_seqs, s19a_stats, seed=SEED + 230, n_boot=10000
    )
    s19a_robust_res = analyze_corpus(
        "S19A_robust_null",
        s19a_seqs,
        s19a_stats,
        seed=SEED + 200,
        n_boot=10000,
        null_sampler="robust_restarts",
    )
    s782m_robust_res = analyze_corpus(
        "S782M_robust_null",
        s782m_seqs,
        s782m_stats,
        seed=SEED + 210,
        null_sampler="robust_restarts",
    )
    s782m_bal_robust_res = analyze_corpus(
        "S782M_BAL_robust_null",
        s782m_bal_seqs,
        s782m_bal_stats,
        seed=SEED + 211,
        null_sampler="robust_restarts",
    )
    s782m_hel_robust_res = analyze_corpus(
        "S782M_HEL_robust_null",
        s782m_hel_seqs,
        s782m_hel_stats,
        seed=SEED + 212,
        null_sampler="robust_restarts",
    )

    payload = {
        "schema_version": 1,
        "seed": SEED,
        "n_perms": N_PERMS,
        "n_boot": N_BOOT,
        "n_rev_mc": N_REV_MC,
        "inputs_sha256": hashes,
        "verdict": verdict,
        "destination": destination,
        "null_sampler_note": (
            "Primary/secondary/sensitivity blocks use the original approximate Markov-chain fallback "
            "(one 50-try rejection failure switches the remaining draws of that bout to a single "
            "4*L-step MH chain initialized at the observed order). Post-hoc sensitivities below test "
            "(a) exact permutation enumeration on S19A (max L=9, B=10000), (b) 500 rejection tries "
            "per draw without permanent bout switching plus 4 independent restarts with 40*L burn-in "
            "and 8*L thinning on S19A (B=10000) and S782M (pooled/BAL/HEL), and (c) dropping both "
            "rows of the 51 S19A cross-tag pairs credited to both wearers (Focal == 1 on both rows)."
        ),
        "primary": {
            "S19A": s19a_res,
            "S782M": s782m_res,
        },
        "secondary": {
            "S02": s02_res,
        },
        "sensitivity": {
            "S19A_gap5s": s19a_5s_res,
            "S19A_gap20s": s19a_20s_res,
            "S782M_BAL": s782m_bal_res,
            "S782M_HEL": s782m_hel_res,
            "S782M_codamax_ge_080": s782m_cm80_res,
        },
        "posthoc_sensitivities": {
            "S19A_drop_dual_focal": s19a_drop_dual_res,
            "S19A_exact_null": s19a_exact_res,
            "S19A_robust_null": s19a_robust_res,
            "S782M_robust_null": s782m_robust_res,
            "S782M_BAL_robust_null": s782m_bal_robust_res,
            "S782M_HEL_robust_null": s782m_hel_robust_res,
        },
    }

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"VERDICT={verdict} DESTINATION={destination} OUT={args.out}")
    for key, block in [
        ("S19A", s19a_res),
        ("S782M", s782m_res),
        ("S782M_BAL", s782m_bal_res),
        ("S782M_HEL", s782m_hel_res),
        ("S782M_codamax>=0.80", s782m_cm80_res),
        ("S02 (secondary)", s02_res),
        ("PH:S19A_drop_dual", s19a_drop_dual_res),
        ("PH:S19A_robust_null", s19a_robust_res),
        ("PH:S782M_robust_null", s782m_robust_res),
        ("PH:BAL_robust_null", s782m_bal_robust_res),
        ("PH:HEL_robust_null", s782m_hel_robust_res),
    ]:
        print(
            f"  {key:20s}: jumps={block['n_jumps']:5d} dates={block['n_dates']:3d} "
            f"Delta_step={block['delta_step']:+.4f} (CI [{block['delta_step_ci95'][0]:+.4f}, {block['delta_step_ci95'][1]:+.4f}], p={block['p_step_two_sided']:.4g}) "
            f"A_up={block['a_up']:+.4f} (CI [{block['a_up_ci95'][0]:+.4f}, {block['a_up_ci95'][1]:+.4f}], p_rev={block['p_rev']:.4g} [{block['p_rev_method']}])"
        )
    print(
        f"  {'PH:S19A_exact_null':20s}: jumps={s19a_exact_res['n_jumps']:5d} dates={s19a_exact_res['n_dates']:3d} "
        f"Delta_step={s19a_exact_res['delta_step']:+.4f} (exact_null={s19a_exact_res['exact_null_mean_abs_step']:.4f}, "
        f"CI [{s19a_exact_res['delta_step_ci95'][0]:+.4f}, {s19a_exact_res['delta_step_ci95'][1]:+.4f}])"
    )


if __name__ == "__main__":
    main()
