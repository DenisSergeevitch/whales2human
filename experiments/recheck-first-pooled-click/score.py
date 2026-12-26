"""Replay the frozen first-pooled-click audit from the five pinned tables."""
import csv
import gzip
import json
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal, localcontext
from fractions import Fraction
from hashlib import sha1, sha256
from itertools import combinations
from pathlib import Path
from statistics import mean, median


D = Decimal
PINS = {
    "dates_meta.json": "4b63eac6c0ef8e5dacdb443b435ced156ec7844e",
    "sw_clicks_2023a.csv.gz": "5daf3aea1b29c58d1a9a2be7fc42d9b11c0ee2af",
    "sw_clicks_2023b.csv.gz": "28ed7cffefc801364c63d7935cfbbcb396b9c79d",
    "sw_clicks_2023c.csv.gz": "81beceeb8a9013c05ca609b2e8e1c667d93b1487",
    "sw_clicks_2024.csv.gz": "4fad47976dbb2e4c235abb85e3cd3e81e3e75d0e",
}
DATES = (
    "2023-11-30",
    *(f"2023-12-{day:02}" for day in (1, 3, 7, 11, 14, 18, 19, 22, 24, 28, 29)),
    *(f"2024-01-{day:02}" for day in (1, 2, 4, 5, 8, 11, 12)),
)
RULES = ("pulse", "clock", "level")


@dataclass(frozen=True)
class Click:
    index: int
    time: Decimal
    track: int
    delays: tuple
    pulse: Decimal
    level: Decimal


@dataclass(frozen=True)
class Case:
    date: str
    cut: Decimal
    tracks: tuple
    index: int
    wait: Decimal
    answer: int
    choices: tuple
    crowded: bool
    third_before: bool
    delay_choice: int | None
    pulse_separated: bool


def load_tables(folder):
    blobs = {}
    for name, pin in PINS.items():
        data = (folder / name).read_bytes()
        header = f"blob {len(data)}".encode("ascii") + bytes(1)
        if sha1(header + data).hexdigest() != pin:
            raise ValueError(f"Wrong Git blob for {name}")
        blobs[name] = data

    metadata = json.loads(blobs.pop("dates_meta.json"))
    if set(metadata) != set(DATES):
        raise ValueError("Unexpected metadata date coverage")
    clicks = {day: {} for day in DATES}
    for data in blobs.values():
        for row in csv.DictReader(gzip.decompress(data).decode("utf-8").splitlines()):
            fields = ("t", "tau_1", "tau_2", "tau_3", "ipi_bull", "pk16")
            time, *delays, pulse, level = map(D, (row[key] for key in fields))
            if not all(value.is_finite() for value in (time, *delays, pulse, level)):
                raise ValueError("Nonfinite input")
            date, index, track = row["date"], int(row["c"]), int(row["whale"])
            if time != D(index) / 100_000 or not 0 <= time < 240:
                raise ValueError(f"Invalid sample time: {date} {index}")
            if index in clicks[date]:
                raise ValueError(f"Duplicate click: {date} {index}")
            clicks[date][index] = Click(index, time, track, tuple(delays), pulse, level)

    for date, rows in clicks.items():
        counts = (len(rows), len({row.track for row in rows.values()}))
        expected = (metadata[date]["n_sw_clicks"], metadata[date]["n_sw_tracks"])
        if counts != expected:
            raise ValueError(f"Metadata counts disagree: {date}")
    return {date: sorted(rows.values(), key=lambda row: row.index) for date, rows in clicks.items()}


def delay_distance(left, right):
    return sum((a - b) ** 2 for a, b in zip(left, right))


def enroll(histories, first_time):
    stage = 0
    cut = first_time + 20
    while cut <= 240:
        references = tuple(
            [row for row in history if cut - 20 < row.time <= cut][-10:]
            for history in histories
        )
        last = tuple(reference[-1] for reference in references if reference)
        if all(len(reference) == 10 for reference in references):
            stage = max(stage, 1)
            if all(cut - row.time <= 10 for row in last):
                stage = max(stage, 2)
                if delay_distance(last[0].delays, last[1].delays) >= D("0.080") ** 2:
                    return 3, cut, references
        cut += 20
    return stage, None, None


