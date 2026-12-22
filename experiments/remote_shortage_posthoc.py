"""Usage: python3 -I experiments/remote_shortage_posthoc.py DATA_DIR [--test | --c2 | --c3 | --insert | --dates | --overlap | --ipi-agree | --echo | --sep | --insert-late | --tags]

This script is post hoc, added after scoring; criteria frozen in remote-shortage-posthoc-plan.md before running.
Checks A, B1, B2, C and D of that plan try to break T-1056's scored result with two rivals: the
censoring rule removing quick starts, and missed or merged annotations. Imports remote_shortage.py
(the frozen scorer) unchanged and reuses its parser, IPI estimator, identity rule, timelines, model
and rotations. DATA_DIR is the scorer's. Nothing is written.

--test runs the self-tests of the new pieces (no recordings needed). --c2 and --c3 run only the addenda
written after the post hoc run and before running them, in remote-shortage-checks.md: C2 is check C with
T-404's click-by-click grouping, C3 asks whether C2's candidates carry a listener's IPI.

--insert, --dates, --overlap and --ipi-agree were added after an internal review before merging; the
reviewer's figures came first. They are sensitivity analyses with no criterion and never change the frozen
verdict. --insert adds C3's listener-like groups to the timelines as codas. --dates groups by the recording
dates documented in S120's IPI_dataset.xlsx (DATA_DIR/S120, checked by SHA-256; needs openpyxl). --overlap
reports own overlaps per listener and drops listeners. --ipi-agree compares per-coda IPIs with the
independent recount, remote_shortage_check.py. --echo runs Addendum E (in remote-shortage-checks.md, written
before it ran): which inserted groups replicate an earlier annotated coda's gaps, and --insert without them. --sep
runs Addendum F (written before it ran): the primary with the cue separation raised from 0.10 ms. --insert-late
runs Addendum G (written before it ran): the --insert variants with the cue window (0.25, 2]. --tags runs Addendum H
(written before it ran): the whole remote pipeline on T-738's 19 S04 tag clips, blind to Focal until the last step.
"""

import argparse
import bisect
import itertools
import math
import re
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

import numpy as np
import openpyxl
from scipy.ndimage import maximum_filter1d
from scipy.signal import find_peaks

sys.path.insert(0, str(Path(__file__).parent))
import remote_shortage as rs
import remote_shortage_check as rc

# A: time from the latest other annotated end to a coda's start (s), as (lo, hi]
A_BINS = ((0, 0.25), (0.25, 2), (2, 4), (4, 10), (10, math.inf))
A_LIMIT = 1.5  # unreliable share in (0.25, 2] against (2, 10]
# B1: an unknown coda with an IPI within this many ms of the centre is the listener's own
B1_NEAR = 0.10
# C: click detection (T-404's reply_gap_audio.py, with this plan's parameters) and timing bins (s)
WINDOW, SPACING, PERCENTILE = 0.002, 0.030, 10
GROUP_GAP, CLICKS, SPAN, WIDEN = 0.7, (3, 15), 3.0, 0.05
C_BINS = ((0, 0.25), (0.25, 2), (2, 4), (4, 10))
C_COUNT, C_RATE = 13, 1.5  # (0.25, 2] needs >= the deficit E_own - O and >= 1.5 times the (2, 4] rate
# D: possible merged rows
MERGED_GAP, MERGED_FACTOR = 1.0, 3
# Post-review modes. --insert: a group starting within TAIL s after the end of an annotated coda of the same
# voice may be its tail or echo. --dates: S120's workbook and, for reconciliation, the reviewer's dates (some
# inferred from neighbouring file numbers).
TAIL = 0.3
S120 = "8e54f3e28d422e004c0f9be8ede57bc4be7744584ef63f45cf6561229749927e"
REVIEWER_DATES = {
    "CETI22-027": "2022-07-09", "CETI23-037": "2023-02-26", "CETI23-109": "2023-03-04", "CETI23-157": "2023-03-07",
    "CETI23-164": "2023-03-07/08", "CETI23-184": "2023-03-10", "CETI23-203": "2023-03-11", "CETI23-203b": "2023-03-11",
    "CETI23-205": "2023-03-13", "CETI23-213": "2023-03-13", "CETI23-222": "2023-03-13", "CETI23-223": "2023-03-13",
    "CETI23-224": "2023-03-13", "CETI23-225": "2023-03-13", "CETI23-232": "2023-03-15", "CETI23-239": "2023-03-15",
}  # fmt: skip
# Addendum E (--echo): a replica repeats >= ECHO_RUN consecutive gaps, each within ECHO_TOL s, of an annotated coda
# that started ECHO_LAG s earlier
ECHO_LAG, ECHO_TOL, ECHO_RUN = (0.01, 3.0), 0.002, 3
# Addendum F (--sep): cue separations (ms) and the HR the shortage must stay below at 0.30 and 0.50 ms
SEP_SWEEP, SEP_LIMIT = (0.15, 0.20, 0.30, 0.50), 0.70
# Addendum H (--tags): T-738's labelled HR and clip jackknife on the same clips, and its sample row count
T738_REF, T738_ROWS = (0.430, 1.064), 515


def bin_of(age, bins):
    """Index of the (lo, hi] bin holding age, or None (no earlier end, zero, or beyond the last bin)."""
    if age is None:
        return None
    return next((k for k, (lo, hi) in enumerate(bins) if lo < age <= hi), None)


def age_at(ends, t):
    """t minus the latest of the sorted ends at or before t; None if there is none."""
    k = bisect.bisect_right(ends, t)
    return t - ends[k - 1] if k else None


def exposure(spans, duration, bins):
    """Seconds spent in each bin of time since the latest annotated end, over [0, duration] while no
    annotated row (start to last click) is running. Before the first row there is no earlier end."""
    out = [0.0] * len(bins)
    block = None

    def gap(g):
        for k, (lo, hi) in enumerate(bins):
            out[k] += max(0.0, min(hi, g) - lo)

    for a, b in sorted(spans):
        if block is not None and a > block:
            gap(a - block)
        block = b if block is None else max(block, b)
    if block is not None and duration > block:
        gap(duration - block)
    return out


def grouped(times, split):
    """Groups of times (gaps <= GROUP_GAP, never where split(previous, next)) with CLICKS picks, at most SPAN s long."""
    groups, cur = [], []
    for t in times:
        if cur and (t - cur[-1] > GROUP_GAP or split(cur[-1], t)):
            groups.append(cur)
            cur = []
        cur.append(t)
    if cur:
        groups.append(cur)
    return [g for g in groups if CLICKS[0] <= len(g) <= CLICKS[1] and g[-1] - g[0] <= SPAN]


