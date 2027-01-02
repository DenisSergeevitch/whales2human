"""Independent relational recount and exact-fraction clock check."""
import argparse
import csv
import hashlib
import io
import json
import re
import subprocess
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from statistics import mean

BASE = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
PLAN = "256889215cc9a8a1a2900a06e427bf7eb7a016b7"
PAIR_PIN = "17a427defdd6b1d084c02b253203027dbef7eb91"
PANELS = (("dm119", "sw119a", "sw119b", 697, 33363, 0, 31572),
          ("dm090", "sw090a", "sw090b", 0, 36851, 0, 32423),
          ("dm091", "sw091a", "sw091b", 0, 31504, 5373, 29500))


def git_bytes(rev, name):
    return subprocess.run(("git", "show", rev + ":" + name), check=True,
                          stdout=subprocess.PIPE).stdout.replace(b"\r\n", b"\n")


def dictionaries(content, expected):
    if hashlib.sha256(content).hexdigest() != expected:
        raise ValueError("wrong source revision")
    return list(csv.DictReader(io.StringIO(content.decode("utf-8-sig"))))


def parse_float(value):
    try:
        return F(value)
    except (ValueError, ZeroDivisionError):
        return None


def inputs(path):
    retag = dictionaries(path.read_bytes(),
                          "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    matches = dictionaries(git_bytes(PAIR_PIN, "tools/coda-pairs.csv"),
                           "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b")
    marked = dictionaries(git_bytes(BASE, "tools/shared-clicks.csv"),
                          "6a8acf9fd0b114f3bc40c42ffb71ed519d95942727c7453dd05b74b033cffcc2")
    file_text = git_bytes(PLAN, "experiments/recheck-double-credit-next-start-clock/plan.md")
    repairs = set(map(int, re.findall(rb"\d+", file_text.split(b"Repair locators: ")[1].split(b".")[0])))
    shared = {(r["tag"], int(line)) for r in marked if r["table"] == "S19A"
              for line in [r["line"], r["other_line"]]}
    return retag, matches, shared, repairs


def crosses_gap(tag, a, b):
    return tag == "sw091a" and a <= 6450 and b >= 6420


def material(panel, data):
    retag, matches, shared, repairs = data
    group, a, b, low_a, high_a, low_b, high_b = panel
    raw = [{}, {}]
    for line, entry in enumerate(retag, 2):
        tag = entry["Tag"].strip()
        if tag in {a, b}:
            index = int(tag == b)
            start = F(entry["TsTo"])
            count = parse_float(entry["nClicks"])
            span = None
            if count is not None and count.denominator == 1 and 3 <= count <= 41:
                gaps = [parse_float(entry[f"ICI{i}"]) for i in range(1, int(count))]
                if all(g is not None and g >= F(3, 200) for g in gaps):
                    span = sum(gaps)
            raw[index][line] = (start, None if span is None else start + span,
                                entry["REC"].strip(), parse_float(entry["Focal"]))
    allowed = [set(), set()]
    for axis, (tag, low, high) in enumerate(((a, low_a, high_a), (b, low_b, high_b))):
        repeated = Counter(row[0] for row in raw[axis].values())
        for line, (start, end, section, _) in raw[axis].items():
            if (section and end is not None and low <= start <= end < high
                    and repeated[start] == 1 and line not in repairs
                    and (tag, line) not in shared and not crosses_gap(tag, start, end)):
                allowed[axis].add(line)
    edges = {}
    a_degree, b_degree = Counter(), Counter()
    for match in matches:
        if match["table"] != "S19A":
            continue
        numbers = {match["tag"]: int(match["line"]),
                   match["other_tag"]: int(match["other_line"])}
        if a not in numbers or b not in numbers:
            continue
        ax, bx = numbers[a], numbers[b]
        a_degree[ax] += 1
        b_degree[bx] += 1
        edges[ax, bx] = match["part"] == "0" and not match["click_twice"]
    good = {key: (raw[0][key[0]], raw[1][key[1]]) for key, unflagged in edges.items()
            if unflagged and key[0] in allowed[0] and key[1] in allowed[1]
            and a_degree[key[0]] == b_degree[key[1]] == 1}
    return group, (a, b), ((low_a, high_a), (low_b, high_b)), raw, good


