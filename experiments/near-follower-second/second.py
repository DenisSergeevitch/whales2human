# A second program for the trial of T-5622, written from the plans.
# Standard library and numpy. One process. No import of the closed programs.

import gzip
import math
import re
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
FORECAST = ROOT / "forecast"
HERE = ROOT / "near-follower-second"
PUBLISHED = ROOT / "near-follower"

FILES = {
    "2017-2018": FORECAST / "2017-2018.csv.gz",
    "2019-2020": FORECAST / "2019-2020.csv.gz",
    "2018-2019": FORECAST / "2018-2019.csv.gz",
}
TEST_SEASONS = ("2017-2018", "2019-2020")
DEV_SEASONS = ("2018-2019",)

OWN = 0.45247611806980753
BOTH_O = 0.4211574683253358
BOTH_X = 0.19498945890572242
VAR_A = 0.136914
VAR_B = 0.239072
VAR_E = 0.612632
SD_A = math.sqrt(VAR_A)
SD_B = math.sqrt(VAR_B)
SD_E = math.sqrt(VAR_E)
T_SCALE = math.sqrt(5.0 / 3.0)
SIZE_SHIFT = 0.25 ** 2 + 0.35 ** 2

M_MODES = ("grid", "row", "side")
B_MODES = ("side", "all")
# C-always: unrolled cut on every track. C-range: ordinary median unless
# max(stored degrees) - min(stored degrees) > 180. See gaps.md, entry 4.
C_MODES = ("always", "range")
LAYOUTS = (1, 2, 4)
CUTS = (1200, 1000)
WRONGS = (0.68, 0.57, 0.81)
SHARES = (0.0, 0.1, 0.2, 0.4)
ASKED = (0.1, 0.2, 0.4)
STUDY_SEED = 20270104
CHANCE_ALLOWANCE = 2  # differing pairs the plan allows by chance
STAT_PAIRS = 747  # verdict, cover and as-scored pairs the plan compares
N_STUDIES = 400
N_BOOT = 4000

FULL_TEST = 3353
FULL_DEV = 1565
FILE_FORECASTS = {"2017-2018": 1924, "2019-2020": 1429, "2018-2019": 1565}

# Known answers in the plan of T-5622. Order: forecasts, days, recordings,
# targets, companions, whales, target-minutes.
NEAR_KNOWN = {
    ("test", 1200): (539, 22, 51, 131, 102, 183, 427),
    ("test", 1000): (341, 21, 40, 101, 77, 140, 301),
    ("development", 1200): (213, 16, 34, 76, 55, 106, 181),
    ("development", 1000): (129, 14, 22, 46, 34, 69, 116),
}
SPLIT_1200 = {"2017-2018": 396, "2019-2020": 143}


def day_of(site, recording):
    found = re.search(r"(\d{8})T", recording)
    if found is None:
        raise SystemExit(f"no date in recording name {recording}")
    return site + found.group(1)


def load_minutes():
    rows = []
    seen = set()
    for season, path in FILES.items():
        with gzip.open(path, "rt", newline="") as handle:
            header = handle.readline().rstrip("\n").split(",")
            if header[0] != "recording" or "side" not in header:
                raise SystemExit(f"unexpected header in {path.name}")
            for line in handle:
                parts = line.rstrip("\n").split(",")
                recording, site, whale, minute, bearing, rng, side = parts[:7]
                key = (season, recording, whale, minute)
                if key in seen:
                    raise SystemExit(f"duplicate minute {key}")
                seen.add(key)
                rows.append(
                    {
                        "season": season,
                        "recording": recording,
                        "site": site,
                        "whale": int(whale),
                        "minute": int(minute),
                        "bearing": float(bearing),
                        "range_m": float(rng) if rng else None,
                        "has_side": side != "",
                        "day": day_of(site, recording),
                    }
                )
    return rows


def _ordinary_median(values):
    ordered = sorted(values)
    n = len(ordered)
    mid = n // 2
    if n % 2 == 1:
        return ordered[mid]
    return 0.5 * (ordered[mid - 1] + ordered[mid])


def circular_median(degrees):
    """Unrolled median: cut at the first largest gap, wrap gap last."""
    ang = sorted(d % 360.0 for d in degrees)
    n = len(ang)
    if n == 1:
        return ang[0]
    best_gap = -1.0
    best_k = None
    for i in range(n - 1):
        gap = ang[i + 1] - ang[i]
        if gap > best_gap:
            best_gap = gap
            best_k = i
    wrap = ang[0] + 360.0 - ang[-1]
    if wrap > best_gap:
        unwrapped = ang
    else:
        unwrapped = [a + 360.0 for a in ang[: best_k + 1]] + ang[best_k + 1 :]
    unwrapped.sort()
    return _ordinary_median(unwrapped) % 360.0


def median_bearing(degrees, mode):
    """Track median. `always` unrolls every track. `range` unrolls only then."""
    vals = list(degrees)
    if not vals:
        raise ValueError("empty bearings")
    if mode == "range" and max(vals) - min(vals) <= 180.0:
        return _ordinary_median(vals) % 360.0
    if mode not in ("always", "range"):
        raise ValueError(mode)
    return circular_median(vals)


def circular_mean(degrees):
    s = 0.0
    c = 0.0
    for d in degrees:
        r = math.radians(d)
        s += math.sin(r)
        c += math.cos(r)
    return math.degrees(math.atan2(s, c)) % 360.0


def separation(a, b):
    d = abs(a - b) % 360.0
    if d > 180.0:
        return 360.0 - d
    return d


def _index_whales(minutes):
    by = defaultdict(dict)
    stored = defaultdict(list)
    for row in minutes:
        key = (row["season"], row["recording"], row["whale"])
        by[key][row["minute"]] = row
        stored[key].append(row["minute"])
    return by, stored


def _candidate_minutes(side_minutes, stored_minutes, mode):
    if not side_minutes:
        return []
    side = set(side_minutes)
    if mode == "grid":
        lo = min(side)
        hi = max(side)
        chosen = range(lo + 1, hi)
    elif mode == "row":
        chosen = stored_minutes
    elif mode == "side":
        chosen = side_minutes
    else:
        raise ValueError(mode)
    found = []
    for m in chosen:
        past = [t for t in (m - 2, m - 1) if t in side]
        future = [t for t in (m + 1, m + 2) if t in side]
        if past and future:
            found.append((m, past, future))
    return found


