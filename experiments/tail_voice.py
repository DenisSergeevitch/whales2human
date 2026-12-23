"""T03. Are the clicks after a W01 closing gap the caller's own? See tail-voice-plan.md.

Standard library only. Pass Assayag et al.'s retagged table (S19A) kept outside
the checkout. IPI values are milliseconds. No downloads.
"""
import argparse
import csv
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median, pstdev

sys.path.insert(0, str(Path(__file__).resolve().parent))  # Allow the sibling module in isolated mode.
from check_inputs import verify
from closing import opening

KEY = "S19A/dswp-2014-2016-retagged-maor-2025.csv"  # the shared checksum in inputs.sha256
KEY_S01 = "S01/sperm-whale-dialogues.csv"
DEV = {"106a": "2014-04-16", "106b": "2014-04-16", "114a": "2014-04-24", "114b": "2014-04-24",
       "119a": "2014-04-29", "119b": "2014-04-29", "061b": "2015-03-02", "078a": "2015-03-19",
       "078b": "2015-03-19", "078c": "2015-03-19", "085a": "2015-03-26", "090a": "2015-03-31", "090b": "2015-03-31"}
LATER = {"091": "2015-04-01", "097": "2015-04-07", "100": "2015-04-10",
         "115": "2016-04-24", "133": "2016-05-12", "134": "2016-05-13"}
LIMIT = {"focal": .10, "other": .05}  # largest regular IPI spread accepted, in ms


TOL = 1e-6  # ms, one nanosecond; every IPI and threshold in this file is in ms


def beyond(x, t):
    """x > t by more than TOL. Every threshold comparison in this file goes through
    here (or through its negation), so a value on a threshold never crosses it
    through float noise (3.4 - 3.3 is 0.10000000000000009 in binary floats)."""
    return x - t > TOL


def larger(x, y):
    """x > y between two computed distances. Input IPIs carry 7 decimals, so a genuine
    difference is at least 1e-7 ms; rounding the difference to 1e-9 ms removes float
    noise (about 1e-16) without turning such a difference into a tie."""
    return round(x - y, 9) > 0


class Coda:
    def __init__(self, row, line):
        self.line, self.rec, self.rec0 = line, row["REC"], row["REC"]
        self.tsto = row["TsTo"]
        self.tag = self.rec[2:6]
        self.group, self.date = (("dev", DEV[self.tag]) if self.tag in DEV else
                                 ("transfer", "2016-04-12") if self.tag == "103a" else ("spent", LATER[self.tag[:3]]))
        self.role = row["Whale"]
        self.focal = {"1.0": "focal", "0.0": "other"}.get(row["Focal"], "blank")
        self.name = row["Name"]
        self.n = int(row["nClicks"])
        self.start = float(row["TsTo"])
        self.gaps = [float(row[f"ICI{k}"] or 0) for k in range(1, min(self.n, 41))]
        self.ipi = []
        for k in range(1, self.n + 1):
            try:
                v = float(row.get(f"IPI{k}", ""))
            except ValueError:
                v = 0.0
            self.ipi.append(v if 0 < v < 20 else None)
        self.id = row["codaNUM2018"]

    @property
    def times(self):
        t, out = self.start, []
        for g in self.gaps:
            out.append(t)
            t += g
        return out + [t]

    def clean_median(self):
        """Median IPI when there are at least three valid IPIs and their population SD is
        at most 0.05 ms; None otherwise."""
        v = [x for x in self.ipi if x is not None]
        return median(v) if len(v) >= 3 and not beyond(pstdev(v), .05) else None


def read(path):
    verify(KEY, path)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return [Coda(row, i + 2) for i, row in enumerate(csv.DictReader(stream))]


