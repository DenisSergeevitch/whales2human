"""Reproduce the T-2122 hours score and check the effect of missing neighbors.

Python 3.9+ standard library. See plan.md. Times are UTC recording starts.
Only the four plain CSVs contribute scores. The gzipped inventories describe coverage.
"""
import csv
import gzip
import hashlib
import random
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path
from statistics import fmean, quantiles

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DATA = ROOT / "experiments"
EPOCH = datetime(1970, 1, 1)
LAGS = (-3, -2, -1, 1, 2, 3)
RULES = ("original", "six", "matched")
DRAWS = 10_000


def verify_files():
    for line in (HERE / "inputs.sha256").read_text(encoding="ascii").splitlines():
        digest, name = line.split()
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Changed input {name}")


def hour(stamp):
    return (datetime.strptime(stamp[:11], "%Y%m%dT%H") - EPOCH) // timedelta(hours=1)


def read_season(season, recorder):
    around, calls = defaultdict(list), defaultdict(list)
    names, bout_names = set(), set()
    for kind, groups, seen in [("around", around, names), ("bouts", calls, bout_names)]:
        folder = "slow-audience" if kind == "around" else "slow-listeners"
        with (DATA / folder / f"{season}-{kind}.csv").open(newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                name = row["recording"]
                device, stamp = name.split(".")
                assert device == recorder and stamp.endswith("Z") and None not in row
                seen.add(name)
                h = hour(stamp)
                if kind == "around":
                    groups[h].append(tuple(map(float, row["bearings"].split())))
                else:
                    groups[h].append(float(row["bearing"]))
    assert len(names) == sum(map(len, around.values())) and bout_names <= names
    directions = [b for rows in around.values() for row in rows for b in row]
    callers = [b for angles in calls.values() for b in angles]
    assert all(-180 <= b <= 180 for b in directions + callers)
    blanks = sum(not row for rows in around.values() for row in rows)
    print(season, "recordings", len(names), "blanks", blanks,
          "rows/hour", dict(Counter(map(len, around.values()))), "bouts", len(callers),
          "bout files", len(bout_names), "bouts/call hour", dict(Counter(map(len, calls.values()))))
    return dict(around), dict(calls)


def score_hour(rows, callers):
    if rows is None:
        return None

    def eligible(b):
        return all(abs((b - c + 180) % 360 - 180) > 60 for c in callers)

    return fmean(sum(eligible(b) for b in row) for row in rows)


def sides(profile, rule):
    """Return one before/after pair and its number of contributing lag magnitudes."""
    pairs = [(profile[-k], profile[k]) for k in (1, 2, 3)]
    if rule == "original":
        pairs = [tuple(0 if x is None else x for x in p) for p in pairs]
    else:
        pairs = [p for p in pairs if None not in p]
        if not pairs or (rule == "six" and len(pairs) != 3):
            return None
    before, after = zip(*pairs)
    return fmean(before), fmean(after), len(pairs)


def by_week(profiles, rule):
    groups = defaultdict(list)
    for (season, h), profile in profiles.items():
        pair = sides(profile, rule)
        if pair is not None:
            groups[season, h // 168].append(pair)
    # Sums preserve equal weight per call hour even when weeks or lag sets differ in size.
    return {week: (len(rows), *map(sum, zip(*rows))) for week, rows in groups.items()}


def estimate(rows):
    n, b, a, pairs = map(sum, zip(*rows))
    if not n or a + b == 0:
        raise ValueError("Undefined estimate, zero calls or zero midpoint")
    return n, pairs, b / n, a / n, (a - b) / n, 200 * (a - b) / (a + b)


def summary(weeks, label, reference=None):
    results = {}
    for season in ("2023", "2024", "both"):
        subset = [v for (s, _), v in weeks.items() if season in (s, "both")]
        n, pairs, b, a, d, pct = estimate(subset)
        change = pct - reference[season] if reference else 0
        print(f"{label} {season} hours={n} weeks={len(subset)} pairs={pairs} before={b:.7f}"
              f" after={a:.7f} mid={(a+b)/2:.7f} diff={d:+.7f} pct={pct:+.6f} pp={change:+.6f}")
        results[season] = pct
    # Submission check only. Select the most calls, breaking ties by earliest week.
    largest = min(weeks, key=lambda w: (-weeks[w][0], w))
    others = (v for w, v in weeks.items() if w != largest)
    start = (EPOCH + timedelta(weeks=largest[1])).date()
    print(label, "largest week", start, "hours", weeks[largest][0],
          "pct without it", f"{estimate(others)[-1]:+.6f}")
    return results


def check_published(profiles, original):
    # hours-seasons.txt and hours-test.txt, in printed units. Stop on any mismatch.
    for season, target in [
        ("2023", (230, 29, -.027, 1.01, -3, [.97, 1.02, 1.07, 1.05, .98, .94])),
        ("2024", (198, 27, -.018, .60, -3, [.60, .63, .59, .62, .58, .57])),
        ("both", (428, 56, -.023, .82, -3, [.80, .84, .84, .85, .80, .77])),
    ]:
        subset = [v for (s, _), v in original.items() if season in (s, "both")]
        n, _, b, a, d, pct = estimate(subset)
        rows = [p for (s, _), p in profiles.items() if season in (s, "both")]
        lags = [round(fmean(0 if p[k] is None else p[k] for p in rows), 2) for k in LAGS]
        got = (n, len(subset), round(d, 3), round((a + b) / 2, 2), round(pct), lags)
        if got != target:
            raise ValueError((season, got, target))
    print("Published seasonal and pooled counts, estimates, midpoints and six lags match.")


def coverage(profiles, records):
    inventory = {}
    for season in ("2023", "2024"):
        path = DATA / "whale-minutes" / "hours" / f"{season}.csv.gz"
        with gzip.open(path, "rt", newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                key = season, hour(row["hour"])
                assert key not in inventory
                inventory[key] = (int(row["recordings"]), int(row["listened"]))
    for season in ("2023", "2024", "both"):
        subset = {(s, h): p for (s, h), p in profiles.items() if season in (s, "both")}
        print(season, "lag, represented, absent, all blank, zero after filtering (incl. blank)")
        for k in LAGS:
            values = [p[k] for p in subset.values()]
            blanks = sum(not any(records[s, h+k]) for s, h in subset if (s, h+k) in records)
            print(k, len(values) - values.count(None), values.count(None), blanks, values.count(0))
        keys = [(s, h+k) for s, h in subset for k in LAGS]
        present = set(keys) & records.keys()
        absent = set(keys) - present
        print("distinct", len(set(keys)), "present", len(present), "absent", len(absent),
              "all blank", sum(not any(records[x]) for x in present))
        print("distinct represented rows", sum(len(records[x]) for x in present),
              "blank rows", sum(not r for x in present for r in records[x]))
        print("absent inventory (listed, processed)", Counter(inventory.get(x) for x in absent))
        print("present inventory (listed, processed, T-2122 rows)",
              Counter((inventory.get(x), len(records[x])) for x in present))
        pairs = [[k for k in (1, 2, 3) if p[k] is not None and p[-k] is not None]
                 for p in subset.values()]
        print("matched lags", Counter(k for ks in pairs for k in ks),
              "pairs/call", Counter(map(len, pairs)))
        print("any on each side", sum(all(any(p[k*i] is not None for k in (1, 2, 3))
                                          for i in (-1, 1)) for p in subset.values()))


def bootstrap(methods):
    rng = random.Random(0)
    weeks = sorted(methods["original"])
    samples = {rule: [] for rule in RULES}
    for _ in range(DRAWS):
        draw = rng.choices(weeks, k=len(weeks))
        # A week without eligible calls gives zero weight, never a zero outcome.
        points = {k: estimate(t.get(w, (0, 0, 0, 0)) for w in draw)[-2:]
                  for k, t in methods.items()}
        for rule, (raw, pct) in points.items():
            samples[rule].append((raw, pct, pct - points["original"][1]))
    for rule, rows in samples.items():
        for label, x in zip(("difference", "percent", "paired pp"), zip(*rows)):
            q = quantiles(x, n=40, method="inclusive")
            print(f"{rule} {label} 95% [{q[0]:+.6f}, {q[-1]:+.6f}]")


def main():
    verify_files()
    profiles, records = {}, {}
    for season, recorder in [("2023", "AMAR700"), ("2024", "AMAR370")]:
        around, calls = read_season(season, recorder)
        records.update({(season, h): rows for h, rows in around.items()})
        for h, callers in sorted(calls.items()):
            profiles[season, h] = {k: score_hour(around.get(h+k), callers) for k in LAGS}
    original = by_week(profiles, "original")
    baseline = summary(original, "original")
    check_published(profiles, original)
    coverage(profiles, records)
    methods = {"original": original}
    for rule in RULES[1:]:
        methods[rule] = by_week(profiles, rule)
        summary(methods[rule], rule, baseline)
    bootstrap(methods)


if __name__ == "__main__":
    main()
