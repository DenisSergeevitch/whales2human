"""T02. Do two voices that start within 250 ms converge on the split-five form?

Replays the test frozen in paired-forms-plan.md on the S01 dialogue table.
Standard library only. All times are seconds on the tag clock.

    python3 -I experiments/paired_forms.py --dialogues "$D/S01/sperm-whale-dialogues.csv"

The six later dates are the test sample. The seven development dates are printed
as exploratory context because W03's rule was shaped on them.
"""
import argparse
import csv
import hashlib
import random
from collections import Counter, defaultdict
from math import sqrt
from pathlib import Path

HASH = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
# Deployment dates for the development tags, as published in closing.py.
DATES = {
    "sw106a": "2014-04-16", "sw106b": "2014-04-16",
    "sw114a": "2014-04-24", "sw114b": "2014-04-24",
    "sw119a": "2014-04-29", "sw119b": "2014-04-29",
    "sw061b": "2015-03-02",
    "sw078a": "2015-03-19", "sw078b": "2015-03-19", "sw078c": "2015-03-19",
    "sw085a": "2015-03-26",
    "sw090a": "2015-03-31", "sw090b": "2015-03-31",
}
DRAWS = 20000
BOOTSTRAP = 10000
MAX_LAG = 1.5
PREVIOUS_WINDOW = 16.0


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != HASH:
        raise ValueError("This replay uses row numbers from the release in SOURCES.md")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for number, row in enumerate(csv.DictReader(stream), start=2):
            row["row"] = number
            row["n"] = int(row["nClicks"])
            row["start"] = float(row["TsTo"])
            row["gaps"] = [float(row[f"ICI{k}"]) for k in range(1, row["n"])]
            row["end"] = row["start"] + sum(row["gaps"])
            row["tag"] = row["REC"][:6]
            row["day"] = row["tag"][2:5]
            yield row


def regular_opening(row):
    """First five clicks span 360-600 ms; longest of the four gaps <= 1.5 * shortest."""
    if row["n"] < 5:
        return False
    gaps = row["gaps"][:4]
    return 0.360 <= sum(gaps) <= 0.600 and max(gaps) <= 1.5 * min(gaps)


def split_five(row):
    """Exactly five clicks; gaps 1-2 in 200-320 ms; gaps 3-4 in 100-200 ms; first pair >= 1.4 * second."""
    if row["n"] != 5:
        return False
    gaps = row["gaps"]
    return (all(0.200 <= g <= 0.320 for g in gaps[:2]) and all(0.100 <= g <= 0.200 for g in gaps[2:])
            and sum(gaps[:2]) >= 1.4 * sum(gaps[2:]))


def eligible_pairs(rows):
    """Adjacent starts by different roles, with both roles recently active in the segment."""
    by_segment = defaultdict(list)
    for row in rows:
        by_segment[row["REC"]].append(row)
    pairs, zero_lag = [], 0
    for segment, calls in by_segment.items():
        calls.sort(key=lambda r: (r["start"], r["row"]))
        for index in range(len(calls) - 1):
            earlier, later = calls[index], calls[index + 1]
            if earlier["Whale"] == later["Whale"]:
                continue
            lag = later["start"] - earlier["start"]
            if lag == 0:
                zero_lag += 1
                continue
            if lag > MAX_LAG or earlier["n"] < 2 or later["n"] < 2:
                continue
            previous = {}
            for call in (earlier, later):
                own = [c for c in calls if c["Whale"] == call["Whale"] and c["start"] < call["start"]]
                if not own:
                    break
                last = own[-1]
                if not (last["end"] < earlier["start"] and last["start"] >= call["start"] - PREVIOUS_WINDOW):
                    break
                previous[call["Whale"]] = last
            if len(previous) != 2:
                continue
            same_length = earlier["n"] == later["n"]
            difference = (max(abs(a - b) for a, b in zip(earlier["gaps"], later["gaps"]))
                          if same_length and earlier["n"] > 1 else None)
            pairs.append({
                "segment": segment, "tag": earlier["tag"], "day": earlier["day"],
                "earlier": earlier, "later": later,
                "previous_earlier": previous[earlier["Whale"]],
                "previous_later": previous[later["Whale"]],
                "lag_ms": lag * 1000,
                "margin_ms": (lag - earlier["gaps"][0]) * 1000,
                "earlier_split": split_five(earlier), "later_split": split_five(later),
                "both_split": split_five(earlier) and split_five(later),
                "previous_earlier_split": split_five(previous[earlier["Whale"]]),
                "previous_later_split": split_five(previous[later["Whale"]]),
                "previous_regular": regular_opening(previous[earlier["Whale"]]) and regular_opening(previous[later["Whale"]]),
                "gap_difference_ms": None if difference is None else difference * 1000,
            })
    return pairs, zero_lag


