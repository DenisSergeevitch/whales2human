"""Surface opening: corrections written post hoc, after independent review.

Not part of the frozen plan (surface-opening-plan.md) and not used for its
verdict. Anchors, cue, outcome, fit and score are rebuilt with the frozen code:
surface_opening.py and T-514's surface_chorus.py are imported unchanged. The
script prints five readouts:

  1. the circular-shift control again, counting draws whose gain equals G up to
     floating-point rounding, plus an exact enumeration of every offset pair;
  2. what the outcome Y contains: depth excursions below 10 m between each
     anchor and the departure it is scored against;
  3. S19A `guy_coda_type` of fast and slower anchors;
  4. a sensitivity without codas that S19A credits to two wearers;
  5. how close anchors, and annotated wearer codas in general, come to a
     departure;
  6. (added after the third review) where S19A lists codas by the wearer's
     depth: anchor depths, listing rates per depth band inside the annotated
     stretches, and the depth of the wearer in the 120 s before and after each
     departure of readout 5.

    python3 -I experiments/surface_opening_posthoc.py "$D"

$D holds the S19A table (T-514's S19A/dswp-2014-2016-retagged-maor-2025.csv,
or S01/retag.csv as the frozen scorer reads it; same SHA-256) and the S06 files
of lead-runs/motion.tsv. Standard library only. Expected output:
surface-opening-posthoc-output.txt.
"""
import argparse
import bisect
import csv
from collections import Counter, defaultdict
from itertools import combinations
import math
from pathlib import Path
import random
import statistics
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import surface_opening as so  # noqa: E402  (frozen scorer, imported unchanged)

sc = so.sc
TOL = 1e-12        # gains within this of G are ties (float rounding is ~1e-16)
GAP_TOL = 0.002    # disputed credit: same click count, every gap within 2 ms
NEAR = 120         # seconds before or after a departure
# Depth bands (m) for readout 6: [lower, upper); None means open.
BANDS = ((None, 2.0), (2.0, 5.0), (5.0, 10.0), (10.0, 30.0), (30.0, None))


def s19a_path(root):
    t514 = root / "S19A" / "dswp-2014-2016-retagged-maor-2025.csv"
    return t514.relative_to(root).as_posix() if t514.exists() else "S01/retag.csv"


def build(root, calls, span):
    rows, tracks = [], {}
    for tag in list(sc.DEV) + list(sc.LATER):
        _, fs, depth, pitch = sc.sensors(root, tag)
        tr = sc.Track(fs, depth, pitch)
        tracks[tag] = tr
        tally = dict.fromkeys(["focal", "no sensor", "deeper than 10 m", "no earlier 30 m dive",
                               "no departure (censored)", "eligible"], 0)
        for a in sc.anchors(tag, tr, calls[tag], tally):
            s = span.get(a["line"])
            if s is None:
                continue
            a["span"], a["F"], a["lspan"] = s, float(s < so.CUT), math.log(s)
            a["dep"] = tr.departure(int(math.floor(fs * a["t0"])))
            rows.append(a)
    return rows, tracks


def split(rows):
    return ([a for a in rows if a["tag"] in sc.DEV], [a for a in rows if a["tag"] in sc.LATER])


def later_gain(later, b0, b1):
    return so.mean_gain(so.later_scores(later, b0, b1, "F"))


def clusters(values):
    """Number of distinct values when values within TOL count as one."""
    out, last = 0, None
    for v in sorted(values):
        if last is None or v - last > TOL:
            out += 1
        last = v
    return out


def set_f(seq, f):
    for a, x in zip(seq, f):
        a["F"] = x


