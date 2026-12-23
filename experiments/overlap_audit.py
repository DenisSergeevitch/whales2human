"""T-11. Check competing assignments on fixed pairs, then challenge selection."""
import argparse
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from hashlib import sha256
from itertools import accumulate
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import closing
import overlap as test

BIRTH = "20230708"
MS = test.MS


def check_workbook(root, data):
    """Second serialization of the same encounter. Round only the final sums."""
    import openpyxl

    path = root / "S05/41598_2025_27438_MOESM1_ESM.xlsx"
    if sha256(path.read_bytes()).hexdigest() != "b186685bc3d0eee0c188c21e47a23f57044bf6b973e6759e2e2777db8ddf4625":
        raise ValueError("Expected S05 supplementary workbook 1")
    book = openpyxl.load_workbook(path, read_only=True, data_only=True)
    expected = {j: (rec, role, ts) for (day, rec), calls in data.items() if day == BIRTH
                for j, (role, ts) in calls.items()}
    rows = book.worksheets[0].iter_rows(min_row=3, values_only=True)
    for j, row in zip(sorted(expected), rows, strict=True):
        sums = accumulate(Decimal(str(x)) for x in row[3:43])
        times = [round(t * 10**9) for t in sums]
        while len(times) > 1 and times[-1] == times[-2]:
            times.pop()
        if (row[0], row[1], times) != expected[j]:
            raise ValueError(f"Workbook differs at CSV row {j}")
    book.close()
    print("Workbook agrees on segment, label and times for", len(expected), "rows")


def nearby(calls, rec, decoys, details):
    """Greedy earliest feasible one-to-one matches of distinct times, ±2 ms."""
    flagged = set()
    series = sorted((sorted(set(ts)), i) for i, (_, ts) in calls.items())
    for n, (x, i) in enumerate(series):
        for m in range(n+1, len(series)):
            y, j = series[m]
            if y[0] > x[-1] + 202*MS:
                break
            for lag in range(-200, 201, 20):
                delta = lag*MS if i < j else -lag*MS
                a = b = hits = 0
                while a < len(x) and b < len(y):
                    d = y[b] - x[a] - delta
                    if abs(d) <= 2*MS:
                        hits += 1
                        a += 1
                        b += 1
                    elif d > 0:
                        a += 1
                    else:
                        b += 1
                decoys[lag] += hits >= 3
                if hits >= 3 and not lag:
                    flagged.update((i, j))
                    if details:
                        print("near", rec, i, j, hits, "of", len(x), len(y))
    return flagged


def inspect(rec, calls, counts, decoys, details):
    # A repeated slot in one row is not a second row credit.
    marks = defaultdict(set)
    vectors = defaultdict(list)
    for row, (_, ts) in calls.items():
        vectors[tuple(ts)].append(row)
        for t in ts:
            marks[t].add(row)
    shared = {j for rows in marks.values() if len(rows) > 1 for j in rows}
    counts.update(files=1, rows=len(calls), slots=sum(len(ts) for _, ts in calls.values()),
                  within_row=sum(map(len, marks.values())), distinct=len(marks),
                  shared_times=sum(len(rows) > 1 for rows in marks.values()),
                  shared_rows=len(shared), affected_files=int(bool(shared)))
    for rows in vectors.values():
        if len(rows) > 1:
            counts.update(duplicate_groups=1, surplus_rows=len(rows)-1)
            if details:
                print("identical", rec, *rows)

    # Orient each row pair by CSV order. Count distinct coincidences at each lag.
    for lag in range(-10, 11):
        hits = Counter((i, j) for t, rows in marks.items() for i in rows
                       for j in marks.get(t + lag*MS, ()) if i < j)
        decoys[lag].update(any_pair=len(hits), three=sum(n >= 3 for n in hits.values()))
        if lag:
            continue
        for (i, j), n in sorted(hits.items()):
            x, y = calls[i][1], calls[j][1]
            k = next((a for a, (s, t) in enumerate(zip(x, y)) if s != t), min(len(x), len(y)))
            if details:
                print("shared", rec, i, j, "marks", n, "prefix", k)
            if k < 3 or k == min(len(x), len(y)):
                continue
            counts["forks"] += 1
            a, b, now = x[k-3:k]
            p, q = b-a, now-b
            if min(p, q) < 30*MS or max(p, q) > 300*MS or 5*max(p, q) > 6*min(p, q):
                continue
            counts["regular_forks"] += 1
            if test.broken(p, q, x[k]-now) != test.broken(p, q, y[k]-now):
                counts["opposite"] += 1
                print("opposite", rec, i, j, "prefix", k, "shared", n,
                      "previous and alternative gaps ms", p/MS, q/MS, (x[k]-now)/MS, (y[k]-now)/MS)
    return shared, vectors


def match(day, rec, calls, totals, **options):
    windows = []
    results = list(test.compare(day, rec, calls, totals, False, matches=windows, **options))
    return {(rec, e.row, e.i+1, e.entrant, c.row): score
            for (e, c), score in zip(windows, results, strict=True)}


def completed(pairs):
    return {key: v for key, v in pairs.items() if isinstance(v[1], int) and isinstance(v[2], int)}


