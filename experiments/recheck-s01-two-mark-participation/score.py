"""Score the registered S01 marked-role participation comparison."""
from argparse import ArgumentParser
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from itertools import accumulate, combinations, pairwise
import json
from math import log, log1p, sqrt
from pathlib import Path
import random
from statistics import mean, median


SECOND = 10**9
TOLERANCE = 2_000_000
LAG = 1_500_000_000
HISTORY = 30 * SECOND
HORIZON = 8 * SECOND
DATES = dict(sw106a="2014-04-16", sw114a="2014-04-24", sw119a="2014-04-29",
             sw061b="2015-03-02", sw078a="2015-03-19", sw085a="2015-03-26",
             sw090a="2015-03-31")
BOUT_SCOPES = {"sw061b002", "sw061b003", "sw061b004"}


@dataclass(frozen=True)
class Mark:
    line: int
    role: int
    clicks: tuple
    gaps: tuple

    @property
    def start(self):
        return self.clicks[0]

    @property
    def end(self):
        return self.clicks[-1]


def rows(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected SHA-256 for {path.name}")
    with path.open(newline="", encoding="utf-8") as stream:
        yield from enumerate(csv.DictReader(stream), 2)


def ticks(text, exact=True):
    scaled = Decimal(text) * SECOND
    value = int(scaled)
    if exact and value != scaled:
        raise ValueError("S01 time is not an exact nanosecond")
    return value


def load(dialogues, retag):
    recs = defaultdict(list)
    for line, row in rows(dialogues, "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"):
        rec = row["REC"]
        if rec[:6] not in DATES:
            continue
        count, role = int(row["nClicks"]), int(row["Whale"])
        gaps = tuple(ticks(row[f"ICI{i}"]) for i in range(1, count))
        if min(count, role, *gaps) <= 0:
            raise ValueError(f"Invalid S01 row at line {line}")
        clicks = tuple(accumulate(gaps, initial=ticks(row["TsTo"])))
        recs[rec].append(Mark(line, role, clicks, gaps))

    tags = []
    for _, row in rows(retag, "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"):
        if row["Tag"].lower() != "sw061b" or not row["Bout"]:
            continue
        bout = Decimal(row["Bout"])
        if bout.is_finite() and bout == bout.to_integral_value():
            tags.append((ticks(row["TsTo"], exact=False), int(bout), row))
    return recs, tags


def scope_ids(rec, marks, tags):
    if rec not in BOUT_SCOPES:
        return [0] * len(marks)
    scopes = []
    previous = None
    scope = 0
    for mark in marks:
        matches = [(bout, row) for start, bout, row in tags if abs(start - mark.start) <= TOLERANCE]
        options = {bout for bout, _ in matches}
        if len(options) > 1:
            options = {
                bout for bout, row in matches
                if Decimal(row["nClicks"]) == len(mark.clicks)
                and all(row[f"ICI{i}"] and abs(ticks(row[f"ICI{i}"], exact=False) - gap) <= TOLERANCE
                        for i, gap in enumerate(mark.gaps[:2], 1))
            }
        direct = next(iter(options)) if len(options) == 1 else None
        if direct != previous:
            scope += 1
        scopes.append(scope if direct is not None else None)
        previous = direct
    return scopes


def log_seconds(ticks_value):
    return log1p(ticks_value / SECOND)


def shape(mark):
    gaps = mark.gaps
    return (log(len(mark.clicks)), log_seconds(mean(gaps)) if gaps else 0,
            log(gaps[1] / gaps[0]) if len(gaps) >= 2 else 0)


def predictors(marks, history, a, b, roster):
    known_indices = history + [a, b]
    known = [marks[i] for i in known_indices]
    anchor_a, anchor_b = marks[a], marks[b]
    activity = [marks[j].start - marks[i].start for i, j in pairwise(known_indices)
                if j == i + 1 and marks[j].start > marks[i].start]
    a_form, b_form = shape(anchor_a), shape(anchor_b)
    context = (
        log_seconds(anchor_b.start - anchor_a.start), log_seconds(anchor_a.end - anchor_a.start),
        log_seconds(anchor_b.end - anchor_b.start),
        log_seconds(median(activity)) if activity else log(31),
        log1p(len(known)), log1p(len(roster)), *a_form, *b_form,
        len(anchor_a.gaps) < 2, len(anchor_b.gaps) < 2,
    )
    vectors = []
    for role in roster:
        own = [mark for mark in known if mark.role == role]
        gaps = [y.start - x.start for x, y in pairwise(own) if y.start > x.start]
        form = shape(own[-1])
        vectors.append((
            *context, role == anchor_a.role, role == anchor_b.role, len(own[-1].gaps) < 2,
            len(own) < 2, log_seconds(anchor_b.end - own[-1].start),
            log_seconds(median(gaps[-3:])) if gaps else log(31), log1p(len(own)),
            *form, *(abs(x - y) for x, y in zip(form, a_form)),
            *(abs(x - y) for x, y in zip(form, b_form)),
        ))
    return vectors


def partner_feature(edges, anchors, roster):
    out_degree = Counter(edge[0] for edge in edges)
    in_degree = Counter(edge[1] for edge in edges)
    count = Counter((edge[0], edge[1]) for edge in edges)
    values = []
    for role in roster:
        observed = expected = 0
        for source in anchors:
            denominator = len(edges) - in_degree[source]
            if source != role and denominator:
                observed += count[source, role]
                expected += out_degree[source] * in_degree[role] / denominator
        values.append((observed - expected) / sqrt(1 + expected))
    return values


def surrogates(edges, anchors, roster):
    for seed in range(1, 33):
        graph = list(edges)
        rng = random.Random(seed)
        for _ in range(10 * len(graph)):
            i, j = rng.randrange(len(graph)), rng.randrange(len(graph))
            u, r, half_i, lag_i = graph[i]
            v, s, half_j, lag_j = graph[j]
            if u != v and r != s and u != s and v != r and (half_i, lag_i) == (half_j, lag_j):
                graph[i], graph[j] = (u, s, half_i, lag_i), (v, r, half_j, lag_j)
        yield partner_feature(graph, anchors, roster)


class Recording:
    def __init__(self, rec, marks, tags):
        self.rec = rec
        self.date = DATES[rec[:6]]
        self.marks = sorted(marks, key=lambda mark: (mark.start, mark.line))
        self.scopes = scope_ids(rec, self.marks, tags)
        self.starts = [mark.start for mark in self.marks]
        self.ties = Counter(self.starts)
        self.max_end = list(accumulate((mark.end for mark in self.marks), max))
        self.click_index = sorted((click, i) for i, mark in enumerate(self.marks) for click in mark.clicks)
        self.click_times = [click for click, _ in self.click_index]

    def overlaps_prior(self, i):
        return i > 0 and self.starts[i] <= self.max_end[i - 1]

    def collides(self, i, through):
        for click in self.marks[i].clicks:
            lo = bisect_left(self.click_times, click - TOLERANCE)
            hi = bisect_right(self.click_times, min(click + TOLERANCE, through))
            if any(k != i for _, k in self.click_index[lo:hi]):
                return True
        return False

    def history(self, a):
        end = self.starts[a]
        original = bisect_left(self.starts, end - HISTORY)
        retained = []
        for i in range(original, a):
            mark = self.marks[i]
            if self.scopes[i] != self.scopes[a] or mark.end >= end:
                continue
            if self.ties[mark.start] > 1 or self.overlaps_prior(i):
                continue
            if i + 1 < a and self.starts[i + 1] <= mark.end:
                continue
            if not self.collides(i, end):
                retained.append(i)
        return retained

    def decide(self, a, b):
        first, second = self.marks[a], self.marks[b]
        start, t = first.start, second.end
        roles = first.role, second.role
        if roles[0] == roles[1]:
            return "same_role", None
        if self.ties[start] > 1 or self.ties[second.start] > 1:
            return "anchor_tie", None
        if second.start - start > LAG:
            return "anchor_lag", None
        if min(len(first.clicks), len(second.clicks)) < 2:
            return "anchor_single_click", None
        if self.scopes[b] is None or self.scopes[a] != self.scopes[b]:
            return "anchor_boundary", None
        if self.overlaps_prior(a) or self.overlaps_prior(b):
            return "anchor_overlap", None
        if b + 1 < len(self.starts) and self.starts[b + 1] <= t:
            return "anchor_intervening_start", None
        if self.collides(a, t) or self.collides(b, t):
            return "anchor_click_conflict", None
        if min(len(first.gaps), len(second.gaps)) >= 4 and all(
            abs(x - y) <= TOLERANCE for x, y in zip(first.gaps[:4], second.gaps[:4])
        ):
            return "anchor_prefix_copy", None

        history = self.history(a)
        roster = sorted({*roles, *(self.marks[i].role for i in history)})
        if len(roster) < 3:
            return "fewer_than_three_roles", None
        edges = []
        for i, j in pairwise(history):
            lag = self.starts[j] - self.starts[i]
            u, r = self.marks[i].role, self.marks[j].role
            if j == i + 1 and u != r and 0 < lag <= LAG:
                edges.append((u, r, self.starts[i] >= start - 15 * SECOND, lag > SECOND // 2))
        if not edges:
            return "no_history_transition", None

        return "issued", {
            "date": self.date, "rec": self.rec, "a": first.line, "b": second.line,
            "anchor_roles": roles, "history": [self.marks[i].line for i in history],
            "history_start": start - HISTORY, "decision": t, "roster": roster, "edges": edges,
            "base": predictors(self.marks, history, a, b, roster),
            "partner": partner_feature(edges, roles, roster),
            "controls": list(surrogates(edges, roles, roster)),
        }

    def outcome(self, b):
        deadline = self.marks[b].end + HORIZON
        follow = []
        for i in (b + 1, b + 2):
            if i >= len(self.marks):
                return follow, "rec_end"
            if self.starts[i] > deadline:
                return follow, "no_mark_by_horizon"
            if self.scopes[i] != self.scopes[b]:
                return follow, "follow_boundary"
            if self.ties[self.starts[i]] > 1:
                return follow, "follow_tie"
            if self.overlaps_prior(i):
                return follow, "follow_overlap"
            if self.collides(i, self.click_times[-1]):
                return follow, "follow_click_conflict"
            follow.append(self.marks[i])
        return follow, "resolved"

    def windows(self):
        records = []
        for b in range(1, len(self.marks)):
            reason, record = self.decide(b - 1, b)
            if record is None:
                a_mark, b_mark = self.marks[b - 1:b + 1]
                record = {"date": self.date, "rec": self.rec, "a": a_mark.line, "b": b_mark.line}
            record["issue"] = reason
            records.append((b, record))

        separated_until = None
        issued = sorted(((b, record) for b, record in records if record["issue"] == "issued"),
                        key=lambda item: (item[1]["decision"], item[1]["b"]))
        for b, record in issued:
            separated = separated_until is None or record["history_start"] > separated_until
            record["separated"] = separated
            if separated:
                separated_until = record["decision"] + HORIZON
            marks, record["follow_status"] = self.outcome(b)
            record["follow"] = [mark.role for mark in marks]
            record["follow_lines"] = [mark.line for mark in marks]
        return [record for _, record in records]


def solve(matrix, target):
    """Eliminate a symmetric positive definite system with the ridge on its diagonal."""
    n = len(target)
    for k in range(n):
        pivot = matrix[k][k]
        for i in range(k + 1, n):
            scale = matrix[i][k] / pivot
            for j in range(k + 1, n):
                matrix[i][j] -= scale * matrix[k][j]
            target[i] -= scale * target[k]
    solution = [0.0] * n
    for i in reversed(range(n)):
        solution[i] = (target[i] - sum(matrix[i][j] * solution[j] for j in range(i + 1, n))) / matrix[i][i]
    return solution


def model(training):
    """Fit a centered and weighted ridge. The centered intercept is the label mean."""
    vectors, labels, weights = zip(*training)
    columns = list(zip(*vectors))
    means = [sum(w * x for w, x in zip(weights, col)) for col in columns]
    scales = [sqrt(sum(w * (x - center)**2 for w, x in zip(weights, col)))
              if min(col) != max(col) else 0 for col, center in zip(columns, means)]
    scaled = [[(x - center) / spread if spread else 0 for x in col]
              for col, center, spread in zip(columns, means, scales)]
    design = list(zip(*scaled))
    intercept = sum(w * y for w, y in zip(weights, labels))
    size = len(columns)
    gram = [[sum(w * x[i] * x[j] for w, x in zip(weights, design)) + (0.05 if i == j else 0)
             for j in range(size)] for i in range(size)]
    target = [sum(w * x[i] * (y - intercept) for w, x, y in zip(weights, design, labels))
              for i in range(size)]
    coefficients = solve(gram, target)

    def predict(vector):
        score = intercept + sum(c * (x - center) / spread for c, x, center, spread
                                in zip(coefficients, vector, means, scales) if spread)
        return max(0, min(1, score))

    return predict, intercept, coefficients


def forecast(issued, marks, variant=None):
    def design(record):
        if variant is None:
            return record["base"]
        added = record["partner"] if variant == 0 else record["controls"][variant - 1]
        return [(*base, value) for base, value in zip(record["base"], added)]

    scored = defaultdict(list)
    for record in issued:
        if len(record["follow"]) >= marks:
            scored[record["date"]].append(record)
    predictions, coefficients = {}, {}
    for date in DATES.values():
        others = [rows for day, rows in scored.items() if day != date]
        if len(others) < 2:
            continue
        training = []
        for rows in others:
            for record in rows:
                weight = 1 / (len(others) * len(rows) * len(record["roster"]))
                shown = set(record["follow"][:marks])
                training.extend((x, r in shown, weight) for x, r in zip(design(record), record["roster"]))
        predict, intercept, coefs = model(training)
        coefficients[date] = [intercept, *coefs]
        for record in issued:
            if record["date"] == date:
                predictions[record["b"]] = [predict(x) for x in design(record)]
    return predictions, coefficients


def loss_pair(record, base, augmented, shown):
    probs = base[record["b"]], augmented[record["b"]]
    return [mean((p - (r in shown))**2 for p, r in zip(predicted, record["roster"])) for predicted in probs]


def summarize(issued, marks, base, augmented):
    by_date = defaultdict(list)
    for record in issued:
        if record["b"] in base and len(record["follow"]) >= marks:
            shown = set(record["follow"][:marks])
            losses = loss_pair(record, base, augmented, shown)
            outsider = shown.intersection(set(record["roster"]).difference(record["anchor_roles"]))
            by_date[record["date"]].append((*losses, bool(outsider)))
    dates = {day: {"windows": len(values), "outsider": sum(row[2] for row in values),
                   "base": mean(row[0] for row in values), "augmented": mean(row[1] for row in values)}
             for day, values in sorted(by_date.items())}
    for result in dates.values():
        result["gain"] = result["base"] - result["augmented"]
    if not dates:
        return {"windows": 0, "dates": {}}
    return {"windows": sum(x["windows"] for x in dates.values()),
            "outsider": sum(x["outsider"] for x in dates.values()),
            **{key: mean(x[key] for x in dates.values()) for key in ("base", "augmented", "gain")},
            "dates": dates, "omit": {omit: mean(x["gain"] for day, x in dates.items() if day != omit)
                                    for omit in dates if len(dates) > 1}}


def bounds(issued, base, augmented):
    dates = defaultdict(list)
    for record in issued:
        if record["b"] not in base:
            continue
        roster, follow = set(record["roster"]), record["follow"]
        fixed = set(follow).intersection(roster)
        possible_additions = (combinations(sorted(roster - fixed), n) for n in range(3 - len(follow)))
        gains = []
        for group in possible_additions:
            for extra in group:
                l0, l1 = loss_pair(record, base, augmented, fixed.union(extra))
                gains.append(l0 - l1)
        dates[record["date"]].append((min(gains), max(gains)))
    if not dates:
        return None
    return [mean(mean(item[i] for item in items) for items in dates.values()) for i in (0, 1)]


def analyze(records):
    issued = [record for record in records if record["issue"] == "issued"]
    separated = [record for record in issued if record["separated"]]
    two_base, two_base_coef = forecast(issued, 2)
    two_partner, two_partner_coef = forecast(issued, 2, 0)
    first_base, first_base_coef = forecast(issued, 1)
    first_partner, first_partner_coef = forecast(issued, 1, 0)
    primary = summarize(issued, 2, two_base, two_partner)
    distinct = summarize(separated, 2, two_base, two_partner)
    control_gains = []
    for variant in range(1, 33):
        placebo, _ = forecast(issued, 2, variant)
        comparison = summarize(issued, 2, two_base, placebo)
        if comparison["windows"]:
            control_gains.append(comparison["gain"])
    moved = [record for record in issued if any(feature != record["partner"] for feature in record["controls"])]
    movable = sum(record["b"] in two_base and len(record["follow"]) == 2 for record in moved)
    control = {"movable": movable, "issued_movable": len(moved)}
    if control_gains:
        control.update(median=median(control_gains), range=[min(control_gains), max(control_gains)])
    support = (primary["windows"] >= 60 and len(primary["dates"]) >= 4 and primary["outsider"] >= 15
               and any(day != "2015-03-02" and result["outsider"] for day, result in primary["dates"].items()))
    verdict = "insufficient_support"
    if support:
        leave_march = primary["omit"].get("2015-03-02", primary["gain"])
        if primary["gain"] <= 0:
            verdict = "failed_forecast"
        elif (primary["gain"] >= 0.002 and leave_march > 0 and len(distinct["dates"]) >= 2
              and distinct["gain"] > 0 and movable and primary["gain"] > control["median"]):
            verdict = "candidate"
        else:
            verdict = "inconclusive"

    by_day = {}
    for date in DATES.values():
        refusals = Counter(r["issue"] for r in records if r["date"] == date)
        follow = Counter(f"{len(r['follow'])}:{r['follow_status']}" for r in issued if r["date"] == date)
        observed = {}
        for marks in (1, 2):
            known = [r for r in issued if r["date"] == date and len(r["follow"]) >= marks]
            outsiders = sum(bool(set(r["follow"][:marks]) & (set(r["roster"]) - set(r["anchor_roles"])))
                            for r in known)
            observed[str(marks)] = {"windows": len(known), "outsider": outsiders}
        by_day[date] = {"issue": refusals, "follow": follow, "observed": observed}
    for record in issued:
        line = record["b"]
        for name, preds in (("two_base", two_base), ("two_partner", two_partner),
                            ("first_base", first_base), ("first_partner", first_partner)):
            if line in preds:
                record[name] = preds[line]
                marks = 2 if name.startswith("two") else 1
                if len(record["follow"]) >= marks:
                    shown = set(record["follow"][:marks])
                    record[f"{name}_misses"] = [r for r, p in zip(record["roster"], preds[line])
                                                if (p >= 0.5) != (r in shown)]
        record.pop("controls")
    return {
        "verdict": verdict, "primary": primary, "separated": distinct, "separated_issued": len(separated),
        "first": summarize(issued, 1, first_base, first_partner),
        "first_on_two_mark_windows": summarize([r for r in issued if len(r["follow"]) == 2], 1,
                                               first_base, first_partner),
        "control": control, "unknown_sensitivity": bounds(issued, two_base, two_partner), "coverage": by_day,
        "coefficients": {"two_base": two_base_coef, "two_partner": two_partner_coef,
                         "first_base": first_base_coef, "first_partner": first_partner_coef},
    }


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("dialogues", type=Path)
    parser.add_argument("retag", type=Path)
    parser.add_argument("--cases", type=Path, help="optional private case and miss ledger")
    args = parser.parse_args()
    recs, tags = load(args.dialogues, args.retag)
    records = [record for rec, marks in sorted(recs.items()) for record in Recording(rec, marks, tags).windows()]
    result = analyze(records)
    if args.cases:
        args.cases.write_text(json.dumps({"summary": result, "cases": records}, sort_keys=True) + "\n",
                              encoding="utf-8")
    brief = {key: value for key, value in result.items() if key != "coefficients"}
    print(json.dumps(brief, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