def shift_control(later, b0, b1, G, draws):
    print("\n1. CIRCULAR-SHIFT CONTROL WITH A TIE TOLERANCE")
    print(f"G = {G!r}")
    tags = {}
    for a in later:
        tags.setdefault(a["tag"], []).append(a)
    for v in tags.values():
        v.sort(key=lambda a: a["t0"])
    orig = {t: [a["F"] for a in v] for t, v in tags.items()}
    # Same random sequence as surface_opening.py (seed, tag order, randrange).
    rng, null = random.Random(so.SEED), []
    for _ in range(draws):
        for t, v in tags.items():
            f = orig[t]
            if len(f) > 1:
                k = rng.randrange(1, len(f))
                f = f[k:] + f[:k]
            set_f(v, f)
        null.append(later_gain(later, b0, b1))
    for t, v in tags.items():
        set_f(v, orig[t])
    strict = sum(g >= G for g in null)
    hits = sum(g >= G - TOL for g in null)
    ties = sum(abs(g - G) <= TOL for g in null)
    print(f"seeded draws ({draws}, seed {so.SEED}): gain >= G exactly {strict} (the frozen count); "
          f"within {TOL:g} of G {ties}; gain >= G - {TOL:g}: {hits}")
    print(f"  p with ties counted = {hits / draws:.3f}; (hits + 1)/(draws + 1) = {(hits + 1) / (draws + 1):.3f}")
    print(f"  largest null gain {max(null):+.6f}; distinct null values {clusters(null)}")

    # Exact enumeration: every nonzero offset on each tag, all pairs equally likely.
    names = [t for t in tags if len(tags[t]) > 1]
    sizes = [len(tags[t]) for t in names]
    grid = {}

    def walk(i, ks):
        if i == len(names):
            for t, k in zip(names, ks):
                f = orig[t]
                set_f(tags[t], f[k:] + f[:k])
            res = so.later_scores(later, b0, b1, "F")
            grid[tuple(ks)] = (so.mean_gain(res), {d: m0 - m1 for d, (m0, m1, _) in res.items()})
            return
        for k in range(1, sizes[i]):
            walk(i + 1, ks + [k])

    walk(0, [])
    for t, v in tags.items():
        set_f(v, orig[t])
    gains = [g for g, _ in grid.values()]
    ge = sum(g >= G - TOL for g in gains)
    print(f"exact enumeration over {' x '.join(str(s - 1) for s in sizes)} = {len(grid)} offset pairs "
          f"({', '.join(names)}): gain >= G - {TOL:g} in {ge} ({ge / len(grid):.3f}); "
          f"strictly above G + {TOL:g} in {sum(g > G + TOL for g in gains)}; "
          f"distinct values {clusters(gains)}; G is the largest: {max(gains) <= G + TOL}")
    for i, t in enumerate(names):
        # One tag per later date here (091b has no anchors), so the date gain is the tag's.
        own = {}
        for ks, (_, by) in sorted(grid.items()):
            own.setdefault(ks[i], by[so.date_of(t)])
        if clusters(own.values()) == 1:
            print(f"  {t}: every offset gives the same date gain {next(iter(own.values())):+.9f}")
        else:
            print(f"  {t}: date gain by offset: " + ", ".join(f"{k}:{x:+.6f}" for k, x in own.items()))
    # Why: residual signs within each later interval, under M1 with F = 0 and F = 1.
    iv = defaultdict(list)
    for a in later:
        iv[a["interval"]].append(a)
    for key, v in sorted(iv.items(), key=lambda kv: (kv[0][0], kv[0][1])):
        signs = set()
        for a in v:
            base = math.log(a["y"] + 10) - sum(b * x for b, x in zip(b1[:-1], sc.design(a, None)))
            signs |= {base > 0, base - b1[-1] > 0}
        print(f"  {key[0]} interval from sample {key[1]}: {len(v)} anchors, {int(sum(a['F'] for a in v))} fast, "
              f"M1 residuals {'all one sign' if len(signs) == 1 else 'of both signs'}")


def excursions(d, i, j):
    """Runs of samples at 10 m or deeper in d[i:j]: (start, end, max depth)."""
    out, start = [], None
    for k in range(i, j):
        deep = d[k] >= sc.SURFACE
        if deep and start is None:
            start = k
        elif not deep and start is not None:
            out.append((start, k, max(d[start:k])))
            start = None
    if start is not None:
        out.append((start, j, max(d[start:j])))
    return out