def build_forecasts(minutes, m_mode, b_mode, c_mode="always"):
    by, stored = _index_whales(minutes)
    whales_of = defaultdict(list)
    medians = {}
    side_minutes = {}
    for key, minute_map in by.items():
        season, recording, whale = key
        whales_of[(season, recording)].append(whale)
        sides = sorted(m for m, row in minute_map.items() if row["has_side"])
        side_minutes[key] = sides
        if b_mode == "side":
            used = sides
        else:
            used = list(minute_map)
        medians[key] = (
            median_bearing((minute_map[m]["bearing"] for m in used), c_mode) if used else None
        )
    rows = []
    for (season, recording), whales in whales_of.items():
        for whale in whales:
            key = (season, recording, whale)
            median = medians[key]
            if median is None:
                continue
            minute_map = by[key]
            for m, past, future in _candidate_minutes(
                side_minutes[key], stored[key], m_mode
            ):
                for other in whales:
                    if other == whale:
                        continue
                    okey = (season, recording, other)
                    omedian = medians[okey]
                    if omedian is None:
                        continue
                    if separation(median, omedian) < 15.0:
                        continue
                    other_side = set(side_minutes[okey])
                    cpast = [t for t in (m - 2, m - 1) if t in other_side]
                    if not cpast:
                        continue
                    bear_p = circular_mean(by[okey][t]["bearing"] for t in cpast)
                    bear_y = circular_mean(minute_map[t]["bearing"] for t in future)
                    cos = math.cos(math.radians(bear_p - bear_y))
                    target_row = minute_map[past[0]]
                    # An empty range on a minute of the companion's past, or of the
                    # target's past or future, drops the row from the near subset
                    # only. The full forecast still counts it. The plan names the
                    # companion's minutes; the target's are added here because the
                    # error variance of the row needs their ranges. These tables
                    # have no empty range, so no count depends on it.
                    range_missing = any(by[okey][t]["range_m"] is None for t in cpast)
                    range_missing = range_missing or any(
                        minute_map[t]["range_m"] is None for t in past
                    )
                    range_missing = range_missing or any(
                        minute_map[t]["range_m"] is None for t in future
                    )
                    if range_missing:
                        mean_range = None
                        sum_r2_o = sum_r2_y = sum_r2_p = 0.0
                    else:
                        ranges = [by[okey][t]["range_m"] for t in cpast]
                        mean_range = sum(ranges) / len(ranges)
                        sum_r2_o = sum((minute_map[t]["range_m"] / 1000.0) ** 2 for t in past)
                        sum_r2_y = sum((minute_map[t]["range_m"] / 1000.0) ** 2 for t in future)
                        sum_r2_p = sum((by[okey][t]["range_m"] / 1000.0) ** 2 for t in cpast)
                    rows.append(
                        {
                            "season": season,
                            "recording": recording,
                            "day": target_row["day"],
                            "whale_t": whale,
                            "whale_c": other,
                            "m": m,
                            "past": past,
                            "future": future,
                            "cpast": cpast,
                            "cos": cos,
                            "mean_range": mean_range,
                            "sum_r2_o": sum_r2_o,
                            "sum_r2_y": sum_r2_y,
                            "sum_r2_p": sum_r2_p,
                            "n_o": len(past),
                            "n_y": len(future),
                            "n_p": len(cpast),
                        }
                    )
    groups = defaultdict(list)
    for i, row in enumerate(rows):
        groups[(row["season"], row["recording"], row["whale_t"], row["m"])].append(i)
    for idxs in groups.values():
        share = 1.0 / len(idxs)
        for i in idxs:
            rows[i]["share"] = share
    return rows


def pool_rows(rows, seasons):
    return [r for r in rows if r["season"] in seasons]


def cut_rows(rows, limit):
    return [r for r in rows if r["mean_range"] is not None and r["mean_range"] < limit]


def summarize(rows):
    days = set()
    recordings = set()
    targets = set()
    companions = set()
    whales = set()
    minutes = set()
    for r in rows:
        days.add((r["season"], r["day"]))
        recordings.add((r["season"], r["recording"]))
        targets.add((r["season"], r["recording"], r["whale_t"]))
        companions.add((r["season"], r["recording"], r["whale_c"]))
        whales.add((r["season"], r["recording"], r["whale_t"]))
        whales.add((r["season"], r["recording"], r["whale_c"]))
        minutes.add((r["season"], r["recording"], r["whale_t"], r["m"]))
    return (
        len(rows),
        len(days),
        len(recordings),
        len(targets),
        len(companions),
        len(whales),
        len(minutes),
    )


def file_count(rows, season):
    return sum(1 for r in rows if r["season"] == season)


def reading_name(report):
    return f"M-{report['m']} B-{report['b']} C-{report['c']}"


def reading_report(minutes, m_mode, b_mode, c_mode):
    rows = build_forecasts(minutes, m_mode, b_mode, c_mode)
    test = pool_rows(rows, TEST_SEASONS)
    dev = pool_rows(rows, DEV_SEASONS)
    report = {
        "m": m_mode,
        "b": b_mode,
        "c": c_mode,
        "rows": rows,
        "files": {season: file_count(rows, season) for season in FILES},
        "test": summarize(test),
        "dev": summarize(dev),
        "test1200": summarize(cut_rows(test, 1200)),
        "test1000": summarize(cut_rows(test, 1000)),
        "dev1200": summarize(cut_rows(dev, 1200)),
        "dev1000": summarize(cut_rows(dev, 1000)),
        "split1200": {
            season: file_count(cut_rows(test, 1200), season) for season in TEST_SEASONS
        },
    }
    report["full_ok"] = (
        report["files"] == FILE_FORECASTS
        and report["test"][0] == FULL_TEST
        and report["dev"][0] == FULL_DEV
    )
    report["near_ok"] = (
        report["test1200"] == NEAR_KNOWN[("test", 1200)]
        and report["test1000"] == NEAR_KNOWN[("test", 1000)]
        and report["dev1200"] == NEAR_KNOWN[("development", 1200)]
        and report["dev1000"] == NEAR_KNOWN[("development", 1000)]
        and report["split1200"] == SPLIT_1200
    )
    return report


