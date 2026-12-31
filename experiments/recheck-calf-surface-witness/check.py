"""Independently rebuild and recount the matched documentation cells."""
import argparse
from collections import Counter
import csv
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
import hashlib
from itertools import groupby, product
from math import ceil, isclose
from pathlib import Path
from random import Random
import xml.etree.ElementTree as XML
from zipfile import ZipFile

EXPECTED = "10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f"
TAGS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
DIVE_CODES = frozenset("F NNF ESCF FF ESF SLOWF NN1F NN2F FFF".split())
CELLS = tuple(product(range(2), repeat=2))


def integer(value):
    left, dot, right = value.partition(".")
    if left.isascii() and left.isdecimal() and (not dot or (right and set(right) == {"0"})):
        return int(left)
    return None


def source(filename):
    if hashlib.sha256(Path(filename).read_bytes()).hexdigest() != EXPECTED:
        raise ValueError("Unexpected source version")
    with ZipFile(filename) as archive:
        workbook = XML.parse(archive.open("xl/workbook.xml")).getroot()
        info = workbook.find(TAGS + "workbookPr")
        if info is not None and info.get("date1904") in {"true", "1"}:
            raise ValueError("Unexpected date origin")
        words = ["".join(t.text or "" for t in element.iter(TAGS + "t"))
                 for element in XML.parse(archive.open("xl/sharedStrings.xml")).getroot()]
        for event, element in XML.iterparse(archive.open("xl/worksheets/sheet1.xml")):
            if element.tag != TAGS + "row":
                continue
            data = {}
            for cell in element:
                address = cell.attrib["r"].rstrip("0123456789")
                text = cell.findtext(TAGS + "v", "")
                data[address] = words[int(text)].strip() if cell.get("t") == "s" else text.strip()
            if element.get("r") == "1":
                positions = {text: address for address, text in data.items()}
            else:
                yield {name: data.get(address, "") for name, address in positions.items()}
            element.clear()


def eligible_events(raw):
    for row in raw:
        try:
            seconds = round(Decimal(row["DateTime"]) * 86400)
            days, t = divmod(seconds, 86400)
            day = date(1899, 12, 30) + timedelta(days=days)
        except (InvalidOperation, ValueError, OverflowError):
            continue
        org = row["Organization"].upper()
        enc = integer(row["Encounter"])
        if org not in ("DAL", "AU") or not enc or not 2005 <= day.year <= 2016:
            continue
        if (day.strftime("%Y-%m") in {"2015-02", "2015-03"}
                or day in (date(2009, 3, 18), date(2016, 4, 10))
                or date(2010, 2, 3) <= day <= date(2010, 2, 11)):
            continue
        cluster = row["Cluster"]
        number = integer(cluster)
        if day == date(2010, 3, 5) and number in range(201026028, 201026037):
            cluster = f"{number}/{int(t >= 37320)}"
        name = integer(row["IDN"])
        classname = row["Class"].upper()
        part = " ".join(row["Part"].upper().split())
        counts = tuple(integer(row[field]) for field in ("Adults", "Calves", "Males"))
        if not name or name == 9999:
            name = 0
        yield (day, org, enc), (t, cluster, name, classname, part, counts)


def action(event):
    _, _, name, classname, part, _ = event
    if name and classname in ("A", "AA"):
        if part in ("LD", "RD"):
            return 0
        if any(word in DIVE_CODES for word in part.split()):
            return 1
    return None


def photo(event):
    return event[4] not in ("", "NOPIC", "BLANK")


def episodes(events):
    start = 0
    for end in range(1, len(events)):
        if events[end][0] - events[end - 1][0] > 900:
            yield events[start:end]
            start = end
    yield events[start:]


def prefix_candidate(events, anchor, a, cues, strict):
    recent = [event for event in events if anchor - 360 <= event[0] < anchor]
    b_set = {event[2] for event in recent if action(event) == 0 and event[2] != a}
    censuses = {event[5] for event in recent if all(k is not None for k in event[5])}
    if len(b_set) != 1 or len(censuses) != 1:
        return None
    adults, calves, males = censuses.pop()
    b = b_set.pop()
    if adults != 2 or males or (calves == 0 and any(e[3].startswith("C") for e in recent)):
        return None
    recency = anchor - max(event[0] for event in recent if event[2] == b and action(event) == 0)
    if strict and recency <= 160:
        return None
    if any(0 < anchor - event[0] <= 480 and event[2] in {a, b} and action(event) == 1
           for event in events):
        return None
    if len(cues) != 1:
        return None
    return b, recency, int(calves > 0)


