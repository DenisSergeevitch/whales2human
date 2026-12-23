"""T-835 second implementation, written by OpenAI Codex (gpt-6.3-astra) from
previous-cue-plan.md only, without reading previous_cue.py.

Run: python -I -B experiments/previous_cue_check.py INPUT_ROOT [--mode written|screened|scouting|onset]
"""
import argparse
import csv
import io
import sys
from collections import defaultdict
from contextlib import redirect_stdout
from dataclasses import dataclass, replace
from decimal import Decimal
from fractions import Fraction
from itertools import pairwise
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import acceleration as activity
import recipient_turn as turn

DATES = sorted(turn.PRIMARY.values())
FAST = Decimal("0.5")
MIN_GAP = Decimal("0.015")


@dataclass(frozen=True)
class Opening:
    row: int
    rec: str
    role: int
    times: tuple

    @property
    def fast(self):
        return self.times[4] - self.times[0] < FAST


def inputs(root):
    # The published readers verify the source hashes. Recover exact REC separately.
    calls = turn.dialogues(root)
    with (root / "S01/sperm-whale-dialogues.csv").open(newline="", encoding="utf-8-sig") as src:
        rec = {i: r["REC"] for i, r in enumerate(csv.DictReader(src), 2)
               if r["REC"][:6] in activity.DEPLOYMENTS}
    openings = {}
    primary = []
    for tag, date in turn.PRIMARY.items():
        events, audit = turn.select(root, tag, date, calls[tag])
        assert len(events) == audit["scored"]
        primary.extend(events)
        for row, role, clicks in calls[tag]:
            if role != 1 and len(clicks) >= 5:
                openings[row] = Opening(row, rec[row], role, tuple(clicks[:5]))
    with redirect_stdout(io.StringIO()):
        zero = activity.events(root)[0]
    assert (len(primary), len(zero)) == (310, 376)
    for events in [primary, zero]:
        assert len(set(e.row for e in events)) == len(events)
        for e in events:
            o = openings[e.row]
            assert o.fast == (not e.slow if hasattr(e, "slow") else e.fast)
            assert (e.fifth == o.times[4] if hasattr(e, "fifth")
                    else e.block == int(o.times[4] // 300))
    return {13: primary, 18: zero}, openings


def match(study, events, openings, seconds, same_role, mode="written"):
    eligible = defaultdict(list)
    for o in openings.values():
        if study == 13 and min(b-a for a, b in pairwise(o.times)) < MIN_GAP:
            continue
        eligible[o.rec].append(o)
    pairs = {}
    ties, changed, flips = [], [], []
    for event in events:
        c = openings[event.row]
        start = c.times[0]
        end = c.times[4] if mode == "scouting" else start
        options = [p for p in eligible[c.rec]
                   if p.times[4] < start and end - p.times[4] <= seconds
                   and (not same_role or p.role == c.role)
                   and not activity.possible_copy(p.times, c.times)]
        if options:
            p = max(options, key=lambda x: (x.times[4], x.times[0], -x.row))
            by_start = max(options, key=lambda x: (x.times[0], x.times[4], -x.row))
            if sum(q.times[4] == p.times[4] for q in options) > 1:
                ties.append(c.row)
            if p != by_start:
                changed.append(c.row)
            if p.fast != by_start.fast:
                flips.append(c.row)
            pairs[c.row] = by_start if mode == "onset" else p
    return pairs, (ties, changed, flips)


def day(e):
    return e.day if isinstance(e, turn.Forecast) else e.date


def exact_rotation(study, events, pairs, openings):
    # One position sees every label in its full published stratum once.
    strata = defaultdict(list)
    for e in events:
        strata[day(e), e.block if study == 18 else None].append(e.row)
    expectation = Fraction(0)
    for rows in strata.values():
        fast = sum(openings[r].fast for r in rows)
        prev = [(i, pairs[r].fast) for i, r in enumerate(rows) if r in pairs]
        mismatch_sum = sum(len(rows) - fast if bit else fast for _, bit in prev)
        # Also enumerate every offset as an independent arithmetic check.
        assert mismatch_sum == sum(openings[rows[i-k]].fast != bit
                                   for k in range(len(rows)) for i, bit in prev)
        expectation += Fraction(mismatch_sum, len(rows))
    return expectation


def acoustic_pool(root, study, openings):
    """Published acoustic screens only, before sensor eligibility and thinning."""
    from bisect import bisect_left, bisect_right
    kept = {}
    for tag, calls in turn.dialogues(root).items():
        if tag not in turn.PRIMARY:
            continue
        marks = sorted((t, row) for row, _, clicks in calls for t in clicks)
        times = [t for t, _ in marks]
        earlier = []
        for fifth, row, prefix in sorted((c[4], r, c[:5]) for r, _, c in calls if len(c) >= 5):
            first = prefix[0]
            if row in openings:
                if study == 13:
                    clean = bisect_right(times, fifth) - bisect_left(times, first - Decimal(".1")) == 5
                else:
                    left, right = bisect_left(times, first - Decimal(".5")), bisect_right(times, fifth)
                    clean = not any(abs(t-u) <= Decimal(".005") for t, r in marks[left:right]
                                    if r != row for u in prefix)
                    clean &= not any(activity.possible_copy(p, prefix) for p in earlier)
                if clean:
                    kept[row] = openings[row]
            earlier.append(prefix)
    return kept


def fit_data(study, sample, previous):
    """Prepare models once per deletion. Fit B again for every rotated current column."""
    dates = np.array([day(e) for e in sample])
    groups = [np.flatnonzero(dates == d) for d in np.unique(dates)]
    current = np.array([not e.slow if study == 13 else e.fast for e in sample])
    if study == 13:
        h = np.array([e.history for e in sample])
        y = np.array([e.turn for e in sample])
        # Preserve the published coding of the turn cue (1 = slow).
        hp = np.column_stack((h, ~previous))
        base, _ = turn.predict(h, y, dates)
        now, slopes = turn.predict(np.column_stack((h, ~current)), y, dates)
        prior, _ = turn.predict(hp, y, dates)

        def both(bits):
            return turn.predict(np.column_stack((hp, ~bits)), y, dates)[0]

        def loss(prediction):
            return np.abs(prediction - y)
    else:
        y = np.array([e.target for e in sample])
        hp = [replace(e, features=[*e.features, bit]) for e, bit in zip(sample, previous)]
        base = activity.predict(sample)
        now = activity.predict(sample, learn=True)
        slopes = None
        prior = activity.predict(hp)

        def both(bits):
            shifted = [replace(e, fast=bit) for e, bit in zip(hp, bits)]
            return activity.predict(shifted, learn=True)

        def loss(prediction):
            return (prediction - y)**2

    def by_date(prediction):
        errors = loss(prediction)
        return np.array([errors[g].mean() for g in groups])

    def joint(bits):
        return by_date(both(bits))

    scores = np.column_stack([by_date(base), by_date(now), by_date(prior), joint(current)])
    return scores, slopes, joint, current, dates


def conditional(joint, current, previous, dates, scores):
    # Draw once for each nonempty group, even when all labels are identical.
    rng = np.random.default_rng(0)
    groups = [np.flatnonzero((dates == d) & (previous == bit))
              for d in np.unique(dates) for bit in (False, True)]
    observed = (scores[:, 2] - scores[:, 3]).mean()
    hits = 0
    for _ in range(999):
        shifted = current.copy()
        for g in groups:
            if len(g):
                shifted[g] = np.roll(current[g], rng.integers(len(g)))
        u = (scores[:, 2] - joint(shifted)).mean()
        hits += int(u >= observed - 1e-12)
    return (hits + 1) / 1000


def bound(slopes, counts):
    return np.mean([abs(slopes[d]) * n[3] / n[1] for d, n in zip(DATES, counts) if n[1]])


def verdict(n, dates, u, d, deleted, tail):
    if n < 20 or dates < 4:
        return "identification gap"
    if u > 0 and d > 0 and min(deleted) > 0 and tail <= .05:
        return "specific information"
    return "no current-specific gain"


def analyze(study, events, openings, pairs, full_slopes):
    sample = [e for e in events if e.row in pairs]
    previous = np.array([pairs[e.row].fast for e in sample])
    scores, slopes, joint, current, dates = fit_data(study, sample, previous)
    assert list(np.unique(dates)) == DATES
    means = scores.mean(axis=0)
    u = scores[:, 2] - scores[:, 3]
    d = means[2] - means[1]
    ids = {e.row for e in events}
    different = {e.row for e, mismatch in zip(sample, previous != current) if mismatch}
    equal = set(pairs) - different
    counts, deleted, rows = [], [], []
    for date in DATES:
        here = {e.row for e in events if day(e) == date}
        rows.append(sorted(here & different))
        counts.append([len(here), len(here & set(pairs)), len(here & equal), len(rows[-1])])
        keep = dates != date
        remaining = [e for e in sample if day(e) != date]
        reduced = fit_data(study, remaining, previous[keep])[0]
        deleted.append((reduced[:, 2] - reduced[:, 3]).mean())
    tail = conditional(joint, current, previous, dates, scores)
    support = sum(bool(r) for r in rows)
    result = verdict(len(different), support, u.mean(), d, deleted, tail)
    rotation = exact_rotation(study, events, pairs, openings)
    bounds = (bound(slopes, counts), bound(full_slopes, counts)) if study == 13 else None
    return dict(study=study, sets=[ids, set(pairs), equal, different], counts=counts, rows=rows,
                means=means, u=u, d=d, deleted=deleted, tail=tail, support=support,
                verdict=result, rotation=rotation, bounds=bounds)


def numbers(values):
    return " ".join(map(str, values))


def report_pair(name, results, primary=False):
    a, b = results
    print(f"\n{name}")
    print("Date        #13  S   N   A   X      U         U-del     #18  S   N   A   X      U         U-del")
    for i, date in enumerate(DATES):
        print(date, *["    " + " ".join(f"{n:3}" for n in r["counts"][i]) +
                      f" {r['u'][i]:+10.6f} {r['deleted'][i]:+10.6f}" for r in results])
    for r in results:
        s = r["study"]
        rot = r["rotation"]
        print(f"#{s} {numbers(map(len, r['sets']))} on {r['support']} X dates | "
              f"rot {rot} = {float(rot):.8f} | X rows {numbers(sorted(r['sets'][3]))}")
        print("    H C P B " + " ".join(f"{v:.7f}" for v in r["means"]) +
              f" | U {np.mean(r['u']):+.7f} D {r['d']:+.7f} tail {r['tail']:.3f}" +
              (f" | {r['verdict']}" if primary else ""))
    unions = [x | y for x, y in zip(a["sets"], b["sets"])]
    common = a["sets"][3] & b["sets"][3]
    print(f"Distinct S N A X {numbers(map(len, unions))} | X in both {numbers(sorted(common)) or 'none'}")
    print("#13 MAE bound %.6f° (comparable C), %.6f° (310-row C), target 1°" % a["bounds"])


def run(root, mode):
    data, openings = inputs(root)
    complete = data[13]
    _, full_slopes = turn.predict(np.array([(*e.history, e.slow) for e in complete]),
                                  np.array([e.turn for e in complete]), np.array([e.day for e in complete]))
    pools = {s: acoustic_pool(root, s, openings) for s in data}
    descriptions = {
        "written": "Latest eligible fifth, window ends at current onset, gap and copy rules only.",
        "onset": "Diagnostic only. Latest eligible start, window ends at current onset, gap and copy rules only.",
        "screened": "Diagnostic only. Latest eligible fifth, window ends at onset, original acoustic screens.",
        "scouting": "Diagnostic only. Latest eligible fifth, window ends at current fifth, original acoustic screens.",
    }
    print("Previous cue | exploratory | seven dates | primary tags only")
    print(descriptions[mode])
    print("Previous fifth strictly before current onset in same REC. Apply role filter before choosing. Lag <= window.")
    print("S scored, N comparable, A agree, X disagree. S01 current rows, header = 1. Unions count each column separately.")
    print("H history, C +current, P +previous, B +both. Equal-date errors in degrees (#13) or squared log units (#18).")
    print("Fit and score on comparable rows. #13 bounds average |C slope| x X/N by date, using two training pools.")
    print("U = P - B, D = P - C. U-del drops that date and refits all folds. Rot = expected X rotating all scored labels.")
    print("Conditional tail uses 999 draws, default_rng(0) per run, sorted date then previous fast=False/True,")
    print("fifth-click order, zero shifts allowed, (1 + draws with U >= observed - 1e-12)/1000.")
    variants = [("Primary | 10 s", 10, False), ("Same local role | 10 s", 10, True),
                ("Any non-wearer role | 20 s", 20, False)]
    for i, (name, seconds, same) in enumerate(variants):
        results = []
        for study, events in data.items():
            source = pools[study] if mode in ("screened", "scouting") else openings
            pairs, _ = match(study, events, source, seconds, same, mode)
            results.append(analyze(study, events, openings, pairs, full_slopes))
        report_pair(name, results, i == 0 and mode == "written")
        if i == 0:
            decisions = [r["verdict"] for r in results]
    if mode != "written":
        return
    print("\nInterpretation and scouting check")
    print("The main previous-cue rule omits competing-mark screens, movement filters and thinning.")
    for study, events in data.items():
        _, (ties, changed, flips) = match(study, events, openings, 10, False)
        print(f"#{study} latest-fifth ties {len(ties)}. Ranking by start changes {len(changed)} matches. Label flips at row {numbers(flips)}.")
        clean, _ = match(study, events, pools[study], 10, False)
        scout, _ = match(study, events, pools[study], 10, False, "scouting")
        print(f"#{study} with original conflict/copy screens, N/X {len(clean)}/{sum(openings[r].fast != p.fast for r,p in clean.items())}."
              f" Also ending at current fifth gives N/X {len(scout)}/{sum(openings[r].fast != p.fast for r,p in scout.items())},"
              f" rot {float(exact_rotation(study, events, scout, openings)):.6f}.")
        if study == 13:
            counts = [[0, sum(day(e) == date and e.row in scout for e in events), 0,
                       sum(day(e) == date and e.row in scout and openings[e.row].fast != scout[e.row].fast
                           for e in events)] for date in DATES]
            print(f"Scouting bound reproduced with full #13 coefficients and comparable denominators: {bound(full_slopes, counts):.6f}°.")
    assert decisions == ["identification gap"] * 2
    print("Both studies have an identification gap (<20 disagreements each). Scores are descriptive only.")
    print("These dates cannot separate a current-call response from persistent acoustic state. No progress check.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--mode", choices=["written", "screened", "scouting", "onset"], default="written")
    args = parser.parse_args()
    run(args.root, args.mode)