def outcome_contents(rows, tracks):
    print("\n2. WHAT THE OUTCOME Y CONTAINS")
    print("Y runs from the end of the anchor coda to the last sample above 10 m before the wearer")
    print("reaches 30 m and stays deeper than 20 m for 60 s (T-514). Dives that miss that rule count as Y.")
    for a in rows:
        tr = tracks[a["tag"]]
        i0 = int(math.floor(tr.fs * a["t0"]))
        k = next((k for k in range(i0, a["dep"] + 1) if tr.d[k] >= sc.SURFACE), None)
        a["t10"] = None if k is None else k / tr.fs - a["t0"]
    went = [a for a in rows if a["t10"] is not None]
    print(f"anchors whose wearer went below 10 m before its departure: {len(went)}/{len(rows)}")
    for f in (1.0, 0.0):
        h = [a for a in rows if a["F"] == f]
        t10 = [a["t10"] for a in h if a["t10"] is not None]
        print(f"  F={int(f)}: n={len(h)}, median time to the first sample below 10 m {statistics.median(t10):.0f} s "
              f"(n={len(t10)}), median Y {statistics.median(a['y'] for a in h):.0f} s")
    print("interval (tag, start s)  anchors fast  departure s  Y range s  excursions below 10 m  "
          "of them >= 20 m  deepest m  share of [first anchor, departure] below 10 m")
    iv = defaultdict(list)
    for a in rows:
        iv[a["interval"]].append(a)
    for key, v in sorted(iv.items(), key=lambda kv: (kv[0][0], kv[0][1])):
        tr = tracks[key[0]]
        i = int(math.floor(tr.fs * min(a["t0"] for a in v)))
        dep = v[0]["dep"]
        assert all(a["dep"] == dep for a in v)
        ex = excursions(tr.d, i, dep + 1)
        below = sum(e - s for s, e, _ in ex)
        print(f"  {key[0]} {key[1] / tr.fs:8.1f}  {len(v):3d} {int(sum(a['F'] for a in v)):3d}  {dep / tr.fs:9.1f}  "
              f"{min(a['y'] for a in v):5.0f}-{max(a['y'] for a in v):5.0f}  {len(ex):4d}  "
              f"{sum(m >= 20 for *_, m in ex):3d}  {max((m for *_, m in ex), default=0):5.1f}  "
              f"{below / (dep + 1 - i):.3f}")
        deep = [(s / tr.fs, e / tr.fs, m) for s, e, m in ex if m >= 20]
        if deep:
            print("      excursions reaching 20 m (start s, end s, max m): " +
                  "; ".join(f"{s:.0f}-{e:.0f} {m:.1f}" for s, e, m in deep[:8]) +
                  (f"; ... {len(deep) - 8} more" if len(deep) > 8 else ""))
    # The 085a case quoted on the page.
    case = [a for a in rows if a["tag"] == "sw085a" and a["F"] == 1 and 1871 <= a["line"] <= 1882]
    if case:
        tr = tracks["sw085a"]
        print("085a fast codas, S19A lines " + ", ".join(str(a["line"]) for a in case) + ":")
        print("  seconds to the first sample below 10 m: " + ", ".join(f"{a['t10']:.0f}" for a in case))
        print("  Y (s): " + ", ".join(f"{a['y']:.0f}" for a in case))
        i = int(math.floor(tr.fs * case[-1]["t0"]))
        ex = excursions(tr.d, i, case[-1]["dep"] + 1)
        print("  depth after the last of them (start s, end s, max m): " +
              "; ".join(f"{s / tr.fs:.0f}-{e / tr.fs:.0f} {m:.1f}" for s, e, m in ex[:6]))


