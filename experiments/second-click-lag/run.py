"""Leave whole recording groups out. All model times are milliseconds."""
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass, replace
from decimal import Decimal as D
from hashlib import sha256
from itertools import accumulate, combinations, product
from pathlib import Path
from statistics import fmean, median
import sys

# One recorder per date. Merge neighboring dates and the two FORK recordings.
# Values are (group, on time, off time, pre-screen issue count).
VIEWS = {
    "sw106a": ("106", 9925, 30598, 2),
    "sw114b": ("114", 0, 23339, 0),
    "sw119a": ("119", 697, 33363, 1),
    "sw061b": ("061", 0, 26738, 52),
    "sw078a": ("FORK", 0, 35538, 9),
    "sw085a": ("FORK", 0, 34153, 15),
    "sw090a": ("090", 0, 36851, 13),
    "sw091b": ("090", 5373, 29500, 5),
    "sw097a": ("097", 0, 23060, 1),
    "sw100b": ("097", 0, 33917, 5),
    "sw103a": ("103", 0, 22118, 7),
    "sw115b": ("115", 0, 2908, 1),
    "sw134a": ("134", 0, 13194, 1),
}


@dataclass(frozen=True)
class Issue:
    tag: str
    block: tuple
    line: int
    p: D | int
    a: D | int
    count_a: int
    count_b: int
    lag: D | int

    @property
    def group(self):
        return VIEWS[self.tag][0]


@dataclass(frozen=True)
class Case:
    issue: Issue
    x: D | int
    y: D | float


def distance(i, j):
    return (abs(i.p - j.p) + abs(i.a - j.a)
            + 10 * (abs(i.count_a - j.count_a) + abs(i.count_b - j.count_b)))


def neighbors(cases):
    # Distances use only information visible at B's start.
    return {i.line: [j.line for j in sorted(
        (c.issue for c in cases if c.issue.group != i.group),
        key=lambda j: (distance(i, j), j.line))[:5]]
        for i in (c.issue for c in cases)}


def clip(value):
    return min(1000, max(0, value))


def forecast(i, train):
    history = i.p + median(c.y - c.issue.p for c in train)
    center = median(c.issue.lag for c in train)
    return i.p, clip(history), clip(history - (i.lag - center) / 4)


def evaluate(cases, links=None):
    if links is None:
        links = neighbors(cases)
    rows = {c.issue.line: c for c in cases}
    assert len(rows) == len(cases)
    scores = defaultdict(list)
    for c in cases:
        i = c.issue
        train = [rows[n] for n in links[i.line]]
        if not train:
            return {}
        assert all(t.issue.group != i.group for t in train)
        errors = tuple(float(abs(v - c.y)) for v in forecast(i, train))
        scores[i.group].append(errors)
    return dict(scores)


def means(scores):
    # Average within each held group before giving the groups equal weight.
    return tuple(fmean(fmean(row[j] for row in rows) for rows in scores.values())
                 for j in range(3))


def screen(scores):
    repeat, history, catch = means(scores)
    wins = sum(fmean(h - c for _, h, c in rows) > 0 for rows in scores.values())
    return catch <= 0.95 * min(history, repeat), wins


def simulate(draws=200):
    from random import Random
    rng = Random(27122026)
    hits = defaultdict(int)
    for _ in range(draws):
        shifts, panel = {}, []
        for tag, (group, _, _, n) in VIEWS.items():
            if n and group not in shifts:
                shifts[group] = rng.gauss(0, 10)
            for _ in range(n):
                line = len(panel) + 1
                i = Issue(tag, (line,), line, rng.randint(150, 300), rng.randint(150, 300),
                          rng.randint(0, 5), rng.randint(0, 5), rng.randint(5, 180))
                x = rng.randint(190, 310)
                panel.append(Case(i, x, i.p + shifts[group] + rng.gauss(0, 25)))
        for label, sample in (("all", panel),
                              ("no061", [c for c in panel if c.issue.group != "061"])):
            links = neighbors(sample)
            for slope in (0, 0.25, 0.5):
                cases = [replace(c, y=max(1, clip(c.y - slope * (c.issue.lag - 92.5))))
                         for c in sample]
                scores = evaluate(cases, links)
                ok, wins = screen(scores)
                hits[label, slope] += int(ok and 2 * wins > len(scores))
    for (label, slope), n in hits.items():
        print(f"{label} shortening {slope:.2f}: {n}/{draws} passed both margins and majority")


PINS = {
    "retag.csv": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "dialogues.csv": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
}


def rows(root, name):
    data = (root / name).read_bytes()
    if sha256(data).hexdigest() != PINS[name]:
        raise ValueError(f"Input version mismatch: {name}")
    return csv.DictReader(data.decode("utf-8-sig").splitlines())


@dataclass(frozen=True)
class Start:
    at: D
    line: int
    role: str
    gap: D

    def visible(self, deadline):
        return self.gap > 0 and self.at + self.gap <= deadline