def apply_s01(codas, path):
    """Group voices by the S01 recording, not by the retagged REC label: the truncated
    label sw061b00 pools three S01 recordings (different hours and role sets).
    Rows are matched to S01 by exact decimal start time, as in alternating_voices.py.
    Rows without an S01 start time keep their REC label and are reported."""
    verify(KEY_S01, path)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        label = {row["TsTo"]: row["REC"] for row in csv.DictReader(stream)}
    matched, fallback, mapping = 0, Counter(), defaultdict(Counter)
    for c in codas:
        if c.tsto in label:
            matched += 1
            mapping[c.rec0][label[c.tsto]] += 1
            c.rec = label[c.tsto]
        else:
            fallback[c.rec[:5]] += 1
    return matched, dict(fallback), {rec: dict(v) for rec, v in mapping.items() if len(v) > 1}


def clock_offsets(codas):
    """Inter-tag clock offset per date and tag pair: the 1 s bin holding most
    start-time differences of gap-fingerprint pairs (same length, every gap
    within 2 ms). Needs at least ten pairs."""
    by = defaultdict(list)
    for c in codas:
        by[c.date, c.tag].append(c)
    offsets = {}
    for (date, a), ca in by.items():
        for (d2, b), cb in by.items():
            if d2 != date or a >= b:
                continue
            diffs = [round(y.start - x.start) for x in ca for y in cb
                     if x.n == y.n and x.n >= 4 and max(abs(p - q) for p, q in zip(x.gaps, y.gaps)) < .002]
            bin_ = Counter(diffs).most_common(1)[0][0] if diffs else None
            if bin_ is not None and Counter(diffs)[bin_] >= 10:
                offsets[date, a, b] = bin_
    return offsets


def dedupe(events, offsets, rule="time"):
    """One view per coda and day. Two views on different tags with equal length and
    every gap within 2 ms are the same coda only when their start times also agree
    with the day's inter-tag clock offset (rule "time"; tolerance 1.5 s). With rule
    "gaps" the pattern alone decides, as in closing.py. Keep the focal view, else
    the first in file order. Unconfirmed pattern pairs are kept as separate events."""
    seen, kept, dropped, unconfirmed = defaultdict(list), [], Counter(), []
    for e in sorted(events, key=lambda e: (e.focal != "focal", e.line)):
        for o in seen[e.date, e.n]:
            if e.tag == o.tag or max(abs(x - y) for x, y in zip(e.gaps, o.gaps)) >= .002:
                continue
            key = (e.date, *sorted((e.tag, o.tag)))
            later, earlier = (e, o) if e.tag == key[2] else (o, e)
            offset = offsets.get(key)
            if rule == "gaps" or (offset is not None and abs(later.start - earlier.start - offset) <= 1.5):
                dropped[e.group] += 1
                break
            unconfirmed.append((e.line, o.line, offset))
        else:
            seen[e.date, e.n].append(e)
            kept.append(e)
    return kept, dropped, unconfirmed


def assay(c, k, m, floor, mult, limit, robust=0):
    """Voice statistics of the tail k+1..n against the regular clicks 1..k.
    robust (post hoc sensitivity): drop up to that many regular clicks whose IPI is
    more than 15% from the regular median instead of excluding the whole coda."""
    reg = c.ipi[:k]
    if any(x is None for x in c.ipi):
        return dict(why="missing IPI")
    med_all = median(reg)
    odd = [i for i, x in enumerate(reg) if beyond(abs(x / med_all - 1), .15)]
    if len(odd) > robust:
        return dict(why="regular IPI spread > 15%")
    keep = [i for i in range(k) if i not in odd]
    reg = [c.ipi[i] for i in keep]
    sd = pstdev(reg)
    lim = limit.get(c.focal, limit["other"])
    if beyond(sd, lim):
        return dict(why=f"regular IPI sd > {lim}")
    mp = min(m, 3)
    core, last = reg[:len(reg) - mp], reg[len(reg) - mp:]
    tail = c.ipi[k:]
    med_reg, med_core, med_tail = median(reg), median(core), median(tail)
    d1, d0 = abs(med_tail - med_core), abs(median(last) - med_core)
    t = max(floor, mult * max(sd, .02))
    # Compare with a 1 nanosecond tolerance: medians of two clicks can differ from a
    # threshold by float noise (one spent event sits exactly on 0.10 ms).
    return dict(sd=sd, d1=d1, d0=d0, t=t, far1=beyond(d1, t), far0=beyond(d0, t), m=m, below=med_tail < med_core,
                drift=median(reg[-3:]) - median(reg[:3]),
                plausible=not beyond(abs(med_tail / med_reg - 1), .25), med_core=med_core, med_tail=med_tail,
                tail_gaps=[round(g * 1000) for g in c.gaps[k:]], trigger=round(c.gaps[k - 1] * 1000))


