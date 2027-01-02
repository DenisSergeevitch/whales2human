"""Score a frozen paired-wearer forecast on a pinned, local S19A CSV."""

import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass, replace
from decimal import Decimal, InvalidOperation
from hashlib import sha256
from itertools import accumulate, product
import json
import math
from pathlib import Path
from statistics import mean, median, pstdev

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
MS = 10**6
SECOND = 10**9
PAIRS = (("sw119a", "sw119b"), ("sw078a", "sw078c"),
         ("sw090a", "sw090b"), ("sw091a", "sw091b"))
GROUPS = ("2014-04-29", "2015-03-19", "2015-03-31–04-01")


def number(field):
    try:
        value = Decimal(field)
    except InvalidOperation:
        return None
    return value if value.is_finite() else None


def integral(field):
    value = number(field)
    return int(value) if value is not None and value == int(value) else None


def tick(field):
    value = number(field)
    return round(value * SECOND) if value is not None else None


@dataclass(frozen=True)
class Mark:
    line: int
    start: int
    scope: tuple
    count: int | None
    gaps: tuple
    credit: int | None

    @property
    def clicks(self):
        return tuple(accumulate(self.gaps, initial=self.start))

    @property
    def complete(self):
        return self.count is not None and 2 <= self.count <= 41 and len(self.gaps) == self.count - 1

    @property
    def end(self):
        return self.start + sum(self.gaps)


def read(path):
    if sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Unexpected S19A digest")
    wanted = set(sum(PAIRS, ()))
    marks = {tag: [] for tag in wanted}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for line, row in enumerate(csv.DictReader(stream), 2):
            if row["Tag"] not in wanted:
                continue
            start = tick(row["TsTo"])
            if start is None:
                raise ValueError(f"Invalid onset at CSV line {line}")
            count = integral(row["nClicks"])
            credit = integral(row["Focal"])
            gaps = []
            for index in range(1, min(41, count or 1)):
                gap = tick(row[f"ICI{index}"])
                if gap is None or gap <= 0:
                    break
                gaps.append(gap)
            marks[row["Tag"]].append(Mark(
                line, start, (row["REC"].strip(), integral(row["Bout"])), count,
                tuple(gaps), credit if credit in (0, 1) else None))
    if any(not rows for rows in marks.values()):
        raise ValueError("A planned tag is absent")
    return marks


class View:
    def __init__(self, marks):
        self.marks = sorted(marks, key=lambda row: (row.start, row.line))
        self.starts = [row.start for row in self.marks]
        self.ties = Counter(self.starts)
        self.timeline = sorted((click, row.line) for row in marks for click in row.clicks)
        self.clicks = [click for click, _ in self.timeline]

    def window(self, start, stop):
        return self.marks[bisect_left(self.starts, start):bisect_left(self.starts, stop)]

    def clean(self, row, limit):
        if self.ties[row.start] != 1:
            return False
        for click in row.clicks:
            lo = bisect_left(self.clicks, click - 2 * MS)
            hi = bisect_right(self.clicks, min(click + 2 * MS, limit))
            if any(line != row.line for _, line in self.timeline[lo:hi]):
                return False
        return True


def owner(left, right):
    if (left.credit, right.credit) == (1, 0):
        return 0
    if (left.credit, right.credit) == (0, 1):
        return 1
    return None


def identical(left, right, gap):
    return left.count == right.count and all(abs(a - b) <= gap for a, b in zip(left.gaps, right.gaps))


def links(left, right, gap, slack, center):
    by_count = defaultdict(list)
    for row in right:
        by_count[row.count].append(row)
    candidates = [(a, b) for a in left for b in by_count[a.count]
                  if abs(b.start - a.start - center) <= slack and identical(a, b, gap)]
    left_counts = Counter(a.line for a, _ in candidates)
    right_counts = Counter(b.line for _, b in candidates)
    return [(a, b) for a, b in candidates if left_counts[a.line] == right_counts[b.line] == 1]


def issue(mark):
    return mark.end + 100 * MS


def scope_ok(mark):
    return bool(mark.scope[0]) and mark.scope[1] is not None