def extract(encounters, strict=False, shift=0):
    for key, events in encounters.items():
        day, org, enc = key
        times_with_pic = {event[0] for event in events if photo(event)}
        for cluster, event_iter in groupby(sorted(events, key=lambda event: (event[1], event[0])),
                                           key=lambda event: event[1]):
            if not cluster:
                continue
            for episode in episodes(list(event_iter)):
                issued_types = set()
                for t, anchors in groupby(episode, key=lambda event: event[0]):
                    options = {}
                    for event in anchors:
                        cue = action(event)
                        if cue is not None:
                            options.setdefault(event[2], set()).add(cue)
                    for a, cues in sorted(options.items()):
                        if len(cues) != 1:
                            continue
                        cue = next(iter(cues))
                        if cue in issued_types:
                            continue
                        candidate = prefix_candidate(episode, t, a, cues, strict)
                        if candidate is None:
                            continue
                        b, recency, calf = candidate
                        issued_types.add(cue)
                        activity = sum(t - 360 <= pt < t for pt in times_with_pic)
                        window = range(t + 180 + shift, t + 481 + shift)
                        early = range(t - 840 + shift, t - 539 + shift)
                        on_window = [e for e in events if e[0] in window]
                        b_dorsal_times = {e[0] for e in events if e[2] == b and action(e) == 0}
                        outcome = (int(any(bt in window for bt in b_dorsal_times)),
                                   int(any(bt in early for bt in b_dorsal_times)),
                                   int(any(photo(e) for e in on_window)),
                                   int(any(e[2] == b and action(e) == 1 for e in on_window)),
                                   int(any(e[2] == b and action(e) == 1 and t <= e[0] <= t + 480
                                           for e in events)),
                                   int(cue == 0 and any(e[2] == a and action(e) == 1
                                           and t < e[0] <= t + 480 for e in events)))
                        stratum = (org, (day.year - 2005) // 4, t >= 43200,
                                   recency > (240 if strict else 120), activity >= 5)
                        ident = (str(day), org, enc, cluster, episode[0][0], t, a, b, calf, cue)
                        yield stratum, (calf, cue), day, ident, outcome, recency, activity


def design(cases):
    by_stratum = {}
    for stratum, arm, day, *_ in cases:
        by_stratum.setdefault(stratum, set()).add(arm)
    selected = {s for s, arms in by_stratum.items() if len(arms) == 4}
    return [case for case in cases if case[0] in selected], selected


def rates_and_weights(scored, selected):
    cell_count = Counter((s, arm, day) for s, arm, day, *_ in scored)
    cell_days = Counter((s, arm) for s, arm, day in cell_count)
    weights = {token: 1 / (len(selected) * cell_days[s, arm] * cell_count[s, arm, day])
               for s, arm, day, token, *_ in scored}
    rates = {arm: tuple(sum(weights[token] * outcome[i]
                            for _, case_arm, _, token, outcome, *_ in scored if arm == case_arm)
                        for i in range(3)) for arm in CELLS}
    return rates, weights


def interaction(four_rates, column):
    (baseline, departure, calf_baseline, calf_departure) = (
        four_rates[arm][column] for arm in CELLS)
    return (calf_departure - calf_baseline) - (departure - baseline)