def gap(value):
    d = D(value or 0)
    return d if d.is_finite() and 0 < d <= 1 else D(0)


def read(root):
    sections = defaultdict(set)
    for r in rows(root, "dialogues.csv"):
        if r["REC"].startswith("sw061b"):
            sections[D(r["TsTo"])].add(r["REC"])
    raw, fixed, records = defaultdict(list), defaultdict(list), {}
    for line, r in enumerate(rows(root, "retag.csv"), 2):
        tag, rec, bout = r["Tag"], r["REC"], r["Bout"]
        if tag not in VIEWS:
            continue
        k = Start(D(r["TsTo"]), line, r["Focal"], gap(r["ICI1"]))
        raw[tag, rec, bout].append(k)
        if rec == "sw061b00":
            rec, = sections[k.at]
        fixed[tag, rec, bout].append(k)
        records[line] = r
    return raw, fixed, records


def issues(block, starts, tally):
    seq = sorted(starts, key=lambda k: (k.at, k.line))
    freq = Counter(k.at for k in seq)
    last = {}
    for j, b in enumerate(seq):
        p = last.get("1.0")
        last[b.role] = b
        if not j or b.role != "1.0":
            continue
        a = seq[j - 1]
        s, t = a.at, b.at
        if a.role != "0.0" or freq[s] != 1 or freq[t] != 1 or not D(".003") < t - s <= 1:
            continue
        tally["close"] += 1
        if a.visible(t):
            continue
        tally["early"] += 1
        if not p or freq[p.at] != 1 or p.at < s - 60 or not p.visible(s):
            continue
        tally["history"] += 1
        # The adjacent A itself is not part of the history before s.
        prior = seq[:j - 1]
        old_a = next((k for k in reversed(prior) if k.role == "0.0"), None)
        previous = old_a.gap if old_a and old_a.at >= s - 60 and old_a.visible(s) else p.gap
        counts = Counter(k.role for k in prior if k.at >= s - 30)
        i = Issue(block[0], block, b.line, 1000 * p.gap, 1000 * previous,
                  counts["0.0"], counts["1.0"], 1000 * (t - s))
        yield i, p, a, b


def clicks(k, records):
    r = records[k.line]
    n = int(D(r["nClicks"]))
    if 2 <= n <= 41:
        gaps = [gap(r[f"ICI{j}"]) for j in range(1, n)]
        if all(gaps):
            return list(accumulate(gaps, initial=k.at))
    return []


def exclusion(p, a, b, records):
    ac, bc = clicks(a, records), clicks(b, records)
    if not ac or not bc:
        return "incomplete"
    _, on, off, _ = VIEWS[records[b.line]["Tag"]]
    if p.at < on or max(ac[-1], bc[-1]) >= off:
        return "attachment"
    if any(abs(u - v) <= D(".003") for u in ac for v in bc):
        return "shared"
    if len(ac) == len(bc):
        delays = [v - u for u, v in zip(ac, bc)]
        if max(delays) - min(delays) <= D(".002"):
            return "copy"
    return ""


def collect(root):
    raw, fixed, records = read(root)
    cnt = Counter()
    by_tag = Counter(i.tag for key, seq in raw.items() for i, *_ in issues(key, seq, cnt))
    assert (cnt["close"], cnt["early"], cnt["history"]) == (284, 119, 112)
    assert all(by_tag[tag] == vals[3] for tag, vals in VIEWS.items())
    print("literal", dict(cnt))
    tally, losses = Counter(), Counter()
    broad, primary, first = [], [], []
    for key, seq in fixed.items():
        kept = False
        for i, p, a, b in issues(key, seq, tally):
            # Replay the decision with every future start and second mark hidden.
            past = [k if k.visible(b.at) else replace(k, gap=D(0))
                    for k in seq if k.at <= b.at]
            replay = [u for u, *_ in issues(key, past, Counter()) if u.line == i.line]
            assert replay == [i]
            if not b.gap or not a.gap:
                losses["missing B" if not b.gap else "missing A"] += 1
                continue
            c = Case(i, 1000 * a.gap, 1000 * b.gap)
            broad.append(c)
            why = exclusion(p, a, b, records)
            if why:
                losses[why] += 1
                continue
            primary.append(c)
            if not kept:
                first.append(c)
                kept = True
    print("restored", dict(tally), "cutoff checks", tally["history"], "losses", dict(losses))
    print("tag broad primary first")
    for tag in VIEWS:
        print(tag, *(sum(c.issue.tag == tag for c in sample)
                     for sample in (broad, primary, first)))
    return broad, primary, first


def separation(c, y):
    return abs(c.issue.lag + y - c.x)


