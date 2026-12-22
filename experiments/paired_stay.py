"""Does an identified caller's fast opening predict the other tagged whale staying down?

Implements experiments/paired-stay-plan.md. Needs NumPy and SciPy:

    python -I experiments/paired_stay.py "$D" [--test] [--full-row-eligibility] [--cue-window-only]

--full-row-eligibility reproduces the first published version (PR #325 v1):
the gap and conflicting-click checks then use every click of the row, including
clicks after the fifth (the prediction time).  The default, added post hoc after
review, checks only the first five clicks and the first four gaps.
--cue-window-only reproduces v1's duplicate block, which missed a flagged cue
row starting before the excursion start (an opening that begins at the end of a
surface visit).  By default a flagged cue row is always blocked.

D holds S01/, S19A/ and S06/ as listed in experiments/inputs.sha256.
All times are seconds on each tag's own clock. Indexes are floor(10 t).
"""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal, ROUND_FLOOR
from fractions import Fraction
from itertools import combinations
from math import comb
from pathlib import Path
from statistics import median

import numpy as np
from scipy.io import loadmat
from scipy.ndimage import median_filter

FS = 10
VISIT = 50            # 5 s at <=10 m
HORIZON = 12000       # 20 min
NEED = HORIZON + VISIT
TOL = Decimal("0.002")
FLAGS = {"106a": 30655, "106b": 32175, "119a": 33470, "119b": 31620,
         "078a": 35600, "090b": 32485}   # W02 release flags, file seconds
DISPUTED = ("133a", "133b")              # #295 clock shift; 133b at 12.5 Hz
LATER = ("091a", "091b", "100a", "100b")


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
                             gaps=gaps, times=times))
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


def trailing_depth(p):
    p = np.asarray(p, float).copy()
    p[0] = p[1]
    depth = np.roll(median_filter(p, 5, mode="nearest"), 2)  # centre i-2 = samples i-4..i
    depth[:4] = np.nan
    return depth


class Tag:
    def __init__(self, root, name, year):
        m = loadmat(checked(root, f"S06/sw{year}_{name}prh10.mat"), squeeze_me=True,
                    variable_names=["p", "fs"])
        if float(m["fs"]) != FS:
            raise ValueError(name)
        self._setup(name, trailing_depth(m["p"]))

    @classmethod
    def from_depth(cls, name, depth):
        """Tag built from a depth array (self-test)."""
        t = cls.__new__(cls)
        t._setup(name, np.asarray(depth, float))
        return t

    def _setup(self, name, depth):
        self.depth = depth
        n = len(self.depth)
        end = n
        if name in FLAGS:
            end = min(end, FS * (FLAGS[name] - 30))
        shallow = self.depth <= 10
        if shallow[-1]:
            j = n - 1
            while j > 0 and shallow[j - 1]:
                j -= 1
            end = min(end, j)
        self.end = end  # first index outside coverage
        near = (self.depth <= 10).astype(int)
        runs = np.convolve(near, np.ones(VISIT, int), "valid") == VISIT
        self.visit_start = runs  # visit_start[i]: samples i..i+49 all <=10 m
        # excursion id: number of visit-run starts strictly before index i (after its end)
        starts = np.flatnonzero(runs & ~np.r_[False, runs[:-1]])
        # Ends of maximal shallow runs that contain a visit.
        ends = []
        for s in starts:
            e = s + VISIT
            while e < n and self.depth[e] <= 10:
                e += 1
            ends.append(e)
        self.run_ends = np.array(ends, int)

    def excursion_start(self, i):
        """Index where the excursion containing i began (end of the last visit run)."""
        prior = self.run_ends[self.run_ends <= i]
        return int(prior[-1]) if len(prior) else 0

    def deep(self, i):
        return 4 <= i < self.end and np.isfinite(self.depth[i]) and self.depth[i] > 10

    def covered(self, i):
        return i + NEED <= self.end

    def away(self, i):
        return int(not self.visit_start[i:i + HORIZON].any())

    def descending(self, t1, rounding=False):
        a = round((t1 - 1) * FS) if rounding else k(t1 - 1)
        b = round((t1 - 6) * FS) if rounding else k(t1 - 6)
        if b < 4:
            return None
        v = (self.depth[a] - self.depth[b]) / 5
        return None if not np.isfinite(v) else int(v >= .9)


