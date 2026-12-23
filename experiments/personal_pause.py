"""T-1268: score a fixed short-pause flag after both roles' recent pace."""

import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
import hashlib
import math
from pathlib import Path
import random
import runpy
from statistics import mean, median


DIGEST = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
VIEW = runpy.run_path(str(Path(__file__).with_name("reply_shortening.py")))
SOLVE = runpy.run_path(str(Path(__file__).with_name("role_clocks.py")))["solve"]
MS10 = 10_000_000
SECOND = 1_000_000_000
SHORT = 2_500_000_000


@dataclass(frozen=True)
class Mark:
    line: int
    on: int
    end: int | None
    role: int
    count: int


@dataclass(frozen=True)
class Event:
    date: str
    rec: str
    line: int
    other: bool
    switch: bool
    gap: int
    prior_gap: int
    features: tuple

    def design(self, model):
        if model == "history":
            return self.features
        value = self.gap if model == "actual" else self.prior_gap
        return (*self.features, float(value < SHORT))


def ns(value):
    number = float(value)
    return round(number * SECOND)


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("S01 dialogue SHA-256 mismatch")
    records = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for line, raw in enumerate(csv.DictReader(stream), 2):
            rec = raw["REC"]
            if VIEW["date"](rec) not in VIEW["DEVELOPMENT"]:
                continue
            on = ns(raw["TsTo"])
            try:
                role, count = int(raw["Whale"]), int(raw["nClicks"])
                gaps = [ns(raw[f"ICI{i}"]) for i in range(1, count)]
                if role < 1 or count < 2 or any(gap <= 0 for gap in gaps):
                    raise ValueError("invalid role, count or interval")
                mark = Mark(line, on, on + sum(gaps), role, count)
            except (ValueError, OverflowError, KeyError):
                mark = Mark(line, on, None, 0, 0)
            records[rec].append(mark)
    return {rec: sorted(rows, key=lambda row: row.on) for rec, rows in records.items()}


def choose_view(records):
    # The published onset aligner expects seconds, not integer nanoseconds.
    anchor = {
        rec: [VIEW["Coda"](m.on / SECOND, 0, "", 0, 0) for m in rows]
        for rec, rows in records.items()
    }
    chosen, links = VIEW["one_view"](anchor)
    return {rec: records[rec] for rec in chosen}, links


def features(start, previous, by_role, intervals, shared):
    a = previous[-1]
    b_role = next(role for role in by_role if role != a.role)
    b = by_role[b_role]
    if len(by_role) != 2 or not intervals[a.role] or not intervals[b_role]:
        return None
    gap = start - a.end
    if gap < MS10:
        return None
    elapsed_a = gap / SECOND
    elapsed_b = (start - b.end) / SECOND
    pace_a = median(intervals[a.role][-3:]) / SECOND
    pace_b = median(intervals[b_role][-3:]) / SECOND
    repeat2 = float(previous[-2].role == a.role)
    repeat3 = repeat2 * float(previous[-3].role == a.role)
    x = (
        math.log(a.count),
        math.log((a.end - a.on) / SECOND),
        repeat2,
        repeat3,
        math.log1p(shared[-1] / SECOND),
        math.log1p(median(shared[-3:]) / SECOND),
        math.log1p(elapsed_a),
        math.exp(-elapsed_a),
        math.log1p(elapsed_b),
        math.exp(-elapsed_b),
        math.log1p(elapsed_a / pace_a),
        math.log1p(elapsed_b / pace_b),
        math.log1p(pace_a),
        math.log1p(pace_b),
    )
    return x, a.role, b_role


