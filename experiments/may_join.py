"""Transfer check: do non-wearer codas start in the first second after a
tag wearer's coda onset more often than rotation predicts, on the May
2018 S04 worksheets?

Plan: experiments/may-join-plan.md (frozen before scoring).

Usage (from the repository root):
    python -I experiments/may_join.py "$D" [--details] [--selftest]

D holds S04/*.xls (27 launch worksheets) and
S19A/dswp-2014-2016-retagged-maor-2025.csv (date-convention check only).
Needs xlrd==2.0.2. Everything else is the standard library.
"""
import argparse
import csv
import datetime
import hashlib
import random
import sys
from decimal import Decimal
from fractions import Fraction as F
from pathlib import Path

WINDOW = F(1)
MS = F(1, 1000)
SHARED_TOL = MS              # 1 ms, shared-click screen
GAP_TOL = 2 * MS             # 2 ms, duplicate and echo screens
SHIFTS = (-5, -4, -3, -2, 2, 3, 4, 5)
PLANT_RATIO = F(178, 100)
POWER_DRAWS = 2000
SEED = 20261221
IPI_TOL = Decimal("0.10")
# POST HOC (review of #493): sheets that earlier S04 tracks (#11, #42,
# #108, third-click-transfer-plan.md) omit for uncertain assignments.
# Not excluded by the frozen plan, so only a sensitivity here.
DISPUTED = ("sw140b_Coda_27", "sw143a_Coda_8")
HEBREW_MONTHS = {"ינואר": 1, "פברואר": 2, "מרץ": 3, "אפריל": 4, "מאי": 5,
                 "יוני": 6, "יולי": 7, "אוגוסט": 8, "ספטמבר": 9,
                 "אוקטובר": 10, "נובמבר": 11, "דצמבר": 12}


# ---------------------------------------------------------------- input

def tag_date(tag, year):
    """Day-of-year naming: sw140a -> day 140 of `year`."""
    return datetime.date(year, 1, 1) + datetime.timedelta(int(tag[2:5]) - 1)


def check_date_convention(s19a):
    """Every S19A tag's Date must equal its day-of-year name."""
    seen = {}
    with open(s19a, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            d, m, y = r["Date"].split("-")
            m = int(m) if m.isdigit() else HEBREW_MONTHS[m]
            date = datetime.date(int(y), m, int(d))
            seen.setdefault(r["Tag"], set()).add(date)
    for tag, dates in seen.items():
        if dates != {tag_date(tag, next(iter(dates)).year)}:
            raise SystemExit(f"date convention fails on {tag}: {dates}")
    return len(seen)


def _manifest(name, prefix=""):
    """(sha, relative path) of every S04 worksheet in a checksum file."""
    out = []
    for line in Path(__file__).with_name(name).read_text().splitlines():
        sha, rel = line.split()
        rel = prefix + rel
        if rel.startswith("S04/") and rel.endswith(".xls"):
            out.append((sha, rel))
    return out


def load_s04(root, screen_only=False):
    """Scored sheets come from inputs.sha256. With screen_only=True, load
    instead the omitted same-day views (sw140b 19, 21, 26) under their
    existing sensor-shape.sha256 checksums. They are used only by the
    cross-view wearer-credit screen, never scored (implementation
    correction after review: the duplicate rule must see every view)."""
    import xlrd
    sheets = {}
    root = Path(root)
    scored = _manifest("inputs.sha256")
    if screen_only:
        have = {rel for _, rel in scored}
        todo = [x for x in _manifest("sensor-shape.sha256", "S04/")
                if x[1] not in have]
    else:
        todo = scored
    for sha, name in todo:
        path = root / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
            raise SystemExit(f"checksum mismatch: {name}")
        sh = xlrd.open_workbook(str(path)).sheet_by_index(0)
        stem = path.stem
        tag = stem.split("_")[0]
        rows = []
        for j in range(1, sh.nrows):
            v = sh.row_values(j)
            times = [F(t) for t in v[4:] if t != ""]
            rows.append({"line": j + 1, "size": v[0], "focal": v[1],
                         "ipi": v[3], "times": times})
        sheets[stem] = {"tag": tag, "date": tag_date(tag, 2018).isoformat(),
                        "rows": rows}
    return sheets


# ------------------------------------------------------- interval tools

def union(intervals):
    """Union of half-open (a, b] intervals, sorted and merged."""
    out = []
    for a, b in sorted(i for i in intervals if i[1] > i[0]):
        if out and a <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], b))
        else:
            out.append((a, b))
    return out


def subtract(base, cut):
    out = []
    cut = union(cut)
    for a, b in base:
        pieces = [(a, b)]
        for c, d in cut:
            nxt = []
            for x, y in pieces:
                if d <= x or c >= y:
                    nxt.append((x, y))
                    continue
                if c > x:
                    nxt.append((x, c))
                if d < y:
                    nxt.append((d, y))
            pieces = nxt
        out.extend(pieces)
    return union(out)