def timing_class(c, by_rec):
    """Post hoc: relation of the first tail click to annotated other-role codas within
    0.5 s of it. A click taken from a companion's coda would leave a hole in that
    companion's annotated train, or a companion coda starting just after it would
    have lost its first click. Precedence: spanning, preceding, following."""
    none = "no companion coda within 0.5 s of the tail click"
    before, after = "companion ended <= 0.5 s before tail", "companion started <= 0.5 s after tail"
    t_tail, t_end = c.times[c.k], c.times[-1]
    best, notes = none, []
    for o in by_rec[c.rec]:
        if o.role == c.role:
            continue
        ot = o.times
        if not (ot[0] <= t_tail + .5 and ot[-1] >= t_tail - .5):
            continue
        if ot[0] <= t_tail <= ot[-1]:
            i = max(j for j in range(len(ot) - 1) if ot[j] <= t_tail)
            ratio = (ot[i + 1] - ot[i]) / median(o.gaps)
            notes.append(f"spanning gap {ratio:.2f}x median")
            if not beyond(1.5, ratio):
                best = "hole in companion train"
            elif best in (none, before, after):
                best = "companion train continuous through tail"
        elif ot[-1] < t_tail <= ot[-1] + .5:
            if best in (none, after):
                best = before
                notes.append(f"ended {(t_tail - ot[-1]) * 1000:.0f} ms before tail")
        elif t_tail < ot[0] <= t_tail + .5 and best == none:
            best = after
            notes.append(f"started {(ot[0] - t_tail) * 1000:.0f} ms after tail")
    return best, notes


def coincidence(valid, by_rec, tol=.002):
    """Clicks of a valid event that lie within tol of a click credited to another role
    in the same recording (0-based click index, other row, its 1-based click, µs)."""
    out = []
    for c, x in valid:
        hits = [(i, o.line, j + 1, round((u - t) * 1e6, 1))
                for o in by_rec[c.rec] if o.role != c.role for j, t in enumerate(o.times)
                for i, u in enumerate(c.times) if abs(u - t) <= tol]
        if hits:
            out.append((c, x, hits))
    return out


def power(valid, by_rec, minimum=5):
    """Post hoc (plan challenge 2): can IPI tell this caller from the other labeled
    voices in the same recording? A voice is a role (label `Whale`) in the same recording
    (S01 label when the S01 table is given, else the REC column)
    with at least `minimum` clean codas; its spacing is the median of their medians;
    a clean coda has at least three valid IPIs with a population SD of at most 0.05 ms.
    Returns events with another voice present, events where every such voice is more
    than 0.10 ms from the caller, far tails among those, and events where at least
    one voice is more than 0.10 ms away."""
    present = detectable = far_detectable = any_detectable = 0
    for c, x in valid:
        voices = defaultdict(list)
        for o in by_rec[c.rec]:
            if o.role != c.role and o.clean_median() is not None:
                voices[o.role].append(o.clean_median())
        seps = [abs(median(v) - x["med_core"]) for v in voices.values() if len(v) >= minimum]
        if seps:
            present += 1
            any_detectable += beyond(max(seps), .10)
            if beyond(min(seps), .10):
                detectable += 1
                far_detectable += x["far1"]
    # none separable = voice present but every voice within 0.10 ms; the rest have no other-role voice.
    return present, detectable, far_detectable, any_detectable, present - any_detectable


