"""Exact finite-roster bounds for T-4480. Python 3.9+, standard library only."""
import csv
import hashlib
import math
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parents[1] / "pace-after-call"
SHA = {
    "calls": "608b0cfdbf9bfac5768113e69bf2c6b4a906c55375ebcc6805e1d1d098a0b3b7",
    "listeners": "8806671fb5bba401a40ca36d4beb83c08a49f8cc846ea3904759966de295859d",
    "rows": "3de4e4df2a1a13a53643669f999738486b8f65fd99351b508cf16fca6ee1a19b",
}
ARMS = ("call", "none", "fewer")


def read(name):
    path = HERE / (name + ".csv")
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA[name]:
        raise ValueError("Version mismatch: " + name)
    with path.open(newline="", encoding="utf8") as f:
        return list(csv.DictReader(f))


def key(r):
    return int(r["encounter"]), r["deployment"], r["call"]


def roster(rows):
    return Counter((key(r), int(r["listener"]), r["steps"], r["pace_s"]) for r in rows)


def groups(calls):
    """Each point on either side of midnight brings its whole encounter along."""
    dates = defaultdict(set)
    components = []
    for r in calls:
        encounter, deployment, identifier = key(r)
        start = datetime.strptime(identifier.split("@")[0], "%Y%m%d_%H%M%S")
        if "_s9" in deployment and start >= datetime(2020, 4, 2):
            raise ValueError("Check S9 file duplication before proceeding")
        first = (start + timedelta(seconds=float(r["first"]) - 60)).date()
        last = (start + timedelta(seconds=float(r["last"]) + 60)).date()
        for day in range((last - first).days + 1):
            dates[first + timedelta(days=day)].add(encounter)
    for part in dates.values():
        merged = set(part)
        for group in components.copy():
            if group & merged:
                merged.update(group)
                components.remove(group)
        components.append(merged)
    return dates, sorted(components, key=min)


def data():
    calls, rows = read("calls"), read("rows")
    universe = set(map(key, calls))
    assert len(universe) == len(calls) == 280
    assert roster(read("listeners")) == roster(
        r for r in rows if r["place"] == "call" and r["listener"]
    )
    tables = {}
    for arm in ARMS:
        selected = [r for r in rows if r["place"] == arm]
        assert set(map(key, selected)) == universe
        table = defaultdict(dict)
        for r in selected:
            if not r["listener"]:
                continue
            assert (int(r["later"]) >= 6) == bool(r["change"])
            k, i = key(r), int(r["listener"])
            assert i not in table[k]
            table[k][i] = F(r["change"]) * 100 if r["change"] else None
        tables[arm] = table
    return tables, groups(calls)


def clip(x):
    return max(F(-6), min(F(6), x))


def mean(xs):
    return sum(xs, F(0)) / len(xs)


def bounds(table):
    """At missing mean m the score is intercept + mass * m."""
    intercept = mass = F(0)
    for rows in table.values():
        intercept += sum((clip(x) for x in rows.values() if x is not None), F(0)) / len(rows)
        mass += F(list(rows.values()).count(None), len(rows))
    return intercept / len(table), mass / len(table)


def crossing(table, fill, target, fast_only=False):
    """With equal unit costs, the k largest gains attain the k-edit maximum."""
    intercept, mass = bounds(table)
    value = intercept + fill * mass
    if value >= target:
        return 0, None, value
    order = []
    for k, rows in table.items():
        for i, x in rows.items():
            if x is not None and (not fast_only or x < -6):
                gain = (6 - clip(x)) / (len(rows) * len(table))
                order.append((-gain, k, i))
    for count, (cost, _, _) in enumerate(sorted(order), 1):
        if value - cost >= target:
            return count, value, value - cost
        value -= cost
    return None, value, None