def earlier(view, cue):
    return [row for row in view.window(cue.start - 60 * SECOND, cue.start) if row.scope == cue.scope]


def clock_rows(view, cue):
    return [row for row in earlier(view, cue)
            if row.complete and row.end < cue.start and view.clean(row, issue(cue))]


def horizons(cues):
    return tuple(issue(cue) + 6 * SECOND for cue in cues)


def acoustics(cue, references, sort):
    def profile(mark):
        values = [math.log(gap / SECOND) for gap in mark.gaps]
        center = mean(values)
        return [value - center for value in (sorted(values) if sort else values)]

    signal = profile(cue)
    distances = [math.sqrt(mean((left - right)**2 for left, right in zip(signal, profile(row))))
                 for row in references]
    return distances[0] - distances[1]


def history_features(view, cue, prior, references, wearer, side):
    own_a = [pair[side] for pair in prior if owner(*pair) == wearer] + [cue]
    own_b = [pair[side] for pair in prior if owner(*pair) == 1 - wearer]
    own_a.sort(key=lambda row: (row.start, row.line))
    own_b.sort(key=lambda row: (row.start, row.line))
    pooled = [row for row in view.marks if row.start < cue.start and row.scope == cue.scope]
    if len(pooled) < 2:
        return None
    recent_pool = pooled[-2:]
    histories = [pair for pair in prior if owner(*pair) is not None]
    histories.sort(key=lambda pair: (pair[side].start, pair[side].line))
    recent_activity = [row for row in pooled if row.start >= cue.start - 8 * SECOND]
    earliest = min(row.start for row in own_a + own_b + recent_pool + recent_activity)
    if any(row.scope != cue.scope for row in view.window(earliest, issue(cue) + 1)):
        return None
    features = []
    for personal in (own_a, own_b):
        gaps = [later.start - earlier.start for earlier, later in zip(personal, personal[1:])]
        features.extend(math.log1p(value / SECOND) for value in
                        (issue(cue) - personal[-1].start, issue(cue) - personal[-1].end, median(gaps[-3:])))
        features.append(math.log1p(len(personal)))
    features.extend((
        math.log1p(len(recent_activity)),
        math.log1p((recent_pool[-1].start - recent_pool[-2].start) / SECOND),
        float(owner(*histories[-1]) != wearer),
        float(owner(*histories[-1]) != owner(*histories[-2])),
        math.log1p((cue.end - cue.start) / SECOND),
    ))
    ordered = acoustics(cue, references, False)
    sorted_gaps = acoustics(cue, references, True)
    return tuple(features + [sorted_gaps, ordered - sorted_gaps]), ordered, sorted_gaps


def qualify(views, cues, prior):
    wearer = owner(*cues)
    if wearer is None:
        return "cue credit", None
    for view, cue in zip(views, cues):
        limit = issue(cue)
        if not view.clean(cue, limit):
            return "cue tie or competing click", None
        if any(mark.line != cue.line for mark in view.window(cue.start, limit + 1)):
            return "onset by issue", None
        if any((not row.complete and row.count != 1) or row.end >= limit for row in earlier(view, cue)):
            return "active earlier mark", None
    ordered_refs = []
    for candidate in (wearer, 1 - wearer):
        personal = [pair for pair in prior if owner(*pair) == candidate]
        if len(personal) < 2:
            return "fewer than two personal links", None
        five = [pair for pair in personal if pair[0].count == 5]
        if not five:
            return "missing five-click reference", None
        latest = max(five, key=lambda pair: pair[0].start)
        if latest != max(five, key=lambda pair: pair[1].start):
            return "latest reference disagrees", None
        for side, (view, cue) in enumerate(zip(views, cues)):
            known = {pair[side].line for pair in prior if owner(*pair) is not None}
            possible_credit = int(side == candidate)
            if any(row.count == 5 and row.start > latest[side].start and row.line not in known
                   and row.credit in (None, possible_credit) for row in earlier(view, cue)):
                return "possible newer reference", None
        ordered_refs.append(latest)
    features = tuple(history_features(view, cue, prior, [pair[side] for pair in ordered_refs],
                                     wearer, side) for side, (view, cue) in enumerate(zip(views, cues)))
    if any(feature is None for feature in features):
        return "scope change or missing pooled history", None
    return "eligible", features