def candidates(picks, spans):
    """C: groups of all picks that touch no span +- WIDEN."""
    return [
        g
        for g in grouped(picks, lambda a, b: False)
        if not any(g[0] <= b + WIDEN and g[-1] >= a - WIDEN for a, b in spans)
    ]


def loose(picks, spans):
    """C2 (T-404's click-by-click rule): drop picks within WIDEN of a span, regroup the rest, never across a span."""
    free = [t for t in picks if not any(a - WIDEN <= t <= b + WIDEN for a, b in spans)]
    return grouped(free, lambda t1, t2: any(t1 < a - WIDEN and b + WIDEN < t2 for a, b in spans))


def merged_row(times):
    gaps = [float(b - a) for a, b in itertools.pairwise(times)]
    return max(gaps) > MERGED_GAP or max(gaps) > MERGED_FACTOR * rs.median(gaps)


# ---------------------------------------------------------------- B: timelines with re-roled unknown codas


def never(c, centre):
    return False


def b1(c, centre):
    return c["ipi"] is not None and abs(c["ipi"] - centre) <= B1_NEAR


def b2(c, centre):
    return True


def timelines(oc, recs, as_own, extra=None, sep=rs.SEP):
    """The scorer's timelines() under its primary rule, except that an unknown coda c with
    as_own(c, centre) is the listener's own coda; the other unknown codas still censor. extra (--insert):
    codas added per recording; listeners still come from the annotated codas alone. sep (--sep): cue separation
    in ms; a cue closer than sep to the centre becomes unknown."""
    rows, tdate, unknown, found = [], {}, {}, []
    for name in sorted(recs):
        codas = recs[name]
        if extra:
            codas = sorted(codas + extra.get(name, []), key=lambda c: (c["times"][0], c["line"]))
        for centre, width in rs.listeners(recs[name]):
            tag = f"{name} {centre:.3f}"
            tdate[tag], unknown[tag], n = rs.encounter(name), [], Counter()
            for c in codas:
                r = rs.role(c, centre, rs.PRIMARY[2])
                if r == "unknown" and as_own(c, centre):
                    r = "own"
                if r == "cue" and abs(c["ipi"] - centre) < sep:
                    r = "unknown"
                n[r] += 1
                if r == "unknown":
                    unknown[tag].append(int(c["times"][0] * oc.U))
                else:
                    rows.append(rs.make(oc, c, tag, int(r == "own"), tdate[tag]))
            unknown[tag].sort()
            found.append((name, tag, centre, width, n))
    return rows, tdate, unknown, found


def rotated(oc, ivs, ctx, own, lo_cue=0):
    """E_rot and the rotated cue betas over T-465's 499 seeded rotations, as in the scorer's run(); lo_cue as in
    T-465's design() (--insert-late: the (0.25, 2] window)."""
    rsets = oc.risk_sets(ivs)
    rot_z, betas = [0] * len(rsets), []
    for rot in oc.rotation_shifts(ctx, oc.ROTATIONS):
        Dr = oc.design(ivs, rsets, {t: sorted(rot[t].values()) for t in ctx}, own, lo_cue=lo_cue)
        rot_z = [a + X[pos][0] for a, (_, X, pos) in zip(rot_z, Dr)]
        betas.append(oc.fit(Dr, oc.FULL)[0])
    return sum(rot_z) / len(betas), betas


def primary(oc, label, rows, tdate, unknown, found, lo_cue=0):
    """The scorer's primary block (its run(), rotations included) on the given timelines; lo_cue > 0 drops cue ends
    in the first lo_cue ticks, as the scorer's reported (0.25, 2] window row. Returns HR, p_lower and the encounter
    jackknife interval of the HR."""
    ivs, why, ctx, cause = rs.silences(oc, rows, tdate, unknown)
    oth, own = rs.clocks(oc, ctx)
    E_rot, betas = rotated(oc, ivs, ctx, own, lo_cue)

    def build(iv):
        return oc.design(iv, oc.risk_sets(iv), oth, own, lo_cue=lo_cue)

    D = build(ivs)
    O, E_own = oc.observed(D), oc.e_own(D)
    print(
        f"== {label}: listeners {len(found)}; own {sum(x[4]['own'] for x in found)}, cue "
        f"{sum(x[4]['cue'] for x in found)}, unknown {sum(x[4]['unknown'] for x in found)}"
    )
    print("own codas: " + ", ".join(f"{k} {why[k]}" for k in oc.REASONS) + f"; sum {sum(why.values())}")
    print(
        f"silences {len(ivs)}, events {len(D)}, censored {len(ivs) - len(D)} ("
        + ", ".join(f"{k} {cause[k]}" for k in ("cluster end", "unknown coda", "other"))
        + ")"
    )
    print(f"O {O}; E_own {E_own:.6f} (O/E_own {rs.ratio(O, E_own)}); E_rot {E_rot:.6f} (O/E_rot {rs.ratio(O, E_rot)})")
    v, _ = rs.decide(oc, ivs, D, build, E_rot, betas)
    print(f"frozen decision rule applied to this variant (reported only): {v}")
    beta = oc.fit(D, oc.FULL)[0]
    R = len(betas)
    p_lower = (1 + sum(b <= beta for b in betas)) / (1 + R)
    se = rs.jackknife(oc, ivs, build)
    return math.exp(beta), p_lower, (math.exp(beta - 1.96 * se), math.exp(beta + 1.96 * se))


# ---------------------------------------------------------------- checks


def check_a(recs, names):
    print(f"== A. Reliability by timing: codas in the {len(names)} recordings with a listener")
    n, bad, none = [0] * len(A_BINS), [0] * len(A_BINS), Counter()
    for name in names:
        for c in recs[name]:
            ends = sorted(o["times"][-1] for o in recs[name] if o is not c)
            k = bin_of(age_at(ends, c["times"][0]), A_BINS)
            if k is None:
                none[c["reliable"]] += 1
                continue
            n[k] += 1
            bad[k] += not c["reliable"]
    for (lo, hi), a, b in zip(A_BINS, n, bad):
        print(f"  ({lo}, {hi}] s: codas {a}, without a reliable IPI {b}, share {rs.ratio(b, a)}")
    print(f"  no earlier end (or zero gap): codas {sum(none.values())}, without a reliable IPI {none[False]}")
    quick = bad[1] / n[1]
    later = (bad[2] + bad[3]) / (n[2] + n[3])
    against = quick > A_LIMIT * later
    print(
        f"  criterion: share in (0.25, 2] {quick:.6f} against {A_LIMIT} x share in (2, 10] "
        f"({bad[2] + bad[3]}/{n[2] + n[3]} = {later:.6f}; limit {A_LIMIT * later:.6f}): "
        f"{'COUNTS AGAINST the result' if against else 'does not count against the result'}"
    )
    return against


