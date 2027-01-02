"""Independently recount classes, feasible-window membership and phase signs."""
from bisect import bisect_left
import importlib.util
from itertools import product
import json
import math
from pathlib import Path

spec = importlib.util.spec_from_file_location("registered_audit", Path(__file__).with_name("score.py"))
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)
np = audit.np


def read_marks(path, tags):
    values = {tag: set() for tag in tags}
    with path.open() as stream:
        next(stream)
        for fields in map(str.split, stream):
            tag = fields[2].strip('"')
            if tag in values:
                values[tag].add(float(fields[1]))
    return {tag: np.array(sorted(marks)) for tag, marks in values.items()}


def feasible(times):
    """Store the start of each track and the latest index opposite the newest mark."""
    opposite = {-1}
    for newest in range(1, len(times)):
        prior = newest - 1
        step = times[newest] - times[prior]
        alternatives = opposite.copy() if 249 <= step <= 1501 else set()
        if any(other == -1 or 249 <= times[newest] - times[other] <= 1501 for other in opposite):
            alternatives.add(prior)
        if not alternatives:
            return False
        opposite = alternatives
    return True


def decode(times):
    """Use history tuples as memoization keys and keep path strings for ties."""
    if len(times) == 0:
        return np.empty(0, dtype=bool)
    candidates = {((), ()): (0.0, "")}
    for position, timestamp in enumerate(times.tolist()):
        retained = {}
        for (left, right), (loss, prefix) in candidates.items():
            for side, own in enumerate((left, right)):
                gap = timestamp - times[own[-1]] if own else None
                if gap is not None and (gap < 249 or gap > 1501):
                    continue
                if len(own) == 2:
                    residual = math.log(gap / (times[own[-1]] - times[own[-2]])) / 0.1
                    candidate_loss = loss + math.log1p(residual * residual)
                else:
                    candidate_loss = loss
                new = own[-1:] + (position,)
                key = (left, new) if side else (new, right)
                candidate = (candidate_loss, prefix + str(side))
                if key not in retained or candidate < retained[key]:
                    retained[key] = candidate
        if not retained:
            return None
        candidates = retained
    return np.array(list(min(candidates.values())[1])) == "1"


def exhaustive(times):
    possibilities = []
    for labels in product((0, 1), repeat=len(times)):
        previous = [[], []]
        loss = 0.0
        for time, side in zip(times, labels, strict=True):
            history = previous[side]
            if history:
                gap = time - history[-1]
                if not 249 <= gap <= 1501:
                    break
                if len(history) >= 2:
                    scale = math.log(gap / (history[-1] - history[-2])) / 0.1
                    loss += math.log1p(scale * scale)
            history.append(time)
        else:
            possibilities.append((loss, labels))
    return min(possibilities)[1] if possibilities else None


def classify(times, labels, cutoff):
    if labels is None:
        return None
    ordinary = None
    for left_shift, right_shift in product((0, -10, 10), repeat=2):
        if left_shift and right_shift:
            continue
        a, b = [], []
        for time, side in zip(times, labels, strict=True):
            arrival = time + (right_shift if side else left_shift)
            if cutoff - 3000 <= arrival < cutoff:
                (b if side else a).append(arrival)
        if len(a) < 2 or len(b) < 2:
            return None
        space = min(abs(i - j) for i, j in product(a, b))
        kind = "close" if space <= 20 else "spaced" if 100 <= space <= 250 else None
        if kind is None or (ordinary is not None and kind != ordinary):
            return None
        ordinary = kind
    return ordinary