def clip_to(intervals, lo, hi):
    return [(max(a, lo), min(b, hi)) for a, b in intervals
            if min(b, hi) > max(a, lo)]


def measure(intervals):
    return sum((b - a for a, b in intervals), F(0))


def inside(x, intervals):
    return any(a < x <= b for a, b in intervals)


# ------------------------------------------------------------ selection

def gaps(times):
    return [b - a for a, b in zip(times, times[1:])]


def same_coda(t1, t2):
    if len(t1) != len(t2):
        return False
    return all(abs(a - b) <= GAP_TOL for a, b in zip(gaps(t1), gaps(t2)))


def screen_views(sheets):
    """Wearer rows of screening-only views (valid rows only)."""
    views = {}
    for stem in sorted(sheets):
        s = sheets[stem]
        views[stem] = {"tag": s["tag"], "date": s["date"],
                       "wearer": [dict(r, times=sorted(r["times"]), flag=False)
                                  for r in s["rows"]
                                  if r["focal"] == 1 and r["size"] == len(r["times"])
                                  and len(r["times"]) >= 2]}
    return views


def select(sheets, screen=None):
    """Apply sheet, row and screen rules. Returns per-clip records and an
    accounting dict. Uses only the annotations; no outcome counts.
    `screen` holds screening-only views (from screen_views): their wearer
    rows can flag scored wearer rows but are never scored themselves."""
    acc = {"sheets": len(sheets), "sheet_no_roles": 0, "rows_total": 0,
           "rows_in_no_role_sheets": 0, "rows_size_mismatch": 0,
           "wearer_rows": 0, "wearer_flagged": 0, "other_rows": 0,
           "other_shared": 0, "other_echo": 0, "other_kept": 0}
    clips = {}
    for stem in sorted(sheets):
        s = sheets[stem]
        rows = s["rows"]
        acc["rows_total"] += len(rows)
        if not all(r["focal"] in (0, 1) and r["focal"] != "" for r in rows):
            acc["sheet_no_roles"] += 1
            acc["rows_in_no_role_sheets"] += len(rows)
            continue
        all_times = [t for r in rows for t in r["times"]]
        good = []
        for r in rows:
            n = r["size"]
            if n != len(r["times"]) or len(r["times"]) < 2:
                acc["rows_size_mismatch"] += 1
                continue
            good.append(dict(r, times=sorted(r["times"])))
        good.sort(key=lambda r: (r["times"][0], r["line"]))
        clips[stem] = {"tag": s["tag"], "date": s["date"],
                       "S0": min(all_times), "S1": max(all_times),
                       "wearer": [r for r in good if r["focal"] == 1],
                       "other_all": [r for r in good if r["focal"] == 0]}
    # cross-view duplicate flags among wearer rows, same date, other tag
    for c in clips.values():
        for r in c["wearer"]:
            r["flag"] = False
    stems = sorted(clips)
    for i, a in enumerate(stems):
        for b in stems[i + 1:]:
            ca, cb = clips[a], clips[b]
            if ca["date"] != cb["date"] or ca["tag"] == cb["tag"]:
                continue
            for ra in ca["wearer"]:
                for rb in cb["wearer"]:
                    if same_coda(ra["times"], rb["times"]):
                        ra["flag"] = rb["flag"] = True
    acc["screen_views"] = len(screen or {})
    acc["screen_view_wearer_rows"] = sum(len(v["wearer"]) for v in (screen or {}).values())
    acc["wearer_flagged_by_screen_views"] = 0
    for v in (screen or {}).values():
        for c in clips.values():
            if c["date"] != v["date"] or c["tag"] == v["tag"]:
                continue
            for ra in c["wearer"]:
                for rb in v["wearer"]:
                    if same_coda(ra["times"], rb["times"]):
                        acc["wearer_flagged_by_screen_views"] += not ra["flag"]
                        ra["flag"] = rb["flag"] = True
    # non-wearer screens
    for c in clips.values():
        acc["wearer_rows"] += len(c["wearer"])
        acc["wearer_flagged"] += sum(r["flag"] for r in c["wearer"])
        wclicks = [t for w in c["wearer"] for t in w["times"]]
        kept = []
        for r in c["other_all"]:
            acc["other_rows"] += 1
            shared = any(sum(1 for t in r["times"]
                             if any(abs(t - u) <= SHARED_TOL for u in w["times"])) >= 2
                         for w in c["wearer"])
            first = any(abs(r["times"][0] - u) <= SHARED_TOL for u in wclicks)
            if shared or first:
                r["screen"] = "shared"
                acc["other_shared"] += 1
                continue
            echo = any(same_coda(r["times"], w["times"])
                       and 0 < r["times"][0] - w["times"][0] <= WINDOW
                       for w in c["wearer"])
            if echo:
                r["screen"] = "echo"
                acc["other_echo"] += 1
                continue
            r["screen"] = ""
            kept.append(r)
            acc["other_kept"] += 1
        c["other"] = kept
    return clips, acc


