"""Replay the frozen double-credit clock comparison."""
import argparse
import csv
import hashlib
import io
import json
import re
import subprocess
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from pathlib import Path
from statistics import mean

D = Decimal
ZERO = D(0)
PAIR_PIN = "17a427defdd6b1d084c02b253203027dbef7eb91"
BASE = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
PLAN = "256889215cc9a8a1a2900a06e427bf7eb7a016b7"
RET = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
PAIRED = "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"
SHARED = "6a8acf9fd0b114f3bc40c42ffb71ed519d95942727c7453dd05b74b033cffcc2"
GROUPS = {
    "dm119": ("sw119a", "sw119b"),
    "dm090": ("sw090a", "sw090b"),
    "dm091": ("sw091a", "sw091b"),
}
WEAR = {
    "sw119a": (697, 33363), "sw119b": (0, 31572),
    "sw090a": (0, 36851), "sw090b": (0, 32423),
    "sw091a": (0, 31504), "sw091b": (5373, 29500),
}
RULES = ("H", "G", "R", "U", "V")
CONTRASTS = {"H-G": ("H", "G"), "R-G": ("R", "G"), "H-V": ("H", "V")}


@dataclass(frozen=True)
class Row:
    tag: str
    line: int
    start: Decimal
    end: Decimal | None
    section: str
    credit: int | None


def verified(data, digest):
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"input SHA-256 does not match {digest}")
    return data


def pinned(ref, path):
    return subprocess.check_output(["git", "show", f"{ref}:{path}"]).replace(b"\r\n", b"\n")


def csv_rows(data):
    return csv.DictReader(io.StringIO(data.decode("utf-8-sig"), newline=""))


def number(raw):
    try:
        value = D(raw)
        return value if value.is_finite() else None
    except InvalidOperation:
        return None


def clock_gap(tag, start, end):
    return tag == "sw091a" and start <= 6450 and end >= 6420


def read_inputs(path):
    raw = defaultdict(list)
    for line, record in enumerate(csv_rows(verified(path.read_bytes(), RET)), 2):
        tag = record["Tag"].strip()
        if tag not in WEAR:
            continue
        start = number(record["TsTo"])
        if start is None:
            raise ValueError(f"unplaceable line {line}")
        count = number(record["nClicks"])
        end = None
        if count is not None and 3 <= count <= 41 and count == int(count):
            gaps = [number(record[f"ICI{i}"]) for i in range(1, int(count))]
            if all(gap is not None and gap >= D(".015") for gap in gaps):
                end = start + sum(gaps)
        flag = number(record["Focal"])
        raw[tag].append(Row(tag, line, start, end, record["REC"].strip(),
                            int(flag) if flag in (0, 1) else None))
    for stream in raw.values():
        stream.sort(key=lambda row: (row.start, row.line))
    pairs = list(csv_rows(verified(pinned(PAIR_PIN, "tools/coda-pairs.csv"), PAIRED)))
    shared = {
        (r["tag"], int(r[field]))
        for r in csv_rows(verified(pinned(BASE, "tools/shared-clicks.csv"), SHARED))
        if r["table"] == "S19A" for field in ("line", "other_line")
    }
    plan = pinned(PLAN, "experiments/recheck-double-credit-next-start-clock/plan.md").decode("utf-8")
    repairs = set(map(int, re.search(r"^Repair locators: ([\d, ]+)\.", plan, re.M)[1].split(", ")))
    if len(repairs) != 76:
        raise ValueError("expected 76 repair locators")
    return raw, pairs, shared, repairs


def index(raw, pair_table, shared, repairs, tags):
    candidates = []
    for r in pair_table:
        left, right = r["tag"], r["other_tag"]
        if r["table"] != "S19A" or {left, right} != set(tags):
            continue
        endpoints = {left: int(r["line"]), right: int(r["other_line"])}
        ids = tuple(endpoints[tag] for tag in tags)
        candidates.append((ids, r["part"] == "0" and not r["click_twice"]))
    degree = Counter((tag, line) for ids, _ in candidates for tag, line in zip(tags, ids))
    usable = {}
    for tag in tags:
        coincident = Counter(row.start for row in raw[tag])
        low, high = WEAR[tag]
        for row in raw[tag]:
            if (row.end is not None and low <= row.start <= row.end < high
                    and row.section and coincident[row.start] == 1
                    and row.line not in repairs and (tag, row.line) not in shared
                    and not clock_gap(tag, row.start, row.end)):
                usable[tag, row.line] = row
    linked = {}
    for ids, valid in candidates:
        keys = tuple(zip(tags, ids))
        if valid and all(degree[key] == 1 and key in usable for key in keys):
            linked[ids] = tuple(usable[key] for key in keys)
    return linked