def earlier(cue, pair, guard, limit=True):
    for (x_start, _, _, _), (s, e, _, _) in zip(cue, pair):
        if e + guard > x_start or (limit and s < x_start - 30):
            return False
    return True


def ordered_history(linked, candidates, axis):
    ranked = sorted(((linked[key][axis][0], key) for key in candidates), reverse=True)
    return [record[1] for record in ranked[:2]][::-1]


def next_tick(origin, issue, period):
    prediction = origin + period
    while prediction <= issue:
        prediction += period
    return prediction


def clock_worlds(cue, older, newer, receiver, issue):
    predictions = [[], []]
    for axis in (0, 1):
        period = newer[axis][0] - older[axis][0]
        anchored = next_tick(newer[axis][0], issue[axis], period)
        opening = next_tick(cue[axis][0], issue[axis], period)
        closing = next_tick(cue[axis][1], issue[axis], period)
        for source in (0, 1):
            if source == receiver:
                history, cue_reset = opening, opening
            else:
                history, cue_reset = anchored, closing
            predictions[source].append(
                {"H": history, "G": cue_reset, "R": opening, "U": anchored, "V": closing})
    return predictions


def describe(materialized, guard, diagnostic):
    group, tags, wear, raw, linked = materialized
    results = {}
    for key, cue in linked.items():
        if [row[3] for row in cue] != [1, 1]:
            continue
        same = {other: pair for other, pair in linked.items()
                if tuple(row[2] for row in pair) == tuple(row[2] for row in cue)}
        issue = tuple(row[1] + guard for row in cue)
        for receiver in (0, 1):
            name = group, key, receiver
            case = results[name] = {}
            complementary = {other: pair for other, pair in same.items()
                             if pair[receiver][3] == 1 and pair[1-receiver][3] == 0}
            available = [other for other, pair in complementary.items()
                         if earlier(cue, pair, guard)]
            if diagnostic is not None:
                diagnostic.append(dict(
                    group=group, key=key, receiver=tags[receiver], eligible_history=sorted(available),
                    earlier_same_section=sorted(other for other, pair in complementary.items()
                                                if earlier(cue, pair, guard, limit=False)),
                    any_same_section=sorted(complementary),
                ))
            if any(not low <= t < high or crosses_gap(tag, t, t)
                   for (low, high), tag, t in zip(wear, tags, issue)):
                case["state"] = "issue_outside_wear_or_gap"
                continue
            if len(available) < 2:
                case["state"] = "history_missing"
                continue
            on_a = ordered_history(linked, available, 0)
            on_b = ordered_history(linked, available, 1)
            if on_a != on_b:
                case["state"] = "history_order"
                continue
            older, newer = (linked[identifier] for identifier in on_a)
            if any(old[1] + guard > new[0] for old, new in zip(older, newer)):
                case["state"] = "history_overlap"
                continue
            if any(not F(1, 2) <= new[0] - old[0] <= 8 for old, new in zip(older, newer)):
                case["state"] = "history_period"
                continue
            predictions = clock_worlds(cue, older, newer, receiver, issue)
            case.update(issues=issue, history=on_a, forecasts=predictions)
            if any(any(row[0] == x[0] for row, x in zip(pair, cue))
                   for pair in complementary.values()):
                case["state"] = "target_simultaneous"
                continue
            first = []
            for axis in (0, 1):
                window = sorted((r[axis][0], loc) for loc, r in complementary.items()
                                if cue[axis][0] < r[axis][0] <= issue[axis] + 30)
                first.append(window[0] if window else None)
            if None in first:
                case["state"] = "target_missing"
            elif any(t <= decision for (t, _), decision in zip(first, issue)):
                case["state"] = "target_at_or_before_issue"
            elif first[0][1] != first[1][1]:
                case["state"] = "target_mismatch"
            elif any(crosses_gap(tag, old[0], y[1])
                     for tag, old, y in zip(tags, older, linked[first[0][1]])):
                case["state"] = "target_gap"
            else:
                target = first[0][1]
                actual = [row[0] for row in linked[target]]
                extras = []
                for axis in (0, 1):
                    nominals = {on_a[0][axis], on_a[1][axis], key[axis], target[axis]}
                    extras.append(sorted(
                        (line for line, row in raw[axis].items()
                         if line not in nominals and row[2] == cue[axis][2]
                         and older[axis][0] <= row[0] <= actual[axis]),
                        key=lambda line: (raw[axis][line][0], line)))
                case.update(state="scored", target=target, actual=actual, intervening=extras)
                for field, clock_axis, outcome_axis in (
                    ("local", receiver, receiver), ("companion", 1-receiver, 1-receiver),
                    ("substitute", 1-receiver, receiver)):
                    case[field] = [
                        {rule: 1000 * abs((actual[outcome_axis] - issue[outcome_axis])
                                         - (bet - issue[clock_axis]))
                         for rule, bet in world[clock_axis].items()} for world in predictions]
    return results