def reconcile(acc):
    rows_ok = (acc["rows_in_no_role_sheets"] + acc["rows_size_mismatch"]
               + acc["wearer_rows"] + acc["other_rows"]) == acc["rows_total"]
    other_ok = (acc["other_shared"] + acc["other_echo"]
                + acc["other_kept"]) == acc["other_rows"]
    return rows_ok and other_ok


# ---------------------------------------------------------------- score

def covered(clip, w):
    """POST HOC: every placebo window of this cue lies inside the span."""
    s = w["times"][0]
    return s + min(SHIFTS) >= clip["S0"] and s + max(SHIFTS) + WINDOW <= clip["S1"]


def windows(clip, shift=F(0), kind="onset", matched=False):
    """W for a clip: union of unblocked windows minus blocked ones,
    truncated to the span. kind='inside' uses (onset, last click].
    matched=True (post hoc) keeps only unblocked cues whose shifted
    windows are all fully covered; blocked windows still block."""
    S0, S1 = clip["S0"], clip["S1"]
    good, bad = [], []
    for w in clip["wearer"]:
        s = w["times"][0] + shift
        e = s + WINDOW if kind == "onset" else w["times"][-1] + shift
        if w["flag"]:
            bad.append((s, e))
        elif not matched or covered(clip, w):
            good.append((s, e))
    # Lower edge: no onset precedes S0, so only S1 truncates. Clipping
    # at S0 with half-open (a, b] would drop an onset lying exactly at S0
    # from shifted placebo windows (bug found by the independent check).
    return clip_to(subtract(union(good), bad), S0 - 2 * max(SHIFTS) - WINDOW, S1)


def clip_distribution(onsets, W, S0, L):
    """Exact distribution of the in-window count when all onsets are
    rotated by u ~ U[0, L) on the circle. Event sweep over u."""
    if not onsets or not W:
        return {0: F(1)}
    events = {}
    def add(u, d):
        events[u] = events.get(u, 0) + d
    base = 0
    for x in onsets:
        p = x - S0
        for a, b in W:
            lo, hi = (a - S0 - p) % L, (b - S0 - p) % L
            # u in (lo, hi] puts the onset in (a, b]; wraps if hi < lo
            if hi > lo:
                add(lo, 1); add(hi, -1)
            else:
                base += 1  # inside at u = 0 side of the wrap
                add(hi, -1); add(lo, 1)
    dist, cur, prev = {}, base, F(0)
    for u in sorted(events):
        if u > prev:
            dist[cur] = dist.get(cur, F(0)) + (u - prev) / L
        cur += events[u]
        prev = u
    if L > prev:
        dist[cur] = dist.get(cur, F(0)) + (L - prev) / L
    return dist


def convolve(d1, d2):
    out = {}
    for a, p in d1.items():
        for b, q in d2.items():
            out[a + b] = out.get(a + b, F(0)) + p * q
    return out