def recount():
    """Independent raw decimal reader, thousandths of a point and integer weights."""
    by_call = defaultdict(list)
    for r in read("rows"):
        if r["place"] == "call" and r["listener"] != "":
            text = r["change"]
            raw = int(text.replace(".", "")) if text else 6000
            if text:
                assert len(text.split(".")[1]) == 5
            by_call[r["deployment"], r["call"]].append(min(6000, max(-6000, raw)))
    weight = math.lcm(*(len(v) for v in by_call.values()))
    divisor = weight * len(by_call) * 1000
    gain = Counter()
    total = 0
    for values in by_call.values():
        w = weight // len(values)
        total += w * sum(values)
        gain.update((6000 - y) * w for y in values if y < 6000)
    upper = F(total, divisor)
    gap = 3 * divisor - total
    changes = 0
    if gap <= 0:
        return upper, (0, None, upper)
    for step in sorted(gain, reverse=True):
        if gap <= step * gain[step]:
            take = (gap + step - 1) // step
            total += take * step
            return upper, (changes + take, F(total - step, divisor), F(total, divisor))
        changes += gain[step]
        total += step * gain[step]
        gap -= step * gain[step]
    return upper, (None, F(total, divisor), None)


def fmt(x):
    return "-" if x is None else f"{float(x):+.5f}"


def describe(table):
    a, b = bounds(table)
    return f"{len(table):3} {sum(map(len, table.values())):4} {fmt(a-6*b)} {fmt(a+6*b)}"


def main():
    assert crossing({0: {0: F(-6), 1: F(-6)}}, 6, 0) == (1, -6, 0)
    assert crossing({0: {0: F(-3), 1: F(0)}}, 6, 3) == (1, F(-3, 2), 3)
    tables, (dates, components) = data()
    calls = tables["call"]
    upper, check = recount()
    a, b = bounds(calls)
    assert a + 6*b == upper and crossing(calls, 6, 3) == check
    print("Hashes, original roster, synthetic cases and integer recount: OK")
    for arm, table in tables.items():
        print("\n", arm, "places rows lower upper", describe(table))
        kept = {k: [clip(x) for x in rows.values() if x is not None]
                for k, rows in table.items()}
        original = [mean(xs) for xs in kept.values() if xs]
        seen = sum(map(len, kept.values()))
        full = sum(not xs for xs in kept.values())
        partial = sum(0 < len(kept[k]) < len(v) for k, v in table.items())
        fast = sum(x is not None and x < -6 for v in table.values() for x in v.values())
        print("Original places, rows, encounters, mean:", len(original), seen,
              len({k[0] for k, v in kept.items() if v}), fmt(mean(original)))
        print("No roster, full loss, partial loss, lost rows, fast tail:",
              280 - len(table), full, partial, sum(map(len, table.values())) - seen, fast)
        c, d = bounds(table)
        print("Neutral, missing weight (whole, partial):", fmt(c), fmt(d),
              fmt(F(full, len(table))), fmt(d - F(full, len(table))))
        if arm != "call":
            for label, mass in (("independent", b+d), ("common", abs(b-d))):
                print("Call less control", label, fmt(a-c-6*mass), fmt(a-c+6*mass))
        print("Fill target pool: edits / last failing / first passing")
        for fill in (6, 0):
            for target in (3, F(3, 2), 0):
                for restriction in (False, True):
                    n, low, high = crossing(table, fill, target, restriction)
                    print(fill, target, "fast" if restriction else "all ",
                          "impossible" if n is None else n, fmt(low), fmt(high))

    print("\nCall side by encounter: ID places rows lower upper")
    for enc in sorted({k[0] for k in calls}):
        print(f"{enc:3}", describe({k: v for k, v in calls.items() if k[0] == enc}))
    print("\nDates, encounters, joined groups including empty:", len(dates),
          sum(map(len, components)), len(components))
    print("Joined IDs:", [sorted(g) for g in components if len(g) > 1])
    omitted = []
    for group in components:
        keep = {k: v for k, v in calls.items() if k[0] not in group}
        if len(keep) < len(calls):
            c, d = bounds(keep)
            n = crossing(keep, 6, 3)[0]
            omitted.append((c + 6*d, n, len(calls)-len(keep), sorted(group)))
    print("Nonempty groups:", len(omitted))
    for col, label in enumerate(("upper", "edits", "calls dropped")):
        for extreme in (min, max):
            hi, n, count, ids = extreme(omitted, key=lambda row: row[col])
            print(label, extreme.__name__, "upper / edits / dropped / IDs:", fmt(hi), n, count, ids)


if __name__ == "__main__":
    main()
