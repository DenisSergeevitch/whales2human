"""Replay W02, then score candidates lacking the fixed future-coverage gate."""
import argparse
import csv
import math
import sys
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.ndimage import median_filter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from check_inputs import verify
from w02_later import DEV_FLAGS, DEV_TAGS, conflicts, duplicates, load_calls

VISIT = 50
HORIZON = 12000
GATE = 12050


@dataclass(frozen=True)
class Decision:
    date: str
    tag: str
    row: int
    fast: int
    down: int
    away: int | None
    followup: int
    return_offset: int | None


def load_raw(tagdir, tag, date):
    key = f"sw{date[2:4]}_{tag[2:]}prh10.mat"
    path = tagdir / key
    verify(f"S06/{key}", path)
    record = loadmat(path, squeeze_me=True, variable_names=["p", "fs"])
    raw = np.asarray(record["p"], dtype=float)
    if tag in DEV_FLAGS:
        raw = raw[:10 * (DEV_FLAGS[tag] - 30)]
    if record["fs"] != 10 or raw.ndim != 1 or not np.isfinite(raw).all():
        raise ValueError(f"{tag}: invalid W02 depth stream")
    raw[0] = raw[1]
    return raw


def depth_and_visits(raw):
    depth = np.roll(median_filter(raw, 5, mode="nearest"), 2)
    depth[:4] = np.nan
    shallow = depth <= 10
    visits = np.flatnonzero(
        np.convolve(shallow.astype(int), np.ones(VISIT, dtype=int), "valid") == VISIT
    )
    return depth, visits


def observed_return(depth, visits, fifth):
    i = np.searchsorted(visits, fifth)
    offset = int(visits[i] - fifth) if i < len(visits) else None
    if offset is not None and offset < HORIZON:
        return 0, offset
    # The earliest possible incomplete visit starts just after the last
    # deep sample. A known deep sample exists at fifth.
    last_deep = np.flatnonzero(depth[fifth:] > 10)[-1] + fifth
    if last_deep + 1 >= fifth + HORIZON:
        return 1, None
    return None, None


def pick_tag(calls, depth, visits, manifest, excluded, date, tag):
    by_row = {c["row"]: c for c in calls}
    occupied = set()
    selected = set()
    base, added, issues = [], [], Counter()

    def at_fifth(c):
        span = sum(c["ici"][:4])
        return span, math.floor(10 * (c["t"] + span))

    def evaluate(c, span, fifth):
        i6, i1 = round(10 * (c["t"] - 6)), round(10 * (c["t"] - 1))
        if i6 < 4 or not np.isfinite(depth[[i6, i1]]).all():
            return None
        down = (depth[i1] - depth[i6]) / 5 >= .9
        outcome, offset = observed_return(depth, visits, fifth)
        return Decision(date, tag, c["row"], int(span < .5), int(down),
                        outcome, len(depth) - fifth, offset)

    for record in manifest:
        c = by_row[record["dialogue_row"]]
        span, fifth = at_fifth(c)
        if c["whale"] != "1" or c["n"] < 5 or depth[fifth] <= 10:
            raise ValueError(f"Manifest call invalid at row {c['row']}")
        result = evaluate(c, span, fifth)
        old = tuple(record[key] for key in ("fast", "descending", "away"))
        if result is None or result.followup < GATE or old != (result.fast, result.down, result.away):
            raise ValueError(f"Manifest decision changed at row {c['row']}")
        excursion = int(np.searchsorted(visits, fifth))
        if excursion in occupied:
            raise ValueError(f"Multiple W02 calls in excursion at row {c['row']}")
        occupied.add(excursion)
        base.append(result)

    full_ids = set()
    for c in calls:
        if c["n"] < 5:
            continue
        span, fifth = at_fifth(c)
        if not 4 <= fifth < len(depth):
            continue
        tail = len(depth) - fifth < GATE
        if tail:
            issues["tail prefixes"] += 1
        if c["whale"] != "1":
            continue
        if tail:
            issues["tail wearer prefixes"] += 1
        if depth[fifth] <= 10:
            continue
        if tail:
            issues["tail deep wearer prefixes"] += 1
        excursion = int(np.searchsorted(visits, fifth))
        if excursion in selected:
            if tail:
                issues["tail deep prefixes after excursion's first decision"] += 1
            continue
        if c["row"] in excluded:
            issues["tail screened" if tail else "covered screened"] += 1
            continue
        selected.add(excursion)
        if not tail:
            full_ids.add(c["row"])
            continue
        if excursion in occupied:
            issues["tail manifest collision"] += 1
            continue
        result = evaluate(c, span, fifth)
        if result is None:
            issues["tail movement unavailable"] += 1
        else:
            added.append(result)
    return base, added, full_ids, issues