def record_events(rec, rows, gates):
    previous, by_role, intervals, shared = [], {}, defaultdict(list), []
    date = VIEW["date"](rec)
    for i, current in enumerate(rows):
        close_previous = i > 0 and current.on - rows[i - 1].on <= MS10
        close_next = i + 1 < len(rows) and rows[i + 1].on - current.on <= MS10
        invalid = current.end is None
        long_gap = previous and current.on - previous[-1].on > 10 * SECOND
        overlap = previous and previous[-1].end > current.on
        if invalid or close_previous or close_next or long_gap or overlap:
            previous, by_role, intervals, shared = [], {}, defaultdict(list), []
        if invalid or close_previous or close_next:
            gates["invalid" if invalid else "tie"] += 1
            continue

        if len(by_role) != 2 or any(not intervals[role] for role in by_role):
            key = "after overlap" if overlap else "after long gap" if long_gap else "role/history support"
            gates[key] += 1
        else:
            result = features(current.on, previous, by_role, intervals, shared)
            if result is None:
                gates["10 ms end guard"] += 1
            else:
                x, a_role, b_role = result
                gates["eligible"] += 1
                yield Event(
                    date, rec, current.line, current.role not in (a_role, b_role),
                    current.role != a_role, current.on - previous[-1].end, shared[-1], x,
                )
        prior = by_role.get(current.role)
        if prior is not None and current.on > prior.end:
            intervals[current.role].append(current.on - prior.end)
        if previous:
            shared.append(current.on - previous[-1].end)
        previous.append(current)
        by_role[current.role] = current


def events(records):
    gates = Counter()
    sample = [event for rec, rows in sorted(records.items()) for event in record_events(rec, rows, gates)]
    return sample, gates


def fit(train, model):
    count = Counter(event.date for event in train)
    weights = [1 / (len(count) * count[event.date]) for event in train]
    raw = [event.design(model) for event in train]
    columns = list(zip(*raw))
    centers = [sum(w * x for w, x in zip(weights, col)) for col in columns]
    scales = [
        math.sqrt(sum(w * (x - center) ** 2 for w, x in zip(weights, col))) or 1.0
        for col, center in zip(columns, centers)
    ]
    vectors = [(1.0, *((x - c) / s for x, c, s in zip(row, centers, scales))) for row in raw]
    size = len(centers) + 1
    lhs = [
        [
            sum(w * v[i] * v[j] for w, v in zip(weights, vectors)) + (0.05 if i == j and i else 0)
            for j in range(size)
        ]
        for i in range(size)
    ]
    rhs = [sum(w * v[i] * e.switch for w, v, e in zip(weights, vectors, train)) for i in range(size)]
    return centers, scales, SOLVE(lhs, rhs)


def predict(event, model, fitted):
    centers, scales, beta = fitted
    score = beta[0] + sum(
        b * (x - c) / s
        for b, x, c, s in zip(beta[1:], event.design(model), centers, scales)
    )
    return min(1.0, max(0.0, score))


def score(sample):
    models = ("history", "actual", "past")
    by_date = defaultdict(list)
    for event in sample:
        by_date[event.date].append(event)
    losses, slopes, predictions = {}, {}, []
    if len(by_date) < 2:
        return losses, slopes, predictions
    for date, test in sorted(by_date.items()):
        train = [event for event in sample if event.date != date]
        fits = [fit(train, model) for model in models]
        local = []
        for event in test:
            probabilities = tuple(predict(event, model, fitted) for model, fitted in zip(models, fits))
            local.append((event, probabilities))
        predictions.extend(local)
        losses[date] = tuple(
            mean((event.switch - p[i]) ** 2 for event, p in local) for i in range(len(models))
        )
        slopes[date] = fits[1][2][-1]
    return losses, slopes, predictions