def detected(data, recs, names, group):
    """Per recording with a listener: name, band-passed signal, rate, picks, candidates (group(picks, rows)),
    sorted annotated ends and C's exposure per bin."""
    digests = {k: v for k, v in rs.manifest("paired-opening.sha256").items() if k.startswith("Remote/")}
    for name in names:
        y, rate = rs.prep(rs.checked(data / f"Remote/{name}.WAV", digests[f"Remote/{name}.WAV"]))
        env = np.abs(y)
        maxed = maximum_filter1d(env, 2 * round(WINDOW * rate) + 1)
        clicks = np.array([float(t) for c in recs[name] for t in c["times"]])
        index = np.round(clicks * rate).astype(int)
        threshold = np.percentile(maxed[index[(index >= 0) & (index < len(env))]], PERCENTILE)
        picks = find_peaks(env, height=threshold, distance=round(SPACING * rate))[0] / rate
        spans = [(float(c["times"][0]), float(c["times"][-1])) for c in recs[name]]
        ends = sorted(b for _, b in spans)
        yield name, y, rate, picks, group(picks, spans), ends, exposure(spans, len(y) / rate, C_BINS)


def check_c(data, recs, names, group=candidates, label="C. Unannotated click groups"):
    print(
        f"== {label} in the {len(names)} recordings with a listener (threshold: "
        f"{PERCENTILE}th percentile of annotated clicks' +-{WINDOW * 1000:g} ms peak levels)"
    )
    count, expo, other = [0] * len(C_BINS), [0.0] * len(C_BINS), Counter()
    for name, y, rate, picks, groups, ends, ex in detected(data, recs, names, group):
        bins = [bin_of(age_at(ends, g[0]), C_BINS) for g in groups]
        for k in bins:
            if k is None:
                other[name] += 1
            else:
                count[k] += 1
        expo = [a + b for a, b in zip(expo, ex)]
        print(
            f"  {name}: duration {len(y) / rate:.1f} s, picks {len(picks)}, candidates {len(groups)}; per bin "
            + ", ".join(f"{sum(k == j for k in bins)} in {e:.1f} s" for j, e in enumerate(ex))
            + f"; outside the bins {other[name]}"
        )
    rates = [c / e if e else math.nan for c, e in zip(count, expo)]
    for (lo, hi), c, e, r in zip(C_BINS, count, expo, rates):
        print(f"  ({lo}, {hi}] s: candidates {c}, exposure {e:.3f} s, rate {r:.6f} per s")
    print(f"  candidates outside the bins (no earlier end, or more than 10 s after it): {sum(other.values())}")
    against = count[1] >= C_COUNT and rates[1] >= C_RATE * rates[2]
    print(
        f"  criterion: (0.25, 2] holds {count[1]} candidates (needs >= {C_COUNT}) and its rate is "
        f"{rs.ratio(rates[1], rates[2])} times that of (2, 4] (needs >= {C_RATE}): "
        f"{'COUNTS AGAINST the result' if against else 'does not count against the result'}"
    )
    return against


def c3_class(y, rate, group, centres):
    """C3: 'short' (< MIN_CLICKS picks), 'unreliable', 'reliable' or 'listener-like' (reliable and within the
    scorer's own window of a listener centre), with the scorer's IPI estimator on the picks as click times."""
    if len(group) < rs.MIN_CLICKS:
        return "short"
    ipi, agree, _ = rs.coda_ipi(y, rate, group)
    if ipi is None or agree < rs.MIN_AGREE:
        return "unreliable"
    return "listener-like" if any(abs(ipi - m) <= rs.PRIMARY[2] for m in centres) else "reliable"


def check_c3(data, recs, names):
    print(
        f"== C3. Are C2's candidates listener-like? Candidates with >= {rs.MIN_CLICKS} picks; reliable: click "
        f"agreement >= {rs.MIN_AGREE}; listener-like: reliable and within {rs.PRIMARY[2]} ms of a listener centre"
    )
    kinds = ("listener-like", "reliable")
    count = {k: [0] * len(C_BINS) for k in kinds}
    expo, total = [0.0] * len(C_BINS), Counter()
    for name, y, rate, _, groups, ends, ex in detected(data, recs, names, loose):
        centres = [m for m, _ in rs.listeners(recs[name])]
        here = {k: [0] * len(C_BINS) for k in kinds}
        seen = Counter()
        for g in groups:
            cls = c3_class(y, rate, g, centres)
            seen[cls] += 1
            b = bin_of(age_at(ends, g[0]), C_BINS)
            if b is None:
                seen[f"{cls} outside the bins"] += 1
                continue
            if cls == "listener-like":
                here["listener-like"][b] += 1
            if cls in kinds:
                here["reliable"][b] += 1
        total.update(seen)
        expo = [a + b for a, b in zip(expo, ex)]
        for k in kinds:
            count[k] = [a + b for a, b in zip(count[k], here[k])]
        print(
            f"  {name}: centres {', '.join(f'{m:.3f}' for m in centres)}; candidates {len(groups)}, short "
            f"{seen['short']}, unreliable {seen['unreliable']}, reliable {seen['reliable'] + seen['listener-like']} "
            f"(listener-like {seen['listener-like']}); per bin listener-like/reliable "
            + ", ".join(f"{a}/{b}" for a, b in zip(here["listener-like"], here["reliable"]))
        )
    for j, (lo, hi) in enumerate(C_BINS):
        e = expo[j]
        print(
            f"  ({lo}, {hi}] s: exposure {e:.3f} s; listener-like {count['listener-like'][j]}, rate "
            f"{count['listener-like'][j] / e:.6f} per s; all reliable {count['reliable'][j]}, rate "
            f"{count['reliable'][j] / e:.6f} per s"
        )
    print(
        f"  all candidates: short {total['short']}, unreliable {total['unreliable']}, reliable "
        f"{total['reliable'] + total['listener-like']} (listener-like {total['listener-like']}); outside the bins: "
        f"listener-like {total['listener-like outside the bins']}, other reliable "
        f"{total['reliable outside the bins']}"
    )
    against = count["listener-like"][1] >= C_COUNT
    print(
        f"  criterion: (0.25, 2] holds {count['listener-like'][1]} listener-like candidates (counts against if "
        f">= {C_COUNT}): {'COUNTS AGAINST the result' if against else 'does not count against the result'}"
    )
    return against