def same_exchange(one, other):
    """Same two calls on another tag: equal click counts, gaps within 2 ms, lag within 2 ms."""
    if abs(one["lag_ms"] - other["lag_ms"]) >= 2:
        return False

    def match(a, b):
        return (a["n"] == b["n"] and all(abs(x - y) < 0.002 for x, y in zip(a["gaps"], b["gaps"])))

    return ((match(one["earlier"], other["earlier"]) and match(one["later"], other["later"]))
            or (match(one["earlier"], other["later"]) and match(one["later"], other["earlier"])))


def drop_duplicate_views(pairs):
    """Keep one view of an exchange heard on two tags of the same deployment day."""
    kept, dropped = [], []
    for pair in sorted(pairs, key=lambda p: (p["day"], p["tag"], p["segment"], p["earlier"]["start"])):
        twin = next((k for k in kept if k["day"] == pair["day"] and k["tag"] != pair["tag"]
                     and same_exchange(k, pair)), None)
        if twin:
            dropped.append((pair, twin))
        else:
            kept.append(pair)
    return kept, dropped


def mark_exchanges(pairs):
    """An exchange is a run of pairs in one segment between the same two roles, less than 16 s apart.

    Calls by the two roles often overlap, so consecutive pairs rarely share a call.
    """
    order = sorted(pairs, key=lambda p: (p["segment"], p["earlier"]["start"], p["earlier"]["row"]))
    current, previous = 0, None
    for pair in order:
        roles = {pair["earlier"]["Whale"], pair["later"]["Whale"]}
        if (previous and previous["segment"] == pair["segment"]
                and {previous["earlier"]["Whale"], previous["later"]["Whale"]} == roles
                and pair["earlier"]["start"] - previous["later"]["start"] < PREVIOUS_WINDOW):
            pair["exchange"] = current
        else:
            current += 1
            pair["exchange"] = current
        previous = pair
    return current


def contrast(pairs, outcome, cutoff=250.0):
    close = [p for p in pairs if p["lag_ms"] <= cutoff]
    far = [p for p in pairs if p["lag_ms"] > cutoff]
    hits_close = sum(p[outcome] for p in close)
    hits_far = sum(p[outcome] for p in far)
    difference = (hits_close / len(close) - hits_far / len(far)) if close and far else float("nan")
    return close, far, hits_close, hits_far, difference


def rotation_tail(pairs, outcome, block, cutoff, draws, seed):
    """Rotate the outcome sequence against the close/far sequence inside each block."""
    groups = defaultdict(list)
    for pair in sorted(pairs, key=lambda p: (p[block], p["earlier"]["start"], p["earlier"]["row"])):
        groups[pair[block]].append(pair)
    scores, total, n_close = [], 0, 0
    for group in groups.values():
        size = len(group)
        close = [p["lag_ms"] <= cutoff for p in group]
        hits = [p[outcome] for p in group]
        scores.append([sum(close[i] * hits[(i + shift) % size] for i in range(size)) for shift in range(size)])
        total += sum(hits)
        n_close += sum(close)
    n_far = len(pairs) - n_close
    if not n_close or not n_far or not scores:
        return float("nan"), 0

    def difference(close_hits):
        return close_hits / n_close - (total - close_hits) / n_far

    observed = difference(sum(block_scores[0] for block_scores in scores))
    rng = random.Random(seed)
    at_least = 0
    for _ in range(draws):
        rotated = sum(block_scores[rng.randrange(len(block_scores))] for block_scores in scores)
        at_least += difference(rotated) >= observed - 1e-12
    return observed, (1 + at_least) / (draws + 1)


def day_bootstrap(pairs, outcome, cutoff, draws, seed):
    days = defaultdict(list)
    for pair in pairs:
        days[pair["day"]].append(pair)
    names = sorted(days)
    rng = random.Random(seed)
    values = []
    for _ in range(draws):
        sample = [pair for _ in names for pair in days[rng.choice(names)]]
        _, _, _, _, value = contrast(sample, outcome, cutoff)
        if value == value:
            values.append(value)
    values.sort()
    return values[int(0.025 * len(values))], values[int(0.975 * len(values))], len(values)


def leave_one_day_out(pairs, outcome, cutoff):
    out = {}
    for day in sorted({p["day"] for p in pairs}):
        _, _, _, _, value = contrast([p for p in pairs if p["day"] != day], outcome, cutoff)
        out[day] = value
    return out