def score(clips, only=None, ipi_screen=False, kind="onset"):
    """Pooled O, E, exact p for the selected clips."""
    O, E, total = 0, F(0), {0: F(1)}
    informative = 0
    per = []
    for stem in sorted(clips):
        c = clips[stem]
        if only is not None and not only(c):
            continue
        others = c["other"]
        if ipi_screen:
            ipis = sorted(Decimal(repr(w["ipi"])).quantize(Decimal("0.01"))
                          for w in c["wearer"])
            if ipis:
                k = len(ipis)
                med = (ipis[(k - 1) // 2] + ipis[k // 2]) / 2
                others = [r for r in others
                          if abs(Decimal(repr(r["ipi"])).quantize(Decimal("0.01"))
                                 - med) > IPI_TOL]
        W = windows(c, kind=kind)
        L = c["S1"] - c["S0"]
        onsets = [r["times"][0] for r in others]
        o = sum(inside(x, W) for x in onsets)
        e = len(onsets) * measure(W) / L
        if onsets and W:
            informative += 1
            total = convolve(total, clip_distribution(onsets, W, c["S0"], L))
        O += o
        E += e
        per.append((stem, c["tag"], c["date"], len(c["wearer"]),
                    sum(w["flag"] for w in c["wearer"]), len(onsets),
                    measure(W), L, o, e))
    if informative == 0:
        pu = pl = None
    else:
        pu = sum((p for t, p in total.items() if t >= O), F(0))
        pl = sum((p for t, p in total.items() if t <= O), F(0))
    return {"O": O, "E": E, "R": (F(O) / E) if E else None,
            "p_upper": pu, "p_lower": pl, "per": per, "null": total,
            "informative": informative}


def placebo(clips):
    counts = []
    for d in SHIFTS:
        o = 0
        for c in clips.values():
            W = windows(c, shift=F(d))
            o += sum(inside(r["times"][0], W) for r in c["other"])
        counts.append(o)
    return counts, F(sum(counts), len(counts))


def matched_placebo(clips):
    """POST HOC (review of #493): placebo on a matched, fully covered cue
    set. Only unblocked cues whose windows at every shift lie inside
    [S0, S1] are used, both for the real count and for every shift, so
    each shifted window set has exactly the exposure of the real one
    (checked). Unavailable coverage is never counted as zero."""
    real, counts, cues, E = 0, [0] * len(SHIFTS), 0, F(0)
    for c in clips.values():
        W0 = windows(c, matched=True)
        cues += sum(1 for w in c["wearer"] if not w["flag"] and covered(c, w))
        on = [r["times"][0] for r in c["other"]]
        real += sum(inside(x, W0) for x in on)
        E += len(on) * measure(W0) / (c["S1"] - c["S0"])
        for i, d in enumerate(SHIFTS):
            Wd = windows(c, shift=F(d), matched=True)
            assert measure(Wd) == measure(W0), "exposure not matched"
            counts[i] += sum(inside(x, Wd) for x in on)
    el = F(sum(counts), len(counts))
    return {"cues": cues, "O": real, "E": E, "counts": counts, "e_local": el,
            "r_local": F(real) / el if el else None}


def float_distribution(on, Wl, L):
    """clip_distribution in floats, for planted streams (positions relative
    to S0, windows relative to S0). Same event sweep."""
    events = {}
    base = 0
    for p in on:
        for a, b in Wl:
            lo, hi = (a - p) % L, (b - p) % L
            if hi > lo:
                events[lo] = events.get(lo, 0) + 1
                events[hi] = events.get(hi, 0) - 1
            else:
                base += 1
                events[hi] = events.get(hi, 0) - 1
                events[lo] = events.get(lo, 0) + 1
    dist = [0.0] * (len(on) + 1)
    cur, prev = base, 0.0
    for u in sorted(events):
        if u > prev:
            dist[cur] += (u - prev) / L
        cur += events[u]
        prev = u
    if L > prev:
        dist[cur] += (L - prev) / L
    return dist


def power(clips, res, draws=POWER_DRAWS, seed=SEED):
    """P(p_upper <= 0.05) under the planted ratio. Each draw builds the
    planted onset positions and applies the actual rotation test to them:
    the null is recomputed for every draw (review correction; the first
    version reused the observed stream's null). Counts use the same random
    stream as before; planted positions use a second stream (seed + 1)."""
    if res["p_upper"] is None:
        return None
    rng = random.Random(seed)
    rng_pos = random.Random(seed + 1)
    prepared = []
    for stem in sorted(clips):
        c = clips[stem]
        W = windows(c)
        L = c["S1"] - c["S0"]
        on = [float(r["times"][0] - c["S0"]) for r in c["other"]]
        if not on or not W:
            continue
        mw = measure(W)
        q = min(1.0, float((PLANT_RATIO - 1) * mw / (L - mw)))
        Wl = [(float(a - c["S0"]), float(b - c["S0"])) for a, b in W]
        prepared.append((on, Wl, float(L), q, float(mw)))
    hits = 0
    for _ in range(draws):
        t = 0
        total = [1.0]
        for on, Wl, L, q, mw in prepared:
            u = rng.random() * L
            planted = []
            for p in on:
                y = (p + u) % L
                if any(a < y <= b for a, b in Wl):
                    t += 1
                elif rng.random() < q:
                    t += 1
                    v = rng_pos.random() * mw
                    for a, b in Wl:
                        if v < b - a:
                            y = b - v      # in (a, b]
                            break
                        v -= b - a
                    else:
                        y = Wl[-1][1]
                planted.append(y)
            d = float_distribution(planted, Wl, L)
            new = [0.0] * (len(total) + len(d) - 1)
            for i, x in enumerate(total):
                if x:
                    for j, z in enumerate(d):
                        if z:
                            new[i + j] += x * z
            total = new
        if sum(total[t:]) <= 0.05:
            hits += 1
    return hits / draws


def planted_counts(clips, ratio, draws=POWER_DRAWS, seed=SEED):
    """POST HOC: totals T under a planted ratio (same planting as power)."""
    rng = random.Random(seed)
    prepared = []
    for stem in sorted(clips):
        c = clips[stem]
        W = windows(c)
        L = c["S1"] - c["S0"]
        on = [float(r["times"][0] - c["S0"]) for r in c["other"]]
        if not on or not W:
            continue
        mw = measure(W)
        q = min(1.0, float((ratio - 1) * mw / (L - mw)))
        Wl = [(float(a - c["S0"]), float(b - c["S0"])) for a, b in W]
        prepared.append((on, Wl, float(L), q))
    out = []
    for _ in range(draws):
        t = 0
        for on, Wl, L, q in prepared:
            u = rng.random() * L
            for p in on:
                y = (p + u) % L
                if any(a < y <= b for a, b in Wl) or rng.random() < q:
                    t += 1
        out.append(t)
    return out


def brief(label, out):
    res, dd = out["res"], out["drop_dom"]
    print(f"  {label}: cases {out['acc']['wearer_rows'] - out['acc']['wearer_flagged']} "
          f"used, N {out['acc']['other_kept']}; pooled O {res['O']} E {fmt(res['E'])} "
          f"R {fmt(res['R'], 3)} p_upper {fmt(res['p_upper'])} p_lower {fmt(res['p_lower'])}")
    print("    by date " + "; ".join(f"{d} R {fmt(r, 3)}" for d, r in sorted(out["by_date"].items()))
          + f"; without {out['dom']} R {fmt(dd['R'], 3)} p_upper {fmt(dd['p_upper'])}")
    print(f"    placebo {out['placebo']} R_local {fmt(out['r_local'], 3)}; "
          f"power {fmt(out['power'], 3)}; frozen gates would give: {out['verdict']}")


def without_disputed(sheets, screen, do_power=True):
    """POST HOC sensitivity: drop the DISPUTED sheets from scoring. They
    stay available to the wearer-credit screen, like the omitted views."""
    kept = {k: v for k, v in sheets.items() if k not in DISPUTED}
    extra = screen_views({k: v for k, v in sheets.items() if k in DISPUTED})
    return analyze(kept, do_power=do_power, screen=dict(screen or {}, **extra))


def posthoc(out, sheets=None, screen=None):
    """POST HOC diagnostics, added after the frozen verdict was seen."""
    O = out["res"]["O"]
    counts = out["placebo"]
    print("POST HOC (not gates; added after scoring)")
    print(f"  placebo shifts with count >= observed {O}: "
          f"{sum(c >= O for c in counts)} of {len(counts)} "
          f"({[d for d, c in zip(SHIFTS, counts) if c >= O]})")
    best = None
    cl = out["clips"]
    for a in sorted(cl):
        for b in sorted(cl):
            if a >= b or cl[a]["date"] != cl[b]["date"] or cl[a]["tag"] == cl[b]["tag"]:
                continue
            for ra in cl[a]["wearer"]:
                for rb in cl[b]["wearer"]:
                    if len(ra["times"]) == len(rb["times"]):
                        m = max(abs(x - y) for x, y in
                                zip(gaps(ra["times"]), gaps(rb["times"])))
                        best = m if best is None else min(best, m)
    print(f"  closest cross-view equal-count wearer pair: max gap difference "
          f"{fmt(best * 1000 if best is not None else None, 3)} ms (limit 2 ms)")
    t = planted_counts(out["clips"], PLANT_RATIO)
    print(f"  planted {float(PLANT_RATIO)}x: mean T {sum(t) / len(t):.2f}; "
          f"share of draws with T <= {O}: {sum(x <= O for x in t) / len(t):.4f}")
    for d in sorted(out["by_date"]):
        sub = {k: c for k, c in out["clips"].items() if c["date"] == d}
        r = score(sub)
        pw = power(sub, r)
        print(f"  date {d}: power at {float(PLANT_RATIO)}x alone {fmt(pw, 3)}; "
              f"p_lower {fmt(r['p_lower'])}")
    m = matched_placebo(out["clips"])
    print("SENSITIVITY (post hoc, review of #493): placebo on fully covered cues only "
          f"({m['cues']} cues with all shifted windows inside the span)")
    print(f"  real O {m['O']} (rotation E {fmt(m['E'])}, R {fmt(F(m['O']) / m['E'] if m['E'] else None, 3)}); "
          f"placebo counts {m['counts']} E_local {fmt(m['e_local'], 3)} "
          f"R_local {fmt(m['r_local'], 3)}")
    if sheets is not None:
        print("SENSITIVITY (post hoc, review of #493): without the disputed sheets "
              + ", ".join(DISPUTED))
        brief("disputed sheets removed", without_disputed(sheets, screen))


def verdict(res, by_date, drop_dom, r_local, pw):
    R, pu, pl = res["R"], res["p_upper"], res["p_lower"]
    if pu is None or R is None:
        return "inconclusive (p unknown)"
    support = (R >= F(125, 100) and pu <= F(5, 100)
               and all(r is not None and r > 1 for r in by_date.values())
               and drop_dom is not None and drop_dom > 1
               and r_local is not None and r_local > 1)
    if support:
        return "supported"
    if R <= 1 or pl <= F(5, 100) or (pw is not None and pw >= 0.80
                                     and pu > F(5, 100)):
        return "failed transfer"
    return "inconclusive"


def analyze(sheets, do_power=True, screen=None):
    clips, acc = select(sheets, screen)
    res = score(clips)
    dates = sorted({c["date"] for c in clips.values()})
    by_date = {d: score(clips, only=lambda c, d=d: c["date"] == d)["R"]
               for d in dates}
    n_by_tag = {}
    for c in clips.values():
        n_by_tag[c["tag"]] = n_by_tag.get(c["tag"], 0) + len(c["other"])
    dom = max(sorted(n_by_tag), key=lambda t: n_by_tag[t]) if n_by_tag else None
    dd = score(clips, only=lambda c: c["tag"] != dom) if dom else None
    counts, e_local = placebo(clips)
    r_local = F(res["O"]) / e_local if e_local else None
    pw = power(clips, res) if do_power else None
    v = verdict(res, by_date, dd["R"] if dd else None, r_local, pw)
    return {"clips": clips, "acc": acc, "res": res, "by_date": by_date,
            "dom": dom, "n_by_tag": n_by_tag, "drop_dom": dd,
            "placebo": counts, "e_local": e_local, "r_local": r_local,
            "power": pw, "verdict": v}


# ------------------------------------------------------------ reporting

def fmt(x, nd=4):
    if x is None:
        return "unknown"
    return f"{float(x):.{nd}f}"


def report(out, details=False):
    acc, res = out["acc"], out["res"]
    print("ACCOUNTING")
    for k, v in acc.items():
        print(f"  {k}: {v}")
    print(f"  reconciled: {reconcile(acc)}")
    flagged_cases = acc["wearer_flagged"]
    print(f"  cue cases (wearer onsets) {acc['wearer_rows']}: "
          f"{acc['wearer_rows'] - flagged_cases} used + {flagged_cases} "
          f"blocked by the cross-view duplicate rule")
    print("PER CLIP  stem tag date wearer flagged N |W| L O E")
    for p in res["per"]:
        print("  %s %s %s %d %d %d %.3f %.3f %d %.4f"
              % (p[0], p[1], p[2], p[3], p[4], p[5], float(p[6]),
                 float(p[7]), p[8], float(p[9])))
    for label, only in (("tag", "tag"), ("date", "date")):
        keys = sorted({c[label] for c in out["clips"].values()})
        for k in keys:
            r = score(out["clips"], only=lambda c, k=k, f=label: c[f] == k)
            print(f"BY {label.upper()} {k}: O {r['O']} E {fmt(r['E'])} "
                  f"R {fmt(r['R'], 3)} p_upper {fmt(r['p_upper'])}")
    print(f"POOLED O {res['O']} E {fmt(res['E'])} R {fmt(res['R'], 3)} "
          f"p_upper {fmt(res['p_upper'], 6)} p_lower {fmt(res['p_lower'], 6)} "
          f"informative clips {res['informative']}")
    dd = out["drop_dom"]
    print(f"DOMINANT TAG {out['dom']} (non-wearer onsets {out['n_by_tag']}); "
          f"without it O {dd['O']} E {fmt(dd['E'])} R {fmt(dd['R'], 3)} "
          f"p_upper {fmt(dd['p_upper'])}")
    print(f"PLACEBO shifts {SHIFTS} counts {out['placebo']} "
          f"E_local {fmt(out['e_local'], 3)} R_local {fmt(out['r_local'], 3)}")
    print(f"POWER at {float(PLANT_RATIO)}x: {fmt(out['power'], 3)}")
    ins = score(out["clips"], kind="inside")
    print(f"SECONDARY inside-coda: O {ins['O']} E {fmt(ins['E'])} "
          f"R {fmt(ins['R'], 3)} p_upper {fmt(ins['p_upper'])}")
    ip = score(out["clips"], ipi_screen=True)
    print(f"SECONDARY IPI screen: O {ip['O']} E {fmt(ip['E'])} "
          f"R {fmt(ip['R'], 3)} p_upper {fmt(ip['p_upper'])}")
    print(f"VERDICT {out['verdict']}")
    if details:
        print("ROWS stem line role flag/screen onset in_window")
        for stem in sorted(out["clips"]):
            c = out["clips"][stem]
            W = windows(c)
            for w in c["wearer"]:
                print(f"  {stem} {w['line']} wearer {'flagged' if w['flag'] else ''} "
                      f"{float(w['times'][0]):.6f}")
            for r in c["other_all"]:
                print(f"  {stem} {r['line']} other {r['screen']} "
                      f"{float(r['times'][0]):.6f} "
                      f"{int(r['screen'] == '' and inside(r['times'][0], W))}")


# ------------------------------------------------------------ self-test

def _row(line, focal, times, ipi=3.0):
    return {"line": line, "size": float(len(times)), "focal": focal if focal == "" else float(focal),
            "ipi": ipi, "times": [F(t) for t in times]}


def _coda(start, n=5, gap="0.2"):
    gap = F(gap)
    return [F(start) + i * F(gap) for i in range(n)]


def selftest():
    ok = True
    def check(name, cond):
        nonlocal ok
        print(f"  {'PASS' if cond else 'FAIL'} {name}")
        ok &= bool(cond)
    # interval tools and the exact rotation distribution
    W = [(F(2), F(3))]
    d = clip_distribution([F(0)], W, F(0), F(10))
    check("one onset, one window: P(in) = 1/10", d.get(1) == F(1, 10))
    d2 = clip_distribution([F(1), F(6)], [(F(2), F(3)), (F(7), F(8))], F(0), F(10))
    check("two onsets, matched windows: P(2) = 2/10, P(0) = 8/10",
          d2.get(2) == F(2, 10) and d2.get(0) == F(8, 10))
    check("distribution sums to 1", sum(d2.values()) == 1)
    # window boundary: onset at s not counted, s+1 counted, after not
    base = {"S0": F(0), "S1": F(100), "tag": "sw900a", "date": "x"}
    c = dict(base, wearer=[dict(_row(2, 1, _coda(10)), flag=False)], other=[])
    Wc = windows(c)
    check("onset at s is outside", not inside(F(10), Wc))
    check("onset at s + 1 is inside", inside(F(11), Wc))
    check("onset after s + 1 is outside",
          not inside(F(11) + F(1, 10**9), Wc))
    pc = dict(base, wearer=[dict(_row(2, 1, _coda(2)), flag=False)],
              other=[_row(3, 0, _coda(0))])
    check("placebo window before S0 still counts an onset at S0",
          inside(F(0), windows(pc, shift=F(-3))))
    # selection path: flagged rows block, screens remove rows
    def sheets_from(spec):
        return {k: {"tag": k.split("_")[0], "date": dt, "rows": rows}
                for k, (dt, rows) in spec.items()}
    a = [_row(2, 1, _coda(10)), _row(3, 0, _coda("10.5", 4, "0.3")),
         _row(4, 1, _coda(30, 6, "0.15")), _row(5, 0, _coda("30.4", 3)),
         _row(6, 0, [F(50), F("50.2")]), _row(7, 0, _coda(80))]
    b = [_row(2, 1, [t + 5 for t in _coda(30, 6, "0.15")]),
         _row(3, 0, [F(90), F("90.25")])]
    sh = sheets_from({"sw900a_Coda_1": ("d1", a), "sw900b_Coda_1": ("d1", b)})
    clips, acc = select(sh)
    ca = clips["sw900a_Coda_1"]
    check("cross-view duplicate flags both sides",
          ca["wearer"][1]["flag"] and clips["sw900b_Coda_1"]["wearer"][0]["flag"])
    check("unflagged row stays unflagged", not ca["wearer"][0]["flag"])
    Wa = windows(ca)
    check("flagged window is blocked", not inside(F("30.4"), Wa))
    check("a later flagged row does not block an earlier window",
          inside(F("10.5"), Wa))
    # a screening-only view flags a scored wearer row but is not scored
    sv = screen_views(sheets_from({"sw900b_Coda_9": ("d1", [
        _row(2, 1, [t + 7 for t in _coda(10)]), _row(3, 0, _coda(60))])}))
    clips_s, acc_s = select(sh, sv)
    check("screening-only view flags the matching scored wearer row",
          clips_s["sw900a_Coda_1"]["wearer"][0]["flag"]
          and acc_s["wearer_flagged_by_screen_views"] == 1)
    check("screening-only view is not scored", "sw900b_Coda_9" not in clips_s
          and reconcile(acc_s))
    check("without the view the same row stays unflagged",
          not ca["wearer"][0]["flag"])
    # shared-click and echo screens
    sh2 = sheets_from({"sw901a_Coda_1": ("d2", [
        _row(2, 1, _coda(10)),
        _row(3, 0, [F(10) + F(1, 2000), F("10.2") + F(1, 2000), F("10.9")]),
        _row(4, 0, [t + F("0.05") for t in _coda(10)]),
        _row(5, 0, _coda(40))])})
    c2, acc2 = select(sh2)
    k = c2["sw901a_Coda_1"]
    check("shared-click row removed", any(r["screen"] == "shared" for r in k["other_all"]))
    check("echo copy removed", any(r["screen"] == "echo" for r in k["other_all"]))
    check("clean row kept", len(k["other"]) == 1)
    check("accounting reconciles", reconcile(acc2))
    sh3 = sheets_from({"sw902a_Coda_1": ("d3", [
        _row(2, 1, _coda(10)), dict(_row(3, 0, _coda(20)), size=7.0),
        _row(4, "", _coda(30))])})
    _, acc3 = select(sh3)
    check("sheet with blank role excluded", acc3["sheet_no_roles"] == 1)
    sh4 = sheets_from({"sw903a_Coda_1": ("d4", [
        _row(2, 1, _coda(10)), dict(_row(3, 0, _coda(20)), size=7.0)])})
    _, acc4 = select(sh4)
    check("size mismatch row excluded", acc4["rows_size_mismatch"] == 1
          and reconcile(acc4))
    # planted joining vs planted avoidance through analyze()
    rng = random.Random(7)
    def synth(join, dates=("d5", "d6")):
        spec = {}
        for di, dt in enumerate(dates):
            for k in range(3):
                rows, line = [], 2
                for j in range(40):
                    s = F(j * 6) + F(rng.randint(0, 100), 100)
                    g = F(rng.randint(150, 350), 1000)
                    rows.append(_row(line, 1, _coda(s, 5, g))); line += 1
                    if join:
                        x = s + F(rng.randint(5, 95), 100)
                    else:
                        x = s + F(2) + F(rng.randint(0, 300), 100)
                    rows.append(_row(line, 0, [x, x + F("0.37"), x + F("0.81")]))
                    line += 1
                spec[f"sw9{di}{k}a_Coda_{k}"] = (dt, rows)
        return sheets_from(spec)
    j = analyze(synth(True), do_power=False)
    check("planted joining is supported", j["verdict"] == "supported")
    r = analyze(synth(False), do_power=False)
    check("planted avoidance is not supported", r["verdict"] != "supported"
          and r["res"]["R"] < 1)
    empty = analyze(sheets_from({"sw904a_Coda_1": ("d7", [_row(2, 1, _coda(5))])}),
                    do_power=False)
    check("no informative clip leaves p unknown",
          empty["res"]["p_upper"] is None and empty["verdict"].startswith("inconclusive"))
    # exact p check against a brute-force grid on one clip
    on = [F(1), F("4.5"), F(7)]
    Wg = [(F(2), F(3)), (F(6), F("6.5"))]
    dist = clip_distribution(on, Wg, F(0), F(10))
    grid = {}
    n = 2000
    for i in range(n):
        u = (F(i) + F(1, 2)) * F(10) / n
        cnt = sum(inside((x + u) % 10, Wg) for x in on)
        grid[cnt] = grid.get(cnt, 0) + 1
    check("sweep matches a midpoint grid",
          all(abs(float(dist.get(k2, 0)) - grid.get(k2, 0) / n) < 1e-3
              for k2 in set(dist) | set(grid)))
    # post hoc matched placebo: a uniform stream with edge cues gives a
    # naive R_local above 1 but a matched-coverage R_local of exactly 1
    uni = [_row(100 + i, 0, [F(i, 10) + F(1, 20), F(i, 10) + F(3, 40)]) for i in range(400)]
    ush = sheets_from({"sw905a_Coda_1": ("d9", [_row(2, 1, _coda(1, 2, "0.01")),
                                                 _row(3, 1, _coda(20, 2, "0.01")),
                                                 _row(4, 1, _coda(38, 2, "0.01"))] + uni)})
    uc, _ = select(ush)
    uc["sw905a_Coda_1"]["other"] = uc["sw905a_Coda_1"]["other_all"]
    naive_counts, naive_e = placebo(uc)
    naive_o = score(uc)["O"]
    mp = matched_placebo(uc)
    check("naive placebo is biased by uncovered shifts",
          F(naive_o) / naive_e > 1)
    check("matched placebo uses only the fully covered cue and gives R_local 1",
          mp["cues"] == 1 and mp["r_local"] == 1)
    # power recomputes the rotation null for each planted draw: ten evenly
    # spaced onsets and one 1 s window in a 10 s clip. Reusing the observed
    # null gives about 0.56; the actual test on planted streams about 0.06.
    tc = {"sw906a_Coda_1": {"tag": "sw906a", "date": "d10", "S0": F(0), "S1": F(10),
                            "wearer": [dict(_row(2, 1, [F(2), F("2.001")]), flag=False)],
                            "other": [_row(3 + k, 0, [F(k) + F(1, 2), F(k) + F(3, 4)])
                                      for k in range(10)]}}
    tr = score(tc)
    tp = power(tc, tr)
    check(f"power uses the planted stream's own null (toy {tp:.3f})", 0.02 < tp < 0.12)
    fd = float_distribution([1.0, 4.5, 7.0], [(2.0, 3.0), (6.0, 6.5)], 10.0)
    ed = clip_distribution(on, Wg, F(0), F(10))
    check("float distribution matches the exact sweep",
          all(abs(fd[k2] - float(ed.get(k2, 0))) < 1e-12 for k2 in range(len(fd))))
    # post hoc disputed-sheet sensitivity drops those sheets from scoring
    dsh = sheets_from({"sw140b_Coda_27": ("d8", [_row(2, 1, _coda(10)), _row(3, 0, _coda("10.5", 3))]),
                       "sw140a_Coda_1": ("d8", [_row(2, 1, _coda(40, 4, "0.3")), _row(3, 0, _coda("40.5", 3))])})
    dz = without_disputed(dsh, {}, do_power=False)
    check("disputed sheet is not scored in the sensitivity",
          set(dz["clips"]) == {"sw140a_Coda_1"} and dz["res"]["O"] == 1)
    print("SELFTEST", "OK" if ok else "FAILED")
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("D", nargs="?")
    ap.add_argument("--details", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--posthoc", action="store_true",
                    help="post hoc diagnostics added after scoring")
    a = ap.parse_args()
    if a.selftest:
        sys.exit(0 if selftest() else 1)
    root = Path(a.D)
    n = check_date_convention(root / "S19A" / "dswp-2014-2016-retagged-maor-2025.csv")
    print(f"date convention checked on {n} S19A tags; sw140 = "
          f"{tag_date('sw140a', 2018)}, sw143 = {tag_date('sw143a', 2018)}")
    sheets = load_s04(root)
    screen = screen_views(load_s04(root, screen_only=True))
    out = analyze(sheets, screen=screen)
    report(out, details=a.details)
    if a.posthoc:
        posthoc(out, sheets, screen)


if __name__ == "__main__":
    main()
