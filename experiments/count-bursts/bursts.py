"""T-4274. Adjacent click counts, fixed eligible edges, exact local moments."""

import argparse
import csv
import hashlib
import io
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from itertools import product
from math import sqrt
from pathlib import Path
from statistics import mean

import numpy as np
from scipy.stats import rankdata

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import finite  # noqa: E402

TABLE = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
PAIRS = "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"
MONTHS = {"מרץ": "03", "מאי": "05"}


@dataclass(frozen=True)
class Call:
    at: float
    length: float
    group: tuple
    count: int


@dataclass
class Panel:
    calls: list
    groups: dict
    steps: list
    edges: list
    size: tuple
    flagged: bool = False


def read(path, expected, lf=False):
    data = path.read_bytes()
    if lf:
        data = data.replace(b"\r\n", b"\n")
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"Expected SHA-256 {expected}")
    return list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"), newline="")))


def day(row):
    d, m, y = re.split("[-/]", row["Date"])
    return y, MONTHS.get(m, m), d


def category(step, length):
    if step is None:
        return 3
    gap = step - length
    return 0 if gap <= 0 else (1 if gap <= 5 else 2)


def panel(calls, flagged=False):
    groups = defaultdict(list)
    steps = [None] * len(calls)
    edges = []
    for i, x in enumerate(calls):
        groups[x.group].append(i)
        if i and x.group[:2] == calls[i - 1].group[:2]:
            steps[i - 1] = x.at - calls[i - 1].at
            if category(steps[i - 1], calls[i - 1].length) == 1:
                edges.append((int(calls[i - 1].group != x.group), i - 1, i))
    size = tuple(sum(kind == k for kind, _, _ in edges) for k in (0, 1))
    return Panel(calls, groups, steps, edges, size, flagged)


def sample(path):
    rows = read(path, TABLE)
    assert len(rows) == 3933
    tags = defaultdict(Counter)
    for row in rows:
        tags[day(row)][row["Tag"]] += 1
    chosen = {d: min(t, key=lambda a: (-t[a], a)) for d, t in tags.items()}
    ordered = defaultdict(list)
    losses = Counter()
    retained = set()
    for line, row in enumerate(rows, 2):
        d = day(row)
        if chosen[d] != row["Tag"]:
            losses["secondary"] += 1
        elif not row["Bout"]:
            losses["bout"] += 1
        elif not row["Whale"]:
            losses["role"] += 1
        elif float(row["Duration"] or 0) <= 0:
            losses["duration"] += 1
        else:
            group = row["REC"], row["Bout"], row["Whale"]
            call = Call(float(row["TsTo"] or 0), float(row["Duration"]),
                        group, int(float(row["nClicks"] or 0)))
            ordered[d].append(call)
            retained.add(line)
    pairs = read(HERE.parents[1] / "tools" / "coda-pairs.csv", PAIRS, lf=True)
    links = [(int(r["line"]), int(r["other_line"])) for r in pairs if r["table"] == "S19A"]
    together = sum(a in retained and b in retained for a, b in links)
    assert len(links) == 461 and together == 0
    print("rows, raw dates, dates, tags", len(rows), len({r["Date"] for r in rows}),
          len(tags), sum(map(len, tags.values())))
    print("excluded in turn", *(f"{k}={losses[k]}" for k in ["secondary", "bout", "role", "duration"]))
    print("kept, linked pairs tested and retained", len(retained), len(links), together)
    days = [panel(sorted(ordered[d], key=lambda c: (c.group[:2], c.at)),
                  chosen[d].endswith(("061b", "091a", "078c"))) for d in sorted(ordered)]
    cats = Counter(category(step, c.length) for p in days
                   for step, c in zip(p.steps, p.calls, strict=True))
    print("kept dates, gap counts <=0 eligible >5 last", len(days), *(cats[k] for k in range(4)))
    return days


def recount(x, y):
    """Integer twice-midrank by counts below minus counts above."""
    def centered(v):
        freq = Counter(v)
        score = {a: sum((int(a > b) - int(a < b)) * k for b, k in freq.items()) for a in freq}
        return np.array([score[a] for a in v], dtype=np.int64)
    a, b = centered(x), centered(y)
    if not a.any() or not b.any():
        return np.nan
    return int(a @ b) / sqrt(int(a @ a) * int(b @ b))


def rho(x, y):
    a, b = rankdata(x), rankdata(y)
    a -= a.mean()
    b -= b.mean()
    result = a @ b / (np.linalg.norm(a) * np.linalg.norm(b)) if a.any() and b.any() else np.nan
    check = recount(x, y)
    assert (np.isnan(check) and np.isnan(result)) or abs(result - check) < 1e-12
    return result


