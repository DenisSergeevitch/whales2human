"""Independent integer-clock and rational recount of T-3080."""
import csv
import gzip
import json
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha1, sha256
from itertools import combinations
from pathlib import Path


PINS = {
    "dates_meta.json": "4b63eac6c0ef8e5dacdb443b435ced156ec7844e",
    "sw_clicks_2023a.csv.gz": "5daf3aea1b29c58d1a9a2be7fc42d9b11c0ee2af",
    "sw_clicks_2023b.csv.gz": "28ed7cffefc801364c63d7935cfbbcb396b9c79d",
    "sw_clicks_2023c.csv.gz": "81beceeb8a9013c05ca609b2e8e1c667d93b1487",
    "sw_clicks_2024.csv.gz": "4fad47976dbb2e4c235abb85e3cd3e81e3e75d0e",
}
SECOND = 100_000
STEP = 20 * SECOND
EDGE = 240 * SECOND


def twice_median(values):
    ordered = sorted(values)
    center = len(ordered) // 2
    return ordered[(len(ordered) - 1) // 2] + ordered[center]


def separation(first, second):
    return sum((F(first[key]) - F(second[key])) ** 2 for key in ("tau_1", "tau_2", "tau_3"))


def selection(centers, measured, pair):
    delta = [abs(center - 2 * measured) for center in centers]
    if delta[0] == delta[1]:
        return -1
    return pair[delta.index(min(delta))]


def recount(directory):
    for name, expected in PINS.items():
        payload = (directory / name).read_bytes()
        header = b"blob %d\x00" % len(payload)
        if sha1(header + payload).hexdigest() != expected:
            raise ValueError(f"Bad pin: {name}")

    metadata = json.loads((directory / "dates_meta.json").read_bytes())
    dates = {date: {} for date in metadata}
    for filename in list(PINS)[1:]:
        with gzip.open(directory / filename, "rt", newline="") as handle:
            for row in csv.DictReader(handle):
                date, index, track = row["date"], int(row["c"]), int(row["whale"])
                if index in dates[date] or not 0 <= index < EDGE or F(row["t"]) * SECOND != index:
                    raise ValueError(f"Bad sample: {date} {index}")
                dates[date][index] = track, row

    signatures, daily_all, daily_disagreement = [], {}, {}
    totals = Counter()
    for date, rows in sorted(dates.items()):
        clicks = sorted(rows)
        tracks = sorted({track for track, _ in rows.values()})
        if len(rows) != metadata[date]["n_sw_clicks"] or len(tracks) != metadata[date]["n_sw_tracks"]:
            raise ValueError(f"Metadata disagrees: {date}")
        totals.update(rows=len(rows), tracks=len(tracks), pairs=len(tracks) * (len(tracks) - 1) // 2)
        if not clicks:
            continue

        enough, recent, assigned = set(), set(), set()
        for cut in range(clicks[0] + STEP, EDGE + 1, STEP):
            window = defaultdict(list)
            for index in clicks:
                if cut - STEP < index <= cut:
                    window[rows[index][0]].append(index)
            for pair in combinations(sorted(window), 2):
                left, right = (window[track][-10:] for track in pair)
                if len(left) < 10 or len(right) < 10:
                    continue
                enough.add(pair)
                if cut - min(left[-1], right[-1]) > 10 * SECOND:
                    continue
                recent.add(pair)
                if pair in assigned or separation(rows[left[-1]][1], rows[right[-1]][1]) < F("0.080") ** 2:
                    continue
                assigned.add(pair)

                horizon = min(cut + STEP, EDGE)
                query = next((index for index in clicks if cut < index <= horizon
                              and rows[index][0] in pair), None)
                if query is None:
                    totals["empty_truncated" if horizon < cut + STEP else "empty_complete"] += 1
                    continue
                target, observation = rows[query]
                histories = (left, right)
                pulse_centers = [twice_median(F(rows[i][1]["ipi_bull"]) for i in h) for h in histories]
                level_centers = [twice_median(F(rows[i][1]["pk16"]) for i in h) for h in histories]
                clock_centers = [2 * h[-1] + twice_median(b - a for a, b in zip(h, h[1:])) for h in histories]
                pulse = selection(pulse_centers, F(observation["ipi_bull"]), pair)
                clock = selection(clock_centers, query, pair)
                level = selection(level_centers, F(observation["pk16"]), pair)
                scores = tuple(1 if v == -1 else 2 * int(v == target) for v in (pulse, clock, level))
                daily_all.setdefault(date, []).append(scores)
                if pulse != -1 and clock != -1 and pulse != clock:
                    daily_disagreement.setdefault(date, []).append(scores)
                signatures.append(",".join(map(str, (date, cut, *pair, query, target, pulse, clock, level))))
        totals.update(gate1=len(enough), gate2=len(recent), gate3=len(assigned))

    print("coverage", dict(totals))
    for label, daily in (("all", daily_all), ("disagreement", daily_disagreement)):
        means = {}
        for date, outcomes in daily.items():
            points = [sum(column) for column in zip(*outcomes)]
            means[date] = tuple(F(point, 2 * len(outcomes)) for point in points)
            print(label, date, "rows", len(outcomes), "doubled credits", points)
        n_dates = len(means)
        print(label, sum(map(len, daily.values())), "queries", n_dates, "dates")
        print("date-weighted accuracy", [str(sum(column) / n_dates) for column in zip(*means.values())])
        gaps = [pulse - clock for pulse, clock, _ in means.values()]
        print("leave-one-date-out pulse-minus-clock",
              sorted(str((sum(gaps) - without) / (n_dates - 1)) for without in gaps))
    label_bytes = ("\n".join(sorted(signatures)) + "\n").encode("ascii")
    digest = sha256(label_bytes).hexdigest()
    print(f"query-outcome SHA256: {digest}")


if __name__ == "__main__":
    recount(Path(sys.argv[1]))
