"""Does a tag wearer join another whale's coda selectively when its opening rhythm matches?

Implements experiments/join-opening-match-plan.md (frozen before inspecting data).

Usage:
    python3 -I experiments/join_opening_match.py --test
    python3 -I experiments/join_opening_match.py "$D" --s19a [--perms 499] [--procs 4]
    python3 -I experiments/join_opening_match.py "$D" --s04 [--perms 499] [--procs 4]
    python3 -I experiments/join_opening_match.py "$D" --all [--perms 499] [--procs 4]

Standard library only for --test and --s19a. S04 worksheets require xlrd==2.0.2.
All input files are SHA-256 verified against experiments/join-opening-match.sha256.
"""
import argparse
import bisect
import csv
import datetime
import hashlib
import math
import multiprocessing as mp
import random
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from pathlib import Path

U = 10 ** 22  # S19A exact integer time unit (1e-22 s)
SEED = 20261222
PERMS = 499
LAM = 1.0
MU_G = math.log(0.30)

# Exact rational match bounds: default 1.25 => [4/5, 5/4]
MATCH_NUM = 5
MATCH_DEN = 4

S19A_PATH = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
S01_PATH = "S01/DominicaCodas.csv"
SCREEN_ONLY_S04 = {"sw140b_Coda_19", "sw140b_Coda_21", "sw140b_Coda_26"}

# Suspected tag-release flags from experiments/dive.py (seconds on tag clock)
RELEASE_FLAGS = {
    "sw061b": 26830,
    "sw078a": 35600,
    "sw085a": 34260,
    "sw090b": 32485,
    "sw106a": 30655,
    "sw106b": 32175,
    "sw114b": 23390,
    "sw119a": 33470,
    "sw119b": 31620,
}

# Feature indices for M_full (12 covariates):
# 0: z_match_post
# 1: on_0 [0, 0.25)
# 2: on_1 [0.25, 0.55)
# 3: on_2 [0.55, 1.00)
# 4: has_c2
# 5: c2_log_g1_A
# 6: c2_log_g1_W
# 7: log_g1_W
# 8: z_end
# 9: a
# 10: b
# 11: w
FULL_NAMES = (
    "z_match_post", "on_0", "on_1", "on_2", "has_c2",
    "c2_log_g1_A", "c2_log_g1_W", "log_g1_W", "z_end", "a", "b", "w",
)
BASE_IDX = (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11)
FULL_IDX = tuple(range(12))
# M_oracle adds (12: z_match_pre, 13: pre_log_g1_A, 14: pre_log_g1_W)
ORACLE_NAMES = FULL_NAMES + ("z_match_pre", "pre_log_g1_A", "pre_log_g1_W")
ORACLE_IDX = tuple(range(15))

REASONS = (
    "focal unknown", "unknown end", "no opening gap", "duplicate flag",
    "own overlap", "origin blocked", "no follow-up", "retained",
)


# ---------------------------------------------------------------- helpers

def load_manifest():
    out = {}
    p = Path(__file__).with_name("join-opening-match.sha256")
    for line in p.read_text().splitlines():
        if line.strip():
            h, name = line.split()
            out[name] = h
    return out


def verify_file(root, rel_name, hashes):
    path = Path(root) / rel_name
    if not path.exists():
        raise SystemExit(f"Missing required input: {path}")
    got = hashlib.sha256(path.read_bytes()).hexdigest()
    if got != hashes[rel_name]:
        raise SystemExit(f"SHA-256 mismatch for {rel_name}: got {got}, expected {hashes[rel_name]}")
    return path


def ticks(s):
    v = F(s.strip()) * U
    if v.denominator != 1:
        raise ValueError(f"Unrepresentable timestamp: {s!r}")
    return int(v)


def iso_date(s):
    d, m, y = s.strip().replace("/", "-").split("-")
    return f"{int(y):04d}-{int(m):02d}-{int(d):02d}"


def doy_date(tag, year):
    return datetime.date(year, 1, 1) + datetime.timedelta(int(tag[2:5]) - 1)


def exact_median(vals):
    if not vals:
        return None
    xs = sorted(vals)
    n = len(xs)
    return xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2


def opening_match(g1_a, g1_w, num=MATCH_NUM, den=MATCH_DEN):
    if g1_a is None or g1_w is None or g1_a <= 0 or g1_w <= 0:
        return False
    return den * g1_w <= num * g1_a and den * g1_a <= num * g1_w


def rhythm_match(row_a, row_b):
    """Exact T-131/T-959 match: both complete, same n >= 3, every normalized gap within 0.10."""
    if not row_a["complete"] or not row_b["complete"]:
        return False
    if row_a["n"] != row_b["n"] or row_a["n"] < 3:
        return False
    ga, gb = row_a["gaps"], row_b["gaps"]
    if len(ga) != row_a["n"] - 1 or len(gb) != row_b["n"] - 1:
        return False
    da = sum(ga)
    db = sum(gb)
    if da <= 0 or db <= 0:
        return False
    for x, y in zip(ga, gb):
        if 10 * abs(x * db - y * da) > da * db:
            return False
    return True


def fisher_exact_two_sided(a, b, c, d):
    """Exact two-sided Fisher's exact test for 2x2 table [[a, b], [c, d]]."""
    r1 = a + b
    r2 = c + d
    c1 = a + c
    n = r1 + r2
    if n == 0:
        return 1.0
    lo = max(0, c1 - r2)
    hi = min(r1, c1)
    log_denom = math.lgamma(n + 1) - (
        math.lgamma(r1 + 1) + math.lgamma(r2 + 1)
        + math.lgamma(c1 + 1) + math.lgamma(n - c1 + 1)
    )

    def prob(x):
        return math.exp(
            math.lgamma(r1 + 1) - math.lgamma(x + 1) - math.lgamma(r1 - x + 1)
            + math.lgamma(r2 + 1) - math.lgamma(c1 - x + 1) - math.lgamma(r2 - (c1 - x) + 1)
            - (math.lgamma(n + 1) - math.lgamma(c1 + 1) - math.lgamma(n - c1 + 1))
        )

    p_obs = prob(a)
    total = 0.0
    for x in range(lo, hi + 1):
        px = prob(x)
        if px <= p_obs * (1.0 + 1e-12):
            total += px
    return min(1.0, total)


# ---------------------------------------------------------------- S19A loading & cohort

def load_s19a(root, hashes, release_trim=False):
    s01_path = verify_file(root, S01_PATH, hashes)
    s19a_path = verify_file(root, S19A_PATH, hashes)

    dates_by_num = {}
    with s01_path.open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            dates_by_num[r["codaNUM2018"]] = iso_date(r["Date"])

    rows = []
    per_tag_dates = defaultdict(Counter)
    per_tag_idn = defaultdict(Counter)
    with s19a_path.open(encoding="utf-8-sig", newline="") as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            tag = r["Tag"].strip()
            n = int(r["nClicks"])
            gap_strs = [r[f"ICI{k}"] for k in range(1, min(n - 1, 40) + 1)]
            gaps = [ticks(g) for g in gap_strs]
            start = ticks(r["TsTo"])
            clicks = [start]
            for g in gaps:
                if g <= 0:
                    break
                clicks.append(clicks[-1] + g)
            complete = (n <= 40 and len(clicks) == n)
            end = clicks[-1] if complete else None
            reach = clicks[-1]
            g1 = gaps[0] if (len(clicks) >= 2 and gaps[0] > 0) else None
            c2 = clicks[1] if g1 is not None else None
            focal = {"1.0": 1, "0.0": 0}.get(r["Focal"].strip())
            ipi_vals = []
            for k in range(1, 41):
                s = (r.get(f"IPI{k}") or "").strip()
                if s:
                    v = F(s)
                    if 0 < v < 20:
                        ipi_vals.append(v)
            ipi = exact_median(ipi_vals)
            idn = (r.get("IDN") or "").strip()
            cnum = r["codaNUM2018"]
            if cnum in dates_by_num:
                per_tag_dates[tag][dates_by_num[cnum]] += 1
            if focal == 1 and idn:
                per_tag_idn[tag][idn] += 1

            if release_trim and tag in RELEASE_FLAGS:
                cutoff = (RELEASE_FLAGS[tag] - 30) * U
                if reach >= cutoff:
                    continue

            rows.append(dict(
                line=line, tag=tag, stem=tag, n=n, gaps=gaps,
                start=start, clicks=clicks, last=clicks[-1],
                end=end, reach=reach, complete=complete,
                g1=g1, c2=c2, g1_sec=(float(g1) / U if g1 is not None else None),
                focal=focal, ipi=ipi, idn=idn,
            ))

    tdate = {}
    for tag, c in per_tag_dates.items():
        d = c.most_common(1)[0][0]
        tdate[tag] = d
        dt = datetime.date.fromisoformat(d)
        if dt != doy_date(tag, dt.year):
            raise SystemExit(f"Date convention check failed for {tag}: {d}")
    for t in ("sw115b", "sw133b", "sw134a"):
        if t in tdate and not tdate[t].startswith("2016-"):
            raise SystemExit(f"Expected {t} in 2016, got {tdate[t]}")

    tidn = {}
    for tag in sorted(set(r["tag"] for r in rows)):
        if per_tag_idn[tag]:
            top = per_tag_idn[tag].most_common(1)[0][0]
            tidn[tag] = tag if top in ("", "UNID", "9999", "nan") else top
        else:
            tidn[tag] = tag

    return rows, tdate, tidn


def flag_s19a_duplicates(rows, tdate):
    tol = 2 * U // 1000
    by_date = defaultdict(list)
    for r in rows:
        by_date[tdate[r["tag"]]].append(r)
    flagged = set()
    for d, group in by_date.items():
        wear = [r for r in group if r["focal"] == 1]
        for w in wear:
            for o in group:
                if o["tag"] == w["tag"] or o["n"] != w["n"]:
                    continue
                if len(o["gaps"]) != len(w["gaps"]):
                    continue
                if all(abs(a - b) <= tol for a, b in zip(w["gaps"], o["gaps"])):
                    flagged.add(w["line"])
                    flagged.add(o["line"])
    return flagged


def make_clusters(group, join_gap):
    out = []
    for r in sorted(group, key=lambda x: (x["start"], x["line"])):
        if out and r["start"] <= out[-1][1] + join_gap:
            out[-1][1] = max(out[-1][1], r["reach"])
            out[-1][2].append(r)
        else:
            out.append([r["start"], r["reach"], [r]])
    return [(min(x["start"] for x in c[2]), c[1], c[2]) for c in out]