def check_d(recs, names, rows, ivs):
    print(
        f"== D. Possible merged rows: largest inter-click gap > {MERGED_GAP:g} s or > {MERGED_FACTOR} x the "
        "row's median gap (reported only)"
    )
    own = {r["line"] for r in rows if r["focal"] == 1}
    ends = {v["target"] for v in ivs if v["event"]}
    total = Counter()
    for name in sorted(recs):
        flagged = [c for c in recs[name] if merged_row(c["times"])]
        if not flagged:
            continue
        k_own = sum(c["line"] in own for c in flagged)
        k_end = sum(c["line"] in ends for c in flagged)
        listed = name in names
        total.update(rows=len(flagged), own=k_own, end=k_end, listener=len(flagged) * listed)
        print(
            f"  {name}{' (has a listener)' if listed else ''}: rows {len(flagged)} of {len(recs[name])} "
            f"(sheet rows {', '.join(str(c['row']) for c in flagged)}); own codas of a listener {k_own}, "
            f"of which end that listener's silence {k_end}"
        )
    print(
        f"  all: rows {total['rows']} of {sum(map(len, recs.values()))}, {total['listener']} in the recordings "
        f"with a listener; own codas of a listener {total['own']}, of which end a silence (event) {total['end']}"
    )


def setup(oc, data):
    recs = rs.load(data)
    rows, tdate, unknown, found = timelines(oc, recs, never)
    assert rows == rs.timelines(oc, recs)[0]
    names = sorted({x[0] for x in found})
    print(
        f"inputs: t465/own_cycle.py and the 66 Remote files match their SHA-256; codas {sum(map(len, recs.values()))}; "
        f"recordings with a listener {len(names)}"
    )
    return recs, rows, tdate, unknown, names


def run_c2(oc, data):
    recs, *_, names = setup(oc, data)
    c = check_c(data, recs, names, loose, "C2. Unannotated click groups, click by click (addendum)")
    print(f"READING C2: {'weakened by C2' if c else 'survives C2'}; the frozen verdict stays supported")


def run_c3(oc, data):
    recs, *_, names = setup(oc, data)
    c = check_c3(data, recs, names)
    print(f"READING C3: {'weakened by C3' if c else 'survives C3'}; the frozen verdict stays supported")


# ---------------------------------------------------------------- added after an internal review before merging


def tail(c, codas):
    """--insert: c starts within TAIL s after the end of an annotated coda whose IPI lies within the own window of c's."""
    s = float(c["times"][0])
    return any(
        o["ipi"] is not None and abs(o["ipi"] - c["ipi"]) <= rs.PRIMARY[2] and 0 <= s - float(o["times"][-1]) <= TAIL
        for o in codas
    )


def listener_like(data, recs, names):
    """--insert and --echo: C3's listener-like groups as codas through the scorer's coda(), with the recording's
    sorted annotated ends and listener centres."""
    line = 1 + sum(map(len, recs.values()))
    for name, y, rate, _, groups, ends, _ in detected(data, recs, names, loose):
        centres = [m for m, _ in rs.listeners(recs[name])]
        for g in groups:
            if c3_class(y, rate, g, centres) != "listener-like":
                continue
            secs = [float(t) for t in g]
            times = [round(Fraction(repr(s)), 12) for s in secs]
            c = rs.coda(y, rate, secs, name=name, row=None, line=line, times=times)
            assert c["reliable"]
            line += 1
            yield name, c, ends, centres


def run_insert(oc, data, late=False):
    """--insert; late (--insert-late, Addendum G): the same insertions scored with the cue window (0.25, 2]."""
    recs, rows, tdate, unknown, names = setup(oc, data)
    lo_cue = oc.CUE // 8 if late else 0
    if late:
        ivs, _, ctx, _ = rs.silences(oc, rows, tdate, unknown)
        D = oc.design(ivs, oc.risk_sets(ivs), *rs.clocks(oc, ctx), lo_cue=lo_cue)
        base = (oc.observed(D), f"{oc.e_own(D):.6f}", f"{math.exp(oc.fit(D, oc.FULL)[0]):.6f}")
        assert base == (18, "29.069345", "0.458684"), base
        print(
            "== Addendum G: the --insert variants with the cue window (0.25, 2] (the scorer's lo_cue = CUE // 8). "
            f"Without insertions this reproduces the scored run's (0.25, 2] row: O {base[0]}, E_own {base[1]}, "
            f"HR {base[2]}"
        )
    else:
        print(
            "== Insertion, added after an internal review before merging; the reviewer's figures came first. C3's "
            "listener-like groups in every bin enter the timelines as codas through the scorer's coda() and role(); "
            f"tail: starts within {TAIL} s after the end of an annotated coda with an IPI within {rs.PRIMARY[2]} ms"
        )
    extra = {}
    for name, c, ends, centres in listener_like(data, recs, names):
        extra.setdefault(name, []).append(c)
        secs = [float(t) for t in c["times"]]
        age = age_at(ends, secs[0])
        print(
            f"  {name} at {secs[0]:.3f} s: picks {c['n']}, IPI {c['ipi']:.4f} ms (listener "
            f"{min(centres, key=lambda m: abs(m - c['ipi'])):.3f}), "
            + ("no earlier annotated end" if age is None else f"{age:.3f} s after the latest annotated end")
            + f", tail {'yes' if tail(c, recs[name]) else 'no'}"
        )
    clean = {n: [c for c in cs if not tail(c, recs[n])] for n, cs in extra.items()}
    out = {}
    for label, add in (("all listener-like groups added", extra), ("tails left out", clean)):
        k = sum(map(len, add.values()))
        label = f"{label} ({k} groups)" + (", cue window (0.25, 2]" if late else "")
        out[label] = primary(oc, label, *timelines(oc, recs, never, add), lo_cue=lo_cue)
    if late:
        hr, _, (lo, hi) = next(iter(out.values()))
        within = hr < 0.70 and hi < 1
        print(
            f"READING G (reported only; the frozen verdict stays supported): with all 25 groups and the (0.25, 2] "
            f"window HR {hr:.6f} ({lo:.6f} to {hi:.6f}); "
            + (
                "below 0.70 with an upper bound below 1, so the insertion sensitivity comes from the first 0.25 s"
                if within
                else "not below 0.70 with an upper bound below 1, so the insertion sensitivity extends into (0.25, 2]"
            )
        )


