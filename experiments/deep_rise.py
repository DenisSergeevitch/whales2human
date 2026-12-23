"""Does another voice's coda predict that a deep, non-rising tag wearer starts to rise?

Implements experiments/deep-rise-plan.md. Needs NumPy and SciPy:

    python -I experiments/deep_rise.py "$D" [--test] [--details]

The frozen primary result is scored on the 13 tags in TAGS. A post hoc
extension (added after review of PR #362) then reports the three tags
that were unavailable to the first run (061b, 085a, 114b) separately,
and the frozen decision rule applied to all 16 tags. A second post hoc
step (after the recount by @siriusfreak on PR #362) adds 097a, 114a and
115b, which also had no local S06 file at first scoring, and applies the
frozen rule to all 19 S06 10 Hz tags with S01 rows. That 19-tag run is
the full tag set the plan's rule now covers; the 13- and 16-tag results
stay printed as earlier versions.

D holds S01/, S19A/ and S06/ as listed in experiments/inputs.sha256.
All times are seconds on each tag's own clock. Indexes are floor(10 t).
"""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal, ROUND_FLOOR
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.ndimage import median_filter

FS = 10
STEP = 10                 # grid spacing, s
HIST = 120                # annotation window, s
CUE = 30                  # cue window, s
AHEAD = 600               # 60 s of samples
DEEP, RISE, STILL = 50.0, 10.0, -0.1
LAM = 1.0
TOL = Decimal("0.002")
# Coverage end: raw W02 suspected-release flags in file seconds (the values in
# experiments/dive.py, which stops 30 s before each flag), MINUS a further
# MARGIN = 30 s. The plan's wording "release flags minus 30 s (106a 30655, ...)"
# lists the raw flags. The literal alternative reading (listed values are already
# the cut, margin 0) is printed as a post hoc sensitivity.
MARGIN = 30
FLAGS = {"106a": 30655, "106b": 32175, "119a": 33470, "119b": 31620,
         "078a": 35600, "090b": 32485,    # W02 release flags, file seconds
         "061b": 26830, "085a": 34260, "114b": 23390}  # W02 flags (experiments/dive.py), post hoc tags
TAGS = ("106a", "106b", "119a", "119b", "078a", "078b", "078c",
        "090a", "090b", "091a", "091b", "100a", "100b")
EXCLUDED = {"133a": "clock dispute (#295)", "133b": "clock dispute (#295), 12.5 Hz",
            "134a": "12.5 Hz only (sw16_134aprh13.mat), not a 10 Hz tag"}
# Unavailable (HTTP 403) when the plan was frozen and first scored; now present and
# hash-checked. Reported separately as a post hoc extension, never in the frozen 13.
ADDED = ("061b", "085a", "114b")
# No local S06 file at first scoring either; added after the recount by @siriusfreak.
# No W02 release flag exists for these, so only the surface-float rule ends coverage.
ADDED2 = ("097a", "114a", "115b")
LATER = (date(2015, 4, 1), date(2015, 4, 10))
SEED = 20261220


def checked(root, name):
    manifest = Path(__file__).with_name("inputs.sha256")
    hashes = {p: s for s, p in (l.split() for l in manifest.read_text().splitlines())}
    path = root / name
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != hashes[name]:
            raise ValueError(f"Unexpected input: {name}")
    return path


def k(t):
    """Index of the last sample at or before t. Floor, never round."""
    return int((Decimal(t) * FS).to_integral_value(rounding=ROUND_FLOOR))