def format_count_block(report):
    lines = []
    for season in ("2017-2018", "2019-2020", "2018-2019"):
        lines.append(f"file {season} forecasts {report['files'][season]}")
    t = report["test"]
    lines.append(f"pool test forecasts {t[0]}")
    for limit, key in ((1200, "test1200"), (1000, "test1000")):
        n = report[key]
        lines.append(
            "pool test cut {limit} forecasts {n} days {d} recordings {r} "
            "targets {t} companions {c} whales {w} target_minutes {m}".format(
                limit=limit, n=n[0], d=n[1], r=n[2], t=n[3], c=n[4], w=n[5], m=n[6]
            )
        )
    d = report["dev"]
    lines.append(f"pool development forecasts {d[0]}")
    for limit, key in ((1200, "dev1200"), (1000, "dev1000")):
        n = report[key]
        lines.append(
            "pool development cut {limit} forecasts {n} days {d} recordings {r} "
            "targets {t} companions {c} whales {w} target_minutes {m}".format(
                limit=limit, n=n[0], d=n[1], r=n[2], t=n[3], c=n[4], w=n[5], m=n[6]
            )
        )
    s = report["split1200"]
    lines.append(
        f"split test cut 1200 file 2017-2018 forecasts {s['2017-2018']} "
        f"file 2019-2020 forecasts {s['2019-2020']}"
    )
    return lines


def choose_readings(reports):
    """Readings whose full forecast totals match. Near rows may still differ."""
    matched = [r for r in reports if r["full_ok"]]
    return matched


def write_count(reports, path):
    lines = [
        "near-follower-second count",
        "rule: mean of the companion past-minute ranges, in metres, strict",
    ]
    for report in reports:
        name = reading_name(report)
        flag = "full-match" if report["full_ok"] else "full-miss"
        near = "near-match" if report["near_ok"] else "near-miss"
        lines.append(
            f"tried {name} {flag} {near} "
            f"test {report['test'][0]} dev {report['dev'][0]} "
            f"cut1200 {report['test1200'][0]} days {report['test1200'][1]} "
            f"cut1000 {report['test1000'][0]} days {report['test1000'][1]}"
        )
    matched = choose_readings(reports)
    if len(matched) == 1:
        lines.append(f"used {reading_name(matched[0])}")
        lines.extend(format_count_block(matched[0]))
    elif len(matched) == 0:
        lines.append("used none")
    else:
        # Same full totals. Keep every block; the trial runs each near-matching set.
        lines.append("used many")
        for report in matched:
            lines.append(f"used-reading {reading_name(report)}")
            lines.extend(format_count_block(report))
    path.write_text("\n".join(lines) + "\n")
    return matched


def skill_parts(oo, xx, yy, oy, xy, xo):
    own = yy - 2.0 * OWN * oy + OWN * OWN * oo
    both = (
        yy
        - 2.0 * BOTH_O * oy
        - 2.0 * BOTH_X * xy
        + BOTH_O * BOTH_O * oo
        + BOTH_X * BOTH_X * xx
        + 2.0 * BOTH_O * BOTH_X * xo
    )
    return (own - both) / yy * 100.0


def adjust(oo, xx, yy, oy, xy, xo, share, vx, vo):
    xy2 = xy + share * (xx - vx - xo)
    oy2 = oy + share * (xo - oo + vo)
    yy2 = yy + share * share * (xx - vx + oo - vo - 2.0 * xo) + 2.0 * share * (xy - oy)
    return oo, xx, yy2, oy2, xy2, xo


def window_var(wrong, sum_r2, n, cos2=1.0):
    return cos2 * (wrong / 2.0) ** 2 * sum_r2 / (n * n)


def expected_products(rows, wrong, reading):
    """Weighted unfollowed expected products and Vx, Vo at this wrong."""
    oo = xx = yy = oy = xy = xo = 0.0
    vx = vo = 0.0
    sums = defaultdict(float)
    for r in rows:
        sums[(r["season"], r["recording"])] += r["share"]
    for r in rows:
        w = r["share"] / sums[(r["season"], r["recording"])]
        cos = r["cos"]
        cos2 = cos * cos
        v_o = window_var(wrong, r["sum_r2_o"], r["n_o"])
        v_y = window_var(wrong, r["sum_r2_y"], r["n_y"])
        v_x = window_var(wrong, r["sum_r2_p"], r["n_p"], cos2)
        e_oy = VAR_A + VAR_B
        e_ox = cos * VAR_B
        e_yx = cos * VAR_B
        e_oo = VAR_A + VAR_B + VAR_E / r["n_o"] + v_o
        e_yy = VAR_A + VAR_B + VAR_E / r["n_y"] + v_y
        course = VAR_A + VAR_B + VAR_E / r["n_p"]
        if reading == "scaled":
            e_xx = cos2 * course + v_x
        elif reading == "plain":
            e_xx = course + v_x
        else:
            raise ValueError(reading)
        oo += w * e_oo
        xx += w * e_xx
        yy += w * e_yy
        oy += w * e_oy
        xy += w * e_yx
        xo += w * e_ox
        vx += w * v_x
        vo += w * v_o
    return (oo, xx, yy, oy, xy, xo), vx, vo


def truth_value(rows, wrong, share, reading):
    products, vx, vo = expected_products(rows, wrong, reading)
    adjusted = adjust(*products, share, vx, vo)
    return skill_parts(*adjusted)


def fmt_wrong(wrong):
    return f"{wrong:.2f}"


def fmt_share(share):
    if share == 0.0:
        return "0.0"
    return f"{share:.1f}"


def write_truth(reports, published_path, out_path):
    matched = [r for r in reports if r["full_ok"]]
    lines = ["near-follower-second truth"]
    if not matched:
        lines.append("used none")
        out_path.write_text("\n".join(lines) + "\n")
        return None
    published = parse_trial_truths(published_path) if published_path.exists() else {}
    chosen = []
    for report in matched:
        lines.append(f"geometry {reading_name(report)}")
        hits = {"scaled": 0, "plain": 0}
        cells = 0
        for limit in (1200, 1000):
            rows = cut_rows(pool_rows(report["rows"], TEST_SEASONS), limit)
            for wrong in WRONGS:
                for share in SHARES:
                    cells += 1
                    for reading in ("scaled", "plain"):
                        value = truth_value(rows, wrong, share, reading)
                        text = f"{value:.4f}"
                        lines.append(
                            f"cut {limit} error {fmt_wrong(wrong)} world {fmt_share(share)} "
                            f"reading {reading} truth {text}"
                        )
                        pub = published.get((limit, fmt_wrong(wrong), fmt_share(share)))
                        if pub is not None and pub == text:
                            hits[reading] += 1
        lines.append(
            f"match scaled {hits['scaled']}/{cells} plain {hits['plain']}/{cells}"
        )
        if hits["scaled"] == cells:
            # Plan: if both match, coverage uses scaled. If only scaled matches, use it.
            pick = "scaled"
        elif hits["plain"] == cells:
            pick = "plain"
        else:
            pick = "neither"
        if hits["scaled"] == cells and hits["plain"] == cells:
            lines.append("both-match coverage-uses scaled")
        lines.append(f"chosen {pick}")
        chosen.append((report, pick))
    out_path.write_text("\n".join(lines) + "\n")
    return chosen


