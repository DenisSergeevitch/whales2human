"""Recompute the T-795 proxy audit from pinned public Git blobs."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from decimal import Decimal, InvalidOperation
from gzip import decompress
from hashlib import sha256
from io import StringIO
from statistics import median
from subprocess import check_output

BASE = "17a427defdd6b1d084c02b253203027dbef7eb91"
DIRECTORY = "experiments/dc-blackfish-audit/extract"
EVENTS = ("s2648r_audit_rc_buzz.csv.gz",
          "68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d")
MINUTES = ("s2648r_mtabs_c2b.csv.gz",
           "e4277e3ffa4b596f8182f6c03256f9ea474e1e279bdf199ca0366647d6e74c77")
COHORT = set("""
sw05_196a sw05_199a sw05_199b sw05_199c sw08_152a sw09_141a sw09_142a
sw09_153a sw09_160a sw10_147a sw10_149a sw10_150a sw16_126a sw16_130a
sw16_131a sw16_134a sw16_134b sw16_135a sw16_136a sw17_179a sw17_180a
sw17_182a sw17_182b sw17_184a sw17_186a sw17_186b sw17_188a sw17_191a
""".split())
LINKS = (
    {"sw05_199a", "sw05_199b", "sw05_199c"},
    {"sw16_134a", "sw16_134b", "sw16_135a", "sw16_136a"},
    {"sw17_182a", "sw17_182b"}, {"sw17_186a", "sw17_186b"},
)
MINUTE, DAY, EDGE, TARGET = 60000, 86400000, 250, 5000


def records(file):
    name, digest = file
    data = check_output(["git", "show", f"{BASE}:{DIRECTORY}/{name}"])
    if sha256(data).hexdigest() != digest:
        raise ValueError(f"Wrong SHA-256 for {name}")
    return csv.DictReader(StringIO(decompress(data).decode("utf-8")))


def number(value):
    try:
        result = Decimal(value)
    except InvalidOperation:
        return None
    return result if result.is_finite() else None


def ms(value):
    value = number(value)
    return None if value is None else round(value * 1000)


def load():
    events, minutes = defaultdict(list), defaultdict(list)
    for row_id, row in enumerate(records(EVENTS), 1):
        if row["ind"] in COHORT and row["label"] in {"RC", "BUZZ"}:
            events[row["ind"]].append(
                (row_id, row["label"], ms(row["sfromtot"]),
                 ms(row["duration"]), ms(row["GMTtime"])))
    for row in records(MINUTES):
        if row["ind"] in COHORT:
            minutes[row["ind"]].append((ms(row["sfromtot"]), number(row["nBUZZ"])))
    dates, excluded = {}, {}
    for tag in sorted(COHORT):
        if tag not in events or tag not in minutes:
            excluded[tag] = "missing extract"
            continue
        if any(start is None or start < 0 for _, _, start, _, _ in events[tag]):
            excluded[tag] = "invalid start"
            continue
        shifts = [utc - start for _, _, start, _, utc in events[tag] if utc is not None]
        origin = median(shifts) if shifts else None
        times = [start for start, _ in minutes[tag] if start is not None]
        if origin is None or max(abs(shift - origin) for shift in shifts) > 1000 or not times:
            excluded[tag] = "unsupported origin or minute span"
            continue
        first = int((origin + min(times) - 1000) // DAY)
        last = int((origin + max(times) + MINUTE + 1000) // DAY)
        dates[tag] = set(range(first, last + 1))
    return events, minutes, dates, excluded


def components(dates):
    remaining = set(dates)
    groups = {}
    while remaining:
        group = {min(remaining)}
        while True:
            seen = set().union(*(dates[tag] for tag in group))
            joined = set().union(*(link for link in LINKS if link & group))
            enlarged = group | {tag for tag in remaining if tag in joined or dates[tag] & seen}
            if enlarged == group:
                break
            group = enlarged
        key = (min(set().union(*(dates[tag] for tag in group))), tuple(sorted(group)))
        groups.update((tag, key) for tag in group)
        remaining -= group
    return groups


def union_length(intervals, left, right, change=0):
    length, last = 0, left
    for start, end in intervals:
        start, end = max(left, start - change, last), min(right, end + change)
        if end > start:
            length += end - start
            last = end
    return length


def outcomes(events, minutes):
    results = {}
    buzz = sorted((start, row, length) for row, label, start, length, _ in events
                  if label == "BUZZ")
    starts = [start for start, _, _ in buzz]
    valid = [(start, start + length) for start, _, length in buzz
             if length is not None and length > 0]
    collisions = [(start, min(end, previous_end))
                  for index, (start, end) in enumerate(valid)
                  if index and (previous_end := max(e for _, e in valid[:index])) > start]
    ties = {start for start, count in Counter(starts).items() if count > 1}
    bad = min((start for _, _, start, length, _ in events if length is None or length <= 0),
              default=float("inf"))
    search = sorted((start, start + length) for _, label, start, length, _ in events
                    if label == "RC" and length is not None and length > 0)
    minute_rows = sorted(((s, n) for s, n in minutes if s is not None), key=lambda row: row[0])
    grid = [start for start, _ in minute_rows]
    duplicates = {start for start, count in Counter(grid).items() if count > 1}
    for start, row, length in buzz:
        if length is None or length <= 0:
            results[row] = "anchor duration"
            continue
        end = start + length
        horizon = end + MINUTE
        stop = horizon + EDGE
        if bad < stop:
            results[row] = "event duration"
            continue
        if any(start <= tie < stop for tie in ties) or any(
            a < stop and b > start for a, b in collisions
        ):
            results[row] = "buzz collision"
            continue
        left = bisect_right(grid, start - MINUTE)
        right = bisect_left(grid, stop)
        support = grid[left:right]
        if (not support or support[0] > start or support[-1] + MINUTE < stop
                or duplicates.intersection(support)
                or any(b - a != MINUTE for a, b in zip(support, support[1:]))):
            results[row] = "minute coverage"
            continue
        counts_agree = all(n is not None and n == (
            bisect_left(starts, s + MINUTE) - bisect_left(starts, s))
            for s, n in minute_rows[left:right])
        index = bisect_left(starts, end)
        until = min(horizon, starts[index]) if index < len(starts) else horizon
        proxy = until == horizon
        proxy_stable = all(other == row or (
            abs(s - end) > EDGE and abs(s - horizon) > EDGE)
            for s, other, _ in buzz)
        nominal = union_length(search, end, until)
        lower = union_length(search, end + EDGE, until - EDGE, -EDGE)
        upper = union_length(search, end - EDGE, until + EDGE, EDGE)
        if not lower <= nominal <= upper:
            raise ValueError("Invalid stress bracket")
        results[row] = (counts_agree, proxy, proxy_stable, nominal, lower, upper)
    return results


def tabulate(rows):
    nominal, stress = Counter(), Counter()
    for _, proxy, stable, length, lower, upper in rows:
        nominal[int(proxy), int(length >= TARGET)] += 1
        state = 1 if lower >= TARGET else 0 if upper < TARGET else 2
        stress[int(proxy) if stable else 2, state] += 1
    definite = stress[0, 1] + stress[1, 0]
    unknown = sum(count for key, count in stress.items() if 2 in key)
    return nominal, stress, definite, definite + unknown


def report(rows_by_tag, groups, excluded):
    print("Excluded tags:", ", ".join(f"{tag} ({why})" for tag, why in excluded.items()))
    exclusions = Counter(why for rows in rows_by_tag.values()
                         for why in rows.values() if isinstance(why, str))
    print(f"Anchors on included tags: {sum(map(len, rows_by_tag.values()))}")
    print("Excluded windows:", sorted(exclusions.items()))
    for gate in (True, False):
        subset = defaultdict(list)
        for tag, rows in rows_by_tag.items():
            for outcome in rows.values():
                if isinstance(outcome, tuple) and (outcome[0] or not gate):
                    subset[groups[tag]].append(outcome)
        pooled = [row for rows in subset.values() for row in rows]
        name = "strict" if gate else "without count gate"
        print(f"{name}: {len(pooled)} covered across {len(subset)} date components")
        if not pooled:
            print("unresolved")
            continue
        nominal, stress, low, high = tabulate(pooled)
        rates = {}
        for key, rows in sorted(subset.items()):
            _, _, lower, upper = tabulate(rows)
            rates[key] = lower / len(rows), upper / len(rows)
            print(f"  {','.join(key[1])}: {len(rows)} covered, {lower}..{upper} errors")
        print("  nominal (proxy, RC):", sorted(nominal.items()))
        print("  stress (2 = unknown):", sorted(stress.items()))
        print(f"  pooled stress errors: {low}..{high}/{len(pooled)}")
        largest = min(subset, key=lambda key: (-len(subset[key]), key))
        average_low = sum(pair[0] for pair in rates.values()) / len(rates)
        average_high = sum(pair[1] for pair in rates.values()) / len(rates)
        reduced = [pair[0] for key, pair in rates.items() if key != largest]
        omission = sum(reduced) / len(reduced) if reduced else 0
        verdict = "unreliable" if (len(rates) >= 3 and average_low > .05 and omission > .05) else "unresolved"
        print(f"  equal-date stress error: {average_low:.4%}..{average_high:.4%}")
        print(f"  without largest ({','.join(largest[1])}): {omission:.4%} lower bound")
        print(f"  verdict: {verdict}")


def main():
    events, minutes, dates, excluded = load()
    report({tag: outcomes(events[tag], minutes[tag]) for tag in dates},
           components(dates), excluded)


if __name__ == "__main__":
    main()