def bounds(rows):
    counts = Counter((r.fast, r.away) for r in rows)
    totals = [sum(counts[b, label] for label in (0, 1, None)) for b in (0, 1)]
    risk = None
    if all(totals):
        slow, fast = (Fraction(counts[b, 1], totals[b]) for b in (0, 1))
        unknown_slow, unknown_fast = (Fraction(counts[b, None], totals[b]) for b in (0, 1))
        risk = fast - slow - unknown_slow, fast - slow + unknown_fast
    known_gap = sum(int(r.fast == r.away) - int(r.down == r.away) for r in rows)
    unknown_gap = sum(r.fast != r.down for r in rows if r.away is None)
    gap = (known_gap - unknown_gap, known_gap + unknown_gap)
    return counts, risk, gap


def read_inputs(dialogues):
    fields = ("dialogue_row", "fast", "descending", "away")
    with (HERE / "dive-events.csv").open(encoding="utf-8", newline="") as f:
        records = list(csv.DictReader(f))
    for record in records:
        for field in fields:
            record[field] = int(record[field])
    dates = {rec["tag"]: rec["date"] for rec in records}
    if set(DEV_TAGS) != set(dates):
        raise ValueError("Unexpected launch tags")
    calls = load_calls(dialogues, DEV_TAGS)
    excluded = conflicts(calls) | duplicates(calls, DEV_TAGS, dates)
    return records, dates, calls, excluded


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dialogues", type=Path, required=True)
    parser.add_argument("--tags", type=Path, required=True)
    return parser.parse_args()


def describe(label, rows, calculator):
    counts, risk, gap = calculator(rows)
    groups = [tuple(counts[b, label] for label in (1, 0, None)) for b in (1, 0)]
    risk_text = "undefined" if risk is None else f"{risk[0]} to {risk[1]}"
    print(f"{label}: n={len(rows)} fast and slower (long, short, unknown) {groups}; "
          f"risk gap {risk_text}; paired correct-count gap {gap[0]} to {gap[1]}")


def report(base, added, dates, full_ids, issues, calculator):
    original_ids = {r.row for r in base}
    print(f"Coverage gate: recovered {len(original_ids & full_ids)}/{len(base)} original locator IDs;"
          f" manifest only {sorted(original_ids - full_ids)}; selector only {sorted(full_ids - original_ids)}")
    print("Selection funnel:", dict(sorted(issues.items())))
    missed = {r.row for r in base if r.fast != r.away or r.down != r.away}
    print(f"Original correct sound {sum(r.fast == r.away for r in base)}/{len(base)},"
          f" descent {sum(r.down == r.away for r in base)}/{len(base)}; miss union {sorted(missed)}")
    for r in sorted(added, key=lambda r: (r.date, r.tag, r.row)):
        stop = "release guard" if r.tag in DEV_FLAGS else "file end"
        print(f"Edge {r.date} {r.tag} row {r.row}, fast {r.fast}, descent {r.down},"
              f" away {r.away}, follow-up {r.followup} samples, return {r.return_offset}, {stop}")
    describe("Original", base, calculator)
    describe("Edge only", added, calculator)
    describe("Combined", base + added, calculator)
    for date in sorted(set(dates.values())):
        describe(f"Date {date}", [r for r in base + added if r.date == date], calculator)
        describe(f"Without {date}", [r for r in base + added if r.date != date], calculator)


def main():
    args = arguments()
    manifest, dates, calls, excluded = read_inputs(args.dialogues)
    base, added, full_ids, issues = [], [], set(), Counter()
    for tag, date in dates.items():
        raw = load_raw(args.tags, tag, date)
        depth, visits = depth_and_visits(raw)
        records = [r for r in manifest if r["tag"] == tag]
        original, extra, selected, skipped = pick_tag(
            calls[tag], depth, visits, records, excluded, date, tag
        )
        base.extend(original)
        added.extend(extra)
        full_ids.update(selected)
        issues.update(skipped)
    report(base, added, dates, full_ids, issues, bounds)


if __name__ == "__main__":
    main()