def parse_trial_truths(path):
    out = {}
    text = Path(path).read_text()
    for match in re.finditer(
        r"cut (\d+) layout \d+ days \d+ error ([0-9.]+) world ([0-9.]+) truth ([0-9.eE+-]+)",
        text,
    ):
        cut, wrong, world, truth = match.groups()
        # The truth does not depend on the layout. Keep the first print.
        out.setdefault((int(cut), wrong, world), truth)
    return out


def _subset_units(minutes, near_rows):
    """Indexes for the whales and side-minutes the course is drawn on."""
    whale_keys = set()
    rec_keys = set()
    day_keys = set()
    for r in near_rows:
        whale_keys.add((r["season"], r["recording"], r["whale_t"]))
        whale_keys.add((r["season"], r["recording"], r["whale_c"]))
        rec_keys.add((r["season"], r["recording"]))
        day_keys.add((r["season"], r["day"]))
    # numpy.unique order of the label, not of the (season, label) pair.
    # Recording names and day labels are unique across these seasons; a
    # collision would make this order ambiguous and the caller stops.
    days = [str(d) for d in np.unique(np.array([k[1] for k in day_keys], dtype=object))]
    recs = [str(d) for d in np.unique(np.array([k[1] for k in rec_keys], dtype=object))]
    whales = sorted(whale_keys, key=lambda k: (k[1], k[2]))
    day_index = {d: i for i, d in enumerate(days)}
    rec_index = {d: i for i, d in enumerate(recs)}
    whale_index = {d: i for i, d in enumerate(whales)}
    minute_rows = [
        row
        for row in minutes
        if row["has_side"] and (row["season"], row["recording"], row["whale"]) in whale_index
    ]
    minute_rows.sort(key=lambda row: (row["recording"], row["whale"], row["minute"]))
    minute_index = {
        (row["season"], row["recording"], row["whale"], row["minute"]): i
        for i, row in enumerate(minute_rows)
    }
    n_min = len(minute_rows)
    whale_i = np.empty(n_min, dtype=np.int32)
    rec_i = np.empty(n_min, dtype=np.int32)
    day_i = np.empty(n_min, dtype=np.int32)
    r_km = np.empty(n_min)
    for i, row in enumerate(minute_rows):
        whale_i[i] = whale_index[(row["season"], row["recording"], row["whale"])]
        rec_i[i] = rec_index[row["recording"]]
        day_i[i] = day_index[row["day"]]
        r_km[i] = row["range_m"] / 1000.0
    return {
        "days": days,
        "recs": recs,
        "whales": whales,
        "day_index": day_index,
        "rec_index": rec_index,
        "whale_index": whale_index,
        "minute_rows": minute_rows,
        "minute_index": minute_index,
        "whale_i": whale_i,
        "rec_i": rec_i,
        "day_i": day_i,
        "r_km": r_km,
    }


def _row_arrays(near_rows, units):
    n = len(near_rows)
    o0 = np.empty(n, dtype=np.int32)
    o1 = np.empty(n, dtype=np.int32)
    y0 = np.empty(n, dtype=np.int32)
    y1 = np.empty(n, dtype=np.int32)
    p0 = np.empty(n, dtype=np.int32)
    p1 = np.empty(n, dtype=np.int32)
    n_o = np.empty(n, dtype=np.int8)
    n_y = np.empty(n, dtype=np.int8)
    n_p = np.empty(n, dtype=np.int8)
    cos = np.empty(n)
    day = np.empty(n, dtype=np.int32)
    share = np.empty(n)
    sum_r2_o = np.empty(n)
    sum_r2_y = np.empty(n)
    sum_r2_p = np.empty(n)
    rec_of_row = []
    for i, r in enumerate(near_rows):
        season = r["season"]
        o0[i] = units["minute_index"][(season, r["recording"], r["whale_t"], r["past"][0])]
        o1[i] = (
            units["minute_index"][(season, r["recording"], r["whale_t"], r["past"][1])]
            if r["n_o"] == 2
            else o0[i]
        )
        y0[i] = units["minute_index"][(season, r["recording"], r["whale_t"], r["future"][0])]
        y1[i] = (
            units["minute_index"][(season, r["recording"], r["whale_t"], r["future"][1])]
            if r["n_y"] == 2
            else y0[i]
        )
        p0[i] = units["minute_index"][(season, r["recording"], r["whale_c"], r["cpast"][0])]
        p1[i] = (
            units["minute_index"][(season, r["recording"], r["whale_c"], r["cpast"][1])]
            if r["n_p"] == 2
            else p0[i]
        )
        n_o[i] = r["n_o"]
        n_y[i] = r["n_y"]
        n_p[i] = r["n_p"]
        cos[i] = r["cos"]
        day[i] = units["day_index"][r["day"]]
        share[i] = r["share"]
        sum_r2_o[i] = r["sum_r2_o"]
        sum_r2_y[i] = r["sum_r2_y"]
        sum_r2_p[i] = r["sum_r2_p"]
        rec_of_row.append((season, r["recording"]))
    sums = defaultdict(float)
    for i, key in enumerate(rec_of_row):
        sums[key] += share[i]
    weight = np.empty(n)
    for i, key in enumerate(rec_of_row):
        weight[i] = share[i] / sums[key]
    return {
        "o0": o0,
        "o1": o1,
        "y0": y0,
        "y1": y1,
        "p0": p0,
        "p1": p1,
        "n_o": n_o,
        "n_y": n_y,
        "n_p": n_p,
        "cos": cos,
        "day": day,
        "weight": weight,
        "sum_r2_o": sum_r2_o,
        "sum_r2_y": sum_r2_y,
        "sum_r2_p": sum_r2_p,
        "n_days": len(units["days"]),
    }


def _variances(arr, wrong):
    scale = (wrong / 2.0) ** 2
    vo = np.sum(arr["weight"] * scale * arr["sum_r2_o"] / arr["n_o"] ** 2)
    vx = np.sum(
        arr["weight"] * arr["cos"] ** 2 * scale * arr["sum_r2_p"] / arr["n_p"] ** 2
    )
    return vx, vo


def _win(values, i0, i1, n):
    first = values[:, i0]
    second = values[:, i1]
    return np.where(n == 2, (first + second) * 0.5, first)