def population_a(codas, long_rows=False):
    """W01's closing gap, verbatim: returns events and the flow of exclusions.
    The table records 40 gaps per row. A row with more clicks is set aside unless
    long_rows is set; then its 40 recorded clicks (39 gaps; the 40th gap column is
    zero padding) are scored as the series."""
    out, flow = [], Counter()
    for c in codas:
        flow["codas"] += 1
        if c.n < 9:
            flow["fewer than 9 clicks"] += 1
            continue
        if len(c.gaps) != c.n - 1:
            if not long_rows:
                flow["more than 40 clicks"] += 1
                continue
            c.n, c.gaps, c.ipi = 40, c.gaps[:39], c.ipi[:40]
            flow["rows over 40 clicks scored on 40 recorded clicks"] += 1
        if opening(c.gaps) is None:
            flow["opening not eligible"] += 1
        else:
            # Reproduce the export step of closing.py before the second check.
            c.gaps = [round(x, 7) for x in c.gaps]
            if opening(c.gaps) is None or max(c.gaps[:2]) > .23 + 1e-10:
                flow["opening not eligible"] += 1
            else:
                k = next((i + 1 for i in range(7, len(c.gaps)) if c.gaps[i] >= .100), None)
                if k is None:
                    flow["no closing gap"] += 1
                else:
                    c.k, c.m = k, c.n - k
                    out.append(c)
    return out, flow


def binom(up, down):
    """Two-sided exact binomial probability of a split at least as lopsided."""
    n = up + down
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(min(up, down) + 1)) / 2 ** n) if n else 1.0


