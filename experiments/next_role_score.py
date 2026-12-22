# <module_header>
#   <purpose>Scores frozen T02 next-role forecasts against history-only and cyclic negative controls</purpose>
#   <classifiers>
#     <domain>whale-communication</domain>
#     <layer>experiment</layer>
#     <tech>python-stdlib</tech>
#   </classifiers>
#   <invariants>
#     <inv id="INV-ROLE-02" req="REQ-ROLE-002" exp="EXP-ROLE-002" checks="valid issued rows yield scored probabilities, equal-date Brier gains, seven date deletions, 999 cyclic refits and a support-guarded verdict" proof="log:forecast" />
#   </invariants>
#   <modulemap>
#     <symbol name="report">Prints frozen forecast evidence and returns baseline and augmented probabilities keyed by scored cue row</symbol>
#     <symbol name="fit_logistic">Fits ridge logistic regression on a standardized design with stable Newton iteration</symbol>
#     <symbol name="lodo_score">Runs the complete leave-one-date-out forecast comparison</symbol>
#     <symbol name="rotation_control">Runs 999 seeded cyclic cue-vector refits and the add-one upper-tail control</symbol>
#   </modulemap>
#   <grep_summary>next role, ridge logistic regression, Newton optimization, Brier score, cyclic rotation control, date deletion, split five</grep_summary>
#   <structure>▶ validate issued → ○ date∋holdout: 〈fit history/augmented ? predict/score〉 → ⊕ deletions+999 rotations → ∑ support guards → ⚡ report → ⎋ probabilities</structure>
#   <changes>implemented frozen forecast scoring, stable Newton fits, deletion sensitivity, cyclic controls and guarded verdict</changes>
# </module_header>
"""Frozen T02 next-role forecast scoring using only the Python standard library."""
import math
import random
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from datetime import date as iso_date

RIDGE = 10.0
MAX_ITERATIONS = 100
CONVERGENCE = 1e-10
ROTATION_DRAWS = 999
ROTATION_SEED = 20261220
TAIL_TOLERANCE = 1e-12
CANDIDATE_GAIN = 0.010
EXPECTED_DATE_COUNT = 7


@dataclass(frozen=True)
class Opportunity:
    order: int
    date: str
    rec: str
    cue: int
    target: int | None
    y: int
    x: tuple


@dataclass(frozen=True)
class Fit:
    kind: str
    width: int
    beta: tuple = ()
    means: tuple = ()
    scales: tuple = ()
    probability: float | None = None
    iterations: int = 0


def number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def validate_inputs(issued, dates):
    if type(dates) is not list or len(dates) != EXPECTED_DATE_COUNT:
        raise ValueError("dates must be a sorted list of all 7 ISO dates")
    if any(type(value) is not str for value in dates):
        raise ValueError("every date must be an ISO string")
    try:
        parsed = [iso_date.fromisoformat(value) for value in dates]
    except ValueError as error:
        raise ValueError("every date must be valid ISO format") from error
    if dates != sorted(dates) or len(set(dates)) != len(dates) or parsed != sorted(parsed):
        raise ValueError("dates must be sorted and unique")
    if type(issued) is not list:
        raise ValueError("issued must be a list of plain dicts")
    allowed_dates = set(dates)
    scored = []
    seen_cues = set()
    required = {"date", "rec", "cue", "target", "y", "reason", "x"}
    for order, item in enumerate(issued):
        if type(item) is not dict:
            raise ValueError(f"issued row {order} is not a plain dict")
        missing = required - set(item)
        if missing:
            raise ValueError(f"issued row {order} missing keys {sorted(missing)}")
        if type(item["date"]) is not str or item["date"] not in allowed_dates:
            raise ValueError(f"issued row {order} has a date outside the frozen date list")
        if type(item["rec"]) is not str or not item["rec"]:
            raise ValueError(f"issued row {order} has an invalid REC")
        if type(item["cue"]) is not int or item["cue"] <= 0:
            raise ValueError(f"issued row {order} has an invalid source cue row")
        if item["cue"] in seen_cues:
            raise ValueError(f"duplicate cue source row {item['cue']}")
        seen_cues.add(item["cue"])
        target = item["target"]
        if target is not None and (type(target) is not int or target <= 0):
            raise ValueError(f"issued row {order} has an invalid target row")
        if type(item["reason"]) is not str or not item["reason"]:
            raise ValueError(f"issued row {order} has an invalid reason")
        x = item["x"]
        if type(x) is not list or len(x) != 7 or any(not number(value) for value in x):
            raise ValueError(f"issued row {order} does not have seven finite numeric features")
        if x[6] not in (0, 1, 0.0, 1.0):
            raise ValueError(f"issued row {order} has a nonbinary split flag")
        y = item["y"]
        if item["reason"] == "scored":
            if type(y) is not int or y not in (0, 1):
                raise ValueError(f"scored row {item['cue']} lacks a binary outcome")
            scored.append(Opportunity(order, item["date"], item["rec"], item["cue"], target, y,
                                      tuple(float(value) for value in x)))
        elif y is not None:
            raise ValueError(f"censored row {item['cue']} carries an outcome")
    return scored


