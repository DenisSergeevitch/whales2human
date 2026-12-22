"""Work out a verdict per page from the coded cells, and the shares over the whole folder.

python3 score.py codes.csv                  verdicts, shares, sensitivity
python3 score.py codes.csv second.csv       also agreement on pages both coded
python3 score.py --feasibility              what this audit itself could show
"""
import csv
import sys
from collections import Counter, defaultdict
from math import sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
PLAUSIBLE = {  # kind: (smaller, planned, larger); r = .2, .3, .5 for the first four
    "r": (.2, .3, .5), "squared": (.04, .09, .25), "absolute": (.02, .05, .13),
    "bits": (.03, .07, .21), "share": (.25, .5, 1), "points": (.05, .1, .2),
    "amount": (.1, .2, .4)}
FIXED = {"r", "bits", "points"}
UNFAIR, UNKNOWN = "no fair chance", "cannot tell"
VERDICTS = ["had a chance", "excluded by result", "left open and said so", UNFAIR, UNKNOWN,
            "set aside as invalid", "not a whale test"]
LINE = .25


def read(path):
    with open(path, newline="", encoding="utf-8") as f:
        return {r["page"]: r for r in csv.DictReader(f)}


def number(row, key):
    return float(row[key]) if row.get(key) else None


def plausible(row, size=1):
    kind, base = row["kind"], number(row, "base")
    if kind not in PLAUSIBLE:
        return None
    share = PLAUSIBLE[kind][size]
    if kind in FIXED:
        return share
    if base is None:
        return None
    if kind == "share" and row.get("direction") == "fall":
        share = 1 - 1 / (1 + share)
    return share * abs(base)


def verdict(row, size=1):
    if row["gate"] != "whale":
        return "not a whale test"
    if row["ground"] == "invalid":
        return "set aside as invalid"
    said = row["wording"] == "not_shown"
    want, mde, high = plausible(row, size), number(row, "mde"), number(row, "high")
    if row["ceiling"] != "yes":
        if want and mde is not None and mde <= want:
            return "had a chance"
        if row["bound"] == "yes" or (want and high is not None and high < want):
            return "excluded by result"
        if row["ground"] != "abstained" and (not want or mde is None):
            return "left open and said so" if said else UNKNOWN
    return "left open and said so" if said else UNFAIR


def share(by_stratum, sizes, top, bottom):
    """Weighted share of pages in `top` among pages in `bottom`, with a 95% interval."""
    n, num, den = {h: len(v) for h, v in by_stratum.items()}, 0, 0
    for h, v in by_stratum.items():
        num += sizes[h] / n[h] * sum(x in top for x in v)
        den += sizes[h] / n[h] * sum(x in bottom for x in v)
    if not den:
        return None
    p, var = num / den, 0
    for h, v in by_stratum.items():
        e = [(x in top) - p * (x in bottom) for x in v]
        m = sum(e) / n[h]
        s2 = sum((x - m) ** 2 for x in e) / (n[h] - 1)
        var += sizes[h] ** 2 * (1 - n[h] / sizes[h]) * s2 / n[h]
    # Wilson interval at the effective number of pages, so that 0 and 1 keep a width
    se = sqrt(var) / den
    pages = sum(x in bottom for v in by_stratum.values() for x in v)
    eff = min(p * (1 - p) / se ** 2, pages) if se and 0 < p < 1 else pages
    z = 1.96
    mid = (p + z * z / (2 * eff)) / (1 + z * z / eff)
    half = z / (1 + z * z / eff) * sqrt(p * (1 - p) / eff + z * z / (4 * eff * eff))
    return p, max(0, mid - half), min(1, mid + half)


def reading(by_stratum, sizes):
    tests = set(VERDICTS[:5])
    least = share(by_stratum, sizes, {UNFAIR}, tests)
    most = share(by_stratum, sizes, {UNFAIR, UNKNOWN}, tests)
    word = "common" if least and least[1] > LINE else "uncommon" if most and most[2] < LINE else "not settled"
    return least, most, word