def cutoff_guard(views, cues, prior, gap, slack, expected):
    def rerun(records):
        offset = cues[1].start - cues[0].start
        new_prior = links(*(clock_rows(view, cue) for view, cue in zip(records, cues)), gap, slack, offset)
        return qualify(records, cues, new_prior)
    if qualify(views, cues, prior) != expected:
        raise AssertionError("Inconsistent issue evaluation")
    truncated = tuple(View([row for row in view.marks if row.start <= issue(cue)])
                      for view, cue in zip(views, cues))
    perturbed = tuple(View([row if row.start <= issue(cue) else
                            replace(row, start=row.start + SECOND, credit=None)
                            for row in view.marks]) for view, cue in zip(views, cues))
    if rerun(truncated) != expected or rerun(perturbed) != expected:
        raise AssertionError("Future mark changed the frozen decision")
    for side in range(2):
        records = list(truncated)
        records[side] = View(records[side].marks + [replace(cues[side], line=-1, start=issue(cues[side]))])
        if rerun(records)[0] == "eligible" or any(row.line == -1 for row in clock_rows(records[side], cues[side])):
            raise AssertionError("A mark at issue entered history or failed to veto")


def endpoint(view, cue, stop):
    index = bisect_right(view.starts, cue.start)
    if index == len(view.marks):
        return "absent", None
    first = view.marks[index]
    if first.start <= issue(cue) or first.start > stop:
        return "timing", first
    if first.scope != cue.scope:
        return "scope", first
    if view.ties[first.start] != 1:
        return "tie", first
    if not first.complete or first.end > stop:
        return "incomplete or beyond horizon", first
    if not view.clean(first, stop):
        return "competing click", first
    return "usable", first


def score_target(views, cues, gap, slack):
    limits = horizons(cues)
    screens = [endpoint(view, cue, limit) for view, cue, limit in zip(views, cues, limits)]
    statuses = tuple(status for status, _ in screens)
    targets = tuple(mark for _, mark in screens)
    target_lines = tuple(mark.line if mark is not None else None for mark in targets)
    if statuses != ("usable", "usable"):
        return " / ".join(statuses), None, target_lines
    eligible = [[row for row in view.window(issue(cue) + 1, stop + 1)
                 if row.scope == cue.scope and row.complete and row.end <= stop and view.clean(row, stop)]
                for view, cue, stop in zip(views, cues, limits)]
    merged = links(*eligible, gap, slack, cues[1].start - cues[0].start)
    if targets not in merged:
        return "different or ambiguous first marks", None, target_lines
    target_owner = owner(*targets)
    if target_owner is None:
        discrepancies = {(1, 1): "dual focal", (0, 0): "neither focal"}
        return discrepancies.get(tuple(mark.credit for mark in targets), "unknown credit"), None, target_lines
    return "scored", int(target_owner != owner(*cues)), target_lines