def summarize(label, rows, by_rec, details):
    """Apply the frozen rule to (event, assay) pairs and print the misses."""
    valid = [(c, x) for c, x in rows if "why" not in x]
    excluded = Counter(x["why"] for _, x in rows if "why" in x)
    print(f"[{label}] events {len(rows)} = valid {len(valid)} + excluded {sum(excluded.values())} {dict(excluded)}")
    far = [(c, x) for c, x in valid if x["far1"]]
    plausible = [(c, x) for c, x in far if x["plausible"]]
    place = sum(x["far0"] for _, x in valid)
    up, down = sum(larger(x["d1"], x["d0"]) for _, x in valid), sum(larger(x["d0"], x["d1"]) for _, x in valid)
    p = binom(up, down)
    if valid:
        print(f"[{label}] valid by date {dict(sorted(Counter(c.date for c, _ in valid).items()))}; "
              + f"W01 within two {sum(c.m - 1 <= 2 for c, _ in valid)}/{len(valid)}; "
              + f"tail size {dict(sorted(Counter(min(x['m'], 3) for _, x in valid).items()))}")
        print(f"[{label}] far {len(far)} ({len(far) / len(valid):.1%}), plausible {len(plausible)} ({len(plausible) / len(valid):.1%}); "
              f"placebo far {place} ({place / len(valid):.1%}); paired up {up} down {down} exact p {p:.4f}")
        present, detectable, far_d, any_d, none_d = power(valid, by_rec)
        drifts = sorted(x["drift"] for _, x in valid)
        timing = Counter(timing_class(c, by_rec)[0] for c, _ in valid)
        print(f"[{label}] post hoc: tail IPI below core {sum(x['below'] for _, x in valid)}/{len(valid)}; within-coda IPI change "
              f"(last three regular minus first three) median {median(drifts):+.4f} ms, negative {sum(d < 0 for d in drifts)}/{len(drifts)}")
        print(f"[{label}] post hoc resolving power (voice = other role with >= 5 clean codas in the recording, median of coda medians): "
              f"voice present in {present} of {len(valid)}; every voice more than 0.10 ms from the caller in {detectable} "
              f"(far among those {far_d}); at least one voice more than 0.10 ms away in {any_d}, so {any_d - detectable} mixed "
              f"and {none_d} with none separable; {len(valid) - present} without another voice")
        print(f"[{label}] exploratory post hoc (not used for the verdict), timing of the first tail click against annotated other-role codas: {dict(timing)}")
        single = [(c, x, [v for v in c.ipi[c.k:] if beyond(abs(v - median(c.ipi[:c.k])), x["t"])]) for c, x in valid if not x["far1"]]
        single = [(c, x, odd) for c, x, odd in single if odd]
        pulse = sum(all(beyond(abs(v / median(c.ipi[:c.k]) - 1), .25) for v in odd) for c, x, odd in single)
        print(f"[{label}] exploratory post hoc (not used for the verdict), single tail clicks beyond the threshold under a passing tail median: "
              f"{len(single)} of {len(valid)} events; pulse-count-like only in {pulse}, a plausible other-voice value in {len(single) - pulse}; "
              f"lines {[c.line for c, _, _ in single]}")
        coinc = coincidence(valid, by_rec)
        n_any = sum(1 for c, x, hits in coinc)
        n_tail = sum(1 for c, x, hits in coinc if any(i >= c.k for i, *_ in hits))
        print(f"[{label}] exploratory post hoc (not used for the verdict), clicks within 2 ms of another role's click in the same "
              f"recording, the same click possibly credited to both roles: {n_any} of {len(valid)} events, at a tail click in {n_tail}; "
              f"lines {[c.line for c, x, hits in coinc]}")
        kept_far = w01_before = w01_after = n_after = 0
        dropped = {c.line: {i for i, *_ in hits if i >= c.k} for c, x, hits in coinc}
        for c, x in valid:
            drop = dropped.get(c.line, set())
            w01_before += c.m - 1 <= 2
            w01_after += c.m - len(drop) - 1 <= 2
            rest = [v for i, v in enumerate(c.ipi) if i >= c.k and i not in drop]
            if rest:
                n_after += 1
                kept_far += beyond(abs(median(rest) - x["med_core"]), x["t"])
        print(f"[{label}] sensitivity to coincident tail clicks (post hoc): removing them leaves {n_after} events, "
              f"{kept_far} far; W01 within two {w01_before} before and {w01_after} after")
    if details:
        for c, x in valid:
            t = c.times[c.k]
            partners = [o.clean_median() for o in by_rec[c.rec]
                        if o.role != c.role and o.clean_median() is not None and any(abs(u - t) <= .5 for u in o.times)]
            near = " ".join(f"{v:.3f}" for v in partners if not beyond(abs(v - x["med_tail"]), .05))
            own = [v for o in by_rec[c.rec] if o is not c and o.role == c.role for v in [o.clean_median()] if v is not None]
            voices = defaultdict(list)
            for o in by_rec[c.rec]:
                if o.role != c.role and o.clean_median() is not None:
                    voices[o.role].append(o.clean_median())
            seps = sorted(abs(median(v) - x["med_core"]) for v in voices.values() if len(v) >= 5)
            print(f"  event {c.group} {c.date} {c.rec} line {c.line} id {c.id} {c.focal} role {c.role} {c.name} n={c.n} k={c.k} m={x['m']} "
                  f"sd={x['sd']:.4f} core={x['med_core']:.4f} tail={x['med_tail']:.4f} d0={x['d0']:.4f} d1={x['d1']:.4f} T={x['t']:.3f} "
                  f"far={int(x['far1'])} placebo={int(x['far0'])} plausible={int(x['plausible'])} "
                  f"partner<=.05:[{near}] self<=.05:{int(any(not beyond(abs(v - x['med_tail']), .05) for v in own))} "
                  f"voices' separation from core {[round(s, 3) for s in seps]} "
                  f"timing={timing_class(c, by_rec)[0]} {timing_class(c, by_rec)[1]} "
                  f"trigger={x['trigger']}ms tailgaps={x['tail_gaps']}")
    return dict(valid=len(valid), plausible=len(plausible), placebo=place, p=p, rows=valid)


