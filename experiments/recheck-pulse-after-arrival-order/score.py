"""Replay the frozen pulse-spacing comparison from immutable Git inputs."""
import csv
import gzip
import hashlib
import json
import subprocess
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timezone
from decimal import Decimal
from fractions import Fraction
from itertools import combinations, product

BASE = "8f90e2d502a94403471a2b97830e937c86f29dc1"
DIGESTS = {
    "who-clicks/voices.csv.gz": "eee7e74a960096c22a32f81af5fb56680d6ae0109124bdc7fffd4a87972603e1",
    "who-clicks/decisive-A.csv.gz": "bae3150aa0610845a11e47b47eec9b35405cebe00572d64d1bd545fce74c8ba1",
    "who-clicks/decisive-B.csv.gz": "821f690716f911d8c36df524bdbd42b320a1e7e07fb32fc963d79050dac63b33",
    "who-clicks/delays.csv.gz": "c2cb408aabd400d45a7f40fc2efa1b7e4077dbd31c380b0313b0c78a3f4eddf5",
    "who-clicks/development.csv.gz": "18661e7bd12f0519d07f74715268b7555aefb6eaf0a57e9053c1c54e29e211f5",
    "pace-on-new-nights/arrivals.csv": "5ff4206579f8bde4adb4eb195dbb2568e3b798afc8fd77939c8eb3a8d3de7f57",
}
BOUND = 30000
TOLERANCES = (400, 200, 800)
METHODS = ("timing", "timing+spacing", "spacing", "gap", "spacing+gap")


def read(path):
    data = subprocess.check_output(["git", "show", f"{BASE}:experiments/{path}"])
    if hashlib.sha256(data).hexdigest() != DIGESTS[path]:
        raise ValueError(f"Input digest mismatch: {path}")
    if path.endswith(".gz"):
        data = gzip.decompress(data)
    return csv.DictReader(data.decode("ascii").splitlines())


def number(text):
    value = Decimal(text) if text else None
    return value if value is not None and value.is_finite() else None


def key(row):
    return int(row["time"]), row["site"], Decimal(row["way"])


@dataclass
class Train:
    minute: int
    site: str
    bearing: Decimal
    echo: bool
    sensors: int
    pulse: Decimal | None
    gap: Decimal | None
    arrivals: dict = field(default_factory=dict)

    @property
    def local(self):
        return sorted(self.arrivals.get(self.site + "1", ()))

    @property
    def middle(self):
        return self.arrivals.get("C", set())


def train(row):
    minute, site, bearing = key(row)
    require(minute % 60 == 30 and site in ("A", "B"), "Unexpected minute or site")
    pulse = number(row["voice" + site])
    quality = number(row["quality" + site])
    clear = pulse is not None and pulse > Decimal("5.750") and quality is not None and quality >= 2
    return Train(minute, site, bearing, Decimal(row["share"]) >= Decimal(".300"),
                 int(row["channels"]), pulse if clear else None, number(row["gap"]))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def tenths(text):
    converted = Decimal(text) * 10
    require(converted == converted.to_integral_value(), f"Invalid arrival offset: {text}")
    return int(converted)


def bearing_gap(a, b):
    diff = abs(a.bearing - b.bearing)
    return min(diff, 360 - diff)


def eligible_pair(a, b):
    return (a.pulse is not None and b.pulse is not None
            and bearing_gap(a, b) >= 3 and abs(a.pulse - b.pulse) >= Decimal(".100"))