def eligibility_problem(r, tag_clicks, full_row=False):
    """Annotation checks on a caller row.  By default only what exists at the
    prediction time t5: the first four gaps and the first five clicks.
    full_row=True is the first published version (all gaps, all clicks)."""
    gaps = r["gaps"] if full_row else r["gaps"][:4]
    times = r["times"] if full_row else r["times"][:5]
    if any(g <= 0 for g in gaps):
        return "non-positive gap"
    if any(j != r["row"] and abs(u - t) < TOL for t in times for u, j in tag_clicks):
        return "conflicting click"
    return None


def offsets(rows, a, b):
    xa = [r for r in rows if r["tag"] == a and r["n"] >= 5]
    xb = [r for r in rows if r["tag"] == b and r["n"] >= 5]
    bins = defaultdict(list)
    for x in xa:
        for y in xb:
            if x["n"] == y["n"] and all(abs(g - h) < TOL for g, h in zip(x["gaps"][:4], y["gaps"][:4])):
                d = y["times"][0] - x["times"][0]
                bins[int(d.to_integral_value())].append(d)
    if not bins:
        return None, 0, {}
    best = max(len(v) for v in bins.values())
    modes = [b_ for b_, v in bins.items() if len(v) == best]
    if best < 5 or len(modes) > 1:
        return None, best, bins
    return median(bins[modes[0]]), best, bins


def exchange(cases, strata, key="fast", outcome="away"):
    """Exact within-stratum exchange of `key` labels. Return expected correct and
    the probability of at least the observed number correct."""
    dist = Counter({0: Fraction(1)})
    groups = defaultdict(list)
    for c in cases:
        groups[strata(c)].append(c)
    for g in groups.values():
        n = len(g)
        f = sum(c[key] for c in g)
        a = sum(c[outcome] for c in g)
        ways = Counter()
        total = comb(n, f)
        for both in range(max(0, a + f - n), min(f, a) + 1):
            ways[n - f - a + 2 * both] += Fraction(comb(a, both) * comb(n - a, f - both), total)
        new = Counter()
        for s, p in dist.items():
            for s2, q in ways.items():
                new[s + s2] += p * q
        dist = new
    observed = sum(c[key] == c[outcome] for c in cases)
    expected = sum(s * p for s, p in dist.items())
    tail = sum(p for s, p in dist.items() if s >= observed)
    return observed, float(expected), float(tail)


def score(label, cases, move="rec_desc", tagkey="rectag"):
    print(f"\n{label}: {len(cases)} cases on {len({c['date'] for c in cases})} dates, "
          f"{len({c[tagkey] for c in cases})} tags")
    if not cases:
        return None
    fast = [c for c in cases if c["fast"]]
    slow = [c for c in cases if not c["fast"]]
    print(f"  fast: {sum(c['away'] for c in fast)}/{len(fast)} away; "
          f"slower: {sum(c['away'] for c in slow)}/{len(slow)} away")
    sound = sum(c["fast"] == c["away"] for c in cases)
    movement = sum(c[move] == c["away"] for c in cases)
    disc = [c for c in cases if c["fast"] != c[move]]
    sw = sum(c["fast"] == c["away"] for c in disc)
    o, e, p = exchange(cases, lambda c: c[tagkey])
    o2, e2, p2 = exchange(cases, lambda c: (c[tagkey], c[move]))
    print(f"  correct: sound {sound}, movement {movement}; discordant {len(disc)}: "
          f"sound wins {sw}, movement wins {len(disc) - sw}")
    print(f"  within-tag exchange: expected {e:.4f}, P(>= {o}) = {p:.10f}")
    print(f"  within tag x descent: expected {e2:.4f}, P(>= {o2}) = {p2:.10f}")
    return dict(n=len(cases), dates=len({c['date'] for c in cases}), sound=sound,
                movement=movement, disc=len(disc), sound_wins=sw, p=p, p_strat=p2)


