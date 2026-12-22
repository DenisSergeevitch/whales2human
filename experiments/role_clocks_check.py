"""Independent extraction, raw-scale ridge replay and post hoc recoding check."""
import csv
import hashlib
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent / "galapagos-ocean/extensions/dominica"


def table(path, expected):
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"Unrecognized file: {path.name}")
    with path.open(encoding="utf-8-sig", newline="") as src:
        return list(csv.DictReader(src))


def rebuild(source):
    raw = table(source, "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    screen = table(ROOT / "retag_context.csv",
                   "dbd6385981db117d575a95a392780383fd48b57b8f88bed53fe865ec57a45eda")
    dates = table(ROOT / "deployments.csv",
                  "17cb8518603603691ff54dde4b3505e41c79c8f2ef67a47d6b1da7baaf3b6304")
    date = {d["tag"]: d["date"] for d in dates}
    ticks = [(r["Tag"], r["REC"], float(r["TsTo"])) for r in raw]
    multiplicity = Counter(ticks)
    # Stream across the sorted file. Reset state before the next usable row.
    prev = None
    samples = []
    cells = defaultdict(Counter)
    strata = defaultdict(list)
    for i in sorted(range(len(raw)), key=ticks.__getitem__):
        tag, rec, t = ticks[i]
        r, s = raw[i], screen[i]
        n = int(r["nClicks"])
        if (multiplicity[ticks[i]] > 1 or r["Focal"] not in {"0.0", "1.0"}
                or s["dual_credit"] != "0" or s["motion"] != "ok" or n not in range(2, 42)):
            prev = None
            continue
        gaps = [float(r["ICI"+str(j)] or 0.) for j in range(1, n)]
        length = sum(gaps)
        if min(gaps) <= 0 or abs(length-float(r["Duration"])) > 1e-4:
            prev = None
            continue
        if prev is None or prev[:2] != (tag, rec) or t - prev[2] > 10:
            trail, ends, latest_end = [], {}, -math.inf
            first = i
        prev = ticks[i]
        role = int(r["Whale"])
        if len(trail) == 3:
            (a, _, ae), (b, bt, be), (c, ct, ce) = trail
            if ae <= bt and be <= ct and ce <= t:
                u = t - ce
                gs = [math.log1p(u), math.log1p(ct-be), math.log(last_gap)]
                history = [1., c == 1, last_n, math.log(last_len),
                           len(set([a, b, c])), b == c, a == b == c]
                clocks = []
                if len(ends) == 2 and latest_end <= t:
                    v = t - next(end for key, end in ends.items() if key != c)
                    clocks = [math.exp(-u), math.log1p(v), math.exp(-v)]
                    cells[date[tag], first, c][b == c, role != c] += 1
                    strata[first, b == c].append((t, i+2))
                samples.append((i+2, date[tag], int(role != c), history, gs, clocks))
        trail = (trail + [(role, t, t+length)])[-3:]
        ends[role] = t+length
        latest_end = max(latest_end, t+length)
        last_len, last_n, last_gap = length, n, gaps[-1]
    check_context(cells)
    return samples, strata


def check_context(cells):
    by_day = defaultdict(list)
    n = 0
    totals = sum(cells.values(), Counter())
    print("switch table (repeat, switch)", dict(totals))
    for (day, _, _), freq in cells.items():
        a, b = freq[False, True], freq[True, True]
        m, s = a + freq[False, False], b + freq[True, False]
        if m and s:
            by_day[day].append((a*s-b*m)/(m*s))
            n += m+s
    diffs = [mean(v) for v in by_day.values()]
    print("matched", n, sum(map(len, by_day.values())), len(by_day),
          f"{mean(diffs):+.9f}", sum(d > 1e-12 for d in diffs), "positive dates")
    if n != 303 or len(by_day) != 13 or abs(mean(diffs)-.140575) > 1e-6:
        raise ValueError("Descriptive comparison failed to reproduce")