def swaps(cases):
    # Use no endpoint twice. Each donor comes from a different block.
    edges = []
    for a, b in combinations(sorted(cases, key=lambda c: c.issue.line), 2):
        i, j = a.issue, b.issue
        delta = abs(i.p - j.p)
        if i.tag == j.tag and i.block != j.block and delta <= 30:
            edges.append((delta, i.line, j.line, a, b))
    used, scores = set(), defaultdict(list)
    for _, u, v, a, b in sorted(edges):
        if u in used or v in used:
            continue
        used.update((u, v))
        for c, donor in ((a, b), (b, a)):
            scores[c.issue.group].append((0, separation(c, c.y), separation(c, donor.y)))
    return scores


def show(label, scores):
    n = sum(map(len, scores.values()))
    if not scores:
        print(label, "insufficient groups")
        return
    p, h, c = means(scores)
    print(f"{label:13} {n:3} {len(scores):2} {p:10.6f} {h:10.6f} {c:10.6f} {h-c:+10.6f}")


def strength(cases):
    """Best possible fixed coefficient, allowing even the test data to choose it."""
    from fractions import Fraction as F

    links = neighbors(cases)
    lookup = {c.issue.line: c for c in cases}
    sizes = Counter(c.issue.group for c in cases)
    baseline = means(evaluate(cases, links))
    minima = {}
    for model in ("history", "repeat"):
        terms = []
        knots = {F(0), F(1)}
        for c in cases:
            i = c.issue
            train = [lookup[n] for n in links[i.line]]
            anchor = F(i.p)
            if model == "history":
                anchor += median(F(j.y - j.issue.p) for j in train)
            delta = F(i.lag) - median(F(j.issue.lag) for j in train)
            y = F(c.y)
            terms.append((anchor, delta, y, sizes[i.group]))
            if delta:
                for v in (0, y, 1000):
                    k = (anchor - v) / delta
                    if 0 < k < 1:
                        knots.add(k)

        def loss(k):
            return sum(abs(clip(h - k*d) - y) / n for h, d, y, n in terms) / len(sizes)

        # An affine piece between neighboring knots has its minimum at an end.
        best, k = min((loss(k), k) for k in knots)
        zero, quarter = loss(F(0)), loss(F(1, 4))
        assert abs(float(zero) - baseline[1 if model == "history" else 0]) < 1e-9
        if model == "history":
            assert abs(float(quarter) - baseline[2]) < 1e-9
        print(f"{model} n={len(cases)} knots={len(knots)} zero={float(zero):.6f} "
              f"quarter={float(quarter):.6f} best={float(best):.6f} k={k} "
              f"gain={float(100*(1-best/zero)):.4f}%")
        minima[model] = (zero, best)
    floor = min(v[0] for v in minima.values()) * F(95, 100)
    print(f"must reach {float(floor):.6f} ms, passes:",
          {model: best <= floor for model, (_, best) in minima.items()})


def analyze(root):
    broad, primary, first = collect(root)
    print("sample          n  g     repeat    history   catch-up       gain (ms)")
    full = evaluate(primary)
    show("broad", evaluate(broad))
    show("primary", full)
    show("first", evaluate(first))
    for group, rows in full.items():
        show(group, {group: rows})
    for group in full:
        show("omit " + group, evaluate([c for c in primary if c.issue.group != group]))

    passed, wins = screen(full)
    effects = [fmean(h - c for _, h, c in rows) for rows in full.values()]
    flips = sum(sum(a*b for a, b in zip(signs, effects)) >= sum(effects)
                for signs in product((-1, 1), repeat=len(effects)))
    print("both margins", passed, "group wins", wins, "flips", flips, "/", 2**len(full))
    errors = [r for rows in full.values() for r in rows]
    print("row weights (ms): %.6f %.6f %.6f" % tuple(map(fmean, zip(*errors))))
    print("row wins over history", sum(c < h for _, h, c in errors),
          "ties", sum(c == h for _, h, c in errors))
    # Within March 2, index the primary cases in the order they were emitted.
    march = [(h - c, j) for j, (_, h, c) in enumerate(full["061"], 1)]
    for gain, j in (min(march), max(march)):
        print(f"March 2 case {j} change in accuracy {gain:+.3f} ms")
    closer = ties = reversals = 0
    sep = defaultdict(list)
    for c in primary:
        lag = c.issue.lag
        after = separation(c, c.y)
        closer += after < lag
        ties += after == lag
        reversals += lag + c.y < c.x
        sep[c.issue.group].append((0, lag, after))
    print("closer", closer, "ties", ties, "reversals", reversals)
    print("first and second separation (ms): %.6f %.6f" % means(sep)[1:])
    matched = swaps(primary)
    if matched:
        print("swap pairs", sum(map(len, matched.values())) // 2, "groups", len(matched))
        print("real and swapped (ms): %.6f %.6f" % means(matched)[1:])
    else:
        print("no matched pairs")

    print("Post-score bounds")
    strength(primary)
    strength([c for c in primary if c.issue.group != "061"])


if __name__ == "__main__":
    if sys.argv[1:] == ["--simulate"]:
        simulate()
    elif len(sys.argv) == 2:
        analyze(Path(sys.argv[1]))
    else:
        raise SystemExit("Pass --simulate or a directory with retag.csv and dialogues.csv")
