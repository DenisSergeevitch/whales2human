"""Replay the frozen S19A first-pulse departure test or its Bout sensitivity."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass, replace
from decimal import Decimal, InvalidOperation
import hashlib
from itertools import accumulate
import json
from math import isfinite, log, sqrt
from pathlib import Path
import random
from statistics import mean, median

NS = 10**9
HASH = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DAYS = {
    "2014-04-16": ("106a", "106b"), "2014-04-24": ("114a", "114b"),
    "2014-04-29": ("119a", "119b"), "2015-03-02": ("061b",),
    "2015-03-19": ("078a", "078b", "078c"), "2015-03-26": ("085a",),
    "2015-03-31": ("090a", "090b"), "2015-04-01": ("091a", "091b"),
    "2015-04-07": ("097a",), "2015-04-10": ("100a", "100b"),
    "2016-04-12": ("103a",), "2016-04-24": ("115b",),
    "2016-05-12": ("133a", "133b"), "2016-05-13": ("134a",),
}
CUT = {"061b": 26830, "078a": 35600, "085a": 34260, "090b": 32485,
       "106a": 30655, "106b": 32175, "114b": 23390,
       "119a": 33470, "119b": 31620}


@dataclass(frozen=True)
class Row:
    line: int
    tag: str
    rec: str
    bout: str
    starts: tuple
    end: int | None
    role: int
    focal: float
    ipi: Decimal | None

    @property
    def t(self):
        return self.starts[0]

    @property
    def wearer_mark(self):
        return self.role == 1 or self.focal == 1

    @property
    def valid(self):
        return (self.role == 1 and self.focal == 1
                or self.role > 1 and self.focal == 0)


@dataclass(frozen=True)
class Case:
    cue: Row
    day: str
    features: tuple
    target: Row
    wait: float
    alias: bool
    strict_flags: tuple
    reference_lines: tuple

    @property
    def y(self):
        return log(self.wait + .1)


def number(value):
    try:
        return float(value)
    except (ValueError, TypeError):
        return float("nan")


def ns(value):
    try:
        return round(Decimal(value) * NS)
    except (InvalidOperation, ValueError, OverflowError):
        return None


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != HASH:
        raise ValueError("S19A checksum mismatch")
    tags = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as handle:
        for line, raw in enumerate(csv.DictReader(handle), 2):
            tag, rec, t = raw["Tag"].removeprefix("sw"), raw["REC"], ns(raw["TsTo"])
            if not tag or not rec or t is None:
                raise ValueError(f"Missing clock key at row {line}")
            count = int(raw["nClicks"])
            gaps = []
            for i in range(1, min(count, 41)):
                g = ns(raw[f"ICI{i}"])
                if g is None or g <= 0:
                    break
                gaps.append(g)
            marks = tuple(accumulate(gaps, initial=t))
            end = marks[-1] if 1 <= count == len(marks) <= 41 else None
            role = number(raw["Whale"])
            role = int(role) if isfinite(role) and role.is_integer() else 0
            try:
                ipi = Decimal(raw["IPI1"])
            except InvalidOperation:
                ipi = Decimal("NaN")
            tags[tag].append(Row(line, tag, rec, raw["Bout"], marks, end, role,
                                 number(raw["Focal"]), ipi if ipi.is_finite() and 1 <= ipi <= 10 else None))
    assert set(tags) == {tag for views in DAYS.values() for tag in views}
    return tags


def before_cut(tag, t):
    return tag not in CUT or t < (CUT[tag] - 30) * NS


def disputed_for_date(rows):
    by_count = defaultdict(list)
    for row in rows:
        if row.valid and row.role == 1 and row.end is not None and len(row.starts) >= 4:
            gaps = tuple(b - a for a, b in zip(row.starts, row.starts[1:]))
            by_count[len(gaps)].append((row, gaps))
    flagged = set()
    for block in by_count.values():
        for i, (a, left) in enumerate(block):
            for b, right in block[i + 1:]:
                if a.tag != b.tag and all(abs(x - y) <= 2_000_000 for x, y in zip(left, right)):
                    flagged.update((a.line, b.line))
    return flagged


def issuance(a, past, clicks, ties):
    s = a.t
    q = s + 10_000_000
    if not before_cut(a.tag, q):
        return "release cut", None
    if ties[s] != 1 or bisect_right(clicks, q) - bisect_left(clicks, s - 10_000_000) != 1:
        return "cue click conflict", None
    own = [r for r in past if r.wearer_mark][-2:]
    if len(own) != 2:
        return "short wearer history", None
    older, latest = own
    if any(not r.valid or r.role != 1 or ties[r.t] != 1
           or not before_cut(r.tag, r.t) for r in own):
        return "invalid or tied wearer history", None
    period, age = (latest.t - older.t) / NS, (s - latest.t) / NS
    if not (1 <= period <= 8 and 0 < age <= 8):
        return "wearer timing outside gate", None
    if a.ipi is None:
        return "missing cue IPI", None
    same = [r for r in past if r.valid and r.role == a.role and before_cut(r.tag, r.t)
            and s - r.t <= 60 * NS][-3:]
    if any(ties[r.t] != 1 for r in same):
        return "tied cue history", None
    prior = [r for r in same if r.ipi is not None]
    if not prior:
        return "missing same-role IPI history", None
    reference = median(r.ipi for r in prior)
    elapsed = (q - latest.t) / NS
    valid = [r for r in past if r.valid and before_cut(r.tag, r.t)]
    counts = tuple(sum(r.role == role and r.t >= s - width * NS for r in valid)
                   for width in (8, 30) for role in (a.role, 1))
    other = sum(r.role not in (a.role, 1) and r.t >= s - 30 * NS for r in valid)
    features = (period, elapsed, elapsed / period, (q - same[-1].t) / NS,
                *counts, other, log(a.ipi), log(reference), abs(log(a.ipi / reference)))
    alias = min(abs(2 * a.ipi - reference), abs(a.ipi - 2 * reference)) <= Decimal(".10")
    return "issued", (features, alias, own, tuple(r.line for r in prior))


def recording_block(row, by_bout):
    return (row.rec, row.bout) if by_bout else (row.rec,)


def cases(tags, by_bout=False):
    counts = {day: Counter() for day in DAYS}
    all_cases = []
    prefix_checked = 0
    for day, views in DAYS.items():
        rows = tags[views[0]]
        disputed = disputed_for_date([r for tag in views for r in tags[tag]])
        clicks = sorted(mark for r in rows for mark in r.starts)
        ties = Counter(r.t for r in rows)
        blocks = defaultdict(list)
        for r in sorted(rows, key=lambda r: (r.t, r.line)):
            blocks[recording_block(r, by_bout)].append(r)
        tally = counts[day]
        tally["rows"] = len(rows)
        tally["unknown ends"] = sum(r.end is None for r in rows)
        tally["unvalidated roles"] = sum(not r.valid for r in rows)
        for block in blocks.values():
            targets = [r for r in block if r.wearer_mark]
            target_times = [r.t for r in targets]
            for i, a in enumerate(block):
                if not a.valid or a.role == 1:
                    continue
                tally["candidates"] += 1
                q = a.t + 10_000_000
                past = [r for r in block[:i] if r.t < a.t]
                state, data = issuance(a, past, clicks, ties)
                # Remove all future rows and clicks, leaving other tag-clock marks
                # through Q. Recheck both abstentions and eligible features.
                def truncate(r):
                    end = r.end if r.end is not None and r.end <= q else None
                    return replace(r, starts=tuple(t for t in r.starts if t <= q), end=end)

                prefix_state, prefix_data = issuance(
                    truncate(a), [truncate(r) for r in past], clicks[:bisect_right(clicks, q)],
                    Counter({t: n for t, n in ties.items() if t <= q}))
                assert prefix_state == state
                if data is not None:
                    assert prefix_data[:2] == data[:2]
                    assert [r.line for r in prefix_data[2]] == [r.line for r in data[2]]
                    assert prefix_data[3] == data[3]
                prefix_checked += 1
                tally[state] += 1
                if data is None:
                    continue
                features, alias, own, reference_lines = data
                j = bisect_right(target_times, q)
                if j == len(targets):
                    tally["no wearer mark"] += 1
                    continue
                b = targets[j]
                wait = (b.t - q) / NS
                if wait > 8 or not before_cut(b.tag, b.t):
                    tally["late or after cut"] += 1
                    continue
                if (not b.valid or b.role != 1 or
                    bisect_right(clicks, b.t + 2_000_000) - bisect_left(clicks, b.t - 2_000_000) != 1):
                    tally["ambiguous target"] += 1
                    continue
                strict = []
                if any(r.line in disputed for r in (*own, b)):
                    strict.append("disputed wearer")
                if own[-1].end is None or own[-1].end >= a.t:
                    strict.append("wearer already active or end unknown")
                if wait < .1:
                    strict.append("return under 100 ms")
                all_cases.append(Case(a, day, features, b, wait, alias, tuple(strict), reference_lines))
                tally["scorable before dedup"] += 1
    unique = {}
    for case in sorted(all_cases, key=lambda c: (c.cue.t, c.cue.line)):
        unique.setdefault(case.target.line, case)
    for case in unique.values():
        tally = counts[case.day]
        tally["unique"] += 1
        tally["alias"] += case.alias
        for flag in case.strict_flags:
            tally[flag] += 1
    for tally in counts.values():
        tally["deduplicated"] = tally["scorable before dedup"] - tally["unique"]
    return list(unique.values()), all_cases, counts, prefix_checked


def solve(matrix, rhs):
    """Solve a small positive-definite system by Cholesky decomposition."""
    size = len(rhs)
    lower = [[0.] * size for _ in rhs]
    for i in range(size):
        for j in range(i + 1):
            reduced = matrix[i][j] - sum(lower[i][k] * lower[j][k] for k in range(j))
            lower[i][j] = sqrt(reduced) if i == j else reduced / lower[j][j]
    forward = [0.] * size
    for i in range(size):
        forward[i] = (rhs[i] - sum(lower[i][j] * forward[j] for j in range(i))) / lower[i][i]
    result = [0.] * size
    for i in reversed(range(size)):
        result[i] = (forward[i] - sum(lower[j][i] * result[j] for j in range(i + 1, size))) / lower[i][i]
    return result


def fit(train, size):
    per_date = Counter(c.day for c in train)
    weights = [1 / per_date[c.day] for c in train]
    total = sum(weights)
    xs = [c.features[:size] for c in train]
    center = [sum(w * x for w, x in zip(weights, col)) / total for col in zip(*xs)]
    scale = []
    for m, col in zip(center, zip(*xs)):
        spread = sqrt(sum(w * (x - m) ** 2 for w, x in zip(weights, col)) / total)
        scale.append(spread if max(col) != min(col) else 1.)
    z = [tuple((x - m) / sd for x, m, sd in zip(row, center, scale)) for row in xs]
    ys = [c.y for c in train]
    intercept = sum(w * y for w, y in zip(weights, ys)) / total
    columns = list(zip(*z))
    matrix = [[sum(w * a * b for w, a, b in zip(weights, l, r)) + (.1 if i == j else 0)
               for j, r in enumerate(columns)] for i, l in enumerate(columns)]
    rhs = [sum(w * x * (y - intercept) for w, x, y in zip(weights, col, ys)) for col in columns]
    return center, scale, intercept, solve(matrix, rhs)


def predict(model, features):
    center, scale, intercept, slopes = model
    fit_value = intercept + sum((x - m) / sd * b for x, m, sd, b in
                                zip(features, center, scale, slopes))
    return min(log(8.1), max(log(.1), fit_value))


def dates_fit(values, full=True):
    dates = sorted({c.day for c in values})
    if len(dates) < 2:
        return []
    output = []
    for day in dates:
        training = [c for c in values if c.day != day]
        history = fit(training, 9) if full else None
        absolute = fit(training, 11)
        departure = fit(training, 12)
        mids = median(c.y for c in training) if full else None
        for c in values:
            if c.day != day:
                continue
            forecasts = [predict(absolute, c.features), predict(departure, c.features)]
            if full:
                forecasts.extend((predict(history, c.features), mids))
            output.append((c, forecasts, departure))
    return output


def stats(output):
    by_date = defaultdict(list)
    for case, predictions, model in output:
        by_date[case.day].append([abs(p - case.y) for p in predictions])
    dates = {day: (len(errors), list(map(mean, zip(*errors))))
             for day, errors in sorted(by_date.items())}
    if not dates:
        return {"n": 0, "dates": {}, "loss": [], "gain": None}
    losses = list(map(mean, zip(*(d[1] for d in dates.values()))))
    return {"n": len(output), "dates": dates, "loss": losses, "gain": losses[0] - losses[1]}


def rotations(output, by_bout=False):
    blocks = defaultdict(list)
    for row in output:
        c = row[0]
        blocks[(c.cue.tag, *recording_block(c.cue, by_bout), c.cue.role)].append(row)
    groups = [sorted(block, key=lambda row: (row[0].cue.t, row[0].cue.line))
              for key, block in sorted(blocks.items()) if len(block) >= 2]
    observed = stats([row for block in groups for row in block])
    if not groups:
        return observed, None, None
    rng = random.Random(231222)
    shuffled = []
    for _ in range(199):
        moved = []
        for block in groups:
            offset = rng.randrange(1, len(block))
            for i, (c, p, m) in enumerate(block):
                old = block[(i + offset) % len(block)][0]
                shifted = predict(m, (*c.features[:-1], old.features[-1]))
                moved.append((c, (p[0], shifted), m))
        shuffled.append(stats(moved)["gain"])
    upper = (1 + sum(r >= observed["gain"] for r in shuffled)) / 200
    return observed, upper, [min(shuffled), max(shuffled)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--trace", type=Path)
    parser.add_argument("--by-bout", action="store_true",
                        help="restrict histories, targets and rotations to the same REC and Bout")
    args = parser.parse_args()
    values, all_values, coverage, prefix_count = cases(read(args.source), args.by_bout)
    output = dates_fit(values)
    largest = min(DAYS, key=lambda day: (-coverage[day]["unique"], day))
    strict = stats([r for r in output if not r[0].strict_flags])
    alias = stats(dates_fit([c for c in values if not c.alias], full=False))
    result = {
        "coverage": coverage, "prefix_checked": prefix_count, "primary": stats(output),
        "slopes": {c.day: m[3][-1] for c, _, m in output},
        "largest": largest, "without_largest": stats(dates_fit([c for c in values if c.day != largest])),
        "date_deletions": {day: stats([r for r in output if r[0].day != day])["gain"]
                           for day in DAYS},
        "all_targets": stats(dates_fit(all_values)), "strict": strict, "alias": alias,
        "rotation": rotations(output, args.by_bout),
    }
    if args.trace:
        records = [
            {"cue": c.cue.line, "target": c.target.line, "date": c.day, "tag": c.cue.tag,
             "rec": c.cue.rec, "bout": c.cue.bout, "reference_lines": c.reference_lines,
             "role": c.cue.role, "wait": c.wait, "features": c.features,
             "predictions": prediction, "loss": [abs(p - c.y) for p in prediction],
             "alias": c.alias, "strict_flags": c.strict_flags}
            for c, prediction, _ in output
        ]
        args.trace.write_text(json.dumps(records, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