def tag_dates(root):
    """Plan's join: S19A Tag -> codaNUM2018 -> Date in S01 DominicaCodas.csv, the file at
    Project-CETI/sw-combinatoriality revision 7228c8eed2cc27ddd23b74c51aeccec9d762389e
    (data/DominicaCodas.csv, SHA-256 53dd44fb...6b45, checked via inputs.sha256)."""
    dc = {}
    with checked(root, "S01/DominicaCodas.csv").open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            d, m, y = r["Date"].strip().replace("-", "/").split("/")
            dc[r["codaNUM2018"]] = date(int(y), int(m), int(d))
    seen = defaultdict(set)
    with checked(root, "S19A/dswp-2014-2016-retagged-maor-2025.csv").open(
            encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if r["codaNUM2018"] in dc:
                seen[r["Tag"][2:]].add(dc[r["codaNUM2018"]])
    return {t: next(iter(v)) for t, v in seen.items() if len(v) == 1}


HEB_MONTHS = {"ינו": 1, "פבר": 2, "מרץ": 3, "אפר": 4, "מאי": 5, "יונ": 6,
              "יול": 7, "אוג": 8, "ספט": 9, "אוק": 10, "נוב": 11, "דצמ": 12}


def s19a_dates(root):
    """Post hoc cross-check (after review of PR #362): the S19A table's own Date column
    by tag. Months appear as numbers or as Hebrew abbreviations (e.g. 02-מרץ-2015)."""
    seen = defaultdict(set)
    with checked(root, "S19A/dswp-2014-2016-retagged-maor-2025.csv").open(
            encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            d, m, y = r["Date"].strip().split("-")
            m = int(m) if m.isdigit() else HEB_MONTHS[m.rstrip("׳'")[:3]]
            seen[r["Tag"][2:]].add(date(int(y), m, int(d)))
    return seen


def dialogues(root):
    rows = []
    with checked(root, "S01/sperm-whale-dialogues.csv").open(encoding="utf-8-sig", newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            n = int(r["nClicks"])
            gaps = [Decimal(r[f"ICI{j}"]) for j in range(1, n)]
            times = [Decimal(r["TsTo"])]
            for g in gaps:
                times.append(times[-1] + g)
            rows.append(dict(row=i, tag=r["REC"][2:6], role=int(r["Whale"]), n=n,
                             gaps=gaps, times=times, start=times[0], end=times[-1]))
    return rows


def flag_duplicates(rows, dates):
    """Role-1 rows equal in click count with every gap within 2 ms of a role-1 row
    on another tag of the same date. Both sides are flagged."""
    groups = defaultdict(list)
    for r in rows:
        if r["role"] == 1 and r["tag"] in dates:
            groups[(dates[r["tag"]], r["n"])].append(r)
    flagged = set()
    for g in groups.values():
        for x, y in combinations(g, 2):
            if x["tag"] != y["tag"] and all(abs(a - b) <= TOL for a, b in zip(x["gaps"], y["gaps"])):
                flagged.update((x["row"], y["row"]))
    return flagged


def conflicting(rows):
    """Rows with a click within 2 ms of a click of another row on the same tag."""
    out = set()
    by = defaultdict(list)
    for r in rows:
        by[r["tag"]].append(r)
    for g in by.values():
        clicks = sorted((t, r["row"]) for r in g for t in r["times"])
        for (a, ra), (b, rb) in zip(clicks, clicks[1:]):
            if ra != rb and b - a <= TOL:
                out.update((ra, rb))
    return out


def trailing_depth(p):
    p = np.asarray(p, float).copy()
    p[0] = p[1]
    depth = np.roll(median_filter(p, 5, mode="nearest"), 2)  # centre i-2 = samples i-4..i
    depth[:4] = np.nan
    return depth


def coverage_end(depth, name, margin=MARGIN):
    n = len(depth)
    end = n
    if name in FLAGS:
        end = min(end, FS * (FLAGS[name] - margin))
    if depth[-1] <= 10:
        j = n - 1
        while j > 0 and depth[j - 1] <= 10:
            j -= 1
        end = min(end, j)
    return end


def motion(depth, i):
    return depth[i], (depth[i] - depth[i - 300]) / 30, (depth[i] - depth[i - 100]) / 10


def select(tag, depth, end, rows, flagged, t_step=STEP, deep=DEEP, hist=HIST, still=STILL):
    """Every grid time on one tag with its reason or features. Uses only rows that
    have ended by t0, except that flagged rows block whenever they touch the window.
    still=None skips the rising check (descriptive use only)."""
    own = [r for r in rows if r["tag"] == tag]
    usable = [r for r in own if r["row"] not in flagged]
    bad = [r for r in own if r["row"] in flagged]
    out = []
    t = Decimal(0)
    last = Decimal(len(depth)) / FS
    while t < last:
        i = k(t)
        rec = dict(tag=tag, t0=t, i=i)
        d = depth[i] if i < len(depth) else np.nan
        if i < 304 or i + AHEAD >= end:
            rec["reason"] = "coverage"
        elif not np.isfinite(d) or d < deep:
            rec["reason"] = "shallow"
        else:
            _, v30, v10 = motion(depth, i)
            if still is not None and v30 < still:
                rec["reason"] = "rising"
            elif not any(t - hist < r["end"] <= t for r in usable):
                rec["reason"] = "no recent annotation"
            elif any(r["start"] <= t and r["end"] >= t - hist for r in bad):
                rec["reason"] = "duplicate"
            else:
                rec.update(reason=None, depth=d, v30=v30, v10=v10,
                           own=int(any(t - CUE < r["end"] <= t for r in usable if r["role"] == 1)))
        out.append(rec)
        t += t_step
    return out


def cue_of(t, ends, lo=CUE, hi=0):
    """1 if any end lies in (t - lo, t - hi]."""
    return int(any(t - lo < e <= t - hi for e in ends))


def rise(depth, i):
    return int(np.nanmin(depth[i + 1:i + AHEAD + 1]) <= depth[i] - RISE)


def fit(X, y, lam=LAM):
    """Penalized logistic regression; intercept in column 0 is not penalized."""
    w = np.zeros(X.shape[1])
    pen = np.full(X.shape[1], lam)
    pen[0] = 0
    for _ in range(200):
        p = 1 / (1 + np.exp(-X @ w))
        g = X.T @ (p - y) + pen * w
        H = (X * (p * (1 - p))[:, None]).T @ X + np.diag(pen)
        step = np.linalg.solve(H, g)
        w -= step
        if np.linalg.norm(step) < 1e-12:
            break
    return w


def design(cases, cols, mu=None, sd=None):
    Z = np.array([[c[x] for x in cols] for c in cases], float)
    if mu is None:
        mu, sd = Z.mean(0), Z.std(0)
        sd[sd == 0] = 1
    return np.c_[np.ones(len(Z)), (Z - mu) / sd], mu, sd


def lodo(cases, cols):
    """Held-out probability for each case, leaving one date out."""
    pred = np.zeros(len(cases))
    dates = sorted({c["date"] for c in cases})
    for d in dates:
        tr = [c for c in cases if c["date"] != d]
        te_idx = [j for j, c in enumerate(cases) if c["date"] == d]
        X, mu, sd = design(tr, cols)
        w = fit(X, np.array([c["rise"] for c in tr], float))
        Xt, _, _ = design([cases[j] for j in te_idx], cols, mu, sd)
        pred[te_idx] = 1 / (1 + np.exp(-Xt @ w))
    return pred


BASE = ("depth100", "v30", "v10", "own")


def score(cases, cue="cue", base_pred=None, quiet=False, label=""):
    y = np.array([c["rise"] for c in cases], float)
    pb = lodo(cases, BASE) if base_pred is None else base_pred
    pc = lodo(cases, BASE + (cue,))
    eb, ec = (pb - y) ** 2, (pc - y) ** 2
    dates = sorted({c["date"] for c in cases})
    per = {}
    for d in dates:
        idx = [j for j, c in enumerate(cases) if c["date"] == d]
        g = [cases[j] for j in idx]
        nc = sum(c[cue] for c in g)
        nr = sum(c["rise"] for c in g)
        ok = nc >= 5 and len(g) - nc >= 5 and 0 < nr < len(g)
        per[d] = dict(n=len(g), cue=nc, rise=nr, ok=ok,
                      gain=float(eb[idx].mean() - ec[idx].mean()),
                      rc=sum(c["rise"] for c in g if c[cue]),
                      rn=sum(c["rise"] for c in g if not c[cue]))
        # Post hoc (after review of PR #362): rise rate after the cue minus without it.
        per[d]["diff"] = (per[d]["rc"] / nc if nc else float("nan")) - \
            (per[d]["rn"] / (len(g) - nc) if len(g) > nc else float("nan"))
    sc = [d for d in dates if per[d]["ok"]]
    direction = float(np.mean([per[d]["diff"] for d in sc])) if sc else float("nan")
    eq = float(np.mean([per[d]["gain"] for d in sc])) if sc else float("nan")
    wins = sum(per[d]["gain"] > 0 for d in sc)
    pooled = float(eb.mean() - ec.mean())
    if not quiet:
        print(f"\n{label}: {len(cases)} cases, {len(dates)} dates, {len({c['tag'] for c in cases})} tags; "
              f"cue {sum(c[cue] for c in cases)}, rise {int(y.sum())}")
        print("  date        n   cue  rise  rise|cue  rise|none  scorable  gain")
        for d in dates:
            q = per[d]
            print(f"  {d}  {q['n']:4d} {q['cue']:4d} {q['rise']:4d}  {q['rc']:3d}/{q['cue']:<4d}  "
                  f"{q['rn']:3d}/{q['n'] - q['cue']:<4d}  {'yes' if q['ok'] else 'no ':3s}  {q['gain']:+.8f}")
        print(f"  scorable dates {len(sc)}; equal-date gain {eq:+.8f}; wins {wins}/{len(sc)}; "
              f"pooled gain {pooled:+.8f}; direction (rise|cue - rise|none) {direction:+.4f}")
    return dict(eq=eq, wins=wins, scorable=len(sc), pooled=pooled, per=per, pb=pb, direction=direction)


def gate(prim):
    """Frozen decision steps that need no rotation, plus a post hoc direction check.
    Returns a verdict, or None when the rotation null must decide.
    The plan predicts MORE rises after a coda, but the Brier gain rewards a cue that
    predicts in either direction. Post hoc (after review of PR #362): support also
    requires the equal-date mean of rise rate after the cue minus without it, over
    scorable dates, to be > 0. A positive gain in the opposite direction is refuted."""
    if prim["scorable"] < 3:
        return "evidence gap"
    if not (prim["eq"] > 0 and prim["wins"] * 2 > prim["scorable"]):
        return "refuted"
    if not prim["direction"] > 0:
        return "refuted (opposite direction)"
    return None


def build(root, verbose=True, tag_list=TAGS, margin=MARGIN):
    dates = tag_dates(root)
    rows = dialogues(root)
    flagged = flag_duplicates(rows, dates)
    conf = conflicting(rows)
    counts = Counter(r["tag"] for r in rows)
    if verbose:
        print(f"S01 rows {len(rows)} on {len(counts)} tags. Cross-view role-1 duplicates flagged: {len(flagged)}")
        alt = s19a_dates(root)
        scored = TAGS + ADDED + ADDED2
        agree = [t for t in scored if alt.get(t) == {dates[t]}]
        print(f"Dates: DominicaCodas.csv join on {len(scored)} scored tags; POST HOC cross-check, "
              f"S19A Date column gives one identical date on {len(agree)}/{len(scored)}"
              + ("" if len(agree) == len(scored) else f" (differs: {sorted(set(scored) - set(agree))})"))
        print("Excluded tags before scoring:")
        for t, why in EXCLUDED.items():
            print(f"  {t}: {counts.get(t, 0)} S01 rows, {why}")
        for t in ADDED + ADDED2:
            print(f"  {t}: {counts.get(t, 0)} S01 rows, no local S06 file at first scoring; "
                  "reported in the post hoc extensions below")
        other = sorted(set(counts) - set(TAGS) - set(EXCLUDED) - set(ADDED) - set(ADDED2))
        print(f"  other tags without an S06 10 Hz file: {', '.join(other) or 'none'} "
              f"({sum(counts[t] for t in other)} rows)")
    grid, tags = [], {}
    for tag in tag_list:
        year = dates[tag].year % 100
        m = loadmat(checked(root, f"S06/sw{year}_{tag}prh10.mat"), squeeze_me=True,
                    variable_names=["p", "fs"])
        if float(m["fs"]) != FS:
            raise ValueError(tag)
        depth = trailing_depth(m["p"])
        end = coverage_end(depth, tag, margin)
        recs = select(tag, depth, end, rows, flagged)
        own = [r for r in rows if r["tag"] == tag and r["row"] not in flagged]
        nonw = [r for r in own if r["role"] != 1]
        tags[tag] = dict(depth=depth, end=end, rows=[r for r in rows if r["tag"] == tag], ends=[r["end"] for r in nonw],
                         clean=[r["end"] for r in nonw if r["row"] not in conf],
                         first=min(r["start"] for r in own), last=max(r["end"] for r in own))
        for r in recs:
            r["date"] = dates[tag]
            if r["reason"] is None:
                r["depth100"] = r["depth"] / 100
                r["cue"] = cue_of(r["t0"], tags[tag]["ends"])
                r["lag"] = cue_of(r["t0"], tags[tag]["ends"], 90, 60)
                r["clean"] = cue_of(r["t0"], tags[tag]["clean"])
                r["rise"] = rise(depth, r["i"])
        grid += recs
    return grid, tags, flagged, dates


def state(v30):
    return "rising" if v30 < STILL else ("level" if v30 <= 0.3 else "descending")


def coda_states(tags, tag_list, flagged, label):
    """Post hoc audit (added after review of PR #362): the wearer's state at each
    actual annotated coda time, not at the 10 s grid. Unflagged rows of any role.
    The state is read at k(last click) and, separately, at k(first click); a time
    counts if 304 <= i < coverage end and depth >= 50 m. Descriptive only."""
    print(f"\nPOST HOC audit: wearer state at the annotated coda times themselves ({label})")
    print("  unflagged S01 rows, depth >= 50 m, state from v30 at k(time)")
    out = {}
    for which in ("end", "start"):
        c = Counter()
        for tag in tag_list:
            q = tags[tag]
            d = q["depth"]
            for r in q["rows"]:
                if r["row"] in flagged:
                    continue
                i = k(r[which])
                if i < 304 or i >= q["end"] or not np.isfinite(d[i]):
                    c["uncovered"] += 1
                elif d[i] < DEEP:
                    c["shallow"] += 1
                else:
                    s_ = state((d[i] - d[i - 300]) / 30)
                    c[s_] += 1
                    c[s_ + ("_other" if r["role"] != 1 else "_own")] += 1
        n = c["rising"] + c["level"] + c["descending"]
        print(f"  at {'last' if which == 'end' else 'first'} click: {n} deep codas: "
              f"rising {c['rising']} (other {c['rising_other']}, own {c['rising_own']}), "
              f"level {c['level']} (other {c['level_other']}, own {c['level_own']}), "
              f"descending {c['descending']} (other {c['descending_other']}, own {c['descending_own']}); "
              f"shallow {c['shallow']}, outside coverage {c['uncovered']}")
        out[which] = c
    return out


def describe(grid, tags, dates, rows_flagged):
    """Descriptive only, not part of the frozen decision."""
    print("\nState of the wearer at deep (>=50 m) grid times with recent annotation, rising check skipped")
    print("  (v30 < -0.1 rising; -0.1..0.3 level; > 0.3 descending; rise = climbs 10 m in 60 s)")
    print("  date        rising(rise)    level(rise)   descending(rise)  | cue: rising level descending")
    by = defaultdict(Counter)
    for tag in TAGS:
        q = tags[tag]
        for r in select(tag, q["depth"], q["end"], q["rows"], rows_flagged, still=None):
            if r["reason"] is None:
                s_ = state(r["v30"])
                c = by[dates[tag]]
                c[s_] += 1
                c[s_ + "r"] += rise(q["depth"], r["i"])
                c[s_ + "c"] += cue_of(r["t0"], q["ends"])
    tot = Counter()
    for d in sorted(by):
        c = by[d]
        tot.update(c)
        print(f"  {d}  {c['rising']:5d} ({c['risingr']:4d})   {c['level']:5d} ({c['levelr']:3d})   "
              f"{c['descending']:5d} ({c['descendingr']:3d})        |  {c['risingc']:5d} {c['levelc']:5d} {c['descendingc']:5d}")
    c = tot
    print(f"  all         {c['rising']:5d} ({c['risingr']:4d})   {c['level']:5d} ({c['levelr']:3d})   "
          f"{c['descending']:5d} ({c['descendingr']:3d})        |  {c['risingc']:5d} {c['levelc']:5d} {c['descendingc']:5d}")
    print("  (states at the 10 s grid times after each coda, not at the coda itself; see the audit below)")
    coda_states(tags, TAGS, rows_flagged, "frozen 13 tags")
    print("\nAll deep (>=50 m) covered grid times regardless of annotation, by state (rise count)")
    print("  These include stretches without annotation; they say nothing about silence.")
    by = defaultdict(Counter)
    for tag in TAGS:
        q = tags[tag]
        d = q["depth"]
        # On the main grid: t0 = 0, 10, 20 ... s, so i = 400, 500 ... (first i >= 304).
        # Earlier version started at i = 304 (30.4 s, 40.4 s ...), off the grid.
        first = -(-304 // (STEP * FS)) * STEP * FS
        for i in range(first, q["end"] - AHEAD, STEP * FS):
            if np.isfinite(d[i]) and d[i] >= DEEP:
                s_ = state((d[i] - d[i - 300]) / 30)
                by[dates[tag]][s_] += 1
                by[dates[tag]][s_ + "r"] += rise(d, i)
    tot = Counter()
    for dd in sorted(by):
        c = by[dd]
        tot.update(c)
        print(f"  {dd}  rising {c['rising']:5d} ({c['risingr']:4d})  level {c['level']:5d} ({c['levelr']:4d})  "
              f"descending {c['descending']:5d} ({c['descendingr']:4d})")
    c = tot
    print(f"  all         rising {c['rising']:5d} ({c['risingr']:4d})  level {c['level']:5d} ({c['levelr']:4d})  "
          f"descending {c['descending']:5d} ({c['descendingr']:4d})")
    print("\nSensitivity of the retained set (not frozen): depth floor x annotation window")
    for deep in (20, 30, 50):
        for hist in (120, 300):
            n = r_ = cu = dsc = 0
            for tag in TAGS:
                q = tags[tag]
                for r in select(tag, q["depth"], q["end"], q["rows"], rows_flagged, deep=deep, hist=hist):
                    if r["reason"] is None:
                        n += 1
                        r_ += rise(q["depth"], r["i"])
                        cu += cue_of(r["t0"], q["ends"])
                        dsc += r["v30"] > 0.3
            print(f"  depth >= {deep:2d} m, window {hist:3d} s: retained {n:4d}, descending {dsc:4d}, "
                  f"with cue {cu:4d}, rises {r_:3d}")
    # Same model on the broadest set, as an arithmetic cross-check for the checker only.
    sens = []
    for tag in TAGS:
        q = tags[tag]
        for r in select(tag, q["depth"], q["end"], q["rows"], rows_flagged, deep=20, hist=300):
            if r["reason"] is None:
                r.update(date=dates[tag], depth100=r["depth"] / 100, cue=cue_of(r["t0"], q["ends"]),
                         rise=rise(q["depth"], r["i"]))
                sens.append(r)
    s = score(sens, label="Model cross-check, depth >= 20 m, window 300 s (not frozen, no verdict)")
    for d, q in s["per"].items():
        print(f"  check {d} gain {q['gain']:+.12f}")


def rotate(cases, tags, rng):
    out = {}
    for tag, q in tags.items():
        span = q["last"] - q["first"]
        lo, hi = (600, float(span) - 600) if span > 1200 else (0, float(span))
        off = Decimal(str(round(rng.uniform(lo, hi), 3)))
        out[tag] = [q["first"] + (e - q["first"] + off) % span for e in q["ends"]]
    return [cue_of(c["t0"], out[c["tag"]]) for c in cases]


REASONS = ["coverage", "shallow", "rising", "no recent annotation", "duplicate", None]


def reason_table(grid, tag_list, dates):
    print("  tag   date        " + "  ".join(f"{(r or 'retained')[:10]:>10s}" for r in REASONS) + "   total")
    tot = Counter()
    for tag in tag_list:
        c = Counter(r["reason"] for r in grid if r["tag"] == tag)
        tot.update(c)
        print(f"  {tag}  {dates[tag]}  " + "  ".join(f"{c[r]:10d}" for r in REASONS) + f"  {sum(c.values()):6d}")
    print("  all               " + "  ".join(f"{tot[r]:10d}" for r in REASONS) + f"  {sum(tot.values()):6d}")
    assert sum(tot.values()) == len(grid)
    cases = [r for r in grid if r["reason"] is None]
    print(f"  reconciled: {len(grid)} grid times = {len(grid) - len(cases)} excluded + {len(cases)} retained")
    print(f"  blocked by cross-view duplicates: {tot['duplicate']} grid times "
          f"(would otherwise have passed every earlier check)")
    return cases


def decide(cases, tags, rotations, label):
    """The frozen decision rule from the plan."""
    prim = score(cases, label=label)
    print(f"  retained v30 range {min(c['v30'] for c in cases):+.2f} to {max(c['v30'] for c in cases):+.2f} m/s; "
          f"largest |per-date gain| {max(abs(q['gain']) for q in prim['per'].values()):.1e}")
    verdict = gate(prim)
    if verdict is not None:
        print(f"  rotations not run: {verdict} before the rotation step")
    else:
        rng = np.random.default_rng(SEED)
        null = []
        for _ in range(rotations):
            rc = rotate(cases, tags, rng)
            alt = [dict(c, rot=v) for c, v in zip(cases, rc)]
            null.append(score(alt, cue="rot", base_pred=prim["pb"], quiet=True)["eq"])
        null = np.array(null)
        q95 = float(np.nanpercentile(null, 95))
        pr = float((1 + np.sum(null >= prim["eq"])) / (1 + np.sum(np.isfinite(null))))
        print(f"  rotations: 95th percentile {q95:+.8f}; P(rotation >= observed) = {pr:.4f}")
        verdict = "supported" if prim["eq"] > q95 else "refuted"
    print(f"  VERDICT: {verdict}")
    return prim, verdict


def runs(times, step=STEP):
    """Group sorted grid times into runs of consecutive grid steps."""
    out = []
    for t in sorted(times):
        if out and t - out[-1][-1] == step:
            out[-1].append(t)
        else:
            out.append([t])
    return out


def extension(root, cases13, tags13, rotations, added=ADDED, total=16):
    """Post hoc (added after review of PR #362): tags that were unavailable at first
    scoring, reported separately, then the frozen rule on the enlarged tag set."""
    print("\n" + "=" * 78)
    print(f"POST HOC EXTENSION to {total} tags: tags", ", ".join(added))
    flags = [t for t in added if t in FLAGS]
    print("  Same frozen rules; coverage ends 30 s before the raw W02 release flags "
          f"({', '.join(f'{t} {FLAGS[t]}' for t in flags) or 'none for these tags'}) "
          "and at any final stretch at <= 10 m.")
    grid, tags, flagged, dates = build(root, verbose=False, tag_list=added)
    print("\nGrid times by tag and reason, added tags")
    cases = reason_table(grid, added, dates)
    for tag in added:
        print(f"  {tag} coverage end {tags[tag]['end'] / FS:.1f} s of {len(tags[tag]['depth']) / FS:.1f} s")
    print("\n  tag   date        retained  other-cue  level  level+cue  rises  rises|cue  rises|level")
    for tag in added:
        g = [c for c in cases if c["tag"] == tag]
        lv = [c for c in g if state(c["v30"]) == "level"]
        print(f"  {tag}  {dates[tag]}  {len(g):8d}  {sum(c['cue'] for c in g):9d}  {len(lv):5d}  "
              f"{sum(c['cue'] for c in lv):9d}  {sum(c['rise'] for c in g):5d}  "
              f"{sum(c['rise'] for c in g if c['cue']):9d}  {sum(c['rise'] for c in lv):11d}")
    lv = [c for c in cases if state(c["v30"]) == "level"]
    print(f"  level cases without a cue: {sum(1 - c['cue'] for c in lv)} of {len(lv)}")
    ups = [c for c in cases if c["rise"]]
    print(f"  rises: {len(ups)} on {len({c['date'] for c in ups})} date(s), "
          f"{len({c['tag'] for c in ups})} tag(s)")
    for tag in added:
        for run in runs([c["t0"] for c in ups if c["tag"] == tag]):
            near = [r["row"] for r in tags[tag]["rows"]
                    if r["role"] != 1 and run[0] - CUE < r["end"] <= run[-1]]
            print(f"    {tag} run {run[0]}-{run[-1]} s: {len(run)} grid times; "
                  f"other-voice S01 rows ending in the cue windows: {min(near)}-{max(near)}")
    print("  rise cases: tag t0 depth v30 v10 own cue state")
    for c in ups:
        print(f"    {c['tag']} {c['t0']} {c['depth']:.2f} {c['v30']:+.3f} {c['v10']:+.3f} "
              f"{c['own']} {c['cue']} {state(c['v30'])}")
    print(f"  retained v30 range on these tags "
          + (f"{min(c['v30'] for c in cases):+.2f} to {max(c['v30'] for c in cases):+.2f} m/s; "
             f"states {dict(Counter(state(c['v30']) for c in cases))}" if cases else "(none)"))
    coda_states(tags, added, flagged, "added tags")
    score(cases, label="Added tags alone (post hoc, no verdict)")
    print(f"\nFrozen decision rule on all {total} tags (post hoc scope)")
    prim, verdict = decide(cases13 + cases, {**tags13, **tags}, rotations,
                           label=f"All {total} tags (post hoc)")
    return cases13 + cases, {**tags13, **tags}, prim, verdict


def coverage_sensitivity(root, tag_list, label):
    """Post hoc (after review of PR #362): the literal reading of the plan's coverage
    wording, i.e. the listed flag values are already the cut (margin 0 s)."""
    grid, _, _, _ = build(root, verbose=False, tag_list=tag_list, margin=0)
    tot = Counter(r["reason"] for r in grid)
    cases = [r for r in grid if r["reason"] is None]
    s = score(cases, quiet=True)
    nc = sum(c["cue"] for c in cases)
    rc = sum(c["rise"] for c in cases if c["cue"])
    rn = sum(c["rise"] for c in cases if not c["cue"])
    v = gate(s)
    print(f"\nPOST HOC coverage-end sensitivity, literal reading (flag values are the cut, "
          f"margin 0 s), {label}:")
    print("  " + ", ".join(f"{r or 'retained'} {tot[r]}" for r in REASONS) + f"; total {len(grid)}")
    print(f"  retained {len(cases)}, cue {nc}, rises {rc}/{nc} after cue, {rn}/{len(cases) - nc} otherwise; "
          f"scorable dates {s['scorable']}; pre-rotation verdict {v or 'needs rotation null'}")


def main(root, details=False, rotations=999):
    grid, tags, flagged, dates = build(root)
    print("\nGrid times by tag and reason (frozen 13 tags)")
    cases = reason_table(grid, TAGS, dates)
    prim, verdict = decide(cases, tags, rotations, label="Primary (frozen, 13 tags)")
    describe(grid, tags, dates, rows_flagged=flagged)
    print("\nDrop one date from training and testing, refit")
    for d in sorted({c["date"] for c in cases}):
        s = score([c for c in cases if c["date"] != d], quiet=True)
        print(f"  without {d}: equal-date gain {s['eq']:+.8f}, wins {s['wins']}/{s['scorable']}, "
              f"pooled {s['pooled']:+.8f}")

    pos = [c for c in cases if c["cue"] and c["rise"]]
    print(f"\nAlready rising: {sum(c['v10'] < 0 for c in pos)}/{len(pos)} cue-followed rises had v10 < 0 at t0")
    score([c for c in cases if c["v10"] >= 0], label="Subset v10 >= 0")
    score(cases, cue="lag", label="Lagged cue (t0-90, t0-60]")
    score(cases, cue="clean", label="Conflict-free cue")
    score([c for c in cases if c["date"] not in LATER], label="Development dates only")
    score([c for c in cases if c["date"] in LATER], label="Later dates only (2015-04-01, 2015-04-10)")
    if details:
        print("\nDetails: tag t0 depth v30 v10 own cue rise")
        for c in cases:
            print(f"  {c['tag']} {c['t0']} {c['depth']:.3f} {c['v30']:+.4f} {c['v10']:+.4f} "
                  f"{c['own']} {c['cue']} {c['rise']}")
    coverage_sensitivity(root, TAGS, "frozen 13 tags")
    c16, t16, _, _ = extension(root, cases, tags, rotations)
    coverage_sensitivity(root, TAGS + ADDED, "all 16 tags (post hoc)")
    _, _, prim19, verdict19 = extension(root, c16, t16, rotations, added=ADDED2, total=19)
    coverage_sensitivity(root, TAGS + ADDED + ADDED2, "all 19 tags (post hoc)")
    print(f"\nSUMMARY: 13 tags (as first scored) {verdict}; 19 tags (every 10 Hz tag with a local "
          f"file and S01 rows) {verdict19}")
    return prim, verdict


def self_test():
    rng = np.random.default_rng(1)
    p = rng.uniform(40, 300, 2000)
    base = trailing_depth(p)
    for i in (310, 777, 1500, 1390):
        q = p.copy()
        q[i + 1:] = 1e6
        alt = trailing_depth(q)
        assert np.array_equal(base[:i + 1], alt[:i + 1], equal_nan=True), i
        assert motion(base, i) == motion(alt, i)
    assert k("12.39") == 123 and k("12.399999") == 123 and k(Decimal("0.05")) == 0

    def row(n, tag, role, start, gaps):
        times = [Decimal(start)]
        for g in gaps:
            times.append(times[-1] + Decimal(g))
        return dict(row=n, tag=tag, role=role, n=len(times), gaps=[Decimal(g) for g in gaps],
                    times=times, start=times[0], end=times[-1])
    depth = np.full(3000, 100.0)
    d = date(2015, 1, 1)
    a = row(1, "x", 2, "40.0", ["0.3", "0.3"])    # ends 40.6
    late = row(2, "x", 2, "50.9", ["0.3"])        # ends 51.2, after t0 = 51
    rec = [r for r in select("x", depth, 2990, [a, late], set()) if r["t0"] == 50][0]
    rec2 = [r for r in select("x", depth, 2990, [a], set()) if r["t0"] == 50][0]
    assert rec == rec2 and rec["reason"] is None, rec
    assert cue_of(Decimal(50), [a["end"]]) == 1 and cue_of(Decimal(50), [late["end"]]) == 0
    own_late = row(3, "x", 1, "49.9", ["0.2"])    # ends 50.1 > t0
    rec3 = [r for r in select("x", depth, 2990, [a, own_late], set()) if r["t0"] == 50][0]
    assert rec3["own"] == 0
    # Flagged rows block across window boundaries.
    early = row(4, "x", 1, "-80", ["10", "10"])   # spans -80..-60; t0 = 50 window starts -70
    straddle = row(5, "x", 1, "49.5", ["1.0"])    # starts inside, ends after t0
    for fl in (early, straddle):
        r = [r for r in select("x", depth, 2990, [a, fl], {fl["row"]}) if r["t0"] == 50][0]
        assert r["reason"] == "duplicate", (fl, r)
    # A flagged row alone does not count as recent annotation.
    r = [r for r in select("x", depth, 2990, [early], {early["row"]}) if r["t0"] == -50 + 100][0]
    assert r["reason"] == "no recent annotation"
    # Duplicate flagger: both sides, other tag only.
    rows = [row(10, "x", 1, "1", ["0.2", "0.3"]), row(11, "y", 1, "9", ["0.201", "0.299"]),
            row(12, "x", 1, "5", ["0.2", "0.3"]), row(13, "y", 2, "9", ["0.2", "0.3"])]
    f = flag_duplicates(rows, {"x": d, "y": d})
    assert f == {10, 11, 12}, f
    # The fit solves the penalized objective: gradient is zero.
    X = np.c_[np.ones(50), rng.normal(size=(50, 2))]
    y = (rng.uniform(size=50) < .4).astype(float)
    w = fit(X, y)
    pr = 1 / (1 + np.exp(-X @ w))
    g = X.T @ (pr - y) + np.r_[0, LAM, LAM] * w
    assert np.abs(g).max() < 1e-9
    # Post hoc direction gate: a cue that predicts FEWER rises must not be supported.
    # Three dates, 10 cue and 10 non-cue cases each, 0/10 vs 10/10 rises.
    syn = [dict(date=date(2015, 1, dd), tag="x", depth100=1.0, v30=0.0, v10=0.0, own=0,
                cue=int(j < 10), rise=int(j >= 10)) for dd in (1, 2, 3) for j in range(20)]
    s = score(syn, quiet=True)
    assert s["scorable"] == 3 and s["wins"] == 3 and abs(s["eq"] - 0.24562090) < 1e-7, s["eq"]
    assert s["direction"] == -1.0 and gate(s) == "refuted (opposite direction)"
    fwd = [dict(c, rise=1 - c["rise"]) for c in syn]   # same data, planned direction
    s = score(fwd, quiet=True)
    assert s["eq"] > 0 and s["direction"] == 1.0 and gate(s) is None
    print("self-test ok")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("root", type=Path)
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--details", action="store_true")
    ap.add_argument("--rotations", type=int, default=999)
    a = ap.parse_args()
    self_test()
    if not a.test:
        main(a.root, a.details, a.rotations)