def closest(distances, tracks):
    left, right = distances
    if left == right:
        return None
    return tracks[0] if left < right else tracks[1]


def predict(references, time, pulse, level):
    tracks = tuple(reference[-1].track for reference in references)
    pulse_refs = [median(row.pulse for row in ref) for ref in references]
    clock_refs = [
        ref[-1].time + median(b.time - a.time for a, b in zip(ref, ref[1:]))
        for ref in references
    ]
    level_refs = [median(row.level for row in ref) for ref in references]
    choices = tuple(
        closest([abs(value - ref) for ref in values], tracks)
        for value, values in zip((pulse, time, level), (pulse_refs, clock_refs, level_refs))
    )
    return choices, abs(pulse_refs[0] - pulse_refs[1]) >= D("0.10")


def prepare(clicks):
    cases, coverage = [], {}
    for date, rows in clicks.items():
        tracks = defaultdict(list)
        for row in rows:
            tracks[row.track].append(row)
        counter = coverage[date] = Counter(rows=len(rows), tracks=len(tracks))
        for pair in combinations(sorted(tracks), 2):
            histories = tuple(tracks[track] for track in pair)
            stage, cut, references = enroll(histories, rows[0].time)
            counter["pairs"] += 1
            for gate in range(1, stage + 1):
                counter[f"gate{gate}"] += 1
            if cut is None:
                continue

            query_end = min(cut + 20, D(240))
            first = []
            for history in histories:
                after_cut = bisect_right(history, cut, key=lambda row: row.time)
                if after_cut < len(history) and history[after_cut].time <= query_end:
                    first.append(history[after_cut])
            if not first:
                counter["empty_truncated" if query_end < cut + 20 else "empty_complete"] += 1
                continue

            query = min(first, key=lambda row: row.index)
            choices, separated = predict(references, query.time, query.pulse, query.level)
            crowded = any(
                row.index != query.index
                and query.time - D("0.002") <= row.time < query.time + D("0.018")
                for row in rows
            )
            third_before = any(row.track not in pair and cut < row.time < query.time for row in rows)
            delay_choice = closest(
                [delay_distance(query.delays, ref[-1].delays) for ref in references], pair
            )
            cases.append(Case(date, cut, pair, query.index, query.time - cut, query.track,
                              choices, crowded, third_before, delay_choice, separated))
            counter["queries"] += 1
    return cases, coverage


def disagreement(case):
    pulse, clock, _ = case.choices
    return pulse is not None and clock is not None and pulse != clock


def distinct_queries(cases):
    first = {}
    for case in sorted(cases, key=lambda row: (row.cut, row.tracks)):
        first.setdefault((case.date, case.index), case)
    return list(first.values())


def counts(cases):
    return tuple(
        (sum(row.choices[i] == row.answer for row in cases),
         sum(row.choices[i] is None for row in cases))
        for i in range(len(RULES))
    )


def fraction_credits(totals, size):
    return tuple(Fraction(2 * wins + ties, 2 * size) for wins, ties in totals)


def pct(value):
    return f"{float(value):.4%}"