def replica_run(times, src):
    """--echo: (run, i, j) for the longest run of consecutive gaps of times that each agree within ECHO_TOL with the
    gaps of src at one alignment; the run starts at click i of times and click j of src."""
    a = [float(t2 - t1) for t1, t2 in itertools.pairwise(times)]
    b = [float(t2 - t1) for t1, t2 in itertools.pairwise(src)]
    best = (0, None, None)
    for k in range(1 - len(a), len(b)):
        run = 0
        for i in range(len(a)):
            if 0 <= i + k < len(b) and abs(a[i] - b[i + k]) <= ECHO_TOL:
                run += 1
                if run > best[0]:
                    best = (run, i - run + 1, i + k - run + 1)
            else:
                run = 0
    return best


def run_echo(oc, data):
    recs, *_, names = setup(oc, data)
    print(
        "== Addendum E: are the inserted groups echoes? A replica repeats >= "
        f"{ECHO_RUN} consecutive pick gaps, each within {ECHO_TOL * 1000:g} ms, of an annotated coda of any voice that "
        f"started {ECHO_LAG[0]}-{ECHO_LAG[1]} s earlier. Per candidate: bin, picks, IPI; the latest annotated end "
        "before it and that coda's role for the listener; replica, source row and delay"
    )
    keep, n_bin, n_rep = {}, Counter(), Counter()
    for name, c, ends, centres in listener_like(data, recs, names):
        s = float(c["times"][0])
        centre = min(centres, key=lambda m: abs(m - c["ipi"]))
        age = age_at(ends, s)
        b = bin_of(age, C_BINS)
        where = "outside the bins" if b is None else f"({C_BINS[b][0]}, {C_BINS[b][1]}]"
        last = max(
            (o for o in recs[name] if o["times"][-1] <= c["times"][0]), key=lambda o: o["times"][-1], default=None
        )
        srcs = [(replica_run(c["times"], o["times"]), o) for o in recs[name]]
        srcs = [x for x in srcs if ECHO_LAG[0] <= s - float(x[1]["times"][0]) <= ECHO_LAG[1]]
        (run, i, j), src = max(srcs, key=lambda x: (x[0][0], x[1]["times"][0]), default=((0, None, None), None))
        rep = run >= ECHO_RUN
        n_bin[where] += 1
        n_rep[where] += rep
        if not rep:
            keep.setdefault(name, []).append(c)
        print(
            f"  {name} at {s:.3f} s: bin {where}, picks {c['n']}, IPI {c['ipi']:.4f} ms (listener {centre:.3f}); "
            + (
                "no earlier annotated end"
                if last is None
                else f"latest end {age:.3f} s before, sheet row {last['row']}, "
                f"{rs.role(last, centre, rs.PRIMARY[2])} for the listener"
            )
            + (
                f"; REPLICA of sheet row {src['row']} ({run} gaps), delay "
                f"{float(c['times'][i] - src['times'][j]):.3f} s"
                if rep
                else f"; not a replica (longest run {run} gaps)"
            )
        )
    for where in sorted(n_bin):
        print(f"  {where}: candidates {n_bin[where]}, replicas {n_rep[where]}")
    cue = [f"({lo}, {hi}]" for lo, hi in C_BINS[:2]]
    y, x = sum(n_bin[w] for w in cue), sum(n_rep[w] for w in cue)
    primary(
        oc, f"non-replica candidates added ({sum(map(len, keep.values()))} groups)", *timelines(oc, recs, never, keep)
    )
    print(
        f"READING E (reported only; the frozen verdict stays supported): {x} of {y} candidates in the cue window "
        "(0, 2] are replicas; "
        + (
            "at least half, so the page reports the non-replica insertion as the main missed-coda sensitivity"
            if 2 * x >= y
            else "fewer than half, so the page keeps the full insertion"
        )
    )


def run_sep(oc, data):
    recs, *_ = setup(oc, data)
    print(
        "== Addendum F: cue separation raised from 0.10 ms; a cue closer than the new separation to the listener's "
        "centre becomes unknown and censors. Listeners are unchanged"
    )
    hr = {}
    for sep in SEP_SWEEP:
        hr[sep] = primary(oc, f"cue separation {sep:.2f} ms", *timelines(oc, recs, never, sep=sep))[0]
    held = all(hr[s] < SEP_LIMIT for s in (0.30, 0.50))
    print(
        "READING F (reported only; the frozen verdict stays supported): HR "
        + ", ".join(f"{hr[s]:.6f} at {s:.2f} ms" for s in SEP_SWEEP)
        + f"; {'below' if held else 'not below'} {SEP_LIMIT} at 0.30 and 0.50 ms, so cue codas close to the "
        + f"listener's interval {'do not carry' if held else 'may carry'} the result"
    )


def s04_codas(data):
    """--tags: T-738's 19 S04 clips as remote recordings. Codas are worksheet rows (first sheet, after the header)
    with >= 2 click times from column 4 on, ordered by first click; IPI and reliability from the FLAC with the
    scorer's prep() and coda(). Focal is kept for the last step only. Inputs are checked as in the scorer's s04_check."""
    digests = rs.manifest("inputs.sha256") | rs.manifest("may-audio.sha256")
    digests |= {f"S04/{k}": v for k, v in rs.manifest("sensor-shape.sha256").items()}
    recs, line = {}, 1
    for tag, clip in rs.S04_CLIPS:
        name = f"{tag}_Coda_{clip}"
        sheet = rs.xlrd.open_workbook(rs.checked(data / f"S04/{name}.xls", digests[f"S04/{name}.xls"])).sheet_by_index(
            0
        )
        y, rate = rs.prep(rs.checked(data / f"S04/{name}.flac", digests[f"S04/{name}.flac"]))
        raw = []
        for r in range(1, sheet.nrows):
            seconds = [float(v) for v in sheet.row_values(r)[4:] if v != ""]
            if len(seconds) >= 2:
                raw.append((seconds[0], r, seconds, {1.0: 1, 0.0: 0}.get(sheet.cell_value(r, 1))))
        recs[name] = []
        for _, r, seconds, focal in sorted(raw, key=lambda x: x[:2]):
            times = [round(Fraction(repr(s)), 12) for s in seconds]
            recs[name].append(rs.coda(y, rate, seconds, name=name, row=r + 1, line=line, times=times, focal=focal))
            line += 1
    n = sum(map(len, recs.values()))
    assert n == T738_ROWS, n  # T-738's sample rows, as the scorer's gate 4 prints
    return recs