def coda_types(rows, recs):
    print("\n3. CODA TYPES OF THE ANCHORS (S19A guy_coda_type)")
    for a in rows:
        a["type"] = recs[a["line"]]["guy_coda_type"] or "(none)"
    tab = Counter((a["tag"], int(a["F"]), a["type"]) for a in rows)
    for tag in list(sc.DEV) + list(sc.LATER):
        for f in (1, 0):
            c = {t: n for (g, ff, t), n in tab.items() if g == tag and ff == f}
            if c:
                print(f"  {tag} F={f}: " + ", ".join(f"{t} {n}" for t, n in sorted(c.items(), key=lambda kv: -kv[1])))
    fast_types = {a["type"] for a in rows if a["F"] == 1}
    for t in sorted(fast_types):
        print(f"  type {t}: fast {sum(a['type'] == t and a['F'] == 1 for a in rows)}, "
              f"slower {sum(a['type'] == t and a['F'] == 0 for a in rows)}")
    # Added after the third review: where one tag has both F values within one type.
    cells = sorted({(g, t) for g, ff, t in tab if tab.get((g, 1, t)) and tab.get((g, 0, t))})
    print("  one tag, one type, both F values: " +
          (", ".join(f"{g} {t} fast {tab[(g, 1, t)]} slower {tab[(g, 0, t)]}" for g, t in cells) or "none"))
    r52 = sorted((a["span"], a["tag"], a["line"]) for a in rows if a["tag"] == "sw085a" and a["type"] == "5R2")
    print("  085a 5R2 anchor spans (s): " + ", ".join(f"{s:.3f}" for s, *_ in r52))
    keep = [a for a in rows if not a["type"].endswith("i")]
    dev, later = split(keep)
    both = [d for d, g in so.by_date(later).items() if {a["F"] for a in g} == {0.0, 1.0}]
    print(f"  without irregular `i` types: development {len(dev)} anchors ({sum(a['F'] == 1 for a in dev)} fast), "
          f"later {len(later)} ({sum(a['F'] == 1 for a in later)} fast), later dates with both F values {len(both)}")


def disputed_credits(recs):
    """Wearer codas on two tags of one date with the same click count and every gap within 2 ms."""
    groups = defaultdict(list)
    for line, r in recs.items():
        if r["Focal"] != "1.0":
            continue
        try:
            n = int(float(r["nClicks"]))
            if not 2 <= n <= 41:
                continue
            gaps = [float(r[f"ICI{k}"]) for k in range(1, n)]
        except (ValueError, TypeError):
            continue
        groups[(r["Tag"][2:5], n)].append((r["Tag"], line, float(r["TsTo"]), gaps))
    pairs = []
    for g in groups.values():
        for (u, i, s, x), (v, j, t, y) in combinations(g, 2):
            if u != v and all(abs(p - q) <= GAP_TOL + 1e-9 for p, q in zip(x, y)):
                pairs.append((u, i, s, v, j, t))
    return pairs


def verdict_lines(dev, later, label):
    b0, b1 = sc.fit(dev, None), sc.fit(dev, "F")
    res = so.later_scores(later, b0, b1, "F")
    G = so.mean_gain(res)
    both = [d for d, g in so.by_date(later).items() if {a["F"] for a in g} == {0.0, 1.0}]
    print(f"  {label}: development {len(dev)} anchors ({sum(a['F'] == 1 for a in dev)} fast, "
          f"{len({a['interval'] for a in dev})} intervals), later {len(later)} ({sum(a['F'] == 1 for a in later)} fast, "
          f"{len({a['interval'] for a in later})} intervals); F coefficient {b1[-1]:+.4f}; "
          + ", ".join(f"{d} {m0 - m1:+.6f}" for d, (m0, m1, _) in res.items())
          + f"; G {G:+.6f}; later dates with both F {len(both)}; "
          f"{'abstain' if len(both) < 3 or len({a['interval'] for a in later}) < 10 else 'gates met'}")


def disputed_sensitivity(root, rows, recs, calls, span):
    print("\n4. CODAS CREDITED TO TWO WEARERS (disputed credits)")
    print("Rule: Focal = 1 on two tags of the same date, same nClicks, every gap within 2 ms (both dropped).")
    pairs = disputed_credits(recs)
    offsets = defaultdict(list)
    for u, i, s, v, j, t in pairs:
        offsets[(u, v)].append(s - t)
    for k, o in sorted(offsets.items()):
        print(f"  {k[0]}-{k[1]}: {len(o)} matched wearer codas, median offset {statistics.median(o):+.1f} s")
    bad = {i for u, i, *_ in pairs} | {j for *_, j, _ in pairs}
    hit = [a for a in rows if a["line"] in bad]
    for a in hit:
        for u, i, s, v, j, t in pairs:
            if a["line"] in (i, j):
                other = (v, j) if a["line"] == i else (u, i)
                off = (s - t) if a["line"] == i else (t - s)
                print(f"  anchor {a['tag']} line {a['line']} (F={int(a['F'])}, span {a['span']:.3f}) = "
                      f"{other[0]} line {other[1]}, offset {off:+.1f} s")
    print(f"  disputed anchors: {len(hit)} of {len(rows)} ({sum(a['F'] == 1 for a in hit)} fast)")
    verdict_lines(*split(rows), "as scored")
    verdict_lines(*split([a for a in rows if a["line"] not in bad]), "without disputed anchors")
    # Stricter: also remove them from the wearer's own calling counts.
    trimmed = {t: [c for c in v if not (c[2] and c[3] in bad)] for t, v in calls.items()}
    again, _ = build(root, trimmed, span)
    verdict_lines(*split([a for a in again if a["line"] not in bad]), "also removed from own-calling counts")