def describe(name, sample):
    counts = Counter((e.date, e.gap < SHORT, e.switch) for e in sample)
    groups = Counter(e.date for e in sample)
    losses, slopes, preds = score(sample)
    print(f"\n{name}: {len(sample)} starts; {len(groups)} dates; {sum(e.other for e in sample)} third roles")
    print("date starts short-repeat short-switch long-repeat long-switch history cutoff past slope")
    for date, count in sorted(groups.items()):
        cells = [counts[date, is_short, switched] for is_short in (True, False) for switched in (False, True)]
        values = " ".join(f"{x:.8f}" for x in (*losses[date], slopes[date])) if date in losses else "NA"
        print(date, count, *cells, values)
    if not losses:
        return None, preds
    means = tuple(map(mean, zip(*losses.values())))
    gains = [base - short for base, short, _ in losses.values()]
    rng = random.Random(1268)
    draws = sorted(mean(rng.choices(gains, k=len(gains))) for _ in range(10000))
    deletions = [mean(gains[:i] + gains[i + 1:]) for i in range(len(gains))]
    result = {
        "gain": means[0] - means[1],
        "past gain": means[0] - means[2],
        "dates improved": sum(gain > 0 for gain in gains),
        "positive slopes": sum(slope > 0 for slope in slopes.values()),
    }
    print("loss means", *(f"{v:.8f}" for v in means))
    print(result)
    print(f"95% descriptive bootstrap [{draws[250]:+.8f}, {draws[9749]:+.8f}]")
    print(f"delete saved date score [{min(deletions):+.8f}, {max(deletions):+.8f}]")
    return result, preds


def write_misses(path, predictions):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("date", "REC", "source_line", "outcome", "third", "history", "cutoff", "past"))
        for event, probabilities in predictions:
            if any((p >= 0.5) != event.switch for p in probabilities):
                writer.writerow((event.date, event.rec, event.line, int(event.switch), int(event.other), *probabilities))


def self_test():
    starts = (0, 2, 4, 6, 8, 10)
    roles = (1, 2, 1, 2, 1, 2)
    rows = [Mark(i + 2, s * SECOND, s * SECOND + SECOND // 2, role, 4)
            for i, (s, role) in enumerate(zip(starts, roles))]
    rec = "sw106a001"
    original = list(record_events(rec, rows, Counter()))[0]
    changed = rows[:4] + [Mark(6, 8 * SECOND, 8 * SECOND + SECOND // 3, 2, 8)]
    altered = list(record_events(rec, changed, Counter()))[0]
    assert original.line == altered.line == 6 and original.switch != altered.switch
    assert original.design("actual") == altered.design("actual")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--misses", type=Path)
    parser.add_argument("--lines", type=Path)
    args = parser.parse_args()
    self_test()
    raw = read(args.input)
    selected, links = choose_view(raw)
    main_sample, gates = events(selected)
    print(f"development rows {sum(map(len, raw.values()))}; RECs {len(raw)}; links {len(links)}; kept {len(selected)}")
    print("primary gate counts", dict(sorted(gates.items())))
    if args.lines:
        args.lines.write_text("".join(f"{line}\n" for line in sorted(e.line for e in main_sample)),
                              encoding="utf-8", newline="\n")
    result, preds = describe("one view per exchange", main_sample)
    if not main_sample:
        print("inconclusive: no starts with two-role history")
        return
    largest = Counter(event.date for event in main_sample).most_common(1)[0][0]
    removed, _ = describe(f"omit and refit {largest}", [e for e in main_sample if e.date != largest])
    strict, strict_gates = events(VIEW["one_tag_per_date"](raw))
    print("one tag gate counts", dict(sorted(strict_gates.items())))
    describe("one tag per date", strict)
    describe("2.0 to 4.1 s", [e for e in main_sample if 2 * SECOND <= e.gap <= 4_100_000_000])
    n_dates = len({event.date for event in main_sample})
    n_switch = sum(e.switch for e in main_sample)
    if n_dates < 4 or len(main_sample) < 100 or min(n_switch, len(main_sample) - n_switch) < 20:
        print("verdict: inconclusive; coverage floor missed")
    elif (result["gain"] >= .005
          and result["past gain"] < result["gain"]
          and result["dates improved"] > n_dates / 2
          and result["positive slopes"] > n_dates / 2
          and removed["gain"] > 0):
        print("verdict: supported on reused annotations")
    else:
        print("verdict: failed the prespecified comparison")
    if args.misses:
        write_misses(args.misses, preds)


if __name__ == "__main__":
    main()