def build_s19a_cohort(rows, tdate, tidn):
    join_gap = 30 * U
    horizon = 60 * U
    block_w = 7 * U
    shared_tol = U // 1000
    ipi_band = F(1, 10)

    flagged = flag_s19a_duplicates(rows, tdate)
    by_tag = defaultdict(list)
    for r in rows:
        r["flag"] = r["line"] in flagged
        by_tag[r["tag"]].append(r)

    # Mark shared-click & wearer IPI signature per tag
    wearer_ipi_sig = {}
    for tag, group in by_tag.items():
        wear_clicks = [c for r in group if r["focal"] == 1 for c in r["clicks"]]
        wear_clicks.sort()
        w_ipis = [r["ipi"] for r in group if r["focal"] == 1 and r["complete"] and not r["flag"] and r["ipi"] is not None]
        wearer_ipi_sig[tag] = exact_median(w_ipis) if len(w_ipis) >= 10 else None
        for r in group:
            if r["focal"] == 0:
                sh = False
                for c in r["clicks"]:
                    idx = bisect.bisect_left(wear_clicks, c - shared_tol)
                    if idx < len(wear_clicks) and wear_clicks[idx] <= c + shared_tol:
                        sh = True
                        break
                r["shared_click"] = sh
                sig = wearer_ipi_sig[tag]
                r["ipi_far"] = (sig is not None and r["ipi"] is not None and abs(r["ipi"] - sig) > ipi_band)
            else:
                r["shared_click"] = False
                r["ipi_far"] = False

    ivs = []
    why = Counter()
    ctx = {}
    flag_cens = 0
    for tag in sorted(by_tag):
        group = by_tag[tag]
        cls = make_clusters(group, join_gap)
        cl_of = {}
        for ci, (_, _, members) in enumerate(cls):
            for r in members:
                cl_of[r["line"]] = ci
        blocks = sorted((r["last"], r["last"] + block_w) for r in group if r["focal"] == 0 and not r["complete"])
        flag_rows = [(r["start"], r["reach"]) for r in group if r["flag"]]
        wear = sorted((r for r in group if r["focal"] == 1), key=lambda x: (x["start"], x["line"]))
        ctx[tag] = dict(group=group, clusters=cls, blocks=blocks, cl_of=cl_of,
                        date=tdate[tag], wearer_ipi=wearer_ipi_sig[tag])
        if any(r["focal"] is None for r in group) and not wear:
            why["focal unknown"] += sum(1 for r in group if r["focal"] is None)
            continue
        # Complete unflagged wearer rows with g1 > 0 for W_old lookup
        old_pool = sorted(
            (r for r in wear if r["complete"] and not r["flag"] and r["g1"] is not None),
            key=lambda x: (x["end"], x["line"]),
        )
        old_ends = [r["end"] for r in old_pool]

        for k, W in enumerate(wear):
            nxt = wear[k + 1] if k + 1 < len(wear) else None
            if not W["complete"]:
                why["unknown end"] += 1
                continue
            if W["g1"] is None:
                why["no opening gap"] += 1
                continue
            E = W["end"]
            a, b, _ = cls[cl_of[W["line"]]]
            stop, event = min(E + horizon, b), False
            if (nxt is not None and nxt["start"] > E and cl_of[nxt["line"]] == cl_of[W["line"]]
                    and nxt["start"] - E <= horizon and nxt["start"] <= stop):
                stop, event = nxt["start"], True
            origin_blocked = any(s <= E < e for s, e in blocks)
            for s, e in blocks:
                if E < s < stop:
                    stop, event = s, False
            censored_flag = False
            for fs, fe in flag_rows:
                if E < fs <= stop:
                    stop, event, censored_flag = fs, False, True
            dup = W["flag"] or any(fs <= E and fe >= E - horizon for fs, fe in flag_rows)
            if dup:
                why["duplicate flag"] += 1
            elif nxt is not None and nxt["start"] <= E:
                why["own overlap"] += 1
            elif origin_blocked:
                why["origin blocked"] += 1
            elif stop <= E:
                why["no follow-up"] += 1
            else:
                why["retained"] += 1
                flag_cens += int(censored_flag)
                # W_old: latest complete unflagged wearer coda with end <= E - 60 s
                oi = bisect.bisect_right(old_ends, E - horizon) - 1
                w_old = old_pool[oi] if oi >= 0 else None
                ivs.append(dict(
                    tag=tag, stem=tag, date=tdate[tag], idn=tidn[tag],
                    cluster_id=(tag, cl_of[W["line"]]),
                    line=W["line"], W=W, E=E, L=stop - E, event=event,
                    target=(nxt if event else None),
                    g1_W=W["g1"], g1_W_sec=W["g1_sec"],
                    w_old=w_old,
                    g1_old=(w_old["g1"] if w_old is not None else None),
                    g1_old_sec=(w_old["g1_sec"] if w_old is not None else None),
                ))
    return ivs, why, ctx, len(flagged), flag_cens


# ---------------------------------------------------------------- S04 loading & cohort

def load_s04(root, hashes):
    import xlrd
    # Check date convention against S01/S19A first
    load_s19a(root, hashes)

    sheets = []
    for rel_name, sha in sorted(hashes.items()):
        if not rel_name.startswith("S04/"):
            continue
        path = verify_file(root, rel_name, hashes)
        stem = path.stem
        tag = stem.split("_")[0]
        sh = xlrd.open_workbook(str(path)).sheet_by_index(0)
        raw_rows = []
        for j in range(1, sh.nrows):
            v = sh.row_values(j)
            ipi = None
            if len(v) > 3 and v[3] != "":
                val = F(round(float(v[3]) * 100), 100)
                if 0 < val < 20:
                    ipi = val
            times = sorted(F(t) for t in v[4:] if t != "")
            raw_rows.append(dict(
                line=j + 1, size=v[0], focal_raw=v[1], ipi=ipi, times=times,
            ))
        roles = all(r["focal_raw"] in (0, 1) and r["focal_raw"] != "" for r in raw_rows)
        rows = []
        for r in raw_rows:
            t = r["times"]
            unknown = (len(t) < 2 or r["size"] != len(t))
            gaps = [b - a for a, b in zip(t, t[1:])]
            valid_g1 = (len(t) >= 2 and gaps[0] > 0)
            g1 = gaps[0] if valid_g1 else None
            c2 = t[1] if valid_g1 else None
            complete = (not unknown) and all(g > 0 for g in gaps)
            focal = int(r["focal_raw"]) if roles else None
            rows.append(dict(
                line=r["line"], tag=tag, stem=stem,
                n=(int(r["size"]) if r["size"] != "" else len(t)),
                size=r["size"], gaps=gaps,
                start=(t[0] if t else None), clicks=t,
                last=(t[-1] if t else None),
                end=(t[-1] if not unknown else None),
                reach=(t[-1] if t else None),
                complete=(not unknown), unknown=unknown,
                g1=g1, c2=c2, g1_sec=(float(g1) if g1 is not None else None),
                focal=focal, ipi=r["ipi"], flag=False,
                shared_click=False, echo=False, ipi_far=False,
            ))
        sheets.append(dict(
            stem=stem, tag=tag, date=doy_date(tag, 2018).isoformat(),
            screen_only=(stem in SCREEN_ONLY_S04), roles=roles, rows=rows,
        ))
    return sheets


def build_s04_cohort(sheets):
    ms = F(1, 1000)
    gap_tol = 2 * ms
    shared_tol = ms
    echo_lag = F(1)
    join_gap = F(30)
    horizon = F(60)
    block_w = F(7)
    ipi_band = F(1, 10)

    def same_coda(a, b):
        if len(a["clicks"]) != len(b["clicks"]) or a["size"] != b["size"]:
            return False
        return all(abs(x - y) <= gap_tol for x, y in zip(a["gaps"], b["gaps"]))

    # Cross-tag same-date duplicate flagging (includes SCREEN_ONLY_S04 views)
    for A in sheets:
        if not A["roles"]:
            continue
        for B in sheets:
            if B["date"] != A["date"] or B["tag"] == A["tag"]:
                continue
            for a in A["rows"]:
                if a["focal"] != 1 or a["unknown"]:
                    continue
                for b in B["rows"]:
                    if b["unknown"] or not b["clicks"]:
                        continue
                    if same_coda(a, b):
                        a["flag"] = b["flag"] = True

    flagged_total = sum(1 for s in sheets for r in s["rows"] if r["flag"])

    # Tag-level wearer IPI signature (from scored sheets only)
    wear_ipis_by_tag = defaultdict(list)
    for s in sheets:
        if s["screen_only"] or not s["roles"]:
            continue
        for r in s["rows"]:
            if r["focal"] == 1 and not r["unknown"] and not r["flag"] and r["ipi"] is not None:
                wear_ipis_by_tag[s["tag"]].append(r["ipi"])
    wearer_ipi_sig = {
        tag: (exact_median(vs) if len(vs) >= 10 else None)
        for tag, vs in wear_ipis_by_tag.items()
    }

    # Shared-click, echo, and IPI-far flags per scored sheet
    for s in sheets:
        if s["screen_only"] or not s["roles"]:
            continue
        wear = [r for r in s["rows"] if r["focal"] == 1 and r["clicks"]]
        wclicks = [u for w in wear for u in w["clicks"]]
        sig = wearer_ipi_sig.get(s["tag"])
        for r in s["rows"]:
            if r["focal"] != 0 or not r["clicks"]:
                continue
            shared = any(
                sum(1 for t in r["clicks"] if any(abs(t - u) <= shared_tol for u in w["clicks"])) >= 2
                for w in wear
            )
            if shared or any(abs(r["start"] - u) <= shared_tol for u in wclicks):
                r["shared_click"] = True
            elif any(same_coda(r, w) and 0 < r["start"] - w["start"] <= echo_lag
                     for w in wear if not w["unknown"]):
                r["echo"] = True
            r["ipi_far"] = (sig is not None and r["ipi"] is not None and abs(r["ipi"] - sig) > ipi_band)

    ivs = []
    why = Counter()
    ctx = {}
    flag_cens = 0
    for s in sorted(sheets, key=lambda x: x["stem"]):
        if s["screen_only"]:
            continue
        valid_rows = [r for r in s["rows"] if r["clicks"]]
        cls = make_clusters(valid_rows, join_gap)
        cl_of = {}
        for ci, (_, _, members) in enumerate(cls):
            for r in members:
                cl_of[r["line"]] = ci
        ctx[s["stem"]] = dict(group=valid_rows, clusters=cls, cl_of=cl_of,
                              date=s["date"], tag=s["tag"],
                              wearer_ipi=wearer_ipi_sig.get(s["tag"]))
        if not s["roles"]:
            why["focal unknown"] += len(s["rows"])
            continue
        blocks = [(r["start"], r["last"] + block_w) for r in valid_rows if r["unknown"]]
        flag_rows = [(r["start"], r["last"]) for r in valid_rows if r["flag"]]
        wear = sorted((r for r in valid_rows if r["focal"] == 1), key=lambda x: (x["start"], x["line"]))
        old_pool = sorted(
            (r for r in wear if not r["unknown"] and not r["flag"] and r["g1"] is not None),
            key=lambda x: (x["end"], x["line"]),
        )
        old_ends = [r["end"] for r in old_pool]

        for k, W in enumerate(wear):
            nxt = wear[k + 1] if k + 1 < len(wear) else None
            if W["unknown"]:
                why["unknown end"] += 1
                continue
            if W["g1"] is None:
                why["no opening gap"] += 1
                continue
            E = W["end"]
            if W["flag"] or any(fs <= E and fe >= E - horizon for fs, fe in flag_rows):
                why["duplicate flag"] += 1
                continue
            if nxt is not None and nxt["start"] <= E:
                why["own overlap"] += 1
                continue
            if any(a <= E <= b for a, b in blocks):
                why["origin blocked"] += 1
                continue
            cend = cls[cl_of[W["line"]]][1]
            stop = min(E + horizon, cend)
            censors = [fs for fs, _ in flag_rows if fs > E] + [a for a, _ in blocks if a > E]
            first_c = min(censors) if censors else None
            event = False
            cens_flag = False
            if nxt is not None and nxt["start"] <= stop and (first_c is None or nxt["start"] < first_c):
                stop, event = nxt["start"], True
            elif first_c is not None and first_c < stop:
                stop = first_c
                if any(fs == first_c for fs, _ in flag_rows):
                    cens_flag = True
            if stop <= E:
                why["no follow-up"] += 1
                continue
            why["retained"] += 1
            flag_cens += int(cens_flag)
            oi = bisect.bisect_right(old_ends, E - horizon) - 1
            w_old = old_pool[oi] if oi >= 0 else None
            ivs.append(dict(
                tag=s["tag"], stem=s["stem"], date=s["date"], idn=s["tag"],
                cluster_id=(s["stem"], cl_of[W["line"]]),
                line=W["line"], W=W, E=E, L=stop - E, event=event,
                target=(nxt if event else None),
                g1_W=W["g1"], g1_W_sec=W["g1_sec"],
                w_old=w_old,
                g1_old=(w_old["g1"] if w_old is not None else None),
                g1_old_sec=(w_old["g1_sec"] if w_old is not None else None),
            ))
    return ivs, why, ctx, flagged_total, flag_cens