def normalized(value):
    if isinstance(value, F):
        return value
    if isinstance(value, str):
        parsed = parse_float(value)
        return value if parsed is None else parsed
    if isinstance(value, (list, tuple)):
        return [normalized(entry) for entry in value]
    if isinstance(value, dict):
        return {key: normalized(entry) for key, entry in value.items()}
    return value


def compare(recount, published):
    map_cases = {(c["group"], tuple(c["key"]), c["receiver"]): c for c in published}
    assert len(map_cases) == len(published) and recount.keys() == map_cases.keys()
    for identifier, fields in recount.items():
        for field, value in fields.items():
            assert normalized(value) == normalized(map_cases[identifier][field]), (identifier, field)


def bounds(rows, channel, low_rule, high_rule):
    events = defaultdict(list)
    for (date, key, _), case in rows.items():
        if case["state"] == "scored":
            events[date, key].append(case)
    dates = defaultdict(list)
    for (date, _), cases in events.items():
        alternatives = [mean(c[channel][i][low_rule] - c[channel][i][high_rule] for c in cases)
                        for i in (0, 1)]
        dates[date].append(sorted(alternatives))
    if not dates:
        return None
    return tuple(mean(mean(event[edge] for event in daily) for daily in dates.values())
                 for edge in (0, 1))


def verify_bounds():
    rows = {}
    for key in ((1, 2), (3, 4)):
        for receiver in (0, 1):
            worlds = [{"H": 20, "G": 10 + receiver * 4}, {"H": 20, "G": 18 - receiver * 6}]
            rows["dm119", key, receiver] = {"state": "scored", "local": worlds}
    exact = []
    for choices in product((0, 1), repeat=2):
        exact.append(mean(case["local"][choices[i // 2]]["H"] - case["local"][choices[i // 2]]["G"]
                          for i, case in enumerate(rows.values())))
    assert bounds(rows, "local", "H", "G") == (min(exact), max(exact))
    assert next_tick(F(1), F(2), F(1)) == 3


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--retag", type=Path, required=True)
    parser.add_argument("--cases", type=Path, required=True)
    options = parser.parse_args()
    data = inputs(options.retag)
    supplied = json.loads(options.cases.read_text(encoding="utf-8"))
    diagnostic = []
    independent = {}
    guard10 = {}
    for panel in PANELS:
        current = material(panel, data)
        group, _, _, _, linked = current
        tests = describe(current, F(1, 200), diagnostic)
        print(f"{group}: {len(linked)} clean links, {len(tests)} directions; "
              f"{dict(sorted(Counter(c['state'] for c in tests.values()).items()))}")
        if independent.keys() & tests.keys():
            raise AssertionError("encounters share a case key")
        independent.update(tests)
        guard10.update(describe(current, F(1, 100), None))
    compare(independent, supplied["primary"])
    compare(guard10, supplied["guard10"])
    verify_bounds()
    scored = sum(c["state"] == "scored" for c in independent.values())
    print(f"Independent recount PASS: {len(independent)} nominated directions, {scored} scored directions")
    for channel in ("local", "companion", "substitute"):
        print(f"{channel} H-G: {bounds(independent, channel, 'H', 'G')}")
    for name in ("eligible_history", "earlier_same_section", "any_same_section"):
        counts = sorted(Counter(len(row[name]) for row in diagnostic).items())
        print(f"{name} anchor counts: {counts}")
    options.cases.with_name("52-clock-recount.json").write_text(
        json.dumps(diagnostic, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