def sigmoid(z):
    if z >= 0.0:
        return 1.0 / (1.0 + math.exp(-z))
    ez = math.exp(z)
    return ez / (1.0 + ez)


def solve_linear(matrix, rhs):
    size = len(rhs)
    work = [matrix[row][:] + [rhs[row]] for row in range(size)]
    for col in range(size):
        pivot = max(range(col, size), key=lambda row: abs(work[row][col]))
        if abs(work[pivot][col]) <= 1e-14:
            raise ArithmeticError("singular Newton system")
        work[col], work[pivot] = work[pivot], work[col]
        pivot_value = work[col][col]
        for row in range(col + 1, size):
            factor = work[row][col] / pivot_value
            if factor == 0.0:
                continue
            for column in range(col, size + 1):
                work[row][column] -= factor * work[col][column]
    answer = [0.0] * size
    for row in range(size - 1, -1, -1):
        residual = math.fsum(work[row][column] * answer[column] for column in range(row + 1, size))
        answer[row] = (work[row][size] - residual) / work[row][row]
    return answer


def fit_logistic(design, outcomes, width, means, scales):
    """Fit the frozen ridge objective on already standardized columns."""
    size = width + 1
    beta = [0.0] * size
    for iteration in range(1, MAX_ITERATIONS + 1):
        gradient = [0.0] * size
        hessian = [[0.0] * size for _ in range(size)]
        for x, y in zip(design, outcomes):
            z = beta[0]
            for index in range(1, size):
                z += beta[index] * x[index]
            probability = sigmoid(z)
            difference = probability - y
            weight = probability * (1.0 - probability)
            for row in range(size):
                xr = x[row]
                gradient[row] += difference * xr
                weighted = weight * xr
                upper = hessian[row]
                for column in range(row, size):
                    upper[column] += weighted * x[column]
        for row in range(size):
            for column in range(row):
                hessian[row][column] = hessian[column][row]
        for index in range(1, size):
            gradient[index] += 2.0 * RIDGE * beta[index]
            hessian[index][index] += 2.0 * RIDGE
        direction = solve_linear(hessian, gradient)
        if any(not math.isfinite(value) for value in direction):
            raise ArithmeticError("nonfinite Newton step")
        beta = [beta[index] - direction[index] for index in range(size)]
        if any(not math.isfinite(value) for value in beta):
            raise ArithmeticError("nonfinite Newton iterate")
        step = max(abs(value) for value in direction)
        if step < CONVERGENCE:
            return Fit("newton", width, tuple(beta), means, scales, None, iteration)
    raise ArithmeticError(f"Newton optimization did not converge in {MAX_ITERATIONS} iterations")