# ---------------------------------------------------------------- cue timelines & risk sets

def build_timelines(ctx, unit, cue_filter="all"):
    """Per-stem sorted lookup arrays for causal covariates."""
    out = {}
    for stem, c in ctx.items():
        group = c["group"]
        oth = []
        for r in group:
            if r["focal"] != 0:
                continue
            if cue_filter == "shared" and (r["shared_click"] or r.get("echo", False)):
                continue
            if cue_filter == "ipi_far" and not r["ipi_far"]:
                continue
            oth.append(r)
        oth_by_start = sorted(oth, key=lambda x: (x["start"], x["line"]))
        oth_starts = [r["start"] for r in oth_by_start]
        oth_ends = sorted(r["end"] for r in oth if r["complete"] and r["end"] is not None)
        own_ends = sorted(
            r["end"] for r in group
            if r["focal"] == 1 and r["complete"] and not r["flag"] and r["end"] is not None
        )
        # Also build by-c2 index for sensitivity 5 ("latest click-2-arrived cue")
        oth_c2_rows = sorted(
            (r for r in oth if r["c2"] is not None),
            key=lambda x: (x["c2"], x["line"]),
        )
        oth_c2_times = [r["c2"] for r in oth_c2_rows]
        out[stem] = dict(
            oth_by_start=oth_by_start,
            oth_starts=oth_starts,
            oth_ends=oth_ends,
            own_ends=own_ends,
            oth_c2_rows=oth_c2_rows,
            oth_c2_times=oth_c2_times,
            unit=unit,
        )
    return out


def count_in(arr, lo, hi):
    """Exact count of x in arr with lo < x <= hi."""
    return bisect.bisect_right(arr, hi) - bisect.bisect_right(arr, lo)


def eval_cue_at(t, tl, latest_c2_mode=False):
    """Return invariant time-local features at t (independent of g1_W):
    (on_0, on_1, on_2, has_c2, pre_c2, g1_A, log_g1_A_c, z_end, a, b, w).
    """
    u = tl["unit"]
    onw = 1 * u
    endw = 2 * u
    hor = 60 * u
    b0 = u * F(1, 4) if isinstance(u, F) else u // 4
    b1 = u * F(11, 20) if isinstance(u, F) else (11 * u) // 20

    oth_starts = tl["oth_starts"]
    oth_by_start = tl["oth_by_start"]

    k = bisect.bisect_right(oth_starts, t) - 1
    on_0 = on_1 = on_2 = has_c2 = pre_c2 = 0
    g1_A = None
    log_g1_A_c = 0.0

    if k >= 0 and oth_starts[k] > t - onw:
        ca = oth_by_start[k]
        tau = t - ca["start"]
        if tau < b0:
            on_0 = 1
        elif tau < b1:
            on_1 = 1
        else:
            on_2 = 1

        if latest_c2_mode:
            # Find latest other-voice row with start in (t - 1, t] AND c2 <= t
            lo_idx = bisect.bisect_right(oth_starts, t - onw)
            chosen = None
            for idx in range(k, lo_idx - 1, -1):
                cand = oth_by_start[idx]
                if cand["c2"] is not None and cand["c2"] <= t:
                    chosen = cand
                    break
            if chosen is not None:
                has_c2 = 1
                g1_A = chosen["g1"]
                log_g1_A_c = math.log(chosen["g1_sec"]) - MU_G
            elif ca["c2"] is not None and t < ca["c2"]:
                pre_c2 = 1
                g1_A = ca["g1"]
                log_g1_A_c = math.log(ca["g1_sec"]) - MU_G
        else:
            if ca["c2"] is not None:
                if ca["c2"] <= t:
                    has_c2 = 1
                    g1_A = ca["g1"]
                    log_g1_A_c = math.log(ca["g1_sec"]) - MU_G
                else:
                    pre_c2 = 1
                    g1_A = ca["g1"]
                    log_g1_A_c = math.log(ca["g1_sec"]) - MU_G

    z_end = 1 if count_in(tl["oth_ends"], t - endw, t) > 0 else 0
    a = math.log1p(count_in(tl["oth_ends"], t - hor, t - endw))
    b = math.log1p(count_in(oth_starts, t - hor, t - onw))
    w = math.log1p(count_in(tl["own_ends"], t - hor, t))
    return (on_0, on_1, on_2, has_c2, pre_c2, g1_A, log_g1_A_c, z_end, a, b, w)


def build_risk_templates(ivs, timelines, strata_mode="tag", latest_c2_mode=False):
    """Precompute all invariant (i, j) tuples per risk set once.
    Each risk set dict holds:
      event_idx, date, tag, idn, stem, members=[(j, inv_tuple), ...]
    """
    by_stratum = defaultdict(list)
    for idx, v in enumerate(ivs):
        key = v["tag"] if strata_mode == "tag" else v["cluster_id"]
        by_stratum[key].append(idx)

    rsets = []
    for key in sorted(by_stratum):
        idxs = by_stratum[key]
        for i in idxs:
            if not ivs[i]["event"]:
                continue
            e = ivs[i]["L"]
            members = []
            for j in idxs:
                if ivs[j]["L"] >= e:
                    t = ivs[j]["E"] + e
                    inv = eval_cue_at(t, timelines[ivs[j]["stem"]], latest_c2_mode=latest_c2_mode)
                    members.append((j, inv))
            rsets.append(dict(
                event_idx=i,
                date=ivs[i]["date"],
                tag=ivs[i]["tag"],
                idn=ivs[i]["idn"],
                stem=ivs[i]["stem"],
                members=members,
            ))
    return rsets


def materialize_design(rsets, g1_list, log_g1_list, match_num=MATCH_NUM, match_den=MATCH_DEN, continuous=False):
    """Convert precomputed risk templates + interval opening-gap lists into compressed risk sets.
    Returns list of dicts with: date, tag, idn, stem, xe (15-tuple), xs (list of 15-tuples), ms (counts),
    plus descriptive O and E_own counts.
    """
    out = []
    desc = Counter()
    e_own = defaultdict(float)
    for rs in rsets:
        ei = rs["event_idx"]
        cnt = Counter()
        xe = None
        n_mem = len(rs["members"])
        c_pm = c_pmis = c_prm = c_prmis = 0
        for j, inv in rs["members"]:
            on_0, on_1, on_2, has_c2, pre_c2, g1_A, log_g1_A_c, z_end, a, b, w = inv
            g1_W = g1_list[j]
            lgw = log_g1_list[j]
            c2_lgw = lgw if has_c2 else 0.0
            pre_lgw = lgw if pre_c2 else 0.0
            if continuous:
                z_mp = -abs(log_g1_A_c - lgw) if has_c2 else 0.0
                z_mpr = -abs(log_g1_A_c - lgw) if pre_c2 else 0.0
            else:
                z_mp = 1.0 if (has_c2 and opening_match(g1_A, g1_W, match_num, match_den)) else 0.0
                z_mpr = 1.0 if (pre_c2 and opening_match(g1_A, g1_W, match_num, match_den)) else 0.0
            is_pm = (has_c2 == 1 and opening_match(g1_A, g1_W, match_num, match_den))
            is_pmis = (has_c2 == 1 and not is_pm)
            is_prm = (pre_c2 == 1 and opening_match(g1_A, g1_W, match_num, match_den))
            is_prmis = (pre_c2 == 1 and not is_prm)
            c_pm += is_pm
            c_pmis += is_pmis
            c_prm += is_prm
            c_prmis += is_prmis
            x = (
                z_mp, float(on_0), float(on_1), float(on_2), float(has_c2),
                (log_g1_A_c if has_c2 else 0.0), c2_lgw, lgw, float(z_end), a, b, w,
                z_mpr, (log_g1_A_c if pre_c2 else 0.0), pre_lgw,
            )
            cnt[x] += 1
            if j == ei:
                xe = x
                if is_pm:
                    desc["O_post_match"] += 1
                elif is_pmis:
                    desc["O_post_mis"] += 1
                elif is_prm:
                    desc["O_pre_match"] += 1
                elif is_prmis:
                    desc["O_pre_mis"] += 1
                if on_0 or on_1 or on_2:
                    desc["O_any_on"] += 1
        e_own["E_post_match"] += c_pm / n_mem
        e_own["E_post_mis"] += c_pmis / n_mem
        e_own["E_pre_match"] += c_prm / n_mem
        e_own["E_pre_mis"] += c_prmis / n_mem
        out.append(dict(
            date=rs["date"], tag=rs["tag"], idn=rs["idn"], stem=rs["stem"],
            xe=xe, xs=list(cnt.keys()), ms=list(cnt.values()),
        ))
    return out, desc, dict(e_own)


# ---------------------------------------------------------------- Cox optimizer

def solve_linear(A, b):
    """Gaussian elimination with partial pivoting for small p x p SPD matrix."""
    p = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for col in range(p):
        piv = max(range(col, p), key=lambda r: abs(M[r][col]))
        if abs(M[piv][col]) < 1e-15:
            raise ValueError("Singular Hessian")
        if piv != col:
            M[col], M[piv] = M[piv], M[col]
        d = M[col][col]
        row_c = M[col]
        for k in range(col, p + 1):
            row_c[k] /= d
        for r in range(col + 1, p):
            f = M[r][col]
            if f:
                row_r = M[r]
                for k in range(col, p + 1):
                    row_r[k] -= f * row_c[k]
    x = [0.0] * p
    for r in range(p - 1, -1, -1):
        s = M[r][p]
        row_r = M[r]
        for k in range(r + 1, p):
            s -= row_r[k] * x[k]
        x[r] = s
    return x