def group(codes, size=1):
    out, sizes = defaultdict(list), {}
    for page, s in read(HERE / "sample.csv").items():
        if s["use"] != "pilot" and page in codes:
            out[s["stratum"]].append(verdict(codes[page], size))
            sizes[s["stratum"]] = int(s["stratum_pages"])
    return out, sizes


def kappa(a, b):
    n = len(a)
    same = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    chance = sum(ca[k] * cb[k] for k in ca) / n ** 2
    return same, (same - chance) / (1 - chance) if chance < 1 else 1


def report(first, second=None):
    if second:  # pages of the auditing team: the second reader's codes decide
        use = read(HERE / "sample.csv")
        first = {**first, **{p: r for p, r in second.items() if use[p]["use"] == "first"}}
    for size, name in ((1, "planned size"), (0, "smaller size"), (2, "larger size")):
        by, sizes = group(first, size)
        print(f"\n{name}:", dict(Counter(x for v in by.values() for x in v)))
        tests = set(VERDICTS[:5])
        for label, top in [(v, {v}) for v in VERDICTS[:5]]:
            p = share(by, sizes, top, tests)
            if p:
                print("  {:24s} {:.0%} ({:.0%} to {:.0%})".format(label, *p))
        print("  reading:", reading(by, sizes)[2])
    if second:
        use = read(HERE / "sample.csv")
        both = [p for p in second if use[p]["use"] == "both"]
        for key in ("gate", "kind", "route", "ground", "wording"):
            print("agree {:8s} {:.0%} kappa {:.2f}".format(key, *kappa(*[[c[p][key] for p in both] for c in (first, second)])))
        print("agree verdict  {:.0%} kappa {:.2f}".format(*kappa(*[[verdict(c[p]) for p in both] for c in (first, second)])))
        for p in both:
            a, b = verdict(first[p]), verdict(second[p])
            if a != b:
                print("  ", p, "|", a, "|", b)


def feasibility(rounds=2000):
    import random
    rng = random.Random(1)
    rows = [r for r in read(HERE / "sample.csv").values() if r["use"] != "pilot"]
    sizes = {r["stratum"]: int(r["stratum_pages"]) for r in rows}
    take = Counter(r["stratum"] for r in rows)
    print("unfair  cannot-tell  coder-error | common  uncommon  not-settled | covers  half-width")
    for unknown in (.1, .3):
        for slip in (0, .15):
            for true in (.05, .1, .15, .25, .35, .4, .45, .5, .6):
                seen, cover, width = Counter(), 0, 0
                for _ in range(rounds):
                    by = {}
                    for h, k in take.items():
                        by[h] = []
                        for _ in range(k):
                            u = rng.random()
                            v = ("not a whale test" if u < .2 else UNFAIR if u < .2 + .8 * true else
                                 UNKNOWN if u < .2 + .8 * (true + unknown) else "had a chance")
                            if v in (UNFAIR, "had a chance") and rng.random() < slip:
                                v = "had a chance" if v == UNFAIR else UNFAIR
                            by[h].append(v)
                    least, _, word = reading(by, sizes)
                    seen[word] += 1
                    cover += least[1] <= true <= least[2]
                    width += (least[2] - least[1]) / 2
                print("{:.0%}  {:.0%}  {:.0%} | {:.0%}  {:.0%}  {:.0%} | {:.0%}  {:.0%}".format(
                    true, unknown, slip, *(seen[w] / rounds for w in ("common", "uncommon", "not settled")),
                    cover / rounds, width / rounds))


if __name__ == "__main__":
    if "--feasibility" in sys.argv:
        feasibility()
    elif len(sys.argv) > 1:
        report(*map(read, sys.argv[1:3]))
    else:
        print(__doc__)
