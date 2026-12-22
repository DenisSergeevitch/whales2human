"""Score entry time relative to the other role's projected beat."""

import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from math import cos, log2, sin, tau
from pathlib import Path
from statistics import mean

DAYS = {
    "sw106a": "2014-04-16", "sw114b": "2014-04-24", "sw119a": "2014-04-29",
    "sw061b": "2015-03-02", "sw078a": "2015-03-19", "sw085a": "2015-03-26",
    "sw090a": "2015-03-31",
}
SHA256 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"


@dataclass(frozen=True)
class Call:
    line: int
    role: int
    start: Decimal  # milliseconds
    gaps: tuple[Decimal, ...]


def ambiguous(call, calls):
    return any(c.role != call.role and abs(c.start - call.start) <= 1000
               and len(c.gaps) == len(call.gaps)
               and all(abs(x - y) <= 2 for x, y in zip(c.gaps, call.gaps)) for c in calls)


def checked_inputs(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Check release of {path.name}")


def csv_groups(path, kind, counts):
    groups = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for i, row in enumerate(csv.DictReader(stream), 2):
            if kind == "birth":
                rec = row["Recording"]
                role, start, n = int(row["SegmentWhale"]), row["TfS"], 40
            else:
                rec = row["REC"]
                if kind == "transfer" and row["Tag"] != "sw103a":
                    continue
                if kind == "dev" and rec[:6] not in DAYS:
                    continue
                role, start, n = int(row["Whale"]), row["TsTo"], int(row["nClicks"])
            gaps = [1000 * Decimal(row[f"ICI{k}"]) for k in range(1, n)]
            if kind != "dev":
                while gaps and not gaps[-1]:
                    gaps.pop()
                if any(g <= 0 for g in gaps):
                    counts["invalid rows"] += 1
                    continue
            groups[rec].append(Call(i, role, 1000 * Decimal(start), tuple(gaps)))
    yield from sorted(groups.items())


def sheets(folder, tag, hashes, counts):
    import xlrd

    for name in sorted(hashes):
        if not name.startswith("S04/" + tag):
            continue
        path = folder / Path(name).name
        checked_inputs(path, hashes[name])
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        if (path.stem in ("sw140b_Coda_27", "sw143a_Coda_8")
                or not set(sheet.col_values(1)[1:]) <= {0, 1}):
            print("Excluded", path.stem, sheet.nrows - 1, "rows")
            continue
        calls = []
        for i in range(1, sheet.nrows):
            row = sheet.row_values(i)
            times = [1000 * Decimal(str(x)) for x in row[4:] if x != ""]
            gaps = tuple(b - a for a, b in zip(times, times[1:]))
            if not times or any(g <= 0 for g in gaps):
                counts["invalid rows"] += 1
                continue
            calls.append(Call(i + 1, 1 if row[1] else 2, times[0], gaps))
        yield path.stem, calls


@dataclass(frozen=True)
class Entry:
    day: str
    rec: str
    lines: tuple[int, int, int]
    context: tuple[bool, bool, bool]
    period: float
    lag: float
    suspect: bool
    accurate: bool


def entries(rec, calls, counts, day):
    candidates = []
    for a in calls:
        if a.role == 1:
            continue
        if not a.gaps or not 40 <= a.gaps[0] <= 300:
            counts["gap"] += 1
            continue
        t = a.start + a.gaps[0]
        if any(c != a and a.start <= c.start <= t for c in calls):
            counts["competing onset"] += 1
            continue
        prev = next((b for b in reversed(calls) if b.role == 1 and b.start < a.start), None)
        if not prev or a.start - prev.start > 30000:
            counts["no recent B"] += 1
        elif prev.start + sum(prev.gaps) >= a.start:
            counts["unfinished B"] += 1
        else:
            candidates.append((t, a, prev))

    blocked_until = Decimal("-Infinity")
    for t, a, prev in sorted(candidates, key=lambda item: item[0]):
        if t < blocked_until:
            counts["lockout"] += 1
            continue
        blocked_until = t + 900
        period = a.gaps[0]
        busy = sum(a.start - 10000 <= c.start < a.start for c in calls) >= 3
        context = (t - prev.start <= 3000, busy, period <= 120)
        b = next((c for c in calls if c.role == 1 and t < c.start < t + 900), None)
        if b is None:
            counts["missing"] += 1
        elif b.start - t < 100:
            counts["early"] += 1
        elif sum(c.start == b.start for c in calls) > 1:
            counts["tie"] += 1
        else:
            counts["scored"] += 1
            group = (prev, a, b)
            yield Entry(day, rec, (prev.line, a.line, b.line), context, float(period), float(b.start - t),
                        any(ambiguous(c, calls) for c in group),
                        len(a.gaps) > 1 and 10 * abs(a.gaps[1] - period) <= period)


def histogram(train, context):
    pooled = Counter(int(e.lag // 100) for e in train)
    local = Counter(int(e.lag // 100) for e in train if e.context == context)
    return [(local[i] + 8 * (pooled[i] + 1) / (len(train) + 8)) / (local.total() + 8)
            for i in range(1, 9)]


def ratio(mass, lag, period, strength=0.25):
    """Updated / baseline density, normalized over the entire 800 ms window."""
    w = tau / period
    expected_cos = sum(p * (sin(w * (lo + 100)) - sin(w * lo)) / (100 * w)
                       for p, lo in zip(mass, range(100, 900, 100)))
    return (1 - strength * cos(w * lag)) / (1 - strength * expected_cos)


def forecasts(rows, training=None):
    for day in sorted({e.day for e in rows}):
        train = training if training is not None else [e for e in rows if e.day != day]
        test = [e for e in rows if e.day == day]
        models = {e.context: histogram(train, e.context) for e in test}
        for e in test:
            mass = models[e.context]
            base = mass[int(e.lag // 100) - 1] / 100  # per millisecond
            ratios = [ratio(mass, e.lag, e.period * scale, strength)
                      for scale, strength in ((1, .25), (.8, .25), (1.2, .25), (1, -.25))]
            yield e, base, ratios


def by_date(scores):
    grouped = defaultdict(list)
    for e, value in scores:
        grouped[e.day].append(value)
    return mean(mean(v) for v in grouped.values()) if grouped else float("nan")


def gain(results, index=0, mix=1):
    return by_date((e, log2(1 + mix * (r[index] - 1))) for e, _, r in results)


def summary(label, results):
    wins = sum(r[0] > 1 for _, _, r in results)
    losses = sum(r[0] < 1 for _, _, r in results)
    print(label, len(results), wins, losses,
          *(f"{gain(results, i):.6f}" for i in range(4)))


def collect(groups, counts, day=None):
    rows = []
    sizes = {}
    for rec, calls in groups:
        calls.sort(key=lambda c: c.start)
        rows.extend(entries(rec, calls, counts, day or DAYS[rec[:6]]))
        sizes.update({(rec, c.line): len(c.gaps) + 1 for c in calls})
    print("Non-1 starts", counts.total() - counts["invalid rows"], dict(counts))
    lines = {(e.rec, i) for e in rows for i in e.lines}
    print("REC groups", len({e.rec for e in rows}), "targets", len({(e.rec, e.lines[2]) for e in rows}),
          "distinct rows", len(lines), "click marks", sum(sizes[i] for i in lines))
    return rows


def report(rows, cases, training=None):
    results = list(forecasts(rows, training))
    if cases:
        print("REC priorB A B P_ms delay_ms baseline_per_ms updated_per_ms bits suspect accurate")
        for e, base, r in results:
            print(e.rec, *e.lines, e.period, e.lag, f"{base:.10f}", f"{base*r[0]:.10f}",
                  f"{log2(r[0]):.9f}", int(e.suspect), int(e.accurate))
    days = sorted({e.day for e in rows})
    print("Group N better worse gain_bits period_0.8 period_1.2 reversed")
    for day in days:
        subset = [v for v in results if v[0].day == day]
        summary(day, subset)
        if training is not None:
            largest = Counter(e.rec for e, _, _ in subset).most_common(1)[0][0]
            summary("Without_" + largest, [v for v in subset if v[0].rec != largest])
    summary("Primary" if training is None else "Transfer", results)
    summary("No_matches", [v for v in results if not v[0].suspect])
    summary("Accurate_third", [v for v in results if v[0].accurate])
    for day in days:
        smaller = forecasts([e for e in rows if e.day != day], training)
        print(f"Omit {day}: {gain(smaller):.6f}")
    if training is None:
        best = max(range(101), key=lambda k: gain(results, mix=k/100))
        print(f"In-sample best mixture {best}%: {gain(results, mix=best/100):.6f} bits")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dialogues", type=Path)
    parser.add_argument("--cases", action="store_true")
    parser.add_argument("--transfer", nargs=3, type=Path, metavar=("RETAGGED", "MAY_DIR", "BIRTH"))
    args = parser.parse_args()
    checked_inputs(args.dialogues, SHA256)
    counts = Counter()
    dev = collect(csv_groups(args.dialogues, "dev", counts), counts)
    report(dev, args.cases)
    if args.transfer:
        retagged, may, birth = args.transfer
        checks = Path(__file__).with_name("inputs.sha256").read_text(encoding="utf-8")
        hashes = {name: h for h, name in (s.split() for s in checks.splitlines() if s.strip())}
        checked_inputs(retagged, "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
        checked_inputs(birth, hashes["S05/Haifa_annotations.csv"])
        external = []
        for day, path, key in [("2016-04-12", retagged, "transfer"), ("2018-05-20", may, "sw140b"),
                               ("2018-05-23", may, "sw143a"), ("2023-07-08", birth, "birth")]:
            print(day, "inputs")
            counts = Counter()
            groups = (sheets(path, key, hashes, counts) if path == may
                      else csv_groups(path, key, counts))
            external.extend(collect(groups, counts, day))
        report(external, args.cases, dev)


if __name__ == "__main__":
    main()
