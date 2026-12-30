"""Independent primary recount. SQLite matches integer slopes before labels are read."""
import csv
import sqlite3
from collections import Counter, defaultdict
from datetime import date, timedelta
from fractions import Fraction
from hashlib import sha256
from itertools import groupby
from math import comb
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]


def table(name, digest):
    path = ROOT / name
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Wrong input version: {name}")
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def scaled(value):
    units = Fraction(value) * 10000
    if units.denominator != 1:
        raise ValueError(value)
    return int(units)


def main():
    days = table("whale-minutes/days.csv",
                 "9a61e5c85bd87e064be5030c5e51b713e939624bb27d5ac643f7237a7854d308")
    rows = table("turn-to-hunter/minutes.csv",
                 "4aace657af55a490e94b0aa9767f7eb5203352ba5b83f72771f0da766f43cad3")
    allowed = {(r["recorder"], r["day"]) for r in days if r["kind"] == "sperm"}
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE slopes (id INTEGER PRIMARY KEY, arm, device, day, kind, prior)")
    dates = set()
    for i, row in enumerate(rows, 1):
        device, stamp = row["recorder"], row["recording"][:8]
        if device not in {"BLE2018-384", "BLE2019-705"}:
            continue
        dates.add(date.fromisoformat(stamp))
        prior = scaled(row["before"])
        if prior and (device, stamp) in allowed:
            db.execute("INSERT INTO slopes VALUES (?, ?, ?, ?, ?, ?)",
                       (i, row["what"], device, stamp, row["kind"], prior))

    pairs = db.execute("""
        WITH candidates AS (
            SELECT b.id AS target, c.id AS control,
                   rank() OVER (PARTITION BY b.id ORDER BY abs(b.prior-c.prior)) AS pos
            FROM slopes b JOIN slopes c USING (device, day, kind)
            WHERE b.arm='buzz' AND c.arm='calm' AND b.prior*c.prior>0
              AND abs(b.prior-c.prior)<=5000
        )
        SELECT target, control FROM candidates WHERE pos=1 ORDER BY target, control
    """).fetchall()
    flags = {i: int(scaled(r["before"]) * scaled(r["after"]) < 0)
             for i, r in enumerate(rows, 1)}

    # Drop the row weight at each level by averaging each arm separately.
    within = defaultdict(lambda: defaultdict(lambda: ([], [])))
    digest = sha256()
    matched_rates = {}
    hits = tied = count = 0
    for i, group in groupby(pairs, key=lambda p: p[0]):
        controls = [j for _, j in group]
        labels = ",".join(f"{j}:{flags[j]}" for j in controls)
        digest.update(f"{i}:{flags[i]}|{labels}\n".encode("ascii"))
        row = rows[i - 1]
        day = date.fromisoformat(row["recording"][:8])
        observed, baseline = within[day][row["buzz"]]
        observed.append(Fraction(flags[i]))
        baseline.append(Fraction(sum(flags[j] for j in controls), len(controls)))
        matched_rates[i] = baseline[-1]
        count += 1
        hits += flags[i]
        tied += len(controls) > 1

    def rates(records):
        return tuple(map(mean, zip(*records)))

    blocks = defaultdict(list)
    for day, runs in within.items():
        start = day
        while start - timedelta(days=1) in dates:
            start -= timedelta(days=1)
        blocks[start].append(rates((mean(a), mean(b)) for a, b in runs.values()))

    unique = len({j for _, j in pairs})
    print(f"Matched {count}, hits {hits}, tied targets {tied}, controls {unique}")
    print(f"Runs {sum(map(len, within.values()))}, dates {len(within)}, blocks {len(blocks)}")
    print("Match SHA-256", digest.hexdigest())
    scores = []
    print("Block start  Quick run   Calm       Difference (rates)")
    for start, daily in sorted(blocks.items()):
        a, b = rates(daily)
        scores.append((a, b))
        print(f"{start}   {float(a):.6f}   {float(b):.6f}   {float(a-b):+.6f}")
    a, b = rates(scores)
    n = len(scores)
    wins = sum(x - y > Fraction(1, 10) for x, y in scores)
    tail = Fraction(sum(comb(n, i) for i in range(wins, n + 1)), 2**n)
    print(f"Equal blocks {float(a):.6f}   {float(b):.6f}   {float(a-b):+.6f}")
    print(f"Wins {wins}/{n}, upper tail {tail}")

    # Additional check after the primary score. Accumulate the two extremes
    # with each row's exact weight instead of re-averaging the hierarchy.
    targets = list(db.execute("SELECT id, day FROM slopes WHERE arm='buzz'"))
    neighbours = Counter(rows[i-1]["buzz"] for i, d in targets)
    runs = Counter({d: len({rows[i-1]["buzz"] for i, t in targets if t == d})
                    for d in {day for _, day in targets}})
    start_of = {}
    for day in sorted(dates):
        previous = day - timedelta(days=1)
        start_of[day.strftime("%Y%m%d")] = start_of.get(previous.strftime("%Y%m%d"), day)
    days_in = Counter(start_of[d] for d in runs)
    extra = sum(flags[i] for i, d in targets if i not in matched_rates)
    print("All targets", len(targets), "unmatched hits", extra)
    for fallback in (1, 0):
        sums = defaultdict(Fraction)
        for i, d in targets:
            block = start_of[d]
            weight = Fraction(1, neighbours[rows[i-1]["buzz"]] * runs[d] * days_in[block])
            sums[block] += weight * (flags[i] - matched_rates.get(i, fallback))
        wins = sum(v > Fraction(1, 10) for v in sums.values())
        print(f"Missing calm {fallback}, mean {float(mean(sums.values())):+.6f}, wins {wins}/{len(sums)}")


if __name__ == "__main__":
    main()