def by_date(cases, move="rec_desc"):
    print("  date        cases fast away sound move")
    for d in sorted({c["date"] for c in cases}):
        g = [c for c in cases if c["date"] == d]
        print(f"  {d}  {len(g):5d} {sum(c['fast'] for c in g):4d} {sum(c['away'] for c in g):4d}"
              f" {sum(c['fast'] == c['away'] for c in g):5d} {sum(c[move] == c['away'] for c in g):4d}")


def select_callers(rows, tags, dates, pairs, clicks, flagged, full_row=False, cue_window_only=False):
    """Caller-event selection (plan: 'Selecting caller events' and the
    duplicate block on A).  Return (dispositions, caller events, lost cases)."""
    disp = Counter()
    events = []
    for r in rows:
        if r["role"] != 1 or r["n"] < 5:
            continue
        if r["tag"] in DISPUTED and r["tag"] in dates:
            disp["clock disputed (133a/133b)"] += 1
            continue
        if r["tag"] not in tags:
            continue
        T = tags[r["tag"]]
        t1, t5 = r["times"][0], r["times"][4]
        i5 = k(t5)
        if eligibility_problem(r, clicks[r["tag"]], full_row):
            why = eligibility_problem(r, clicks[r["tag"]], full_row)
        elif not (4 <= i5 < T.end and T.covered(i5)) or T.descending(t1) is None:
            why = "coverage"
        elif not T.deep(i5):
            why = "shallow at t5"
        else:
            why = None
        if why:
            disp[why] += 1
            continue
        r = dict(r, i5=i5, exc=T.excursion_start(i5))
        events.append(r)
    events.sort(key=lambda r: (r["tag"], r["times"][0]))
    first = {}
    for r in events:
        first.setdefault((r["tag"], r["exc"]), r)
    chosen = [r for r in events if first[(r["tag"], r["exc"])] is r]
    disp["not first in excursion"] += len(events) - len(chosen)

    caller = []
    lost_cases = 0
    for r in chosen:
        T = tags[r["tag"]]
        lo = Decimal(r["exc"]) / FS
        cue_flagged = r["row"] in flagged and not cue_window_only
        if cue_flagged or touches(rows, flagged, r["tag"], lo, r["times"][4]):
            disp["blocked: cross-view duplicate"] += 1
            lost_cases += len(pairs[dates[r["tag"]]]) - 1
            continue
        disp["caller event"] += 1
        caller.append(dict(tag=r["tag"], row=r["row"], date=str(dates[r["tag"]]),
                           fast=int(sum(r["gaps"][:4]) < Decimal("0.5")),
                           desc=T.descending(r["times"][0]),
                           desc_round=T.descending(r["times"][0], rounding=True),
                           away=T.away(r["i5"]), t1=r["times"][0], t5=r["times"][4],
                           lo=lo, raw=r))
    return disp, caller, lost_cases


def touches(rows, flagged, tag, lo, hi):
    """A flagged row on `tag` starts between lo and hi."""
    return any(x["tag"] == tag and x["row"] in flagged and lo <= x["times"][0] <= hi for x in rows)