def prepare_fit(rows):
    outcomes = tuple(row.y for row in rows)
    if not rows:
        empty = Fit("empty", 0)
        return empty, empty
    probability = float(outcomes[0])
    if all(y == outcomes[0] for y in outcomes):
        return (Fit("constant", 6, probability=probability),
                Fit("constant", 7, probability=probability))
    means = []
    scales = []
    count = len(rows)
    for column in range(7):
        values = [row.x[column] for row in rows]
        mean = math.fsum(values) / count
        variance = math.fsum((value - mean) ** 2 for value in values) / count
        means.append(mean)
        scales.append(math.sqrt(variance) if variance > 0.0 else 1.0)
    baseline_design = []
    augmented_design = []
    for row in rows:
        standardized = [(row.x[column] - means[column]) / scales[column] for column in range(7)]
        baseline_design.append((1.0, *standardized[:6]))
        augmented_design.append((1.0, *standardized))
    means = tuple(means)
    scales = tuple(scales)
    return (fit_logistic(baseline_design, outcomes, 6, means, scales),
            fit_logistic(augmented_design, outcomes, 7, means, scales))


def predict(fit, x):
    if fit.kind == "empty":
        return None
    if fit.kind == "constant":
        return fit.probability
    z = fit.beta[0]
    for column in range(fit.width):
        z += fit.beta[column + 1] * (x[column] - fit.means[column]) / fit.scales[column]
    return sigmoid(z)


def squared_error(probability, y):
    return (probability - y) ** 2


def lodo_score(rows, dates):
    rows = sorted(rows, key=lambda row: row.order)
    by_date = defaultdict(list)
    for row in rows:
        by_date[row.date].append(row)
    per_date = {}
    folds = []
    predictions = []
    for holdout in dates:
        evaluation = by_date.get(holdout, [])
        entry = {"scored": len(evaluation), "evaluable": False, "reason": "no_scored_rows",
                 "baseline": None, "augmented": None, "gain": None, "train_n": 0,
                 "coefficient": None, "baseline_iterations": 0, "augmented_iterations": 0,
                 "constant": False}
        if evaluation:
            train = [row for row in rows if row.date != holdout]
            entry["train_n"] = len(train)
            if train:
                baseline_fit, augmented_fit = prepare_fit(train)
                made = []
                for row in evaluation:
                    baseline = predict(baseline_fit, row.x)
                    augmented = predict(augmented_fit, row.x)
                    baseline_error = squared_error(baseline, row.y)
                    augmented_error = squared_error(augmented, row.y)
                    made.append({
                        "order": row.order, "date": row.date, "rec": row.rec, "cue": row.cue,
                        "target": row.target, "y": row.y, "split": int(row.x[6]),
                        "baseline": baseline, "augmented": augmented,
                        "baseline_squared_error": baseline_error,
                        "augmented_squared_error": augmented_error,
                        "increase": augmented_error - baseline_error,
                        "baseline_miss": int((baseline >= 0.5) != bool(row.y)),
                        "augmented_miss": int((augmented >= 0.5) != bool(row.y)),
                    })
                baseline_brier = math.fsum(item["baseline_squared_error"] for item in made) / len(made)
                augmented_brier = math.fsum(item["augmented_squared_error"] for item in made) / len(made)
                coefficient = augmented_fit.beta[-1] if augmented_fit.kind == "newton" else None
                entry.update({
                    "evaluable": True, "reason": "evaluable", "baseline": baseline_brier,
                    "augmented": augmented_brier, "gain": baseline_brier - augmented_brier,
                    "coefficient": coefficient,
                    "baseline_iterations": baseline_fit.iterations,
                    "augmented_iterations": augmented_fit.iterations,
                    "constant": baseline_fit.kind == "constant",
                })
                folds.append({"date": holdout, "coefficient": coefficient, "train_n": len(train),
                              "constant": baseline_fit.kind == "constant"})
                predictions.extend(made)
            else:
                entry["reason"] = "no_training_rows"
        per_date[holdout] = entry
    evaluable = [date for date in dates if per_date[date]["evaluable"]]
    if evaluable:
        equal_baseline = math.fsum(per_date[date]["baseline"] for date in evaluable) / len(evaluable)
        equal_augmented = math.fsum(per_date[date]["augmented"] for date in evaluable) / len(evaluable)
        gain = equal_baseline - equal_augmented
    else:
        equal_baseline = equal_augmented = gain = None
    if predictions:
        pooled_baseline = math.fsum(item["baseline_squared_error"] for item in predictions) / len(predictions)
        pooled_augmented = math.fsum(item["augmented_squared_error"] for item in predictions) / len(predictions)
    else:
        pooled_baseline = pooled_augmented = None
    predictions.sort(key=lambda item: item["order"])
    return {
        "per_date": per_date, "folds": folds, "predictions": predictions,
        "equal_baseline": equal_baseline, "equal_augmented": equal_augmented, "gain": gain,
        "pooled_baseline": pooled_baseline, "pooled_augmented": pooled_augmented,
        "pooled_gain": None if pooled_baseline is None else pooled_baseline - pooled_augmented,
        "evaluable_dates": evaluable,
        "max_iterations": max((max(per_date[date]["baseline_iterations"], per_date[date]["augmented_iterations"])
                               for date in evaluable), default=0),
    }