def details(cases, label):
    grouped = defaultdict(list)
    for row in cases:
        grouped[row.date].append(row)
    print(f"panel {label}: queries={len(cases)} dates={len(grouped)}")
    if not cases:
        return None, ()
    daily = []
    for date, rows in sorted(grouped.items()):
        totals = counts(rows)
        daily.append(fraction_credits(totals, len(rows)))
        print(f"  {date} n={len(rows)} correct/tied={totals} "
              f"pulse-minus-clock={pct(daily[-1][0] - daily[-1][1])} "
              f"pulse-minus-level={pct(daily[-1][0] - daily[-1][2])}")
    averages = tuple(mean(column) for column in zip(*daily))
    pooled = fraction_credits(counts(cases), len(cases))
    print(f"  date means: {', '.join(map(pct, averages))}")
    print(f"  pooled: {counts(cases)} = {', '.join(map(pct, pooled))}")
    differences = tuple(tuple(day[0] - day[i] for day in daily) for i in (1, 2))
    ranges = tuple(
        [mean(column[:i] + column[i+1:]) for i in range(len(column))]
        if len(column) > 1 else []
        for column in differences
    )
    print(f"  pulse-minus-clock={pct(mean(differences[0]))} "
          f"pulse-minus-level={pct(mean(differences[1]))}")
    if ranges[0]:
        for rule, values in zip(RULES[1:], ranges):
            print(f"  leave-one-date-out pulse-minus-{rule}: {pct(min(values))} to {pct(max(values))}")
    return averages, ranges[0]


def run(folder):
    with localcontext() as context:
        context.prec = 80
        cases, coverage = prepare(load_tables(folder))
        print("rule order: pulse, clock, level")
        total = Counter()
        for date, counter in coverage.items():
            print(f"coverage {date}: {dict(counter)}")
            total.update(counter)
        print(f"total coverage: {dict(total)}")
        primary = list(filter(disagreement, cases))
        details(cases, "all")
        primary_means, omissions = details(primary, "disagreement")
        guard_panels = {
            "one per click": distinct_queries(cases),
            "no other local row": [row for row in cases if not row.crowded],
            "original pulse separation": [row for row in cases if row.pulse_separated],
            "adjacent dates omitted": [
                row for row in cases if row.date not in ("2023-12-19", "2024-01-05")
            ],
        }
        for label, panel in guard_panels.items():
            details(panel, label)
            details(list(filter(disagreement, panel)), f"{label}, disagreement")

        date_count = len({row.date for row in primary})
        if date_count < 5:
            verdict = "INADEQUATE_DISAGREEMENT_COVERAGE"
        elif min(omissions) > 0 and primary_means[0] > primary_means[2]:
            verdict = "STABLE_EDGE_SUPPORTED_ON_THIS_PANEL"
        else:
            verdict = "STABLE_EDGE_UNSUPPORTED"
        print(f"verdict: {verdict}")

        unique_tracks = {(row.date, track) for row in cases for track in row.tracks}
        waits = [row.wait for row in cases]
        print(f"unique queried tracks={len(unique_tracks)} unique pooled clicks={len(distinct_queries(cases))}")
        if waits:
            print(f"wait seconds min/median/max={min(waits)}/{median(waits)}/{max(waits)}")
        for label, panel in (("all", cases), ("disagreement", primary)):
            balance = tuple(
                (
                    sum(row.choices[i] == row.tracks[0] for row in panel),
                    sum(row.choices[i] == row.tracks[1] for row in panel),
                    sum(row.choices[i] is None for row in panel),
                )
                for i in range(len(RULES))
            )
            low_id_answers = sum(row.answer == row.tracks[0] for row in panel)
            print(f"{label} low-ID answer={low_id_answers} choices low/high/tie={balance}")
            print(f"{label} overlap={sum(row.crowded for row in panel)} "
                  f"third-before={sum(row.third_before for row in panel)} "
                  f"nearer-delay correct/tied={sum(row.delay_choice == row.answer for row in panel)}/"
                  f"{sum(row.delay_choice is None for row in panel)}")
        signatures = []
        for row in cases:
            choices = tuple(-1 if choice is None else choice for choice in row.choices)
            fields = (row.date, int(row.cut * 100_000), *row.tracks, row.index, row.answer, *choices)
            signatures.append(",".join(map(str, fields)))
            if any(choice != row.answer for choice in row.choices):
                print(f"error or tie date={row.date} cut={row.cut} tracks={row.tracks} "
                      f"c={row.index} answer={row.answer} choices={row.choices}")
        signature = sha256(("\n".join(sorted(signatures)) + "\n").encode("ascii")).hexdigest()
        print(f"query-outcome SHA256: {signature}")


if __name__ == "__main__":
    run(Path(sys.argv[1]))
