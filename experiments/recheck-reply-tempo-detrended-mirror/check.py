"""Independently rebuild S01 windows and recompute the measured contrasts."""
import argparse
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from itertools import combinations, product
import json
from math import fsum, isclose, isfinite, log
from pathlib import Path


TAGS = {
    "sw106a": "2014-04-16", "sw114b": "2014-04-24", "sw119a": "2014-04-29",
    "sw061b": "2015-03-02", "sw078a": "2015-03-19", "sw085a": "2015-03-26",
    "sw090a": "2015-03-31", "sw091b": "2015-04-01", "sw097a": "2015-04-07",
    "sw100b": "2015-04-10", "sw115b": "2016-04-24", "sw133a": "2016-05-12",
    "sw134a": "2016-05-13",
}
SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"


def read(source):
    data = source.read_bytes()
    if sha256(data).hexdigest() != SHA:
        raise ValueError("Expected pinned S01 table")
    rows = {}
    for i, raw in enumerate(csv.DictReader(data.decode("utf-8-sig").splitlines()), 2):
        rec, role, onset = raw["REC"], raw["Whale"], float(raw["TsTo"])
        duration = float(raw["Duration"])
        gaps = tuple(float(raw[f"ICI{k}"]) for k in range(1, int(raw["nClicks"])))
        rows[i] = (rec, role, onset, duration, gaps)
    return rows


def remake(rows, broad):
    rec, role, start, duration, gaps = (dict(zip(rows, col)) for col in zip(*rows.values()))
    end = {i: start[i] + (sum(gaps[i]) if broad else duration[i]) for i in rows}
    tags = dict(TAGS)
    if broad:
        tags["sw133b"] = tags.pop("sw133a")
    prefix_date = {tag[:5]: day for tag, day in tags.items()}
    flagged = set()
    for first, second in combinations((i for i in rows if role[i] == "1" and gaps[i]
                                        and rec[i][:5] in prefix_date), 2):
        a, b = rec[first][:6], rec[second][:6]
        errors = [abs(x-y) for x, y in zip(gaps[first], gaps[second])]
        if a != b and prefix_date[a[:5]] == prefix_date[b[:5]] and len(errors) == len(gaps[first]) == len(gaps[second]) and max(errors) < 0.002:
            flagged |= {first, second}
    valid = {i for i in rows if len(gaps[i]) >= (2 if broad else 1)
             and all(min(gaps[i]) > 0 and max(gaps[i]) <= 1 and isfinite(gap) for gap in gaps[i])
             and (broad or (isfinite(duration[i]) and duration[i] > 0))}
    groups = defaultdict(list)
    for i in sorted(rows, key=lambda i: (start[i], i)):
        if rec[i][:6] in tags and (broad or gaps[i]):
            groups[rec[i] if broad else rec[i][:9]].append(i)
    selected, sensitivity, exclusions = {}, {}, {}
    parents = Counter()
    for name, items in sorted(groups.items()):
        day = tags[name[:6]]
        if broad:
            for a in items:
                if a not in valid:
                    exclusions[day, (a,)] = "invalid cue"
                    continue
                cross = [i for i in items if role[i] != role[a]]
                if any(end[i] > start[a] and start[i] <= end[a] for i in cross):
                    exclusions[day, (a,)] = "other role overlap"
                    continue
                follow = [i for i in cross if end[a] < start[i] <= end[a] + 10]
                if not follow:
                    exclusions[day, (a,)] = "no reply"
                    continue
                y = follow[0]
                history = [i for i in items if start[a] - 60 <= start[i] < start[a]]
                sy = [i for i in history if role[i] == role[y]]
                sa = [i for i in history if role[i] == role[a]]
                if y not in valid or not sy or sy[-1] not in valid:
                    exclusions[day, (a,)] = "invalid reply or nearest history"
                    continue
                parents[day] += 1
                if len(sy) < 2 or not sa:
                    exclusions[day, (a,)] = "missing second B history or stale A"
                    continue
                p, n, u = sy[-2], sy[-1], sa[-1]
                case = (y, p, n, a, u)
                if not {p, u} <= valid:
                    exclusions[day, case] = "invalid second history or stale cue"
                elif len({start[i] for i in case}) < 5:
                    exclusions[day, case] = "onset tie"
                elif max(end[p], end[n], end[u]) >= start[a]:
                    exclusions[day, case] = "history incomplete"
                elif flagged.intersection(case):
                    exclusions[day, case] = "disputed wearer"
                else:
                    selected[case] = day
            continue
        wears = [i for i in items if role[i] == "1"]
        others = [i for i in items if role[i] != "1"]
        non_echoes = [i for i in others if not any(
            start[j] < start[i] <= start[j] + 1 and len(gaps[i]) == len(gaps[j])
            and max(abs(a-b) for a, b in zip(gaps[i], gaps[j])) < 0.002 for j in wears)]
        for j, y in enumerate(wears):
            if j == 0 or start[y] - start[wears[j-1]] > 16:
                exclusions[day, (y,)] = "no previous wearer in window"
                continue
            if j+1 == len(wears) or end[wears[j+1]] - end[y] > 16:
                exclusions[day, (y,)] = "no next wearer in window"
                continue
            p, n = wears[j-1], wears[j+1]
            if {p, y, n} & flagged:
                exclusions[day, (y,)] = "disputed wearer"
                continue
            prior = sorted((i for i in non_echoes if start[p] < start[i] and end[i] < start[y]),
                           key=lambda i: (end[i], i))
            future = [i for i in non_echoes if end[y] < start[i] and end[i] < end[n]]
            if not prior or not future:
                exclusions[day, (y,)] = "no earlier cue" if not prior else "no future cue"
                continue
            a, u = prior[-1], future[0]
            if role[a] != role[u]:
                exclusions[day, (y,)] = "different A roles"
                continue
            case = (y, p, n, a, u)
            parents[day] += 1
            if len({start[i] for i in case}) != 5:
                exclusions[day, case] = "onset tie"
            elif not set(case) <= valid:
                exclusions[day, case] = "invalid gap or duration"
            elif max(start[y] - end[a], start[u] - end[y]) > 10:
                exclusions[day, case] = "ten-second gate"
            elif end[p] > start[a] or end[u] > start[n]:
                exclusions[day, case] = "neighbor overlap"
            else:
                if end[a] + 0.1 <= start[y] and start[y] + 0.1 <= start[u]:
                    sensitivity[case] = day
                if end[a] + 0.1 <= start[y] and end[y] + 0.1 <= start[u]:
                    selected[case] = day
                else:
                    exclusions[day, case] = "100 ms cushion"
    return selected, sensitivity, exclusions, dict(parents)