def deletion_analysis(rows, dates):
    result = {}
    for omitted in dates:
        subset = [row for row in rows if row.date != omitted]
        score = lodo_score(subset, dates)
        result[omitted] = {"gain": score["gain"], "baseline": score["equal_baseline"],
                           "augmented": score["equal_augmented"]}
    return result


def cue_vector(row):
    return (row.x[4], row.x[5], row.x[6])


def rotation_control(rows, dates, observed_gain):
    ordered = sorted(rows, key=lambda row: row.order)
    groups = defaultdict(list)
    for row in ordered:
        groups[row.rec].append(row)
    movable_blocks = 0
    mixed_blocks = 0
    movable_opportunities = 0
    mixed_movable_opportunities = 0
    for rec in sorted(groups):
        vectors = [cue_vector(row) for row in groups[rec]]
        movable = len(set(vectors)) >= 2
        mixed = movable and len({vector[2] for vector in vectors}) == 2
        movable_blocks += movable
        movable_opportunities += len(vectors) if movable else 0
        mixed_blocks += mixed
        mixed_movable_opportunities += len(vectors) if mixed else 0
    null_gains = []
    if ordered:
        rng = random.Random(ROTATION_SEED)
        for _ in range(ROTATION_DRAWS):
            replacement = {}
            for rec in sorted(groups):
                group = groups[rec]
                shift = rng.randrange(len(group))
                vectors = [cue_vector(row) for row in group]
                size = len(group)
                for position, row in enumerate(group):
                    replacement[row.order] = vectors[(position - shift) % size]
            rotated = []
            for row in ordered:
                x = list(row.x)
                x[4], x[5], x[6] = replacement[row.order]
                rotated.append(replace(row, x=tuple(x)))
            null_gains.append(lodo_score(rotated, dates)["gain"])
    numeric = observed_gain is not None and all(value is not None for value in null_gains)
    mean_null = math.fsum(null_gains) / len(null_gains) if null_gains and all(value is not None for value in null_gains) else None
    tail_count = None
    upper_tail = None
    if numeric:
        tail_count = sum(value >= observed_gain - TAIL_TOLERANCE for value in null_gains)
        upper_tail = (1 + tail_count) / 1000.0
    return {
        "draws": len(null_gains), "rec_blocks": len(groups), "movable_blocks": movable_blocks,
        "mixed_blocks": mixed_blocks, "movable_opportunities": movable_opportunities,
        "mixed_movable_opportunities": mixed_movable_opportunities,
        "mean_null_gain": mean_null, "tail_count": tail_count, "upper_tail": upper_tail,
        "null_gains": null_gains, "available": numeric,
    }


def assess_support(rows, rotation):
    date_counts = Counter(row.date for row in rows)
    role_counts = Counter(row.y for row in rows)
    split_counts = Counter(int(row.x[6]) for row in rows)
    both_class_dates = sum(len({row.y for row in rows if row.date == date}) == 2 for date in date_counts)
    criteria = {
        "scored opportunities": len(rows) >= 50 and len(date_counts) >= 4,
        "role classes": role_counts[0] >= 10 and role_counts[1] >= 10,
        "split classes": split_counts[0] >= 10 and split_counts[1] >= 10,
        "two both-class dates": both_class_dates >= 2,
        "mixed rotation support": (rotation["mixed_movable_opportunities"] >= 20
                                   and rotation["mixed_blocks"] >= 2),
    }
    return {
        "criteria": criteria, "present": all(criteria.values()), "date_counts": date_counts,
        "role_counts": role_counts, "split_counts": split_counts,
        "both_class_dates": both_class_dates, "dates_with_scored": len(date_counts),
    }