def eval_loglik(design, cols, beta, lam=LAM):
    ll = 0.0
    for d in design:
        xe = d["xe"]
        eta_e = 0.0
        for k, c in enumerate(cols):
            eta_e += xe[c] * beta[k]
        etas = []
        mx = -1e300
        for x in d["xs"]:
            eta = 0.0
            for k, c in enumerate(cols):
                eta += x[c] * beta[k]
            etas.append(eta)
            if eta > mx:
                mx = eta
        denom = 0.0
        for eta, m in zip(etas, d["ms"]):
            denom += m * math.exp(eta - mx)
        ll += eta_e - (mx + math.log(denom))
    if lam:
        ll -= 0.5 * lam * sum(v * v for v in beta)
    return ll


def fit_cox(design, cols, lam=LAM, max_iter=100, tol=1e-10):
    p = len(cols)
    beta = [0.0] * p
    rng_p = range(p)
    # Pre-project feature tuples and store sparse nonzero indices per row for fast inner loops
    proj = []
    for d in design:
        xe_raw = d["xe"]
        xe_p = [xe_raw[c] for c in cols]
        xs_raw = d["xs"]
        ms = d["ms"]
        rows_sp = []
        for x, m in zip(xs_raw, ms):
            nz = [(k, x[c]) for k, c in enumerate(cols) if x[c] != 0.0]
            rows_sp.append((nz, m))
        proj.append((xe_p, rows_sp))

    exp = math.exp
    log = math.log

    def obj_only(b):
        ll = -0.5 * lam * sum(v * v for v in b)
        for xe_p, rows_sp in proj:
            eta_e = 0.0
            for k in rng_p:
                if xe_p[k]:
                    eta_e += xe_p[k] * b[k]
            etas = []
            mx = -1e300
            for nz, _ in rows_sp:
                et = 0.0
                for k, v in nz:
                    et += v * b[k]
                etas.append(et)
                if et > mx:
                    mx = et
            denom = 0.0
            for et, (_, m) in zip(etas, rows_sp):
                denom += m * exp(et - mx)
            ll += eta_e - (mx + log(denom))
        return ll

    cur_ll = obj_only(beta)
    for _ in range(max_iter):
        grad = [-lam * b for b in beta]
        hess = [[lam if r == c else 0.0 for c in rng_p] for r in rng_p]
        for xe_p, rows_sp in proj:
            etas = []
            mx = -1e300
            for nz, _ in rows_sp:
                et = 0.0
                for k, v in nz:
                    et += v * beta[k]
                etas.append(et)
                if et > mx:
                    mx = et
            ws = []
            sw = 0.0
            for et, (_, m) in zip(etas, rows_sp):
                w = m * exp(et - mx)
                ws.append(w)
                sw += w
            inv_sw = 1.0 / sw
            mean = [0.0] * p
            for w, (nz, _) in zip(ws, rows_sp):
                pw = w * inv_sw
                n_nz = len(nz)
                for a_i in range(n_nz):
                    r, xr = nz[a_i]
                    pxr = pw * xr
                    mean[r] += pxr
                    hr = hess[r]
                    hr[r] += pxr * xr
                    for b_i in range(a_i + 1, n_nz):
                        c, xc = nz[b_i]
                        hr[c] += pxr * xc
            for k in rng_p:
                grad[k] += xe_p[k] - mean[k]
            for r in rng_p:
                mr = mean[r]
                if mr:
                    hr = hess[r]
                    for c in range(r, p):
                        if mean[c]:
                            hr[c] -= mr * mean[c]
        for r in rng_p:
            for c in range(r + 1, p):
                hess[c][r] = hess[r][c]
        step = solve_linear(hess, grad)
        alpha = 1.0
        while alpha > 1e-8:
            cand = [b + alpha * s for b, s in zip(beta, step)]
            cand_ll = obj_only(cand)
            if cand_ll >= cur_ll - 1e-12:
                beta = cand
                cur_ll = cand_ll
                break
            alpha *= 0.5
        if max(abs(alpha * s) for s in step) < tol:
            break
    return beta


def score_heldout(design, beta_full, beta_base):
    """Unpenalized partial log-likelihood gain (full - base) on given design rows."""
    ll_f = eval_loglik(design, FULL_IDX, beta_full, lam=0.0)
    ll_b = eval_loglik(design, BASE_IDX, beta_base, lam=0.0)
    return ll_f - ll_b


def cv_and_jackknife(ivs, timelines, g1_list, lg_list, design, group_key="date",
                     strata_mode="tag", latest_c2_mode=False,
                     match_num=MATCH_NUM, match_den=MATCH_DEN, continuous=False):
    groups = sorted(set(d[group_key] for d in design))
    beta_full_all = fit_cox(design, FULL_IDX)
    beta_oracle_all = fit_cox(design, ORACLE_IDX)

    # Check if group_key ever splits a stratum (e.g. S04 clip `stem` inside `tag`)
    stratum_groups = defaultdict(set)
    for v in ivs:
        skey = v["tag"] if strata_mode == "tag" else v["cluster_id"]
        stratum_groups[skey].add(v[group_key])
    splits_stratum = any(len(gs) > 1 for gs in stratum_groups.values())

    b_loo_post = []
    b_loo_pre = []
    b_loo_delta = []
    per_group_gain = {}
    total_gain = 0.0
    total_n = 0

    for g in groups:
        if splits_stratum:
            tr_idx = [idx for idx, v in enumerate(ivs) if v[group_key] != g]
            te_idx = [idx for idx, v in enumerate(ivs) if v[group_key] == g]
            tr_ivs = [ivs[idx] for idx in tr_idx]
            te_ivs = [ivs[idx] for idx in te_idx]
            tr_rs = build_risk_templates(tr_ivs, timelines, strata_mode=strata_mode, latest_c2_mode=latest_c2_mode)
            te_rs = build_risk_templates(te_ivs, timelines, strata_mode=strata_mode, latest_c2_mode=latest_c2_mode)
            tr, _, _ = materialize_design(tr_rs, [g1_list[i] for i in tr_idx], [lg_list[i] for i in tr_idx],
                                          match_num=match_num, match_den=match_den, continuous=continuous)
            te, _, _ = materialize_design(te_rs, [g1_list[i] for i in te_idx], [lg_list[i] for i in te_idx],
                                          match_num=match_num, match_den=match_den, continuous=continuous)
        else:
            tr = [d for d in design if d[group_key] != g]
            te = [d for d in design if d[group_key] == g]
        if not tr or not te:
            continue
        bf = fit_cox(tr, FULL_IDX)
        bb = fit_cox(tr, BASE_IDX)
        bo = fit_cox(tr, ORACLE_IDX)
        b_loo_post.append(bf[0])
        b_loo_pre.append(bo[12])
        b_loo_delta.append(bo[0] - bo[12])
        dg = score_heldout(te, bf, bb)
        per_group_gain[g] = (len(te), dg / len(te))
        total_gain += dg
        total_n += len(te)

    def jk_se(vals):
        k = len(vals)
        if k < 2:
            return float("nan")
        m = sum(vals) / k
        return math.sqrt((k - 1) / k * sum((v - m) ** 2 for v in vals))

    se_post = jk_se(b_loo_post)
    se_pre = jk_se(b_loo_pre)
    se_delta = jk_se(b_loo_delta)

    # Dominant group omission
    dom_g = max(groups, key=lambda g: sum(1 for d in design if d[group_key] == g))
    if splits_stratum:
        nd_idx = [idx for idx, v in enumerate(ivs) if v[group_key] != dom_g]
        nd_ivs = [ivs[idx] for idx in nd_idx]
        nd_rs = build_risk_templates(nd_ivs, timelines, strata_mode=strata_mode, latest_c2_mode=latest_c2_mode)
        no_dom, _, _ = materialize_design(nd_rs, [g1_list[i] for i in nd_idx], [lg_list[i] for i in nd_idx],
                                          match_num=match_num, match_den=match_den, continuous=continuous)
    else:
        no_dom = [d for d in design if d[group_key] != dom_g]
    bf_nodom = fit_cox(no_dom, FULL_IDX) if no_dom else [float("nan")] * len(FULL_IDX)
    bo_nodom = fit_cox(no_dom, ORACLE_IDX) if no_dom else [float("nan")] * len(ORACLE_IDX)

    return dict(
        beta_full=beta_full_all,
        beta_oracle=beta_oracle_all,
        se_post=se_post,
        se_pre=se_pre,
        se_delta=se_delta,
        gain_total=(total_gain / total_n if total_n else 0.0),
        per_group_gain=per_group_gain,
        dom_group=dom_g,
        dom_n=sum(1 for d in design if d[group_key] == dom_g),
        beta_post_nodom=bf_nodom[0],
        delta_nodom=bo_nodom[0] - bo_nodom[12],
    )


# ---------------------------------------------------------------- permutation null (parallel)

_G_RSETS = None
_G_MATCH_NUM = MATCH_NUM
_G_MATCH_DEN = MATCH_DEN
_G_CONT = False


def _init_perm_worker(rsets, match_num, match_den, continuous):
    global _G_RSETS, _G_MATCH_NUM, _G_MATCH_DEN, _G_CONT
    _G_RSETS = rsets
    _G_MATCH_NUM = match_num
    _G_MATCH_DEN = match_den
    _G_CONT = continuous


def _run_one_perm(args):
    g1_list, log_g1_list = args
    des, _, _ = materialize_design(
        _G_RSETS, g1_list, log_g1_list,
        match_num=_G_MATCH_NUM, match_den=_G_MATCH_DEN, continuous=_G_CONT,
    )
    bf = fit_cox(des, FULL_IDX)
    bo = fit_cox(des, ORACLE_IDX)
    return bf[0], bo[0], bo[12], bo[0] - bo[12]


def run_permutations(ivs, rsets, n_perms=PERMS, procs=1, match_num=MATCH_NUM, match_den=MATCH_DEN, continuous=False):
    if n_perms <= 0:
        return None
    # Group interval indices by tag in canonical sorted order
    by_tag = defaultdict(list)
    for idx, v in enumerate(ivs):
        by_tag[v["tag"]].append(idx)
    tag_order = sorted(by_tag.keys())
    for tag in tag_order:
        by_tag[tag].sort(key=lambda idx: (ivs[idx]["stem"], ivs[idx]["W"]["start"], ivs[idx]["line"]))

    base_g1 = [v["g1_W"] for v in ivs]
    base_lg = [math.log(v["g1_W_sec"]) - MU_G for v in ivs]

    rng = random.Random(SEED)
    tasks = []
    for _ in range(n_perms):
        g1_p = base_g1[:]
        lg_p = base_lg[:]
        for tag in tag_order:
            idxs = by_tag[tag]
            pairs = [(base_g1[i], base_lg[i]) for i in idxs]
            rng.shuffle(pairs)
            for i, (g, lg) in zip(idxs, pairs):
                g1_p[i] = g
                lg_p[i] = lg
        tasks.append((g1_p, lg_p))

    if procs > 1:
        with mp.Pool(processes=procs, initializer=_init_perm_worker,
                     initargs=(rsets, match_num, match_den, continuous)) as pool:
            res = pool.map(_run_one_perm, tasks)
    else:
        _init_perm_worker(rsets, match_num, match_den, continuous)
        res = [_run_one_perm(t) for t in tasks]
    return res


