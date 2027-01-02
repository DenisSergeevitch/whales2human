"""Independent reverse-search recount of the #3066 scope audit."""

import csv
import hashlib
import io
import math
import random
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path


def load(path, expected):
    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError(f"Unexpected input hash: {path}")
    contents = csv.reader(io.StringIO(raw.decode("utf-8-sig")))
    header = next(contents)
    return [dict(zip(header, values)) for values in contents]


def clock(value):
    return int(Fraction(value) * 10**9)


def groups(dialogue_data):
    allowed = {"106a", "114b", "119b", "061b", "078a", "085a", "090b"}
    recordings = defaultdict(list)
    for line, item in enumerate(dialogue_data, 2):
        rec = item["REC"]
        if rec[2:6] not in allowed:
            continue
        gaps = tuple(clock(item[f"ICI{k}"]) for k in range(1, min(int(item["nClicks"]), 3)))
        recordings[rec].append((clock(item["TsTo"]), line, int(item["Whale"]), gaps, int(item["nClicks"])))
    return {rec: sorted(group) for rec, group in recordings.items()}


def link(group, retag):
    times = [time for time, *_ in retag]
    raw = []
    for start, _, _, gaps, clicks in group:
        first = bisect_left(times, start - 2_000_000)
        last = bisect_right(times, start + 2_000_000)
        matching = retag[first:last]
        bouts = {bout for _, bout, _ in matching}
        if len(bouts) > 1:
            bouts = set()
            for _, bout, annotation in matching:
                if Fraction(annotation["nClicks"]) != clicks:
                    continue
                nearby = all(annotation[f"ICI{index}"] and
                             -2_000_000 <= clock(annotation[f"ICI{index}"]) - gap <= 2_000_000
                             for index, gap in enumerate(gaps, 1))
                if nearby:
                    bouts.add(bout)
        raw.append(bouts.pop() if len(bouts) == 1 else None)
    anchors = [ix for ix, value in enumerate(raw) if value is not None]
    joined = raw.copy()
    for left, right in zip(anchors, anchors[1:]):
        if raw[left] == raw[right]:
            joined[left + 1:right] = [raw[left]] * (right - left - 1)
    return joined, (sum(value is not None for value in raw),
                    sum(value is not None for value in joined) - len(anchors),
                    sum(value is None for value in joined))


def evaluate(group, scope=None):
    times, row_ids, raw_roles, gaps, _ = zip(*group)
    roles = tuple((role, scope[ix] if scope[ix] is not None else -row_ids[ix])
                  if scope is not None and role != 1 else (role, 0)
                  for ix, role in enumerate(raw_roles))
    freq_times = Counter(times)
    follow = {}
    usable = []
    for ix, time in enumerate(times):
        cutoff = time + sum(gaps[ix])
        if len(gaps[ix]) != 2 or freq_times[time] > 1 or (ix + 1 < len(times) and times[ix + 1] <= cutoff):
            continue
        usable.append(ix)
        if ix + 1 < len(times) and times[ix + 1] - cutoff <= 8 * 10**9 and freq_times[times[ix + 1]] == 1:
            follow[ix] = ix + 1
    valid = {}
    stopped = {}
    for ix in usable:
        recent = []
        for prior in range(ix - 1, bisect_left(times, times[ix] - 30 * 10**9) - 1, -1):
            if roles[prior] != roles[ix] and all(roles[prior] != roles[chosen] for chosen in recent):
                recent.append(prior)
                if len(recent) == 2:
                    break
        if len(recent) < 2 or any(freq_times[times[prior]] != 1 for prior in recent):
            stopped[row_ids[ix]] = "no unique pair"
            continue
        candidate_roles = {roles[prior] for prior in recent}
        history = {role: [] for role in candidate_roles}
        for origin in range(ix - 1, -1, -1):
            follower = follow.get(origin)
            if (follower is not None and times[follower] < times[ix] and roles[origin] == roles[ix]
                    and roles[follower] in candidate_roles):
                history[roles[follower]].append(origin)
        if not all(history.values()):
            stopped[row_ids[ix]] = "no two-sided history"
            continue
        if ix not in follow:
            stopped[row_ids[ix]] = "no timely or unique mark"
            continue
        target = follow[ix]
        if roles[target] == roles[ix]:
            stopped[row_ids[ix]] = "caller again"
            continue
        if roles[target] not in candidate_roles:
            stopped[row_ids[ix]] = "outsider"
            continue
        past = [origin for origins in history.values() for origin in origins]
        nearest = min(past, key=lambda origin: (
            sum(abs(math.log(now / before)) for now, before in zip(gaps[ix], gaps[origin])),
            -times[origin], row_ids[origin]))
        most_recent = max(past)
        near_role, latest_role = roles[follow[nearest]], roles[follow[most_recent]]
        choices = (near_role, roles[recent[0]], latest_role,
                   max(candidate_roles, key=lambda role: (len(history[role]), role == latest_role)),
                   next(role for role in candidate_roles if role != near_role))
        valid[row_ids[ix]] = (row_ids[target], tuple(row_ids[prior] for prior in recent),
                              (row_ids[nearest], row_ids[follow[nearest]]),
                              (row_ids[most_recent], row_ids[follow[most_recent]]),
                              tuple((row_ids[origin], row_ids[follow[origin]]) for origin in sorted(past)),
                              tuple(int(guess == roles[target]) for guess in choices))
    return valid, stopped


