"""Independent T-324 recount from S82R. Only the label sensitivity reads S01."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import islice, product
from pathlib import Path
from statistics import mean

import openpyxl


def checked(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected version of {path.name}")
    return path


def workbook(root):
    path = checked(root / "Results.xlsx",
                   "eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29")
    book = openpyxl.load_workbook(path, read_only=True, data_only=True)
    rows = book["allcodas"].values
    fields = next(rows)
    known, copies = {}, defaultdict(list)
    for row in islice(rows, 4930):
        r = dict(zip(fields, row))
        whale = str(r["IDN"])
        if len(whale) != 4 or not whale.isdecimal():
            continue
        key = r["codaNUM2018"]
        gaps = tuple(round(r[f"ICI{i}"] * 1e6) for i in range(1, r["nClicks"]))
        day = r["Date"].date().isoformat()
        known[key] = whale, day, r["REC"], gaps
        if len(gaps) >= 3:
            copies[day, gaps].append(key)
    book.close()
    drop = {k for ks in copies.values() if len({known[k][0] for k in ks}) > 1 for k in ks}
    print("cross-ID copies", sorted(drop))
    return {k: v for k, v in known.items() if k not in drop}


ROSTERS = {"F": ("5703 5727", "5130 5560 5561 5563 5722"),
           "J": ("5978", "5979 5981 5987"), "U": ("6035 6058", "5151 5562")}


def calendar(data):
    for unit, (young, adult) in ROSTERS.items():
        people = young.split() + adult.split()
        calls = {k: (i, day, rec) for k, (i, day, rec, _) in data.items() if i in people}
        if not calls:
            continue
        files = defaultdict(set)
        for i, day, rec in calls.values():
            files[i, day].add(rec)
        for y, a in product(young.split(), adult.split()):
            common = {day: recs & files.get((a, day), set())
                      for (i, day), recs in files.items() if i == y}
            days = sorted(day for day in common if common[day])
            for now, then in zip(days, days[1:]):
                past = {k for k, (_, day, _) in calls.items() if day < now}
                today = {k for k, (_, day, _) in calls.items() if day == now}
                shared = {k for k in today if calls[k][2] in common[now]}
                other = {k for k in shared if calls[k][0] not in (y, a)}
                for sender, b in ((a, y), (y, a)):
                    own = {k for k in calls if calls[k][0] == b}
                    source = {k for k in calls if calls[k][0] == sender}
                    all_day = {k for k in own if calls[k][1] == then}
                    target = {k for k in all_day if calls[k][2] in common[then]}
                    yield ((unit, y, a, now, then, b), past, own & past, source & past,
                           own & today, other, own & shared, source & shared, target, all_day)


def check_calendar(data, strict):
    people = {u: set(" ".join(ids).split()) for u, ids in ROSTERS.items()}
    unit = {person: u for u, ids in people.items() for person in ids}
    dates, recs = defaultdict(set), defaultdict(set)
    for whale, day, rec, _ in data.values():
        if whale in unit:
            dates[unit[whale]].add(day)
            recs[unit[whale]].add(rec)
    overlap = dates["F"] & (dates["J"] | dates["U"])
    print("shared history dates", sorted(overlap), "shared files",
          len(recs["F"] & (recs["J"] | recs["U"])))
    rest = {k: v for k, v in data.items() if v[0] in people["F"] and v[1] not in overlap}
    recount(list(calendar(rest)), strict, "disjoint-dates")


def rotation(groups):
    # Recompute each shifted grid in exact arithmetic, keeping pairs intact.
    for sample, pairs in groups.items():
        gains = []
        for offsets in product(*(range(len(rows)) for rows in pairs.values())):
            scores = defaultdict(list)
            for seq, step in zip(pairs.values(), offsets):
                for i, (day, h, y, prior, _) in enumerate(seq):
                    hits, count = seq[i - step][-1]
                    q = h + (hits - count * prior) / (4 * (5 + count))
                    scores[day].append((h - y)**2 - (q - y)**2)
            gains.append(mean(map(mean, scores.values())))
        print(sample, "young rotation", sum(g >= gains[0] for g in gains), "/", len(gains))


def recount(cases, hits, method, printed=None):
    def rate(keys, prior=0, n=0):
        return (F(len(keys & hits)) + n * prior) / (n + len(keys))

    results = defaultdict(list)
    shifts = defaultdict(lambda: defaultdict(list))
    for key, past, old_b, old_a, today, other, b, a, target, full in cases:
        u = rate(past, F(1, 2), 2)
        own = rate(today, rate(old_b, u, 4), 4)
        context = (4 * own + rate(other, u, 4)) / 5
        prior = rate(old_a, u, 4)
        h = (3 * context + prior) / 4
        q = (3 * context + rate(a, prior, 5)) / 4
        actual = rate(full if method == "all-day" else target)
        gain = (h - actual)**2 - (q - actual)**2
        unit, y, adult, _, day, recipient = key
        sample = "F" if unit == "F" else "JU"
        results[sample, recipient == y].append((day, gain))
        if printed is not None:
            if recipient == y:
                shifts[sample][y, adult].append((day, h, actual, prior, (len(a & hits), len(a))))
            fractions = [f"{len(s & hits)}/{len(s)}" for s in (b, a, target)]
            values = [rate(b), own, context, h, q, gain]
            row = printed.pop(key)
            if row[:3] != fractions or len(row) != 9 or any(
                    abs(F(x) - v) > F(51, 10**12) for x, v in zip(row[3:], values)):
                raise ValueError(f"Mismatch on {key}")
    for (sample, young), entries in sorted(results.items()):
        n = Counter(d for d, _ in entries)
        gain = sum(g / n[d] for d, g in entries) / len(n)
        print(method, sample, "young" if young else "adult", len(entries), f"{float(gain):+.8f}")
    rotation(shifts)


def main(root, reports):
    data = workbook(root)
    cases = list(calendar(data))
    ratio, strict = set(), set()
    for k, (_, _, _, gaps) in data.items():
        if len(gaps) != 4:
            continue
        a, b, c, e = gaps
        if 10 * (a + b) >= 14 * (c + e):
            ratio.add(k)
            if (200000 <= min(a, b) and max(a, b) <= 320000
                    and 100000 <= min(c, e) and max(c, e) <= 200000):
                strict.add(k)
    rows = [line.split()[1:] for report in reports
            for line in report.read_text(encoding="utf-8-sig").splitlines() if line.startswith("case ")]
    printed = {tuple(r[:6]): r[6:] for r in rows}
    if len(printed) != len(rows) or len(rows) != len(cases):
        raise ValueError("Missing, duplicate or extra decisions")
    recount(cases, strict, "primary", printed)
    print("checked counts, forecasts and gain for", len(cases), "directions")
    check_calendar(data, strict)

    src = checked(root / "S01/DominicaCodas.csv",
                  "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45")
    with src.open(encoding="utf-8-sig") as f:
        label = {int(r["codaNUM2018"]) for r in islice(csv.DictReader(f), 4930)
                 if r["CodaType"] == "1+1+3"}
    for name, hits in [("ratio", ratio), ("archive", label), ("all-day", strict)]:
        recount(cases, hits, name)
    may = [row for row in cases if row[0][4:] == ("2008-05-04", "5978")]
    shared = set.union(*(r[-2] for r in may))
    for subset in (shared, may[0][-1] - shared):
        print("May 4 recordings", sorted({data[k][2] for k in subset}))
        print("May 4 keys", sorted(subset), "strict/ratio/archive",
              *(len(subset & hits) for hits in (strict, ratio, label)))
    print("minimum of first two gaps across shared calls (us)",
          min(min(data[k][3][:2]) for k in shared))


if __name__ == "__main__":
    main(Path(sys.argv[1]), list(map(Path, sys.argv[2:])))