def load():
    old, by_key = {}, {}
    for line, (row, delays) in enumerate(zip(read("who-clicks/voices.csv.gz"),
                                            read("who-clicks/delays.csv.gz"), strict=True), 2):
        index = key(row)
        require(index == key(delays) and index not in by_key, f"Unexpected key at line {line}")
        by_key[index] = line
        old[line] = train(row)
    for site in "AB":
        for row in read(f"who-clicks/decisive-{site}.csv.gz"):
            item = old[by_key[key(row)]]
            receiver = row["hydrophone"]
            require(item.site == site and receiver not in item.arrivals, "Unexpected receiver row")
            item.arrivals[receiver] = {tenths(value) for value in row["clicks"].split()}

    development = {line: train(row)
                   for line, row in enumerate(read("who-clicks/development.csv.gz"), 2)}
    minute_sites = defaultdict(lambda: defaultdict(list))
    for item in development.values():
        if not item.echo and item.sensors >= 4:
            minute_sites[item.minute][item.site].append(item)
    screened = {minute for minute, groups in minute_sites.items()
                if len(groups) == 2
                and any(eligible_pair(a, b) for group in groups.values()
                        for a, b in combinations(group, 2))}
    require(len(screened) == 30, "Unexpected number of screened minutes")
    waiting = {line for line, item in development.items() if item.minute in screened}
    new = {}
    for row in read("pace-on-new-nights/arrivals.csv"):
        line = int(row["line"])
        waiting.remove(line)
        item = development[line]
        item.arrivals = {receiver: set(map(int, row[receiver].split()))
                         for receiver in ("C", "A1", "B1")}
        require(not item.middle or item.sensors >= 4, f"Unexpected C times at line {line}")
        new[line] = item
    require(not waiting, "Missing development arrivals")
    return {"2942": old, "2956": new}


def roster(trains):
    groups = defaultdict(lambda: {"A": [], "B": []})
    counts = Counter()
    choices = []
    for line, item in trains.items():
        reason = "echo" if item.echo else "no C" if not item.middle else "kept"
        counts[reason] += 1
        if reason == "kept":
            groups[item.minute][item.site].append(line)
    for sides in groups.values():
        pairs = {(a, b): len(trains[a].middle & trains[b].middle)
                 for a, b in product(sides["A"], sides["B"])}
        competitors = Counter(line for pair, shared in pairs.items() if shared >= 3 for line in pair)
        for (a, b), shared in pairs.items():
            if shared < 8:
                counts["C fewer than 8"] += 1
            elif 2 * shared < max(len(trains[a].middle), len(trains[b].middle)):
                counts["C partial"] += 1
            elif competitors[a] > 1 or competitors[b] > 1:
                counts["C ambiguous"] += 1
            else:
                counts["C linked"] += 1
                for target, query in ((a, b), (b, a)):
                    ref = trains[target]
                    rivals = [line for line in sides[ref.site] if line != target
                              and eligible_pair(ref, trains[line])
                              and len(ref.middle & trains[line].middle) <= 2]
                    if rivals:
                        rival = min(rivals, key=lambda line: (bearing_gap(ref, trains[line]), line))
                        choices.append((query, tuple(sorted((target, rival))), target))
                    else:
                        counts["no eligible rival"] += 1
    return sorted(choices), dict(sorted(counts.items()))


def count_at_lag(query, reference, lag, tolerance):
    q = r = matched = 0
    while q < len(query) and r < len(reference):
        diff = query[q] - reference[r] - lag
        if diff < -tolerance:
            q += 1
        elif diff > tolerance:
            r += 1
        else:
            q += 1
            r += 1
            matched += 1
    return matched


def best(query, reference, tolerance):
    starts = {-BOUND}
    starts.update(q - r - tolerance for q, r in product(query, reference)
                  if -BOUND <= q - r - tolerance <= BOUND)
    count, lag = max((count_at_lag(query, reference, lag, tolerance), -lag)
                     for lag in starts)
    return count, -lag


def closer(query, candidates):
    if query is None or None in candidates:
        return None
    first, second = (abs(query - candidate) for candidate in candidates)
    return 0 if first < second else 1 if second < first else None