def stretch_departures(tr, c):
    """Annotated stretch of one tag (first coda start to last coda end, any voice)
    and the T-514 departure samples inside it."""
    lo, hi = c[0][0], max(s + d for s, d, *_ in c)
    deps = sorted({tr.last_shallow[k - 1] for k in tr.cross if tr.last_shallow[k - 1] >= 0})
    return lo, hi, [i for i in deps if lo <= i / tr.fs <= hi]


def near_departure(rows, tracks, calls):
    print("\n5. HOW CLOSE THE ANCHORS COME TO A DEPARTURE")
    ys = sorted(a["y"] for a in rows)
    for h in (NEAR, 300):
        near = [a for a in rows if a["y"] <= h]
        print(f"  anchors with Y <= {h} s: {len(near)}/{len(rows)} in {len({a['interval'] for a in near})} interval(s), "
              f"{sum(a['F'] == 1 for a in near)} fast")
    far = [y for y in ys if y > 300]
    print(f"  Y range {ys[0]:.0f}-{ys[-1]:.0f} s; above 300 s the smallest Y is {far[0]:.0f} s")
    first = {}
    for a in sorted(rows, key=lambda a: a["t0"]):
        first.setdefault(a["interval"], a)
    print(f"  first anchor of each of {len(first)} intervals: smallest Y {min(a['y'] for a in first.values()):.0f} s")
    print("Every T-514 departure inside a tag's annotated stretch (first to last annotated coda of any voice):")
    print("  is there a wearer coda ending within 120 s before it / starting within 120 s after it?")
    tot = Counter()
    for tag in list(sc.DEV) + list(sc.LATER):
        tr, c = tracks[tag], calls[tag]
        if not c:
            continue
        ends = sorted(s + d for s, d, f, _ in c if f)
        starts = sorted(s for s, d, f, _ in c if f)
        n = b = af = 0
        for i in stretch_departures(tr, c)[2]:
            t = i / tr.fs
            n += 1
            before = bisect.bisect_left(ends, t) - bisect.bisect_left(ends, t - NEAR) > 0
            after = bisect.bisect_right(starts, t + NEAR) - bisect.bisect_right(starts, t) > 0
            b += before
            af += after
        tot.update(n=n, before=b, after=af)
        if n:
            print(f"  {tag}: {n} departures, wearer coda before {b}, after {af}")
    print(f"  all 13 tags: {tot['n']} departures, a wearer coda ended in the 120 s before {tot['before']}, "
          f"one started in the 120 s after {tot['after']}")


def band(x):
    return next(k for k, (lo, hi) in enumerate(BANDS) if (lo is None or x >= lo) and (hi is None or x < hi))


def label(k):
    lo, hi = BANDS[k]
    return f"< {hi:g} m" if lo is None else f">= {lo:g} m" if hi is None else f"{lo:g}-{hi:g} m"


