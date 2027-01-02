"""Does the product of six published survival rates add to the minimum?"""
from bisect import bisect_left
from collections import Counter, defaultdict
from csv import DictReader
from dataclasses import dataclass
from fractions import Fraction as F
from hashlib import sha256
from io import StringIO
from itertools import combinations, combinations_with_replacement
from math import floor, prod
from pathlib import Path
from statistics import mean

BASE = Path(__file__).resolve().parents[1] / "six-in-mixtures"
PINS = {
    "model": "ed77bb13a220b3a1cf46366e43ed13df98cf522701365b400cb8cd27ea2e9ec0",
    "outcomes": "c872a9cfaea22698082c1015d52857292639aa232648818ad08877a06db78d4a",
    "counts": "6ae699990c035a82c55e885bfb99e7f00eeebc7ae2e5bc43a92a36298283e88d",
    "forecasts": "f64a7dbe086932bfe9a764ede3586c19ea05a62501cafba05d2cc4bac783238f",
    "held": "1d1e33119fd3bc2ccace3977edee38049025694ea0aac77403af871cef2f58fd",
}
TOL = F("0.00000000005001")


def read(stem):
    data = (BASE / (stem+".csv")).read_bytes().replace(b"\r\n", b"\n")
    assert sha256(data).hexdigest() == PINS[stem]
    return list(DictReader(StringIO(data.decode())))


def reference():
    model = read("model")
    total, kept = [sum(int(r[k]) for r in model) for k in ("marks", "kept")]
    assert (total, kept) == (3828, 3214)
    p = F(kept, total)
    rates = [p] + [(int(r["kept"])+2*p)/(int(r["marks"])+2) for r in model]
    assert len(set(rates)) == 12
    train = [r for r in read("counts") if r["mode"] == "main"]
    c = mean(int(r["intact"])/int(r["histories"]) for r in train)
    outcomes = read("outcomes")
    holdout, commitments = read("held"), read("forecasts")
    assert len(set(r["week"] for r in holdout)) == len(commitments) == 18
    assert len(train) == 36 and len(outcomes) == 1073
    assert sum(int(r["intact"]) for r in outcomes) == 608
    data, scores = {}, []
    for i, (file, claim) in enumerate(zip(holdout, commitments, strict=True), 1):
        assert file["recording"] == claim["recording"] and int(file["pair"]) == (i+1)//2
        rows = [r for r in outcomes if int(r["clip"]) == i]
        assert len(rows) == int(file["histories"]) == int(claim["histories"])
        js = [int(r["j"]) for r in rows]
        assert js == sorted(set(js)) and min(js) >= 5 and max(js) < int(file["marks"])
        lines = "".join(f"{r['j']},{c:.10f},{r['P']},{float(r['D']):.10f},{float(p)**6:.10f}\n"
                        for r in rows)
        assert sha256(lines.encode()).hexdigest() == claim["predictions_sha256"]
        scores.append([mean((prediction(r)-int(r["intact"]))**2 for r in rows)
                       for prediction in (lambda r: c, lambda r: float(r["P"]))])
        data[i] = rows
    brier = [round(mean(v), 7) for v in zip(*scores)]
    print("18 commitments verified, 608 of 1073, Brier C P", brier)
    assert brier == [0.2585693, 0.1352058]
    return data, sorted(rates)


def compatible(rates, targets):
    # All unordered six-factor products, with exact rounding bounds.
    table = {x: set() for x in targets}
    ordered = sorted(targets)
    for values in combinations_with_replacement(rates, 6):
        p = prod(values)
        i = bisect_left(ordered, p-TOL)
        while i < len(ordered) and ordered[i] <= p+TOL:
            table[ordered[i]].add(values)
            i += 1
    # All target values are at least 1e-10 apart. A slack near an
    # exact midpoint could fit two, so check neighbouring grid cells too.
    triples = [(v, prod(v)) for v in combinations_with_replacement(rates, 3)]
    check = {x: set() for x in targets}
    for (u, a), (v, b) in combinations_with_replacement(triples, 2):
        k = floor(a*b*10**10)
        for number in (k, k+1):
            q = F(number, 10**10)
            if q in targets and abs(a*b-q) <= TOL:
                check[q].add(tuple(sorted(u+v)))
    assert check == table
    return table


@dataclass(frozen=True)
class Run:
    j: int
    prob: F
    hard: int
    y: int
    low: F | None
    count: int | None


def single(xs):
    return next(iter(xs)) if len(xs) == 1 else None


def attach(data, lookup):
    out, cells = defaultdict(list), Counter()
    for clip, records in data.items():
        for r in records:
            p = F(r["P"])
            sets = lookup[p]
            low = single({v[0] for v in sets})
            count = single({v.count(v[0]) for v in sets}) if low is not None else None
            cells[len(sets), low is not None, count is not None] += 1
            out[clip].append(Run(int(r["j"]), p, int(r["D"]), int(r["intact"]), low, count))
    print("distinct printed products", len(lookup), "coverage", sorted(cells.items()))
    return out