def predict(query, refs, tolerance):
    """Compare only local metadata, independent of which candidate is linked."""
    pulse = closer(query.pulse, [item.pulse for item in refs])
    gap = closer(query.gap, [item.gap for item in refs])
    lists = [item.local for item in (query, *refs)]
    support = []
    timing = None
    if all(lists):
        for candidate in lists[1:]:
            count, lag = best(lists[0], candidate, tolerance)
            support.append((count, max(len(lists[0]), len(candidate)), lag))
        first, second = (Fraction(count, size) for count, size, _ in support)
        timing = 0 if first > second else 1 if second > first else None
    combined = pulse if support and timing is None else timing
    fallback = gap if query.pulse is None else pulse
    return (timing, combined, pulse, gap, fallback), support


def evaluate(trains, choices, tolerance):
    rows = []
    for query, candidates, target in choices:
        source = trains[query]
        refs = tuple(trains[line] for line in candidates)
        decisions, support = predict(source, refs, tolerance)
        opposite, opposite_support = predict(source, refs[::-1], tolerance)
        require(tuple(None if value is None else 1 - value for value in decisions) == opposite
                and support == opposite_support[::-1], "Candidate order changed a decision")
        # The scorer receives the answer only after predict() has emitted candidate slots.
        answers = [None if slot is None else candidates[slot] for slot in decisions]
        swapped_truth = candidates[1 - candidates.index(target)]
        codes = ["-" if answer is None else "W" if answer == target else "L" for answer in answers]
        require(["-" if answer is None else "L" if answer == swapped_truth else "W"
                 for answer in answers] == codes, "Swapping truth changed a candidate slot")
        night = datetime.fromtimestamp(source.minute - 43200, timezone.utc).date().isoformat()
        rows.append({"night": night, "minute": source.minute, "query": query,
                     "ref_site": refs[0].site, "target": target, "candidates": list(candidates),
                     "answers": answers, "codes": codes, "support": support})
    return rows


def summarize(rows):
    wins = dict(zip(METHODS, (sum(row["codes"][n] == "W" for row in rows)
                               for n in range(len(METHODS))), strict=True))
    ties = [row for row in rows if row["support"] and row["answers"][0] is None]
    added = Counter(row["codes"][1] for row in ties)
    return {"choices": len(rows),
            "links": len({tuple(sorted((row["target"], row["query"]))) for row in rows}),
            "wins": wins, "complete_local": sum(bool(row["support"]) for row in rows),
            "strict_timing_wrong": sum(row["codes"][0] == "L" for row in rows),
            "ties": len(ties), "right_added": added["W"], "wrong_added": added["L"],
            "unresolved_ties": added["-"]}


def report(rows):
    nights = sorted({row["night"] for row in rows})
    by_night = {night: summarize([row for row in rows if row["night"] == night])
                for night in nights}
    deletions = {night: summarize([row for row in rows if row["night"] != night])
                 for night in nights}
    link_count = Counter(tuple(sorted((row["target"], row["query"]))) for row in rows)
    a_preferred = [row for row in rows if row["ref_site"] == "A"
                   or link_count[tuple(sorted((row["target"], row["query"])))] == 1]
    rates = {method: str(sum(Fraction(group["wins"][method], group["choices"])
                             for group in by_night.values()) / len(nights))
             for method in METHODS}
    return {"all": summarize(rows), "complete_local": summarize([r for r in rows if r["support"]]),
            "a_preferred": summarize(a_preferred), "by_evening": by_night,
            "equal_evening_rates": rates, "leave_one_evening": deletions}


def score():
    output = {}
    for name, trains in load().items():
        choices, counts = roster(trains)
        results = {str(tolerance // 10): evaluate(trains, choices, tolerance)
                   for tolerance in TOLERANCES}
        output[name] = {"funnel": counts, "reports": {tol: report(rows) for tol, rows in results.items()},
                        "cases": results}
    return output


if __name__ == "__main__":
    if len(sys.argv) != 1:
        raise SystemExit("Usage: python -I experiments/recheck-pulse-after-arrival-order/score.py")
    print(json.dumps(score(), sort_keys=True, separators=(",", ":")))