def reproduce(days):
    rng = np.random.default_rng(4168)
    panel_days, obs, base = [], [], []
    lost_edges = lost_corr = 0
    print("date equal different observed shuffle residual undefined_draws")
    for p in days:
        if min(p.size) < 6:
            lost_edges += 1
            continue
        indices = [np.array([(a, b) for label, a, b in p.edges if label == k]).T for k in range(2)]

        def score(v):
            a, b = [rho(v[i], v[j]) for i, j in indices]
            return a - b

        original = np.array([c.count for c in p.calls], dtype=float)
        value = score(original)
        shuffled = []
        for _ in range(400):
            changed = original.copy()
            for group in p.groups.values():
                changed[group] = original[rng.permutation(group)]
            result = score(changed)
            if np.isfinite(result):
                shuffled.append(result)
        if not np.isfinite(value):
            lost_corr += 1
            print("omitted", *p.size, "undefined correlation, undefined draws", 400 - len(shuffled))
            continue
        assert shuffled
        panel_days.append(p)
        obs.append(value)
        base.append(mean(shuffled))
        print(len(obs), *p.size, f"{value:.6f} {base[-1]:.6f} {value-base[-1]:.6f}",
              400 - len(shuffled))
    print("excluded dates by support, constant endpoint", lost_edges, lost_corr)
    residual = np.subtract(obs, base)
    result = len(obs), *(f"{x:.3f}" for x in [mean(obs), mean(base), mean(residual)])
    print("date means", *result, "agrees", result == (12, "0.684", "0.327", "0.357"))
    cutoff = abs(mean(residual)) - 1e-12
    hits = sum(abs(np.dot(residual, signs) / len(obs)) >= cutoff
               for signs in product([-1, 1], repeat=len(obs)))
    total = 2 ** len(obs)
    print("day sign flips, p, five-look bound", hits, total, hits / total, min(1, 5 * hits / total))
    print("panel calls, groups, edges", sum(len(p.calls) for p in panel_days),
          sum(len(p.groups) for p in panel_days), sum(len(p.edges) for p in panel_days))
    return panel_days


def broad(p):
    """Equal-count probability under assignments without replacement."""
    freq = {g: Counter(p.calls[i].count for i in idx) for g, idx in p.groups.items()}
    score = Fraction()
    for kind, i, j in p.edges:
        a, b = freq[p.calls[i].group], freq[p.calls[j].group]
        subtract = int(kind == 0)
        num = sum(k * (b[x] - subtract) for x, k in a.items())
        den = a.total() * (b.total() - subtract)
        score += (-1)**kind * Fraction(num, den * p.size[kind])
    return score


def assignments(p, offset, safe):
    slots = [(-1, c.count, c.count) for c in p.calls]
    attempted = locked = active = 0
    for group in p.groups.values():
        for i, j in zip(group[offset::2], group[offset + 1::2]):
            attempted += 1
            a, b = p.calls[i], p.calls[j]
            if safe and any(category(p.steps[k], a.length) != category(p.steps[k], b.length)
                            for k in (i, j)):
                locked += 1
                continue
            if a.count == b.count:
                continue
            slots[i] = (min(i, j), a.count, b.count)
            slots[j] = (min(i, j), b.count, a.count)
            active += 1
    return slots, (attempted, locked, active)


def match(p, offset, safe):
    slots, (attempted, locked, active) = assignments(p, offset, safe)
    edges = [(kind, slots[i], slots[j]) for kind, i, j in p.edges]
    touched = sum(bool(finite.variables(e)) for e in edges)
    return edges, (attempted, locked, active, touched)


def polynomial(edges, size):
    """Integer coefficients on products of independent fair signs."""
    coeff4 = Counter()
    for e in edges:
        keys = finite.variables(e)
        weight = (1 if e[0] == 0 else -1) * size[1 - e[0]]
        for x in finite.choices(keys):
            if not finite.agrees(e, x):
                continue
            for take in product([False, True], repeat=len(keys)):
                subset = tuple(k for k, yes in zip(keys, take, strict=True) if yes)
                sign = (-1)**sum(x[k] for k in subset)
                coeff4[subset] += sign * weight * (4 >> len(keys))
    scale = 4 * size[0] * size[1]
    obs = Fraction(sum(coeff4.values()), scale)
    avg = Fraction(coeff4.pop((), 0), scale)
    var = Fraction(sum(v*v for v in coeff4.values()), scale**2)
    return obs, avg, var


