"""Attempts to break the planned result. Everything here was chosen after the score.

  python3 -I checks.py CARIBBEAN.xlsx MEDITERRANEAN.csv
"""
import collections
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
import five_six as f


def ranks(x, s):
    """Rank inside the stratum, from 0 to 1."""
    out = []
    for a, k in zip(x, s):
        v = [b for b, q in zip(x, s) if q == k]
        out.append((sum(b < a for b in v) + .5 * (sum(b == a for b in v) - 1)) / max(1, len(v) - 1))
    return out


def ok(units, least=3):
    c = collections.Counter(k[0] for k in units)
    return [k for k in units if c[k[0]] >= least]


def halves(rows, rng, bar, splits=1000):
    """Dates of each group in two random halves. Fives of a half with sixes of the same half and of the other."""
    per = f.by_group(rows)
    dates = {k: sorted({r[2] for r in per[k]}) for k in per}
    pairs = []
    for _ in range(splits):
        t = {}
        for k, d in dates.items():
            if len(d) < 2:
                continue
            d = d[:]
            rng.shuffle(d)
            first = set(d[:len(d) // 2])
            t[k] = {(n, h): [r[4] for r in per[k] if len(r[4]) == n - 1 and (r[2] in first) == h] for n in (5, 6) for h in (True, False)}
        use = ok([k for k in sorted(t) if all(len(v) >= bar for v in t[k].values())])
        if len(use) < 6:
            continue
        s = [k[0] for k in use]
        m = {q: [f.mean([f.lean(g) for g in t[k][q]]) for k in use] for q in ((5, True), (5, False), (6, True), (6, False))}
        same = f.mean([f.link(m[5, h], m[6, h], s) for h in (True, False)])
        cross = f.mean([f.link(m[5, h], m[6, not h], s) for h in (True, False)])
        pairs.append((same, cross, f.link(m[5, True], m[5, False], s), f.link(m[6, True], m[6, False], s), len(use)))
    if not pairs:
        return print(f"  bar {bar}: no usable split")
    a = [f.mean([p[i] for p in pairs]) for i in range(5)]
    print(f"  bar {bar}: {len(pairs)} of {splits} splits, {a[4]:.1f} groups on average: same dates {a[0]:+.2f}, other dates {a[1]:+.2f}; fives with fives of other dates {a[2]:+.2f}, sixes with sixes {a[3]:+.2f}")


def gap(rows, rng, bar, splits=60, draws=1000):
    """Same dates minus other dates, with whole groups redrawn inside clans."""
    per, sets = f.by_group(rows), []
    while len(sets) < splits:
        m = {}
        for k in sorted(per):
            d = sorted({r[2] for r in per[k]})
            if len(d) < 2:
                continue
            rng.shuffle(d)
            first = set(d[:len(d) // 2])
            v = {(n, h): [f.lean(r[4]) for r in per[k] if len(r[4]) == n - 1 and (r[2] in first) == h] for n in (5, 6) for h in (True, False)}
            if all(len(q) >= bar for q in v.values()):
                m[k] = {q: f.mean(a) for q, a in v.items()}
        sets.append(m)
    names = sorted({k for m in sets for k in m})
    out = []
    for _ in range(draws):
        pick = []
        for c in sorted({k[0] for k in names}):
            q = [k for k in names if k[0] == c]
            pick += [rng.choice(q) for _ in q]
        d = []
        for m in sets[:20]:
            use = [k for k in pick if k in m]
            z = [k[0] for k in use]
            if len(set(use)) < 6:
                continue
            for h in (True, False):
                a = [m[k][5, h] for k in use]
                d.append(f.link(a, [m[k][6, h] for k in use], z) - f.link(a, [m[k][6, not h] for k in use], z))
        if d:
            out.append(f.mean(d))
    print(f"  bar {bar}: same dates minus other dates, 95% when groups are redrawn {f.quantile(out, .025):+.2f} to {f.quantile(out, .975):+.2f}")


def days(rows, rng, bar):
    """Dates of one group as units. Between groups, and inside a group after its own means are taken off."""
    t = f.full([(r[0], r[1] + "|" + str(r[2]), *r[2:]) for r in rows])
    keep = [k for k in sorted(t) if min(len(t[k][5]), len(t[k][6])) >= bar]
    group = [k[1].split("|")[0] for k in keep]
    c = collections.Counter(group)
    many = [i for i, g in enumerate(group) if c[g] > 1]
    x, y = f.leans(keep, t)
    s = [group[i] for i in many]
    r, p = f.test([x[i] for i in many], [y[i] for i in many], s, rng)
    print(f"  bar {bar}: {len(many)} dates of {len(set(s))} groups, link inside groups {r:+.3f}, p {p:.4f}")
    one = [i for i, g in enumerate(group) if c[g] == 1]
    print("     groups:", ", ".join(f"{g} {n}" for g, n in sorted(collections.Counter(s).items())))
    # miscounts of the day: sixes come from another date of the group, then some fives of the own date gain a click
    for rate in (f.EXTRA, .05, .1):
        v = [f.link(*f.wrong([keep[i] for i in many], t, s, "extra click", rate, rng), s) for _ in range(500)]
        print(f"     no link, {rate:.1%} extra clicks: mean {f.mean(v):+.2f}, reach the observed link in {f.mean([a >= r for a in v]):.1%}")
    less = {k: {5: t[k][5], 6: [g for g in t[k][6] if not f.grown(g, t[k][5])]} for k in keep}
    use = [i for i in many if len(less[keep[i]][6]) >= bar]
    c = collections.Counter(group[i] for i in use)
    use = [i for i in use if c[group[i]] > 1]
    x, y = f.leans([keep[i] for i in use], less)
    print("     without sixes that could be a five of that date plus a click: %d dates, %+.3f, p %.4f" % (len(use), *f.test(x, y, [group[i] for i in use], rng)))


def main():
    rows, rng = f.load(), random.Random(f.SEED + 1)
    keep, t = f.table(rows)
    s = [k[0] for k in keep]
    x, y = f.leans(keep, t)
    print("ranks inside clans: %+.3f, p %.4f" % f.test(ranks(x, s), ranks(y, s), s, rng))
    med = [[f.quantile([f.lean(g) for g in t[k][n]], .5) for k in keep] for n in (5, 6)]
    print("medians instead of means: %+.3f, p %.4f" % f.test(*med, s, rng))
    cx, cy = f.centred(x, s), f.centred(y, s)
    weight = sorted(range(len(keep)), key=lambda i: -cx[i] * cy[i])
    for n in (3, 5):
        left = [i for i in range(len(keep)) if i not in weight[:n]]
        r, p = f.test([x[i] for i in left], [y[i] for i in left], [s[i] for i in left], rng)
        print(f"without the {n} groups that carry most ({', '.join(keep[i][1] for i in weight[:n])}): {r:+.3f}, p {p:.4f}")
    dates = collections.defaultdict(set)
    for r in rows:
        dates[r[:2]].add(r[2])
    for name, use in (("groups met on one date", [k for k in keep if len(dates[k]) == 1]), ("groups met on more dates", [k for k in keep if len(dates[k]) > 1])):
        f.show(name, ok(use), t, rng)
    print("random halves of a group's dates")
    for bar in (3, 5, 10):
        halves(rows, rng, bar)
        if bar < 10:
            gap(rows, rng, bar)
    print("dates of one group against each other")
    for bar in (3, 5, 10):
        days(rows, rng, bar)
    print("other ways to read the rhythm")
    lean = f.lean
    f.lean = lambda g: __import__("math").log(g[0] / (sum(g[1:]) / (len(g) - 1)))
    f.show("first gap over the rest", keep, t, rng)
    f.lean = lambda g: __import__("math").log(sum(g) / len(g))
    f.show("speed (mean gap)", keep, t, rng)
    f.lean = lean
    for low, high in ((.7, 1.5), (.8, 1.25)):
        near = {k: {n: [g for g in t[k][n] if all(low <= a / f.quantile(g[:-1], .5) <= high for a in g[:-1])] for n in (5, 6)} for k in keep}
        use = ok([k for k in keep if min(len(near[k][5]), len(near[k][6])) >= f.LEAST])
        f.show(f"earlier gaps {low} to {high} of their median", use, near, rng)
    print("extra clicks: share of worlds without a link that reach the observed one")
    r = f.link(x, y, s)
    for rate in (.027, .05, .1, .2):
        v = [f.link(*f.wrong(keep, t, s, "extra click", rate, rng), s) for _ in range(1000)]
        print(f"  {rate:.1%}: {f.mean([a >= r for a in v]):.1%}")
    for bar in (5, 15, 20):
        f.LEAST = bar
        k2, t2 = f.table(rows)
        f.show(f"bar of {bar} codas", ok(k2), t2, rng)
    f.LEAST = 10


if __name__ == "__main__":
    main()