def fit(train):
    # Weighted raw cross products. Standardization is equivalent to penalizing
    # raw coefficients in proportion to each column's training variance.
    days = Counter(day for day, y, x in train)
    p = len(train[0][2])
    matrix = [[0.] * (p+1) for _ in range(p)]
    for day, y, x in train:
        weight = 1 / (len(days)*days[day])
        for row, u in zip(matrix, x):
            wu = weight*u
            for j, v in enumerate(x):
                row[j] += wu*v
            row[-1] += wu*y
    for i in range(1, p):
        variance = matrix[i][i] - matrix[0][i]**2 / matrix[0][0]
        matrix[i][i] += .05 * (variance if variance > 1e-12 else 1.)
    # Gauss-Jordan elimination with pivoting, including the intercept.
    for i in range(p):
        k = max(range(i, p), key=lambda j: abs(matrix[j][i]))
        matrix[i], matrix[k] = matrix[k], matrix[i]
        matrix[i] = [v/matrix[i][i] for v in matrix[i]]
        for j in range(p):
            if j != i:
                matrix[j] = [a-matrix[j][i]*b for a, b in zip(matrix[j], matrix[i])]
    return [r[-1] for r in matrix]


def risk(rows, two, code):
    data = []
    for _, day, y, history, gaps, clocks in rows:
        same = history[5]
        extra = {"base": [], "same": [x*same for x in gaps],
                 "mixed": [x*(1-same) for x in gaps], "copy": [same]}[code]
        data.append((day, y, history+gaps+(clocks if two else [])+extra))
    result = {}
    for test in sorted({d for d, _, _ in data}):
        beta = fit([t for t in data if t[0] != test])
        errors = []
        for day, y, features in data:
            if day == test:
                score = sum(a*b for a, b in zip(features, beta))
                errors.append((min(max(score, 0), 1)-y)**2)
        result[test] = mean(errors)
    return result


def main():
    all_rows, strata = rebuild(Path(sys.argv[1]))
    for two in (False, True):
        group = [r for r in all_rows if r[-1] or not two]
        n = len(group)
        positives = sum(r[2] for r in group)
        print("two" if two else "parent", n, positives)
        if (n, positives) != ((521, 265) if two else (970, 401)):
            raise ValueError("Count mismatch")
        baseline = risk(group, two, "base")
        for code in ("same", "mixed", "copy"):
            estimate = risk(group, two, code)
            delta = [baseline[d]-estimate[d] for d in baseline]
            jack = [(sum(delta)-x)/(len(delta)-1) for x in delta]
            print(code, f"{mean(baseline.values()):.9f} {mean(estimate.values()):.9f}",
                  f"{mean(delta):+.9f}", f"{sum(x>0 for x in delta)}/{len(delta)}",
                  f"[{min(jack):+.7f},{max(jack):+.7f}]")
            if code == "same":
                expected = (.127079238, .124617565) if two else (.133689674, .130607460)
                if any(abs(mean(result.values())-target) > 1e-8
                       for result, target in zip((baseline, estimate), expected)):
                    raise ValueError("Score mismatch")
                for day in baseline:
                    print(day, f"{baseline[day]:.7f}", f"{estimate[day]:.7f}")


    keyed = {r[0]: r for r in all_rows}
    current, lag, own = [], [], []
    for group in strata.values():
        ordered = sorted(group)
        for (t0, before), (t1, now) in zip(ordered, ordered[1:]):
            if t0 >= t1:
                raise ValueError("Lag not strictly earlier")
            item = keyed[now]
            current.append(item)
            lag.append((*item[:-1], item[-1][:1] + keyed[before][-1][1:]))
            own.append((*item[:-1], item[-1][:1]))
    print("past-only", len(current), "starts", sum(r[2] for r in current), "switches")
    expected = (.133480380, .134409842, .133595757, .133521191)
    tests = [(own, "base"), (lag, "base"), (current, "base"), (current, "same")]
    for (group, model), target in zip(tests, expected, strict=True):
        loss = mean(risk(group, True, model).values())
        print("loss", f"{loss:.9f}")
        if len(current) != 344 or abs(loss-target) > 1e-8:
            raise ValueError("Past-only comparison failed to reproduce")


if __name__ == "__main__":
    main()
