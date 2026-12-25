"""Independent check for paired-stay-plan.md (written from the plan text only).

Usage:  python -I experiments/paired_stay_check.py [--full-row-eligibility] [--cue-window-only] "$D"
        python -I experiments/paired_stay_check.py --test ["$D"]

--full-row-eligibility reproduces the first published version (PR #325 v1),
whose gap and conflicting-click checks also used clicks after the fifth.
The default (post hoc, after review) uses only clicks 1-5 and gaps 1-4.
--cue-window-only reproduces v1's duplicate block, which ignored a flagged cue
row starting before the excursion start.  By default a flagged cue is blocked.

D holds S01/, S19A/ and S06/ as listed (relative to D) in inputs.sha256.
Every file read is verified against that manifest first.

Implementation choices that differ deliberately from the obvious code path:
  * All S01/S19A times are parsed as exact decimals (decimal.Decimal) and
    k(t) = floor(10 t) is taken on the exact decimal value, so no float
    rounding can move an index.  Float floor is also computed and every
    disagreement is reported.
  * The trailing median is an explicit sliding window
    (numpy.lib.stride_tricks.sliding_window_view) over the five samples
    ending at i; no scipy median_filter.
  * Exact permutation distributions are built by a dynamic programme over
    the cases of a stratum (state = labels placed, correct so far), then a
    second DP (convolution of integer count vectors) over strata.  No
    binomial-coefficient formula is used.  Probabilities are exact
    Fractions, printed to 10 decimals.
Output lines EVENT, CASE and SUMMARY are machine-comparable.
"""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal, ROUND_FLOOR, ROUND_HALF_EVEN
from fractions import Fraction
from math import floor
from pathlib import Path

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

HERE = Path(__file__).resolve().parent
MS2 = Decimal("0.002")
TEN = Decimal(10)
FLAGS = {"106a": 30655, "106b": 32175, "119a": 33470, "119b": 31620,
         "078a": 35600, "090b": 32485}
DISPUTED = ("133a", "133b")
LATER = ("091a", "091b", "100a", "100b")
HORIZON, VISIT, WINDOW = 12000, 50, 12050


# ---------------------------------------------------------------- inputs
def manifest():
    out = {}
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        if line.strip():
            sha, name = line.split(maxsplit=1)
            out[name.strip()] = sha
    return out