def measurements(rows, cases, broad):
    def tempo(i):
        ordered = sorted(rows[i][4])
        return log((ordered[(len(ordered)-1)//2] + ordered[len(ordered)//2])/2)

    def t(i):
        return rows[i][2]

    details = {}
    by_day = defaultdict(list)
    for (y, p, n, a, u), day in cases.items():
        dx, dt = tempo(n) - tempo(p), t(n) - t(p)
        if broad and abs(dx) > 0.02*dt:
            dx = 0.02*dt if dx > 0 else -0.02*dt

        def line(i):
            return tempo(n) + (t(i) - t(n))/dt * dx

        center = line(y)
        correction = ((tempo(a) - line(a)) - (tempo(u) - line(u)))/4
        y_value = tempo(y)
        errors = [abs(y_value-center), abs(y_value-center-correction), abs(y_value-center+correction)]
        diff = errors[2]-errors[1]
        win = 0.5 if abs(diff) <= 1e-12 else float(diff > 0)
        by_day[day].append([win, *errors])
        details[y, p, n, a, u] = (day, win, y_value, center, correction, *errors)
    daily = {day: (len(outcomes), *(fsum(column)/len(outcomes) for column in zip(*outcomes)))
             for day, outcomes in sorted(by_day.items())}
    return details, daily


def aggregate(daily):
    if not daily:
        return {"n": 0, "dates": 0}
    averages = [fsum(daily[day][i] for day in daily)/len(daily) for i in range(1, 5)]
    wins = [daily[day][1]-0.5 for day in daily]
    observed = fsum(wins)
    tail = sum(fsum(x for x, take in zip(wins, mask) if take)*2 - observed >= observed - 1e-12
               for mask in product((False, True), repeat=len(daily))) / 2**len(daily)
    return dict(zip(("wins", "baseline", "candidate", "control"), averages), tail=tail,
                n=sum(result[0] for result in daily.values()), dates=len(daily))


def compare(measured, supplied):
    if set(measured) != set(supplied):
        raise ValueError(f"Different keys: {set(measured) ^ set(supplied)}")
    for key, expected in measured.items():
        actual = supplied[key]
        expected = expected if isinstance(expected, (tuple, list)) else [expected]
        actual = actual if isinstance(actual, (tuple, list)) else [actual]
        if len(actual) != len(expected) or not all(
            a == b if isinstance(b, str) else isclose(a, b, abs_tol=1e-11, rel_tol=1e-11)
            for a, b in zip(actual, expected)
        ):
            raise ValueError(f"Recount mismatch at {key}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    rows = read(args.input)
    paired, sensitivity, p_exclusions, p_parent = remake(rows, False)
    broad, _, b_exclusions, b_parent = remake(rows, True)
    equal_counts = {case: day for case, day in paired.items()
                    if len({len(rows[i][4]) for i in case}) == 1}
    if sum(p_parent.values()) != 165 or sum(b_parent.values()) != 722:
        raise ValueError("Independent parent roster counts disagree")
    output = {"parent_counts": {"paired": p_parent, "broad": b_parent}}
    private = json.loads(args.cases.read_text(encoding="utf-8-sig")) if args.cases else None
    if private:
        for panel, exclusions in (("paired", p_exclusions), ("broad", b_exclusions)):
            actual = {(date, tuple(indices)): reason for date, indices, reason in private[panel + "_excluded"]}
            if actual != exclusions:
                raise ValueError(f"Exclusion mismatch in {panel}")
        if output["parent_counts"] != private["aggregate"]["parent_counts"]:
            raise ValueError("Parent date counts disagree")
    for label, cases in (("paired", paired), ("broad", broad), ("sensitivity", sensitivity),
                         ("same_count", equal_counts)):
        detail, daily = measurements(rows, cases, broad=label == "broad")
        output[label] = aggregate(daily)
        if private:
            compare(detail, {tuple(indices): row for indices, *row in private[label]})
            compare(daily, private["aggregate"][label]["daily"])
            compare(output[label], {key: private["aggregate"][label]["full"][key] for key in output[label]})
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