def fmt(value):
    return "unavailable" if value is None else format(value, ".15g")


def locators(items):
    return ",".join(str(item["cue"]) for item in items) or "-"


def verdict_text(result, deletions, rotation, support):
    if not support["present"]:
        gaps = [name for name, passed in support["criteria"].items() if not passed]
        return ("inconclusive - insufficient support (" + "; ".join(gaps) +
                "); the precise coverage gap is the result even if the arithmetic gain is large")
    gain = result["gain"]
    if gain is None:
        return "inconclusive - leave-one-date comparison unavailable"
    if gain <= 0.0:
        return (f"failed - equal-date gain {fmt(gain)} is at or below zero; "
                "this exact operational forecast fails and is retired on this sample")
    coefficient_positive = bool(result["folds"]) and all(
        fold["coefficient"] is not None and fold["coefficient"] > 0.0 for fold in result["folds"])
    deletion_positive = all(item["gain"] is not None and item["gain"] > 0.0 for item in deletions.values())
    rotation_ok = rotation["upper_tail"] is not None and rotation["upper_tail"] <= 0.05
    guards = {
        "gain at least 0.010": gain >= CANDIDATE_GAIN,
        "positive split coefficient in every evaluable fit": coefficient_positive,
        "positive gain after every single-date deletion": deletion_positive,
        "rotation upper tail at most 0.05": rotation_ok,
    }
    if all(guards.values()):
        return ("candidate exploratory association - all frozen guards passed; this is not biological replication "
                "and does not show that the cue makes anyone start")
    failed = "; ".join(name for name, passed in guards.items() if not passed)
    return "inconclusive/fragile - positive gain but failed frozen candidate guard(s): " + failed


