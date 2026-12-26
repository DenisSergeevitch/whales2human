"""Replay the frozen third-click forecast on the pinned retagged and dialogue tables."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
import hashlib
import itertools
import math
import os
from pathlib import Path
import random
import re
from statistics import mean

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
import numpy as np

DIGESTS = (
    "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
)
VIEWS = {
    "2014-04-16": ("sw106a", "sw106b"),
    "2014-04-24": ("sw114b", "sw114a"),
    "2014-04-29": ("sw119b", "sw119a"),
    "2015-03-02": ("sw061b",),
    "2015-03-19": ("sw078a", "sw078b", "sw078c"),
    "2015-03-26": ("sw085a",),
    "2015-03-31": ("sw090b",),
    "2015-04-01": ("sw091a", "sw091b"),
    "2015-04-07": ("sw097a",),
    "2015-04-10": ("sw100a", "sw100b"),
    "2016-04-12": ("sw103a",),
    "2016-04-24": ("sw115b",),
    "2016-05-12": ("sw133a",),
    "2016-05-13": ("sw134a",),
}
QUIET = Decimal("1.500")
COLLISION = Decimal("0.002")
MIN_GAP = Decimal("0.020")


@dataclass(frozen=True)
class Mark:
    line: int
    date: str
    tag: str
    rec: str
    clicks: tuple
    role: int | None
    possible_b: bool
    kind: str

    @property
    def start(self):
        return self.clicks[0]


@dataclass
class Forecast:
    cue: Mark
    cutoff: Decimal
    base: tuple
    prefix: tuple
    past_b_prefix: tuple | None
    previous_a: float | None
    previous_b: float | None
    target: Mark | None = None
    target_prefix: tuple | None = None
    response: float | None = None
    reason: str = ""


def number(text):
    try:
        value = Decimal(text.strip())
        return value if value.is_finite() else None
    except (AttributeError, InvalidOperation):
        return None


def native_date(text):
    text = text.replace("מרץ", "03").replace("אפר", "04").replace("מאי", "05")
    match = re.fullmatch(r"(\d{2})-(\d{2})-(\d{4})", text.strip())
    if match:
        day, month, year = match.groups()
        return f"{year}-{month}-{day}"
    return None


def load(paths):
    for path, expected in zip(paths, DIGESTS):
        observed = hashlib.sha256(path.read_bytes()).hexdigest()
        if observed != expected:
            raise ValueError(f"Unexpected digest for {path.name}: {observed}")
    crosswalk = defaultdict(set)
    with paths[1].open(encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source):
            if re.fullmatch(r"sw061b00[234](?:_.*)?", row["REC"]):
                crosswalk[number(row["TsTo"])].add(row["REC"][:9])
    tags = {tag: date for date, views in VIEWS.items() for tag in views}
    streams = defaultdict(list)
    exclusions = Counter()
    broken = False
    with paths[0].open(encoding="utf-8-sig", newline="") as source:
        for line, row in enumerate(csv.DictReader(source), 2):
            tag = row["Tag"]
            if tag not in tags:
                exclusions["unselected tag"] += 1
                continue
            date = tags[tag]
            reported = native_date(row["Date"])
            if reported is not None and reported != date:
                exclusions["contradictory native date"] += 1
                continue
            if reported is None:
                exclusions["no parsed native date"] += 1
            start = number(row["TsTo"])
            if start is None:
                exclusions["no onset"] += 1
                continue
            rec = row["REC"]
            if tag == "sw061b" and rec == "sw061b00":
                candidates = crosswalk[start]
                if len(candidates) != 1:
                    exclusions["merged REC unmatched" if not candidates else "merged REC ambiguous"] += 1
                    broken = True
                    continue
                rec = next(iter(candidates))
                exclusions["merged REC reassigned"] += 1
            if not rec:
                exclusions["no REC"] += 1
                continue
            role = number(row["Whale"])
            focal = number(row["Focal"])
            assigned = None
            if role == focal == 1:
                assigned = 1
            elif focal == 0 and role is not None and role > 1 and role == int(role):
                assigned = int(role)
            possible_b = focal not in (0, 1) or focal == 1 or role == 1
            clicks = [start]
            for gap in range(1, 41):
                step = number(row[f"ICI{gap}"])
                if step is None or not 0 < step <= QUIET:
                    break
                clicks.append(clicks[-1] + step)
            mark = Mark(line, date, tag, rec, tuple(clicks), assigned, possible_b, row["guy_coda_type"].strip())
            streams[date, tag, rec].append(mark)
    if broken:
        for key in list(streams):
            if key[1] == "sw061b" and key[2] in {"sw061b002", "sw061b003", "sw061b004"}:
                exclusions["merged REC quarantined"] += len(streams.pop(key))
    return streams, exclusions


class Section:
    def __init__(self, marks):
        self.marks = sorted(marks, key=lambda mark: (mark.start, mark.line))
        self.starts = [mark.start for mark in self.marks]
        self.boundaries = [mark for mark in self.marks if mark.possible_b]
        self.boundary_times = [mark.start for mark in self.boundaries]
        self.clock = sorted((click, mark.line) for mark in self.marks for click in mark.clicks)
        self.click_times = [click for click, _ in self.clock]

    def conflict(self, mark, positions, cutoff, strict=False):
        end = bisect_left(self.click_times, cutoff) if strict else bisect_right(self.click_times, cutoff)
        for index in positions:
            click = mark.clicks[index]
            begin = bisect_left(self.click_times, click - COLLISION)
            stop = min(end, bisect_right(self.click_times, click + COLLISION))
            if any(self.clock[i][1] != mark.line for i in range(begin, stop)):
                return True
        return False

    def prefix(self, mark, cutoff, strict=False):
        if len(mark.clicks) < 3:
            return None
        reached = mark.clicks[2] < cutoff if strict else mark.clicks[2] <= cutoff
        if not reached or self.conflict(mark, range(3), cutoff, strict):
            return None
        return gap_pair(mark, 0)

    def history(self, cue):
        end = cue.start
        begin = bisect_left(self.starts, end - 60)
        stop = bisect_left(self.starts, end)
        past_a, past_b, past_prefix = [], [], None
        for row in reversed(self.marks[begin:stop]):
            if row.role not in (1, cue.role):
                continue
            observed = bisect_left(row.clicks, end)
            if end - row.clicks[observed - 1] <= QUIET:
                continue
            if row.role == 1:
                if past_prefix is None:
                    past_prefix = self.prefix(row, end, strict=True)
                if len(past_b) < 2 and observed >= 5 and not self.conflict(row, range(2, 5), end, strict=True):
                    pair = gap_pair(row, 2)
                    if pair is not None:
                        past_b.append(pair[1] - pair[0])
            elif len(past_a) < 2:
                pair = self.prefix(row, end, strict=True)
                if pair is not None:
                    past_a.append(pair[1] - pair[0])
            if past_prefix is not None and len(past_a) == len(past_b) == 2:
                break
        return past_a, past_b, past_prefix

    def issue(self):
        counts = Counter()
        issued = []
        used = set()
        landmarks = sorted((mark.clicks[2], mark.line, mark) for mark in self.marks
                           if mark.role is not None and mark.role > 1 and len(mark.clicks) >= 3)
        counts["A missing third click"] = sum(
            mark.role is not None and mark.role > 1 and len(mark.clicks) < 3 for mark in self.marks
        )
        for time, tied in itertools.groupby(landmarks, key=lambda entry: entry[0]):
            candidates = []
            for _, _, cue in tied:
                at = bisect_right(self.boundary_times, time) - 1
                counts["third-click landmarks"] += 1
                if at < 0:
                    counts["no B anchor"] += 1
                    continue
                anchor = self.boundaries[at]
                if (anchor.role != 1 or anchor.start == time or
                        (at and self.boundaries[at - 1].start == anchor.start)):
                    counts["focal boundary ambiguous or tied"] += 1
                    continue
                if anchor.line in used:
                    counts["later landmark suppressed"] += 1
                    continue
                if not anchor.start < cue.start or time - anchor.start > 30:
                    counts["anchor age or start order"] += 1
                    continue
                observed = bisect_left(anchor.clicks, cue.start)
                if (observed < 2 or anchor.clicks[1] - anchor.start < MIN_GAP or
                        cue.start - anchor.clicks[observed - 1] <= QUIET or
                        self.conflict(anchor, range(2), cue.start, strict=True)):
                    counts["anchor not confirmed"] += 1
                    continue
                prefix = self.prefix(cue, time)
                if prefix is None:
                    counts["cue prefix conflict or gap"] += 1
                    continue
                candidates.append((anchor, cue, prefix))
            if len(candidates) > 1:
                counts["eligible landmarks tied"] += len(candidates)
            if len(candidates) != 1:
                continue
            anchor, cue, prefix = candidates[0]
            used.add(anchor.line)
            past_a, past_b, past_prefix = self.history(cue)
            activity = bisect_left(self.starts, time) - bisect_left(self.starts, time - 10)
            base = (mean(prefix), abs(prefix[1] - prefix[0]), math.log1p(float(time - anchor.start)),
                    activity, *history_terms(past_a), *history_terms(past_b))
            forecast = Forecast(cue, time, base, prefix, past_prefix,
                                past_a[0] if past_a else None, past_b[0] if past_b else None)
            counts["issued"] += 1
            issued.append(forecast)
        return issued, counts

    def link(self, forecast):
        deadline = forecast.cutoff + 20
        i = bisect_right(self.boundary_times, forecast.cutoff)
        if i == len(self.boundaries) or self.boundaries[i].start > deadline:
            forecast.reason = ("no onset, edge" if self.click_times[-1] < deadline else "no onset, marked span")
            return
        target = self.boundaries[i]
        forecast.target = target
        if target.role != 1 or (i + 1 < len(self.boundaries) and self.boundary_times[i + 1] == target.start):
            forecast.reason = "ambiguous target onset"
        elif len(target.clicks) < 5:
            forecast.reason = "fifth click unavailable"
        else:
            pair = gap_pair(target, 2)
            if pair is None or self.conflict(target, range(5), target.clicks[4]):
                forecast.reason = "target gap or conflict"
            else:
                forecast.reason = "scored"
                forecast.response = pair[1] - pair[0]
                forecast.target_prefix = self.prefix(target, target.clicks[4])


def history_terms(contours):
    return (contours[0] if contours else 0, not contours,
            contours[0] - contours[1] if len(contours) == 2 else 0, len(contours) < 2)


def gap_pair(mark, first):
    gaps = [mark.clicks[i + 1] - mark.clicks[i] for i in range(first, first + 2)]
    if all(MIN_GAP <= gap <= QUIET for gap in gaps):
        return tuple(math.log(float(gap)) for gap in gaps)
    return None


def collect(streams, alternate=False):
    forecasts, counts = [], {date: Counter() for date in VIEWS}
    for (date, tag, _), marks in sorted(streams.items()):
        if tag != VIEWS[date][alternate and len(VIEWS[date]) > 1]:
            continue
        section = Section(marks)
        cases, reasons = section.issue()
        counts[date].update(reasons)
        for forecast in cases:
            section.link(forecast)
            counts[date][forecast.reason] += 1
        forecasts.extend(cases)
    return forecasts, counts


class Reference:
    def __init__(self, rows):
        self.rows = sorted((row for row in rows if row.cue.kind and row.target.kind), key=row_key)
        self.mean = mean(row.response for row in self.rows) if self.rows else 0
        self.a = self.table(False)
        self.b = self.table(True)
        self.oracle = {}
        groups = defaultdict(list)
        for row in self.rows:
            groups[row.cue.kind, row.target.kind].append(row.response)
        for key, values in groups.items():
            self.oracle[key] = mean(values)

    def table(self, focal):
        rows = [row for row in self.rows if not focal or row.target_prefix is not None]
        prefixes = [row.target_prefix if focal else row.prefix for row in rows]
        groups = defaultdict(list)
        for row in rows:
            groups[row.target.kind if focal else row.cue.kind].append(row.response)
        means = {key: mean(values) for key, values in groups.items()}
        types = [row.target.kind if focal else row.cue.kind for row in rows]
        return np.asarray(prefixes), np.asarray([means[kind] for kind in types])

    def estimate(self, prefix, table):
        positions, values = table
        if prefix is None or not len(positions):
            return self.mean, 1
        order = np.argsort(np.sum((positions - prefix) ** 2, axis=1), kind="stable")[:16]
        return float(np.mean(values[order])), 0


def row_key(row):
    return row.cue.date, row.cue.rec, row.cue.line


def features(row, reference, oracle=False):
    base = (*row.base, *reference.estimate(row.prefix, reference.a),
            *reference.estimate(row.past_b_prefix, reference.b))
    if oracle:
        base = (*base, reference.oracle.get((row.cue.kind, row.target.kind), reference.mean))
    return base


def ridge(train, target, test):
    x, y, test = np.asarray(train, float), np.asarray(target, float), np.asarray(test, float)
    center, scale = x.mean(axis=0), x.std(axis=0)
    span = np.ptp(x, axis=0) > 0
    scale[~span] = 1
    x = (x - center) / scale
    test = (test - center) / scale
    x[:, ~span] = 0
    test[:, ~span] = 0
    offset = y.mean()
    beta = np.linalg.solve(x.T @ x + np.eye(x.shape[1]), x.T @ (y - offset))
    return offset + test @ beta, float(beta[-1]), float(beta[-1] / scale[-1]) if span[-1] else 0


def sign_feature(row):
    return row.prefix[1] - row.prefix[0]


def stale_feature(row):
    return math.copysign(abs(sign_feature(row)), row.previous_a)


def fit(rows, oracle=False, stale=False):
    dates = sorted({row.cue.date for row in rows})
    by_date = {date: [row for row in rows if row.cue.date == date] for date in dates}
    references = {}

    def reference(excluded):
        key = frozenset(excluded)
        if key not in references:
            references[key] = Reference([row for row in rows if row.cue.date not in key])
        return references[key]

    results = {}
    for date in dates if len(dates) >= 2 else []:
        train = [row for row in rows if row.cue.date != date]
        test = by_date[date]
        test_reference = reference((date,))
        x_train = [features(row, reference((date, row.cue.date)), oracle) for row in train]
        x_test = [features(row, test_reference, oracle) for row in test]
        y_train = [row.response for row in train]
        no_cue, _, _ = ridge(x_train, y_train, x_test)
        fresh, beta, raw_beta = ridge([(*x, sign_feature(row)) for x, row in zip(x_train, train)],
                                     y_train, [(*x, sign_feature(row)) for x, row in zip(x_test, test)])
        old = None
        if stale:
            old, _, _ = ridge([(*x, stale_feature(row)) for x, row in zip(x_train, train)],
                              y_train, [(*x, stale_feature(row)) for x, row in zip(x_test, test)])
        supported = [(row.cue.kind, row.target.kind) in test_reference.oracle for row in test]
        results[date] = (test, no_cue, fresh, beta, raw_beta, old, supported)
    return results


def summarize(results, mode="all"):
    table = {}
    for date, (rows, base, fresh, beta, _, stale, supported) in results.items():
        ids = []
        for i, row in enumerate(rows):
            if (mode == "all" or
                    (mode == "known type pair" and supported[i]) or
                    (mode == "100 ms" and row.target.start - row.cutoff >= Decimal("0.100")) or
                    (mode == "A finished" and row.cue.clicks[-1] < row.target.start)):
                ids.append(i)
        if not ids:
            continue
        base_mse = mean((rows[i].response - base[i]) ** 2 for i in ids)
        fresh_mse = mean((rows[i].response - fresh[i]) ** 2 for i in ids)
        stale_mse = mean((rows[i].response - stale[i]) ** 2 for i in ids) if stale is not None else None
        table[date] = (len(ids), base_mse, fresh_mse, beta, stale_mse)
    return table


def print_summary(label, table):
    if not table:
        print(label, "unscored")
        return
    base, fresh = (mean(values[i] for values in table.values()) for i in (1, 2))
    old = (f", stale={mean(values[4] for values in table.values()):.9f}"
           if next(iter(table.values()))[4] is not None else "")
    print(f"{label}: n={sum(values[0] for values in table.values())}, dates={len(table)}, "
          f"base={base:.9f}, fresh={fresh:.9f}, gain={base - fresh:+.9f}{old}")


def bootstrap(table):
    deltas = [entry[1] - entry[2] for entry in table.values()]
    rng = random.Random(47)
    draws = sorted(mean(rng.choices(deltas, k=len(deltas))) for _ in range(5000))
    print(f"date bootstrap 95%: [{draws[125]:+.9f}, {draws[4874]:+.9f}]")


def rotate(results, table):
    rng = random.Random(47)
    blocks = []
    shifts = {}
    for date, (rows, _, _, _, _, _, _) in results.items():
        groups = defaultdict(list)
        for i, row in enumerate(rows):
            groups[row.cue.rec, row.cue.role].append(i)
        for indices in groups.values():
            if len(indices) > 1:
                blocks.append((date, sorted(indices, key=lambda i: (rows[i].cutoff, rows[i].cue.line))))
        shifts[date] = np.array([sign_feature(row) for row in rows])
    movable = sum(len(indices) for _, indices in blocks)
    observed = mean(values[1] - values[2] for values in table.values())
    null = []
    for _ in range(499):
        permuted = {date: cue.copy() for date, cue in shifts.items()}
        for date, indices in blocks:
            signs = np.sign(shifts[date][indices])
            permuted[date][indices] = np.abs(shifts[date][indices]) * np.roll(signs, rng.randrange(1, len(indices)))
        rotation = []
        for date, (rows, base, fresh, _, scaled_beta, _, _) in results.items():
            outcome = np.array([row.response for row in rows])
            new = fresh + scaled_beta * (permuted[date] - shifts[date])
            rotation.append(np.mean((outcome - base) ** 2 - (outcome - new) ** 2))
        null.append(mean(rotation))
    p = (1 + sum(value >= observed - 1e-13 for value in null)) / (1 + len(null))
    print(f"rotation: movable={movable}, p={p:.3f}")


def leakage_check(streams, forecasts):
    for row in forecasts:
        section = streams[row.cue.date, row.cue.tag, row.cue.rec]
        clipped = [Mark(mark.line, mark.date, mark.tag, mark.rec,
                        tuple(click for click in mark.clicks if click <= row.cutoff),
                        mark.role, mark.possible_b, "") for mark in section if mark.start <= row.cutoff]
        earlier, _ = Section(clipped).issue()
        candidates = [case for case in earlier if case.cue.line == row.cue.line]
        if len(candidates) != 1 or candidates[0].base != row.base or candidates[0].prefix != row.prefix:
            raise AssertionError(f"Cutoff feature mismatch on row {row.cue.line}")
        if candidates[0].past_b_prefix != row.past_b_prefix:
            raise AssertionError(f"Cutoff repertoire inputs differ on row {row.cue.line}")
        clipped.append(Mark(-1, row.cue.date, row.cue.tag, row.cue.rec, (row.cutoff,), 1, True, ""))
        tied, _ = Section(clipped).issue()
        if any(case.cue.line == row.cue.line for case in tied):
            raise AssertionError(f"Focal onset at cutoff must reject row {row.cue.line}")
    print(f"cutoff truncation, label removal and focal-at-cutoff: {len(forecasts)} forecasts checked")


def save_cases(path, forecasts, results):
    errors = {row.cue.line: (float(base[i]), float(fresh[i]))
              for rows, base, fresh, *_ in results.values() for i, row in enumerate(rows)}
    with path.open("w", newline="", encoding="utf-8") as output:
        writer = csv.writer(output)
        writer.writerow(("date", "tag", "rec", "cue_line", "cutoff", "target_line", "reason",
                         "y", "baseline_pred", "fresh_pred", "squared_error_rose"))
        for row in forecasts:
            base, fresh = errors.get(row.cue.line, (None, None))
            miss = (abs(row.response - fresh) > abs(row.response - base)) if base is not None else ""
            writer.writerow((row.cue.date, row.cue.tag, row.cue.rec, row.cue.line, row.cutoff,
                             row.target.line if row.target else "", row.reason, row.response, base, fresh, miss))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("retag", type=Path)
    parser.add_argument("dialogues", type=Path)
    parser.add_argument("--cases", type=Path, help="optional private CSV of all issued forecasts")
    args = parser.parse_args()
    streams, exclusions = load((args.retag, args.dialogues))
    forecasts, counts = collect(streams)
    print("source audit:", dict(sorted(exclusions.items())))
    for date, counter in counts.items():
        print(date, dict(sorted(counter.items())))
    all_counts = sum(counts.values(), Counter())
    print("total:", dict(sorted(all_counts.items())))
    leakage_check(streams, forecasts)
    observed = [row for row in forecasts if row.response is not None]
    results = fit(observed)
    table = summarize(results)
    for date, (n, base, fresh, beta, _) in table.items():
        print(f"{date}: n={n}, base={base:.9f}, fresh={fresh:.9f}, beta={beta:+.9f}")
    print_summary("primary", table)
    if table:
        bootstrap(table)
        rotate(results, table)
        largest = min(table, key=lambda date: (-table[date][0], date))
        print_summary(f"delete and refit without {largest}",
                      summarize(fit([row for row in observed if row.cue.date != largest])))
        for mode in ("100 ms", "A finished"):
            print_summary(mode, summarize(results, mode))
        margins = sorted(float(row.target.start - row.cutoff) for row in observed)
        print(f"scored onset margins s: min={margins[0]:.6f}, median={np.median(margins):.6f}, max={margins[-1]:.6f}")
    historical = [row for row in observed if row.previous_b is not None]
    persistence = []
    for date in results:
        rows, base, fresh, *_ = results[date]
        subset = [(row, b, f) for row, b, f in zip(rows, base, fresh) if row.previous_b is not None]
        if subset:
            persistence.append([mean((row.response - pred) ** 2 for row, b, f in subset
                                     for pred in [(row.previous_b, b, f)[i]]) for i in range(3)])
    if persistence:
        print(f"persistence: n={len(historical)}, dates={len(persistence)}, repeat/base/fresh="
              f"{[round(mean(values), 9) for values in zip(*persistence)]}")
    comparable = [row for row in observed if row.previous_a and sign_feature(row)]
    fresh_stale = summarize(fit(comparable, stale=True))
    print_summary("fresh versus stale", fresh_stale)
    typed = [row for row in observed if row.cue.kind and row.target.kind]
    oracle = fit(typed, oracle=True)
    supported_lines = {row.cue.line for rows, *_, support in oracle.values()
                       for row, include in zip(rows, support) if include}
    without = fit(typed)
    for date, (*_, support) in without.items():
        support[:] = [row.cue.line in supported_lines for row in without[date][0]]
    print_summary("typed same cases, prefix baseline", summarize(without, "known type pair"))
    print_summary("typed same cases, completed-type oracle", summarize(oracle, "known type pair"))
    alternate, _ = collect(streams, alternate=True)
    print(f"alternate issued: {len(alternate)}")
    print_summary("alternate views", summarize(fit([row for row in alternate if row.response is not None])))
    if args.cases:
        save_cases(args.cases, forecasts, results)


if __name__ == "__main__":
    main()
