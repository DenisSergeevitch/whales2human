"""Second calculation for missed-click-slope-plan.md, sharing no code with the first. Standard library only, exact fractions in the screen.

  python -I missed_click_slope_check.py DominicaCodas.csv pacific_coda_data.csv data_MedSpermWhales_AnalysedCodas.csv
"""
import csv
import datetime
import math
import pathlib
import random
import statistics as st
import sys
from collections import Counter, defaultdict
from fractions import Fraction

rng = random.Random(1554)
SIX = ("EC1", "PALI", "PO", "RI", "SH", "SI")


def read(paths):
    """{(group, day): [exact gaps of each coda]}"""
    days = defaultdict(list)
    for path, group, date, count in zip(paths, ("Clan", "clan_name", "loc"), ("Date", "date", "date"), ("nClicks", "nclicks", "nclicks")):
        with open(path, encoding="utf-8-sig", errors="replace", newline="") as f:
            for r in csv.DictReader(f):
                text = [r.get(f"ICI{i}") for i in range(1, 41)]
                gaps = tuple(g for g in (Fraction(t) for t in text if t and t not in ("NA", "#N/A")) if g > 0)
                day = tuple(int(p) for p in r[date].replace("-", "/").split("/")) if r[date] not in ("", "NA", "#N/A") else ()
                if r[group] not in ("", "NA", "#N/A") and len(day) == 3 and 3 <= int(r[count]) <= 10 and len(gaps) == int(r[count]) - 1:
                    days[r[group], day].append(gaps)
    return days


def distance(short, long):
    """Smallest over left-out inner clicks of the largest relative gap error."""
    best = None
    for skip in range(1, len(long)):
        worst, j = Fraction(0), 0
        for i, g in enumerate(short):
            span = long[j]
            if i == skip - 1:
                j += 1
                span += long[j]
            j += 1
            worst = max(worst, abs(span - g) / g)
        best = worst if best is None or worst < best else best
    return best


def screen(codas):
    """Codas left if a 10% tie counts as equal, codas left if it does not."""
    ten, strict, loose = Fraction(1, 10), [], []
    for s in codas:
        d = min((distance(s, x) for x in codas if len(x) == len(s) + 1 and abs(sum(map(float, x)) / sum(map(float, s)) - 1) < .11), default=1)
        if d > ten:
            strict.append(s)
        if d >= ten:
            loose.append(s)
    return strict, loose


def slope(codas):
    counts = Counter(map(len, codas))
    if len(codas) < 20 or len(codas) - max(counts.values()) < 5:
        return None
    return st.linear_regression([math.log(len(g)) for g in codas], [math.log(float(sum(g)) / len(g)) for g in codas]).slope


def group(days):
    out = defaultdict(list)
    for (name, _), codas in days.items():
        b = slope(codas)
        if b is not None:
            out[name].append(b)
    return {k: v for k, v in out.items() if len(v) >= 8}


def flips(b, draws=20000):
    total = abs(sum(b)) - 1e-9
    return (1 + sum(abs(sum(x if rng.getrandbits(1) else -x for x in b)) >= total for _ in range(draws))) / (draws + 1)


def exact(b):
    sums = [0.0]
    for x in b:
        sums = [s + x for s in sums] + [s - x for s in sums]
    total = abs(sum(b)) - 1e-9
    return sum(abs(s) >= total for s in sums) / len(sums)


def whole(days, join):
    """{group: [sum of date slopes of each encounter]}. A date within `join` days of the one before belongs to the same encounter."""
    found = defaultdict(list)
    for (name, d), codas in days.items():
        b = slope(codas)
        if b is not None:
            form = "%Y %m %d" if d[0] > 31 else "%m %d %Y" if name in ("BAL", "HEL") else "%d %m %Y"
            found[name].append((datetime.datetime.strptime(" ".join(map(str, d)), form), b))
    out = {}
    for name, v in found.items():
        if len(v) < 8:
            continue
        last, out[name] = None, []
        for day, b in sorted(v):
            if last and (day - last).days <= join:
                out[name][-1].append(b)
            else:
                out[name].append([b])
            last = day
    return out