def extract(source, gap, slack):
    reports, cases, misses = {}, [], []
    for index, tags in enumerate(PAIRS):
        views = tuple(View(source[tag]) for tag in tags)
        group = GROUPS[min(index, 2)]
        cues = [[row for row in view.marks if row.complete and row.count == 5] for view in views]
        clean_clock = [{row.line: clock_rows(view, row) for row in pool if scope_ok(row)}
                       for view, pool in zip(views, cues)]
        census = Counter()
        pairs = []
        for a, b in product(*cues):
            if not identical(a, b, gap):
                continue
            census["shape pair"] += 1
            if a.line not in clean_clock[0] or b.line not in clean_clock[1]:
                census["invalid cue scope"] += 1
                misses.append((tags, (a.line, b.line), "invalid cue scope"))
                continue
            prior = links(clean_clock[0][a.line], clean_clock[1][b.line], gap, slack, b.start - a.start)
            if len(prior) < 2:
                census["fewer than two clock links"] += 1
                misses.append((tags, (a.line, b.line), "fewer than two clock links"))
                continue
            pairs.append(((a, b), prior))
        candidates = [Counter(pair[side].line for pair, _ in pairs) for side in range(2)]
        last = (-1 << 100, -1 << 100)
        for pair, prior in pairs:
            locators = tuple(row.line for row in pair)
            if any(counts[cue.line] != 1 for counts, cue in zip(candidates, pair)):
                census["nonunique cue"] += 1
                misses.append((tags, locators, "nonunique cue"))
                continue
            status, values = qualify(views, pair, prior)
            if status != "eligible":
                census[status] += 1
                misses.append((tags, locators, status))
                continue
            if any(cue.start <= limit for cue, limit in zip(pair, last)):
                census["overlapping opportunity"] += 1
                misses.append((tags, locators, "overlapping opportunity"))
                continue
            cutoff_guard(views, pair, prior, gap, slack, (status, values))
            last = horizons(pair)
            census["issued"] += 1
            target_status, label, target_lines = score_target(views, pair, gap, slack)
            census[target_status] += 1
            wearer = owner(*pair)
            cases.append(dict(group=group, stratum=(tags, pair[0].scope, pair[1].scope, wearer),
                              cue=locators, target=target_lines, status=target_status,
                              label=label, primary=values[wearer], secondary=values[1 - wearer]))
            if label is None:
                misses.append((tags, locators, target_status, target_lines))
        reports["/".join(tags)] = {"group": group, "five_mark_counts": [len(pool) for pool in cues],
                                   "counts": dict(census)}
    return reports, cases, misses


def logistic(score):
    return (1 / (1 + math.exp(-score)) if score >= 0 else math.exp(score) / (1 + math.exp(score)))


def solve(matrix, vector):
    n = len(vector)
    rows = [list(row) + [value] for row, value in zip(matrix, vector)]
    for col in range(n):
        pivot = max(range(col, n), key=lambda row: abs(rows[row][col]))
        rows[col], rows[pivot] = rows[pivot], rows[col]
        divisor = rows[col][col]
        rows[col] = [value / divisor for value in rows[col]]
        for row in range(n):
            if row != col:
                multiple = rows[row][col]
                rows[row] = [value - multiple * base for value, base in zip(rows[row], rows[col])]
    return [row[-1] for row in rows]


def predict(training, labels, testing):
    centers = [mean(col) for col in zip(*training)]
    scales = [pstdev(col) for col in zip(*training)]

    def design(records):
        return [[1.0] + [(value - center) / scale if scale else 0.0
                         for value, center, scale in zip(row, centers, scales)] for row in records]

    rows = design(training)
    n_features = len(centers) + 1
    coeff = [0.0] * n_features

    def objective(params):
        eta = [sum(value * weight for value, weight in zip(row, params)) for row in rows]
        return mean(max(z, 0) - y * z + math.log1p(math.exp(-abs(z))) for z, y in zip(eta, labels)) + (
            0.05 * sum(value**2 for value in params[1:]))

    for _ in range(200):
        probabilities = [logistic(sum(value * weight for value, weight in zip(row, coeff))) for row in rows]
        residuals = [p - y for p, y in zip(probabilities, labels)]
        cols = list(zip(*rows))
        gradient = [mean(value * err for value, err in zip(col, residuals)) +
                    (0.1 * coeff[i] if i else 0) for i, col in enumerate(cols)]
        if max(map(abs, gradient)) < 1e-9:
            return [max(1e-6, min(1 - 1e-6, logistic(sum(value * weight for value, weight in zip(row, coeff)))))
                    for row in design(testing)]
        hessian = [[mean(a * b * p * (1 - p) for a, b, p in zip(left, right, probabilities)) +
                    (0.1 if i == j and i else 0) for j, right in enumerate(cols)]
                   for i, left in enumerate(cols)]
        change = solve(hessian, gradient)
        objective_now = objective(coeff)
        step = 1.0
        while step > 2**-40:
            trial = [value - step * delta for value, delta in zip(coeff, change)]
            if objective(trial) <= objective_now:
                coeff = trial
                break
            step /= 2
        else:
            raise RuntimeError("Logistic line search did not converge")
    raise RuntimeError("Logistic fit did not converge")