def same_sections(rows, cue):
    return all(row.section == x.section for row, x in zip(rows, cue))


def credit(rows, receiver):
    return rows[receiver].credit == 1 and rows[1 - receiver].credit == 0


def earliest(keys, linked, axis):
    return min(keys, key=lambda key: linked[key][axis].start, default=None)


def next_tick(origin, t, period):
    count = max(1, (t - origin) // period + 1)
    return origin + count * period


def clocks(last, cue, issue, period, cue_is_own):
    own = next_tick(last.start, issue, period)
    onset = next_tick(cue.start, issue, period)
    end = next_tick(cue.end, issue, period)
    return dict(zip(RULES, (onset if cue_is_own else own,
                            onset if cue_is_own else end, onset, own, end)))


def prefix(linked, cue, receiver, guard):
    issues = tuple(x.end + guard for x in cue)
    if any(not WEAR[x.tag][0] <= t < WEAR[x.tag][1] or clock_gap(x.tag, t, t)
           for x, t in zip(cue, issues)):
        return "issue_outside_wear_or_gap", None
    candidates = [key for key, rows in linked.items()
                  if same_sections(rows, cue) and credit(rows, receiver)
                  and all(x.start - 30 <= row.start < x.start
                          and row.end + guard <= x.start for row, x in zip(rows, cue))]
    histories = [sorted(candidates, key=lambda key: linked[key][i].start)[-2:]
                 for i in (0, 1)]
    if len(candidates) < 2:
        return "history_missing", None
    if histories[0] != histories[1]:
        return "history_order", None
    older, newer = histories[0]
    periods = tuple(b.start - a.start for a, b in zip(linked[older], linked[newer]))
    if any(a.end + guard > b.start for a, b in zip(linked[older], linked[newer])):
        return "history_overlap", None
    if any(not D(".5") <= period <= 8 for period in periods):
        return "history_period", None
    forecasts = [
        [clocks(b, x, t, p, world == receiver) for b, x, t, p
         in zip(linked[newer], cue, issues, periods)]
        for world in (0, 1)
    ]
    return "issued", dict(issues=issues, history=[older, newer],
                          periods=periods, forecasts=forecasts)


def select_target(linked, cue, receiver, case):
    marked = {key: rows for key, rows in linked.items()
              if same_sections(rows, cue) and credit(rows, receiver)}
    if any(any(row.start == x.start for row, x in zip(rows, cue)) for rows in marked.values()):
        return "target_simultaneous", None
    chosen = [earliest((key for key, pair in marked.items()
                        if cue[i].start < pair[i].start <= case["issues"][i] + 30), linked, i)
              for i in (0, 1)]
    if None in chosen:
        return "target_missing", None
    if any(linked[key][i].start <= case["issues"][i] for i, key in enumerate(chosen)):
        return "target_at_or_before_issue", None
    if chosen[0] != chosen[1]:
        return "target_mismatch", None
    target = chosen[0]
    if any(clock_gap(row.tag, start.start, row.end)
           for start, row in zip(linked[case["history"][0]], linked[target])):
        return "target_gap", None
    return "scored", target


def unknown_between(raw, linked, case, cue, target):
    four = (linked[case["history"][0]], linked[case["history"][1]], cue, linked[target])
    extras = []
    for rows in zip(*four):
        own = {row.line for row in rows}
        extras.append([row.line for row in raw[rows[0].tag]
                       if row.section == rows[0].section and row.line not in own
                       and rows[0].start <= row.start <= rows[-1].start])
    return extras


def loss(case, clock_channel, outcome_channel, transfer=False):
    worlds = []
    for values in case["forecasts"]:
        delta = (case["issues"][outcome_channel] - case["issues"][clock_channel]
                 if transfer else ZERO)
        worlds.append({
            rule: abs(case["actual"][outcome_channel] - (prediction + delta)) * 1000
            for rule, prediction in values[clock_channel].items()
        })
    return worlds


def run(raw, catalogs, guard, verify_mask=False):
    ledger = []
    for group, linked in catalogs.items():
        for key, cue in sorted(linked.items()):
            if any(row.credit != 1 for row in cue):
                continue
            for receiver in (0, 1):
                step, inputs = prefix(linked, cue, receiver, guard)
                case = dict(group=group, key=key, receiver=receiver, state=step,
                            receiver_tag=cue[receiver].tag,
                            cue_times=[(row.start, row.end) for row in cue])
                ledger.append(case)
                if inputs is None:
                    continue
                case.update(inputs)
                if verify_mask:
                    masked = {other: rows for other, rows in linked.items()
                              if all(row.start < t and row.end < t
                                     for row, t in zip(rows, case["issues"]))}
                    if prefix(masked, cue, receiver, guard) != ("issued", inputs):
                        raise AssertionError("prefix changed after masking follow-up rows")
                step, target = select_target(linked, cue, receiver, case)
                case["state"] = step
                if target is None:
                    continue
                case.update(target=target, actual=[row.start for row in linked[target]],
                            intervening=unknown_between(raw, linked, case, cue, target))
                case["local"] = loss(case, receiver, receiver)
                case["companion"] = loss(case, 1 - receiver, 1 - receiver)
                case["substitute"] = loss(case, 1 - receiver, receiver, transfer=True)
    return ledger


def metrics(world):
    return {**world, **{name: world[left] - world[right]
                         for name, (left, right) in CONTRASTS.items()}}


def aggregate(cases, channel, block_weight=False):
    events = defaultdict(list)
    for case in cases:
        events[case["group"], case["key"]].append(case)
    dates = defaultdict(lambda: defaultdict(list))
    witnesses = {}
    for (group, key), directions in events.items():
        worlds = [list(map(metrics, case[channel])) for case in directions]
        for rule in worlds[0][0]:
            contributions = tuple(mean(Fraction(pair[i][rule]) for pair in worlds) for i in (0, 1))
            dates[group][rule].append(contributions)
            witnesses.setdefault((group, key), {})[rule] = (
                int(contributions[1] < contributions[0]), int(contributions[1] > contributions[0]))
    date_bounds = {
        group: {rule: tuple(mean(bounds) for bounds in zip(*[sorted(pair) for pair in values]))
                for rule, values in rules.items()} for group, rules in dates.items()
    }
    if not dates:
        return {}, {}, witnesses
    blocks = [[group for group in date_bounds if group == "dm119"],
              [group for group in date_bounds if group != "dm119"]]
    pools = [pool for pool in blocks if pool] if block_weight else [list(date_bounds)]
    bounds = {}
    for rule in next(iter(date_bounds.values())):
        bounds[rule] = tuple(mean(mean(date_bounds[group][rule][edge] for group in pool)
                                 for pool in pools) for edge in (0, 1))
    return bounds, date_bounds, witnesses


def sign(value):
    return (value > 0) - (value < 0)


def signs(cases, channel):
    return {name: Counter(tuple(sign(metrics(world)[name]) for world in case[channel])
                          for case in cases) for name in CONTRASTS}


def coverage(cases):
    keys = {(case["group"], case["key"]) for case in cases}
    blocks = Counter(key[0] != "dm119" for key in keys)
    return len(keys), len(cases), blocks[False], blocks[True]


def verdict(cases, channel):
    count, _, block_a, block_b = coverage(cases)
    if count == 0:
        return "no estimate"
    if count < 10 or min(block_a, block_b) < 2:
        return "insufficient coverage"
    bounds, dates, _ = aggregate(cases, channel)
    block, _, _ = aggregate(cases, channel, True)
    omissions = [aggregate([c for c in cases if c["group"] != date], channel)[0]
                 for date in dates]
    contrasts = [bounds[name] for name in ("H-G", "R-G")]
    if (all(low >= 50 for low, _ in contrasts)
            and all(panel[name][0] > 0 for panel in [block, *omissions] if panel
                    for name in ("H-G", "R-G"))):
        return "stable gain"
    if any(low < 0 < high for low, high in contrasts):
        return "allocation-sensitive direction"
    if all(high <= 0 for _, high in contrasts):
        return "neither comparator can be beaten"
    if any(high < 50 for _, high in contrasts):
        return "practical gain ruled out for at least one comparator"
    return "inconclusive"


def one_target(cases):
    seen = set()
    selected = []
    for case in sorted(cases, key=lambda c: (c["issues"][c["receiver"]], c["key"][0])):
        label = case["group"], case["receiver"], case["target"]
        if label not in seen:
            seen.add(label)
            selected.append(case)
    return selected


def fmt(bounds):
    return " ".join(f"{rule}=[{float(lo):.3f},{float(hi):.3f}]"
                    for rule, (lo, hi) in bounds.items()) or "unavailable"


def report(name, cases, channel="local", verbose=False):
    bounds, dates, witnesses = aggregate(cases, channel)
    print(f"{name} coverage X/directions/119/090+091={coverage(cases)}; {verdict(cases, channel)}")
    print(f"{name} {fmt(bounds)}")
    if verbose:
        for date, group_bounds in dates.items():
            print(f"{date} {fmt(group_bounds)}")
            remaining = [case for case in cases if case["group"] != date]
            print(f"omit {date} {fmt(aggregate(remaining, channel)[0])}")
        print(f"two blocks {fmt(aggregate(cases, channel, True)[0])}")
        for rule, counts in signs(cases, channel).items():
            print(f"{rule} sign pairs (first and second source): {sorted(counts.items())}")
    return witnesses


def synthetic():
    from itertools import product
    end = D("1.5")
    issue = D("1.505")
    cue = Row("a", 1, D(1), end, "s", 1)
    old = Row("a", 2, D(".8"), D(".9"), "s", 1)
    assert next_tick(D(1), D(2), D(1)) == D(3)
    assert clocks(old, cue, issue, D(1), False)["G"] != clocks(old, cue, issue, D(1), False)["H"]
    aligned = Row("a", 2, D(".5"), D(".6"), "s", 1)
    assert clocks(aligned, cue, issue, D(1), False)["G"] == clocks(aligned, cue, issue, D(1), False)["H"]
    panel = []
    for key in ((1, 2), (3, 4)):
        for receiver in (0, 1):
            values = [dict(H=10, G=10, R=10, U=10, V=10) for _ in (0, 1)]
            values[1 - receiver]["G"] = 0
            panel.append(dict(group="dm119", key=key, receiver=receiver, local=values))
    joint = [mean([metrics(c["local"][assignment[i // 2]])["H-G"]
                   for i, c in enumerate(panel)]) for assignment in product((0, 1), repeat=2)]
    assert min(joint) == max(joint) == 5
    assert aggregate(panel, "local")[0]["H-G"] == (5, 5)
    assert sum(max(metrics(world)["H-G"] for world in case["local"]) for case in panel) / 4 == 10
    print("synthetic coupled assignments, timing agreement/disagreement and exact tick: PASS")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--retag", type=Path, required=True)
    parser.add_argument("--cases", type=Path, required=True)
    args = parser.parse_args()
    synthetic()
    raw, pairs, shared, repairs = read_inputs(args.retag)
    catalogs = {group: index(raw, pairs, shared, repairs, tags) for group, tags in GROUPS.items()}
    ledger = run(raw, catalogs, D(".005"), verify_mask=True)
    cases = [case for case in ledger if case["state"] == "scored"]
    for group, linked in catalogs.items():
        direction = [case for case in ledger if case["group"] == group]
        print(f"{group} clean={len(linked)} double={len(direction)//2} states={dict(sorted(Counter(c['state'] for c in direction).items()))}")
    print("prefix-masking invariant: PASS")
    witnesses = report("primary", cases, verbose=True)
    report("companion", cases, "companion")
    report("transferred forecast", cases, "substitute")
    report("strict intervening", [case for case in cases if not any(case["intervening"])])
    report("one target", one_target(cases))
    wide = run(raw, catalogs, D(".010"))
    report("10 ms", [case for case in wide if case["state"] == "scored"])
    unique = {(c["group"], c["receiver"], c["target"]) for c in cases}
    print(f"unique directional targets={len(unique)}")
    date_count = Counter(c["group"] for c in cases)
    key_count = Counter((c["group"], c["key"]) for c in cases)
    for case in ledger:
        if case["state"] != "scored":
            continue
        if date_count[case["group"]] == 0:
            raise AssertionError("scored case lacks weighted date")
        event_count = sum(date == case["group"] for date, _ in key_count)
        case["primary_weight"] = str(Fraction(1, len(date_count) * event_count
                                                * key_count[case["group"], case["key"]]))
        case["source_witnesses"] = witnesses[case["group"], case["key"]]
    args.cases.write_text(json.dumps(dict(primary=ledger, guard10=wide), default=str,
                                     ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