def print_score_report(issued_count, rows, dates, result, deletions, rotation, support):
    print("Forecast scoring:")
    print(f"  issued opportunities: {issued_count}; scored: {len(rows)}; censored: {issued_count - len(rows)}")
    print(f"  equal-date Brier, history: {fmt(result['equal_baseline'])}; augmented: {fmt(result['equal_augmented'])}; "
          f"gain history-minus-augmented: {fmt(result['gain'])}")
    print(f"  pooled secondary Brier, history: {fmt(result['pooled_baseline'])}; augmented: {fmt(result['pooled_augmented'])}; "
          f"gain: {fmt(result['pooled_gain'])}")
    print(f"  evaluable held-out dates: {len(result['evaluable_dates'])}; maximum Newton iterations in any fit: {result['max_iterations']}")
    print("Outcome counts by split flag:")
    overall = Counter((row.x[6], row.y) for row in rows)
    for split in (0, 1):
        print(f"  split {split}: y=1 {overall[(split, 1)]}, y=0 {overall[(split, 0)]}")
    print("Per-date Brier pairs and augmented split coefficients:")
    for date in dates:
        entry = result["per_date"][date]
        if not entry["evaluable"]:
            print(f"  {date}: scored {entry['scored']}; {entry['reason']}")
            continue
        coefficient = entry["coefficient"]
        sign = "unavailable" if coefficient is None else ("positive" if coefficient > 0 else "zero" if coefficient == 0 else "negative")
        print(f"  {date}: scored {entry['scored']}; train {entry['train_n']}; "
              f"history {fmt(entry['baseline'])}; augmented {fmt(entry['augmented'])}; gain {fmt(entry['gain'])}; "
              f"split coefficient {fmt(coefficient)} ({sign}); fit kind {'constant' if entry['constant'] else 'newton'}")
    print("Scored source-row tuples and predictions (classification threshold 0.5):")
    print("  date REC cue->target y split p_history p_augmented miss_history miss_augmented squared_error_increase")
    for item in result["predictions"]:
        target = "-" if item["target"] is None else item["target"]
        print(f"  {item['date']} {item['rec']} {item['cue']}->{target} y={item['y']} split={item['split']} "
              f"{fmt(item['baseline'])} {fmt(item['augmented'])} "
              f"missB={item['baseline_miss']} missA={item['augmented_miss']} increase={fmt(item['increase'])}")
    baseline_misses = [item for item in result["predictions"] if item["baseline_miss"]]
    augmented_misses = [item for item in result["predictions"] if item["augmented_miss"]]
    print("Misses at 0.5:")
    print(f"  history: {len(baseline_misses)} rows {locators(baseline_misses)}")
    print(f"  augmented: {len(augmented_misses)} rows {locators(augmented_misses)}")
    increases = sorted((item for item in result["predictions"] if item["increase"] > 0.0),
                       key=lambda item: (-item["increase"], item["order"]))
    print("Largest squared-error increases after adding the split flag:")
    if not increases:
        print("  none")
    for item in increases[:10]:
        print(f"  row {item['cue']} ({item['date']} {item['rec']}): increase {fmt(item['increase'])}; "
              f"history {fmt(item['baseline'])}, augmented {fmt(item['augmented'])}, y={item['y']}, split={item['split']}")
    print(f"  total rows with increased squared error: {len(increases)}")
    print("Single-date deletion sensitivity:")
    for date in dates:
        item = deletions[date]
        print(f"  delete {date}: gain {fmt(item['gain'])}; history {fmt(item['baseline'])}; augmented {fmt(item['augmented'])}")
    empty_dates = [date for date in dates if result["per_date"][date]["scored"] == 0]
    identity = [(date, deletions[date]["gain"] == result["gain"]) for date in empty_dates]
    if identity:
        print("  empty-date deletion identity: " + "; ".join(
            f"{date} {'pass' if same else 'fail'}" for date, same in identity))
    print("Cyclic rotation control:")
    print(f"  complete seeded refit draws: {rotation['draws']}; REC rotation blocks: {rotation['rec_blocks']}")
    print(f"  movable opportunities: {rotation['movable_opportunities']} in {rotation['movable_blocks']} movable blocks; "
          f"mixed movable opportunities: {rotation['mixed_movable_opportunities']} in {rotation['mixed_blocks']} mixed blocks")
    print(f"  observed gain: {fmt(result['gain'])}; mean null gain: {fmt(rotation['mean_null_gain'])}; "
          f"null gains >= observed - 1e-12: {rotation['tail_count'] if rotation['tail_count'] is not None else 'unavailable'}; "
          f"add-one upper tail: {fmt(rotation['upper_tail'])}")
    print("Support guards:")
    print(f"  scored total/date coverage: {len(rows)} rows on {support['dates_with_scored']} dates; "
          f"required at least 50 rows on 4 dates: {'pass' if support['criteria']['scored opportunities'] else 'fail'}")
    print(f"  role outcomes: y=1 {support['role_counts'][1]}, y=0 {support['role_counts'][0]}; "
          f"required at least 10 each: {'pass' if support['criteria']['role classes'] else 'fail'}")
    print(f"  split opportunities: split=1 {support['split_counts'][1]}, split=0 {support['split_counts'][0]}; "
          f"required at least 10 each: {'pass' if support['criteria']['split classes'] else 'fail'}")
    print(f"  dates containing both outcome classes: {support['both_class_dates']}; required at least 2: "
          f"{'pass' if support['criteria']['two both-class dates'] else 'fail'}")
    print(f"  mixed-block movable opportunities/blocks: {rotation['mixed_movable_opportunities']}/{rotation['mixed_blocks']}; "
          f"required at least 20 opportunities in at least 2 mixed blocks: "
          f"{'pass' if support['criteria']['mixed rotation support'] else 'fail'}")


def report(issued, dates):
    """Score issued opportunities and return {cue: (baseline probability, augmented probability)}."""
    rows = validate_inputs(issued, dates)
    result = lodo_score(rows, dates)
    deletions = deletion_analysis(rows, dates)
    rotation = rotation_control(rows, dates, result["gain"])
    support = assess_support(rows, rotation)
    print_score_report(len(issued), rows, dates, result, deletions, rotation, support)
    print("Verdict: " + verdict_text(result, deletions, rotation, support))
    return {item["cue"]: (item["baseline"], item["augmented"]) for item in result["predictions"]}