def forecast(cases, view, rotate):
    features = [case[view][0] for case in cases]
    moved = 0
    if rotate:
        groups = defaultdict(list)
        for index, case in enumerate(cases):
            groups[(case["group"], case["stratum"])].append(index)
        for indices in groups.values():
            if len(indices) > 1:
                moved += len(indices)
            for current, donor in zip(indices, indices[-1:] + indices[:-1]):
                features[current] = features[current][:-1] + (cases[donor][view][0][-1],)
    predictions = [None] * len(cases)
    missing = []
    for group in GROUPS:
        train = [i for i, case in enumerate(cases) if case["label"] is not None and case["group"] != group]
        test = [i for i, case in enumerate(cases) if case["group"] == group]
        if not test:
            continue
        labels = [cases[i]["label"] for i in train]
        if set(labels) != {0, 1}:
            missing.append(group)
            continue
        scores = [predict([features[i][:size] for i in train], labels,
                          [features[i][:size] for i in test])
                  for size in (len(features[0]) - 2, len(features[0]) - 1, len(features[0]))]
        for i, score in zip(test, zip(*scores)):
            predictions[i] = score
    return predictions, missing, moved


def sign(value):
    return (value > 1e-12) - (value < -1e-12)


def gains(score, label):
    return tuple((prediction - label)**2 for prediction in score)


def loss_gain(score, label):
    errors = gains(score, label)
    return errors[1] - errors[2]


def bounds(options, known):
    if not options:
        return (mean(known), mean(known)) if known else None
    low = sorted(min(pair) for pair in options)
    high = sorted((max(pair) for pair in options), reverse=True)
    variants = [((sum(known) + sum(low[:k])) / (len(known) + k),
                 (sum(known) + sum(high[:k])) / (len(known) + k))
                for k in range(len(options) + 1) if len(known) + k]
    return min(a for a, _ in variants), max(b for _, b in variants)


def metrics(cases, predictions, view):
    records = {}
    pooled_errors = []
    private = []
    for group in GROUPS:
        rows = [(case, score) for case, score in zip(cases, predictions) if case["group"] == group]
        confirmed = [(case, score) for case, score in rows if case["label"] is not None]
        labels = Counter(case["label"] for case, _ in confirmed)
        disputed = [(case, score) for case, score in rows
                    if sign(case[view][1]) * sign(case[view][2]) == -1]
        errors = [gains(score, case["label"]) for case, score in confirmed if score is not None]
        comparisons = [(case, score) for case, score in disputed if case["label"] is not None]
        disputed_gain = [loss_gain(score, case["label"]) for case, score in comparisons if score is not None]
        pooled_errors.extend(errors)
        paired_bound = bounds([(loss_gain(score, 0), loss_gain(score, 1))
                               for case, score in rows if score is not None and case["label"] is None],
                              [loss_gain(score, case["label"])
                               for case, score in confirmed if score is not None])
        records[group] = dict(issued=len(rows), scored=len(confirmed), labels=dict(labels),
                              discordant=len(disputed), scored_discordant=len(comparisons),
                              ordered_hits=sum(int(case[view][1] > 0) == case["label"] for case, _ in comparisons),
                              sorted_hits=sum(int(case[view][2] > 0) == case["label"] for case, _ in comparisons),
                              ordered_votes_for_a=sum(sign(case[view][1]) < 0 for case, _ in rows),
                              sorted_votes_for_a=sum(sign(case[view][2]) < 0 for case, _ in rows),
                              ordered_hits_all=sum(sign(case[view][1]) == (1 if case["label"] else -1)
                                                   for case, _ in confirmed),
                              sorted_hits_all=sum(sign(case[view][2]) == (1 if case["label"] else -1)
                                                  for case, _ in confirmed),
                              brier=[mean(column) for column in zip(*errors)] if errors else None,
                              gain=mean(row[1] - row[2] for row in errors) if errors else None,
                              discordant_gain=mean(disputed_gain) if disputed_gain else None, bounds=paired_bound)
        for case, score in rows:
            label = case["label"]
            misses = ([index for index, p in enumerate(score) if int(p > 0.5) != label]
                      if score is not None and label is not None else [])
            private.append({**case, "probabilities": score, "model_misses": misses,
                            "errors": gains(score, label) if score is not None and label is not None else None})
    available = {group: rec for group, rec in records.items() if rec["gain"] is not None}
    gains_by_group = [rec["gain"] for rec in available.values()]
    brier = [mean(col) for col in zip(*(rec["brier"] for rec in available.values()))] if available else None
    discordant = [rec["discordant_gain"] for rec in records.values() if rec["discordant_gain"] is not None]
    bounds_by_group = []
    for group, rec in records.items():
        if rec["bounds"] is None:
            continue
        has_known = any(case["group"] == group and case["label"] is not None and score is not None
                        for case, score in zip(cases, predictions))
        bounds_by_group.append([rec["bounds"]] if has_known else [None, rec["bounds"]])
    combined_bounds = [tuple(mean(values) for values in zip(*(bound for bound in subset if bound is not None)))
                       for subset in product(*bounds_by_group) if any(bound is not None for bound in subset)]
    omissions = {group: mean(rec["gain"] for key, rec in available.items() if key != group)
                 for group in available} if len(available) > 1 else {}
    return dict(groups=records, brier=brier, gain=mean(gains_by_group) if gains_by_group else None,
                pooled_brier=[mean(col) for col in zip(*pooled_errors)] if pooled_errors else None,
                discordant_gain=mean(discordant) if discordant else None,
                bounds=[min(lo for lo, _ in combined_bounds), max(hi for _, hi in combined_bounds)]
                if combined_bounds else None, omissions=omissions), private