def intervals(scored, selected, consecutive):
    if not selected:
        return 0, ()
    daily = {}
    for s, arm, day, _, (post, pre, effort, *_), _, _ in scored:
        counts = daily.setdefault((s, arm), {}).setdefault(day, [0, 0, 0, 0])
        counts[0] += 1
        for i, bit in enumerate((post, pre, effort), 1):
            counts[i] += bit
    boundaries = []
    for day in sorted({case[2] for case in scored}):
        if not boundaries or not consecutive or day - boundaries[-1][-1] != timedelta(days=1):
            boundaries.append([])
        boundaries[-1].append(day)

    results = [[], [], [], []]
    randomizer = Random(2511)
    for _ in range(4000):
        counts = Counter()
        for block in range(len(boundaries)):
            counts.update(boundaries[randomizer.randrange(len(boundaries))])
        totals = [0.0, 0.0, 0.0]
        for (_, arm), days in daily.items():
            denominator = sum(counts[d] for d in days)
            if denominator == 0:
                break
            sign = 1 if arm[0] == arm[1] else -1
            for i in range(3):
                totals[i] += sign * sum(counts[d] * x[i + 1] / x[0] for d, x in days.items()
                                        ) / (denominator * len(selected))
        else:
            for values, value in zip(results, (*totals, totals[0] - totals[1])):
                values.append(value)
    n = len(results[0])
    if n < 3600:
        return n, ()
    return n, tuple((sorted(x)[ceil(n * .025) - 1], sorted(x)[ceil(n * .975) - 1]) for x in results)


def check_private(cases, weights, filename):
    names = ["day", "org", "encounter", "cluster", "episode", "t", "a", "b", "calf", "fluke"]
    marks = ["post", "pre", "effort", "dive", "dive_any", "control_uptake"]
    with open(filename, encoding="utf-8", newline="") as stream:
        actual = {}
        for row in csv.DictReader(stream):
            key = tuple(row[name] for name in names)
            assert key not in actual
            actual[key] = row
    assert len(actual) == len(cases)
    for _, _, _, token, outcome, recency, activity in cases:
        row = actual[tuple(map(str, token))]
        assert tuple(int(row[mark]) for mark in marks) == outcome
        assert int(row["b_recency"]) == recency and int(row["prior_activity"]) == activity
        assert isclose(float(row["cell_weight"]), weights.get(token, 0))


def synthetic():
    for post_values, expected in [((0, 0, 0, 1), 1), ((0, 0, 1, 1), 0)]:
        proxy = {arm: (outcome, 0, 1) for arm, outcome in zip(CELLS, post_values)}
        assert interaction(proxy, 0) == expected
    day = date(2006, 1, 5)
    key = day, "AU", 1
    records = [(50, "10", 1, "A", "LD", (2, 1, 0)), (75, "10", 2, "A", "RD", (2, 1, 0)),
               (100, "10", 1, "A", "NNF", (2, 1, 0))]
    extra = [(300, "10", 2, "A", "F", (2, 1, 0))]
    original = [case for case in extract({key: records}) if case[1][1]]
    changed = [case for case in extract({key: records + extra}) if case[1][1]]
    assert len(original) == len(changed) == 1
    assert original[0][:4] == changed[0][:4]
    assert changed[0][4][0] == 0 and changed[0][4][3] == 1


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("workbook")
    args.add_argument("--compare-cases")
    options = args.parse_args()
    synthetic()
    encounters = {}
    for key, event in eligible_events(source(options.workbook)):
        encounters.setdefault(key, set()).add(event)
    cases = list(extract(encounters))
    scored, strata = design(cases)
    rates, weights = rates_and_weights(scored, strata)
    dates = len({case[2] for case in scored})
    print(f"Independent recount: {len(cases)} issued, {len(scored)} supported on {dates} dates "
          f"in {len(strata)} strata")
    if scored:
        pos = interaction(rates, 0)
        pre = interaction(rates, 1)
        lower = rates[0, 0][0] + rates[1, 1][0] - 2
        upper = 2 - rates[0, 1][0] - rates[1, 0][0]
        print(f"Independent documentation {pos * 100:+.2f} pp, prior-adjusted {(pos - pre) * 100:+.2f} pp")
        print(f"Independent behavioral bounds [{lower * 100:+.2f}, {upper * 100:+.2f}] pp")
        for arm in CELLS:
            cases_in_arm = [case for case in scored if case[1] == arm]
            print(arm, len(cases_in_arm), sum(case[4][0] for case in cases_in_arm), rates[arm])
    for label, block in [("date", False), ("consecutive", True)]:
        defined, bounds = intervals(scored, strata, block)
        print(label, defined, bounds)
    if options.compare_cases:
        check_private(cases, weights, options.compare_cases)
        print("All issued case outcomes, prefix variables and weights match")


if __name__ == "__main__":
    main()