def covariance(edges, size):
    """A second calculation. Sum E[UV]-E[U]E[V] over incident edge pairs."""
    incident = defaultdict(list)
    values = []
    total = var = Fraction()
    for k, e in enumerate(edges):
        keys = finite.variables(e)
        scale = Fraction((-1)**e[0], size[e[0]])
        p = Fraction(sum(finite.agrees(e, x) for x in finite.choices(keys)), 2**len(keys))
        total += scale * p
        var += scale**2 * p * (1 - p)
        for i in {i for v in keys for i in incident[v]}:
            union = tuple(set(keys) | set(finite.variables(edges[i])))
            joint = sum(finite.agrees(e, x) and finite.agrees(edges[i], x)
                        for x in finite.choices(union))
            other_weight, other_p = values[i]
            var += 2 * scale * other_weight * (Fraction(joint, 2**len(union)) - p * other_p)
        values.append((scale, p))
        for v in keys:
            incident[v].append(k)
    a, b = finite.tallies(edges, {})
    return Fraction(a, size[0]) - Fraction(b, size[1]), total, var


def checked(p, offset, safe, small=False):
    edges, diagnostics = match(p, offset, safe)
    moments = polynomial(edges, p.size)
    assert moments == covariance(edges, p.size)
    if safe or small:
        law, peak = finite.distribution(edges, p.size, moments, verify=small)
    else:
        law, peak = {}, 0
    return moments, diagnostics, law, peak


def toy():
    finite.test_rounding()
    for y in (1, 3):
        for t in (0.25, 1.5, 6):
            sample = [(0, 0.1, 1, 3), (0.5, t, 1, y), (1, 0.1, 2, 1), (2, 0.2, 2, 4),
                      (3, 0.3, 1, 2), (4, 0.2, 2, 2), (5, 0.2, 1, 3), (6, 0.2, 1, y)]
            p = panel([Call(at, length, (0, 0, who), count) for at, length, who, count in sample])
            for offset, safe in product([0, 1], [True, False]):
                checked(p, offset, safe, small=True)
    print("24 artificial checks and rounding tests passed")


def show_scores(scores):
    avg = mean(o for o, _, _ in scores)
    base = mean(b for _, b, _ in scores)
    residual = avg - base
    var = sum(v for _, _, v in scores) / len(scores)**2
    tail = var / (var + residual**2) if residual > 0 else Fraction(1)
    print("D, E, residual, variance, upper bound",
          *(f"{float(x):.9f}" for x in [avg, base, residual, var, tail]))
    return residual, tail


def evaluate(days, offset, safe):
    print("phase", offset + 1, "preserve time", safe)
    results = [checked(p, offset, safe) for p in days]
    scores, counts, laws, peaks = zip(*results, strict=True)
    attempts, locked, active, touched = map(sum, zip(*counts, strict=True))
    coverage = Fraction(touched, sum(sum(p.size) for p in days))
    variable = sum(v > 1e-14 for _, _, v in scores)
    print("paired, locked, unlike mobile pairs, touched edges, fraction, variable dates",
          attempts, locked, active, touched, f"{float(coverage):.6f}", variable)
    r, bound = show_scores(scores)
    if safe:
        print("day D E R variance omission_R tail")
    positive = True
    largest = max(range(len(days)), key=lambda k: len(days[k].edges))
    for k, ((a, b, v), law) in enumerate(zip(scores, laws, strict=True)):
        omit = (len(scores)*r - a + b) / (len(scores) - 1)
        if safe:
            print(k + 1, *(f"{float(x):.8f}" for x in (a, b, a - b, v, omit, finite.tail(law))))
        positive &= omit > 0
        if k == largest:
            print("omit largest", k + 1, f"{float(omit):.8f}")
    if not safe:
        return
    support = coverage >= Fraction(1, 5) and variable >= 6
    passed = r >= Fraction(1, 20) and positive and bound <= Fraction(1, 20)
    print("support", support, "passes thresholds", passed)
    print("drop flagged dates")
    show_scores([s for p, s in zip(days, scores, strict=True) if not p.flagged])
    print("peak states", max(peaks))
    observed, tail, dist = finite.count_above(laws)
    print("dates above E, exact tail", observed, f"{float(tail):.10f}")
    print("counts law from zero", *(f"{dist[k]/dist.total():.10f}" for k in range(len(days) + 1)))
    grid, lo, hi = finite.bracket(laws)
    print("tail grid and bounds", grid, finite.outward(lo, False), finite.outward(hi, True))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("s19a", type=Path, help="Local copy of the S19A CSV")
    args = parser.parse_args()
    toy()
    days = reproduce(sample(args.s19a))
    print("flagged panel dates by ordinal", *(i for i, p in enumerate(days, 1) if p.flagged))
    print("mean broad exchange", f"{float(mean(broad(p) for p in days)):.9f}")
    print("matches by kind", *(sum(p.calls[i].count == p.calls[j].count for p in days
                                    for kind, i, j in p.edges if kind == k) for k in (0, 1)))
    for safe in [True, False]:
        for offset in [0, 1]:
            evaluate(days, offset, safe)


if __name__ == "__main__":
    main()