def _accumulate(o, x, y, weight, day, n_days, layout):
    bins_n = n_days * layout
    out = np.zeros((bins_n, 6))
    for copy in range(layout):
        bins = copy * n_days + day
        oc = o[copy]
        xc = x[copy]
        yc = y[copy]
        out[:, 0] += np.bincount(bins, weights=weight * oc * oc, minlength=bins_n)
        out[:, 1] += np.bincount(bins, weights=weight * xc * xc, minlength=bins_n)
        out[:, 2] += np.bincount(bins, weights=weight * yc * yc, minlength=bins_n)
        out[:, 3] += np.bincount(bins, weights=weight * oc * yc, minlength=bins_n)
        out[:, 4] += np.bincount(bins, weights=weight * xc * yc, minlength=bins_n)
        out[:, 5] += np.bincount(bins, weights=weight * oc * xc, minlength=bins_n)
    return out


def followed(y, x_true, o_true, share):
    """The follower closes a share of the true gap between the turned companion and itself."""
    return y + share * (x_true - o_true)


def _skills_of(sums):
    return skill_parts(*(sums[:, i] for i in range(6)))


def _boot_index(n_days):
    rng = np.random.default_rng(0)
    return rng.integers(0, n_days, size=(N_BOOT, n_days))


def _draw_copy(rng, units, wrong):
    n_min = len(units["r_km"])
    z_day = 0.25 * rng.standard_normal(len(units["days"]))
    z_track = 0.35 * rng.standard_normal(len(units["whales"]))
    course_a = SD_A * rng.standard_normal(len(units["whales"]))
    course_b = SD_B * rng.standard_normal(len(units["recs"]))
    eps = SD_E * rng.standard_normal(n_min)
    tdraw = rng.standard_t(5, size=n_min)
    size = np.exp(z_day[units["day_i"]] + z_track[units["whale_i"]] - SIZE_SHIFT)
    err = (wrong / 2.0) * units["r_km"] * size * tdraw / T_SCALE
    true = course_a[units["whale_i"]] + course_b[units["rec_i"]] + eps
    return true, true + err


def _verdict(g81, g57, upper):
    if g81 > upper:
        return "still"
    if g57 <= upper:
        return "hidden"
    return "cannot"


def _gain(products, share, vx, vo):
    adjusted = adjust(*products, share, vx, vo)
    return skill_parts(*adjusted)


def run_trial(minutes, report, reading, out_path):
    """One geometry, one truth reading. Writes trial.txt."""
    test = pool_rows(report["rows"], TEST_SEASONS)
    geometries = {}
    truths = {}
    for limit in CUTS:
        near = cut_rows(test, limit)
        units = _subset_units(minutes, near)
        arr = _row_arrays(near, units)
        geometries[limit] = (near, units, arr)
        for wrong in WRONGS:
            for share in SHARES:
                truths[(limit, wrong, share)] = truth_value(near, wrong, share, reading)
    boot = {}
    for limit in CUTS:
        n_base = geometries[limit][2]["n_days"]
        for layout in LAYOUTS:
            boot[(limit, layout)] = _boot_index(n_base * layout)
    # Variances at the two ends and at each drawn wrong, one copy.
    var_at = {}
    for limit in CUTS:
        arr = geometries[limit][2]
        for wrong in (0.81, 0.57, 0.68):
            var_at[(limit, wrong)] = _variances(arr, wrong)

    rng = np.random.default_rng(STUDY_SEED)
    # counts[layout, cut, wrong, share][asked] = [still, cannot, hidden] plan and scored
    # cover counts too
    cells = {}
    for layout in LAYOUTS:
        for limit in CUTS:
            for wrong in WRONGS:
                for share in SHARES:
                    cells[(layout, limit, wrong, share)] = {
                        "cover": 0,
                        "plan": {s: {"still": 0, "cannot": 0, "hidden": 0} for s in ASKED},
                        "scored": {s: {"still": 0, "cannot": 0, "hidden": 0} for s in ASKED},
                    }

    for layout in LAYOUTS:
        for limit in CUTS:
            near, units, arr = geometries[limit]
            minute_rows = units["minute_rows"]
            n_days = arr["n_days"]
            for wrong in WRONGS:
                vx81, vo81 = var_at[(limit, 0.81)]
                vx57, vo57 = var_at[(limit, 0.57)]
                for share in SHARES:
                    print(
                        f"cell layout {layout} cut {limit} wrong {wrong} share {share}",
                        file=sys.stderr,
                        flush=True,
                    )
                    bucket = cells[(layout, limit, wrong, share)]
                    truth = truths[(limit, wrong, share)]
                    index = boot[(limit, layout)]
                    for _study in range(N_STUDIES):
                        true = np.empty((layout, len(minute_rows)))
                        measured = np.empty((layout, len(minute_rows)))
                        for copy in range(layout):
                            tru, mea = _draw_copy(rng, units, wrong)
                            true[copy] = tru
                            measured[copy] = mea
                        o_true = _win(true, arr["o0"], arr["o1"], arr["n_o"])
                        p_true = _win(true, arr["p0"], arr["p1"], arr["n_p"])
                        y_true_meas = _win(measured, arr["y0"], arr["y1"], arr["n_y"])
                        o_meas = _win(measured, arr["o0"], arr["o1"], arr["n_o"])
                        p_meas = _win(measured, arr["p0"], arr["p1"], arr["n_p"])
                        x_true = arr["cos"] * p_true
                        x_meas = arr["cos"] * p_meas
                        y_unf = y_true_meas
                        y_fol = followed(y_true_meas, x_true, o_true, share)
                        day_unf = _accumulate(
                            o_meas, x_meas, y_unf, arr["weight"], arr["day"], n_days, layout
                        )
                        if share == 0.0:
                            day_fol = day_unf
                        else:
                            day_fol = _accumulate(
                                o_meas, x_meas, y_fol, arr["weight"], arr["day"], n_days, layout
                            )
                        sums = day_fol[index].sum(axis=1)
                        skills = _skills_of(sums)
                        lo, hi = np.percentile(skills, [2.5, 97.5])
                        if lo <= truth <= hi:
                            bucket["cover"] += 1
                        plan_prod = day_unf.sum(axis=0)
                        scored_prod = day_fol.sum(axis=0)
                        scale = float(layout)
                        for asked in ASKED:
                            g81 = _gain(plan_prod, asked, vx81 * scale, vo81 * scale)
                            g57 = _gain(plan_prod, asked, vx57 * scale, vo57 * scale)
                            bucket["plan"][asked][_verdict(g81, g57, hi)] += 1
                            s81 = _gain(scored_prod, asked, vx81 * scale, vo81 * scale)
                            s57 = _gain(scored_prod, asked, vx57 * scale, vo57 * scale)
                            bucket["scored"][asked][_verdict(s81, s57, hi)] += 1
    _write_trial(cells, truths, report, reading, out_path)
    return cells