def describe(label, pairs, outcome, cutoff=250.0, block="segment", runs=True):
    close, far, hits_close, hits_far, difference = contrast(pairs, outcome, cutoff)
    if not close or not far:
        print(f"  {label}: no contrast ({len(close)} close, {len(far)} far)")
        return None
    line = (f"  {label}: close {hits_close}/{len(close)} ({hits_close / len(close):.1%}), "
            f"far {hits_far}/{len(far)} ({hits_far / len(far):.1%}), difference {difference:+.3f}")
    if runs:
        rotated, tail = rotation_tail(pairs, outcome, block, cutoff, DRAWS, 0)
        if abs(rotated - difference) > 1e-9:
            raise ValueError("Rotation and direct contrasts disagree")
        line += f", rotation tail {tail:.4f}"
    print(line)
    return difference


def report(name, pairs, zero_lag, dropped, note):
    print(f"\n== {name} ({note}) ==")
    days = sorted({p["day"] for p in pairs})
    print(f"  {len(pairs)} eligible pairs after removing {len(dropped)} duplicate views and "
          f"{zero_lag} zero-lag adjacencies")
    print(f"  {len({p['segment'] for p in pairs})} segments, {len({p['tag'] for p in pairs})} tags, "
          f"{len(days)} deployment days, {len({p['exchange'] for p in pairs})} exchanges")
    close = [p for p in pairs if p["lag_ms"] <= 250]
    print(f"  close (<=250 ms) {len(close)}, far {len(pairs) - len(close)}; "
          f"days with both: {sum(any(p['lag_ms'] <= 250 for p in pairs if p['day'] == d) and any(p['lag_ms'] > 250 for p in pairs if p['day'] == d) for d in days)}")
    print("  primary outcome, both new calls are split fives:")
    describe("all eligible pairs", pairs, "both_split")
    _, far, hits_close, hits_far, difference = contrast(pairs, "both_split")
    low, high, used = day_bootstrap(pairs, "both_split", 250.0, BOOTSTRAP, 0)
    print(f"    day bootstrap 95% interval [{low:+.3f}, {high:+.3f}] from {used} draws")
    rate_close, rate_far = hits_close / len(close), hits_far / len(far)
    spread = sqrt(rate_close * (1 - rate_close) / len(close) + rate_far * (1 - rate_far) / len(far))
    print(f"    plain two-proportion 95% interval [{difference - 1.96 * spread:+.3f}, {difference + 1.96 * spread:+.3f}]")
    print("    leave-one-day-out: " + ", ".join(f"{d} {v:+.3f}" for d, v in leave_one_day_out(pairs, "both_split", 250.0).items()))
    print("  secondary:")
    describe("1 later voice is a split five", pairs, "later_split")
    for value, label in ((False, "later voice's previous call was not a split five"), (True, "later voice's previous call was a split five")):
        describe(f"2 {label}", [p for p in pairs if p["previous_later_split"] is value], "later_split")
    describe("3 change opportunities, neither previous call a split five",
             [p for p in pairs if not p["previous_earlier_split"] and not p["previous_later_split"]], "both_split")
    describe("4 boundary 300 ms", pairs, "both_split", cutoff=300.0)
    kept = [p for p in pairs if not ((p["gap_difference_ms"] is not None and p["gap_difference_ms"] <= 20) or p["lag_ms"] < 20)]
    describe(f"5 without {len(pairs) - len(kept)} possible double annotations", kept, "both_split")
    describe("6 rotation inside each tag", pairs, "both_split", block="tag")
    bound = [p for p in close if p["both_split"]]
    early = [p for p in bound if p["margin_ms"] < 0]
    print(f"  7 close pairs with two split fives: {len(bound)}; later start before the earlier voice's "
          f"second click: {len(early)}")
    strict = [p for p in pairs if p["previous_regular"]]
    print(f"  8 strict W03 rule (both previous calls with a regular opening): {len(strict)} opportunities")
    print("  by deployment day (both split five, close vs far):")
    for day in days:
        group = [p for p in pairs if p["day"] == day]
        c = [p for p in group if p["lag_ms"] <= 250]
        f = [p for p in group if p["lag_ms"] > 250]
        tags = sorted({p["tag"] for p in group})
        print(f"    {day} [{', '.join(tags)}]: close {sum(p['both_split'] for p in c)}/{len(c)}, "
              f"far {sum(p['both_split'] for p in f)}/{len(f)}")
    return pairs