def self_test():
    rng = np.random.default_rng(1)
    p = rng.uniform(0, 30, 400)
    base = trailing_depth(p)
    for i in (10, 77, 200, 398):
        q = p.copy()
        q[i + 1:] = 1e6
        alt = trailing_depth(q)
        assert np.array_equal(base[:i + 1], alt[:i + 1], equal_nan=True), i

    class T:  # minimal stand-in using Tag.descending
        pass
    t = T()
    t.depth = base
    t1 = Decimal("25.37")
    before = Tag.descending(t, t1)
    q = p.copy()
    q[k(t1 - 1) + 1:] = -1e6
    t.depth = trailing_depth(q)
    assert Tag.descending(t, t1) == before
    assert k(Decimal("0.19999")) == 1 and k(Decimal("0.2")) == 2 and k(Decimal("0.29")) == 2
    # Caller eligibility uses nothing after the fifth click: a collision or a
    # non-positive gap on click 6+ must not reject the row (it did in v1).
    row = dict(row=10, times=[Decimal(x) for x in ("1.0", "1.1", "1.2", "1.3", "1.4", "1.5")],
               gaps=[Decimal("0.1")] * 4 + [Decimal("0.1")])
    other = [(Decimal("1.5005"), 11)]                       # hits click 6 only
    assert eligibility_problem(row, other) is None
    assert eligibility_problem(row, other, full_row=True) == "conflicting click"
    assert eligibility_problem(row, [(Decimal("1.4005"), 11)]) == "conflicting click"
    row6 = dict(row, gaps=[Decimal("0.1")] * 4 + [Decimal("0")])
    assert eligibility_problem(row6, []) is None
    assert eligibility_problem(row6, [], full_row=True) == "non-positive gap"
    # Same property through the whole cue-selection path: one excursion, two
    # role-1 openings; a role-2 click hits only click 6 of the first opening.
    sel = selection_fixture()
    assert sel(False) == [2], sel(False)
    assert sel(True) == [3], sel(True)            # v1 let click 6 pick the cohort
    # A flagged cue that starts in the last samples of a surface visit (before
    # the excursion start) must still be blocked (v1 let it through).
    assert sel.boundary(False) == [], sel.boundary(False)
    assert sel.boundary(True) == [5], sel.boundary(True)
    print("self-test passed: samples after the cutoff never enter depth or descent; k() floors;"
          " caller eligibility and cue selection ignore clicks after t5;"
          " flagged cues crossing the excursion start are blocked")


