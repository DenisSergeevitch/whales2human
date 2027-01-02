"""Added after the first run, not in the plan: how alike are neighbouring rows in click count?

Usage: python3 -I neighbours.py <path to rsos211737_si_002.xlsx>
For each place and date with 20 rows or more: Spearman correlation between the click
count of a row and of the next row, minus its mean over 1,000 shuffles of that day.
Then the mean over days. Given for three sets of years of sheet FULL, in sheet order.
A second score uses only neighbours inside one recording (10 pairs or more) and
shuffles inside each recording.
Standard library only. Seed 20270102.
"""
import sys, random, collections, importlib.util, pathlib

spec = importlib.util.spec_from_file_location("check", pathlib.Path(__file__).with_name("check.py"))


def ranks(v):
    order = sorted(range(len(v)), key=lambda i: v[i]); r = [0.0] * len(v); i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and v[order[j + 1]] == v[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def pearson(a, b):
    n = len(a); ma = sum(a) / n; mb = sum(b) / n
    sa = sum((x - ma) ** 2 for x in a); sb = sum((y - mb) ** 2 for y in b)
    if sa == 0 or sb == 0:
        return None
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / (sa * sb) ** 0.5


def lag1(counts, keep):
    a = [counts[i] for i in range(len(counts) - 1) if keep[i]]
    b = [counts[i + 1] for i in range(len(counts) - 1) if keep[i]]
    if len(a) < 10:
        return None
    return pearson(ranks(a), ranks(b))


def score(groups, within_only, rng, nperm=1000):
    out = []
    for g, rows in groups.items():
        if len(rows) < 20:
            continue
        counts = [int(float(r["NumClicks"])) for r in rows]
        recs = [r["REC"] for r in rows]
        keep = [(recs[i] == recs[i + 1]) or not within_only for i in range(len(rows) - 1)]
        obs = lag1(counts, keep)
        if obs is None:
            continue
        null = []
        if within_only:
            # shuffle inside each recording, so that recordings keep their own mix of calls
            idx = collections.defaultdict(list)
            for i, r in enumerate(recs):
                idx[r].append(i)
        for _ in range(nperm):
            c = counts[:]
            if within_only:
                for ii in idx.values():
                    vals = [counts[i] for i in ii]; rng.shuffle(vals)
                    for i, v in zip(ii, vals):
                        c[i] = v
            else:
                rng.shuffle(c)
            x = lag1(c, keep)
            if x is not None:
                null.append(x)
        if null:
            out.append((g, len(rows), obs, obs - sum(null) / len(null)))
    return out


def summary(label, res, rng):
    ex = [r[3] for r in res]
    if not ex:
        print(label, "no days"); return
    m = sum(ex) / len(ex)
    boots = sorted(sum(rng.choice(ex) for _ in ex) / len(ex) for _ in range(2000))
    print(f"{label}: days {len(ex)}, mean excess {m:.3f} (days drawn again: {boots[49]:.3f} to {boots[1949]:.3f}), days above zero {sum(1 for e in ex if e > 0)}")


def main():
    import types
    mod = importlib.util.module_from_spec(spec)
    src = pathlib.Path(__file__).with_name("check.py").read_text().rsplit("\nmain()", 1)[0]
    exec(compile(src, "check.py", "exec"), mod.__dict__)
    import hashlib
    assert hashlib.sha256(open(sys.argv[1], "rb").read()).hexdigest() == mod.SHA, "SHA-256 differs"
    rows = mod.read_sheet(sys.argv[1], "FULL")
    rng = random.Random(20270102)
    sets = [("2005 to 2010, known to be sorted by click count (T-1459)", lambda y: 2005 <= y <= 2010),
            ("2014 to 2016, known to be sorted by whale (#4681)", lambda y: 2014 <= y <= 2016),
            ("2018 to 2020, order unknown", lambda y: 2018 <= y <= 2020)]
    for label, f in sets:
        groups = collections.OrderedDict()
        for r in rows:
            if f(int(r["Year"])):
                groups.setdefault((r["LocName"], r["Year"], r["Month"], r["Day"]), []).append(r)
        print("\n" + label, "- rows", sum(len(v) for v in groups.values()), "days", len(groups))
        summary("  all neighbours, shuffled inside the day", score(groups, False, rng), rng)
        summary("  neighbours in one recording, shuffled inside the recording", score(groups, True, rng), rng)


main()