def _write_trial(cells, truths, report, reading, out_path):
    lines = [
        "near-follower-second trial",
        f"studies {N_STUDIES}",
        f"seed {STUDY_SEED}",
        "bootstrap seed 0 reps 4000",
        "order layout cut wrong share study",
        f"geometry {reading_name(report)}",
        f"truth-reading {reading}",
    ]
    for layout in LAYOUTS:
        for limit in CUTS:
            n_days = report["test1200"][1] if limit == 1200 else report["test1000"][1]
            days = n_days * layout
            for wrong in WRONGS:
                for share in SHARES:
                    bucket = cells[(layout, limit, wrong, share)]
                    truth = truths[(limit, wrong, share)]
                    lines.append(
                        f"cut {limit} layout {layout} days {days} error {fmt_wrong(wrong)} "
                        f"world {fmt_share(share)} truth {truth:.4f} cover {bucket['cover']}/{N_STUDIES}"
                    )
                    for asked in ASKED:
                        counts = bucket["plan"][asked]
                        lines.append(
                            f"share {fmt_share(asked)} still {counts['still']}/{N_STUDIES} "
                            f"cannot {counts['cannot']}/{N_STUDIES} "
                            f"hidden {counts['hidden']}/{N_STUDIES}"
                        )
    gate_null = cells[(1, 1200, 0.68, 0.0)]["plan"][0.2]["still"]
    gate_fol = cells[(1, 1200, 0.68, 0.2)]["plan"][0.2]["still"]
    open_yes = gate_null >= 320 and gate_fol <= 40
    lines.append(
        f"GATE cut 1200 layout 1 error 0.68 null fifth still {gate_null}/{N_STUDIES}"
    )
    lines.append(
        f"GATE cut 1200 layout 1 error 0.68 follower fifth still {gate_fol}/{N_STUDIES}"
    )
    lines.append(f"GATE open {'yes' if open_yes else 'no'}")
    for layout in (2, 4):
        n_days = report["test1200"][1] * layout
        null = cells[(layout, 1200, 0.68, 0.0)]["plan"][0.2]["still"]
        fol = cells[(layout, 1200, 0.68, 0.2)]["plan"][0.2]["still"]
        meets = null >= 320 and fol <= 40
        lines.append(
            f"DAYS layout {layout} days {n_days} null fifth still {null}/{N_STUDIES} "
            f"follower fifth still {fol}/{N_STUDIES} meets {'yes' if meets else 'no'}"
        )
    lines.append("scored cut 1200 error 0.68")
    for layout in LAYOUTS:
        days = report["test1200"][1] * layout
        for share in SHARES:
            bucket = cells[(layout, 1200, 0.68, share)]
            bits = []
            for label, asked in (("a tenth", 0.1), ("a fifth", 0.2), ("two fifths", 0.4)):
                plan = bucket["plan"][asked]["still"]
                scored = bucket["scored"][asked]["still"]
                bits.append(f"{label} plan {plan} scored {scored}")
            lines.append(
                f"{days} days, world {fmt_share(share)}: " + "; ".join(bits) + f"; of {N_STUDIES}"
            )
    out_path.write_text("\n".join(lines) + "\n")


def _band(k, k2):
    se = math.sqrt((k * (400 - k) + k2 * (400 - k2)) / 400.0)
    limit = max(4.0, 3.3 * se)
    diff = abs(k2 - k)
    word = "AGREES" if diff <= limit else "DIFFERS"
    return diff, se, limit, word


def _parse_published_trial(path):
    cells = {}
    text = Path(path).read_text().splitlines()
    current = None
    shares = []
    head = re.compile(
        r"cut (\d+) layout (\d+) days (\d+) error ([0-9.]+) world ([0-9.]+) "
        r"truth ([0-9.eE+-]+) cover (\d+)/400"
    )
    share = re.compile(r"share ([0-9.]+) still (\d+)/400 cannot (\d+)/400 hidden (\d+)/400")
    gate = None
    days = {}
    for line in text:
        matched = head.search(line)
        if matched:
            if current is not None:
                cells[current] = shares
            cut, layout, _days, wrong, world, truth, cover = matched.groups()
            current = (int(cut), int(layout), wrong, world)
            shares = {"truth": truth, "cover": int(cover), "shares": {}}
            continue
        matched = share.search(line)
        if matched and current is not None:
            asked, still, cannot, hidden = matched.groups()
            shares["shares"][asked] = (int(still), int(cannot), int(hidden))
            continue
        if line.startswith("GATE open"):
            if current is not None:
                cells[current] = shares
                current = None
            gate = line.split()[-1]
        if line.startswith("DAYS layout"):
            parts = line.split()
            # DAYS layout 2 days 44 ... meets no
            days[int(parts[2])] = parts[-1]
    if current is not None:
        cells[current] = shares
    return cells, gate, days


def _parse_beside(path):
    rows = []
    pat = re.compile(
        r"(\d+) days, world ([0-9.]+): a tenth plan (\d+) scored (\d+); "
        r"a fifth plan (\d+) scored (\d+); two fifths plan (\d+) scored (\d+)"
    )
    for line in Path(path).read_text().splitlines():
        matched = pat.search(line)
        if matched:
            days, world, *nums = matched.groups()
            nums = [int(n) for n in nums]
            rows.append((int(days), world, nums))
    return rows