def by_encounter(raw, screened):
    """The three steps with whole encounters flipped: all sign patterns up to 20 encounters, draws above. Offsets are the first program's."""
    text = pathlib.Path(__file__).with_name("missed-click-slope-results.txt").read_text()
    words = next(x for x in text.splitlines() if x.startswith("taken off:")).split()[2:]
    off = dict(zip(words[::2], map(float, words[1::2])))
    for join, least in ((1, 1), (2, 1), (3, 1), (1, 8), (2, 8), (3, 8)):
        passed = []
        print(f"  dates up to {join} days apart joined, groups with at least {least} encounters")
        for title, days, shift in (("T-1298", raw, {}), ("screen", screened, {}), ("offset", raw, off)):
            v = {k: [sum(b - shift.get(k, 0) for b in e) for e in x] for k, x in whole(days, join).items() if len(x) >= least}
            p = {k: exact(x) if len(x) <= 20 else flips(x, 100000) for k, x in v.items()}
            high, holm = 0, {}
            for i, k in enumerate(sorted(p, key=p.get)):
                high = holm[k] = max(high, min(1, p[k] * (len(p) - i)))
            passed.append({k for k in SIX if holm.get(k, 1) <= .05 and sum(v[k]) < 0})
            print(f"    {title}: " + ", ".join(f"{k} {len(v[k])} enc. p {p[k]:.5f} adj. {holm[k]:.4f}" for k in sorted(v)))
        print(f"    pass all three: {sorted(set.intersection(*passed))}")


def show(title, groups):
    p = {k: flips(v) for k, v in groups.items()}
    high, adjusted = 0, {}
    for i, k in enumerate(sorted(p, key=p.get)):
        high = max(high, min(1, p[k] * (len(p) - i)))
        adjusted[k] = high
    print(title)
    for k in sorted(groups):
        print(f"  {k:5s} {len(groups[k]):3d} dates  {st.fmean(groups[k]):+.4f}  adjusted p {adjusted[k]:.5f}")


def erred(days, kind, rate=.05):
    """Tempo dealt out again within each day, then one error in a share of codas."""
    out = {}
    for key, codas in days.items():
        pace = [sum(g) / len(g) for g in codas]
        rng.shuffle(pace)
        world = [[x * p * len(g) / sum(g) for x in g] for g, p in zip(codas, pace)]
        marked = []
        for g in world:
            if rng.random() < rate:
                t = [0.0]
                for x in g:
                    t.append(t[-1] + x)
                if kind == "missed":
                    del t[rng.randrange(1, len(t) - 1)]
                else:
                    at = rng.random() * t[-1]
                    t.append(at)
                    for x in rng.choice(world):
                        at += x
                        t.append(at)
                    t.sort()
                g = [b - a for a, b in zip(t, t[1:])]
            if 2 <= len(g) <= 9:
                marked.append(g)
        out[key] = marked
    return group(out)


def main():
    days = read(sys.argv[1:4])
    raw = group(days)
    show("T-1298", raw)
    strict, loose = {}, {}
    for key, codas in days.items():
        strict[key], loose[key] = screen(codas)
    size = lambda d, k: sum(len(v) for (g, _), v in d.items() if g == k)
    show("after the screen, exact ties at 10% count as equal", group(strict))
    show("after the screen, exact ties do not count as equal", group(loose))
    print("codas removed, ties equal / not equal:", ", ".join(f"{k} {size(days, k) - size(strict, k)}/{size(days, k) - size(loose, k)}" for k in sorted(raw)))
    plain = {key: [[float(x) for x in g] for g in codas] for key, codas in days.items()}
    base = [erred(plain, "missed", 0) for _ in range(60)]
    for kind in ("missed", "overlapped"):
        worlds = [erred(plain, kind) for _ in range(60)]
        print(f"slope made by 5% {kind}, tempo shuffled:", ", ".join(
            f"{k} {st.fmean(st.fmean(w[k]) for w in worlds if k in w) - st.fmean(st.fmean(w[k]) for w in base if k in w):+.3f}" for k in SIX))

    print("added after the score: exact p of SI with a slope taken off. It is third from last in the Holm order, so it needs p <= .05 / 3")
    for off in (0, .05, .06, .068, .071, .075, .08, .09, .1):
        print(f"  {off:.3f}: p {exact([x + off for x in raw['SI']]):.4f}")

    print("correction: whole encounters flipped, dates of a group up to 1, 2 or 3 days apart joined, Holm step over ten groups")
    by_encounter(days, strict)


if __name__ == "__main__":
    main()
