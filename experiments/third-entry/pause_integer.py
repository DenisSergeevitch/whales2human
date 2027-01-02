"""Second clock for #4053. Use integer ticks, bisection and exact rational means."""
from bisect import bisect_right
from collections import defaultdict
from fractions import Fraction as F
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pause

S = 10**16
H = 4*S


def ticks(text):
    value = F(text) * S
    assert value.denominator == 1
    return int(value)


def reconstruct(records):
    # Each time maps to the set of original focal rows contributing a click.
    marks = defaultdict(set)
    for i, row in records:
        if not row["Focal"]:
            return None
        if row["Focal"] != "1.0":
            continue
        t = ticks(row["TsTo"])
        marks[t].add(i)
        for j in range(1, int(F(row["nClicks"]))):
            value = row.get("ICI" + str(j))
            if not value or ticks(value) <= 0:
                return None
            t += ticks(value)
            marks[t].add(i)
    return marks


def answer(points, start):
    j = bisect_right(points, start)
    if j == len(points) or points[j] > start + H:
        return 0, F(4)
    return 1, F(points[j] - start, S)


def reference(blocks, age):
    matches = []
    for key, limit, points in blocks:
        for j, u in enumerate(points):
            x = u + age
            if x + H >= limit:
                break
            if bisect_right(points, x) == j + 1:
                matches.append((x, key, answer(points, x)))
    return sorted(matches, reverse=True)


def forecast(matches):
    if matches:
        return tuple(sum(col, F(0))/len(col) for col in zip(*(m[2] for m in matches[:5])))


def check(expected, actual):
    if expected is None or actual is None:
        assert expected is actual
    else:
        assert len(expected) == len(actual)
        assert all(abs(F(x) - y) < F(1, 10**20) for x, y in zip(expected, actual))


def main(path):
    rows, bounds = pause.load(path)
    groups, original, others = pause.candidates(rows, bounds)
    # Share original eligibility. Recompute clocks, forecasts and row overlap from CSV fields.
    paired = pause.evaluate(groups, rows, original)
    repeat = pause.evaluate(groups, rows, others)
    data = defaultdict(list)
    for i, r in rows.items():
        data[r["Tag"], r["REC"], r["Bout"]].append((i, r))
    bank = defaultdict(list)
    for k, seq in data.items():
        points = reconstruct(seq)
        if points:
            bank[k[0]].append((k, max(ticks(r["TsTo"]) for _, r in seq), sorted(points)))
    band = defaultdict(list)
    supported = abstain = separated = 0
    originals = {r[1].line for r in original}
    for day, key, _, _, truth, predictions, _, i in paired + repeat:
        t = ticks(rows[i]["TsTo"])
        start = min(ticks(r["TsTo"]) for _, r in data[key])
        points = reconstruct([(n, r) for n, r in data[key] if ticks(r["TsTo"]) <= t + H])
        past = sorted(u for u in points if u < t)
        previous = [b for b in bank[key[0]] if b[1] < start and b[2][-1] < start]
        y, w = answer(sorted(points), t)
        check(truth, (y, w))
        age = t - past[-1]
        here = [reference([(key, t, past)], a) for a in [age, 0]]
        there = [reference(previous, a) for a in [age, 0]]
        older = [[m for m in mode if m[0] + H <= mode[4][0]] if len(mode) >= 5 else []
                 for mode in here]
        models = [forecast(m) for m in here + there]
        if all(len(m) >= 5 for m in older):
            models.extend(map(forecast, older))
        assert len(predictions) == len(models)
        for predicted, calculated in zip(predictions, models):
            check(predicted, calculated)
        if i in originals:
            continue
        if None in models[:2]:
            abstain += 1
            continue
        supported += 1
        if None in models:
            continue
        separated += len(models) == 6
        assert len(points[past[-1]]) == 1
        same = bool(y and points[past[-1]] & points[t + int(w*S)])
        errors = tuple(abs(m[1] - w) for m in models[:2])
        band[age * 2 < S, same].append((day, errors))
    print("All paired and repeat windows checked", len(paired), len(repeat))
    print("Other repeats with current forecasts, abstentions, two sets of five",
          supported, abstain, separated)
    assert (len(paired), len(repeat), supported, abstain, separated) == (69, 380, 346, 34, 107)
    assert sum(map(len, band.values())) == 266
    print("Age under 0.5, same row next, count, equal dates, pooled, sum pause minus zero")
    for key, sample in sorted(band.items()):
        by_day = defaultdict(list)
        for d, errors in sample:
            by_day[d].append(errors)
        equal = pause.average(pause.average(v) for v in by_day.values())
        pooled = pause.average(v for _, v in sample)
        total = (pooled[0] - pooled[1])*len(sample)
        print(*key, len(sample), pause.fmt(map(float, equal + pooled + (total,))))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
