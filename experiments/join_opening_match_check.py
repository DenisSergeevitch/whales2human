#!/usr/bin/env python3
"""Independent blind verification script for join-opening-match-plan.md.

Implemented strictly from experiments/join-opening-match-plan.md and
experiments/join-opening-match.sha256 using only the Python standard library
(plus lazy `import xlrd` when loading S04 .xls files).
"""

import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
import concurrent.futures
import csv
from dataclasses import dataclass
import datetime
from fractions import Fraction
import hashlib
import math
from pathlib import Path
import random
from statistics import median
import sys

# Exact constants from frozen plan
U = 10**22  # S19A ticks per second
MU_G = math.log(0.30)
LAM = 1.0
PERM_SEED = 20261222
JK_Z = 1.96
MAX_NR_ITER = 100
NR_TOL = 1e-10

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

S04_SCREEN_ONLY = frozenset({
    "sw140b_Coda_19",
    "sw140b_Coda_21",
    "sw140b_Coda_26",
})

BASE_NAMES = (
    "on_0",
    "on_1",
    "on_2",
    "has_c2",
    "c2_log_g1_A",
    "c2_log_g1_W",
    "log_g1_W",
    "z_end",
    "a",
    "b",
    "w",
)

FULL_NAMES = ("z_match_post",) + BASE_NAMES

ORACLE_NAMES = FULL_NAMES + (
    "z_match_pre",
    "pre_log_g1_A",
    "pre_log_g1_W",
)


@dataclass
class CodaRow:
    cohort: str
    stem: str
    tag: str
    date: str
    idn: str
    line: int
    focal: object  # 1, 0, or None
    n_clicks: int
    clicks: tuple
    gaps: tuple
    complete: bool
    start: object
    last: object
    end: object
    reach: object
    g1: object
    g1_sec: object
    log_g1_c: object
    c2: object
    ipi: object  # Fraction or None
    flagged: bool = False
    cluster_id: int = -1
    cluster_end: object = None


@dataclass
class Interval:
    idx: int
    stem: str
    tag: str
    date: str
    idn: str
    cluster_id: int
    w: CodaRow
    w_next: object
    E: object
    stop: object
    elapsed: object
    event: bool
    g1_W: object
    g1_W_sec: float
    log_g1_W: float


# ---------------------------------------------------------------------------
# Exact arithmetic & matching helpers
# ---------------------------------------------------------------------------

def parse_s19a_ticks(s):
    f = Fraction(s.strip()) * U
    if f.denominator != 1:
        raise ValueError(f"Non-integer tick value for {s!r}: {f}")
    return int(f)


def opening_match(g1_a, g1_w, num=5, den=4):
    """Exact |log(g1_a / g1_w)| <= log(num / den)."""
    return den * g1_w <= num * g1_a and den * g1_a <= num * g1_w


def rhythm_match_t131(row_x, row_y):
    """Exact T-131 / T-959 full rhythm match: complete, equal n_clicks,
    every normalized gap within 0.10 (exact Fraction(1, 10))."""
    if not (row_x.complete and row_y.complete):
        return False
    if row_x.n_clicks != row_y.n_clicks:
        return False
    if len(row_x.gaps) != len(row_y.gaps) or len(row_x.gaps) == 0:
        return False
    sx = sum(row_x.gaps)
    sy = sum(row_y.gaps)
    if sx <= 0 or sy <= 0:
        return False
    tol = Fraction(1, 10)
    for gx, gy in zip(row_x.gaps, row_y.gaps):
        if abs(Fraction(gx, sx) - Fraction(gy, sy)) > tol:
            return False
    return True


def fisher_exact_two_sided(a, b, c, d):
    """Exact two-sided Fisher's exact p-value for 2x2 table [[a, b], [c, d]]."""
    r1 = a + b
    r2 = c + d
    c1 = a + c
    n = r1 + r2
    if n == 0 or r1 == 0 or r2 == 0 or c1 == 0 or (b + d) == 0:
        return 1.0
    denom = math.comb(n, c1)
    obs = math.comb(r1, a) * math.comb(r2, c)
    k_lo = max(0, c1 - r2)
    k_hi = min(r1, c1)
    num = 0
    for k in range(k_lo, k_hi + 1):
        val = math.comb(r1, k) * math.comb(r2, c1 - k)
        if val <= obs:
            num += val
    return min(1.0, num / denom)


# ---------------------------------------------------------------------------
# SHA-256 verification
# ---------------------------------------------------------------------------