def controls(codas):
    """Assay checks: per-click estimates exist, and IPI separates labeled voices."""
    spread, zero, outlier = defaultdict(list), Counter(), Counter()
    clean, named = defaultdict(list), defaultdict(list)
    for c in codas:
        v = [x for x in c.ipi if x is not None]
        if len(v) >= 5 and len(v) == c.n:
            sd, med = pstdev(v), median(v)
            spread[c.focal].append(sd)
            zero[c.focal] += sd == 0
            hits = sum(beyond(abs(x - med), max(.10, 3 * max(sd, .02))) for x in v)
            outlier[c.focal, min(hits, 2)] += 1
        if c.clean_median() is not None:
            clean[c.rec, c.role].append(c.clean_median())
            if c.focal == "focal" and c.name and c.name != "UNID":
                named[c.name].append(c.clean_median())
    for kind in ("focal", "other"):
        s = sorted(spread[kind])
        print(f"[assay] {kind}: codas {len(s)}, within-coda IPI sd median {median(s):.4f} ms, 90% {s[int(.9 * len(s))]:.4f} ms; "
              f"exactly zero spread {zero[kind]}; exactly one click beyond T {outlier[kind, 1]}, two or more {outlier[kind, 2]}")
    for minimum in (5, 10, 25):
        recs = defaultdict(dict)
        for (rec, role), v in clean.items():
            if len(v) >= minimum:
                recs[rec][role] = median(v)
        gaps = [abs(x - y) for roles in recs.values() for r in roles for s in roles if r < s for x, y in [(roles[r], roles[s])]]
        if gaps:
            below = sum(beyond(.10, g) for g in gaps)
            above = sum(beyond(g, .10) for g in gaps)
            print(f"[assay] role pairs with >= {minimum} clean codas each in a recording: {len(gaps)}; median separation {median(gaps):.3f} ms; "
                  f"separation below 0.10 ms {below}, exactly 0.10 ms {len(gaps) - below - above}, above {above}")
    names = {k: median(v) for k, v in named.items() if len(v) >= 20}
    ng = sorted(abs(names[a] - names[b]) for a in names for b in names if a < b)
    print(f"[assay] named wearers (unidentified labels excluded) with >= 20 clean focal codas: {sorted((k, round(v, 3)) for k, v in names.items())}; "
          f"pairwise separations {len(ng)}: below 0.10 ms {sum(beyond(.10, g) for g in ng)}, median {median(ng):.3f} ms")