def tally(cases):
    score_array = [item[-1] for item in cases]
    return [len(score_array)] + [sum(row[i] for row in score_array) for i in range(5)]


def count_placebos(affected, fixed, threshold):
    generator = random.Random(278)
    margins = []
    saved = {}
    for rec, (group, scope) in affected.items():
        transitions = []
        prior = None
        for index, label in enumerate(scope):
            if label is not None:
                if prior is not None and prior != label:
                    transitions.append(index)
                prior = label
        saved[rec] = (group, scope, transitions, {})
    for _ in range(999):
        hits = fixed[3] - fixed[1]
        opportunities = fixed[0]
        for rec in sorted(saved):
            group, scope, transitions, cache = saved[rec]
            gap_count = len(scope) - 1
            offset = generator.randrange(1, gap_count) if transitions and gap_count > 1 else 0
            if offset not in cache:
                boundary = sorted((index + offset - 1) % gap_count + 1 for index in transitions)
                labels = [bisect_right(boundary, index) if value is not None else None
                          for index, value in enumerate(scope)]
                cases, _ = evaluate(group, labels)
                totals = tally(cases.values())
                cache[offset] = totals[3] - totals[1], totals[0]
            gained, count = cache[offset]
            hits += gained
            opportunities += count
        margins.append(Fraction(hits, opportunities))
    rank = sum(value <= threshold for value in margins)
    if rank != 12 or min(margins) != Fraction(16, 138) or max(margins) != Fraction(32, 117):
        raise ValueError(f"Unexpected placebo result: {rank}, {min(margins)}, {max(margins)}")
    print("Placebo rank, minimum and maximum", rank, len(margins), min(margins), max(margins))


def main():
    if len(sys.argv) not in (3, 4):
        raise SystemExit("Usage: check.py DIALOGUES.csv RETAG.csv [score.py case output]")
    initial = load(sys.argv[1], "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2")
    annotations = load(sys.argv[2], "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    retag = sorted(((clock(row["TsTo"]), int(Fraction(row["Bout"])), row)
                    for row in annotations if row["Tag"].lower() == "sw061b" and row["Bout"]),
                   key=lambda item: item[:2])
    original, revised, rejected = {}, {}, {}
    affected = {}
    fixed = {}
    for rec, group in groups(initial).items():
        before, _ = evaluate(group)
        original.update(before)
        if rec in {"sw061b002", "sw061b003", "sw061b004"}:
            labels, joins = link(group, retag)
            affected[rec] = group, labels
            after, reasons = evaluate(group, labels)
            revised.update(after)
            rejected.update(reasons)
            print(rec, "joins", joins, "before", tally(before.values()), "after", tally(after.values()))
        else:
            revised.update(before)
            fixed.update(before)
    common = original.keys() & revised.keys()
    lost = original.keys() - revised.keys()
    gained = revised.keys() - original.keys()
    checks = [
        ("published", tally(original.values()), [197, 115, 113, 143, 131, 82]),
        ("bout-local", tally(revised.values()), [148, 89, 95, 108, 95, 59]),
        ("common before", tally(original[row] for row in common), [148, 84, 95, 108, 95, 64]),
        ("common after", tally(revised[row] for row in common), [148, 89, 95, 108, 95, 59]),
        ("lost", tally(original[row] for row in lost), [49, 31, 18, 35, 36, 18]),
        ("gained", len(gained), 0),
        ("lost screens", dict(Counter(rejected[row] for row in lost)), {"no two-sided history": 48, "outsider": 1}),
    ]
    for label, actual, expected in checks:
        if actual != expected:
            raise ValueError(f"{label}: expected {expected}, found {actual}")
        print(label, actual)
    if any(original[row][:2] != revised[row][:2] for row in common):
        raise ValueError("Different target or candidate rows on shared cases")
    count_placebos(affected, tally(fixed.values()), Fraction(19, 148))
    if len(sys.argv) == 4:
        from ast import literal_eval

        seen = defaultdict(dict)
        with Path(sys.argv[3]).open(newline="", encoding="utf-8") as stream:
            for case in csv.DictReader(stream):
                if not case["candidates"]:
                    continue
                sequence = (int(case["outcome"]),
                            tuple(literal_eval(case["candidates"])),
                            tuple(literal_eval(case["nearest_pair"])),
                            tuple(literal_eval(case["latest_pair"])),
                            tuple(literal_eval(case["eligible_history"])),
                            tuple(int(case[label]) for label in ("similar", "recent", "latest", "frequent", "reverse")))
                row = int(case["cue"])
                version = case["version"]
                if row in seen[version]:
                    raise ValueError(f"Duplicate scored case: {version} row {row}")
                seen[version][row] = sequence
        if seen["reference"] != original or seen["scoped"] != revised:
            raise ValueError("A score.py case, history or decision disagrees with the recount")
        print("All 345 scored case records agree on target, candidates, memory and hits")


if __name__ == "__main__":
    main()