# ---------------------------------------------------------------- Schulz content-matching diagnostic

def content_matching_audit(ivs, timelines, unit):
    """Pre-registered secondary diagnostic (plan section 8):
    For retained events with complete W' (g1 > 0), compare pre-click-2 vs post-click-2 joins
    and unjoined starts on opening-gap, click-count, and full T-131 rhythm matching,
    including disagreements where C_A != W.
    """
    onw = 1 * unit
    unjoin_w = 10 * unit
    stats = {
        "pre_c2": Counter(),
        "post_c2": Counter(),
        "all_join": Counter(),
        "unjoined": Counter(),
    }
    examples = {"post_copy_open": [], "post_persist_open": [], "pre_copy_open": []}

    for v in ivs:
        if not v["event"]:
            continue
        Wp = v["target"]
        if Wp is None or not Wp["complete"] or Wp["g1"] is None:
            stats["all_join"]["skipped_incomplete_target"] += 1
            continue
        W = v["W"]
        S = Wp["start"]
        tl = timelines[v["stem"]]
        oth_starts = tl["oth_starts"]
        oth_by_start = tl["oth_by_start"]
        k = bisect.bisect_right(oth_starts, S) - 1
        if k >= 0 and oth_starts[k] > S - onw:
            ca = oth_by_start[k]
            if ca["g1"] is None:
                stats["all_join"]["joined_no_g1"] += 1
                continue
            bucket = "post_c2" if ca["c2"] <= S else "pre_c2"
            for bname in (bucket, "all_join"):
                st = stats[bname]
                st["n"] += 1
                om_wp_ca = opening_match(Wp["g1"], ca["g1"])
                om_wp_w = opening_match(Wp["g1"], W["g1"])
                om_ca_w = opening_match(ca["g1"], W["g1"])
                st["open_match_ca"] += int(om_wp_ca)
                st["open_match_w"] += int(om_wp_w)
                st["open_ca_matches_w"] += int(om_ca_w)
                if not om_ca_w:
                    st["open_disagree"] += 1
                    st["open_dis_match_ca"] += int(om_wp_ca)
                    st["open_dis_match_w"] += int(om_wp_w)
                    st["open_dis_both"] += int(om_wp_ca and om_wp_w)
                    st["open_dis_neither"] += int((not om_wp_ca) and (not om_wp_w))
                    if bname == "post_c2":
                        if om_wp_ca and not om_wp_w and len(examples["post_copy_open"]) < 5:
                            examples["post_copy_open"].append((v["date"], v["stem"], W["line"], ca["line"], Wp["line"], round(W["g1_sec"], 4), round(ca["g1_sec"], 4), round(Wp["g1_sec"], 4)))
                        if om_wp_w and not om_wp_ca and len(examples["post_persist_open"]) < 5:
                            examples["post_persist_open"].append((v["date"], v["stem"], W["line"], ca["line"], Wp["line"], round(W["g1_sec"], 4), round(ca["g1_sec"], 4), round(Wp["g1_sec"], 4)))
                    if bname == "pre_c2" and om_wp_ca and not om_wp_w and len(examples["pre_copy_open"]) < 5:
                        examples["pre_copy_open"].append((v["date"], v["stem"], W["line"], ca["line"], Wp["line"], round(W["g1_sec"], 4), round(ca["g1_sec"], 4), round(Wp["g1_sec"], 4)))
                if ca["complete"]:
                    st["n_complete_ca"] += 1
                    st["count_match_ca"] += int(Wp["n"] == ca["n"])
                    st["count_match_w"] += int(Wp["n"] == W["n"])
                    if ca["n"] >= 3 and W["n"] >= 3 and Wp["n"] >= 3:
                        st["n_rhythm"] += 1
                        rm_wp_ca = rhythm_match(Wp, ca)
                        rm_wp_w = rhythm_match(Wp, W)
                        rm_ca_w = rhythm_match(ca, W)
                        st["rhythm_match_ca"] += int(rm_wp_ca)
                        st["rhythm_match_w"] += int(rm_wp_w)
                        st["rhythm_ca_matches_w"] += int(rm_ca_w)
                        if not rm_ca_w:
                            st["rhythm_disagree"] += 1
                            st["rhythm_dis_match_ca"] += int(rm_wp_ca)
                            st["rhythm_dis_match_w"] += int(rm_wp_w)
                            st["rhythm_dis_both"] += int(rm_wp_ca and rm_wp_w)
                            st["rhythm_dis_neither"] += int((not rm_wp_ca) and (not rm_wp_w))
        else:
            # Unjoined: find latest complete other-voice coda ending in (S - 10, S]
            cand = [r for r in oth_by_start if r["complete"] and r["end"] is not None and S - unjoin_w < r["end"] <= S and r["g1"] is not None]
            if cand:
                ca = max(cand, key=lambda r: (r["end"], r["line"]))
                st = stats["unjoined"]
                st["n"] += 1
                om_wp_ca = opening_match(Wp["g1"], ca["g1"])
                om_wp_w = opening_match(Wp["g1"], W["g1"])
                om_ca_w = opening_match(ca["g1"], W["g1"])
                st["open_match_ca"] += int(om_wp_ca)
                st["open_match_w"] += int(om_wp_w)
                st["open_ca_matches_w"] += int(om_ca_w)
                if not om_ca_w:
                    st["open_disagree"] += 1
                    st["open_dis_match_ca"] += int(om_wp_ca)
                    st["open_dis_match_w"] += int(om_wp_w)
                st["n_complete_ca"] += 1
                st["count_match_ca"] += int(Wp["n"] == ca["n"])
                if ca["n"] >= 3 and W["n"] >= 3 and Wp["n"] >= 3:
                    st["n_rhythm"] += 1
                    rm_wp_ca = rhythm_match(Wp, ca)
                    rm_wp_w = rhythm_match(Wp, W)
                    rm_ca_w = rhythm_match(ca, W)
                    st["rhythm_match_ca"] += int(rm_wp_ca)
                    st["rhythm_match_w"] += int(rm_wp_w)
                    if not rm_ca_w:
                        st["rhythm_disagree"] += 1
                        st["rhythm_dis_match_ca"] += int(rm_wp_ca)
                        st["rhythm_dis_match_w"] += int(rm_wp_w)

    # Fisher exact tests (Post-click-2 vs Pre-click-2)
    p_open_all = fisher_exact_two_sided(
        stats["post_c2"]["open_match_ca"], stats["post_c2"]["n"] - stats["post_c2"]["open_match_ca"],
        stats["pre_c2"]["open_match_ca"], stats["pre_c2"]["n"] - stats["pre_c2"]["open_match_ca"],
    )
    p_open_dis = fisher_exact_two_sided(
        stats["post_c2"]["open_dis_match_ca"], stats["post_c2"]["open_disagree"] - stats["post_c2"]["open_dis_match_ca"],
        stats["pre_c2"]["open_dis_match_ca"], stats["pre_c2"]["open_disagree"] - stats["pre_c2"]["open_dis_match_ca"],
    )
    p_rhy_all = fisher_exact_two_sided(
        stats["post_c2"]["rhythm_match_ca"], stats["post_c2"]["n_rhythm"] - stats["post_c2"]["rhythm_match_ca"],
        stats["pre_c2"]["rhythm_match_ca"], stats["pre_c2"]["n_rhythm"] - stats["pre_c2"]["rhythm_match_ca"],
    )
    p_rhy_dis = fisher_exact_two_sided(
        stats["post_c2"]["rhythm_dis_match_ca"], stats["post_c2"]["rhythm_disagree"] - stats["post_c2"]["rhythm_dis_match_ca"],
        stats["pre_c2"]["rhythm_dis_match_ca"], stats["pre_c2"]["rhythm_disagree"] - stats["pre_c2"]["rhythm_dis_match_ca"],
    )
    return stats, dict(p_open_all=p_open_all, p_open_dis=p_open_dis, p_rhy_all=p_rhy_all, p_rhy_dis=p_rhy_dis), examples


# ---------------------------------------------------------------- verdict logic

def decide_verdict(desc, cv, perm_res, wold_real, wold_placebo):
    o_pm = desc["O_post_match"]
    o_pmis = desc["O_post_mis"]
    if (o_pm + o_pmis) < 40 or o_pm < 15 or o_pmis < 15:
        return "Evidence gap", {}

    b_post = cv["beta_full"][0]
    b_oracle_post = cv["beta_oracle"][0]
    b_oracle_pre = cv["beta_oracle"][12]
    delta = b_oracle_post - b_oracle_pre
    se_post = cv["se_post"]
    hr_hi = math.exp(b_post + 1.96 * se_post) if not math.isnan(se_post) else float("inf")

    if perm_res:
        n_p = len(perm_res)
        p_upper = (1 + sum(1 for r in perm_res if r[0] >= b_post)) / (n_p + 1)
        p_lower = (1 + sum(1 for r in perm_res if r[0] <= b_post)) / (n_p + 1)
        p_delta_upper = (1 + sum(1 for r in perm_res if r[3] >= delta)) / (n_p + 1)
    else:
        p_upper = p_lower = p_delta_upper = None

    scored_dates = [(d, n, g) for d, (n, g) in cv["per_group_gain"].items() if n >= 10]
    pos_scored = sum(1 for _, _, g in scored_dates if g > 0)

    meta = dict(
        p_upper=p_upper, p_lower=p_lower, p_delta_upper=p_delta_upper,
        delta=delta, hr_hi=hr_hi,
        scored_dates=len(scored_dates), pos_scored=pos_scored,
    )

    if b_post > 0 and p_upper is not None and p_upper <= 0.05:
        causal_ok = (
            delta > 0
            and p_delta_upper is not None and p_delta_upper <= 0.05
            and wold_real is not None and wold_placebo is not None
            and wold_real > wold_placebo
        )
        gates_ok = (
            cv["gain_total"] > 0
            and len(scored_dates) > 0 and pos_scored * 2 >= len(scored_dates)
            and cv["beta_post_nodom"] > 0
        )
        if gates_ok and causal_ok:
            return "Supported (H_gate)", meta
        if not causal_ok:
            return "Supported shared-bout pattern (H_shared, fails causal gate)", meta
        return "Inconclusive", meta

    if (b_post <= 0 and hr_hi < 1.50) or (b_post < 0 and p_lower is not None and p_lower <= 0.05):
        return "Refuted (H_gate)", meta

    return "Inconclusive", meta