def write_compare(out_path):
    published_count = (PUBLISHED / "count.txt").read_text().splitlines()
    our_count = (HERE / "count.txt").read_text().splitlines()
    lines = ["near-follower-second compare"]
    exact_bad = 0
    def integers(line):
        return [int(n) for n in re.findall(r"\d+", line)]

    pub_files = {}
    pub_pools = []
    for line in published_count:
        matched = re.match(r"file (\d{4}-\d{4}) forecasts (\d+)", line)
        if matched:
            pub_files[matched.group(1)] = int(matched.group(2))
        elif line.startswith("pool "):
            pub_pools.append(line)
    # One block per geometry that matched the full totals. Two geometries
    # can print the same numbers. Compare each block on its own.
    blocks = []
    current = None
    for line in our_count:
        if line.startswith("used-reading ") or line.startswith("used M-"):
            current = {"name": line.strip(), "files": {}, "pools": [], "split": None}
            blocks.append(current)
            continue
        if current is None:
            continue
        matched = re.match(r"file (\d{4}-\d{4}) forecasts (\d+)$", line)
        if matched:
            current["files"][matched.group(1)] = int(matched.group(2))
        elif line.startswith("pool "):
            current["pools"].append(line)
        elif line.startswith("split "):
            current["split"] = line
    if not blocks:
        lines.append("exact count used none DIFFER")
        exact_bad += 1
    for block in blocks:
        for season in ("2017-2018", "2019-2020", "2018-2019"):
            pub = pub_files.get(season)
            ours = block["files"].get(season)
            word = "MATCH" if pub == ours else "DIFFER"
            if word != "MATCH":
                exact_bad += 1
            lines.append(
                f"exact file {block['name']} {season} published {pub} ours {ours} {word}"
            )
        if len(pub_pools) != len(block["pools"]):
            lines.append(
                f"exact pool-lines {block['name']} published {len(pub_pools)} "
                f"ours {len(block['pools'])} DIFFER"
            )
            exact_bad += 1
        else:
            for pub, ours in zip(pub_pools, block["pools"]):
                same = integers(pub) == integers(ours)
                word = "MATCH" if same else "DIFFER"
                if not same:
                    exact_bad += 1
                lines.append(
                    f"exact pool {block['name']} published {pub.strip()} | "
                    f"ours {ours.strip()} {word}"
                )
        split = block["split"]
        if split:
            found = re.findall(r"file (\d{4})-\d{4} forecasts (\d+)", split)
            found_map = {year: int(n) for year, n in found}
            ok = found_map.get("2017") == 396 and found_map.get("2019") == 143
            word = "MATCH" if ok else "DIFFER"
            if not ok:
                exact_bad += 1
            lines.append(f"exact split {block['name']} 396 143 ours {found_map} {word}")

    # Truth, both readings, from truth.txt if present.
    truth_path = HERE / "truth.txt"
    if truth_path.exists():
        current_geom = ""
        for line in truth_path.read_text().splitlines():
            if line.startswith("geometry "):
                current_geom = line
            if " reading " in line and " truth " in line:
                matched = re.search(
                    r"cut (\d+) error ([0-9.]+) world ([0-9.]+) reading (\w+) truth ([0-9.eE+-]+)",
                    line,
                )
                if not matched:
                    continue
                cut, wrong, world, reading, ours = matched.groups()
                published = parse_trial_truths(PUBLISHED / "trial.txt").get(
                    (int(cut), wrong, world)
                )
                # Layout-independent. Compare once per cut/wrong/world, but truth.txt
                # has one line per those keys.
                word = "MATCH" if ours == published else "DIFFER"
                lines.append(
                    f"exact truth {current_geom} cut {cut} error {wrong} world {world} "
                    f"reading {reading} published {published} ours {ours} {word}"
                )
    if truth_path.exists():
        pending = None
        for line in truth_path.read_text().splitlines():
            matched = re.match(r"match scaled (\d+)/(\d+) plain (\d+)/(\d+)", line)
            if matched:
                pending = tuple(int(part) for part in matched.groups())
                continue
            if line.startswith("chosen ") and pending is not None:
                pick = line.split()[-1]
                scaled_hits, n_cells, plain_hits, _n2 = pending
                if pick == "scaled":
                    missed = n_cells - scaled_hits
                elif pick == "plain":
                    missed = n_cells - plain_hits
                else:
                    missed = (n_cells - scaled_hits) + (n_cells - plain_hits)
                exact_bad += missed
                lines.append(
                    f"exact chosen {pick} missed {missed} of {n_cells}"
                )
                pending = None

    # Statistical pairs from trial.txt, if the trial ran.
    our_trial = HERE / "trial.txt"
    differ = 0
    compared = 0
    if our_trial.exists() and "cover " in our_trial.read_text():
        pub_cells, pub_gate, pub_days = _parse_published_trial(PUBLISHED / "trial.txt")
        our_cells, our_gate, our_days = _parse_published_trial(our_trial)
        for key, pub in pub_cells.items():
            ours = our_cells.get(key)
            if ours is None:
                lines.append(f"stat missing {key}")
                exact_bad += 1
                continue
            truth_word = "MATCH" if ours["truth"] == pub["truth"] else "DIFFER"
            if truth_word == "DIFFER":
                exact_bad += 1
            lines.append(
                f"exact truth-line cut {key[0]} layout {key[1]} error {key[2]} world {key[3]} "
                f"published {pub['truth']} ours {ours['truth']} {truth_word}"
            )
            for name, k, k2 in (
                ("cover", pub["cover"], ours["cover"]),
            ):
                diff, se, limit, word = _band(k, k2)
                compared += 1
                if word == "DIFFERS":
                    differ += 1
                cut, layout, wrong, world = key
                lines.append(
                    f"stat {name} cut {cut} layout {layout} error {wrong} world {world} "
                    f"published {k} ours {k2} diff {diff} se {se:.4f} band {limit:.4f} {word}"
                )
            for asked, pair in pub["shares"].items():
                opair = ours["shares"].get(asked)
                if opair is None:
                    continue
                for name, k, k2 in zip(("still", "cannot", "hidden"), pair, opair):
                    diff, se, limit, word = _band(k, k2)
                    compared += 1
                    if word == "DIFFERS":
                        differ += 1
                    cut, layout, wrong, world = key
                    lines.append(
                        f"stat {name} share {asked} cut {cut} layout {layout} "
                        f"error {wrong} world {world} published {k} ours {k2} "
                        f"diff {diff} se {se:.4f} band {limit:.4f} {word}"
                    )
        # Section 4 scored counts that are not repeats of the plan-way null world.
        pub_beside = _parse_beside(PUBLISHED / "beside.txt")
        our_beside = _parse_beside(our_trial)
        our_map = {(d, w): nums for d, w, nums in our_beside}
        for days, world, nums in pub_beside:
            got = our_map.get((days, world))
            labels = (
                "tenth-plan",
                "tenth-scored",
                "fifth-plan",
                "fifth-scored",
                "twofifths-plan",
                "twofifths-scored",
            )
            for label, k, k2 in zip(labels, nums, got if got else [None] * 6):
                # Plan counts and the null-world scored counts repeat trial still counts.
                repeat = label.endswith("-plan") or world == "0.0"
                if k2 is None:
                    lines.append(f"stat beside missing {days} {world} {label}")
                    continue
                diff, se, limit, word = _band(k, k2)
                if repeat:
                    lines.append(
                        f"repeat beside {label} days {days} world {world} "
                        f"published {k} ours {k2} diff {diff} se {se:.4f} "
                        f"band {limit:.4f} {word}"
                    )
                    continue
                compared += 1
                if word == "DIFFERS":
                    differ += 1
                lines.append(
                    f"stat beside {label} days {days} world {world} "
                    f"published {k} ours {k2} diff {diff} se {se:.4f} "
                    f"band {limit:.4f} {word}"
                )
        gate_word = "SAME" if pub_gate == our_gate else "DIFFERENT"
        lines.append(f"gate published {pub_gate} ours {our_gate} {gate_word}")
        for layout in (2, 4):
            word = "SAME" if pub_days.get(layout) == our_days.get(layout) else "DIFFERENT"
            lines.append(
                f"days layout {layout} published {pub_days.get(layout)} "
                f"ours {our_days.get(layout)} {word}"
            )
    else:
        lines.append("stat trial not run")
    lines.append(f"unique differ {differ} of {compared}")
    lines.append(f"exact mismatches {exact_bad}")
    lines.append(f"chance allowance 2")
    out_path.write_text("\n".join(lines) + "\n")
    return differ, compared, exact_bad