def selection_fixture():
    """Synthetic tag for the self-test: 50 m throughout except a 10-s surface visit
    at 300-310 s (index 3000-3100), 30 min long."""
    depth = np.full(18000, 50.0)
    depth[:4] = np.nan
    depth[3000:3100] = 2.0
    T = Tag.from_depth("tst1", depth)
    d = date(2000, 1, 1)

    def row(i, t1, gaps, role=1):
        gaps = [Decimal(g) for g in gaps]
        times = [Decimal(t1)]
        for g in gaps:
            times.append(times[-1] + g)
        return dict(row=i, tag="tst1", role=role, n=len(times), gaps=gaps, times=times)

    rows = [row(2, "100", ["0.1"] * 5), row(3, "120", ["0.2"] * 4),
            row(4, "100.5005", ["0.3"], role=2)]      # hits click 6 of row 2 (t=100.5)

    def sel(full_row):
        clicks = defaultdict(list)
        for r in rows:
            clicks[r["tag"]].extend((t, r["row"]) for t in r["times"])
        _, caller, _ = select_callers(rows, {"tst1": T}, {"tst1": d}, {d: ["tst1"]},
                                      clicks, set(), full_row)
        return [c["row"] for c in caller]

    def boundary(cue_window_only):
        # Visit ends at index 3100 (310.0 s). Row 5 starts at 309.95 s, fifth click
        # at 310.35 s (deep): its excursion starts after its first click.
        cue = row(5, "309.95", ["0.1"] * 4)
        assert T.excursion_start(k(cue["times"][4])) == 3100
        clicks = defaultdict(list)
        clicks["tst1"].extend((t, 5) for t in cue["times"])
        _, caller, _ = select_callers([cue], {"tst1": T}, {"tst1": d}, {d: ["tst1"]},
                                      clicks, {5}, False, cue_window_only)
        return [c["row"] for c in caller]
    sel.boundary = boundary
    return sel


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", type=Path)
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--full-row-eligibility", action="store_true",
                    help="earlier version: gap/conflict checks use clicks after t5")
    ap.add_argument("--cue-window-only", action="store_true",
                    help="earlier version: a flagged cue row that starts before the "
                         "excursion start is not blocked")
    args = ap.parse_args()
    self_test()
    if args.test:
        return
    ap_note = ("cue row blocked only if it starts after the excursion start (earlier version, v1)"
               if args.cue_window_only else "flagged cue rows always blocked (correction)")
    full_row = args.full_row_eligibility
    print("Duplicate block:", ap_note)
    print("Eligibility checks:", "full row (earlier version, v1)" if full_row
          else "first five clicks only (post hoc correction)")
    root = args.root
    dates = tag_dates(root)
    rows = dialogues(root)
    flagged = flag_duplicates(rows, dates)
    print(f"Cross-view duplicates: {len(flagged)} role-1 rows flagged (both sides)")
    local = {p.name[5:9] for p in (root / "S06").glob("sw1?_????prh10.mat")}
    bydate = defaultdict(list)
    for t, d in dates.items():
        if t in local:
            bydate[d].append(t)
    pairs = {d: sorted(v) for d, v in bydate.items() if len(v) >= 2}
    tags_used = {t for v in pairs.values() for t in v if t not in DISPUTED}
    for d, v in sorted(pairs.items()):
        print("Pair date", d, v, "(excluded: clock disputed)" if set(v) & set(DISPUTED) else "")
    tags = {t: Tag(root, t, f"{dates[t].year % 100:02d}") for t in sorted(tags_used)}
    clicks = defaultdict(list)
    for r in rows:
        clicks[r["tag"]].extend((t, r["row"]) for t in r["times"])

    # Clock offsets (B clock = A clock + offset)
    off = {}
    for d, v in sorted(pairs.items()):
        if set(v) & set(DISPUTED):
            continue
        for a, b in combinations(v, 2):
            o, best, bins = offsets(rows, a, b)
            mode = max(bins, key=lambda x: len(bins[x])) if bins else None
            near = {j: len(bins.get(mode + j, [])) for j in (-2, -1, 1, 2)} if bins else {}
            print(f"Offset {a}->{b}: {o if o is None else f'{o:.4f}'} s, modal links {best}, "
                  f"neighbours {near}")
            if o is not None:
                off[(a, b)], off[(b, a)] = o, -o

    # Caller candidates
    disp, caller, lost_cases = select_callers(rows, tags, dates, pairs, clicks, flagged, full_row,
                                              args.cue_window_only)
    total = sum(disp.values())
    print("\nCaller candidates (role-1, >=5 clicks):")
    for kx, v in sorted(disp.items()):
        print(f"  {kx}: {v}")
    print(f"  total {total}")
    print(f"Events blocked by duplicates among first eligible: {disp['blocked: cross-view duplicate']}"
          f" (removing {lost_cases} potential recipient cases before screening)")
    print(f"Events whose descent flag would differ under round(): "
          f"{sum(c['desc'] != c['desc_round'] for c in caller)} of {len(caller)}")

    # Recipient cases
    rdisp = Counter()
    cases = []
    for c in caller:
        d = dates[c["tag"]]
        for b in pairs[d]:
            if b == c["tag"]:
                continue
            if (c["tag"], b) not in off:
                rdisp["no clock anchor"] += 1
                continue
            o = off[(c["tag"], b)]
            t1b, t5b, lob = c["t1"] + o, c["t5"] + o, c["lo"] + o
            B = tags[b]
            i5 = k(t5b)
            if touches(rows, flagged, b, lob, t5b):
                rdisp["blocked: cross-view duplicate"] += 1
                continue
            if not (4 <= i5 < B.end and B.covered(i5)) or B.descending(t1b) is None:
                rdisp["recipient coverage"] += 1
                continue
            if not B.deep(i5):
                rdisp["recipient shallow at t5"] += 1
                continue
            rdisp["scored"] += 1
            cases.append(dict(tag=c["tag"], row=c["row"], rectag=b, date=c["date"], fast=c["fast"],
                              rec_desc=B.descending(t1b), caller_desc=c["desc"], away=B.away(i5),
                              caller_away=c["away"]))
    print("\nRecipient candidates (caller events x other tags that day):")
    for kx, v in sorted(rdisp.items()):
        print(f"  {kx}: {v}")
    print(f"  total {sum(rdisp.values())}")

    for c in caller:
        print(f"EVENT,{c['tag']},{c['row']},{c['date']},{c['fast']},{c['desc']},{c['away']}")
    for c in cases:
        print(f"CASE,{c['tag']},{c['row']},{c['rectag']},{c['fast']},{c['rec_desc']},"
              f"{c['caller_desc']},{c['away']}")

    # Primary
    prim = score("PRIMARY recipient cases", cases)
    by_date(cases)
    counts = Counter(c["date"] for c in cases)
    if counts:
        dom = max(sorted(counts), key=lambda d: counts[d])
        drop = score(f"Drop dominant date {dom}", [c for c in cases if c["date"] != dom])
    one = []
    seen = set()
    for c in sorted(cases, key=lambda c: (c["tag"], c["row"], c["rectag"])):
        if (c["tag"], c["row"]) not in seen:
            seen.add((c["tag"], c["row"]))
            one.append(c)
    score("One recipient per caller event", one)
    score("Rival: caller's own descent as the movement rule", cases, move="caller_desc")
    later_cases = [c for c in cases if c["tag"] in LATER]
    score("Recipient cases, later tags only", later_cases)
    score("Recipient cases, development tags only", [c for c in cases if c["tag"] not in LATER])

    # Positive control
    ctrl = [dict(c, rectag=c["tag"], rec_desc=c["desc"]) for c in caller if c["tag"] in LATER]
    # Caller-side only: "movement" here is the caller's OWN descent (rec_desc = desc).
    pc = score("POSITIVE CONTROL caller rule on later tags (movement = caller's own descent)", ctrl)
    if ctrl:
        by_date(ctrl)
    dev = [dict(c, rectag=c["tag"], rec_desc=c["desc"]) for c in caller if c["tag"] not in LATER]
    score("Caller rule on development tags (W02 reconstruction, not a test; "
          "movement = caller's own descent)", dev)
    manifest = Path(__file__).with_name("dive-events.csv")
    with manifest.open() as f:
        w02 = {int(r["dialogue_row"]) for r in csv.DictReader(f)}
    print(f"  dev events also in W02 manifest: {sum(c['row'] in w02 for c in caller)} of {len(dev)}")

    # Verdict
    print("\nVERDICT")
    if prim is None or prim["n"] < 10 or prim["dates"] < 2:
        print("  recipient: EVIDENCE GAP (fewer than 10 scored cases on 2 dates)")
    else:
        ok = prim["p_strat"] <= .05 and prim["sound_wins"] > prim["disc"] - prim["sound_wins"]
        ok_drop = drop is not None and drop["p_strat"] <= .05 and \
            drop["sound_wins"] > drop["disc"] - drop["sound_wins"]
        print("  recipient:", "SUPPORTED" if ok and ok_drop else "FAILED")
    if pc is None or pc["n"] < 8:
        print("  positive control: INCONCLUSIVE (fewer than 8 later caller events)")
    else:
        print("  positive control:", "TRANSFERS" if pc["p"] <= .05 else "DOES NOT TRANSFER")


if __name__ == "__main__":
    main()