def decide(results):
    dev, dev2 = results["development focal"], results["development non-focal"]
    spent = [results["spent focal"], results["spent non-focal"]]
    share = lambda r: r["plausible"] / r["valid"] if r["valid"] else float("nan")
    share_sp = sum(r["plausible"] for r in spent) / max(1, sum(r["valid"] for r in spent))
    floor = dev["valid"] >= 30
    supported = floor and share(dev) >= .20 and dev["placebo"] / dev["valid"] <= .05 and dev["p"] <= .05 and share(dev2) >= .10 and share_sp >= .10
    refuted = floor and share(dev) <= .10 and dev["p"] > .05 and share(dev2) <= .10
    verdict = "partner reading supported" if supported else "partner reading refuted" if refuted else "inconclusive"
    print(f"[decision] support floor 30: {'met' if floor else 'NOT met'} ({dev['valid']} valid development focal events); "
          f"far-plausible share focal {share(dev):.1%}, non-focal {share(dev2):.1%}, spent {share_sp:.1%}; "
          f"placebo {dev['placebo'] / max(1, dev['valid']):.1%}; paired p {dev['p']:.4f} -> {verdict}")
    present, detectable, far_d, any_d, none_d = power(dev["rows"], BY_REC)
    print(f"[decision] post hoc resolving power: another labeled voice is present in {present} of {dev['valid']} development focal events; "
          f"every such voice is more than 0.10 ms from the caller in {detectable} (far among those {far_d}), at least one in {any_d}, "
          f"none in {none_d}, and {dev['valid'] - present} events have no other-role row. A companion's click could have passed "
          f"unnoticed in {present - detectable} events.")
    return verdict


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("table", type=Path, help="dswp-2014-2016-retagged-maor-2025.csv outside the checkout")
    ap.add_argument("s01", type=Path, nargs="?", default=None,
                    help="optional sperm-whale-dialogues.csv: groups voices by the S01 recording label instead of the REC column")
    ap.add_argument("--details", action="store_true")
    ap.add_argument("--keep-duplicates", action="store_true", help="sensitivity: keep every tag view")
    ap.add_argument("--dedupe", choices=("time", "gaps"), default="time",
                    help="time: a cross-tag pattern pair is one coda only if the starts agree with the day's clock offset (default); "
                         "gaps: the pattern alone decides, as in closing.py and the recount")
    ap.add_argument("--long-rows", action="store_true",
                    help="sensitivity: score a row with more than 40 clicks on its 40 recorded clicks instead of setting it aside")
    ap.add_argument("--focal-limit", type=float, default=.10, help="sensitivity: focal regular-SD limit in ms")
    ap.add_argument("--floor", type=float, default=.10, help="sensitivity: absolute floor in ms")
    ap.add_argument("--mult", type=float, default=3.0, help="sensitivity: SD multiplier")
    ap.add_argument("--robust", type=int, default=0,
                    help="post hoc sensitivity: regular clicks with pulse-count errors dropped from the reference, at most this many")
    a = ap.parse_args()
    global BY_REC
    codas = read(a.table)
    if a.s01 is not None:
        matched, fallback, pooled = apply_s01(codas, a.s01)
        print(f"[flow] voices grouped by the S01 recording label: {matched} retagged rows matched S01 by exact start time; "
              f"{sum(fallback.values())} rows keep their REC label, by tag {fallback}; "
              f"REC labels mapping to several S01 recordings: {pooled}")
    else:
        print("[flow] voices grouped by the REC column; sw061b00 pools three S01 recordings, so resolving power is an upper bound")
    BY_REC = defaultdict(list)
    for c in codas:
        BY_REC[c.rec].append(c)
    events, flow = population_a(codas, a.long_rows)
    print(f"[flow] population A: {dict(flow)}; selected {len(events)} by group/focal "
          f"{dict(sorted(Counter((c.group, c.focal) for c in events).items()))}")
    offsets = clock_offsets(codas)
    kept, dropped = (events, Counter())
    unconfirmed = []
    if not a.keep_duplicates:
        kept, dropped, unconfirmed = dedupe(events, offsets, a.dedupe)
    print(f"[flow] inter-tag clock offsets from >= 10 pattern pairs: {len(offsets)} tag pairs; duplicate views dropped {dict(dropped)}; "
          f"pattern pairs without time agreement kept as events {len(unconfirmed)} {unconfirmed}; kept {len(kept)}")
    rows = [(c, assay(c, c.k, c.m, a.floor, a.mult, dict(LIMIT, focal=a.focal_limit), a.robust)) for c in kept]
    results = {}
    for label, pick in (("development focal", lambda c: c.group == "dev" and c.focal == "focal"),
                        ("development non-focal", lambda c: c.group == "dev" and c.focal == "other"),
                        ("spent focal", lambda c: c.group == "spent" and c.focal == "focal"),
                        ("spent non-focal", lambda c: c.group == "spent" and c.focal == "other"),
                        ("unclassified (blank Focal)", lambda c: c.focal == "blank"),
                        ("transfer", lambda c: c.group == "transfer")):
        results[label] = summarize(label, [(c, x) for c, x in rows if pick(c)], BY_REC, a.details)
    if events:
        big = Counter(c.date for c, x in rows if c.group == "dev" and c.focal == "focal" and "why" not in x).most_common(1)
        if big:
            rest = [x for c, x in rows if c.group == "dev" and c.focal == "focal" and "why" not in x and c.date != big[0][0]]
            print(f"[decision] without {big[0][0]}: valid {len(rest)}, far-plausible {sum(x['far1'] and x['plausible'] for x in rest)}")
        decide(results)
        controls(codas)


if __name__ == "__main__":
    main()