def fit(times, data, period):
    """Eliminate intercept and slope before fitting two harmonic coefficients."""
    if not np.isfinite(data).all():
        return None
    t = times - np.mean(times)
    trig = np.array([np.sin(times * (2 * np.pi / period)), np.cos(times * (2 * np.pi / period))]).T

    def without_trend(values):
        centered = values - np.mean(values, axis=0)
        slope = (t @ centered) / (t @ t)
        return centered - t[:, None] * slope if centered.ndim == 2 else centered - t * slope

    signal = without_trend(data)
    predictors = without_trend(trig)
    base = float(signal @ signal)
    if base <= 0:
        return None
    q, r = np.linalg.qr(predictors)
    coefficients = np.linalg.solve(r, q.T @ signal)
    if not np.any(coefficients):
        return None
    residual = signal - predictors @ coefficients
    loss = float(residual @ residual)
    phase = math.atan2(coefficients[1], coefficients[0]) / math.tau
    return loss, phase, 1 - loss / base


def phase_code(phase):
    if phase is None:
        return None
    return ("+" if phase > 0 else "-") if 1 / 8 <= abs(phase) <= 3 / 8 else "0"


def independent_panel(pair, marks, bad):
    """Rebuild the published window starts with integer clock and time guards."""
    _, a, b, offset, wear_a, wear_b, expected = pair
    jump = 11230 if a == "sw15_091a" else 0
    lower = max(wear_a[0] * 1000, wear_b[0] * 1000 + offset)
    upper = min(wear_a[1] * 1000 + jump, wear_b[1] * 1000 + offset)
    center = (lower + upper) / 2
    pool = sorted(
        [math.floor(t * 1000 + 0.5) for t in marks[a]]
        + [math.floor(t * 1000 + 0.5) + offset for t in marks[b]]
    )
    windows = {}
    before = after = 0
    for start in range(0, upper - 30000 + 1, 30000):
        end = start + 30000
        if jump and end >= 6413000 and start <= 6462230:
            continue
        early = end < center - 60000
        late = start > center + 60000
        if not (early or late):
            continue
        offsets = (jump if start > 6443230 else 0, offset)
        accept = True
        for tag, (attach, detach), shift in zip((a, b), (wear_a, wear_b), offsets, strict=True):
            lo, hi = start - shift, end - shift
            if lo < (attach + 48) * 1000 or hi > (detach - 48) * 1000:
                accept = False
            if any(lo <= stop * 1000 and hi >= begin * 1000 for begin, stop in bad[tag]):
                accept = False
        if not accept:
            continue
        t = pool[bisect_left(pool, start):bisect_left(pool, end)]
        if len(t) < 20:
            continue
        before += early
        after += late
        if (len(t) >= 40 and t[-1] - t[0] >= 25000
                and sum(y - x < 249 for x, y in zip(t, t[1:])) >= 6
                and feasible(t)):
            windows[start // 1000] = early
    starts = {start for start, early in windows.items() if (after if early else before) >= 20}
    if len(starts) != expected:
        raise AssertionError(f"{pair[0]}: independent window count {len(starts)}")
    return starts


def main():
    args = audit.arguments()
    if args.cases is None:
        raise ValueError("Provide the private primary case file")
    primary = json.loads(args.cases.read_text(encoding="utf-8"))
    marks, bad = audit.input_tables(args.clicks, args.wear, read_marks)
    for pair in audit.PAIRS:
        expected = {row["start"] for row in primary["rows"] if row["date"] == pair[0]}
        assert independent_panel(pair, marks, bad) == expected
        for start, _, times, _, _ in audit.panel(pair, marks, bad, feasible)[:8]:
            prefix = times[:12]
            outcome = decode(prefix)
            assert (None if outcome is None else tuple(outcome)) == exhaustive(prefix), start
    cases = audit.evaluate(args, (read_marks, feasible, decode, classify, fit, phase_code))
    differences = []
    for left, right in zip(primary["rows"], cases, strict=True):
        if left != right:
            differences.append((left, right))
    if differences:
        raise AssertionError(f"{len(differences)} case disagreements; first {differences[0]}")
    if audit.summary(cases) != primary["summary"]:
        raise AssertionError("Aggregate mismatch")
    print(f"Independent replay agrees on {len(cases)} windows, edited classes and phase decisions.")


if __name__ == "__main__":
    main()