def tag_block(oc, label, rows, tdate, unknown):
    """The scorer's report() (encounter = clip) on the given rows; returns HR or None when there is no event."""
    ivs, _, ctx, cause = rs.silences(oc, rows, tdate, unknown)
    oth, own = rs.clocks(oc, ctx)

    def build(iv):
        return oc.design(iv, oc.risk_sets(iv), oth, own)

    D = build(ivs)
    print(
        f"-- {label}: listeners {len({r['tag'] for r in rows})}; censored: "
        + ", ".join(f"{k} {cause[k]}" for k in ("cluster end", "unknown coda", "other"))
    )
    if not D:
        print(f"  {label}: silences {len(ivs)}, events 0")
        return None
    rs.report(oc, label, ivs, build)
    return math.exp(oc.fit(D, oc.FULL)[0])


def run_tags(oc, data):
    recs = s04_codas(data)
    print(
        f"inputs: t465/own_cycle.py and the {len(recs)} S04 clips and worksheets match their SHA-256; codas "
        f"{sum(map(len, recs.values()))}, reliable {sum(c['reliable'] for v in recs.values() for c in v)}"
    )
    print(
        "== Addendum H: the remote pipeline run blind on T-738's S04 tag clips. Each clip is one recording and one "
        "encounter, so 'encounter jackknife' below is the clip jackknife. Focal is not read until the labels step"
    )
    rows, tdate, unknown, found = rs.timelines(oc, recs)
    for name in recs:
        here = [x for x in found if x[0] == name]
        print(
            f"  {name}: codas {len(recs[name])}, reliable {sum(c['reliable'] for c in recs[name])}; "
            + (
                "; ".join(
                    f"listener {m:.3f} (width {w:.4f}): own {n['own']}, cue {n['cue']}, unknown {n['unknown']}"
                    for _, _, m, w, n in here
                )
                or "no listener"
            )
        )
    print(
        f"  listeners {len(found)} in {len({x[0] for x in found})} clips; own {sum(x[4]['own'] for x in found)}, cue "
        f"{sum(x[4]['cue'] for x in found)}, unknown {sum(x[4]['unknown'] for x in found)}"
    )
    tag_block(oc, "blind, all listeners", rows, tdate, unknown)
    print("== Labels, used only now: share of each listener's own codas labelled Focal 1 (wearer-like if > 0.5)")
    by_line = {c["line"]: c for v in recs.values() for c in v}
    wearer = set()
    for _, tag, *_ in found:
        f = [by_line[r["line"]]["focal"] for r in rows if r["tag"] == tag and r["focal"] == 1]
        share = sum(x == 1 for x in f) / len(f)
        if share > 0.5:
            wearer.add(tag)
        print(
            f"  {tag}: own {len(f)}, Focal 1 {sum(x == 1 for x in f)}, Focal 0 {sum(x == 0 for x in f)}, "
            f"unlabelled {sum(x is None for x in f)}; share {share:.3f} -> {'wearer-like' if share > 0.5 else 'other'}"
        )
    hr = {}
    for label, keep in (
        ("wearer-like listeners", lambda t: t in wearer),
        ("other listeners", lambda t: t not in wearer),
    ):
        hr[label] = tag_block(oc, label, [r for r in rows if keep(r["tag"])], tdate, unknown)
    w = hr["wearer-like listeners"]
    ok = w is not None and T738_REF[0] <= w <= T738_REF[1] and w < 1
    print(
        "READING H (reported only; the frozen verdict stays supported): wearer-like HR "
        + ("none (no events)" if w is None else f"{w:.6f}")
        + f" against T-738's labelled 0.676 ({T738_REF[0]}-{T738_REF[1]}); "
        + (
            "inside that interval and below 1, so the pipeline recovers the labelled tag result despite the mixing"
            if ok
            else "not inside that interval and below 1, so estimates from this pipeline are not comparable to the "
            "tag estimates"
        )
        + "; the other listeners are reported without a criterion"
    )


def s120_dates(path):
    """Recording name -> {(date, unit sheet)} in S120's workbook, by exact name."""
    out = defaultdict(set)
    for ws in openpyxl.load_workbook(rs.checked(path, S120), read_only=True).worksheets:
        rows = ws.iter_rows(values_only=True)
        head = next(rows)
        d, n = head.index("Date"), head.index("Name")
        for r in rows:
            out[str(r[n]).strip()].add((r[d].date().isoformat(), ws.title))
    return out


def header_date(path):
    """The recorder's TAPE=yymmdd field in the WAV header as an ISO date, or None."""
    with path.open("rb") as f:
        m = re.search(rb"TAPE=(\d\d)(\d\d)(\d\d)", f.read(4096))
    return m and "20{}-{}-{}".format(*(x.decode() for x in m.groups()))


def by_group(oc, label, ivs, build, E_rot, betas, key):
    """The scorer's verdict inputs with key[recording] in place of the encounter; rotations as scored (same strata)."""
    ivs_g = [dict(v, date=key[v["tag"].rsplit(" ", 1)[0]]) for v in ivs]
    D = build(ivs_g)
    print(f"-- grouped by {label}: groups {len({x[0] for x in D})} (printed 'encounter' below means this group)")
    v, per = rs.decide(oc, ivs_g, D, build, E_rot, betas)
    print("  per group: events, O, E_own, beta cue")
    for g, b in per.items():
        sub = [x for x in D if x[0] == g]
        print(f"   {g}: {len(sub)}, {oc.observed(sub)}, {oc.e_own(sub):.6f}, {b:.6f}")
    dom = Counter(x[0] for x in D).most_common(1)[0][0]
    rest = [x for x in D if x[0] != dom]
    b = oc.fit(rest, oc.FULL)[0]
    print(
        f"  without {dom}: events {len(rest)}, O {oc.observed(rest)}, E_own {oc.e_own(rest):.6f}, "
        f"beta cue {b:.6f}, HR {math.exp(b):.6f}"
    )
    print(f"  frozen decision rule under this grouping (reported only): {v}")