def summarize(label, pairs, original, details):
    full = completed(pairs)
    values = list(full.values())
    breaks = Counter((a, b) for _, a, b, *_ in values)
    print(label, "matched", len(pairs), "complete", len(full), "breaks",
          sum(v[1] for v in values), sum(v[2] for v in values),
          "discordant", breaks[1, 0], breaks[0, 1],
          "lost/added", len(original.keys()-full.keys()), len(full.keys()-original.keys()))
    if details:
        for key, (_, a, b, *_) in sorted(pairs.items()):
            print("pair", label, *key, a, b)


def audit(data, birth, details):
    counts, totals = Counter(), Counter()
    decoys = defaultdict(Counter)
    offsets = Counter()
    original, primary, strict, broad = {}, {}, {}, {}
    trials = defaultdict(dict)
    trial_totals = defaultdict(Counter)
    flagged, extra = set(), set()
    for (day, rec), calls in sorted(data.items()):
        if (day == BIRTH) != birth:
            continue
        shared, vectors = inspect(rec, calls, counts, decoys, details)
        near = nearby(calls, rec, offsets, details)
        counts["extra_rows"] += len(near-shared)
        pairs = match(day, rec, calls, totals)
        original.update(pairs)
        for key, score in pairs.items():
            _, b, k, a, c = key
            start, now = calls[a][1][0], calls[b][1][k-1]
            competitors = [(j, t-start) for j, (_, ts) in calls.items() if j != a
                           for t in ts if t <= now and abs(t-start) <= 2*MS]
            if competitors:
                print("ambiguous entry", *key, "row and offset ns", competitors)
                continue
            primary[key] = score
            if shared.isdisjoint((a, b, c)):
                strict[key] = score
                if near.isdisjoint((a, b, c)):
                    broad[key] = score
                elif details:
                    print("near in full row", *key, sorted(near.intersection((a, b, c))))
            elif details:
                print("shared in full row", *key, sorted(shared.intersection((a, b, c))))

        # Post-score diagnostics only. Keep original row order and labels.
        def rerun(name, retain, **options):
            subset = {j: calls[j] for j in calls if j in retain}
            trials[name].update(match(day, rec, subset, trial_totals[name], **options))

        rerun("shift", calls, shift=1000*MS)
        if birth:
            flagged.update(shared)
            extra.update(near-shared)
            rerun("first", {v[0] for v in vectors.values()})
            rerun("last", {v[-1] for v in vectors.values()})
            rerun("withhold", calls.keys()-shared)
            rerun("anonymous", calls, ignore_roles=True)
            rerun("anonymous-shift", calls, ignore_roles=True, shift=1000*MS)

    print("birth" if birth else "tagged", dict(counts))
    print("row pairs by offset ms (any, at least three)",
          {lag: (c["any_pair"], c["three"]) for lag, c in decoys.items()})
    print("at least three within 2 ms by offset ms", dict(sorted(offsets.items())))
    print("original selection", dict(totals))
    full = completed(original)
    for label, group in [("original", original), ("entry", primary),
                         ("strict", strict), ("broad", broad)]:
        summarize(label, group, full, details and label == "original")
    print("Entry screen including missing-outcome bounds")
    test.report(list(primary.values()))
    if birth:
        kept = completed(primary)
        for _, rec in sorted(key for key in data if key[0] == BIRTH):
            left = [v[1]-v[2] for k, v in kept.items() if k[0] != rec]
            print("omit", rec, "remaining", len(left), "excess", f"{sum(left)/len(left):+.6f}")
    for label, group in trials.items():
        print(label, "selection", dict(trial_totals[label]))
        summarize(label, group, full, details)
    return flagged, extra


def endings(path, data, shared, extra):
    # Use the original row order for nearest-neighbor ties.
    eligible = dict(closing.numbered_calls("birth", path))
    triggers = defaultdict(list)
    for (day, rec), calls in data.items():
        if day != BIRTH:
            continue
        for j, (_, ts) in calls.items():
            if j not in eligible:
                continue
            gaps = eligible[j][1]
            k = next((i+1 for i in range(7, len(gaps)) if gaps[i] >= .1), None)
            if k is not None:
                triggers[rec, ts[k], ts[-1]].append(j)
                if j in shared:
                    print("shared ending", rec, j, "trigger click", k+1,
                          "gap ms", (ts[k]-ts[k-1])/MS, "remaining", len(ts)-1-k)
    print("shared eligible", sorted(eligible.keys() & shared))
    print("shared forecasts", sorted(j for rows in triggers.values() for j in rows if j in shared))
    print("same trigger and end", [rows for rows in triggers.values() if len(rows) > 1])
    print("additional near eligible", sorted(eligible.keys() & extra))
    closing.score_calls("birth", eligible.values())
    closing.score_calls("withhold", (call for j, call in eligible.items() if j not in shared))
    broad = shared | extra
    closing.score_calls("broad", (call for j, call in eligible.items() if j not in broad))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--birth-only", action="store_true", help="Requires only the S05 CSV")
    parser.add_argument("--workbook", action="store_true", help="Also check S05 supplement 1")
    parser.add_argument("--details", action="store_true", help="Print shared rows and all matches")
    args = parser.parse_args()
    data = test.load(args.root, birth_only=args.birth_only)
    if args.workbook:
        check_workbook(args.root, data)
    if not args.birth_only:
        audit(data, False, args.details)
    shared, extra = audit(data, True, args.details)
    endings(args.root / "S05/Haifa_annotations.csv", data, shared, extra)
