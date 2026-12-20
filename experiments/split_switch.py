"""Replay the T02 split-opening forecast from the pinned S01 dialogues."""
import argparse
import csv
import hashlib
import math
import random
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from itertools import accumulate, combinations, product
from pathlib import Path

import numpy as np


HASH = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
TAGS = {
    "2014-04-16": ("sw106a", "sw106b"),
    "2014-04-24": ("sw114b", "sw114a"),
    "2014-04-29": ("sw119a", "sw119b"),
    "2015-03-02": ("sw061b",),
    "2015-03-19": ("sw078a", "sw078b", "sw078c"),
    "2015-03-26": ("sw085a",),
    "2015-03-31": ("sw090b", "sw090a"),
}
DATES = {tag: day for day, tags in TAGS.items() for tag in tags}


@dataclass(frozen=True)
class Call:
    row: int
    rec: str
    role: str
    start: float
    gaps: tuple

    @property
    def tag(self):
        return self.rec[:6]

    @property
    def day(self):
        return DATES[self.tag]

    @property
    def valid(self):
        return len(self.gaps) >= 4 and all(math.isfinite(g) and g > 0 for g in self.gaps[:4])

    @property
    def span(self):
        return sum(self.gaps[:4])

    @property
    def fifth(self):
        return self.start + self.span

    @property
    def end(self):
        return self.start + sum(self.gaps)

    @property
    def regular(self):
        return self.valid and .36 <= self.span <= .60 and max(self.gaps[:4]) <= 1.5 * min(self.gaps[:4])

    @property
    def split(self):
        if not self.valid:
            return False
        a, b, c, d = self.gaps[:4]
        return (.20 <= a <= .32 and .20 <= b <= .32 and .10 <= c <= .20
                and .10 <= d <= .20 and a + b >= 1.4 * (c + d))


def grouped(items, key):
    result = defaultdict(list)
    for item in items:
        result[key(item)].append(item)
    return result