def run_dates(oc, data):
    recs, rows, tdate, unknown, names = setup(oc, data)
    s120 = s120_dates(data / "S120/IPI_dataset.xlsx")
    print(
        "== Dates, added after an internal review before merging; the reviewer's figures came first. S120's "
        "IPI_dataset.xlsx matches its SHA-256. Per recording: S120 rows with exactly this name (date, unit sheet), "
        "the WAV header's TAPE date, and the grouping key; a recording with no documented date stays its own encounter"
    )
    key = {}
    for name in sorted(recs):
        got = sorted(s120.get(name, ()))
        head = header_date(data / f"Remote/{name}.WAV")
        dates = {d for d, _ in got} | ({head} if head else set())
        assert len(dates) <= 1, (name, dates)
        key[name] = dates.pop() if dates else f"{rs.encounter(name)} (undated)"
        near = sorted(k for k in s120 if k.startswith(f"{name}_"))
        print(
            f"  {name}{' (has a listener)' if name in names else ''}: S120 "
            + (", ".join(f"{d} sheet {s}" for d, s in got) or "none")
            + (f"; WAV header TAPE {head}" if head else "")
            + (f"; S120 also lists {', '.join(near)} (another name, not used)" if near else "")
            + f" -> {key[name]}"
        )
    ivs, _, ctx, _ = rs.silences(oc, rows, tdate, unknown)
    oth, own = rs.clocks(oc, ctx)
    E_rot, betas = rotated(oc, ivs, ctx, own)

    def build(iv):
        return oc.design(iv, oc.risk_sets(iv), oth, own)

    by_group(
        oc,
        "documented date (S120 or WAV header), undated recordings as their own encounter",
        ivs,
        build,
        E_rot,
        betas,
        key,
    )
    by_group(
        oc,
        "the reviewer's dates, some inferred from file numbers (reconciliation only)",
        ivs,
        build,
        E_rot,
        betas,
        REVIEWER_DATES,
    )


def overlaps(rows):
    """Per listener: own codas, and own codas starting at or before the end of its previous own coda (by start)."""
    by = defaultdict(list)
    for r in rows:
        if r["focal"] == 1:
            by[r["tag"]].append(r)
    n_own, n_ov = {}, {}
    for t, rr in by.items():
        rr.sort(key=lambda r: (r["start"], r["line"]))
        n_own[t], n_ov[t] = len(rr), sum(b["start"] <= a["end"] for a, b in itertools.pairwise(rr))
    return n_own, n_ov


def at_lag_edge(centre):
    """The listener's own window (centre +- PRIMARY[2] ms) crosses an edge of the 1.8-5.0 ms lag window."""
    return centre - rs.LAG[0] * 1000 < rs.PRIMARY[2] or rs.LAG[1] * 1000 - centre < rs.PRIMARY[2]


def run_overlap(oc, data):
    recs, rows, tdate, unknown, _names = setup(oc, data)
    found = timelines(oc, recs, never)[3]
    n_own, n_ov = overlaps(rows)
    why = rs.silences(oc, rows, tdate, unknown)[1]
    print(
        "== Own overlaps, added after an internal review before merging; the reviewer's figures came first. "
        "Per listener: own codas, own codas starting at or before the end of the previous own coda"
    )
    for _, tag, *_ in found:
        print(f"  {tag}: own {n_own.get(tag, 0)}, overlaps {n_ov.get(tag, 0)}")
    print(f"  all: overlaps {sum(n_ov.values())}; T-465's own-overlap exclusions {why['own overlap']}")
    for label, drop in (
        ("without the listeners with >= 2 own overlaps", {t for t, k in n_ov.items() if k >= 2}),
        (
            f"without the listeners whose own window crosses the {rs.LAG[0] * 1000:g}-{rs.LAG[1] * 1000:g} ms lag edges",
            {tag for _, tag, centre, *_ in found if at_lag_edge(centre)},
        ),
    ):
        primary(
            oc,
            f"{label} ({len(drop)}: {', '.join(sorted(drop))})",
            [r for r in rows if r["tag"] not in drop],
            tdate,
            unknown,
            [x for x in found if x[1] not in drop],
        )


def run_ipi_agree(oc, data):
    recs, *_ = setup(oc, data)
    theirs = {(r["name"], c["row"] + 1): c for r in rc.instrument(data, rc.recordings(data)) for c in r["codas"]}
    pairs = [(c, theirs[c["name"], c["row"]]) for v in recs.values() for c in v]
    assert len(pairs) == len(theirs)
    d = [abs(a["ipi"] - b["ipi"]) for a, b in pairs if a["ipi"] is not None and b["ipi"] is not None]
    print(
        "== Per-coda IPI, scorer against the independent recount (added after an internal review before merging; "
        "the plan requires agreement within 0.001 ms)"
    )
    print(
        f"  codas {len(pairs)}; IPI from both {len(d)}, from one only "
        f"{sum((a['ipi'] is None) != (b['ipi'] is None) for a, b in pairs)}; max |difference| {max(d):.3e} ms; "
        f"over 0.001 ms {sum(x > 0.001 for x in d)}; same reliable flag {sum(a['reliable'] == b['reliable'] for a, b in pairs)}"
    )


def run(oc, data):
    recs, rows, tdate, unknown, names = setup(oc, data)
    ivs, _, ctx, _ = rs.silences(oc, rows, tdate, unknown)
    D = oc.design(ivs, oc.risk_sets(ivs), *rs.clocks(oc, ctx))
    print(
        f"scored run reproduced (no re-roling): events {len(D)}, O {oc.observed(D)}, E_own {oc.e_own(D):.6f}, "
        f"beta cue {oc.fit(D, oc.FULL)[0]:.6f}"
    )
    print("-- Rival 1: the censoring rule removes quick starts")
    a = check_a(recs, names)
    hr, p_lower, _ = primary(
        oc, f"B1. Unknown codas with an IPI within {B1_NEAR:.2f} ms of the centre as own", *timelines(oc, recs, b1)
    )
    against_b1 = hr >= 0.90 or p_lower > 0.05
    print(
        f"  criterion: HR {hr:.6f} (counts against if >= 0.90), p_lower {p_lower:.4f} (counts against if > 0.05): "
        f"{'COUNTS AGAINST the result' if against_b1 else 'does not count against the result'}"
    )
    primary(oc, "B2. Every unknown coda as own (a bound, reported only)", *timelines(oc, recs, b2))
    print("-- Rival 2: missing or merged annotations")
    c = check_c(data, recs, names)
    check_d(recs, names, rows, ivs)
    failed = [k for k, x in (("A", a), ("B1", against_b1), ("C", c)) if x]
    print(
        "READING: "
        + (f"weakened by {', '.join(failed)}" if failed else "survives (no criterion counts against the result)")
        + "; the frozen verdict stays supported"
    )


# ---------------------------------------------------------------- self-tests