def early(rows):
    out = []
    for r in rows:
        if not out or r.j-out[-1].j >= 6:
            out.append(r)
    return out


def compare(rows, repeated):
    def eligible(a, b):
        return (a.j+6 <= b.j and a.low is not None and a.low == b.low and a.hard == b.hard
                and (not repeated or a.count is not None and a.count == b.count))
    candidates = [(a, b) for a, b in combinations(rows, 2) if eligible(a, b)]
    signs = Counter()
    for a, b in candidates:
        if a.y != b.y:
            diff = (a.y-b.y)*(a.prob-b.prob)
            signs[(diff > 0)-(diff < 0)] += 1
    # Check independently by looking up earlier histories by minimum.
    prior = defaultdict(list)
    oracle = Counter()
    for b in rows:
        if b.low is None or (repeated and b.count is None):
            continue
        block = prior[b.low, b.hard, b.count if repeated else 0]
        for a in block:
            if b.j-a.j > 5 and a.y != b.y:
                good, bad = (a, b) if a.y else (b, a)
                oracle[(good.prob > bad.prob)-(good.prob < bad.prob)] += 1
        block.append(b)
    assert oracle == signs
    return len(candidates), signs


def credit(counts):
    return F(2*counts[1]+counts[0], 2*sum(counts.values()))


def order(clips, title, repeated=False):
    print(title)
    pairs, total, n = defaultdict(list), Counter(), 0
    for i, rows in clips.items():
        matched, counts = compare(rows, repeated)
        if title == "primary":
            print("clip", i, "candidates", matched, "W/T/L", counts[1], counts[0], counts[-1])
        total.update(counts)
        n += matched
        if counts:
            pairs[(i+1)//2].append(credit(counts))
    print("candidates", n, "informative", sum(total.values()),
          "W/T/L", total[1], total[0], total[-1])
    if not pairs:
        return
    balanced = {p: mean(v) for p, v in pairs.items()}
    print("pair rates", {p: round(float(v), 5) for p, v in balanced.items()})
    pooled, macro = credit(total), mean(balanced.values())
    print("clips", sum(map(len, pairs.values())), "pairs", len(pairs),
          "pooled", float(pooled), "balanced", float(macro))
    if len(pairs) < 2:
        return
    leave = [mean(v for i, v in balanced.items() if p != i) for p in pairs]
    print("pair deletion", float(min(leave)), float(max(leave)))
    if title == "primary":
        if len(pairs) < 6 or sum(total.values()) < 100:
            print("unresolved")
        else:
            print("passes", macro >= F(3, 5) and min(pooled, *leave) > F(1, 2))


def calibrate(points):
    # Weighted isotonic regression followed by linear interpolation.
    totals = defaultdict(lambda: [F(0), F(0)])
    for x, y, w in points:
        totals[x][0] += y*w
        totals[x][1] += w
    xs = sorted(totals)
    stack = []
    for x in xs:
        num, den = totals[x]
        stack.append((num, den, 1))
        while len(stack) >= 2:
            a, b, i = stack[-2]
            c, d, j = stack[-1]
            if a*d <= b*c:
                break
            stack[-2:] = [(a+c, b+d, i+j)]
    ys = [a/b for a, b, n in stack for _ in range(n)]

    def predict(x):
        i = bisect_left(xs, x)
        if i == 0 or i == len(xs):
            return ys[0] if i == 0 else ys[-1]
        return ys[i-1]+(ys[i]-ys[i-1])*(x-xs[i-1])/(xs[i]-xs[i-1])
    return predict


def forecast(clips):
    if any(r.low is None for rows in clips.values() for r in rows):
        print("abstain on probability check")
        return
    print("pair Brier published, calibrated minimum, calibrated product")
    all_scores = []
    for p in range(1, 10):
        test = [2*p-1, 2*p]
        train = [rows for i, rows in clips.items() if i not in test]

        def fit(k):
            return calibrate((getattr(r, k), r.y, F(1, len(rows))) for rows in train for r in rows)
        low, full = fit("low"), fit("prob")
        scores = [mean(mean((float(f(r))-r.y)**2 for r in clips[i]) for i in test)
                  for f in (lambda r: r.prob, lambda r: low(r.low), lambda r: full(r.prob))]
        all_scores.append(scores)
        print(p, *(round(s, 6) for s in scores))
    print("overall", *(round(mean(s), 7) for s in zip(*all_scores)))


def main():
    fit = calibrate([(0, 1, 1), (0, 0, 1), (1, 0, 2), (3, 1, 1)])
    assert [fit(x) for x in (-1, 0, 1, 2, 4)] == [F(1, 4)]*3+[F(5, 8), 1]
    rows, rates = reference()
    targets = {F(r["P"]) for block in rows.values() for r in block}
    lookup = compatible(rates, targets)
    data = attach(rows, lookup)
    order(data, "primary")
    order({i: early(block) for i, block in data.items()}, "earliest")
    order(data, "same multiplicity", True)
    forecast(data)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions to retain replay checks")
    main()