def all_reports(minutes):
    reports = []
    for m_mode in M_MODES:
        for b_mode in B_MODES:
            for c_mode in C_MODES:
                print(
                    f"count M-{m_mode} B-{b_mode} C-{c_mode}",
                    file=sys.stderr,
                    flush=True,
                )
                reports.append(reading_report(minutes, m_mode, b_mode, c_mode))
    return reports


def label_collisions(minutes):
    """Season-crossing labels would make the published sort ambiguous."""
    rec_seasons = defaultdict(set)
    day_seasons = defaultdict(set)
    whale_seasons = defaultdict(set)
    for row in minutes:
        rec_seasons[row["recording"]].add(row["season"])
        day_seasons[row["day"]].add(row["season"])
        whale_seasons[(row["recording"], row["whale"])].add(row["season"])
    bad = []
    if any(len(seasons) > 1 for seasons in rec_seasons.values()):
        bad.append("recording")
    if any(len(seasons) > 1 for seasons in day_seasons.values()):
        bad.append("day")
    if any(len(seasons) > 1 for seasons in whale_seasons.values()):
        bad.append("whale")
    return bad


def cmd_count():
    minutes = load_minutes()
    collisions = label_collisions(minutes)
    if collisions:
        raise SystemExit(
            "label collision across seasons: " + ",".join(collisions)
        )
    reports = all_reports(minutes)
    path = HERE / "count.txt"
    matched = write_count(reports, path)
    print(path)
    for report in reports:
        print(
            f"{reading_name(report)} full {report['full_ok']} "
            f"near {report['near_ok']} test {report['test'][0]} "
            f"cut1200 {report['test1200'][0]}"
        )
    return minutes, reports, matched


def cmd_truth(reports=None):
    if reports is None:
        minutes = load_minutes()
        reports = all_reports(minutes)
    path = HERE / "truth.txt"
    chosen = write_truth(reports, PUBLISHED / "trial.txt", path)
    print(path)
    if chosen:
        for report, pick in chosen:
            print(f"geometry {reading_name(report)} chosen {pick}")
    return chosen


def row_signature(rows):
    return tuple(
        sorted(
            (
                r["season"],
                r["recording"],
                r["whale_t"],
                r["whale_c"],
                r["m"],
                round(r["cos"], 10),
                None if r["mean_range"] is None else round(r["mean_range"], 6),
            )
            for r in rows
        )
    )


def cmd_trial():
    minutes = load_minutes()
    collisions = label_collisions(minutes)
    if collisions:
        raise SystemExit(
            "label collision across seasons: " + ",".join(collisions)
        )
    reports = all_reports(minutes)
    matched = [r for r in reports if r["full_ok"]]
    if not matched:
        (HERE / "trial.txt").write_text(
            "near-follower-second trial\nrefused: no reading matches the full forecast totals\n"
        )
        print("refused: no reading matches the full forecast totals")
        return 2
    # Trial only on a reading that also matches the near known answers.
    ready = [r for r in matched if r["near_ok"]]
    if not ready:
        (HERE / "trial.txt").write_text(
            "near-follower-second trial\nrefused: full totals match but the near counts do not\n"
        )
        print("refused: near counts do not match")
        return 2
    chosen = write_truth(ready, PUBLISHED / "trial.txt", HERE / "truth.txt")
    # The plan says run both geometries when their near rows differ.
    # Identical near rows are one experiment; say so and run it once.
    exit_code = 0
    pieces = []
    seen = set()
    for report, pick in chosen:
        signature = row_signature(cut_rows(pool_rows(report["rows"], TEST_SEASONS), 1200))
        if signature in seen:
            pieces.append(
                f"same-rows {reading_name(report)} matches a geometry already run\n"
            )
            print(f"same-rows {reading_name(report)}", file=sys.stderr, flush=True)
            continue
        seen.add(signature)
        target = HERE / "trial.txt"
        if pick == "neither":
            # Plan: coverage is reported under both readings and the exact comparison fails.
            pieces.append(
                f"neither truth reading of {reading_name(report)} matches the published truths: "
                "both are run and the exact comparison has failed\n"
            )
            exit_code = 1
        for reading in (pick,) if pick in ("scaled", "plain") else ("scaled", "plain"):
            print(
                f"trial {reading_name(report)} truth {reading}",
                file=sys.stderr,
                flush=True,
            )
            run_trial(minutes, report, reading, target)
            pieces.append(target.read_text())
    if len(pieces) > 1:
        (HERE / "trial.txt").write_text("".join(pieces))
    print(HERE / "trial.txt")
    return exit_code


def main(argv):
    if len(argv) != 2 or argv[1] not in ("count", "truth", "trial", "compare"):
        print("usage: second.py count|truth|trial|compare", file=sys.stderr)
        return 2
    cmd = argv[1]
    if cmd == "count":
        _minutes, _reports, matched = cmd_count()
        return 0 if matched else 1
    if cmd == "truth":
        chosen = cmd_truth()
        return 0 if chosen and all(pick != "neither" for _report, pick in chosen) else 1
    if cmd == "trial":
        return cmd_trial()
    differ, compared, exact_bad = write_compare(HERE / "compare.txt")
    print(HERE / "compare.txt")
    if exact_bad or differ > CHANCE_ALLOWANCE or compared != STAT_PAIRS:
        print(
            f"FAILED: exact mismatches {exact_bad}, differ {differ} (allowance {CHANCE_ALLOWANCE}), "
            f"pairs {compared} of {STAT_PAIRS}",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