def depth_bands(rows, tracks, calls):
    print("\n6. WHERE S19A LISTS CODAS, BY THE WEARER'S DEPTH (added after the third review)")
    print("Depth from S06 at the sample of the coda's end (anchors) or start (listing rates).")
    by = Counter(band(tracks[a["tag"]].d[int(math.floor(tracks[a["tag"]].fs * a["t0"]))]) for a in rows)
    for f in (1.0, 0.0):
        c = Counter(band(tracks[a["tag"]].d[int(math.floor(tracks[a["tag"]].fs * a["t0"]))])
                    for a in rows if a["F"] == f)
        print(f"  anchors F={int(f)}: " + ", ".join(f"{label(k)} {c[k]}" for k in range(3)))
    print(f"  all {len(rows)} anchors: " + ", ".join(f"{label(k)} {by[k]}" for k in range(3)))
    hours, own, other = Counter(), Counter(), Counter()
    win = {"before": Counter(), "after": Counter()}
    listed = Counter()
    for tag in list(sc.DEV) + list(sc.LATER):
        tr, c = tracks[tag], calls[tag]
        if not c:
            continue
        lo, hi, deps = stretch_departures(tr, c)
        n = len(tr.d)
        for k in range(max(0, math.ceil(tr.fs * lo)), min(n, math.floor(tr.fs * hi) + 1)):
            hours[band(tr.d[k])] += 1 / tr.fs / 3600
        for s, d, f, _ in c:
            k = int(math.floor(tr.fs * s))
            if k < n:
                (own if f else other)[band(tr.d[k])] += 1
        w = int(round(NEAR * tr.fs))
        ends = sorted(s + d for s, d, f, _ in c if f)
        starts = sorted(s for s, d, f, _ in c if f)
        for i in deps:
            t = i / tr.fs
            for k in range(max(0, i - w), i):
                win["before"][band(tr.d[k])] += 1 / tr.fs / 3600
            for k in range(i + 1, min(n, i + w + 1)):
                win["after"][band(tr.d[k])] += 1 / tr.fs / 3600
            listed["before"] += bisect.bisect_left(ends, t) - bisect.bisect_left(ends, t - NEAR)
            listed["after"] += bisect.bisect_right(starts, t + NEAR) - bisect.bisect_right(starts, t)
    print("Inside the annotated stretches of the 13 tags (readout 5):")
    print("  band      hours  wearer codas  per hour  other codas  per hour")
    rate = {}
    for k in range(len(BANDS)):
        h = hours[k]
        rate[k] = own[k] / h if h else 0.0
        print(f"  {label(k):8} {h:6.2f}  {own[k]:12d}  {rate[k]:8.1f}  {other[k]:11d}  "
              f"{other[k] / h if h else 0.0:8.1f}")
    above = sum(hours[k] for k in range(3))
    print(f"  share of annotated time above 10 m spent at < 2 m: {hours[0] / above:.3f} "
          f"({hours[0]:.2f} of {above:.2f} h); anchors at < 2 m: {by[0]}/{len(rows)}")
    for side in ("before", "after"):
        tot = sum(win[side].values())
        exp = sum(rate[k] * win[side][k] for k in win[side])
        print(f"  the {NEAR} s {side} the departures ({tot:.2f} h): " +
              ", ".join(f"{label(k)} {win[side][k] / tot:.3f}" for k in range(len(BANDS))) +
              f"; wearer codas listed {listed[side]}; band rate x time in band {exp:.1f}")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("root", type=Path)
    ap.add_argument("--shifts", type=int, default=1000)
    args = ap.parse_args()
    root = args.root.resolve()
    if root.is_relative_to(HERE.parent):
        ap.error("keep inputs outside the repository")
    sc.S19A = (s19a_path(root), sc.S19A[1])
    print("POST HOC, AFTER INDEPENDENT REVIEW. Not part of the frozen plan; the verdict is unchanged.")
    text = sc.verified(root / sc.S19A[0], sc.S19A[1]).decode("utf-8-sig")
    recs = dict(enumerate(csv.DictReader(text.splitlines()), start=2))
    span = so.openings(root)
    calls = sc.load_calls(root)
    rows, tracks = build(root, calls, span)
    dev, later = split(rows)
    b0, b1 = sc.fit(dev, None), sc.fit(dev, "F")
    G = later_gain(later, b0, b1)
    print(f"rebuilt: development {len(dev)} anchors ({sum(a['F'] == 1 for a in dev)} fast), "
          f"later {len(later)} ({sum(a['F'] == 1 for a in later)} fast); F coefficient {b1[-1]:+.4f}; G {G:+.6f}")
    shift_control(later, b0, b1, G, args.shifts)
    outcome_contents(rows, tracks)
    coda_types(rows, recs)
    disputed_sensitivity(root, rows, recs, calls, span)
    near_departure(rows, tracks, calls)
    depth_bands(rows, tracks, calls)


if __name__ == "__main__":
    main()