# ---------------------------------------------------------------- full cohort analysis

def analyze_cohort(name, ivs, why, ctx, unit, n_flagged, flag_cens,
                   n_perms=PERMS, procs=1, group_key="date", s19a_frozen=None):
    print(f"\n================ {name} ================")
    print("Candidate reconciliation:")
    for k in REASONS:
        print(f"  {k:18s}: {why[k]}")
    n_events = sum(1 for v in ivs if v["event"])
    print(f"  Total retained    : {len(ivs)} intervals, {n_events} events, {len(ivs) - n_events} censored")
    print(f"  Duplicate flagged : {n_flagged} rows total; {flag_cens} retained intervals censored by flag")

    tl = build_timelines(ctx, unit, cue_filter="all")
    rsets = build_risk_templates(ivs, tl, strata_mode="tag", latest_c2_mode=False)
    g1_list = [v["g1_W"] for v in ivs]
    lg_list = [math.log(v["g1_W_sec"]) - MU_G for v in ivs]
    design, desc, e_own = materialize_design(rsets, g1_list, lg_list)

    print("\nDescriptive counts at equal own elapsed time (primary tag strata):")
    print(f"  Any onset in (t-1, t]  : O = {desc['O_any_on']}")
    print(f"  Post-click-2 MATCH     : O = {desc['O_post_match']:3d}, E_own = {e_own['E_post_match']:7.3f}, O/E = {desc['O_post_match']/max(e_own['E_post_match'],1e-9):.3f}")
    print(f"  Post-click-2 MISMATCH  : O = {desc['O_post_mis']:3d}, E_own = {e_own['E_post_mis']:7.3f}, O/E = {desc['O_post_mis']/max(e_own['E_post_mis'],1e-9):.3f}")
    print(f"  Pre-click-2  MATCH     : O = {desc['O_pre_match']:3d}, E_own = {e_own['E_pre_match']:7.3f}, O/E = {desc['O_pre_match']/max(e_own['E_pre_match'],1e-9):.3f}")
    print(f"  Pre-click-2  MISMATCH  : O = {desc['O_pre_mis']:3d}, E_own = {e_own['E_pre_mis']:7.3f}, O/E = {desc['O_pre_mis']/max(e_own['E_pre_mis'],1e-9):.3f}")

    cv = cv_and_jackknife(ivs, tl, g1_list, lg_list, design, group_key=group_key)
    bf = cv["beta_full"]
    bo = cv["beta_oracle"]
    b_post = bf[0]
    se_post = cv["se_post"]
    hr_post = math.exp(b_post)
    ci_lo = math.exp(b_post - 1.96 * se_post)
    ci_hi = math.exp(b_post + 1.96 * se_post)

    b_opost = bo[0]
    b_opre = bo[12]
    delta = b_opost - b_opre
    se_pre = cv["se_pre"]
    se_delta = cv["se_delta"]

    print(f"\nPrimary model M_full ({len(design)} events, jackknife by {group_key}):")
    print(f"  beta_match_post        : {b_post:+.6f}  (HR {hr_post:.4f}, 95% CI {ci_lo:.4f}–{ci_hi:.4f}, SE {se_post:.6f})")
    print(f"  Held-out gain (LODO)   : {cv['gain_total']:+.6f} nats/event")
    print(f"  Without dom ({cv['dom_group']}, n={cv['dom_n']}): beta_match_post = {cv['beta_post_nodom']:+.6f} (HR {math.exp(cv['beta_post_nodom']):.4f})")
    print("  All M_full coefficients:")
    for nm, val in zip(FULL_NAMES, bf):
        print(f"    {nm:14s}: {val:+.6f}")

    print("\nPre-click-2 Oracle model M_oracle (causal timing asymmetry check):")
    print(f"  beta_match_post (orac) : {b_opost:+.6f}  (HR {math.exp(b_opost):.4f})")
    print(f"  beta_match_pre  (orac) : {b_opre:+.6f}  (HR {math.exp(b_opre):.4f}, 95% CI {math.exp(b_opre - 1.96*se_pre):.4f}–{math.exp(b_opre + 1.96*se_pre):.4f})")
    print(f"  Delta_causal (post-pre): {delta:+.6f}  (SE {se_delta:.6f}, 95% CI {delta - 1.96*se_delta:+.4f} to {delta + 1.96*se_delta:+.4f})")
    print(f"  Delta without dom      : {cv['delta_nodom']:+.6f}")

    print(f"\nPer-{group_key} held-out gain:")
    by_g_counts = defaultdict(Counter)
    for d in design:
        g = d[group_key]
        by_g_counts[g]["ev"] += 1
        if d["xe"][4] == 1.0:
            if d["xe"][0] == 1.0:
                by_g_counts[g]["pm"] += 1
            else:
                by_g_counts[g]["pmis"] += 1
    for g in sorted(cv["per_group_gain"]):
        n_g, gn = cv["per_group_gain"][g]
        print(f"  {g:16s}: n={n_g:3d}, post_match={by_g_counts[g]['pm']:2d}, post_mis={by_g_counts[g]['pmis']:2d}, gain={gn:+.6f}")

    # Older-wearer-coda placebo (W_old >= 60 s earlier, shared subset)
    old_ivs = [v for v in ivs if v["g1_old"] is not None]
    wold_real = wold_placebo = None
    if len(old_ivs) >= 10:
        rsets_old = build_risk_templates(old_ivs, tl, strata_mode="tag", latest_c2_mode=False)
        des_real_old, d_ro, _ = materialize_design(
            rsets_old,
            [v["g1_W"] for v in old_ivs],
            [math.log(v["g1_W_sec"]) - MU_G for v in old_ivs],
        )
        des_plac_old, d_po, _ = materialize_design(
            rsets_old,
            [v["g1_old"] for v in old_ivs],
            [math.log(v["g1_old_sec"]) - MU_G for v in old_ivs],
        )
        bf_ro = fit_cox(des_real_old, FULL_IDX)
        bf_po = fit_cox(des_plac_old, FULL_IDX)
        bo_ro = fit_cox(des_real_old, ORACLE_IDX)
        bo_po = fit_cox(des_plac_old, ORACLE_IDX)
        wold_real = bf_ro[0]
        wold_placebo = bf_po[0]
        print(f"\nOlder-wearer-coda placebo W_old (shared subset: {len(old_ivs)} intervals, {len(des_real_old)} events):")
        print(f"  Real W on subset       : beta_post = {wold_real:+.6f} (HR {math.exp(wold_real):.4f}), beta_pre = {bo_ro[12]:+.6f}, O_pm={d_ro['O_post_match']}/{d_ro['O_post_match']+d_ro['O_post_mis']}")
        print(f"  Placebo W_old (>=60s)  : beta_post = {wold_placebo:+.6f} (HR {math.exp(wold_placebo):.4f}), beta_pre = {bo_po[12]:+.6f}, O_pm={d_po['O_post_match']}/{d_po['O_post_match']+d_po['O_post_mis']}")

    # Tag x Cluster strata (bout-level rival)
    rsets_cl = build_risk_templates(ivs, tl, strata_mode="cluster", latest_c2_mode=False)
    des_cl, _, _ = materialize_design(rsets_cl, g1_list, lg_list)
    bf_cl = fit_cox(des_cl, FULL_IDX)
    bo_cl = fit_cox(des_cl, ORACLE_IDX)
    print(f"\nBout-level rival (tag x cluster strata, {len(des_cl)} events):")
    print(f"  beta_match_post        : {bf_cl[0]:+.6f} (HR {math.exp(bf_cl[0]):.4f})")
    print(f"  M_oracle post / pre    : {bo_cl[0]:+.6f} / {bo_cl[12]:+.6f} (Delta {bo_cl[0]-bo_cl[12]:+.6f})")

    # Permutation null
    perm_res = run_permutations(ivs, rsets, n_perms=n_perms, procs=procs)
    if perm_res:
        n_p = len(perm_res)
        p_up = (1 + sum(1 for r in perm_res if r[0] >= b_post)) / (n_p + 1)
        p_lo = (1 + sum(1 for r in perm_res if r[0] <= b_post)) / (n_p + 1)
        p_du = (1 + sum(1 for r in perm_res if r[3] >= delta)) / (n_p + 1)
        p_pre_up = (1 + sum(1 for r in perm_res if r[2] >= b_opre)) / (n_p + 1)
        med_p = sorted(r[0] for r in perm_res)[n_p // 2]
        med_d = sorted(r[3] for r in perm_res)[n_p // 2]
        med_pre = sorted(r[2] for r in perm_res)[n_p // 2]
        print(f"\nWithin-tag permutation null ({n_p} draws, seed {SEED}):")
        print(f"  beta_match_post        : median null = {med_p:+.6f}, p_upper = {p_up:.4f}, p_lower = {p_lo:.4f}")
        print(f"  beta_match_pre         : median null = {med_pre:+.6f}, p_upper = {p_pre_up:.4f}")
        print(f"  Delta_causal (post-pre): median null = {med_d:+.6f}, p_upper = {p_du:.4f}")

    # Verdict (if S19A) or frozen transfer (if S04)
    if s19a_frozen is None:
        verdict, vmeta = decide_verdict(desc, cv, perm_res, wold_real, wold_placebo)
        print(f"\n>>> FROZEN VERDICT ({name}): {verdict}")
    else:
        bf_s19a, bb_s19a = s19a_frozen
        zs_total = score_heldout(design, bf_s19a, bb_s19a) / len(design)
        print(f"\nFrozen zero-shot S19A -> S04 transfer:")
        print(f"  Zero-shot gain         : {zs_total:+.6f} nats/event ({len(design)} events)")
        for dt in sorted(set(d["date"] for d in design)):
            sub = [d for d in design if d["date"] == dt]
            print(f"    {dt} (n={len(sub):3d})   : {score_heldout(sub, bf_s19a, bb_s19a)/len(sub):+.6f} nats/event")
        o_pm, o_pmis = desc["O_post_match"], desc["O_post_mis"]
        if (o_pm + o_pmis) < 15 or o_pm < 5 or o_pmis < 5:
            t_verdict = "Inconclusive / underpowered"
        elif zs_total > 0 and b_post > 0 and delta > 0:
            t_verdict = "Transfers"
        elif zs_total <= 0 and b_post <= 0 and ci_hi < 1.50:
            t_verdict = "Fails transfer"
        else:
            t_verdict = "Inconclusive"
        print(f"\n>>> FROZEN TRANSFER VERDICT ({name}): {t_verdict}")

    # Pre-registered sensitivities
    print("\nPre-registered sensitivities:")
    for label, filt, lcm, mnum, mden, cont in [
        ("Shared-click screen (1 ms)", "shared", False, 5, 4, False),
        ("IPI-far cues (>0.10 ms)", "ipi_far", False, 5, 4, False),
        ("Continuous similarity (-|log ratio|)", "all", False, 5, 4, True),
        ("Tighter threshold (factor 1.15)", "all", False, 23, 20, False),
        ("Wider threshold (factor 1.40)", "all", False, 7, 5, False),
        ("Latest click-2-arrived cue", "all", True, 5, 4, False),
    ]:
        tls = build_timelines(ctx, unit, cue_filter=filt)
        rss = build_risk_templates(ivs, tls, strata_mode="tag", latest_c2_mode=lcm)
        des_s, ds, _ = materialize_design(rss, g1_list, lg_list, match_num=mnum, match_den=mden, continuous=cont)
        bfs = fit_cox(des_s, FULL_IDX)
        bos = fit_cox(des_s, ORACLE_IDX)
        cvs = cv_and_jackknife(ivs, tls, g1_list, lg_list, des_s, group_key=group_key,
                               latest_c2_mode=lcm, match_num=mnum, match_den=mden, continuous=cont)
        print(f"  {label:38s}: beta_post={bfs[0]:+.4f} (HR {math.exp(bfs[0]):.3f}, CI {math.exp(bfs[0]-1.96*cvs['se_post']):.3f}-{math.exp(bfs[0]+1.96*cvs['se_post']):.3f}), beta_pre={bos[12]:+.4f}, Delta={bos[0]-bos[12]:+.4f}, gain={cvs['gain_total']:+.5f}, O_pm={ds['O_post_match']}/{ds['O_post_match']+ds['O_post_mis']}")

    if group_key == "date" and len(set(d["idn"] for d in design)) > 2:
        cv_idn = cv_and_jackknife(ivs, tl, g1_list, lg_list, design, group_key="idn")
        print(f"  {'Leave-one-wearer-IDN-out':38s}: SE={cv_idn['se_post']:.4f} (HR CI {math.exp(b_post-1.96*cv_idn['se_post']):.3f}-{math.exp(b_post+1.96*cv_idn['se_post']):.3f}), gain={cv_idn['gain_total']:+.5f} ({len(cv_idn['per_group_gain'])} wearer groups)")

    # Secondary diagnostic: Schulz (2008) content-matching audit
    cstats, pvals, examples = content_matching_audit(ivs, tl, unit)
    print("\nSecondary pre-registered diagnostic — Schulz (2008) content matching of joined starts:")
    for bname, title in [
        ("pre_c2", "Pre-click-2 joins (S' < t_A2)"),
        ("post_c2", "Post-click-2 joins (S' >= t_A2)"),
        ("all_join", "All joins (0-1 s)"),
        ("unjoined", "Unjoined starts (latest ended <=10s)"),
    ]:
        st = cstats[bname]
        n = st["n"]
        if n == 0:
            print(f"  {title:38s}: n=0")
            continue
        om = st["open_match_ca"]
        ow = st["open_match_w"]
        od = st["open_disagree"]
        od_ca = st["open_dis_match_ca"]
        od_w = st["open_dis_match_w"]
        nc = st["n_complete_ca"]
        cm = st["count_match_ca"]
        nr = st["n_rhythm"]
        rm = st["rhythm_match_ca"]
        rd = st["rhythm_disagree"]
        rd_ca = st["rhythm_dis_match_ca"]
        rd_w = st["rhythm_dis_match_w"]
        print(
            f"  {title:38s}: n={n:3d} | open_match={om:3d}/{n:3d} ({100*om/n:5.1f}%) | "
            f"count={cm:3d}/{nc:3d} ({100*cm/max(nc,1):5.1f}%) | "
            f"T131_rhythm={rm:3d}/{nr:3d} ({100*rm/max(nr,1):5.1f}%)"
        )
        print(
            f"    {'Disagreements (C_A != W)':36s}: "
            f"open {od:3d} -> copy C_A {od_ca:2d} ({100*od_ca/max(od,1):4.1f}%), repeat W {od_w:2d} ({100*od_w/max(od,1):4.1f}%) | "
            f"rhythm {rd:3d} -> copy C_A {rd_ca:2d} ({100*rd_ca/max(rd,1):4.1f}%), repeat W {rd_w:2d} ({100*rd_w/max(rd,1):4.1f}%)"
        )
    print(f"  Fisher exact p (Post-c2 vs Pre-c2): open_all={pvals['p_open_all']:.4f}, open_disagree={pvals['p_open_dis']:.4f}, rhythm_all={pvals['p_rhy_all']:.4f}, rhythm_disagree={pvals['p_rhy_dis']:.4f}")
    if examples["post_copy_open"] or examples["post_persist_open"]:
        print("  Example post-c2 open-disagreement rows (date, stem, W_line, CA_line, Wp_line, g1_W, g1_CA, g1_Wp):")
        for tag_ex, lst in examples.items():
            for row in lst[:3]:
                print(f"    {tag_ex}: {row}")

    bf_all = fit_cox(design, FULL_IDX)
    bb_all = fit_cox(design, BASE_IDX)
    return bf_all, bb_all


# ---------------------------------------------------------------- synthetic self-tests

def _make_synth_row(line, tag, start_s, gaps_s, focal):
    start = int(round(start_s * 1000)) * (U // 1000)
    gaps = [int(round(g * 1000)) * (U // 1000) for g in gaps_s]
    clicks = [start]
    for g in gaps:
        clicks.append(clicks[-1] + g)
    return dict(
        line=line, tag=tag, stem=tag, n=len(clicks), gaps=gaps,
        start=start, clicks=clicks, last=clicks[-1], end=clicks[-1], reach=clicks[-1],
        complete=True, g1=(gaps[0] if gaps else None), c2=(clicks[1] if len(clicks) > 1 else None),
        g1_sec=(gaps[0] / U if gaps else None), focal=focal, ipi=None, idn=tag,
        flag=False, shared_click=False, ipi_far=False,
    )


def _simulate_world(mode, seed=101):
    """Simulate 8 synthetic tags (1 date each) under World A (H_gate), B (H_shared), or C (H_blind)."""
    rng = random.Random(seed)
    rows = []
    tdate = {}
    tidn = {}
    line = 1
    for d in range(8):
        tag = f"sw9{d:02d}a"
        date = f"2020-01-{d+1:02d}"
        tdate[tag] = date
        tidn[tag] = tag
        t_cur = 10.0
        for bout in range(10 if mode == "shared_bout" else 6):
            # Each bout lasts ~70 s, separated by 50 s
            t_bout_end = t_cur + 70.0
            bout_fast = (bout % 2 == 0)
            t_w = t_cur
            t_o = t_cur + rng.uniform(0.3, 1.5)
            # Generate wearer and other streams
            wear_rows_b = []
            oth_rows_b = []
            # First generate other-voice stream on ~3.8 s cycle
            t_x = t_o
            while t_x < t_bout_end:
                if mode == "shared_bout":
                    # Chorus bouts (bout%2==0): 90% match same shared type (fast or slow per bout),
                    # quiet bouts: random 50/50 types with no co-starting
                    if bout_fast:
                        bout_is_long = ((d + bout) % 4 == 0)
                        use_long = bout_is_long if rng.random() < 0.90 else (not bout_is_long)
                        g1_o = rng.uniform(0.42, 0.48) if use_long else rng.uniform(0.16, 0.20)
                    else:
                        g1_o = rng.uniform(0.16, 0.20) if rng.random() < 0.5 else rng.uniform(0.42, 0.48)
                else:
                    g1_o = rng.uniform(0.16, 0.20) if rng.random() < 0.5 else rng.uniform(0.42, 0.48)
                oth_rows_b.append((t_x, [g1_o, 0.20, 0.15, 0.15]))
                t_x += rng.uniform(3.2, 4.6)

            # Generate wearer stream step-by-step in 0.05 s ticks
            def draw_w_g1():
                if mode == "shared_bout" and bout_fast:
                    bout_is_long = ((d + bout) % 4 == 0)
                    use_long = bout_is_long if rng.random() < 0.90 else (not bout_is_long)
                    return rng.uniform(0.42, 0.48) if use_long else rng.uniform(0.16, 0.20)
                return rng.uniform(0.16, 0.20) if rng.random() < 0.5 else rng.uniform(0.42, 0.48)

            w_g1 = draw_w_g1()
            w_end = t_w + w_g1 + 0.50
            wear_rows_b.append((t_w, [w_g1, 0.20, 0.15, 0.15]))
            dt = 0.05
            t_sim = w_end + dt
            while t_sim < t_bout_end:
                el = t_sim - w_end
                # Base own-cycle hazard peaking around 3.5 s
                base_h = 0.08 + 0.35 * math.exp(-0.5 * ((el - 3.5) / 1.0) ** 2)
                # Find latest other onset in (t_sim - 1, t_sim]
                cands = [o for o in oth_rows_b if t_sim - 1.0 < o[0] <= t_sim]
                mult = 1.0
                if cands:
                    co = cands[-1]
                    c2_t = co[0] + co[1][0]
                    is_match = (0.8 * w_g1 <= co[1][0] <= 1.25 * w_g1)
                    if mode == "gate":
                        if t_sim >= c2_t and is_match:
                            mult = 4.5
                        elif t_sim >= c2_t:
                            mult = 1.0
                        else:
                            mult = 1.3
                    elif mode == "shared_bout":
                        # Co-start strongly in chorus bouts equally before and after click 2
                        mult = 4.0 if bout_fast else 0.7
                    elif mode == "blind":
                        mult = 2.5
                p_start = 1.0 - math.exp(-base_h * mult * dt)
                if rng.random() < p_start:
                    w_g1 = draw_w_g1()
                    wear_rows_b.append((t_sim, [w_g1, 0.20, 0.15, 0.15]))
                    w_end = t_sim + w_g1 + 0.50
                    t_sim = w_end + dt
                else:
                    t_sim += dt

            for s, gs in oth_rows_b:
                rows.append(_make_synth_row(line, tag, s, gs, 0))
                line += 1
            for s, gs in wear_rows_b:
                rows.append(_make_synth_row(line, tag, s, gs, 1))
                line += 1
            t_cur = t_bout_end + 50.0
    return rows, tdate, tidn


def run_self_tests():
    print("Running synthetic self-tests...")

    # Test 1 & 2: Strict causality invariance on FULL M_full 12-vector and exact window boundaries
    r_w0 = _make_synth_row(1, "sw001a", 10.0, [0.40, 0.20, 0.15, 0.15], 1)
    r_w1 = _make_synth_row(3, "sw001a", 12.30, [0.40, 0.20, 0.15, 0.15], 1)  # starts BEFORE c2 (12.42)
    r_w2 = _make_synth_row(4, "sw001a", 16.00, [0.40, 0.20, 0.15, 0.15], 1)
    r_w3 = _make_synth_row(6, "sw001a", 18.50, [0.40, 0.20, 0.15, 0.15], 1)  # starts AFTER c2 (18.42)
    r_o1 = _make_synth_row(2, "sw001a", 12.0, [0.42, 0.20, 0.15, 0.15], 0)
    r_o1_mut_c2 = _make_synth_row(2, "sw001a", 12.0, [0.85, 0.20, 0.15, 0.15], 0)  # future click 2 moved
    r_o2 = _make_synth_row(5, "sw001a", 18.0, [0.42, 0.20, 0.15, 0.15], 0)
    r_o2_mut3 = _make_synth_row(5, "sw001a", 18.0, [0.42, 0.99, 0.88, 0.77], 0)    # future clicks 3+ moved

    td_s = {"sw001a": "2020-01-01"}
    ivs_a, _, ctx_a, _, _ = build_s19a_cohort([r_w0, r_o1, r_w1, r_w2, r_o2, r_w3], td_s, td_s)
    ivs_b, _, ctx_b, _, _ = build_s19a_cohort([r_w0, r_o1_mut_c2, r_w1, r_w2, r_o2_mut3, r_w3], td_s, td_s)
    rs_a = build_risk_templates(ivs_a, build_timelines(ctx_a, U))
    rs_b = build_risk_templates(ivs_b, build_timelines(ctx_b, U))
    des_a, _, _ = materialize_design(rs_a, [v["g1_W"] for v in ivs_a], [math.log(v["g1_W_sec"]) - MU_G for v in ivs_a])
    des_b, _, _ = materialize_design(rs_b, [v["g1_W"] for v in ivs_b], [math.log(v["g1_W_sec"]) - MU_G for v in ivs_b])
    assert len(des_a) == 3 and len(des_b) == 3
    # Check EVERY ONE of the 12 causal M_full columns at events w0->w1 (pre-c2) and w2->w3 (post-c2)
    assert des_a[0]["xe"][:12] == des_b[0]["xe"][:12], f"Pre-c2 leak: {des_a[0]['xe'][:12]} != {des_b[0]['xe'][:12]}"
    assert des_a[2]["xe"][:12] == des_b[2]["xe"][:12], f"Post-c2 leak: {des_a[2]['xe'][:12]} != {des_b[2]['xe'][:12]}"

    tl1 = build_timelines(ctx_a, U)["sw001a"]
    # Exactly at click 2: has_c2=1, pre_c2=0; 1 tick before click 2: has_c2=0, pre_c2=1
    t_at_c2 = r_o1["c2"]
    assert eval_cue_at(t_at_c2, tl1)[3:5] == (1, 0)
    assert eval_cue_at(t_at_c2 - 1, tl1)[3:5] == (0, 1)
    # Left-open onset window: t = start + 1 s excluded
    assert eval_cue_at(r_o1["start"] + U, tl1)[0:4] == (0, 0, 0, 0)
    print("  [PASS] Test 1 & 2: strict 12-feature M_full causality and exact boundary checks")

    # Test 6: Optimizer vs brute-force grid on small 2-param problem
    mini_des = [
        dict(xe=(1.0, 0.5), xs=[(1.0, 0.5), (0.0, 0.2), (1.0, -0.3)], ms=[1, 2, 1]),
        dict(xe=(0.0, -0.4), xs=[(0.0, -0.4), (1.0, 0.8)], ms=[1, 1]),
        dict(xe=(1.0, 0.2), xs=[(1.0, 0.2), (0.0, 0.0), (0.0, -0.5)], ms=[1, 1, 2]),
    ]
    b_nr = fit_cox(mini_des, (0, 1), lam=1.0)
    # Coordinate refinement from grid
    best = [0.0, 0.0]
    best_ll = eval_loglik(mini_des, (0, 1), best, lam=1.0)
    step = 0.5
    while step > 1e-10:
        improved = False
        for k in (0, 1):
            for sgn in (-1.0, 1.0):
                cand = best[:]
                cand[k] += sgn * step
                ll = eval_loglik(mini_des, (0, 1), cand, lam=1.0)
                if ll > best_ll:
                    best, best_ll, improved = cand, ll, True
        if not improved:
            step *= 0.5
    assert max(abs(a - b) for a, b in zip(b_nr, best)) < 1e-8
    print("  [PASS] Test 6: Newton-Raphson matches brute-force optimizer (< 1e-8)")

    # Test 3, 4, 5: Synthetic Worlds A (gate), B (shared_bout), C (blind)
    for mode, label in [("gate", "World A (H_gate)"), ("shared_bout", "World B (H_shared)"), ("blind", "World C (H_blind)")]:
        rows, tdate, tidn = _simulate_world(mode, seed=101)
        ivs, why, ctx, _, _ = build_s19a_cohort(rows, tdate, tidn)
        tl = build_timelines(ctx, U)
        rsets = build_risk_templates(ivs, tl, strata_mode="tag")
        g1s = [v["g1_W"] for v in ivs]
        lgs = [math.log(v["g1_W_sec"]) - MU_G for v in ivs]
        des, desc, _ = materialize_design(rsets, g1s, lgs)
        cv = cv_and_jackknife(ivs, tl, g1s, lgs, des, group_key="date")
        perms = run_permutations(ivs, rsets, n_perms=39, procs=4)
        # W_old subset
        old_ivs = [v for v in ivs if v["g1_old"] is not None]
        rs_o = build_risk_templates(old_ivs, tl, strata_mode="tag")
        d_ro, _, _ = materialize_design(rs_o, [v["g1_W"] for v in old_ivs], [math.log(v["g1_W_sec"]) - MU_G for v in old_ivs])
        d_po, _, _ = materialize_design(rs_o, [v["g1_old"] for v in old_ivs], [math.log(v["g1_old_sec"]) - MU_G for v in old_ivs])
        wr = fit_cox(d_ro, FULL_IDX)[0]
        wp = fit_cox(d_po, FULL_IDX)[0]
        verd, _ = decide_verdict(desc, cv, perms, wr, wp)
        b_post = cv["beta_full"][0]
        b_pre = cv["beta_oracle"][12]
        delta = cv["beta_oracle"][0] - b_pre
        print(f"  [{label}] events={len(des)}, beta_post={b_post:+.3f}, beta_pre={b_pre:+.3f}, Delta={delta:+.3f}, W_old={wp:+.3f} vs real={wr:+.3f} -> {verd}")
        if mode == "gate":
            assert b_post > 0.5 and delta > 0.4 and verd == "Supported (H_gate)", f"World A failed: {verd}"
        elif mode == "shared_bout":
            assert b_post > 0.3 and b_pre > 0.15 and verd == "Supported shared-bout pattern (H_shared, fails causal gate)", f"World B unexpected: {verd}"
        elif mode == "blind":
            assert abs(b_post) < 0.4 and verd != "Supported (H_gate)", f"World C falsely passed H_gate: {verd}"
    print("  [PASS] Tests 3, 4, 5: Synthetic Worlds A, B, C behaved as specified")
    print("All self-tests passed.")


# ---------------------------------------------------------------- CLI

def main():
    ap = argparse.ArgumentParser(description="Opening-matched wearer joining test (S19A + S04)")
    ap.add_argument("root", nargs="?", help="Directory holding external inputs (S01/, S19A/, S04/)")
    ap.add_argument("--test", action="store_true", help="Run synthetic self-tests only")
    ap.add_argument("--s19a", action="store_true", help="Run S19A primary analysis")
    ap.add_argument("--s04", action="store_true", help="Run S04 frozen transfer analysis")
    ap.add_argument("--all", action="store_true", help="Run S19A primary + release check + S04 frozen transfer")
    ap.add_argument("--perms", type=int, default=PERMS, help="Number of within-tag permutations (default 499)")
    ap.add_argument("--procs", type=int, default=4, help="Worker processes for permutations")
    args = ap.parse_args()

    if args.test:
        run_self_tests()
        return
    if not args.root:
        ap.error("Specify input root directory or --test")

    hashes = load_manifest()
    do_s19a = args.s19a or args.all or (not args.s04)
    do_s04 = args.s04 or args.all

    s19a_frozen = None
    if do_s19a:
        rows, tdate, tidn = load_s19a(args.root, hashes, release_trim=False)
        ivs, why, ctx, n_flg, flg_c = build_s19a_cohort(rows, tdate, tidn)
        s19a_frozen = analyze_cohort(
            "S19A (2014–2016 Dominica tags, primary)",
            ivs, why, ctx, U, n_flg, flg_c,
            n_perms=args.perms, procs=args.procs, group_key="date", s19a_frozen=None,
        )
        # Pre-registered sensitivity 6: suspected tag-release trim (30 s margin)
        rows_rel, tdate_rel, tidn_rel = load_s19a(args.root, hashes, release_trim=True)
        ivs_rel, why_rel, ctx_rel, _, _ = build_s19a_cohort(rows_rel, tdate_rel, tidn_rel)
        tl_rel = build_timelines(ctx_rel, U)
        rs_rel = build_risk_templates(ivs_rel, tl_rel, strata_mode="tag")
        des_rel, d_rel, _ = materialize_design(
            rs_rel, [v["g1_W"] for v in ivs_rel], [math.log(v["g1_W_sec"]) - MU_G for v in ivs_rel]
        )
        cv_rel = cv_and_jackknife(ivs_rel, tl_rel, [v["g1_W"] for v in ivs_rel],
                                  [math.log(v["g1_W_sec"]) - MU_G for v in ivs_rel], des_rel, group_key="date")
        print("\nPre-registered sensitivity 6 — S19A with suspected tag-release trim (-30 s):")
        print(
            f"  Retained: {len(ivs_rel)} intervals, {len(des_rel)} events | "
            f"beta_post={cv_rel['beta_full'][0]:+.4f} (HR {math.exp(cv_rel['beta_full'][0]):.3f}, "
            f"CI {math.exp(cv_rel['beta_full'][0]-1.96*cv_rel['se_post']):.3f}-{math.exp(cv_rel['beta_full'][0]+1.96*cv_rel['se_post']):.3f}), "
            f"beta_pre={cv_rel['beta_oracle'][12]:+.4f}, Delta={cv_rel['beta_oracle'][0]-cv_rel['beta_oracle'][12]:+.4f}, "
            f"gain={cv_rel['gain_total']:+.5f}, O_pm={d_rel['O_post_match']}/{d_rel['O_post_match']+d_rel['O_post_mis']}"
        )

    if do_s04:
        if s19a_frozen is None:
            rows, tdate, tidn = load_s19a(args.root, hashes, release_trim=False)
            ivs, _, ctx, _, _ = build_s19a_cohort(rows, tdate, tidn)
            tl = build_timelines(ctx, U)
            rsets = build_risk_templates(ivs, tl, strata_mode="tag")
            des, _, _ = materialize_design(rsets, [v["g1_W"] for v in ivs], [math.log(v["g1_W_sec"]) - MU_G for v in ivs])
            s19a_frozen = (fit_cox(des, FULL_IDX), fit_cox(des, BASE_IDX))
        sheets = load_s04(args.root, hashes)
        ivs4, why4, ctx4, n_flg4, flg_c4 = build_s04_cohort(sheets)
        analyze_cohort(
            "S04 (May 2018 Dominica tags, frozen transfer)",
            ivs4, why4, ctx4, F(1), n_flg4, flg_c4,
            n_perms=args.perms, procs=args.procs, group_key="stem", s19a_frozen=s19a_frozen,
        )


if __name__ == "__main__":
    main()