def verified(root, name, sums, log):
    if name not in sums:
        raise SystemExit(f"{name} is not in inputs.sha256")
    h = hashlib.sha256()
    with (root / name).open("rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    if h.hexdigest() != sums[name]:
        raise SystemExit(f"SHA-256 mismatch for {name}")
    log.append(name)
    return root / name


def kfloor(t):
    """Exact floor(10 t) for a Decimal t."""
    return int((t * TEN).to_integral_value(rounding=ROUND_FLOOR))


class Row:
    __slots__ = ("row", "tag", "whale", "n", "gaps", "t1", "clicks")

    def __init__(self, row, rec):
        self.row = row
        self.tag = rec["REC"][2:6]
        self.whale = rec["Whale"]
        self.n = int(rec["nClicks"])
        self.gaps = tuple(Decimal(rec[f"ICI{j}"]) for j in range(1, self.n))
        self.t1 = Decimal(rec["TsTo"])
        c, acc = [self.t1], self.t1
        for g in self.gaps:
            acc += g
            c.append(acc)
        self.clicks = tuple(c)

    @property
    def t5(self):
        return self.clicks[4]

    @property
    def fast(self):
        return int(sum(self.gaps[:4]) < Decimal("0.5"))


def norm_date(s):
    d, m, y = s.strip().replace("-", "/").split("/")
    return f"{y}-{m}-{d}"


def tag_dates(root, sums, log):
    with verified(root, "S01/DominicaCodas.csv", sums, log).open(
            encoding="utf-8-sig", newline="") as fh:
        coda_date = {r["codaNUM2018"].strip(): r["Date"] for r in csv.DictReader(fh)}
    seen = defaultdict(Counter)
    with verified(root, "S19A/dswp-2014-2016-retagged-maor-2025.csv", sums, log).open(
            encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh):
            num = r["codaNUM2018"].strip()
            try:
                num = str(int(float(num)))
            except ValueError:
                continue
            if num in coda_date:
                seen[r["Tag"][2:]][norm_date(coda_date[num])] += 1
    dates = {}
    for tag, c in seen.items():
        if len(c) != 1:
            raise SystemExit(f"tag {tag} has several dates {dict(c)}")
        dates[tag] = next(iter(c))
    return dates


# ---------------------------------------------------------------- depth
def trailing_depth(p):
    """depth[i] = median(p[i-4..i]) after p[0]=p[1]; NaN for i<4."""
    p = np.array(p, dtype=float).reshape(-1)
    p[0] = p[1]
    depth = np.full(p.shape, np.nan)
    if p.size >= 5:
        windows = sliding_window_view(p, 5)          # windows[j] = p[j..j+4]
        depth[4:] = np.sort(windows, axis=1)[:, 2]    # median of 5 = 3rd order stat
    return depth


def descending(depth, t1):
    """Return (flag, ok) for (depth[k(t1-1)]-depth[k(t1-6)])/5 >= 0.9."""
    a, b = kfloor(t1 - 1), kfloor(t1 - 6)
    if b < 0 or a >= len(depth):
        return 0, False
    x, y = depth[a], depth[b]
    if not (np.isfinite(x) and np.isfinite(y)):
        return 0, False
    return int((x - y) / 5 >= 0.9), True


def descending_round(depth, t1f):
    a, b = round((t1f - 1) * 10), round((t1f - 6) * 10)
    if b < 0 or a >= len(depth) or not (np.isfinite(depth[a]) and np.isfinite(depth[b])):
        return 0
    return int((depth[a] - depth[b]) / 5 >= 0.9)


class Track:
    def __init__(self, tag, p):
        self.tag = tag
        self.depth = trailing_depth(p)
        d = self.depth
        n = len(d)
        L = n
        if tag in FLAGS:
            L = min(L, 10 * (FLAGS[tag] - 30))
        self.surface_start = None
        if n and d[-1] <= 10:
            deep = np.nonzero(~(d <= 10))[0]       # >10 or NaN
            s = int(deep[-1]) + 1 if deep.size else 0
            self.surface_start = s
            L = min(L, s)
        self.L = L
        shallow = d[:L] <= 10
        # visit starts: j with shallow[j..j+49] all true (explicit window sums)
        if L >= VISIT:
            cs = np.concatenate([[0], np.cumsum(shallow.astype(np.int64))])
            self.vstart = (cs[VISIT:] - cs[:-VISIT]) == VISIT   # length L-49
        else:
            self.vstart = np.zeros(0, bool)
        # maximal runs of shallow with length >= 50 -> (start, end_exclusive)
        runs, i = [], 0
        idx = np.flatnonzero(np.diff(np.concatenate([[0], shallow.astype(np.int8), [0]])))
        for s, e in zip(idx[0::2], idx[1::2]):
            if e - s >= VISIT:
                runs.append((int(s), int(e)))
        self.runs = runs

    def excursion(self, k):
        """(id, start index) of the excursion containing index k."""
        ex, start = 0, 0
        for s, e in self.runs:
            if e <= k:
                ex, start = ex + 1, e
            else:
                break
        return ex, start

    def window_status(self, k5):
        """'ok', 'shallow', 'coverage_t5', 'coverage_window'."""
        if k5 < 4 or k5 >= self.L:
            return "coverage_t5"
        v = self.depth[k5]
        if not (np.isfinite(v) and v > 10):
            return "shallow"
        if k5 + WINDOW - 1 >= self.L:
            return "coverage_window"
        return "ok"

    def away(self, k5):
        return int(not self.vstart[k5:k5 + HORIZON].any())


# ---------------------------------------------------------------- exact null
def stratum_dist(aways, F):
    """DP over cases: ways[c] = number of ways to place F fast labels so that
    c cases are correct (fast & away, or slow & not away)."""
    # state: dict (placed, correct) -> ways
    state = {(0, 0): 1}
    for a in aways:
        new = defaultdict(int)
        for (f, c), w in state.items():
            if f < F:                          # this case labelled fast
                new[(f + 1, c + (a == 1))] += w
            new[(f, c + (a == 0))] += w        # labelled slow
        state = new
    out = defaultdict(int)
    for (f, c), w in state.items():
        if f == F:
            out[c] += w
    return out


def exact_null(cases, key):
    groups = defaultdict(list)
    for c in cases:
        groups[key(c)].append(c)
    total = {0: 1}
    for g in groups.values():
        d = stratum_dist([c["away"] for c in g], sum(c["fast"] for c in g))
        new = defaultdict(int)
        for s, w in total.items():
            for t, v in d.items():
                new[s + t] += w * v
        total = new
    W = sum(total.values())
    obs = sum(c["fast"] == c["away"] for c in cases)
    exp = Fraction(sum(s * w for s, w in total.items()), W)
    p = Fraction(sum(w for s, w in total.items() if s >= obs), W)
    return obs, exp, p, W


def f10(x):
    return f"{float(x):.10f}"


def scores(cases, prefix, move_key, strat=True, tag_key="rectag"):
    out = []
    n = len(cases)
    sound = sum(c["fast"] == c["away"] for c in cases)
    move = sum(c[move_key] == c["away"] for c in cases)
    disc = [c for c in cases if c["fast"] != c[move_key]]
    sw = sum(c["fast"] == c["away"] for c in disc)
    out += [(f"{prefix}.n", n), (f"{prefix}.dates", len({c["date"] for c in cases})),
            (f"{prefix}.fast", sum(c["fast"] for c in cases)),
            (f"{prefix}.away", sum(c["away"] for c in cases)),
            (f"{prefix}.sound_correct", sound), (f"{prefix}.movement_correct", move),
            (f"{prefix}.discordant", len(disc)), (f"{prefix}.discordant_sound_wins", sw),
            (f"{prefix}.discordant_movement_wins", len(disc) - sw)]
    res = {"n": n, "dates": len({c["date"] for c in cases}), "sw": sw, "mw": len(disc) - sw}
    if n:
        o, e, p, W = exact_null(cases, lambda c: c[tag_key])
        out += [(f"{prefix}.withintag_expected", f10(e)), (f"{prefix}.withintag_p", f10(p)),
                (f"{prefix}.withintag_p_exact", f"{p.numerator}/{p.denominator}")]
        res["p_tag"] = p
        if strat:
            o, e, p, W = exact_null(cases, lambda c: (c[tag_key], c[move_key]))
            out += [(f"{prefix}.stratified_expected", f10(e)), (f"{prefix}.stratified_p", f10(p)),
                    (f"{prefix}.stratified_p_exact", f"{p.numerator}/{p.denominator}")]
            res["p_strat"] = p
    for name, v in out:
        print(f"SUMMARY,{name},{v}")
    return res


def conflicting_rows(bytag, tags, full_row=False):
    """Rows with a click (1-5 only unless full_row) within 2 ms of any click of
    another S01 row on the same tag.  Returns (set of rows, exact-2-ms pairs)."""
    import bisect
    conflict, eq2 = set(), 0
    for tag in tags:
        allc = sorted((t, r.row) for r in bytag[tag] for t in r.clicks)
        times = [t for t, _ in allc]
        for r in bytag[tag]:
            for t in (r.clicks if full_row else r.clicks[:5]):
                lo = bisect.bisect_left(times, t - MS2)
                hi = bisect.bisect_right(times, t + MS2)
                for j in range(lo, hi):
                    u, rr = allc[j]
                    if rr != r.row:
                        if abs(u - t) < MS2:
                            conflict.add(r.row)
                        elif abs(u - t) == MS2:
                            eq2 += 1
    return conflict, eq2


def blocked_on_rows(rowmap, tag, lo, hi, fl, cue=None):
    """A flagged row on `tag` starts in [lo, hi], or the cue row itself is
    flagged (whatever its start relative to lo; v1 omitted this: cue=None)."""
    if cue is not None and (tag, cue.row) in fl:
        return True
    return any(lo <= rowmap[rw].t1 <= hi for (tg, rw) in fl if tg == tag)


def gap_ok(r, full_row=False):
    return min(r.gaps if full_row else r.gaps[:4]) > 0


def select_events(caller_tags, tracks, bytag, conflict, dates, disp, block, full_row=False):
    """First eligible role-1 opening per excursion on each caller tag.
    block(tag, excursion_start_index, row) -> (blocked, blocked5, blocked1)."""
    floatdiff = [0]
    events = []
    for tag in caller_tags:
        tr = tracks[tag]
        cand = sorted((r for r in bytag[tag] if r.whale == "1" and r.n >= 5),
                      key=lambda r: (r.t1, r.row))
        taken = set()
        for r in cand:
            k5 = kfloor(r.t5)
            if floor(10 * float(r.t5)) != k5 or floor(10 * float(r.t1 - 1)) != kfloor(r.t1 - 1) \
                    or floor(10 * float(r.t1 - 6)) != kfloor(r.t1 - 6):
                floatdiff[0] += 1
            if not gap_ok(r, full_row):
                disp[(tag, r.row)] = "excluded: non-positive gap"
                continue
            if r.row in conflict:
                disp[(tag, r.row)] = "excluded: conflicting click"
                continue
            st = tr.window_status(k5)
            if st == "coverage_t5":
                disp[(tag, r.row)] = "excluded: t5 outside coverage"
                continue
            if st == "shallow":
                disp[(tag, r.row)] = "excluded: caller not deeper than 10 m at t5"
                continue
            if st == "coverage_window":
                disp[(tag, r.row)] = "excluded: coverage"
                continue
            ex, start = tr.excursion(k5)
            if ex in taken:
                disp[(tag, r.row)] = "excluded: not first in excursion"
                continue
            taken.add(ex)
            desc, dok = descending(tr.depth, r.t1)
            ev = {"tag": tag, "row": r.row, "r": r, "date": dates[tag], "fast": r.fast,
                  "descending": desc, "desc_ok": dok, "away": tr.away(k5), "k5": k5,
                  "exc": ex, "exc_start": start,
                  "desc_round": descending_round(tr.depth, float(r.t1)),
                  "rectag": tag}
            ev["blocked"], ev["blocked5"], ev["blocked1"] = block(tag, start, r)
            disp[(tag, r.row)] = "caller event" + (" (blocked duplicate on caller tag)" if ev["blocked"] else "")
            events.append(ev)
    return events, floatdiff[0]


# ---------------------------------------------------------------- main run
def run(root, full_row=False, cue_window_only=False):
    sums, log = manifest(), []
    print("Eligibility checks:", "full row (earlier version, v1)" if full_row
          else "clicks 1-5 / gaps 1-4 only (post hoc correction)")
    print("Duplicate block:", "cue only via window start (earlier version, v1)" if cue_window_only
          else "flagged cue row always blocked (correction)")
    dates = tag_dates(root, sums, log)
    with verified(root, "S01/sperm-whale-dialogues.csv", sums, log).open(
            encoding="utf-8-sig", newline="") as fh:
        rows = [Row(i, r) for i, r in enumerate(csv.DictReader(fh), start=2)]
    bytag = defaultdict(list)
    for r in rows:
        bytag[r.tag].append(r)

    # tags with a local, manifest-listed 10 Hz file; group by date
    files = {}
    for tag, date in dates.items():
        name = f"S06/sw{date[2:4]}_{tag}prh10.mat"
        if name in sums and (root / name).exists():
            files[tag] = name
    bydate = defaultdict(list)
    for tag in files:
        if tag not in DISPUTED:
            bydate[dates[tag]].append(tag)
    bydate = {d: sorted(t) for d, t in bydate.items() if len(t) >= 2}
    caller_tags = sorted(t for ts in bydate.values() for t in ts)
    print("Dates (from S19A Tag -> codaNUM2018 -> DominicaCodas Date):")
    for t in sorted(dates):
        print(f"  {t} {dates[t]} file={'yes' if t in files else 'no'}")
    print("Pair dates:", {d: t for d, t in sorted(bydate.items())})

    from scipy.io import loadmat
    tracks = {}
    for tag in caller_tags:
        m = loadmat(verified(root, files[tag], sums, log), squeeze_me=True,
                    variable_names=["p", "fs"])
        if float(m["fs"]) != 10:
            raise SystemExit(f"{tag}: fs={m['fs']}")
        p = np.asarray(m["p"], dtype=float).squeeze()
        if p.ndim != 1:
            raise SystemExit(f"{tag}: bad p shape")
        tracks[tag] = Track(tag, p)
        tr = tracks[tag]
        print(f"TRACK,{tag},samples={len(tr.depth)},coverage_end={tr.L},"
              f"final_surface_start={tr.surface_start},visit_runs={len(tr.runs)},"
              f"nonfinite_raw={int((~np.isfinite(p)).sum())}")
    print("Verified SHA-256:", ", ".join(log))

    # ---- clock offsets (all ordered pairs on a date)
    offsets, boundary = {}, Counter()
    for d, tags in sorted(bydate.items()):
        for i, a in enumerate(tags):
            for b in tags[i + 1:]:
                bins = defaultdict(list)
                A = [r for r in bytag[a] if r.n >= 5]
                B = [r for r in bytag[b] if r.n >= 5]
                for x in A:
                    for y in B:
                        if x.n != y.n:
                            continue
                        diffs = [abs(g - h) for g, h in zip(x.gaps[:4], y.gaps[:4])]
                        if any(q == MS2 for q in diffs):
                            boundary["link_gap_eq_2ms"] += 1
                        if all(q < MS2 for q in diffs):
                            dt = y.t1 - x.t1
                            if (dt * 2) % 2 == 1:
                                boundary["link_bin_half"] += 1
                            bins[int(dt.to_integral_value(rounding=ROUND_HALF_EVEN))].append(dt)
                total = sum(map(len, bins.values()))
                counts = sorted(((len(v), k) for k, v in bins.items()), reverse=True)
                ok = counts and counts[0][0] >= 5 and (len(counts) == 1 or counts[1][0] < counts[0][0])
                if ok:
                    k = counts[0][1]
                    v = sorted(bins[k])
                    med = v[len(v) // 2] if len(v) % 2 else (v[len(v) // 2 - 1] + v[len(v) // 2]) / 2
                    offsets[(a, b)], offsets[(b, a)] = med, -med
                    nb = {j: len(bins.get(k + j, [])) for j in (-2, -1, 1, 2)}
                    print(f"OFFSET,{a},{b},links={len(v)},bin={k},offset={med},"
                          f"all_links={total},neighbours={nb}")
                else:
                    print(f"OFFSET,{a},{b},none,all_links={total},top={counts[:3]}")
    print("Link boundary cases (exact 2 ms gap diff, half-second bin):", dict(boundary))

    # ---- conflicting clicks (any other S01 row on the same tag)
    conflict, eq2 = conflicting_rows(bytag, set(caller_tags) | set(DISPUTED), full_row)
    print("Click pairs exactly 2 ms apart (not counted as conflict):", eq2)

    # ---- cross-view duplicate flags (role-1 vs role-1, other tag, same date)
    def dup_flags(minclicks):
        fl, edge = set(), 0
        for d, tags in bydate.items():
            for i, a in enumerate(tags):
                for b in tags[i + 1:]:
                    for x in bytag[a]:
                        if x.whale != "1" or x.n < minclicks:
                            continue
                        for y in bytag[b]:
                            if y.whale != "1" or y.n != x.n:
                                continue
                            diffs = [abs(g - h) for g, h in zip(x.gaps, y.gaps)]
                            if all(q < MS2 for q in diffs):
                                fl.update(((a, x.row), (b, y.row)))
                            elif all(q <= MS2 for q in diffs):
                                edge += 1
        return fl, edge
    flags, edge = dup_flags(2)
    flags5, _ = dup_flags(5)
    flags1, _ = dup_flags(1)
    print(f"Duplicate-flagged role-1 rows: {len(flags)} (>=2 clicks, primary); "
          f">=5 clicks {len(flags5)}; incl. 1-click {len(flags1)}; exact-2ms edge pairs {edge}")
    flagged_rows = defaultdict(list)
    for tag, row in flags:
        flagged_rows[tag].append(next(r for r in bytag[tag] if r.row == row))

    def blocked_on(tag, lo, hi, fl):
        return blocked_on_rows(rowmap, tag, lo, hi, fl)
    rowmap = {r.row: r for r in rows}

    # ---- candidate rows and caller selection
    disp = {}
    print("\nCANDIDATE ROWS (role 1, >=5 clicks, caller tags):")
    for tag in DISPUTED:
        for r in bytag[tag]:
            if r.whale == "1" and r.n >= 5:
                disp[(tag, r.row)] = "excluded: clock disputed (133a/133b)"
    def block(tag, start, r):
        lo = Decimal(start) / TEN
        cue = None if cue_window_only else r
        return tuple(blocked_on_rows(rowmap, tag, lo, r.t5, f, cue) for f in (flags, flags5, flags1))

    events, floatdiff = select_events(caller_tags, tracks, bytag, conflict, dates, disp,
                                      block, full_row)
    tally = Counter(disp.values())
    for (tag, row), v in sorted(disp.items()):
        print(f"ROW,{tag},{row},{v}")
    print("Row dispositions:", dict(sorted(tally.items())))
    print(f"SUMMARY,candidate_rows,{len(disp)}")
    print(f"SUMMARY,candidate_rows_reconciled,{sum(tally.values()) == len(disp)}")
    for k, v in sorted(tally.items()):
        print(f"SUMMARY,disposition[{k}],{v}")
    print(f"SUMMARY,float_vs_decimal_floor_index_differences,{floatdiff}")

    print()
    for ev in events:
        print(f"EVENT,{ev['tag']},{ev['row']},{ev['date']},{ev['fast']},{ev['descending']},{ev['away']}")
    print(f"SUMMARY,caller_events,{len(events)}")
    print(f"SUMMARY,caller_events_blocked,{sum(e['blocked'] for e in events)}")
    print(f"SUMMARY,caller_events_desc_undefined,{sum(not e['desc_ok'] for e in events)}")
    print(f"SUMMARY,caller_events_desc_round_differs,{sum(e['descending'] != e['desc_round'] for e in events)}")

    # ---- recipient cases
    cases, cdisp = [], Counter()
    print()
    for ev in events:
        A, r = ev["tag"], ev["r"]
        for B in bydate[ev["date"]]:
            if B == A:
                continue
            base = {"callertag": A, "row": r.row, "rectag": B, "date": ev["date"],
                    "fast": ev["fast"], "caller_desc": ev["descending"]}
            if (A, B) not in offsets:
                base["disp"] = "no clock anchor"
                cases.append(base)
                continue
            off = offsets[(A, B)]
            t1b, t5b = r.t1 + off, r.t5 + off
            lo_b = Decimal(ev["exc_start"]) / TEN + off
            bl = ev["blocked"] or blocked_on(B, lo_b, t5b, flags)
            bl5 = ev["blocked5"] or blocked_on(B, lo_b, t5b, flags5)
            bl1 = ev["blocked1"] or blocked_on(B, lo_b, t5b, flags1)
            trb = tracks[B]
            k5b = kfloor(t5b)
            st = trb.window_status(k5b)
            base.update(blocked=bl, blocked5=bl5, blocked1=bl1)
            if st == "ok":
                base["away"] = trb.away(k5b)
                base["rec_desc"], base["rec_desc_ok"] = descending(trb.depth, t1b)
                base["rec_desc_round"] = descending_round(trb.depth, float(t1b))
            if bl:
                base["disp"] = "blocked duplicate"
            elif st in ("coverage_t5", "coverage_window"):
                base["disp"] = "recipient coverage"
            elif st == "shallow":
                base["disp"] = "recipient shallow at t5"
            else:
                base["disp"] = "scored"
            cases.append(base)
    for c in cases:
        cdisp[c["disp"]] += 1
        print(f"CASE,{c['callertag']},{c['row']},{c['rectag']},{c['fast']},"
              f"{c.get('rec_desc', '')},{c['caller_desc']},{c.get('away', '')},{c['disp']}")
    print("Case dispositions:", dict(cdisp))
    for k, v in sorted(cdisp.items()):
        print(f"SUMMARY,case_disposition[{k}],{v}")
    print(f"SUMMARY,cases_total,{len(cases)}")
    scored = [c for c in cases if c["disp"] == "scored"]
    would = [c for c in cases if c.get("blocked") and "away" in c]
    print(f"SUMMARY,cases_blocked_otherwise_scorable,{len(would)}")
    for tag in ("5", "1"):
        alt = sum(1 for c in cases if "away" in c and c.get("blocked" + tag) != c.get("blocked"))
        print(f"SUMMARY,cases_block_changes_if_flag_min_clicks_{'5' if tag == '5' else '1'},{alt}")
    print(f"SUMMARY,events_block_changes_if_flag_min_clicks_5,{sum(e['blocked5'] != e['blocked'] for e in events)}")
    print(f"SUMMARY,events_block_changes_if_flag_min_clicks_1,{sum(e['blocked1'] != e['blocked'] for e in events)}")
    print(f"SUMMARY,scored_rec_desc_undefined,{sum(not c['rec_desc_ok'] for c in scored)}")
    print(f"SUMMARY,scored_rec_desc_round_differs,{sum(c['rec_desc'] != c['rec_desc_round'] for c in scored)}")
    print(f"SUMMARY,scored_caller_desc_round_differs,"
          f"{sum(1 for c in scored for e in events if e['tag'] == c['callertag'] and e['row'] == c['row'] and e['descending'] != e['desc_round'])}")

    # ---- scores
    print("\nScores (primary: scored recipient cases)")
    main = scores(scored, "primary", "rec_desc")
    print("\nPer-date table: date,cases,fast,away,sound_correct,movement_correct")
    per = defaultdict(list)
    for c in scored:
        per[c["date"]].append(c)
    for d in sorted(per):
        g = per[d]
        line = (len(g), sum(c["fast"] for c in g), sum(c["away"] for c in g),
                sum(c["fast"] == c["away"] for c in g), sum(c["rec_desc"] == c["away"] for c in g))
        print(f"SUMMARY,date[{d}],{'/'.join(map(str, line))}")
    drop = None
    if per:
        mx = max(len(v) for v in per.values())
        top = [d for d in per if len(per[d]) == mx]
        drop = sorted(top)[0]
        print(f"SUMMARY,dominant_date,{drop}")
        print(f"SUMMARY,dominant_date_tie,{len(top) > 1}")
        dd = scores([c for c in scored if c["date"] != drop], "drop_dominant", "rec_desc")
    one = []
    for ev in events:
        mine = sorted((c for c in scored if c["callertag"] == ev["tag"] and c["row"] == ev["row"]),
                      key=lambda c: c["rectag"])
        if mine:
            one.append(mine[0])
    print()
    scores(one, "one_per_caller", "rec_desc")
    print("\nShared situation (reported only): caller descending as predictor on scored cases")
    print(f"SUMMARY,primary.caller_desc_correct,{sum(c['caller_desc'] == c['away'] for c in scored)}")

    # verdict
    a = main["n"] >= 10 and main["dates"] >= 2
    if not a:
        verdict = "evidence gap"
    else:
        b = main["p_strat"] <= Fraction(1, 20)
        c = main["sw"] > main["mw"]
        d = drop is not None and dd["n"] > 0 and dd.get("p_strat", 1) <= Fraction(1, 20) and dd["sw"] > dd["mw"]
        print(f"SUMMARY,criteria_abcd,{int(a)}{int(b)}{int(c)}{int(d)}")
        verdict = "support" if (b and c and d) else "fails"
    print(f"SUMMARY,verdict,{verdict}")

    # ---- positive control on later tags (caller events)
    print("\nPositive control: caller events on 091a,091b,100a,100b")
    pc = [e for e in events if e["tag"] in LATER and not e["blocked"]]
    pc_all = [e for e in events if e["tag"] in LATER]
    r1 = scores(pc, "control", "descending", strat=False, tag_key="tag")
    scores(pc_all, "control_incl_blocked", "descending", strat=False, tag_key="tag")
    if r1["n"] < 8:
        pv = "inconclusive"
    else:
        o, e, p, _ = exact_null(pc, lambda c: c["tag"])
        pv = "transfers" if (o > e and p <= Fraction(1, 20)) else "does not transfer"
    print(f"SUMMARY,control_verdict,{pv}")

    # ---- W02 reconstruction overlap (dev tags)
    w02 = set()
    with (HERE / "dive-events.csv").open(newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            w02.add((r["tag"][2:], int(r["dialogue_row"])))
    dev = [e for e in events if e["tag"] not in LATER]
    ov = sum((e["tag"], e["row"]) in w02 for e in dev)
    print(f"SUMMARY,dev_caller_events,{len(dev)}")
    print(f"SUMMARY,dev_overlap_with_W02_manifest,{ov}/{len(w02)}")


# ---------------------------------------------------------------- test
def selection_fixture():
    """Synthetic tag: 50 m for 30 min except a 10-s visit to 2 m at 300 s."""
    p = np.full(18000, 50.0)
    p[3000:3100] = 2.0
    tr = Track("tst1", p)

    def rec(t1, gaps, whale="1"):
        r = {"REC": "swtst1", "Whale": whale, "nClicks": str(len(gaps) + 1), "TsTo": t1}
        r.update({f"ICI{j}": g for j, g in enumerate(gaps, 1)})
        return r
    rows = [Row(2, rec("100", ["0.1"] * 5)), Row(3, rec("120", ["0.2"] * 4)),
            Row(4, rec("100.5005", ["0.3"], whale="2"))]   # hits click 6 of row 2
    bytag = {"tst1": rows}

    def run_sel(full_row, flags=frozenset(), rows=rows, cue_window_only=False):
        bytag = {"tst1": rows}
        conflict, _ = conflicting_rows(bytag, ["tst1"], full_row)
        rowmap = {r.row: r for r in rows}

        def block(tag, start, r):
            b = blocked_on_rows(rowmap, tag, Decimal(start) / TEN, r.t5, flags,
                                None if cue_window_only else r)
            return b, b, b
        ev, _ = select_events(["tst1"], {"tst1": tr}, bytag, conflict,
                              {"tst1": "2000-01-01"}, {}, block, full_row)
        return [e["row"] for e in ev if not e["blocked"]]

    def boundary(cue_window_only):
        # Visit (raw 2 m) at samples 3000-3099; trailing depth is <=10 m through
        # index 3101, so the excursion starts at 3102 (310.2 s). Row 5 starts at
        # 310.0 s; its fifth click (310.4 s) is deep. The row is flagged.
        cue = Row(5, rec("310.0", ["0.1"] * 4))
        assert tr.excursion(kfloor(cue.t5))[1] == 3102
        return run_sel(False, {("tst1", 5)}, [cue], cue_window_only)
    run_sel.boundary = boundary
    return run_sel


def selftest(root=None):
    rng = np.random.default_rng(1)
    fails = 0

    def check(p, tag):
        nonlocal fails
        n = len(p)
        for trial in range(200):
            i = int(rng.integers(60, n - 2))
            d0 = trailing_depth(p)
            t1 = Decimal(i) / TEN + 1 + Decimal(int(rng.integers(0, 10))) / 100  # k(t1-1)=i
            assert kfloor(t1 - 1) == i
            f0 = descending(d0, t1)
            q = p.copy()
            q[i + 1:] = rng.normal(0, 500, n - i - 1)
            d1 = trailing_depth(q)
            f1 = descending(d1, t1)
            same = (np.array_equal(d0[:i + 1], d1[:i + 1], equal_nan=True) and f0 == f1)
            if not same:
                fails += 1
        print(f"TEST,{tag},200 perturbations after cutoff index, failures so far {fails}")

    p = np.cumsum(rng.normal(0, 0.3, 5000)) + 50
    check(p, "synthetic")
    # sanity: trailing median equals naive median
    d = trailing_depth(p)
    q = p.copy(); q[0] = q[1]
    naive = np.array([np.median(q[i - 4:i + 1]) for i in range(4, 200)])
    assert np.allclose(d[4:200], naive) and np.isnan(d[:4]).all()
    # sanity: DP null equals brute-force enumeration on a tiny example
    from itertools import combinations
    aw = [1, 0, 1, 1, 0, 0, 1]
    dist = stratum_dist(aw, 3)
    brute = Counter()
    for fs in combinations(range(len(aw)), 3):
        brute[sum((i in fs) == (a == 1) for i, a in enumerate(aw))] += 1
    assert dict(dist) == dict(brute), (dist, brute)
    # cue-selection path: a role-2 click colliding only with click 6 of the
    # first opening must not hand the excursion to the later opening.
    first = selection_fixture()
    if first(False) != [2] or first(True) != [3]:
        fails += 1
    print(f"TEST,selection,click-6 collision ignored -> {first(False)}, v1 -> {first(True)}")
    if first.boundary(False) != [] or first.boundary(True) != [5]:
        fails += 1
    print(f"TEST,boundary,flagged cue crossing excursion start -> {first.boundary(False)}, "
          f"v1 -> {first.boundary(True)}")
    if root is not None:
        from scipy.io import loadmat
        sums, log = manifest(), []
        name = "S06/sw15_091aprh10.mat"
        m = loadmat(verified(root, name, sums, log), squeeze_me=True, variable_names=["p"])
        check(np.asarray(m["p"], float)[:20000].copy(), "sw15_091a(first 20000)")
    print("TEST", "PASS" if fails == 0 else "FAIL")
    return fails == 0


if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] == "--test":
        ok = selftest(Path(args[1]) if len(args) > 1 else None)
        sys.exit(0 if ok else 1)
    full_row = "--full-row-eligibility" in args
    cue_window_only = "--cue-window-only" in args
    args = [a for a in args if a not in ("--full-row-eligibility", "--cue-window-only")]
    if len(args) != 1:
        sys.exit(__doc__)
    run(Path(args[0]), full_row, cue_window_only)