def self_test():
    # binning by time since the latest other end: ends at or before t count, (lo, hi] edges
    ends = [1.0, 3.0, 3.5]
    assert age_at(ends, 0.5) is None and age_at(ends, 3.0) == 0.0 and age_at(ends, 4.0) == 0.5
    assert [bin_of(x, A_BINS) for x in (None, 0.0, 0.25, 0.2500001, 2.0, 4.0, 10.0, 10.5)] == [
        None, None, 0, 1, 1, 2, 3, 4,
    ]  # fmt: skip
    assert bin_of(10.5, C_BINS) is None
    assert [bin_of(age_at(ends, t), A_BINS) for t in (0.9, 1.2, 3.4, 5.0, 8.0, 20.0)] == [None, 0, 1, 1, 3, 4]
    # exposure: rows 1-2 and 1.5-3 merge, 3.2-4 follows; nothing before the first row; file ends at 10 s
    got = exposure([(3.2, 4.0), (1.0, 2.0), (1.5, 3.0)], 10.0, C_BINS)
    assert np.allclose(got, [0.2 + 0.25, 1.75, 2.0, 2.0]), got
    assert exposure([(1.0, 2.0)], 2.0, C_BINS) == [0.0] * 4 and exposure([], 5.0, C_BINS) == [0.0] * 4
    assert np.allclose(exposure([(0.0, 1.0), (0.5, 1.1)], 1.6, C_BINS), [0.25, 0.25, 0, 0])
    # candidates: grouping by 0.7 s gaps, 3-15 picks, <= 3 s, no pick within 50 ms of a row
    picks = [5.0, 5.5, 6.1, 10.0, 10.1, 20.0, 20.6, 21.2, 21.8, 22.4, 23.0, 23.6, 30.0, 30.2, 30.4]
    assert candidates(picks, [(1.0, 2.0)]) == [[5.0, 5.5, 6.1], [30.0, 30.2, 30.4]]
    assert candidates(picks, [(6.14, 7.0), (29.0, 29.96)]) == []
    # C2: a pick inside a row is dropped, and groups never join across a row (C drops the whole group)
    picks, row = [5.0, 5.3, 5.6, 5.9, 6.05, 6.4, 6.7, 7.0], [(6.0, 6.1)]
    assert loose(picks, row) == [[5.0, 5.3, 5.6, 5.9], [6.4, 6.7, 7.0]] and candidates(picks, row) == []
    assert loose([5.0, 5.3, 5.96, 6.12, 6.5], row) == []  # 5.96 and 6.12 lie within 50 ms of the row
    # merged rows: one gap over 1 s, or over 3 x the median gap
    assert merged_row([0, 0.2, 0.4, 1.5]) and merged_row([0, 0.1, 0.2, 0.3, 0.7]) and not merged_row([0, 0.2, 0.5])
    # C3 on a synthetic click train with a 3.0 ms pulse interval, picks as click times
    rng = np.random.default_rng(1056)
    train = [0.01, 0.2, 0.4, 0.6, 0.8]
    y = rs.synth_train(96000, 3.0, train, rng)
    assert c3_class(y, 96000, train, [2.0, 3.03]) == "listener-like"
    assert c3_class(y, 96000, train, [3.07]) == "reliable" and c3_class(y, 96000, train, []) == "reliable"
    assert c3_class(y, 96000, train[:3], [3.0]) == "short"
    assert c3_class(rng.normal(0, 1e-3, 96000), 96000, train, [3.0]) != "listener-like"  # noise, no pulses
    # B rules on hand-made codas around a centre of 3.0 ms
    cs = [{"ipi": 3.07, "reliable": True}, {"ipi": 3.09, "reliable": False}, {"ipi": 3.2, "reliable": False}]
    assert [rs.role(c, 3.0, rs.PRIMARY[2]) for c in cs] == ["unknown"] * 3
    assert [b1(c, 3.0) for c in cs] == [True, True, False] and b2(cs[2], 3.0) and not never(cs[0], 3.0)
    # post-review: a tail starts 0-0.3 s after an annotated end of the same voice (own window); no IPI never matches
    annotated = [{"ipi": 3.0, "times": [0.5, 1.0]}, {"ipi": None, "times": [2.0, 2.5]}]
    assert tail({"ipi": 3.04, "times": [1.25]}, annotated) and tail({"ipi": 2.96, "times": [1.0]}, annotated)
    assert not tail({"ipi": 3.06, "times": [1.25]}, annotated) and not tail({"ipi": 3.0, "times": [1.4]}, annotated)
    assert not tail({"ipi": 3.0, "times": [0.9]}, annotated) and not tail({"ipi": 3.0, "times": [2.6]}, annotated)
    # own overlaps: a start at or before the previous own end counts, cues are ignored, order by start
    mk = [("L", 1, 3, 5), ("L", 1, 0, 2), ("L", 1, 2, 4), ("L", 0, 4, 9), ("L", 1, 6, 7), ("M", 1, 0, 1)]
    rows = [{"tag": t, "focal": f, "start": a, "end": b, "line": k} for k, (t, f, a, b) in enumerate(mk)]
    assert overlaps(rows) == ({"L": 4, "M": 1}, {"L": 2, "M": 0})
    assert [at_lag_edge(c) for c in (1.825, 1.86, 4.94, 4.962)] == [True, False, False, True]
    # Addendum E: a delayed copy of part of a coda's gaps is a replica; a different rhythm is not
    src = [Fraction(k, 10) for k in (0, 2, 4, 7, 9, 12)]  # gaps 0.2, 0.2, 0.3, 0.2, 0.3 s
    copy = [t + Fraction(1, 2) + Fraction(1, 1000) * (k % 2) for k, t in enumerate(src[1:])]  # +-1 ms jitter
    assert replica_run(copy, src) == (4, 0, 1)
    assert replica_run([Fraction(k, 100) for k in (0, 15, 45, 55, 90)], src)[0] < ECHO_RUN
    print("self-tests passed")


def main():
    parser = argparse.ArgumentParser(
        description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("data_dir", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--test", action="store_true")
    mode.add_argument("--c2", action="store_true")
    mode.add_argument("--c3", action="store_true")
    for flag in ("--insert", "--dates", "--overlap", "--ipi-agree", "--echo", "--sep", "--insert-late", "--tags"):
        mode.add_argument(flag, action="store_true")
    args = parser.parse_args()
    if args.test:
        return self_test()
    oc = rs.load_t465(args.data_dir / "t465")
    modes = {"c2": run_c2, "c3": run_c3, "insert": run_insert, "dates": run_dates, "overlap": run_overlap}
    modes["ipi_agree"], modes["echo"], modes["sep"] = run_ipi_agree, run_echo, run_sep
    modes["insert_late"] = lambda oc, data: run_insert(oc, data, late=True)
    modes["tags"] = run_tags
    next((f for k, f in modes.items() if getattr(args, k)), run)(oc, args.data_dir)


if __name__ == "__main__":
    main()