def verify_sha256(inputs_dir, need_s04=True):
    sha_file = Path(__file__).resolve().parent / "join-opening-match.sha256"
    if not sha_file.is_file():
        raise FileNotFoundError(f"Missing manifest: {sha_file}")
    root = Path(inputs_dir)
    verified = 0
    with sha_file.open(encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split()
            if len(parts) < 2:
                continue
            expected, rel = parts[0], parts[1]
            if (not need_s04) and rel.startswith("S04/"):
                continue
            fpath = root / rel
            if not fpath.is_file():
                raise FileNotFoundError(f"Missing input file: {fpath}")
            h = hashlib.sha256()
            with fpath.open("rb") as inp:
                while True:
                    chunk = inp.read(1 << 20)
                    if not chunk:
                        break
                    h.update(chunk)
            got = h.hexdigest()
            if got != expected:
                raise ValueError(
                    f"SHA-256 mismatch for {rel}: expected {expected}, got {got}"
                )
            verified += 1
    return verified


# ---------------------------------------------------------------------------
# S01 / S19A loading and cohort construction
# ---------------------------------------------------------------------------

def load_s01_dates(inputs_dir):
    path = Path(inputs_dir) / "S01" / "DominicaCodas.csv"
    dates = {}
    with path.open(encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh):
            cid = row["codaNUM2018"].strip()
            raw = row["Date"].strip().replace("/", "-")
            d_s, m_s, y_s = raw.split("-")
            iso = f"{int(y_s):04d}-{int(m_s):02d}-{int(d_s):02d}"
            dates[cid] = iso
    return dates


def load_s19a_rows(inputs_dir, s01_dates):
    path = Path(inputs_dir) / "S19A" / "dswp-2014-2016-retagged-maor-2025.csv"
    raw_rows = []
    tag_date_counts = defaultdict(Counter)
    tag_idn_counts = defaultdict(Counter)

    with path.open(encoding="utf-8-sig", newline="") as fh:
        for lineno, row in enumerate(csv.DictReader(fh), start=2):
            tag = row["Tag"].strip()
            cid = row["codaNUM2018"].strip()
            if cid in s01_dates:
                tag_date_counts[tag][s01_dates[cid]] += 1
            f_str = row["Focal"].strip()
            if f_str in ("1", "1.0"):
                focal = 1
            elif f_str in ("0", "0.0"):
                focal = 0
            elif f_str == "":
                focal = None
            else:
                raise ValueError(f"Unexpected Focal value at line {lineno}: {f_str!r}")
            idn_raw = row["IDN"].strip()
            if focal == 1 and idn_raw:
                tag_idn_counts[tag][idn_raw] += 1

            n_clicks = int(Fraction(row["nClicks"].strip()))
            start = parse_s19a_ticks(row["TsTo"])
            clicks = [start]
            gaps = []
            for k in range(1, 41):
                val_s = row[f"ICI{k}"].strip()
                if not val_s or val_s.lower() in ("na", "nan"):
                    break
                gv = parse_s19a_ticks(val_s)
                if gv <= 0:
                    break
                gaps.append(gv)
                clicks.append(clicks[-1] + gv)

            # Stored gaps up to min(nClicks - 1, 40) for duplicate screen
            dup_gaps = []
            for k in range(1, min(n_clicks - 1, 40) + 1):
                val_s = row[f"ICI{k}"].strip()
                if not val_s or val_s.lower() in ("na", "nan"):
                    dup_gaps.append(None)
                else:
                    gv = parse_s19a_ticks(val_s)
                    dup_gaps.append(gv if gv > 0 else None)

            # Row median IPI from IPI1..IPI40 in (0, 20) ms
            ipi_vals = []
            for k in range(1, 41):
                val_s = row[f"IPI{k}"].strip()
                if not val_s or val_s.lower() in ("na", "nan"):
                    continue
                fv = Fraction(val_s)
                if 0 < fv < 20:
                    ipi_vals.append(fv)
            row_ipi = median(ipi_vals) if ipi_vals else None

            complete = (n_clicks <= 40) and (len(clicks) == n_clicks)
            end = clicks[-1] if complete else None
            reach = clicks[-1]
            g1 = gaps[0] if (len(gaps) >= 1 and gaps[0] > 0) else None
            g1_sec = (g1 / U) if g1 is not None else None
            log_g1_c = (math.log(g1_sec) - MU_G) if g1_sec is not None else None
            c2 = clicks[1] if g1 is not None else None

            raw_rows.append((
                lineno, tag, focal, n_clicks, tuple(clicks), tuple(gaps),
                tuple(dup_gaps), complete, start, clicks[-1], end, reach,
                g1, g1_sec, log_g1_c, c2, row_ipi
            ))

    tag_date = {}
    for tag, cnt in tag_date_counts.items():
        tag_date[tag] = cnt.most_common(1)[0][0]
    for check_tag in ("sw115b", "sw133b", "sw134a"):
        if not tag_date[check_tag].startswith("2016-"):
            raise AssertionError(
                f"Expected {check_tag} in 2016, got {tag_date[check_tag]}"
            )
    # Cross-check DSWP day-of-year convention across all S19A tags
    for tag, iso in sorted(tag_date.items()):
        dt = datetime.date.fromisoformat(iso)
        if dt.timetuple().tm_yday != int(tag[2:5]):
            raise AssertionError(
                f"DOY convention mismatch on {tag}: {iso} vs {tag[2:5]}"
            )

    tag_idn = {}
    for tag in tag_date:
        if tag == "sw103a":
            tag_idn[tag] = "UNID_sw103a"
        elif tag in tag_idn_counts:
            tag_idn[tag] = tag_idn_counts[tag].most_common(1)[0][0]
        else:
            tag_idn[tag] = "UNLABELED"

    rows = []
    dup_gaps_by_line = {}
    for item in raw_rows:
        (lineno, tag, focal, n_clicks, clicks, gaps, dup_gaps,
         complete, start, last, end, reach, g1, g1_sec, log_g1_c, c2, row_ipi) = item
        rows.append(CodaRow(
            cohort="S19A",
            stem=tag,
            tag=tag,
            date=tag_date[tag],
            idn=tag_idn[tag],
            line=lineno,
            focal=focal,
            n_clicks=n_clicks,
            clicks=clicks,
            gaps=gaps,
            complete=complete,
            start=start,
            last=last,
            end=end,
            reach=reach,
            g1=g1,
            g1_sec=g1_sec,
            log_g1_c=log_g1_c,
            c2=c2,
            ipi=row_ipi,
        ))
        dup_gaps_by_line[lineno] = dup_gaps
    return rows, dup_gaps_by_line, tag_date, tag_idn


def build_s19a_cohort(rows_in, dup_gaps_by_line, release_trim=False, trim_before_dup=True):
    # Fresh copies so flagged/cluster state never leaks across sensitivity runs
    rows = [
        CodaRow(
            cohort=r.cohort, stem=r.stem, tag=r.tag, date=r.date, idn=r.idn,
            line=r.line, focal=r.focal, n_clicks=r.n_clicks, clicks=r.clicks,
            gaps=r.gaps, complete=r.complete, start=r.start, last=r.last,
            end=r.end, reach=r.reach, g1=r.g1, g1_sec=r.g1_sec,
            log_g1_c=r.log_g1_c, c2=r.c2, ipi=r.ipi
        )
        for r in rows_in
    ]

    def apply_trim(rlist):
        out = []
        for r in rlist:
            if r.tag in RELEASE_FLAGS:
                cutoff = (RELEASE_FLAGS[r.tag] - 30) * U
                if r.reach >= cutoff:
                    continue
            out.append(r)
        return out

    if release_trim and trim_before_dup:
        rows = apply_trim(rows)

    # Duplicate flags across all tags of the same date
    two_ms = 2 * U // 1000
    by_date = defaultdict(list)
    for r in rows:
        by_date[r.date].append(r)

    for dt, drows in by_date.items():
        w_rows = [r for r in drows if r.focal == 1]
        by_nc = defaultdict(list)
        for r in drows:
            by_nc[r.n_clicks].append(r)
        for w in w_rows:
            wg = dup_gaps_by_line[w.line]
            for o in by_nc[w.n_clicks]:
                if o.tag == w.tag:
                    continue
                og = dup_gaps_by_line[o.line]
                if len(wg) != len(og):
                    continue
                ok = True
                for a, b in zip(wg, og):
                    if a is None or b is None or abs(a - b) > two_ms:
                        ok = False
                        break
                if ok:
                    w.flagged = True
                    o.flagged = True

    if release_trim and not trim_before_dup:
        rows = apply_trim(rows)

    n_flagged_total = sum(1 for r in rows if r.flagged)
    n_flagged_wearer = sum(1 for r in rows if r.flagged and r.focal == 1)

    # Clusters and wearer silence intervals per tag
    by_tag = defaultdict(list)
    for r in rows:
        by_tag[r.tag].append(r)

    excl = Counter()
    intervals = []
    n_flag_censored = 0
    thirty_s = 30 * U
    sixty_s = 60 * U
    seven_s = 7 * U

    for tag in sorted(by_tag):
        trows = sorted(by_tag[tag], key=lambda r: (r.start, r.line))
        cid = -1
        max_reach = None
        c_end = {}
        for r in trows:
            if cid == -1 or r.start > max_reach + thirty_s:
                cid += 1
                max_reach = r.reach
            else:
                if r.reach > max_reach:
                    max_reach = r.reach
            r.cluster_id = cid
            c_end[cid] = max_reach
        for r in trows:
            r.cluster_end = c_end[r.cluster_id]

        w_rows = [r for r in trows if r.focal == 1]
        if not w_rows:
            excl["focal unknown"] += len(trows)
            continue

        blocked = [
            (r.last, r.last + seven_s)
            for r in trows
            if r.focal == 0 and not r.complete
        ]
        flagged_rows = [r for r in trows if r.flagged]

        for idx, w in enumerate(w_rows):
            w_next = w_rows[idx + 1] if idx + 1 < len(w_rows) else None
            if not w.complete:
                excl["unknown end"] += 1
                continue
            if w.g1 is None:
                excl["no opening gap"] += 1
                continue
            E = w.end
            if w.flagged or any(
                fr.start <= E and fr.reach >= E - sixty_s
                for fr in flagged_rows
            ):
                excl["duplicate flag"] += 1
                continue
            if w_next is not None and w_next.start <= E:
                excl["own overlap"] += 1
                continue
            if any(s <= E < e for s, e in blocked):
                excl["origin blocked"] += 1
                continue

            stop = min(E + sixty_s, w.cluster_end)
            event = False
            if (
                w_next is not None
                and w_next.start > E
                and w_next.cluster_id == w.cluster_id
                and w_next.start - E <= sixty_s
                and w_next.start <= stop
            ):
                stop = w_next.start
                event = True

            # Blocked span censoring: E < s < stop
            b_hits = [s for s, _e in blocked if E < s < stop]
            if b_hits:
                stop = min(b_hits)
                event = False

            # Flag censoring: E < fs <= stop
            f_hits = [fr.start for fr in flagged_rows if E < fr.start <= stop]
            if f_hits:
                stop = min(f_hits)
                event = False
                n_flag_censored += 1

            if stop <= E:
                excl["no follow-up"] += 1
                continue

            excl["retained"] += 1
            intervals.append(Interval(
                idx=len(intervals),
                stem=tag,
                tag=tag,
                date=w.date,
                idn=w.idn,
                cluster_id=w.cluster_id,
                w=w,
                w_next=w_next,
                E=E,
                stop=stop,
                elapsed=stop - E,
                event=event,
                g1_W=w.g1,
                g1_W_sec=w.g1_sec,
                log_g1_W=w.log_g1_c,
            ))

    # Assign canonical index ordering
    for i, iv in enumerate(intervals):
        iv.idx = i

    meta = {
        "n_flagged_total": n_flagged_total,
        "n_flagged_wearer": n_flagged_wearer,
        "n_flag_censored": n_flag_censored,
        "excl": excl,
        "by_stem": dict(by_tag),
    }
    return rows, intervals, meta


# ---------------------------------------------------------------------------
# S04 loading and cohort construction
# ---------------------------------------------------------------------------

def load_s04_cohort(inputs_dir):
    import xlrd  # lazy import only for S04

    s04_dir = Path(inputs_dir) / "S04"
    sha_file = Path(__file__).resolve().parent / "join-opening-match.sha256"
    sheet_names = []
    with sha_file.open(encoding="utf-8") as fh:
        for line in fh:
            parts = line.strip().split()
            if len(parts) >= 2 and parts[1].startswith("S04/"):
                sheet_names.append(parts[1].split("/", 1)[1])
    sheet_names.sort()

    sheets = {}
    all_rows = []
    for fname in sheet_names:
        fpath = s04_dir / fname
        stem = fpath.stem
        tag = stem.split("_")[0]
        doy = int(tag[2:5])
        iso = (datetime.date(2018, 1, 1) + datetime.timedelta(days=doy - 1)).isoformat()
        wb = xlrd.open_workbook(str(fpath))
        sh = wb.sheet_by_index(0)
        srows = []
        has_roles = True
        for r_idx in range(1, sh.nrows):
            v = sh.row_values(r_idx)
            if not any(x != "" and x is not None for x in v):
                continue
            size = int(round(float(v[0])))
            fv = v[1]
            if fv in (1, 1.0):
                focal = 1
            elif fv in (0, 0.0):
                focal = 0
            else:
                focal = None
                has_roles = False

            ipi = None
            if len(v) > 3 and v[3] != "" and v[3] is not None:
                fv3 = float(v[3])
                if 0.0 < fv3 < 20.0:
                    ipi = Fraction(round(fv3 * 100), 100)

            times = []
            for cell in v[4:]:
                if cell == "" or cell is None:
                    continue
                times.append(Fraction(float(cell)))
            gaps = [b - a for a, b in zip(times, times[1:])]
            complete = (len(times) >= 2) and (size == len(times))
            g1 = gaps[0] if (len(gaps) >= 1 and gaps[0] > 0) else None
            g1_sec = float(g1) if g1 is not None else None
            log_g1_c = (math.log(g1_sec) - MU_G) if g1_sec is not None else None
            c2 = times[1] if g1 is not None else None
            row = CodaRow(
                cohort="S04",
                stem=stem,
                tag=tag,
                date=iso,
                idn=tag,
                line=r_idx + 1,
                focal=focal,
                n_clicks=size,
                clicks=tuple(times),
                gaps=tuple(gaps),
                complete=complete,
                start=times[0] if times else None,
                last=times[-1] if times else None,
                end=times[-1] if complete else None,
                reach=times[-1] if times else None,
                g1=g1,
                g1_sec=g1_sec,
                log_g1_c=log_g1_c,
                c2=c2,
                ipi=ipi,
            )
            srows.append(row)
            all_rows.append(row)

        sheets[stem] = {
            "stem": stem,
            "tag": tag,
            "date": iso,
            "has_roles": has_roles,
            "screen_only": stem in S04_SCREEN_ONLY,
            "rows": srows,
        }

    # Cross-tag same-date duplicate flagging across ALL 30 sheets
    two_ms = Fraction(2, 1000)
    by_date = defaultdict(list)
    for info in sheets.values():
        by_date[info["date"]].extend(info["rows"])

    for dt, drows in by_date.items():
        w_rows = [r for r in drows if r.focal == 1 and r.complete]
        by_key = defaultdict(list)
        for r in drows:
            by_key[(r.n_clicks, len(r.clicks))].append(r)
        for w in w_rows:
            for o in by_key[(w.n_clicks, len(w.clicks))]:
                if o.tag == w.tag:
                    continue
                if all(abs(a - b) <= two_ms for a, b in zip(w.gaps, o.gaps)):
                    w.flagged = True
                    o.flagged = True

    n_flagged_all30 = sum(1 for r in all_rows if r.flagged)
    n_flagged_27 = sum(
        1 for st, info in sheets.items()
        if not info["screen_only"]
        for r in info["rows"]
        if r.flagged
    )

    excl = Counter()
    intervals = []
    n_flag_censored = 0
    scored_by_stem = {}
    thirty_s = Fraction(30, 1)
    sixty_s = Fraction(60, 1)
    seven_s = Fraction(7, 1)

    for stem in sorted(sheets):
        info = sheets[stem]
        if info["screen_only"]:
            continue
        rows = info["rows"]
        if not info["has_roles"]:
            excl["focal unknown"] += len(rows)
            continue

        srows = sorted(
            [r for r in rows if r.clicks],
            key=lambda r: (r.start, r.line),
        )
        scored_by_stem[stem] = srows
        cid = -1
        max_last = None
        c_end = {}
        for r in srows:
            if cid == -1 or r.start > max_last + thirty_s:
                cid += 1
                max_last = r.last
            else:
                if r.last > max_last:
                    max_last = r.last
            r.cluster_id = cid
            c_end[cid] = max_last
        for r in srows:
            r.cluster_end = c_end[r.cluster_id]

        w_rows = [r for r in srows if r.focal == 1]
        blocked = [
            (r.start, r.last + seven_s)
            for r in srows
            if not r.complete and r.clicks
        ]
        flagged_rows = [r for r in srows if r.flagged]

        for idx, w in enumerate(w_rows):
            w_next = w_rows[idx + 1] if idx + 1 < len(w_rows) else None
            if not w.complete:
                excl["unknown end"] += 1
                continue
            if w.g1 is None:
                excl["no opening gap"] += 1
                continue
            E = w.end
            if w.flagged or any(
                fr.start <= E and fr.last >= E - sixty_s
                for fr in flagged_rows
            ):
                excl["duplicate flag"] += 1
                continue
            if w_next is not None and w_next.start <= E:
                excl["own overlap"] += 1
                continue
            if any(a <= E <= b for a, b in blocked):
                excl["origin blocked"] += 1
                continue

            first_c = min(E + sixty_s, w.cluster_end)
            flag_hit_min = None
            for a, _b in blocked:
                if a > E and a < first_c:
                    first_c = a
            for fr in flagged_rows:
                if fr.start > E and fr.start < first_c:
                    first_c = fr.start
                    flag_hit_min = fr.start

            if (
                w_next is not None
                and w_next.start > E
                and w_next.cluster_id == w.cluster_id
                and w_next.start < first_c
            ):
                stop = w_next.start
                event = True
            else:
                stop = first_c
                event = False
                if flag_hit_min is not None and stop == flag_hit_min:
                    n_flag_censored += 1
                elif (
                    w_next is not None
                    and w_next.start == stop
                    and w_next.flagged
                ):
                    n_flag_censored += 1

            if stop <= E:
                excl["no follow-up"] += 1
                continue

            excl["retained"] += 1
            intervals.append(Interval(
                idx=len(intervals),
                stem=stem,
                tag=info["tag"],
                date=info["date"],
                idn=info["tag"],
                cluster_id=w.cluster_id,
                w=w,
                w_next=w_next,
                E=E,
                stop=stop,
                elapsed=stop - E,
                event=event,
                g1_W=w.g1,
                g1_W_sec=w.g1_sec,
                log_g1_W=w.log_g1_c,
            ))

    for i, iv in enumerate(intervals):
        iv.idx = i

    meta = {
        "n_sheets_total": len(sheets),
        "n_screen_only": sum(1 for v in sheets.values() if v["screen_only"]),
        "n_unlabelled": sum(1 for v in sheets.values() if not v["screen_only"] and not v["has_roles"]),
        "n_scored_role_sheets": len(scored_by_stem),
        "n_flagged_all30": n_flagged_all30,
        "n_flagged_27": n_flagged_27,
        "n_flag_censored": n_flag_censored,
        "excl": excl,
        "by_stem": scored_by_stem,
    }
    return all_rows, intervals, meta


# ---------------------------------------------------------------------------
# Eligibility screens for sensitivities
# ---------------------------------------------------------------------------

def build_eligible_other_map(by_stem, cohort, screen="none"):
    one_ms = (U // 1000) if cohort == "S19A" else Fraction(1, 1000)
    two_ms = (2 * U // 1000) if cohort == "S19A" else Fraction(2, 1000)
    one_s = U if cohort == "S19A" else Fraction(1, 1)

    # Precompute tag-level wearer median IPI (complete, unflagged Focal=1 rows)
    tag_wearer_ipis = defaultdict(list)
    for stem, rows in by_stem.items():
        for r in rows:
            if r.focal == 1 and r.complete and not r.flagged and r.ipi is not None:
                tag_wearer_ipis[r.tag].append(r.ipi)
    tag_med_ipi = {t: median(vs) for t, vs in tag_wearer_ipis.items() if vs}

    eligible = {}
    dropped = 0
    total_other = 0
    for stem, rows in by_stem.items():
        w_rows = [r for r in rows if r.focal == 1]
        w_clicks = [c for r in w_rows for c in r.clicks]
        o_rows = [r for r in rows if r.focal == 0]
        total_other += len(o_rows)
        kept = []
        for r in o_rows:
            ok = True
            if screen == "shared_click":
                if any(abs(c - wc) <= one_ms for c in r.clicks for wc in w_clicks):
                    ok = False
                if ok and cohort == "S04":
                    # Echo screen on S04
                    for wr in w_rows:
                        if (
                            len(r.clicks) == len(wr.clicks)
                            and all(abs(a - b) <= two_ms for a, b in zip(r.gaps, wr.gaps))
                            and 0 <= (r.start - wr.start) <= one_s
                        ):
                            ok = False
                            break
            elif screen == "ipi_far":
                ref = tag_med_ipi.get(r.tag)
                if r.ipi is None or ref is None or abs(r.ipi - ref) <= Fraction(1, 10):
                    ok = False
            elif screen == "none":
                pass
            else:
                raise ValueError(f"Unknown screen: {screen}")
            if ok:
                kept.append(r)
            else:
                dropped += 1
        eligible[stem] = kept
    return eligible, total_other, dropped, tag_med_ipi


# ---------------------------------------------------------------------------
# Precomputed risk-set entries (independent exact bisect implementation)
# ---------------------------------------------------------------------------

def _make_stem_index(by_stem, eligible_other_by_stem, base_other_by_stem=None):
    idx_map = {}
    for stem, rows in by_stem.items():
        others = sorted(eligible_other_by_stem.get(stem, []), key=lambda r: (r.start, r.line))
        o_starts = [r.start for r in others]
        base_others = (
            others if base_other_by_stem is None
            else sorted(base_other_by_stem.get(stem, []), key=lambda r: (r.start, r.line))
        )
        b_starts = o_starts if base_other_by_stem is None else [r.start for r in base_others]
        o_ends = sorted(r.end for r in base_others if r.complete and r.end is not None)
        w_ends = sorted(
            r.end for r in rows
            if r.focal == 1 and r.complete and not r.flagged and r.end is not None
        )
        idx_map[stem] = (others, o_starts, b_starts, o_ends, w_ends)
    return idx_map


def _eval_point_raw(t, stem_index, one_s, two_s, sixty_s, q_25, q_55, cue_mode="latest_onset"):
    """Evaluate all non-g1_W features at absolute time t.
    Returns: (mode, on_bin, g1_A, log_g1_A, z_end, a, b, w)
      mode = 0: no onset
      mode = 1: has_c2 == 1
      mode = 2: pre_c2 == 1
      mode = 3: onset with g1_A is None
    """
    others, o_starts, b_starts, o_ends, w_ends = stem_index
    hi_on = bisect_right(o_starts, t)
    lo_on = bisect_right(o_starts, t - one_s)
    hi_b = bisect_right(b_starts, t - one_s)
    lo_b = bisect_right(b_starts, t - sixty_s)
    n_on_hist = hi_b - lo_b
    b = math.log(1.0 + n_on_hist)

    hi_end = bisect_right(o_ends, t)
    lo_end2 = bisect_right(o_ends, t - two_s)
    lo_end60 = bisect_right(o_ends, t - sixty_s)
    z_end = 1.0 if hi_end > lo_end2 else 0.0
    a = math.log(1.0 + (lo_end2 - lo_end60))

    hi_w = bisect_right(w_ends, t)
    lo_w = bisect_right(w_ends, t - sixty_s)
    w = math.log(1.0 + (hi_w - lo_w))

    if hi_on == lo_on:
        return (0, -1, None, 0.0, z_end, a, b, w)

    if cue_mode == "latest_onset":
        ca = others[hi_on - 1]
    elif cue_mode == "latest_c2_arrived":
        # Pick latest row in (t - 1, t] whose click 2 arrived by t;
        # if none has click 2 arrived, fall back to latest onset for on_0/1/2.
        ca = None
        for k in range(hi_on - 1, lo_on - 1, -1):
            cand = others[k]
            if cand.g1 is not None and cand.c2 <= t:
                ca = cand
                break
        if ca is None:
            ca = others[hi_on - 1]
    elif cue_mode == "latest_c2_arrived_keep_on":
        # Variant check: keep on_0/1/2 from latest onset, pick latest c2<=t for c2 cue
        ca_latest = others[hi_on - 1]
        tau = t - ca_latest.start
        on_bin = 0 if tau < q_25 else (1 if tau < q_55 else 2)
        ca_c2 = None
        for k in range(hi_on - 1, lo_on - 1, -1):
            cand = others[k]
            if cand.g1 is not None and cand.c2 <= t:
                ca_c2 = cand
                break
        if ca_c2 is not None:
            return (1, on_bin, ca_c2.g1, ca_c2.log_g1_c, z_end, a, b, w)
        if ca_latest.g1 is not None:
            return (2, on_bin, ca_latest.g1, ca_latest.log_g1_c, z_end, a, b, w)
        return (3, on_bin, None, 0.0, z_end, a, b, w)
    else:
        raise ValueError(f"Unknown cue_mode: {cue_mode}")

    tau = t - ca.start
    if tau < q_25:
        on_bin = 0
    elif tau < q_55:
        on_bin = 1
    else:
        on_bin = 2

    if ca.g1 is None:
        return (3, on_bin, None, 0.0, z_end, a, b, w)
    if ca.c2 <= t:
        return (1, on_bin, ca.g1, ca.log_g1_c, z_end, a, b, w)
    return (2, on_bin, ca.g1, ca.log_g1_c, z_end, a, b, w)


def build_raw_risk_sets(
    intervals,
    by_stem,
    eligible_other_by_stem,
    cohort,
    stratum_fn=None,
    cue_mode="latest_onset",
    base_other_by_stem=None,
):
    """Build raw risk sets with fixed (non-g1_W) fields precomputed per (event, member).
    Each risk set is (event_iv, [(member_iv_pos, mode, on_bin, g1_A, log_g1_A, z_end, a, b, w), ...]).
    The event itself is at entry index `ev_pos` (stored as tuple `(event_iv, ev_pos, entries)`).
    """
    if stratum_fn is None:
        stratum_fn = lambda iv: iv.tag

    if cohort == "S19A":
        one_s = U
        two_s = 2 * U
        sixty_s = 60 * U
        q_25 = U // 4
        q_55 = 55 * U // 100
    else:
        one_s = Fraction(1, 1)
        two_s = Fraction(2, 1)
        sixty_s = Fraction(60, 1)
        q_25 = Fraction(1, 4)
        q_55 = Fraction(11, 20)

    stem_indices = _make_stem_index(by_stem, eligible_other_by_stem, base_other_by_stem)

    # Map interval id -> position in `intervals`
    pos_of = {id(iv): pos for pos, iv in enumerate(intervals)}

    by_stratum = defaultdict(list)
    for iv in intervals:
        by_stratum[stratum_fn(iv)].append(iv)

    risk_sets = []
    for st in sorted(by_stratum):
        s_ivs = by_stratum[st]
        for ev in s_ivs:
            if not ev.event:
                continue
            e = ev.elapsed
            entries = []
            ev_entry_idx = -1
            for mem in s_ivs:
                if mem.elapsed >= e:
                    if mem is ev:
                        ev_entry_idx = len(entries)
                    t_j = mem.E + e
                    raw = _eval_point_raw(
                        t_j, stem_indices[mem.stem],
                        one_s, two_s, sixty_s, q_25, q_55, cue_mode=cue_mode
                    )
                    entries.append((pos_of[id(mem)],) + raw)
            assert ev_entry_idx >= 0
            risk_sets.append((ev, ev_entry_idx, entries))
    return risk_sets


def materialize_dense_row(
    entry, g1_w, log_g1_w, model="full", match_mode="binary", ratio=(5, 4)
):
    """Build exact dense covariate vector for verification & scoring."""
    _pos, mode, on_bin, g1_A, log_g1_A, z_end, a, b, w = entry
    on_0 = 1.0 if on_bin == 0 else 0.0
    on_1 = 1.0 if on_bin == 1 else 0.0
    on_2 = 1.0 if on_bin == 2 else 0.0
    has_c2 = 1.0 if mode == 1 else 0.0
    pre_c2 = 1.0 if mode == 2 else 0.0
    c2_log_A = log_g1_A if mode == 1 else 0.0
    c2_log_W = log_g1_w if mode == 1 else 0.0
    pre_log_A = log_g1_A if mode == 2 else 0.0
    pre_log_W = log_g1_w if mode == 2 else 0.0

    if match_mode == "binary":
        num, den = ratio
        z_post = 1.0 if (mode == 1 and opening_match(g1_A, g1_w, num, den)) else 0.0
        z_pre = 1.0 if (mode == 2 and opening_match(g1_A, g1_w, num, den)) else 0.0
    elif match_mode == "continuous":
        z_post = -abs(log_g1_A - log_g1_w) if mode == 1 else 0.0
        z_pre = -abs(log_g1_A - log_g1_w) if mode == 2 else 0.0
    else:
        raise ValueError(f"Unknown match_mode: {match_mode}")

    base = (on_0, on_1, on_2, has_c2, c2_log_A, c2_log_W, log_g1_w, z_end, a, b, w)
    if model == "base":
        return base
    if model == "full":
        return (z_post,) + base
    if model == "oracle":
        return (z_post,) + base + (z_pre, pre_log_A, pre_log_W)
    raise ValueError(f"Unknown model: {model}")


# ---------------------------------------------------------------------------
# Cox partial likelihood solver (independent dense Cholesky + exact sparse fast)
# ---------------------------------------------------------------------------

def cholesky_solve(H, g):
    """Solve SPD system H x = g via Cholesky L L^T = H."""
    p = len(g)
    L = [[0.0] * p for _ in range(p)]
    for i in range(p):
        Li = L[i]
        Hi = H[i]
        for j in range(i):
            Lj = L[j]
            s = Hi[j]
            for k in range(j):
                s -= Li[k] * Lj[k]
            Li[j] = s / Lj[j]
        s = Hi[i]
        for k in range(i):
            s -= Li[k] * Li[k]
        if s <= 0.0:
            raise ValueError(f"Matrix not positive definite at pivot {i}: {s}")
        Li[i] = math.sqrt(s)

    y = [0.0] * p
    for i in range(p):
        Li = L[i]
        s = g[i]
        for k in range(i):
            s -= Li[k] * y[k]
        y[i] = s / Li[i]

    x = [0.0] * p
    for i in range(p - 1, -1, -1):
        s = y[i]
        for k in range(i + 1, p):
            s -= L[k][i] * x[k]
        x[i] = s / L[i][i]
    return x


def eval_dense_cox_obj(dense_sets, beta, lam=LAM):
    """Evaluate penalized Cox partial log-likelihood, gradient, and negative Hessian."""
    p = len(beta)
    ll = 0.0
    grad = [0.0] * p
    H = [[0.0] * p for _ in range(p)]

    for ev_pos, X in dense_sets:
        if len(X) <= 1:
            continue
        etas = []
        m = -math.inf
        for row in X:
            eta = 0.0
            for k in range(p):
                eta += row[k] * beta[k]
            etas.append(eta)
            if eta > m:
                m = eta
        ws = [math.exp(eta - m) for eta in etas]
        Z = sum(ws)
        invZ = 1.0 / Z
        ll += etas[ev_pos] - (m + math.log(Z))

        mean_x = [0.0] * p
        for row, w in zip(X, ws):
            pr = w * invZ
            for k in range(p):
                mean_x[k] += pr * row[k]

        ev_x = X[ev_pos]
        for k in range(p):
            grad[k] += ev_x[k] - mean_x[k]

        for row, w in zip(X, ws):
            pr = w * invZ
            for i in range(p):
                di = row[i] - mean_x[i]
                pdi = pr * di
                Hi = H[i]
                for j in range(i, p):
                    Hi[j] += pdi * (row[j] - mean_x[j])

    for i in range(p):
        ll -= 0.5 * lam * beta[i] * beta[i]
        grad[i] -= lam * beta[i]
        H[i][i] += lam
        for j in range(i + 1, p):
            H[j][i] = H[i][j]
    return ll, grad, H


def fit_cox_dense(dense_sets, p, lam=LAM):
    beta = [0.0] * p
    for it in range(MAX_NR_ITER):
        ll, grad, H = eval_dense_cox_obj(dense_sets, beta, lam)
        step = cholesky_solve(H, grad)
        max_step = max(abs(s) for s in step)
        if max_step < NR_TOL:
            beta = [beta[k] + step[k] for k in range(p)]
            return beta, it + 1, score_dense_ll(dense_sets, beta, lam)
        # Backtracking line search safeguard only on genuine objective drop
        scale = 1.0
        while True:
            cand = [beta[k] + scale * step[k] for k in range(p)]
            cand_ll = score_dense_ll(dense_sets, cand, lam)
            if cand_ll >= ll - 1e-9 or scale < 1e-12:
                beta = cand
                break
            scale *= 0.5
    raise RuntimeError(f"Dense Cox NR did not converge in {MAX_NR_ITER} iterations")


def score_dense_ll(dense_sets, beta, lam=0.0):
    p = len(beta)
    ll = 0.0
    for ev_pos, X in dense_sets:
        if len(X) <= 1:
            continue
        etas = []
        m = -math.inf
        for row in X:
            eta = 0.0
            for k in range(p):
                eta += row[k] * beta[k]
            etas.append(eta)
            if eta > m:
                m = eta
        Z = sum(math.exp(eta - m) for eta in etas)
        ll += etas[ev_pos] - (m + math.log(Z))
    if lam != 0.0:
        ll -= 0.5 * lam * sum(b * b for b in beta)
    return ll


def build_dense_sets(raw_risk_sets, g1_list, log_g1_list, model="full",
                     match_mode="binary", ratio=(5, 4)):
    dense = []
    for _ev, ev_pos, entries in raw_risk_sets:
        X = [
            materialize_dense_row(
                ent, g1_list[ent[0]], log_g1_list[ent[0]],
                model=model, match_mode=match_mode, ratio=ratio
            )
            for ent in entries
        ]
        dense.append((ev_pos, X))
    return dense


def build_fast_sets(raw_risk_sets, g1_list, log_g1_list, model="full",
                    match_mode="binary", ratio=(5, 4)):
    """Split each risk set into:
      - m0: tuples (lw, ze, a, b, w) where mode == 0 (all onset/c2/pre covs are 0)
      - m_act: tuples of (idx, val) pairs for mode != 0 (sparse active rows)
      - ev_pairs: tuple of (idx, val) pairs for the event row
    Mathematically identical to build_dense_sets, verified to < 1e-11.
    Column offsets:
      base (11):   off=0 -> lw=6, ze=7, a=8, b=9, w=10
      full (12):   off=1 -> lw=7, ze=8, a=9, b=10, w=11
      oracle (15): off=1 -> lw=7, ze=8, a=9, b=10, w=11; 12=z_pre, 13=pre_A, 14=pre_W
    """
    num, den = ratio
    is_base = (model == "base")
    is_oracle = (model == "oracle")
    is_bin = (match_mode == "binary")
    off = 0 if is_base else 1
    out = []
    for _ev, ev_pos, entries in raw_risk_sets:
        if len(entries) <= 1:
            continue
        m0 = []
        m_act = []
        ev_pairs = None
        for r_idx, ent in enumerate(entries):
            pos, mode, on_bin, g1_A, log_g1_A, ze, a, b, w = ent
            lg_w = log_g1_list[pos]
            if mode == 0:
                m0.append((lg_w, ze, a, b, w))
                if r_idx == ev_pos:
                    pairs = []
                    if lg_w != 0.0:
                        pairs.append((off + 6, lg_w))
                    if ze != 0.0:
                        pairs.append((off + 7, ze))
                    if a != 0.0:
                        pairs.append((off + 8, a))
                    if b != 0.0:
                        pairs.append((off + 9, b))
                    if w != 0.0:
                        pairs.append((off + 10, w))
                    ev_pairs = tuple(pairs)
            else:
                g1_w = g1_list[pos]
                pairs = []
                if mode == 1:
                    if not is_base:
                        zp = (
                            1.0 if opening_match(g1_A, g1_w, num, den) else 0.0
                        ) if is_bin else -abs(log_g1_A - lg_w)
                        if zp != 0.0:
                            pairs.append((0, zp))
                    pairs.append((off + on_bin, 1.0))
                    pairs.append((off + 3, 1.0))
                    if log_g1_A != 0.0:
                        pairs.append((off + 4, log_g1_A))
                    if lg_w != 0.0:
                        pairs.append((off + 5, lg_w))
                else:
                    pairs.append((off + on_bin, 1.0))
                if lg_w != 0.0:
                    pairs.append((off + 6, lg_w))
                if ze != 0.0:
                    pairs.append((off + 7, ze))
                if a != 0.0:
                    pairs.append((off + 8, a))
                if b != 0.0:
                    pairs.append((off + 9, b))
                if w != 0.0:
                    pairs.append((off + 10, w))
                if is_oracle and mode == 2:
                    zpr = (
                        1.0 if opening_match(g1_A, g1_w, num, den) else 0.0
                    ) if is_bin else -abs(log_g1_A - lg_w)
                    if zpr != 0.0:
                        pairs.append((12, zpr))
                    if log_g1_A != 0.0:
                        pairs.append((13, log_g1_A))
                    if lg_w != 0.0:
                        pairs.append((14, lg_w))
                tp = tuple(pairs)
                m_act.append(tp)
                if r_idx == ev_pos:
                    ev_pairs = tp
        out.append((ev_pairs, m0, m_act))
    return out


def score_fast_ll(fast_sets, beta, off, lam=0.0):
    ll = 0.0
    exp = math.exp
    log = math.log
    b6 = beta[off + 6]
    b7 = beta[off + 7]
    b8 = beta[off + 8]
    b9 = beta[off + 9]
    b10 = beta[off + 10]
    for ev_pairs, m0, m_act in fast_sets:
        ev_eta = 0.0
        for idx, val in ev_pairs:
            ev_eta += val * beta[idx]
        m = -math.inf
        etas0 = []
        for lw, ze, a, b, w in m0:
            eta = b6 * lw + b7 * ze + b8 * a + b9 * b + b10 * w
            etas0.append(eta)
            if eta > m:
                m = eta
        etas1 = []
        for pairs in m_act:
            eta = 0.0
            for idx, val in pairs:
                eta += val * beta[idx]
            etas1.append(eta)
            if eta > m:
                m = eta
        Z = 0.0
        for eta in etas0:
            Z += exp(eta - m)
        for eta in etas1:
            Z += exp(eta - m)
        ll += ev_eta - (m + log(Z))
    if lam != 0.0:
        ll -= 0.5 * lam * sum(b * b for b in beta)
    return ll


def fit_cox_fast(fast_sets, p, off, lam=LAM):
    beta = [0.0] * p
    exp = math.exp
    log = math.log
    prev_ll = -math.inf
    prev_beta = None
    prev_step = None
    i6 = off + 6
    i7 = off + 7
    i8 = off + 8
    i9 = off + 9
    i10 = off + 10

    for it in range(MAX_NR_ITER):
        ll = 0.0
        grad = [0.0] * p
        H = [[0.0] * p for _ in range(p)]

        b6 = beta[i6]
        b7 = beta[i7]
        b8 = beta[i8]
        b9 = beta[i9]
        b10 = beta[i10]

        for ev_pairs, m0, m_act in fast_sets:
            ev_eta = 0.0
            for idx, val in ev_pairs:
                ev_eta += val * beta[idx]

            m = -math.inf
            etas0 = []
            for lw, ze, a, b, w in m0:
                eta = b6 * lw + b7 * ze + b8 * a + b9 * b + b10 * w
                etas0.append(eta)
                if eta > m:
                    m = eta
            etas1 = []
            for pairs in m_act:
                eta = 0.0
                for idx, val in pairs:
                    eta += val * beta[idx]
                etas1.append(eta)
                if eta > m:
                    m = eta

            Z = 0.0
            ws0 = []
            for eta in etas0:
                ew = exp(eta - m)
                ws0.append(ew)
                Z += ew
            ws1 = []
            for eta in etas1:
                ew = exp(eta - m)
                ws1.append(ew)
                Z += ew
            invZ = 1.0 / Z
            ll += ev_eta - (m + log(Z))

            # Unrolled scalar accumulation for mode == 0 block (5 base covariates)
            s6 = s7 = s8 = s9 = s10 = 0.0
            h66 = h67 = h68 = h69 = h60 = 0.0
            h77 = h78 = h79 = h70 = 0.0
            h88 = h89 = h80 = 0.0
            h99 = h90 = 0.0
            h00 = 0.0
            for (lw, ze, a, b, w), ew in zip(m0, ws0):
                pr = ew * invZ
                p6 = pr * lw
                s6 += p6
                h66 += p6 * lw
                if ze != 0.0:
                    p7 = pr * ze
                    s7 += p7
                    h67 += p6 * ze
                    h77 += p7 * ze
                    h78 += p7 * a
                    h79 += p7 * b
                    h70 += p7 * w
                p8 = pr * a
                p9 = pr * b
                p0 = pr * w
                s8 += p8
                s9 += p9
                s10 += p0
                h68 += p6 * a
                h69 += p6 * b
                h60 += p6 * w
                h88 += p8 * a
                h89 += p8 * b
                h80 += p8 * w
                h99 += p9 * b
                h90 += p9 * w
                h00 += p0 * w

            mean_x = [0.0] * p
            mean_x[i6] = s6
            mean_x[i7] = s7
            mean_x[i8] = s8
            mean_x[i9] = s9
            mean_x[i10] = s10

            H6 = H[i6]; H7 = H[i7]; H8 = H[i8]; H9 = H[i9]; H0 = H[i10]
            H6[i6] += h66; H6[i7] += h67; H6[i8] += h68; H6[i9] += h69; H6[i10] += h60
            H7[i7] += h77; H7[i8] += h78; H7[i9] += h79; H7[i10] += h70
            H8[i8] += h88; H8[i9] += h89; H8[i10] += h80
            H9[i9] += h99; H9[i10] += h90
            H0[i10] += h00

            # Sparse active rows (mode != 0)
            for pairs, ew in zip(m_act, ws1):
                pr = ew * invZ
                n_p = len(pairs)
                for a_i in range(n_p):
                    ia, va = pairs[a_i]
                    pva = pr * va
                    mean_x[ia] += pva
                    Ha = H[ia]
                    for b_i in range(a_i, n_p):
                        ib, vb = pairs[b_i]
                        Ha[ib] += pva * vb

            for idx, val in ev_pairs:
                grad[idx] += val
            for i in range(p):
                mi = mean_x[i]
                if mi != 0.0:
                    grad[i] -= mi
                    Hi = H[i]
                    for j in range(i, p):
                        mj = mean_x[j]
                        if mj != 0.0:
                            Hi[j] -= mi * mj

        for i in range(p):
            bi = beta[i]
            ll -= 0.5 * lam * bi * bi
            grad[i] -= lam * bi
            H[i][i] += lam
            for j in range(i + 1, p):
                H[j][i] = H[i][j]

        if prev_beta is not None and ll < prev_ll - 1e-9:
            # Rare overshoot: backtrack via cheap objective-only evaluation
            scale = 0.5
            while scale >= 1e-12:
                cand = [prev_beta[k] + scale * prev_step[k] for k in range(p)]
                cand_ll = score_fast_ll(fast_sets, cand, off, lam=lam)
                if cand_ll >= prev_ll - 1e-11:
                    beta = cand
                    break
                scale *= 0.5
            else:
                beta = prev_beta
                return beta, it + 1, prev_ll
            prev_step = [scale * s for s in prev_step]
            continue

        step = cholesky_solve(H, grad)
        max_step = max(abs(s) for s in step)
        prev_ll = ll
        prev_beta = beta
        prev_step = step
        beta = [beta[k] + step[k] for k in range(p)]
        if max_step < NR_TOL:
            final_ll = score_fast_ll(fast_sets, beta, off, lam=lam)
            return beta, it + 1, final_ll
    raise RuntimeError(f"Fast Cox NR did not converge in {MAX_NR_ITER} iterations")


def fit_model(raw_risk_sets, g1_list, log_g1_list, model="full",
              match_mode="binary", ratio=(5, 4), verify_dense=False):
    p = {"base": 11, "full": 12, "oracle": 15}[model]
    off = 0 if model == "base" else 1
    fs = build_fast_sets(
        raw_risk_sets, g1_list, log_g1_list,
        model=model, match_mode=match_mode, ratio=ratio
    )
    beta, iters, ll = fit_cox_fast(fs, p, off, lam=LAM)
    if verify_dense:
        ds = build_dense_sets(
            raw_risk_sets, g1_list, log_g1_list,
            model=model, match_mode=match_mode, ratio=ratio
        )
        beta_d, _it_d, ll_d = fit_cox_dense(ds, p, lam=LAM)
        max_diff = max(abs(a - b) for a, b in zip(beta, beta_d))
        if max_diff > 1e-11 or abs(ll - ll_d) > 1e-10:
            raise AssertionError(
                f"Fast vs dense mismatch on {model}: max_diff={max_diff}, ll_diff={abs(ll - ll_d)}"
            )
    return beta, iters, ll


# ---------------------------------------------------------------------------
# Descriptive O and E_own counts
# ---------------------------------------------------------------------------

def descriptive_counts(raw_risk_sets, g1_list, ratio=(5, 4)):
    num, den = ratio
    keys = ("on_any", "post_match", "post_mis", "pre_match", "pre_mis", "on_no_g1")
    O = {k: 0 for k in keys}
    E = {k: 0.0 for k in keys}

    for _ev, ev_pos, entries in raw_risk_sets:
        n_r = len(entries)
        inv_n = 1.0 / n_r
        for idx, ent in enumerate(entries):
            pos, mode, _on_bin, g1_A, *_rest = ent
            g1_w = g1_list[pos]
            if mode == 0:
                continue
            E["on_any"] += inv_n
            if idx == ev_pos:
                O["on_any"] += 1
            if mode == 1:
                k = "post_match" if opening_match(g1_A, g1_w, num, den) else "post_mis"
            elif mode == 2:
                k = "pre_match" if opening_match(g1_A, g1_w, num, den) else "pre_mis"
            else:
                k = "on_no_g1"
            E[k] += inv_n
            if idx == ev_pos:
                O[k] += 1
    return O, E


# ---------------------------------------------------------------------------
# Leave-one-group-out jackknife and held-out gain
# ---------------------------------------------------------------------------

def leave_one_group_out(
    intervals, by_stem, eligible_other_by_stem, cohort, group_fn,
    compute_gain=True, scored_min_events=10,
):
    groups = sorted(set(group_fn(iv) for iv in intervals))
    jk_betas = {}
    jk_oracle_deltas = {}
    per_group_gain = {}
    per_group_events = {}
    total_gain_sum = 0.0
    total_events = 0

    for g in groups:
        train_ivs = [iv for iv in intervals if group_fn(iv) != g]
        test_ivs = [iv for iv in intervals if group_fn(iv) == g]

        tr_raw = build_raw_risk_sets(train_ivs, by_stem, eligible_other_by_stem, cohort)
        tr_g1 = [iv.g1_W for iv in train_ivs]
        tr_lg = [iv.log_g1_W for iv in train_ivs]

        b_full, _, _ = fit_model(tr_raw, tr_g1, tr_lg, model="full")
        jk_betas[g] = b_full[0]

        b_ora, _, _ = fit_model(tr_raw, tr_g1, tr_lg, model="oracle")
        jk_oracle_deltas[g] = b_ora[0] - b_ora[12]

        if compute_gain:
            b_base, _, _ = fit_model(tr_raw, tr_g1, tr_lg, model="base")
            te_raw = build_raw_risk_sets(test_ivs, by_stem, eligible_other_by_stem, cohort)
            te_g1 = [iv.g1_W for iv in test_ivs]
            te_lg = [iv.log_g1_W for iv in test_ivs]
            n_ev = len(te_raw)
            per_group_events[g] = n_ev
            if n_ev > 0:
                fs_full = build_fast_sets(te_raw, te_g1, te_lg, model="full")
                fs_base = build_fast_sets(te_raw, te_g1, te_lg, model="base")
                ll_full = score_fast_ll(fs_full, b_full, off=1, lam=0.0)
                ll_base = score_fast_ll(fs_base, b_base, off=0, lam=0.0)
                diff = ll_full - ll_base
                per_group_gain[g] = diff / n_ev
                total_gain_sum += diff
                total_events += n_ev
            else:
                per_group_gain[g] = 0.0

    G = len(groups)
    vals = [jk_betas[g] for g in groups]
    mean_b = sum(vals) / G
    se = math.sqrt(((G - 1) / G) * sum((v - mean_b) ** 2 for v in vals)) if G > 1 else 0.0

    dvals = [jk_oracle_deltas[g] for g in groups]
    mean_d = sum(dvals) / G
    se_d = math.sqrt(((G - 1) / G) * sum((v - mean_d) ** 2 for v in dvals)) if G > 1 else 0.0

    overall_gain = (total_gain_sum / total_events) if (compute_gain and total_events > 0) else 0.0
    scored_groups = [g for g in groups if per_group_events.get(g, 0) >= scored_min_events]
    n_pos_scored = sum(1 for g in scored_groups if per_group_gain[g] > 0.0)

    return {
        "groups": groups,
        "G": G,
        "jk_betas": jk_betas,
        "se": se,
        "se_delta": se_d,
        "overall_gain": overall_gain,
        "total_events": total_events,
        "per_group_gain": per_group_gain,
        "per_group_events": per_group_events,
        "scored_groups": scored_groups,
        "n_pos_scored": n_pos_scored,
    }


def score_zeroshot(beta_full, beta_base, s04_intervals, s04_by_stem, s04_elig):
    raw = build_raw_risk_sets(s04_intervals, s04_by_stem, s04_elig, "S04")
    g1_list = [iv.g1_W for iv in s04_intervals]
    lg_list = [iv.log_g1_W for iv in s04_intervals]

    # Per-event contributions grouped by date
    by_date_diff = defaultdict(float)
    by_date_n = defaultdict(int)
    total_diff = 0.0
    total_n = 0

    for ev, ev_pos, entries in raw:
        sub = [(ev, ev_pos, entries)]
        fs_f = build_fast_sets(sub, g1_list, lg_list, model="full")
        fs_b = build_fast_sets(sub, g1_list, lg_list, model="base")
        df = score_fast_ll(fs_f, beta_full, off=1, lam=0.0) - score_fast_ll(fs_b, beta_base, off=0, lam=0.0)
        by_date_diff[ev.date] += df
        by_date_n[ev.date] += 1
        total_diff += df
        total_n += 1

    per_date = {d: (by_date_diff[d] / by_date_n[d], by_date_n[d]) for d in sorted(by_date_n)}
    return total_diff / total_n, total_n, per_date


# ---------------------------------------------------------------------------
# Older-wearer-coda placebo (W_old >= 60 s earlier, shared subset)
# ---------------------------------------------------------------------------

def run_w_old_placebo(intervals, by_stem, eligible_other_by_stem, cohort):
    sixty_s = (60 * U) if cohort == "S19A" else Fraction(60, 1)

    # Pre-collect complete, unflagged Focal=1 rows with valid g1 per stem
    w_pool = {}
    for stem, rows in by_stem.items():
        cand = [
            r for r in rows
            if r.focal == 1 and r.complete and not r.flagged and r.g1 is not None
        ]
        cand.sort(key=lambda r: (r.end, r.start, r.line))
        w_pool[stem] = (cand, [r.end for r in cand])

    shared_ivs = []
    old_g1 = []
    old_lg = []
    for iv in intervals:
        cand, ends = w_pool[iv.stem]
        pos = bisect_right(ends, iv.E - sixty_s)
        if pos > 0:
            w_old = cand[pos - 1]
            shared_ivs.append(iv)
            old_g1.append(w_old.g1)
            old_lg.append(w_old.log_g1_c)

    raw_sh = build_raw_risk_sets(shared_ivs, by_stem, eligible_other_by_stem, cohort)
    real_g1 = [iv.g1_W for iv in shared_ivs]
    real_lg = [iv.log_g1_W for iv in shared_ivs]

    b_real_full, _, _ = fit_model(raw_sh, real_g1, real_lg, model="full")
    b_old_full, _, _ = fit_model(raw_sh, old_g1, old_lg, model="full")
    b_real_ora, _, _ = fit_model(raw_sh, real_g1, real_lg, model="oracle")
    b_old_ora, _, _ = fit_model(raw_sh, old_g1, old_lg, model="oracle")
    O_old, E_old = descriptive_counts(raw_sh, old_g1)
    O_real, E_real = descriptive_counts(raw_sh, real_g1)

    return {
        "n_intervals": len(shared_ivs),
        "n_events": sum(1 for iv in shared_ivs if iv.event),
        "beta_real_post": b_real_full[0],
        "beta_old_post": b_old_full[0],
        "beta_real_ora_post": b_real_ora[0],
        "beta_real_ora_pre": b_real_ora[12],
        "beta_old_ora_post": b_old_ora[0],
        "beta_old_ora_pre": b_old_ora[12],
        "O_real": O_real,
        "E_real": E_real,
        "O_old": O_old,
        "E_old": E_old,
    }


# ---------------------------------------------------------------------------
# Within-tag opening permutation null (parallelized across procs, deterministic RNG)
# ---------------------------------------------------------------------------

_WORKER_RAW = None


def _init_perm_worker(raw_risk_sets):
    global _WORKER_RAW
    _WORKER_RAW = raw_risk_sets


def _run_perm_chunk(chunk):
    raw = _WORKER_RAW
    out = []
    for perm_g1, perm_lg in chunk:
        fs_f = build_fast_sets(raw, perm_g1, perm_lg, model="full")
        b_f, _, _ = fit_cox_fast(fs_f, 12, off=1, lam=LAM)
        fs_o = build_fast_sets(raw, perm_g1, perm_lg, model="oracle")
        b_o, _, _ = fit_cox_fast(fs_o, 15, off=1, lam=LAM)
        out.append((b_f[0], b_o[0] - b_o[12], b_o[0], b_o[12]))
    return out


def generate_perm_schedules(intervals, perms, seed=PERM_SEED):
    """Exact permutation draw order from plan & prompt:
    rng = random.Random(20261222)
    For each draw 1..perms:
      iterate tags in sorted order
      within each tag sort intervals by (stem, W_start, W_line)
      call rng.shuffle on that tag's list of g1_W values.
    Returns list of (perm_g1_by_pos, perm_lg_by_pos).
    """
    pos_of = {id(iv): pos for pos, iv in enumerate(intervals)}
    by_tag = defaultdict(list)
    for iv in intervals:
        by_tag[iv.tag].append(iv)

    tag_order = []
    for tag in sorted(by_tag):
        ordered = sorted(by_tag[tag], key=lambda iv: (iv.stem, iv.w.start, iv.w.line))
        positions = [pos_of[id(iv)] for iv in ordered]
        base_g1 = [iv.g1_W for iv in ordered]
        base_lg = [iv.log_g1_W for iv in ordered]
        # Store pair (g1, lg) so shuffle preserves exact mapping without re-logging
        # Wait: rng.shuffle calls the exact same sequence of random swaps regardless of element type!
        tag_order.append((positions, base_g1, base_lg))

    rng = random.Random(seed)
    n = len(intervals)
    schedules = []
    for _ in range(perms):
        perm_g1 = [None] * n
        perm_lg = [0.0] * n
        for positions, base_g1, base_lg in tag_order:
            pairs = list(zip(base_g1, base_lg))
            rng.shuffle(pairs)
            for p_idx, (g1_v, lg_v) in zip(positions, pairs):
                perm_g1[p_idx] = g1_v
                perm_lg[p_idx] = lg_v
        schedules.append((perm_g1, perm_lg))
    return schedules


def run_permutations(intervals, raw_risk_sets, obs_beta_post, obs_delta_causal,
                     perms=499, procs=1, seed=PERM_SEED):
    if perms <= 0:
        return None
    # Strip Interval object from raw_risk_sets for lightweight pickling
    light_raw = [(None, ev_pos, entries) for _ev, ev_pos, entries in raw_risk_sets]
    schedules = generate_perm_schedules(intervals, perms, seed=seed)

    results = []
    if procs <= 1 or perms < 8:
        _init_perm_worker(light_raw)
        results = _run_perm_chunk(schedules)
    else:
        n_chunks = min(procs * 4, perms)
        chunk_size = (perms + n_chunks - 1) // n_chunks
        chunks = [schedules[i:i + chunk_size] for i in range(0, perms, chunk_size)]
        with concurrent.futures.ProcessPoolExecutor(
            max_workers=procs,
            initializer=_init_perm_worker,
            initargs=(light_raw,),
        ) as ex:
            for part in ex.map(_run_perm_chunk, chunks):
                results.extend(part)

    b_posts = [r[0] for r in results]
    deltas = [r[1] for r in results]

    ge_post = sum(1 for v in b_posts if v >= obs_beta_post)
    le_post = sum(1 for v in b_posts if v <= obs_beta_post)
    ge_delta = sum(1 for v in deltas if v >= obs_delta_causal)
    le_delta = sum(1 for v in deltas if v <= obs_delta_causal)

    return {
        "perms": perms,
        "ge_post": ge_post,
        "le_post": le_post,
        "p_upper_post": (1 + ge_post) / (perms + 1),
        "p_lower_post": (1 + le_post) / (perms + 1),
        "mean_post": sum(b_posts) / perms,
        "ge_delta": ge_delta,
        "le_delta": le_delta,
        "p_upper_delta": (1 + ge_delta) / (perms + 1),
        "p_lower_delta": (1 + le_delta) / (perms + 1),
        "mean_delta": sum(deltas) / perms,
    }


# ---------------------------------------------------------------------------
# Secondary diagnostic: Schulz (2008) content matching audit
# ---------------------------------------------------------------------------

def run_schulz_audit(intervals, by_stem, eligible_other_by_stem, cohort):
    one_s = U if cohort == "S19A" else Fraction(1, 1)
    stem_idx = _make_stem_index(by_stem, eligible_other_by_stem)

    n_events_total = 0
    n_incomplete_wnext = 0
    unjoined = []
    joined_no_g1 = 0
    pre_joins = []
    post_joins = []

    for iv in intervals:
        if not iv.event:
            continue
        n_events_total += 1
        wn = iv.w_next
        if wn is None or (not wn.complete) or (wn.g1 is None):
            n_incomplete_wnext += 1
            continue
        S_prime = iv.stop
        others, o_starts, _, _, _ = stem_idx[iv.stem]
        hi = bisect_right(o_starts, S_prime)
        lo = bisect_right(o_starts, S_prime - one_s)
        if hi == lo:
            unjoined.append((iv.w, wn))
            continue
        # Latest eligible other-voice onset with g1 > 0
        ca = None
        for k in range(hi - 1, lo - 1, -1):
            if others[k].g1 is not None:
                ca = others[k]
                break
        if ca is None:
            joined_no_g1 += 1
            continue
        if S_prime < ca.c2:
            pre_joins.append((iv.w, wn, ca))
        else:
            post_joins.append((iv.w, wn, ca))

    def summarize_unjoined(items):
        n = len(items)
        return {
            "n": n,
            "open_w": sum(1 for w, wn in items if opening_match(wn.g1, w.g1)),
            "nclick_w": sum(1 for w, wn in items if wn.n_clicks == w.n_clicks),
            "rhythm_w": sum(1 for w, wn in items if rhythm_match_t131(wn, w)),
        }

    def summarize_joins(items):
        n = len(items)
        comp = [(w, wn, ca) for w, wn, ca in items if ca.complete]
        nc = len(comp)
        # Opening-gap disagreements (CA disagrees with W)
        od_items = [(w, wn, ca) for w, wn, ca in items if not opening_match(ca.g1, w.g1)]
        od = {
            "n": len(od_items),
            "copy_ca": 0,
            "repeat_w": 0,
            "copy_ca_only": 0,
            "repeat_w_only": 0,
            "both": 0,
            "neither": 0,
        }
        for w, wn, ca in od_items:
            m_ca = opening_match(wn.g1, ca.g1)
            m_w = opening_match(wn.g1, w.g1)
            if m_ca:
                od["copy_ca"] += 1
            if m_w:
                od["repeat_w"] += 1
            if m_ca and m_w:
                od["both"] += 1
            elif m_ca:
                od["copy_ca_only"] += 1
            elif m_w:
                od["repeat_w_only"] += 1
            else:
                od["neither"] += 1

        # Full T-131 rhythm disagreements (complete CA disagrees with W)
        rd_items = [(w, wn, ca) for w, wn, ca in comp if not rhythm_match_t131(ca, w)]
        rd = {
            "n": len(rd_items),
            "copy_ca": 0,
            "repeat_w": 0,
            "copy_ca_only": 0,
            "repeat_w_only": 0,
            "both": 0,
            "neither": 0,
        }
        for w, wn, ca in rd_items:
            m_ca = rhythm_match_t131(wn, ca)
            m_w = rhythm_match_t131(wn, w)
            if m_ca:
                rd["copy_ca"] += 1
            if m_w:
                rd["repeat_w"] += 1
            if m_ca and m_w:
                rd["both"] += 1
            elif m_ca:
                rd["copy_ca_only"] += 1
            elif m_w:
                rd["repeat_w_only"] += 1
            else:
                rd["neither"] += 1

        return {
            "n": n,
            "n_complete_ca": nc,
            "open_ca": sum(1 for _w, wn, ca in items if opening_match(wn.g1, ca.g1)),
            "nclick_ca": sum(1 for _w, wn, ca in comp if wn.n_clicks == ca.n_clicks),
            "rhythm_ca": sum(1 for _w, wn, ca in comp if rhythm_match_t131(wn, ca)),
            "open_w": sum(1 for w, wn, _ca in items if opening_match(wn.g1, w.g1)),
            "nclick_w": sum(1 for w, wn, _ca in items if wn.n_clicks == w.n_clicks),
            "rhythm_w": sum(1 for w, wn, _ca in items if rhythm_match_t131(wn, w)),
            "ca_matches_w_open": sum(1 for w, _wn, ca in items if opening_match(ca.g1, w.g1)),
            "ca_matches_w_rhythm": sum(1 for w, _wn, ca in comp if rhythm_match_t131(ca, w)),
            "open_disagree": od,
            "rhythm_disagree": rd,
        }

    pre_sum = summarize_joins(pre_joins)
    post_sum = summarize_joins(post_joins)

    # Fisher exact two-sided p-values: Post vs Pre copying CA
    p_open_copy = fisher_exact_two_sided(
        post_sum["open_disagree"]["copy_ca"],
        post_sum["open_disagree"]["n"] - post_sum["open_disagree"]["copy_ca"],
        pre_sum["open_disagree"]["copy_ca"],
        pre_sum["open_disagree"]["n"] - pre_sum["open_disagree"]["copy_ca"],
    )
    p_open_copy_only = fisher_exact_two_sided(
        post_sum["open_disagree"]["copy_ca_only"],
        post_sum["open_disagree"]["n"] - post_sum["open_disagree"]["copy_ca_only"],
        pre_sum["open_disagree"]["copy_ca_only"],
        pre_sum["open_disagree"]["n"] - pre_sum["open_disagree"]["copy_ca_only"],
    )
    p_rhythm_copy = fisher_exact_two_sided(
        post_sum["rhythm_disagree"]["copy_ca"],
        post_sum["rhythm_disagree"]["n"] - post_sum["rhythm_disagree"]["copy_ca"],
        pre_sum["rhythm_disagree"]["copy_ca"],
        pre_sum["rhythm_disagree"]["n"] - pre_sum["rhythm_disagree"]["copy_ca"],
    )
    p_rhythm_copy_only = fisher_exact_two_sided(
        post_sum["rhythm_disagree"]["copy_ca_only"],
        post_sum["rhythm_disagree"]["n"] - post_sum["rhythm_disagree"]["copy_ca_only"],
        pre_sum["rhythm_disagree"]["copy_ca_only"],
        pre_sum["rhythm_disagree"]["n"] - pre_sum["rhythm_disagree"]["copy_ca_only"],
    )

    return {
        "n_events_total": n_events_total,
        "n_incomplete_wnext": n_incomplete_wnext,
        "n_scored_events": n_events_total - n_incomplete_wnext,
        "joined_no_g1": joined_no_g1,
        "unjoined": summarize_unjoined(unjoined),
        "pre": pre_sum,
        "post": post_sum,
        "p_open_copy": p_open_copy,
        "p_open_copy_only": p_open_copy_only,
        "p_rhythm_copy": p_rhythm_copy,
        "p_rhythm_copy_only": p_rhythm_copy_only,
    }


# ---------------------------------------------------------------------------
# Frozen verdicts (Section 6)
# ---------------------------------------------------------------------------

def s19a_verdict(
    O, beta_post, hr_ci_hi, lodo_res, beta_no_dom,
    delta_causal, placebo_res, perm_res,
):
    o_post = O["post_match"] + O["post_mis"]
    if o_post < 40 or O["post_match"] < 15 or O["post_mis"] < 15:
        return "Evidence gap"

    has_perm = (perm_res is not None)
    p_up = perm_res["p_upper_post"] if has_perm else 1.0
    p_lo = perm_res["p_lower_post"] if has_perm else 1.0
    p_up_d = perm_res["p_upper_delta"] if has_perm else 1.0

    causal_gate = (
        (delta_causal > 0.0)
        and has_perm
        and (p_up_d <= 0.05)
        and (placebo_res["beta_real_post"] > placebo_res["beta_old_post"])
    )
    n_sc = len(lodo_res["scored_groups"])
    half_dates = (2 * lodo_res["n_pos_scored"] >= n_sc) if n_sc > 0 else False

    if (
        beta_post > 0.0
        and has_perm
        and p_up <= 0.05
        and lodo_res["overall_gain"] > 0.0
        and half_dates
        and beta_no_dom > 0.0
        and causal_gate
    ):
        return "Supported (H_gate)"

    if beta_post > 0.0 and has_perm and p_up <= 0.05 and (not causal_gate):
        return "Supported shared-bout pattern (H_shared, fails causal gate)"

    if (beta_post <= 0.0 and hr_ci_hi < 1.50) or (
        beta_post < 0.0 and has_perm and p_lo <= 0.05
    ):
        return "Refuted (H_gate)"

    return "Inconclusive"


def s04_transfer_verdict(O, zeroshot_gain, beta_post, delta_causal, clip_hr_hi):
    o_post = O["post_match"] + O["post_mis"]
    if (
        o_post >= 15
        and O["post_match"] >= 5
        and O["post_mis"] >= 5
        and zeroshot_gain > 0.0
        and beta_post > 0.0
        and delta_causal > 0.0
    ):
        return "transfers"
    if zeroshot_gain <= 0.0 and beta_post <= 0.0 and clip_hr_hi < 1.50:
        return "fails transfer"
    return "inconclusive / underpowered"


# ---------------------------------------------------------------------------
# Printing helpers
# ---------------------------------------------------------------------------

def fmt_rate(num, den):
    if den == 0:
        return f"{num}/{den} (n/a)"
    return f"{num}/{den} ({100.0 * num / den:.2f}%)"


def print_schulz(label, res):
    print(f"\n--- Secondary Schulz (2008) Content-Matching Audit ({label}) ---")
    print(
        f"Retained events: {res['n_events_total']} "
        f"(incomplete W': {res['n_incomplete_wnext']}, "
        f"scored events: {res['n_scored_events']}, "
        f"joined with g1_A=None: {res['joined_no_g1']})"
    )
    u = res["unjoined"]
    print(
        f"Unjoined starts: n={u['n']} | W'~W open={fmt_rate(u['open_w'], u['n'])}, "
        f"nClicks={fmt_rate(u['nclick_w'], u['n'])}, "
        f"T-131 rhythm={fmt_rate(u['rhythm_w'], u['n'])}"
    )
    for tag_name, key in (("Pre-c2 joins", "pre"), ("Post-c2 joins", "post")):
        s = res[key]
        print(
            f"{tag_name}: n={s['n']} (complete C_A={s['n_complete_ca']}) | "
            f"W'~C_A open={fmt_rate(s['open_ca'], s['n'])}, "
            f"nClicks={fmt_rate(s['nclick_ca'], s['n_complete_ca'])}, "
            f"T-131={fmt_rate(s['rhythm_ca'], s['n_complete_ca'])} | "
            f"W'~W open={fmt_rate(s['open_w'], s['n'])}, "
            f"T-131={fmt_rate(s['rhythm_w'], s['n'])} | "
            f"C_A~W open={fmt_rate(s['ca_matches_w_open'], s['n'])}, "
            f"T-131={fmt_rate(s['ca_matches_w_rhythm'], s['n_complete_ca'])}"
        )
    print("Opening-gap disagreements (C_A != W):")
    for tag_name, key in (("  Pre-c2 ", "pre"), ("  Post-c2", "post")):
        d = res[key]["open_disagree"]
        print(
            f"{tag_name}: n={d['n']} | copies_CA={fmt_rate(d['copy_ca'], d['n'])} "
            f"(only={d['copy_ca_only']}, both={d['both']}) | "
            f"repeats_W={fmt_rate(d['repeat_w'], d['n'])} (only={d['repeat_w_only']}) | "
            f"neither={d['neither']}"
        )
    print(
        f"  Fisher exact two-sided p (Post vs Pre copy C_A): "
        f"p={res['p_open_copy']:.6f} (copy_only p={res['p_open_copy_only']:.6f})"
    )
    print("Full T-131 rhythm disagreements (complete C_A != W):")
    for tag_name, key in (("  Pre-c2 ", "pre"), ("  Post-c2", "post")):
        d = res[key]["rhythm_disagree"]
        print(
            f"{tag_name}: n={d['n']} | copies_CA={fmt_rate(d['copy_ca'], d['n'])} "
            f"(only={d['copy_ca_only']}, both={d['both']}) | "
            f"repeats_W={fmt_rate(d['repeat_w'], d['n'])} (only={d['repeat_w_only']}) | "
            f"neither={d['neither']}"
        )
    print(
        f"  Fisher exact two-sided p (Post vs Pre copy C_A): "
        f"p={res['p_rhythm_copy']:.6f} (copy_only p={res['p_rhythm_copy_only']:.6f})"
    )


def print_model_coefs(title, names, beta, ll, iters):
    print(f"{title} (iters={iters}, pen_ll={ll:.8f}):")
    for nm, val in zip(names, beta):
        hr_str = f"  HR={math.exp(val):.8f}" if nm in (
            "z_match_post", "z_match_pre", "on_0", "on_1", "on_2", "has_c2", "z_end"
        ) else ""
        print(f"  {nm:16s} = {val:+.8f}{hr_str}")


# ---------------------------------------------------------------------------
# Full S19A & S04 analysis runners
# ---------------------------------------------------------------------------

def run_s19a(inputs_dir, perms=499, procs=1):
    print("=" * 78)
    print("S19A PRIMARY COHORT (2014-2016 Dominica Retagged Tags)")
    print("=" * 78)
    s01_dates = load_s01_dates(inputs_dir)
    rows_raw, dup_gaps_by_line, tag_date, tag_idn = load_s19a_rows(inputs_dir, s01_dates)
    rows, intervals, meta = build_s19a_cohort(rows_raw, dup_gaps_by_line, release_trim=False)

    excl = meta["excl"]
    cand_total = sum(excl.values())
    n_events = sum(1 for iv in intervals if iv.event)
    n_censored = len(intervals) - n_events
    tags_ret = sorted(set(iv.tag for iv in intervals))
    dates_ret = sorted(set(iv.date for iv in intervals))
    idns_ret = sorted(set(iv.idn for iv in intervals))

    print(f"Total rows read: {len(rows)} across {len(tag_date)} tags")
    print(
        f"Duplicate flags: {meta['n_flagged_total']} rows "
        f"({meta['n_flagged_wearer']} wearer rows); flag censorings: {meta['n_flag_censored']}"
    )
    print(f"Candidate wearer reconciliation (total={cand_total}):")
    for k in (
        "focal unknown", "unknown end", "no opening gap", "duplicate flag",
        "own overlap", "origin blocked", "no follow-up", "retained",
    ):
        print(f"  {k:18s}: {excl[k]}")
    print(
        f"Retained intervals: {len(intervals)}, events: {n_events}, censored: {n_censored} "
        f"| tags={len(tags_ret)}, dates={len(dates_ret)}, wearer_IDNs={len(idns_ret)}"
    )
    assert len(intervals) == 1002 and n_events == 959, (
        f"Cohort sanity gate failed: got {len(intervals)}/{n_events}, expected 1002/959"
    )

    by_stem = meta["by_stem"]
    elig_none, total_other, _, _ = build_eligible_other_map(by_stem, "S19A", screen="none")
    raw = build_raw_risk_sets(intervals, by_stem, elig_none, "S19A")
    g1_list = [iv.g1_W for iv in intervals]
    lg_list = [iv.log_g1_W for iv in intervals]

    # Descriptive O and E_own
    O, E = descriptive_counts(raw, g1_list)
    print("\n--- Descriptive Counts at Equal Own Time (S19A) ---")
    for k in ("on_any", "post_match", "post_mis", "pre_match", "pre_mis", "on_no_g1"):
        ratio_oe = (O[k] / E[k]) if E[k] > 0 else float("nan")
        print(f"  {k:12s}: O={O[k]:4d}, E_own={E[k]:10.6f}, O/E_own={ratio_oe:.6f}")

    # Models (verify dense == sparse on all 3 primary fits!)
    print("\n--- Primary Cox Models (S19A, stratum=tag, lambda=1.0) ---")
    b_base, it_base, ll_base = fit_model(raw, g1_list, lg_list, model="base", verify_dense=True)
    b_full, it_full, ll_full = fit_model(raw, g1_list, lg_list, model="full", verify_dense=True)
    b_ora, it_ora, ll_ora = fit_model(raw, g1_list, lg_list, model="oracle", verify_dense=True)
    print("[Verified sparse == dense Cholesky to < 1e-11 on M_base, M_full, M_oracle]")
    print_model_coefs("M_base (11 covs)", BASE_NAMES, b_base, ll_base, it_base)
    print_model_coefs("M_full (12 covs)", FULL_NAMES, b_full, ll_full, it_full)
    print_model_coefs("M_oracle (15 covs)", ORACLE_NAMES, b_ora, ll_ora, it_ora)

    beta_post = b_full[0]
    hr_post = math.exp(beta_post)
    delta_causal = b_ora[0] - b_ora[12]
    print(
        f"\nPrimary summary: beta_match_post={beta_post:+.8f} (HR={hr_post:.8f}), "
        f"oracle beta_post={b_ora[0]:+.8f}, oracle beta_pre={b_ora[12]:+.8f}, "
        f"Delta_causal={delta_causal:+.8f} (ratio={math.exp(delta_causal):.8f})"
    )

    # Leave-one-date-out jackknife & held-out gain
    print("\n--- Leave-One-Date-Out Jackknife & Held-Out Gain (S19A) ---")
    lodo = leave_one_group_out(
        intervals, by_stem, elig_none, "S19A",
        group_fn=lambda iv: iv.date, compute_gain=True, scored_min_events=10,
    )
    ci_lo = beta_post - JK_Z * lodo["se"]
    ci_hi = beta_post + JK_Z * lodo["se"]
    hr_lo = math.exp(ci_lo)
    hr_hi = math.exp(ci_hi)
    d_lo = delta_causal - JK_Z * lodo["se_delta"]
    d_hi = delta_causal + JK_Z * lodo["se_delta"]
    print(
        f"Date jackknife (D={lodo['G']}): SE={lodo['se']:.8f}, "
        f"beta 95% CI=[{ci_lo:+.8f}, {ci_hi:+.8f}], "
        f"HR 95% CI=[{hr_lo:.8f}, {hr_hi:.8f}]"
    )
    print(
        f"Date jackknife Delta_causal: SE={lodo['se_delta']:.8f}, "
        f"95% CI=[{d_lo:+.8f}, {d_hi:+.8f}]"
    )
    print(
        f"Held-out gain (LODO, {lodo['total_events']} events): "
        f"{lodo['overall_gain']:+.8f} nats/event | "
        f"positive on {lodo['n_pos_scored']}/{len(lodo['scored_groups'])} scored dates (>=10 events)"
    )
    for d in lodo["groups"]:
        nev = lodo["per_group_events"][d]
        sc_lbl = "scored" if nev >= 10 else "<10 ev"
        print(
            f"  {d}: events={nev:3d} ({sc_lbl:6s}), "
            f"gain={lodo['per_group_gain'][d]:+.8f}, beta(-d)={lodo['jk_betas'][d]:+.8f}"
        )

    # Dominant-date omission
    dom_date = max(lodo["per_group_events"], key=lambda d: lodo["per_group_events"][d])
    no_dom_ivs = [iv for iv in intervals if iv.date != dom_date]
    raw_nd = build_raw_risk_sets(no_dom_ivs, by_stem, elig_none, "S19A")
    nd_g1 = [iv.g1_W for iv in no_dom_ivs]
    nd_lg = [iv.log_g1_W for iv in no_dom_ivs]
    b_nd_full, _, _ = fit_model(raw_nd, nd_g1, nd_lg, model="full")
    b_nd_ora, _, _ = fit_model(raw_nd, nd_g1, nd_lg, model="oracle")
    print(
        f"\nDominant date removed ({dom_date}, {lodo['per_group_events'][dom_date]} events): "
        f"remaining intervals={len(no_dom_ivs)}, events={sum(1 for x in no_dom_ivs if x.event)} | "
        f"beta_match_post={b_nd_full[0]:+.8f} (HR={math.exp(b_nd_full[0]):.8f}) | "
        f"oracle post={b_nd_ora[0]:+.8f}, pre={b_nd_ora[12]:+.8f}, "
        f"Delta={b_nd_ora[0] - b_nd_ora[12]:+.8f}"
    )

    # Tag x cluster strata
    raw_tc = build_raw_risk_sets(
        intervals, by_stem, elig_none, "S19A",
        stratum_fn=lambda iv: (iv.tag, iv.cluster_id),
    )
    b_tc_full, _, _ = fit_model(raw_tc, g1_list, lg_list, model="full")
    b_tc_ora, _, _ = fit_model(raw_tc, g1_list, lg_list, model="oracle")
    print(
        f"\nTag x cluster strata: "
        f"M_full beta_match_post={b_tc_full[0]:+.8f} (HR={math.exp(b_tc_full[0]):.8f}) | "
        f"M_oracle post={b_tc_ora[0]:+.8f}, pre={b_tc_ora[12]:+.8f}, "
        f"Delta={b_tc_ora[0] - b_tc_ora[12]:+.8f}"
    )

    # Older-wearer-coda placebo (W_old >= 60 s)
    placebo = run_w_old_placebo(intervals, by_stem, elig_none, "S19A")
    print(
        f"\nW_old >= 60 s placebo (shared subset: {placebo['n_intervals']} intervals, "
        f"{placebo['n_events']} events):"
    )
    print(
        f"  Real on shared subset:    M_full beta_post={placebo['beta_real_post']:+.8f} "
        f"(HR={math.exp(placebo['beta_real_post']):.8f}) | "
        f"M_oracle post={placebo['beta_real_ora_post']:+.8f}, pre={placebo['beta_real_ora_pre']:+.8f}"
    )
    print(
        f"  Placebo on shared subset: M_full beta_old ={placebo['beta_old_post']:+.8f} "
        f"(HR={math.exp(placebo['beta_old_post']):.8f}) | "
        f"M_oracle post={placebo['beta_old_ora_post']:+.8f}, pre={placebo['beta_old_ora_pre']:+.8f}"
    )
    print(
        f"  Real - Placebo = {placebo['beta_real_post'] - placebo['beta_old_post']:+.8f} "
        f"| O_old_post_match={placebo['O_old']['post_match']} (E={placebo['E_old']['post_match']:.4f}), "
        f"O_old_post_mis={placebo['O_old']['post_mis']} (E={placebo['E_old']['post_mis']:.4f})"
    )

    # Within-tag permutations
    print(f"\n--- Within-Tag Opening Permutations (S19A, perms={perms}, seed={PERM_SEED}) ---")
    perm_res = run_permutations(
        intervals, raw, beta_post, delta_causal, perms=perms, procs=procs, seed=PERM_SEED
    )
    if perm_res is not None:
        print(
            f"  beta_match_post: obs={beta_post:+.8f}, perm_mean={perm_res['mean_post']:+.8f}, "
            f"ge={perm_res['ge_post']}/{perms}, le={perm_res['le_post']}/{perms}, "
            f"p_upper={perm_res['p_upper_post']:.6f}, p_lower={perm_res['p_lower_post']:.6f}"
        )
        print(
            f"  Delta_causal:    obs={delta_causal:+.8f}, perm_mean={perm_res['mean_delta']:+.8f}, "
            f"ge={perm_res['ge_delta']}/{perms}, le={perm_res['le_delta']}/{perms}, "
            f"p_upper={perm_res['p_upper_delta']:.6f}, p_lower={perm_res['p_lower_delta']:.6f}"
        )

    # Frozen S19A verdict
    verdict = s19a_verdict(
        O, beta_post, hr_hi, lodo, b_nd_full[0], delta_causal, placebo, perm_res
    )
    print(f"\n>>> FROZEN S19A PRIMARY VERDICT: {verdict}")

    # Pre-registered sensitivities (1..7)
    print("\n--- Pre-Registered Sensitivities (S19A) ---")

    # 1. Shared-click screen
    elig_sc, tot_o, drop_sc, _ = build_eligible_other_map(by_stem, "S19A", screen="shared_click")
    raw_sc = build_raw_risk_sets(intervals, by_stem, elig_sc, "S19A")
    b_sc_f, _, _ = fit_model(raw_sc, g1_list, lg_list, model="full")
    b_sc_o, _, _ = fit_model(raw_sc, g1_list, lg_list, model="oracle")
    O_sc, E_sc = descriptive_counts(raw_sc, g1_list)
    print(
        f"1. Shared-click screen (dropped {drop_sc}/{tot_o} other rows): "
        f"O_post=({O_sc['post_match']},{O_sc['post_mis']}), "
        f"beta_post={b_sc_f[0]:+.8f} (HR={math.exp(b_sc_f[0]):.8f}) | "
        f"oracle post={b_sc_o[0]:+.8f}, pre={b_sc_o[12]:+.8f}, Delta={b_sc_o[0] - b_sc_o[12]:+.8f}"
    )
    raw_sc_co = build_raw_risk_sets(
        intervals, by_stem, elig_sc, "S19A", base_other_by_stem=elig_none
    )
    b_scco_f, _, _ = fit_model(raw_sc_co, g1_list, lg_list, model="full")
    b_scco_o, _, _ = fit_model(raw_sc_co, g1_list, lg_list, model="oracle")
    print(
        f"   [cue-only screen variant]: "
        f"beta_post={b_scco_f[0]:+.8f} (HR={math.exp(b_scco_f[0]):.8f}) | "
        f"oracle post={b_scco_o[0]:+.8f}, pre={b_scco_o[12]:+.8f}, Delta={b_scco_o[0] - b_scco_o[12]:+.8f}"
    )

    # 2. IPI caller screen
    elig_ipi, tot_o, drop_ipi, _ = build_eligible_other_map(by_stem, "S19A", screen="ipi_far")
    raw_ipi = build_raw_risk_sets(intervals, by_stem, elig_ipi, "S19A")
    b_ip_f, _, _ = fit_model(raw_ipi, g1_list, lg_list, model="full")
    b_ip_o, _, _ = fit_model(raw_ipi, g1_list, lg_list, model="oracle")
    O_ip, E_ip = descriptive_counts(raw_ipi, g1_list)
    print(
        f"2. IPI-far screen (>0.10 ms, kept {tot_o - drop_ipi}/{tot_o} other rows): "
        f"O_post=({O_ip['post_match']},{O_ip['post_mis']}), "
        f"beta_post={b_ip_f[0]:+.8f} (HR={math.exp(b_ip_f[0]):.8f}) | "
        f"oracle post={b_ip_o[0]:+.8f}, pre={b_ip_o[12]:+.8f}, Delta={b_ip_o[0] - b_ip_o[12]:+.8f}"
    )
    raw_ip_co = build_raw_risk_sets(
        intervals, by_stem, elig_ipi, "S19A", base_other_by_stem=elig_none
    )
    b_ipco_f, _, _ = fit_model(raw_ip_co, g1_list, lg_list, model="full")
    b_ipco_o, _, _ = fit_model(raw_ip_co, g1_list, lg_list, model="oracle")
    print(
        f"   [cue-only screen variant]: "
        f"beta_post={b_ipco_f[0]:+.8f} (HR={math.exp(b_ipco_f[0]):.8f}) | "
        f"oracle post={b_ipco_o[0]:+.8f}, pre={b_ipco_o[12]:+.8f}, Delta={b_ipco_o[0] - b_ipco_o[12]:+.8f}"
    )

    # 3. Continuous similarity
    b_cs_f, _, _ = fit_model(raw, g1_list, lg_list, model="full", match_mode="continuous")
    b_cs_o, _, _ = fit_model(raw, g1_list, lg_list, model="oracle", match_mode="continuous")
    print(
        f"3. Continuous similarity (-|log(g1_A/g1_W)|): "
        f"beta_sim_post={b_cs_f[0]:+.8f} | "
        f"oracle sim_post={b_cs_o[0]:+.8f}, sim_pre={b_cs_o[12]:+.8f}, "
        f"Delta={b_cs_o[0] - b_cs_o[12]:+.8f}"
    )

    # 4. Threshold sweep (1.15 and 1.40)
    for lbl, rat in (("1.15", (23, 20)), ("1.40", (7, 5))):
        bt_f, _, _ = fit_model(raw, g1_list, lg_list, model="full", ratio=rat)
        bt_o, _, _ = fit_model(raw, g1_list, lg_list, model="oracle", ratio=rat)
        Ot, _ = descriptive_counts(raw, g1_list, ratio=rat)
        print(
            f"4. Threshold {lbl}: O_post=({Ot['post_match']},{Ot['post_mis']}), "
            f"beta_post={bt_f[0]:+.8f} (HR={math.exp(bt_f[0]):.8f}) | "
            f"oracle post={bt_o[0]:+.8f}, pre={bt_o[12]:+.8f}, Delta={bt_o[0] - bt_o[12]:+.8f}"
        )

    # 5. Latest click-2-arrived cue
    raw_c2 = build_raw_risk_sets(
        intervals, by_stem, elig_none, "S19A", cue_mode="latest_c2_arrived"
    )
    b_c2_f, _, _ = fit_model(raw_c2, g1_list, lg_list, model="full")
    b_c2_o, _, _ = fit_model(raw_c2, g1_list, lg_list, model="oracle")
    Oc2, _ = descriptive_counts(raw_c2, g1_list)
    print(
        f"5. Latest click-2-arrived cue: O_post=({Oc2['post_match']},{Oc2['post_mis']}), "
        f"beta_post={b_c2_f[0]:+.8f} (HR={math.exp(b_c2_f[0]):.8f}) | "
        f"oracle post={b_c2_o[0]:+.8f}, pre={b_c2_o[12]:+.8f}, Delta={b_c2_o[0] - b_c2_o[12]:+.8f}"
    )
    # Cross-check keep_on variant for transparency
    raw_c2k = build_raw_risk_sets(
        intervals, by_stem, elig_none, "S19A", cue_mode="latest_c2_arrived_keep_on"
    )
    b_c2k_f, _, _ = fit_model(raw_c2k, g1_list, lg_list, model="full")
    b_c2k_o, _, _ = fit_model(raw_c2k, g1_list, lg_list, model="oracle")
    print(
        f"   [variant keep latest-onset on_0/1/2]: "
        f"beta_post={b_c2k_f[0]:+.8f} (HR={math.exp(b_c2k_f[0]):.8f}) | "
        f"oracle post={b_c2k_o[0]:+.8f}, pre={b_c2k_o[12]:+.8f}, Delta={b_c2k_o[0] - b_c2k_o[12]:+.8f}"
    )

    # 6. Suspected tag release (-30 s)
    _rows_rt, ivs_rt, meta_rt = build_s19a_cohort(
        rows_raw, dup_gaps_by_line, release_trim=True, trim_before_dup=True
    )
    elig_rt, _, _, _ = build_eligible_other_map(meta_rt["by_stem"], "S19A", screen="none")
    raw_rt = build_raw_risk_sets(ivs_rt, meta_rt["by_stem"], elig_rt, "S19A")
    rt_g1 = [iv.g1_W for iv in ivs_rt]
    rt_lg = [iv.log_g1_W for iv in ivs_rt]
    b_rt_f, _, _ = fit_model(raw_rt, rt_g1, rt_lg, model="full")
    b_rt_o, _, _ = fit_model(raw_rt, rt_g1, rt_lg, model="oracle")
    Ort, _ = descriptive_counts(raw_rt, rt_g1)
    print(
        f"6. Release-flag trim (-30 s): intervals={len(ivs_rt)}, "
        f"events={sum(1 for x in ivs_rt if x.event)}, "
        f"O_post=({Ort['post_match']},{Ort['post_mis']}), "
        f"beta_post={b_rt_f[0]:+.8f} (HR={math.exp(b_rt_f[0]):.8f}) | "
        f"oracle post={b_rt_o[0]:+.8f}, pre={b_rt_o[12]:+.8f}, Delta={b_rt_o[0] - b_rt_o[12]:+.8f}"
    )
    # Check if trim after dup differs
    _rows_rt2, ivs_rt2, meta_rt2 = build_s19a_cohort(
        rows_raw, dup_gaps_by_line, release_trim=True, trim_before_dup=False
    )
    if len(ivs_rt2) != len(ivs_rt):
        elig_rt2, _, _, _ = build_eligible_other_map(meta_rt2["by_stem"], "S19A", screen="none")
        raw_rt2 = build_raw_risk_sets(ivs_rt2, meta_rt2["by_stem"], elig_rt2, "S19A")
        b_rt2_f, _, _ = fit_model(
            raw_rt2, [x.g1_W for x in ivs_rt2], [x.log_g1_W for x in ivs_rt2], model="full"
        )
        print(
            f"   [trim-after-dup note: intervals={len(ivs_rt2)}, "
            f"events={sum(1 for x in ivs_rt2 if x.event)}, beta_post={b_rt2_f[0]:+.8f}]"
        )

    # 7. Leave-one-wearer-IDN-out
    loidn = leave_one_group_out(
        intervals, by_stem, elig_none, "S19A",
        group_fn=lambda iv: iv.idn, compute_gain=True, scored_min_events=10,
    )
    idn_lo = beta_post - JK_Z * loidn["se"]
    idn_hi = beta_post + JK_Z * loidn["se"]
    print(
        f"7. Leave-one-wearer-IDN-out (G={loidn['G']}): "
        f"SE={loidn['se']:.8f}, beta 95% CI=[{idn_lo:+.8f}, {idn_hi:+.8f}], "
        f"HR 95% CI=[{math.exp(idn_lo):.8f}, {math.exp(idn_hi):.8f}] | "
        f"held-out gain={loidn['overall_gain']:+.8f} nats/event "
        f"(pos {loidn['n_pos_scored']}/{len(loidn['scored_groups'])} scored IDNs)"
    )

    # Secondary Schulz (2008) content-matching audit
    schulz = run_schulz_audit(intervals, by_stem, elig_none, "S19A")
    print_schulz("S19A", schulz)

    return {
        "beta_base": b_base,
        "beta_full": b_full,
        "beta_oracle": b_ora,
        "verdict": verdict,
    }


def run_s04(inputs_dir, s19a_fit=None, perms=499, procs=1):
    print("\n" + "=" * 78)
    print("S04 FROZEN TRANSFER COHORT (May 2018 Tags)")
    print("=" * 78)
    # Cross-check DOY convention against S01/S19A before scoring S04
    s01_dates = load_s01_dates(inputs_dir)
    _r, _dg, _td, _ti = load_s19a_rows(inputs_dir, s01_dates)

    all_rows, intervals, meta = load_s04_cohort(inputs_dir)
    excl = meta["excl"]
    cand_total = sum(excl.values())
    n_events = sum(1 for iv in intervals if iv.event)
    n_censored = len(intervals) - n_events
    stems_ret = sorted(set(iv.stem for iv in intervals))
    tags_ret = sorted(set(iv.tag for iv in intervals))
    dates_ret = sorted(set(iv.date for iv in intervals))

    print(
        f"Sheets read: {meta['n_sheets_total']} "
        f"(screen-only: {meta['n_screen_only']}, unlabelled: {meta['n_unlabelled']}, "
        f"scored role sheets: {meta['n_scored_role_sheets']})"
    )
    print(
        f"Duplicate flags: {meta['n_flagged_all30']} across all 30 sheets "
        f"({meta['n_flagged_27']} in 27 non-screen-only sheets); "
        f"flag censorings: {meta['n_flag_censored']}"
    )
    print(f"Candidate reconciliation (27 sheets, total={cand_total}):")
    for k in (
        "focal unknown", "unknown end", "no opening gap", "duplicate flag",
        "own overlap", "origin blocked", "no follow-up", "retained",
    ):
        print(f"  {k:18s}: {excl[k]}")
    print(
        f"Retained intervals: {len(intervals)}, events: {n_events}, censored: {n_censored} "
        f"| stems={len(stems_ret)}, tags={len(tags_ret)}, dates={len(dates_ret)}"
    )
    assert len(intervals) == 244 and n_events == 234, (
        f"S04 cohort sanity gate failed: got {len(intervals)}/{n_events}, expected 244/234"
    )

    by_stem = meta["by_stem"]
    elig_none, total_other, _, _ = build_eligible_other_map(by_stem, "S04", screen="none")
    raw = build_raw_risk_sets(intervals, by_stem, elig_none, "S04")
    g1_list = [iv.g1_W for iv in intervals]
    lg_list = [iv.log_g1_W for iv in intervals]

    # Descriptive O and E_own
    O, E = descriptive_counts(raw, g1_list)
    print("\n--- Descriptive Counts at Equal Own Time (S04) ---")
    for k in ("on_any", "post_match", "post_mis", "pre_match", "pre_mis", "on_no_g1"):
        ratio_oe = (O[k] / E[k]) if E[k] > 0 else float("nan")
        print(f"  {k:12s}: O={O[k]:4d}, E_own={E[k]:10.6f}, O/E_own={ratio_oe:.6f}")

    # Zero-shot S19A -> S04 held-out gain
    zeroshot_gain = None
    if s19a_fit is not None:
        zs_gain, zs_n, zs_per_date = score_zeroshot(
            s19a_fit["beta_full"], s19a_fit["beta_base"],
            intervals, by_stem, elig_none,
        )
        zeroshot_gain = zs_gain
        print(f"\n--- Zero-Shot S19A -> S04 Held-Out Gain ({zs_n} events) ---")
        print(f"  Total zero-shot gain: {zs_gain:+.8f} nats/event")
        for d, (g_val, n_ev) in zs_per_date.items():
            print(f"    {d}: events={n_ev:3d}, gain={g_val:+.8f} nats/event")

    # S04-fitted models (verify dense == sparse!)
    print("\n--- S04-Fitted Cox Models (stratum=tag, lambda=1.0) ---")
    b_base, it_base, ll_base = fit_model(raw, g1_list, lg_list, model="base", verify_dense=True)
    b_full, it_full, ll_full = fit_model(raw, g1_list, lg_list, model="full", verify_dense=True)
    b_ora, it_ora, ll_ora = fit_model(raw, g1_list, lg_list, model="oracle", verify_dense=True)
    print("[Verified sparse == dense Cholesky to < 1e-11 on S04 M_base, M_full, M_oracle]")
    print_model_coefs("S04 M_base (11 covs)", BASE_NAMES, b_base, ll_base, it_base)
    print_model_coefs("S04 M_full (12 covs)", FULL_NAMES, b_full, ll_full, it_full)
    print_model_coefs("S04 M_oracle (15 covs)", ORACLE_NAMES, b_ora, ll_ora, it_ora)

    beta_post = b_full[0]
    hr_post = math.exp(beta_post)
    delta_causal = b_ora[0] - b_ora[12]
    print(
        f"\nS04 summary: beta_match_post={beta_post:+.8f} (HR={hr_post:.8f}), "
        f"oracle beta_post={b_ora[0]:+.8f}, oracle beta_pre={b_ora[12]:+.8f}, "
        f"Delta_causal={delta_causal:+.8f} (ratio={math.exp(delta_causal):.8f})"
    )

    # Clip jackknife by stem
    print("\n--- Clip Jackknife by Stem (S04) ---")
    clip_jk = leave_one_group_out(
        intervals, by_stem, elig_none, "S04",
        group_fn=lambda iv: iv.stem, compute_gain=False,
    )
    ci_lo = beta_post - JK_Z * clip_jk["se"]
    ci_hi = beta_post + JK_Z * clip_jk["se"]
    hr_lo = math.exp(ci_lo)
    hr_hi = math.exp(ci_hi)
    d_lo = delta_causal - JK_Z * clip_jk["se_delta"]
    d_hi = delta_causal + JK_Z * clip_jk["se_delta"]
    print(
        f"Clip jackknife (G={clip_jk['G']} stems): SE={clip_jk['se']:.8f}, "
        f"beta 95% CI=[{ci_lo:+.8f}, {ci_hi:+.8f}], "
        f"HR 95% CI=[{hr_lo:.8f}, {hr_hi:.8f}]"
    )
    print(
        f"Clip jackknife Delta_causal: SE={clip_jk['se_delta']:.8f}, "
        f"95% CI=[{d_lo:+.8f}, {d_hi:+.8f}]"
    )

    # Tag x cluster strata (per stem, cluster_id)
    raw_tc = build_raw_risk_sets(
        intervals, by_stem, elig_none, "S04",
        stratum_fn=lambda iv: (iv.stem, iv.cluster_id),
    )
    b_tc_full, _, _ = fit_model(raw_tc, g1_list, lg_list, model="full")
    b_tc_ora, _, _ = fit_model(raw_tc, g1_list, lg_list, model="oracle")
    print(
        f"\nTag x cluster strata (S04): "
        f"M_full beta_match_post={b_tc_full[0]:+.8f} (HR={math.exp(b_tc_full[0]):.8f}) | "
        f"M_oracle post={b_tc_ora[0]:+.8f}, pre={b_tc_ora[12]:+.8f}, "
        f"Delta={b_tc_ora[0] - b_tc_ora[12]:+.8f}"
    )

    # W_old >= 60 s placebo
    placebo = run_w_old_placebo(intervals, by_stem, elig_none, "S04")
    print(
        f"\nW_old >= 60 s placebo (S04 shared subset: {placebo['n_intervals']} intervals, "
        f"{placebo['n_events']} events):"
    )
    print(
        f"  Real on shared subset:    M_full beta_post={placebo['beta_real_post']:+.8f} "
        f"(HR={math.exp(placebo['beta_real_post']):.8f}) | "
        f"M_oracle post={placebo['beta_real_ora_post']:+.8f}, pre={placebo['beta_real_ora_pre']:+.8f}"
    )
    print(
        f"  Placebo on shared subset: M_full beta_old ={placebo['beta_old_post']:+.8f} "
        f"(HR={math.exp(placebo['beta_old_post']):.8f}) | "
        f"M_oracle post={placebo['beta_old_ora_post']:+.8f}, pre={placebo['beta_old_ora_pre']:+.8f}"
    )
    print(
        f"  Real - Placebo = {placebo['beta_real_post'] - placebo['beta_old_post']:+.8f}"
    )

    # Within-tag permutations
    print(f"\n--- Within-Tag Opening Permutations (S04, perms={perms}, seed={PERM_SEED}) ---")
    perm_res = run_permutations(
        intervals, raw, beta_post, delta_causal, perms=perms, procs=procs, seed=PERM_SEED
    )
    if perm_res is not None:
        print(
            f"  beta_match_post: obs={beta_post:+.8f}, perm_mean={perm_res['mean_post']:+.8f}, "
            f"ge={perm_res['ge_post']}/{perms}, le={perm_res['le_post']}/{perms}, "
            f"p_upper={perm_res['p_upper_post']:.6f}, p_lower={perm_res['p_lower_post']:.6f}"
        )
        print(
            f"  Delta_causal:    obs={delta_causal:+.8f}, perm_mean={perm_res['mean_delta']:+.8f}, "
            f"ge={perm_res['ge_delta']}/{perms}, le={perm_res['le_delta']}/{perms}, "
            f"p_upper={perm_res['p_upper_delta']:.6f}, p_lower={perm_res['p_lower_delta']:.6f}"
        )

    # S04 Transfer Verdict
    if zeroshot_gain is not None:
        tv = s04_transfer_verdict(O, zeroshot_gain, beta_post, delta_causal, hr_hi)
        print(f"\n>>> FROZEN S04 TRANSFER VERDICT: {tv}")

    # Pre-registered sensitivities on S04
    print("\n--- Pre-Registered Sensitivities (S04) ---")
    elig_sc, tot_o, drop_sc, _ = build_eligible_other_map(by_stem, "S04", screen="shared_click")
    raw_sc = build_raw_risk_sets(intervals, by_stem, elig_sc, "S04")
    b_sc_f, _, _ = fit_model(raw_sc, g1_list, lg_list, model="full")
    b_sc_o, _, _ = fit_model(raw_sc, g1_list, lg_list, model="oracle")
    O_sc, _ = descriptive_counts(raw_sc, g1_list)
    print(
        f"1. Shared-click + echo screen (dropped {drop_sc}/{tot_o} other rows): "
        f"O_post=({O_sc['post_match']},{O_sc['post_mis']}), "
        f"beta_post={b_sc_f[0]:+.8f} (HR={math.exp(b_sc_f[0]):.8f}) | "
        f"oracle post={b_sc_o[0]:+.8f}, pre={b_sc_o[12]:+.8f}, Delta={b_sc_o[0] - b_sc_o[12]:+.8f}"
    )

    elig_ipi, tot_o, drop_ipi, _ = build_eligible_other_map(by_stem, "S04", screen="ipi_far")
    raw_ipi = build_raw_risk_sets(intervals, by_stem, elig_ipi, "S04")
    b_ip_f, _, _ = fit_model(raw_ipi, g1_list, lg_list, model="full")
    b_ip_o, _, _ = fit_model(raw_ipi, g1_list, lg_list, model="oracle")
    O_ip, _ = descriptive_counts(raw_ipi, g1_list)
    print(
        f"2. IPI-far screen (>0.10 ms, kept {tot_o - drop_ipi}/{tot_o} other rows): "
        f"O_post=({O_ip['post_match']},{O_ip['post_mis']}), "
        f"beta_post={b_ip_f[0]:+.8f} (HR={math.exp(b_ip_f[0]):.8f}) | "
        f"oracle post={b_ip_o[0]:+.8f}, pre={b_ip_o[12]:+.8f}, Delta={b_ip_o[0] - b_ip_o[12]:+.8f}"
    )
    raw_ip_co = build_raw_risk_sets(
        intervals, by_stem, elig_ipi, "S04", base_other_by_stem=elig_none
    )
    b_ipco_f, _, _ = fit_model(raw_ip_co, g1_list, lg_list, model="full")
    b_ipco_o, _, _ = fit_model(raw_ip_co, g1_list, lg_list, model="oracle")
    print(
        f"   [cue-only screen variant]: "
        f"beta_post={b_ipco_f[0]:+.8f} (HR={math.exp(b_ipco_f[0]):.8f}) | "
        f"oracle post={b_ipco_o[0]:+.8f}, pre={b_ipco_o[12]:+.8f}, Delta={b_ipco_o[0] - b_ipco_o[12]:+.8f}"
    )

    b_cs_f, _, _ = fit_model(raw, g1_list, lg_list, model="full", match_mode="continuous")
    b_cs_o, _, _ = fit_model(raw, g1_list, lg_list, model="oracle", match_mode="continuous")
    print(
        f"3. Continuous similarity (-|log(g1_A/g1_W)|): "
        f"beta_sim_post={b_cs_f[0]:+.8f} | "
        f"oracle sim_post={b_cs_o[0]:+.8f}, sim_pre={b_cs_o[12]:+.8f}, "
        f"Delta={b_cs_o[0] - b_cs_o[12]:+.8f}"
    )

    for lbl, rat in (("1.15", (23, 20)), ("1.40", (7, 5))):
        bt_f, _, _ = fit_model(raw, g1_list, lg_list, model="full", ratio=rat)
        bt_o, _, _ = fit_model(raw, g1_list, lg_list, model="oracle", ratio=rat)
        Ot, _ = descriptive_counts(raw, g1_list, ratio=rat)
        print(
            f"4. Threshold {lbl}: O_post=({Ot['post_match']},{Ot['post_mis']}), "
            f"beta_post={bt_f[0]:+.8f} (HR={math.exp(bt_f[0]):.8f}) | "
            f"oracle post={bt_o[0]:+.8f}, pre={bt_o[12]:+.8f}, Delta={bt_o[0] - bt_o[12]:+.8f}"
        )

    raw_c2 = build_raw_risk_sets(
        intervals, by_stem, elig_none, "S04", cue_mode="latest_c2_arrived"
    )
    b_c2_f, _, _ = fit_model(raw_c2, g1_list, lg_list, model="full")
    b_c2_o, _, _ = fit_model(raw_c2, g1_list, lg_list, model="oracle")
    Oc2, _ = descriptive_counts(raw_c2, g1_list)
    print(
        f"5. Latest click-2-arrived cue: O_post=({Oc2['post_match']},{Oc2['post_mis']}), "
        f"beta_post={b_c2_f[0]:+.8f} (HR={math.exp(b_c2_f[0]):.8f}) | "
        f"oracle post={b_c2_o[0]:+.8f}, pre={b_c2_o[12]:+.8f}, Delta={b_c2_o[0] - b_c2_o[12]:+.8f}"
    )
    raw_c2k = build_raw_risk_sets(
        intervals, by_stem, elig_none, "S04", cue_mode="latest_c2_arrived_keep_on"
    )
    b_c2k_f, _, _ = fit_model(raw_c2k, g1_list, lg_list, model="full")
    b_c2k_o, _, _ = fit_model(raw_c2k, g1_list, lg_list, model="oracle")
    print(
        f"   [variant keep latest-onset on_0/1/2]: "
        f"beta_post={b_c2k_f[0]:+.8f} (HR={math.exp(b_c2k_f[0]):.8f}) | "
        f"oracle post={b_c2k_o[0]:+.8f}, pre={b_c2k_o[12]:+.8f}, Delta={b_c2k_o[0] - b_c2k_o[12]:+.8f}"
    )

    # Secondary Schulz (2008) content-matching audit
    schulz = run_schulz_audit(intervals, by_stem, elig_none, "S04")
    print_schulz("S04", schulz)


# ---------------------------------------------------------------------------
# Synthetic self-tests (--test)
# ---------------------------------------------------------------------------

def _make_synth_row(stem, tag, date, line, focal, clicks_sec):
    clicks = tuple(int(round(c * 1000)) * (U // 1000) for c in clicks_sec)
    gaps = tuple(b - a for a, b in zip(clicks, clicks[1:]))
    g1 = gaps[0] if gaps else None
    g1_sec = (g1 / U) if g1 is not None else None
    return CodaRow(
        cohort="S19A", stem=stem, tag=tag, date=date, idn=tag, line=line,
        focal=focal, n_clicks=len(clicks), clicks=clicks, gaps=gaps,
        complete=(len(clicks) >= 2), start=clicks[0], last=clicks[-1],
        end=clicks[-1] if len(clicks) >= 2 else None, reach=clicks[-1],
        g1=g1, g1_sec=g1_sec,
        log_g1_c=(math.log(g1_sec) - MU_G) if g1_sec is not None else None,
        c2=clicks[1] if g1 is not None else None, ipi=None,
    )


def run_self_tests():
    print("Running synthetic self-tests (Section 9)...")

    # Test 1 & 2: Strict causality invariance and exact window boundaries
    w0 = _make_synth_row("t1", "t1", "2020-01-01", 1, 1, [0.0, 0.30, 0.60])
    o1 = _make_synth_row("t1", "t1", "2020-01-01", 2, 0, [5.0, 5.30, 5.60, 5.90])
    # Mutated clicks 3+ (and click 2 when t < c2)
    o1_mut3 = _make_synth_row("t1", "t1", "2020-01-01", 2, 0, [5.0, 5.30, 9.99, 12.34])
    o1_mut2 = _make_synth_row("t1", "t1", "2020-01-01", 2, 0, [5.0, 5.80, 6.20, 6.50])

    idx1 = _make_stem_index({"t1": [w0, o1]}, {"t1": [o1]})["t1"]
    idx_m3 = _make_stem_index({"t1": [w0, o1_mut3]}, {"t1": [o1_mut3]})["t1"]
    idx_m2 = _make_stem_index({"t1": [w0, o1_mut2]}, {"t1": [o1_mut2]})["t1"]

    t_at_c2 = 5300 * (U // 1000)
    t_before_c2 = t_at_c2 - 1
    t_left_edge = 6000 * (U // 1000)  # t - 1s == 5.0 -> left-open must exclude o1!

    r_at = _eval_point_raw(t_at_c2, idx1, U, 2 * U, 60 * U, U // 4, 55 * U // 100)
    r_at_m3 = _eval_point_raw(t_at_c2, idx_m3, U, 2 * U, 60 * U, U // 4, 55 * U // 100)
    assert r_at[0] == 1, f"Expected has_c2=1 at exact c2, got {r_at}"
    assert r_at == r_at_m3, "Clicks 3+ mutation changed covariates at c2!"

    r_bef = _eval_point_raw(t_before_c2, idx1, U, 2 * U, 60 * U, U // 4, 55 * U // 100)
    r_bef_m2 = _eval_point_raw(t_before_c2, idx_m2, U, 2 * U, 60 * U, U // 4, 55 * U // 100)
    assert r_bef[0] == 2, f"Expected pre_c2=1 at c2-eps, got {r_bef}"
    # M_base and M_full at t_before_c2 must be identically invariant to mutating c2 (> t)
    d_bef = materialize_dense_row((0,) + r_bef, w0.g1, w0.log_g1_c, model="full")
    d_bef_m2 = materialize_dense_row((0,) + r_bef_m2, w0.g1, w0.log_g1_c, model="full")
    assert d_bef == d_bef_m2, "Mutating future click 2 changed causal M_full covariates!"

    r_edge = _eval_point_raw(t_left_edge, idx1, U, 2 * U, 60 * U, U // 4, 55 * U // 100)
    assert r_edge[0] == 0, f"Left-open boundary (t-1s == start) must exclude onset, got {r_edge}"
    print("  [PASS] Tests 1 & 2: strict causality invariance & exact window boundaries")

    # Test 6: Optimizer verification (Newton-Raphson vs brute-force coordinate optimization)
    rng = random.Random(12345)
    p = 3
    synth_sets = []
    for _ in range(12):
        n_m = rng.randint(4, 9)
        X = [tuple(rng.uniform(-1.5, 1.5) for _ in range(p)) for _ in range(n_m)]
        synth_sets.append((0, X))
    beta_nr, _, ll_nr = fit_cox_dense(synth_sets, p, lam=LAM)

    # Coordinate ascent via 1D derivative bisection (strictly independent of NR)
    beta_ca = [0.0] * p
    h_fd = 1e-7
    for _ in range(80):
        for k in range(p):
            lo, hi = beta_ca[k] - 2.0, beta_ca[k] + 2.0
            for _it in range(60):
                mid = 0.5 * (lo + hi)
                c_p = list(beta_ca); c_p[k] = mid + h_fd
                c_m = list(beta_ca); c_m[k] = mid - h_fd
                deriv = (
                    score_dense_ll(synth_sets, c_p, lam=LAM)
                    - score_dense_ll(synth_sets, c_m, lam=LAM)
                )
                if deriv > 0.0:
                    lo = mid
                else:
                    hi = mid
            beta_ca[k] = 0.5 * (lo + hi)
    diff_opt = max(abs(a - b) for a, b in zip(beta_nr, beta_ca))
    assert diff_opt < 1e-8, f"NR vs coordinate optimization diff {diff_opt}"
    print(f"  [PASS] Test 6: NR matches coordinate optimization (max diff={diff_opt:.2e})")

    # Test 3, 4, 5: Synthetic Worlds A, B, C
    def simulate_world(world, seed):
        rng_w = random.Random(seed)
        rows = []
        by_stem = {}
        ivs = []
        line = 1
        for d_i in range(6):
            tag = f"sw{100 + d_i}a"
            dt = f"2020-01-{d_i + 1:02d}"
            t = 10.0
            trows = []
            for k in range(45):
                # Alternating bouts for World B; random short/long for A and C
                if world == "B":
                    bout_g1 = 0.15 if ((k // 15) % 2 == 0) else 0.50
                    w_g1 = bout_g1 * rng_w.uniform(0.95, 1.05)
                else:
                    w_g1 = 0.15 if rng_w.random() < 0.5 else 0.50
                w_row = _make_synth_row(tag, tag, dt, line, 1, [t, t + w_g1, t + 2 * w_g1])
                line += 1
                trows.append(w_row)
                E = w_row.end
                # Place an other-voice coda at elapsed 2.0 s
                o_start = (E / U) + 2.0
                if world == "B":
                    o_g1 = bout_g1 * rng_w.uniform(0.95, 1.05)
                    if rng_w.random() < 0.35:
                        o_g1 = (0.50 if bout_g1 < 0.3 else 0.15)
                else:
                    o_g1 = 0.15 if rng_w.random() < 0.5 else 0.50
                o_row = _make_synth_row(
                    tag, tag, dt, line, 0, [o_start, o_start + o_g1, o_start + 2 * o_g1]
                )
                line += 1
                trows.append(o_row)
                is_match = opening_match(o_row.g1, w_row.g1)

                # Decide wearer's next start time
                u = rng_w.random()
                if world == "A":
                    if is_match and u < 0.72:
                        # Join strictly after c2 (within 1 s of o_start)
                        nxt_t = o_start + o_g1 + rng_w.uniform(0.05, max(0.08, 0.90 - o_g1))
                    elif (not is_match) and u < 0.15:
                        nxt_t = o_start + o_g1 + rng_w.uniform(0.05, max(0.08, 0.90 - o_g1))
                    elif u < 0.25:
                        # Occasional pre-c2 start independent of match
                        nxt_t = o_start + rng_w.uniform(0.02, o_g1 - 0.02)
                    else:
                        nxt_t = (E / U) + rng_w.uniform(4.0, 9.0)
                elif world == "B":
                    # Shared bout: high join rate during chorus bouts equally pre and post c2
                    if bout_g1 < 0.3 and u < 0.75:
                        if rng_w.random() < 0.45:
                            nxt_t = o_start + rng_w.uniform(0.02, o_g1 - 0.02)
                        else:
                            nxt_t = o_start + o_g1 + rng_w.uniform(0.05, 0.40)
                    elif bout_g1 >= 0.3 and u < 0.25:
                        if rng_w.random() < 0.45:
                            nxt_t = o_start + rng_w.uniform(0.02, o_g1 - 0.02)
                        else:
                            nxt_t = o_start + o_g1 + rng_w.uniform(0.05, 0.40)
                    else:
                        nxt_t = (E / U) + rng_w.uniform(4.0, 9.0)
                else:  # World C: type-blind joiner
                    if u < 0.50:
                        nxt_t = o_start + rng_w.uniform(0.05, 0.90)
                    else:
                        nxt_t = (E / U) + rng_w.uniform(4.0, 9.0)

                t = nxt_t
            by_stem[tag] = trows
            # Build simple intervals for synthetic tag
            w_list = [r for r in trows if r.focal == 1]
            for i in range(len(w_list) - 1):
                w = w_list[i]
                wn = w_list[i + 1]
                ivs.append(Interval(
                    idx=len(ivs), stem=tag, tag=tag, date=dt, idn=tag, cluster_id=0,
                    w=w, w_next=wn, E=w.end, stop=wn.start, elapsed=wn.start - w.end,
                    event=True, g1_W=w.g1, g1_W_sec=w.g1_sec, log_g1_W=w.log_g1_c,
                ))
        elig = {t: [r for r in rs if r.focal == 0] for t, rs in by_stem.items()}
        raw = build_raw_risk_sets(ivs, by_stem, elig, "S19A")
        g1s = [iv.g1_W for iv in ivs]
        lgs = [iv.log_g1_W for iv in ivs]
        bf, _, _ = fit_model(raw, g1s, lgs, model="full", verify_dense=True)
        bo, _, _ = fit_model(raw, g1s, lgs, model="oracle", verify_dense=True)
        O_s, _ = descriptive_counts(raw, g1s)
        lodo_s = leave_one_group_out(ivs, by_stem, elig, "S19A", lambda iv: iv.date, True, 10)
        plac_s = run_w_old_placebo(ivs, by_stem, elig, "S19A")
        perm_s = run_permutations(ivs, raw, bf[0], bo[0] - bo[12], perms=99, procs=1, seed=PERM_SEED)
        dom_d = max(lodo_s["per_group_events"], key=lambda d: lodo_s["per_group_events"][d])
        nd_ivs = [iv for iv in ivs if iv.date != dom_d]
        b_nd, _, _ = fit_model(
            build_raw_risk_sets(nd_ivs, by_stem, elig, "S19A"),
            [x.g1_W for x in nd_ivs], [x.log_g1_W for x in nd_ivs], model="full"
        )
        hr_hi = math.exp(bf[0] + JK_Z * lodo_s["se"])
        verd = s19a_verdict(O_s, bf[0], hr_hi, lodo_s, b_nd[0], bo[0] - bo[12], plac_s, perm_s)
        return bf[0], bo[0], bo[12], verd

    bA, poA, prA, vA = simulate_world("A", 101)
    assert bA > 0.5 and (poA - prA) > 0.5 and vA == "Supported (H_gate)", (
        f"World A failed: b={bA}, po={poA}, pr={prA}, v={vA}"
    )
    print(f"  [PASS] Test 3 (World A): beta_post={bA:+.4f}, pre={prA:+.4f}, verdict={vA}")

    bB, poB, prB, vB = simulate_world("B", 202)
    assert vB != "Supported (H_gate)", f"World B falsely supported H_gate! {bB}, {poB}, {prB}"
    print(f"  [PASS] Test 4 (World B): beta_post={bB:+.4f}, pre={prB:+.4f}, verdict={vB}")

    bC, poC, prC, vC = simulate_world("C", 303)
    assert abs(bC) < 0.4 and vC != "Supported (H_gate)", f"World C failed: {bC}, {vC}"
    print(f"  [PASS] Test 5 (World C): beta_post={bC:+.4f}, pre={prC:+.4f}, verdict={vC}")
    print("All synthetic self-tests PASSED.")


# ---------------------------------------------------------------------------
# Main CLI
# ---------------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser(
        description="Independent blind verifier for join-opening-match-plan.md"
    )
    ap.add_argument("inputs", nargs="?", help="Path to verified inputs root directory")
    ap.add_argument("--s19a", action="store_true", help="Run S19A primary analysis")
    ap.add_argument("--s04", action="store_true", help="Run S04 transfer analysis")
    ap.add_argument("--all", action="store_true", help="Run both S19A and S04")
    ap.add_argument("--perms", type=int, default=499, help="Number of permutations (default 499)")
    ap.add_argument("--procs", type=int, default=1, help="Worker processes for permutations")
    ap.add_argument("--test", action="store_true", help="Run synthetic self-tests")
    args = ap.parse_args()

    if args.test:
        run_self_tests()
        if not args.inputs:
            return

    if not args.inputs:
        ap.error("inputs directory is required unless --test is used alone")

    do_s19a = args.all or args.s19a or (not args.s04)
    do_s04 = args.all or args.s04

    n_ver = verify_sha256(args.inputs, need_s04=do_s04)
    print(f"SHA-256 verification passed ({n_ver} files matched join-opening-match.sha256).")

    s19a_fit = None
    if do_s19a:
        s19a_fit = run_s19a(args.inputs, perms=args.perms, procs=args.procs)
    if do_s04:
        run_s04(args.inputs, s19a_fit=s19a_fit, perms=args.perms, procs=args.procs)


if __name__ == "__main__":
    main()