def check_published(pairs, path):
    """The strict rule must return the Dominica rows of the published W03 table."""
    with path.open(newline="", encoding="utf-8") as stream:
        published = [r for r in csv.DictReader(stream) if r["recording"][:6] in DATES]
    by_rows = {(p["earlier"]["row"], p["later"]["row"]): p for p in pairs if p["previous_regular"]}
    missing, different = [], []
    for row in published:
        key = (int(row["earlier"]), int(row["later"]))
        pair = by_rows.get(key)
        if pair is None:
            missing.append(key)
        elif (pair["segment"] != row["recording"]
              or abs(pair["lag_ms"] - float(row["lag_ms"])) > 1e-3
              or abs(pair["margin_ms"] - float(row["margin_ms"])) > 1e-3
              or int(pair["both_split"]) != int(row["both_split"])):
            different.append(key)
    extra = sorted(set(by_rows) - {(int(r["earlier"]), int(r["later"])) for r in published})
    print(f"  published W03 check: {len(published)} Dominica opportunities, "
          f"{len(published) - len(missing) - len(different)} reproduced, "
          f"{len(missing)} missing, {len(different)} different, {len(extra)} extra {extra}")
    return not missing and not different and not extra


def write_csv(path, samples):
    fields = ["sample", "date", "day", "tag", "segment", "earlier_row", "later_row", "earlier_role",
              "later_role", "lag_ms", "margin_ms", "close", "earlier_clicks", "later_clicks",
              "earlier_split", "later_split", "both_split", "previous_earlier_row", "previous_later_row",
              "previous_earlier_split", "previous_later_split", "gap_difference_ms", "exchange"]
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for sample, pairs in samples:
            for p in sorted(pairs, key=lambda p: (p["day"], p["tag"], p["segment"], p["earlier"]["start"])):
                writer.writerow({
                    "sample": sample, "date": DATES.get(p["tag"], ""), "day": p["day"], "tag": p["tag"],
                    "segment": p["segment"], "earlier_row": p["earlier"]["row"], "later_row": p["later"]["row"],
                    "earlier_role": p["earlier"]["Whale"], "later_role": p["later"]["Whale"],
                    "lag_ms": round(p["lag_ms"], 3), "margin_ms": round(p["margin_ms"], 3),
                    "close": int(p["lag_ms"] <= 250), "earlier_clicks": p["earlier"]["n"],
                    "later_clicks": p["later"]["n"], "earlier_split": int(p["earlier_split"]),
                    "later_split": int(p["later_split"]), "both_split": int(p["both_split"]),
                    "previous_earlier_row": p["previous_earlier"]["row"],
                    "previous_later_row": p["previous_later"]["row"],
                    "previous_earlier_split": int(p["previous_earlier_split"]),
                    "previous_later_split": int(p["previous_later_split"]),
                    "gap_difference_ms": "" if p["gap_difference_ms"] is None else round(p["gap_difference_ms"], 3),
                    "exchange": p["exchange"],
                })


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dialogues", type=Path, required=True)
    parser.add_argument("--sample", choices=("later", "development", "both"), default="both")
    parser.add_argument("--check", type=Path, metavar="PAIRED_STARTS_CSV")
    parser.add_argument("--csv", type=Path)
    args = parser.parse_args()
    rows = list(load(args.dialogues))
    print(f"{len(rows)} annotated calls on {len({r['tag'] for r in rows})} tags; "
          f"{sum(regular_opening(r) for r in rows)} regular openings, {sum(split_five(r) for r in rows)} split fives")
    later_rows = [r for r in rows if r["tag"] not in DATES]
    dev_rows = [r for r in rows if r["tag"] in DATES]
    print(f"later dates: {len(later_rows)} calls, {sum(regular_opening(r) for r in later_rows)} regular openings, "
          f"{sum(split_five(r) for r in later_rows)} split fives")
    print(f"development dates: {len(dev_rows)} calls, {sum(regular_opening(r) for r in dev_rows)} regular openings, "
          f"{sum(split_five(r) for r in dev_rows)} split fives")

    wanted = [("later", later_rows, "test sample, scored once"),
              ("development", dev_rows, "exploratory, W03's rule was shaped here")]
    samples = []
    for name, sample_rows, note in wanted:
        if args.sample not in (name, "both"):
            continue
        pairs, zero_lag = eligible_pairs(sample_rows)
        kept, dropped = drop_duplicate_views(pairs)
        mark_exchanges(kept)
        for pair, twin in dropped:
            print(f"  duplicate view removed: {pair['tag']} rows {pair['earlier']['row']}/{pair['later']['row']} "
                  f"= {twin['tag']} rows {twin['earlier']['row']}/{twin['later']['row']}")
        report(name, kept, zero_lag, dropped, note)
        if args.check and name == "development" and not check_published(kept, args.check):
            raise SystemExit("The strict rule no longer reproduces the published W03 table")
        samples.append((name, kept))
    if args.csv:
        write_csv(args.csv, samples)
        print(f"\nwrote {args.csv}")