def evaluate(cases):
    scores, missing, _ = forecast(cases, "primary", False)
    result, private = metrics(cases, scores, "primary")
    placebo, placebo_missing, moved = forecast(cases, "primary", True)
    placebo_metrics, _ = metrics(cases, placebo, "primary")
    other, other_missing, _ = forecast(cases, "secondary", False)
    secondary, _ = metrics(cases, other, "secondary")
    group_counts = result["groups"].values()
    failed = []
    if sum(rec["scored"] for rec in group_counts) < 20:
        failed.append("fewer than 20 scored")
    if sum(rec["scored"] >= 5 for rec in group_counts) < 2:
        failed.append("fewer than two groups with five scored")
    if missing or not cases:
        failed.append("missing two-class training")
    if sum(rec["scored_discordant"] >= 2 for rec in group_counts) < 2:
        failed.append("fewer than two groups with two scored discordances")
    gain = result["gain"]
    if failed:
        verdict = "inconclusive: coverage"
    elif gain <= 0:
        verdict = "operational prediction failed on this panel"
    elif result["bounds"] is None or result["bounds"][0] <= 0:
        verdict = "inconclusive: sensitive to annotation"
    elif (gain >= 0.01 and result["discordant_gain"] > 0 and all(x > 0 for x in result["omissions"].values())
          and moved and not placebo_missing and gain > placebo_metrics["gain"]):
        verdict = "exploratory ordered resemblance candidate"
    else:
        verdict = "inconclusive: gain or control gate missed"
    return dict(primary=result, secondary=secondary, placebo=placebo_metrics,
                unavailable={"primary": missing, "secondary": other_missing, "placebo": placebo_missing},
                placebo_moved=moved, failed_support=failed, verdict=verdict), private


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--private", type=Path)
    args = parser.parse_args()
    source = read(args.source)
    outputs, details = {}, {}
    for key, gap, slack in (("registered", 2, 100), ("stricter", 1, 50)):
        counts, cases, misses = extract(source, gap * MS, slack * MS)
        result, private_cases = evaluate(cases)
        outputs[key] = {"census": counts, **result}
        details[key] = {"cases": private_cases, "all_abstentions": misses}
    print(json.dumps(outputs, ensure_ascii=False, indent=2))
    if args.private:
        args.private.write_text(json.dumps(details, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