def read_calls(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != HASH:
        raise ValueError("S01 bytes do not match SOURCES.md")
    with path.open(newline="", encoding="utf-8-sig") as stream:
        return [Call(number, r["REC"], r["Whale"], float(r["TsTo"]),
                     tuple(float(r[f"ICI{i}"]) for i in range(1, int(r["nClicks"]))))
                for number, r in enumerate(csv.DictReader(stream), 2) if r["REC"][:6] in DATES]


def same_gaps(a, b):
    return len(a.gaps) == len(b.gaps) and all(abs(x - y) <= .002 for x, y in zip(a.gaps, b.gaps))


def ambiguity(calls):
    flagged = set()
    for group in grouped(calls, lambda c: c.tag).values():
        ordered = sorted(group, key=lambda c: (c.start, c.row))
        for i, a in enumerate(ordered):
            for b in ordered[i+1:]:
                delta = b.start - a.start
                if delta > 1:
                    break
                if (a.rec == b.rec and delta <= .002) or (a.role != b.role and same_gaps(a, b)):
                    flagged.update((a.row, b.row))
    focal = [c for c in calls if c.role == "1" and c.valid]
    for group in grouped(focal, lambda c: (c.day, len(c.gaps))).values():
        for a, b in combinations(group, 2):
            if a.tag != b.tag and same_gaps(a, b):
                flagged.update((a.row, b.row))
    return flagged


@dataclass(frozen=True)
class Case:
    prior: Call
    cue: Call
    target: Call
    features: tuple


def history(calls, prior, cue):
    recent = [c for c in calls if cue.start - 16 <= c.start < cue.start]
    counts, fractions = [], []
    for focal in (True, False):
        group = [c for c in recent if (c.role == "1") == focal]
        openings = [c for c in group if c.valid and c.fifth <= cue.start]
        counts.append(len(group))
        fractions.append(sum(c.split for c in openings) / len(openings) if openings else 0)
    return (prior.span, cue.start - prior.start, *counts, *fractions, cue.span)


def select(calls, flagged, chosen, margin=.25, broaden=False, audit=None):
    cases, exclusions = [], defaultdict(Counter)
    for rec, group in sorted(grouped(calls, lambda c: c.rec).items()):
        tag = rec[:6]
        if tag not in chosen:
            continue
        group.sort(key=lambda c: (c.start, c.row))
        stats = exclusions[tag]
        wearer = [c for c in group if c.role == "1"]
        stats["annotated wearer starts"] += len(wearer)
        stats["non-focal calls"] += len(group) - len(wearer)
        stats["flagged calls"] += sum(c.row in flagged for c in group)
        for i, prior in enumerate(wearer):
            if i + 1 == len(wearer):
                stats["last wearer start (no within-file follow-up)"] += 1
                continue
            target = wearer[i+1]
            eligible = prior.valid if broaden else prior.regular
            if not eligible or not all(math.isfinite(g) and g > 0 for g in prior.gaps):
                stats["prior ineligible/invalid"] += 1
                continue
            cue = next((c for c in group if c.role != "1" and c.valid
                        and prior.end < c.start < target.start and c.start <= prior.start + 16), None)
            if cue is None:
                stats["no qualifying annotated cue"] += 1
                continue
            if flagged.intersection((prior.row, cue.row, target.row)):
                stats["ambiguous prior/cue/target"] += 1
                continue
            lag = target.start - cue.fifth
            if audit is not None and lag <= 8:
                window = "underway" if lag <= 0 else "within margin" if lag <= margin else "forecast window"
                audit[window].append((prior, cue, target))
            if lag <= 0:
                stats["return already underway at fifth click"] += 1
                continue
            if lag <= margin:
                stats["return within receipt margin"] += 1
                continue
            if lag > 8:
                stats["return outside horizon"] += 1
                continue
            if not target.valid:
                stats["target fewer than five positive clicks"] += 1
                continue
            features = history(group, prior, cue)
            if broaden:
                features += (int(prior.regular), int(prior.split))
            cases.append(Case(prior, cue, target, features))
            stats["scored"] += 1
    return cases, exclusions


def report_timing(audit):
    """Retrospective only. Never use early starts as forecast opportunities."""
    print("  Timing audit: split returns / valid returns with split vs other cues")
    for window in ("underway", "within margin", "forecast window"):
        rows = audit[window]
        valid = [(a, b, c) for a, b, c in rows if c.valid]
        counts = []
        for split in (True, False):
            outcomes = [c.split for _, b, c in valid if b.split == split]
            counts.append(f"{sum(outcomes)}/{len(outcomes)}")
        print(f"  {window}: {' vs '.join(counts)}, invalid targets {len(rows)-len(valid)}")
        if window != "forecast window":
            for prior, cue, target in valid:
                if cue.split and target.split:
                    form = "regular" if prior.regular else "split" if prior.split else "other"
                    print(f"    {cue.day} {cue.rec} {form} to split {prior.row}/{cue.row}/{target.row} "
                          f"start minus fifth {(target.start - cue.fifth)*1000:+.3f} ms")


def arrivals(call):
    return tuple(accumulate(call.gaps, initial=call.start))


def conflicts(calls, recording):
    """Flag competing click assignments and overlap within one role."""
    flags = set()
    for call in calls:
        opening = arrivals(call)[:5]
        for other in recording:
            if other.row == call.row or other.end < call.start - .002 or other.start > call.end + .002:
                continue
            pair = f"{min(call.row, other.row)}/{max(call.row, other.row)}"
            if call.role == other.role and call.start < other.end and other.start < call.end:
                flags.add(f"overlap:{pair}")
            if any(abs(t-u) <= .002 for t in opening for u in arrivals(other)):
                flags.add(f"mark:{pair}")
    return flags


def within_call(audit, calls):
    """Could the first short gap have waited for the incoming fifth click?"""
    by_rec = grouped(calls, lambda c: c.rec)
    rows = []
    print("\nUnderway split pairs, signed margins in ms (B = role 1)")
    print("  Date REC prior A B prior_form B2-A5 B3-A5 B4-A5 B5-A5 B3-A4 flags")
    for prior, a, b in audit["underway"]:
        if not (a.split and b.split):
            continue
        flags = conflicts((a, b), by_rec[a.rec])
        x, y = arrivals(a), arrivals(b)
        margins = [1000 * (t - x[4]) for t in y[1:5]] + [1000 * (y[2] - x[3])]
        form = "regular" if prior.regular else "split" if prior.split else "other"
        print(f"  {a.day} {a.rec} {prior.row} {a.row} {b.row} {form}",
              *(f"{m:+.3f}" for m in margins), ",".join(sorted(flags)) or "-")
        rows.append((a.day, prior.split, flags, margins))

    if not rows:
        return
    dates = Counter(r[0] for r in rows)
    largest = dates.most_common(1)[0][0]
    print("  Counts earlier by >2 ms, column order as above")
    for name, sample in (("All", rows), ("Screened", [r for r in rows if not r[2]])):
        subsets = grouped(sample, lambda r: r[0])
        subsets["total"] = sample
        subsets["non-split prior"] = [r for r in sample if not r[1]]
        subsets[f"without {largest}"] = [r for r in sample if r[0] != largest]
        for label, group in subsets.items():
            counts = [sum(r[3][i] < -2 for r in group) for i in range(5)]
            print(f"  {name} {label} n={len(group)}:", *counts)


def fit(train_x, train_y, test_x):
    center = train_x.mean(axis=0)
    scale = train_x.std(axis=0)
    scale[scale == 0] = 1
    train = np.column_stack((np.ones(len(train_x)), (train_x - center) / scale))
    test = np.column_stack((np.ones(len(test_x)), (test_x - center) / scale))
    penalty = np.eye(train.shape[1])
    penalty[0, 0] = 0
    coef = np.linalg.solve(train.T @ train + penalty, train.T @ train_y)
    return np.clip(test @ coef, 0, 1), coef[-1]


def forecasts(cases, cue_values=None):
    x = np.array([c.features for c in cases])
    y = np.array([c.target.split for c in cases], dtype=float)
    days = np.array([c.cue.day for c in cases])
    if cue_values is None:
        cue_values = np.array([c.cue.split for c in cases], dtype=float)
    extra = np.column_stack((x, cue_values))
    baseline, augmented = np.empty(len(cases)), np.empty(len(cases))
    slopes = {}
    for day in sorted(set(days)):
        test = days == day
        baseline[test], _ = fit(x[~test], y[~test], x[test])
        augmented[test], slopes[day] = fit(extra[~test], y[~test], extra[test])
    return baseline, augmented, slopes


def losses(cases, baseline, augmented):
    outcome = np.array([c.target.split for c in cases], dtype=float)
    dates = grouped(range(len(cases)), lambda i: cases[i].cue.day)
    return {d: (np.mean((baseline[ix] - outcome[ix])**2), np.mean((augmented[ix] - outcome[ix])**2))
            for d, ix in sorted(dates.items())}


def gain(scores):
    return np.mean([a - b for a, b in scores.values()])


def summarize(label, cases, details=False, broaden=False):
    print(f"\n{label}: {len(cases)} scored returns on {len({c.cue.day for c in cases})} dates")
    for day, group in sorted(grouped(cases, lambda c: c.cue.day).items()):
        values = []
        for split in (True, False):
            exposure = [c for c in group if c.cue.split == split]
            values.append(f"{sum(c.target.split for c in exposure)}/{len(exposure)}")
        print(f"  {day} split / other: {' vs '.join(values)} ({len({c.cue.rec for c in group})} REC)")
    for split in (True, False):
        exposure = [c for c in cases if c.cue.split == split]
        print(f"  {'Split' if split else 'Other'} overall: {sum(c.target.split for c in exposure)}/{len(exposure)}")
    if broaden:
        for prior_split in (False, True):
            counts = []
            for cue_split in (True, False):
                group = [c for c in cases if c.prior.split == prior_split and c.cue.split == cue_split]
                counts.append(f"{sum(c.target.split for c in group)}/{len(group)}")
            print(f"  Prior {'split' if prior_split else 'non-split'}: {' vs '.join(counts)}")
        date_errors = [np.mean([c.prior.split != c.target.split for c in group])
                       for group in grouped(cases, lambda c: c.cue.day).values()]
        if date_errors:
            print(f"  Equal-date persistence Brier {np.mean(date_errors):.8f}")
    if len({c.cue.day for c in cases}) < 2:
        print("  Insufficient dates to fit a held-date model.")
        return
    baseline, augmented, slopes = forecasts(cases)
    scores = losses(cases, baseline, augmented)
    effects = [a - b for a, b in scores.values()]
    actual = gain(scores)
    flipped = [np.mean(np.array(effects) * signs) for signs in product((-1, 1), repeat=len(effects))]
    print("  Date        baseline    +cue        gain        cue slope")
    for day, (a, b) in scores.items():
        print(f"  {day}  {a:.8f}  {b:.8f}  {a-b:+.8f}  {slopes[day]:+.8f}")
    a, b = np.mean(list(scores.values()), axis=0)
    print(f"  Equal-date Brier {a:.8f} vs {b:.8f}; gain {actual:+.8f}")
    print(f"  Whole-date sign flip: {sum(v >= actual - 1e-12 for v in flipped)}/{len(flipped)}")
    print("  Omit one date's loss: " + ", ".join(f"{d} {gain({k: v for k, v in scores.items() if k != d}):+.8f}" for d in scores))
    if details:
        print("  Date REC prior cue target split_cue split_next lag_s baseline augmented")
        for c, p, q in zip(cases, baseline, augmented):
            print(f"  {c.cue.day} {c.cue.rec} {c.prior.row} {c.cue.row} {c.target.row} "
                  f"{int(c.cue.split)} {int(c.target.split)} {c.target.start-c.cue.fifth:.6f} {p:.8f} {q:.8f}")


def check_matches(blocks):
    """Post hoc raw alignment on the one date with movable cues. No refitting."""
    offsets = []
    print("  REC role span_bin_start_s returns split_cues split_returns matches time_range_s cue_rows")
    for block in blocks:
        cue = block[0].cue
        x = [int(c.cue.split) for c in block]
        y = [int(c.target.split) for c in block]
        n = len(block)
        counts = [sum(x[i - shift] * y[i] for i in range(n)) for shift in range(n)]
        offsets.append(counts)
        rows = ",".join(str(c.cue.row) for c in block)
        print(f"  {cue.rec} {cue.role} {math.floor(cue.span / .2) * .2:.1f} "
              f"{n} {sum(x)} {sum(y)} {counts[0]} {block[-1].cue.start - cue.start:.4f} {rows}")
    totals = [sum(counts) for counts in product(*offsets)]
    observed = totals[0]  # all offsets zero
    print(f"  Post hoc matches: {observed} vs {np.mean(totals):.6f} under rotation, "
          f"{sum(t >= observed for t in totals)}/{len(totals)} at least as many")


def rotation(cases, *, describe_matches=False):
    groups = grouped(cases, lambda c: (c.cue.rec, c.cue.role, math.floor(c.cue.span / .2)))
    movable = [sorted(group, key=lambda c: (c.cue.start, c.cue.row)) for group in groups.values()
               if len({c.cue.split for c in group}) == 2]
    sample = [c for group in movable for c in group]
    print(f"\nRotation sample: {len(sample)} returns, {len(movable)} mixed blocks, "
          f"{len({c.cue.day for c in sample})} dates")
    if len({c.cue.day for c in sample}) < 2:
        print("  Rotation unavailable under frozen rule.")
        if describe_matches and movable:
            check_matches(movable)
        return
    real = np.array([c.cue.split for c in sample])
    base, plus, _ = forecasts(sample, real)
    observed = gain(losses(sample, base, plus))
    rng = random.Random(13)
    null = []
    for _ in range(499):
        rotated = np.concatenate([np.roll([c.cue.split for c in group], rng.randrange(len(group)))
                                  for group in movable])
        a, b, _ = forecasts(sample, rotated)
        null.append(gain(losses(sample, a, b)))
    print(f"  Actual gain {observed:+.8f}; rotated mean {np.mean(null):+.8f}; "
          f"tail {(1+sum(v >= observed - 1e-12 for v in null))}/500")


def read_motion(cases, folder):
    """Use only pre-onset tag history. Keep the W02 release guards."""
    from scipy.io import loadmat

    release = {"sw061b": 26830, "sw078a": 35600, "sw085a": 34260, "sw090b": 32485,
               "sw106a": 30655, "sw114b": 23390, "sw119a": 33470}
    manifest = Path(__file__).with_name("inputs.sha256")
    hashes = {name: sha for sha, name in map(str.split, manifest.read_text().splitlines())}
    motion = {}
    for tag, group in grouped(cases, lambda c: c.cue.tag).items():
        path = folder / f"sw{DATES[tag][2:4]}_{tag[2:]}prh10.mat"
        if hashlib.sha256(path.read_bytes()).hexdigest() != hashes["S06/" + path.name]:
            raise ValueError(f"Unexpected S06 checksum for {path.name}")
        data = loadmat(path, squeeze_me=True, variable_names=["p", "pitch", "fs"])
        if data["fs"] != 10:
            raise ValueError(f"{tag}: expected 10 Hz")
        raw = np.column_stack((data["p"], data["pitch"]))[:10 * (release[tag] - 30)]
        for case in group:
            i = math.floor(10 * (case.cue.start - 1))
            window = raw[i-54:i+1]
            if i <= 54 or case.target.fifth * 10 > len(raw) - 1 or not np.isfinite(window).all():
                print(f"  Missing tag coverage for {tag}, cue row {case.cue.row}")
                continue
            early = np.median(window[:5], axis=0)
            depth, pitch = np.median(window[-5:], axis=0)
            motion[case.cue.row] = (depth, (depth - early[0]) / 5, pitch, pitch - early[1])
    return motion


def refit_without_date(cases):
    print("  Omit one date and refit all remaining folds:")
    for day in sorted({c.cue.day for c in cases}):
        remainder = [c for c in cases if c.cue.day != day]
        if len({c.cue.day for c in remainder}) < 2:
            print(f"    {day} insufficient dates")
            continue
        base, plus, _ = forecasts(remainder)
        print(f"    {day} {gain(losses(remainder, base, plus)):+.8f}")


def motion_control(primary, wider, folder, details, calls, flagged):
    by_rec = grouped(calls, lambda c: c.rec)
    history = read_motion(wider, folder)
    for name, sample in (("Primary", primary), ("Broadened", wider)):
        matched = [c for c in sample if c.cue.row in history]
        print(f"\n{name} tag coverage: {len(matched)}/{len(sample)}")
        summarize(name + " matched without motion", matched, details)
        motion = [replace(c, features=c.features + history[c.cue.row]) for c in matched]
        summarize(name + " with motion", motion, details)
        refit_without_date(motion)

        keep = set()
        for c in matched:
            group = by_rec[c.cue.rec]
            flags = conflicts((c.prior, c.cue, c.target), group)
            flags.update(f"history:{r.row}" for r in group
                         if r.row in flagged and c.cue.start - 16 <= r.start < c.cue.start)
            if flags:
                print(f"  Exclude cue {c.cue.row}:", *sorted(flags))
            else:
                keep.add(c.cue.row)
        for label, rows in (("without motion", matched), ("with motion", motion)):
            screened = [c for c in rows if c.cue.row in keep]
            summarize(f"{name} screened {label}", screened, details)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dialogues", type=Path)
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--sensitivity", action="store_true", help="Also score the broadened prior-opening rule")
    parser.add_argument("--tags", type=Path, help="Add pre-cue S06 motion controls (includes --sensitivity)")
    args = parser.parse_args()
    calls = read_calls(args.dialogues)
    flags = ambiguity(calls)
    primary = {tags[0] for tags in TAGS.values()}
    audit = defaultdict(list)
    cases, exclusions = select(calls, flags, primary, audit=audit)
    print(f"{len(calls)} calls on seven development dates (all tags), {len(flags)} flagged")
    for tag, stats in sorted(exclusions.items()):
        print(tag, dict(stats))
    summarize("Primary", cases, args.details)
    if args.details:
        report_timing(audit)
    rotation(cases)
    stricter, _ = select(calls, flags, primary, margin=1)
    summarize("One-second margin", stricter)
    for tags in TAGS.values():
        for alt in tags[1:]:
            substitute, _ = select(calls, flags, (primary - {tags[0]}) | {alt})
            summarize(f"Substitute {alt} for {tags[0]}", substitute)
    if args.sensitivity or args.tags:
        audit = defaultdict(list)
        wider, exclusions = select(calls, flags, primary, broaden=True, audit=audit)
        print("\nBroadened exclusions:")
        for tag, stats in sorted(exclusions.items()):
            print(tag, dict(stats))
        summarize("Broadened prior", wider, args.details, broaden=True)
        if args.details:
            report_timing(audit)
        rotation(wider, describe_matches=True)
        refit_without_date(wider)
        if args.details:
            within_call(audit, calls)
        if args.tags:
            motion_control(cases, wider, args.tags, args.details, calls, flags)
        switches = [c for c in wider if not c.prior.split]
        summarize("Broadened non-split prior", switches, args.details, broaden=True)
        rotation(switches)
        stricter, _ = select(calls, flags, primary, margin=1, broaden=True)
        summarize("Broadened one-second margin", stricter, broaden=True)
        for tags in TAGS.values():
            for alt in tags[1:]:
                substitute, _ = select(calls, flags, (primary - {tags[0]}) | {alt}, broaden=True)
                summarize(f"Broadened substitute {alt} for {tags[0]}", substitute, broaden=True)


if __name__ == "__main__":
    main()
