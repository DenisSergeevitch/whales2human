"""Re-identify the April episode with every first click masked. Exploratory."""

import sys
from collections import Counter
from itertools import accumulate, pairwise
from pathlib import Path
from statistics import mean, median

sys.path.insert(0, str(Path(__file__).resolve().parent))
from runs import MS, date, read

TAG = "sw091b"
MAIN, OTHER = "sw091b002_13142", "sw091a003_15145"
SPREAD = 20 * MS


def mask(a):
    return tuple(accumulate(a.gaps, initial=a.t))[1:]


def compatible(s, t):
    return len(s) == len(t) == 4 and all(
        x < y and u < v and abs((y - x) - (v - u)) <= 2 * MS
        for (x, y), (u, v) in zip(pairwise(s), pairwise(t), strict=True)
    )


def assign(left, right):
    # Rows are opaque identifiers. Only clicks 2-5 enter matching.
    opts = [[j for j, (_, r) in enumerate(right) if compatible(s, r)] for _, s in left]
    if not all(opts):
        return
    order = sorted(range(len(left)), key=lambda i: len(opts[i]))
    used = {}

    def visit(k, lo, hi):
        if k == len(order):
            yield tuple(right[used[i]][0] for i in range(k))
            return
        i = order[k]
        for j in opts[i]:
            if j in used.values():
                continue
            d = right[j][1][0] - left[i][1][0]
            bot, top = (min(d, lo), max(d, hi)) if k else (d, d)
            if top - bot <= SPREAD:
                used[i] = j
                yield from visit(k + 1, bot, top)
                del used[i]

    yield from visit(0, 0, 0)


def scan(raw):
    def blind(v):
        return sorted(((a.row, mask(a)) for a in v), key=lambda p: p[1])

    focus = blind([a for a in raw[MAIN] if 2754 <= a.row <= 2769])
    n = len(focus)
    shortest = min(b[1][0] - a[1][0] for a, b in pairwise(focus))
    print("query", n, "minimum spacing of second clicks, ms", shortest / MS)
    assert n == 16 and shortest > SPREAD
    # An inversion would force a spread at least as large as the minimum.
    counts = Counter()
    answers = []
    for rec, v in raw.items():
        if rec.startswith(TAG):
            continue
        group = "same" if date(rec) == date(MAIN) else "wrong"
        counts[group, "block"] += 1
        if not all(a.gaps for a in v):
            counts[group, "no second"] += 1
            continue
        z = blind(v)
        for j in range(len(v) - n + 1):
            counts[group, "window"] += 1
            w = z[j : j + n]
            if not all(len(a) == 4 for _, a in w):
                continue
            counts[group, "all five"] += 1
            sol = list(assign(focus, w))
            # Independent ordered version using differences of offset vectors.
            delta = [
                [b - a for a, b in zip(s, t, strict=True)]
                for (_, s), (_, t) in zip(focus, w, strict=True)
            ]
            ordered = (
                all(max(abs(x - y) for x, y in pairwise(d)) <= 2 * MS for d in delta)
                and all(all(x < y for x, y in pairwise(t)) for _, t in w)
                and max(d[0] for d in delta) - min(d[0] for d in delta) <= SPREAD
            )
            assert sol == ([tuple(r for r, _ in w)] if ordered else [])
            for soln in sol:
                counts[group, "hit"] += 1
                answers.append(
                    (rec, [(p[0], q) for p, q in zip(focus, soln, strict=True)])
                )
    print("scan", sorted(counts.items()))
    for rec, pairs in answers:
        print("matched", rec, "first and last row pairs", pairs[0], pairs[-1])
    assert len(answers) == 1 and answers[0][0] == OTHER
    byrow = {c.row: c for v in raw.values() for c in v}
    return [(byrow[a], byrow[b]) for a, b in answers[0][1]]


def offset(pair, idx):
    a, b = map(mask, pair)
    return median(b[i] - a[i] for i in idx) / MS


def clusters(pairs, idx):
    values = [offset(p, idx) for p in pairs]
    z = sorted(values)

    def ss(x):
        m = mean(x)
        return sum((v - m) ** 2 for v in x)

    fits = sorted(
        (ss(z[:i]) + ss(z[i:]), i) for i in range(1, len(z)) if z[i - 1] < z[i]
    )
    _, i = fits[0]
    threshold = mean(z[i - 1 : i + 1])
    pred = [int(x > threshold) for x in values]
    conflicts = []
    for j in (0, 1):
        roles = [p[j].who for p in pairs]
        assert len(set(roles)) == 2
        conflicts.append(
            min(
                sum((a == r) != b for a, b in zip(roles, pred, strict=True))
                for r in set(roles)
            )
        )
    by_start = sorted(zip(pairs, pred, strict=True), key=lambda p: p[0][0].t)
    order = "".join("A" if q == by_start[0][1] else "B" for _, q in by_start)
    print(
        "clicks",
        tuple(k + 2 for k in idx),
        "best and second (ms^2,n)",
        [(round(a, 4), i) for a, i in fits[:2]],
        "gap ms",
        round(z[i] - z[i - 1], 4),
        "errors",
        conflicts,
        "pairs",
        " ".join(order[i : i + 2] for i in range(0, len(order), 2)),
    )


def transfer(raw):
    train = list(zip(raw["sw091b002_13101"], raw["sw091a003_15105"], strict=True))
    test = list(zip(raw[MAIN], raw[OTHER], strict=True))

    def diff(p):
        u, v = map(mask, p)
        if not u or len(u) != len(v):
            return None
        return offset(p, range(min(4, len(u))))

    for j in (0, 1):
        centers = {
            r: median(diff(p) for p in train if p[j].who == r and diff(p) is not None)
            for r in sorted({p[j].who for p in train})
        }
        assert len(centers) == 2
        print(
            "receiver",
            j,
            "calibration n",
            sum(diff(p) is not None for p in train),
            "centres ms",
            [round(x, 5) for x in centers.values()],
        )
        for v in [test, test[-16:]]:
            lost = [p[0].row for p in v if diff(p) is None]
            errors = [
                p[0].row
                for p in v
                if diff(p) is not None
                and min(centers, key=lambda r: abs(centers[r] - diff(p))) != p[j].who
            ]
            print(" test", len(v), "abstain", lost, "errors", errors)


if __name__ == "__main__":
    raw = read(sys.argv[1], "S19A")
    pairs = scan(raw)
    for idx in [range(4), (0, 2), (1, 3), (3,)]:
        clusters(pairs, idx)
    transfer(raw)
