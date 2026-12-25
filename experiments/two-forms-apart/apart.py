"""Do the close and the slow three-and-one call of eastern Mediterranean whales keep to different recordings? See plan.md.

Usage: python3 -I experiments/two-forms-apart/apart.py codas.csv --counts | --planted | --score
Standard library only.
"""
import csv
import hashlib
import random
import sys
from collections import Counter, defaultdict

SHA = "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"
DRAWS, WORLDS = 4000, 200


def calls(path):
    """Every eastern coda of four clicks with the last gap longest, in the order of the table: day, file, form, family, type."""
    raw = open(path, "rb").read()
    if hashlib.sha256(raw).hexdigest() != SHA:
        sys.exit("Another file than the plan names: SHA-256 differs")
    out = []
    for r in csv.DictReader(raw.decode("utf-8-sig").splitlines()):
        if r["loc"] != "HEL" or r["nclicks"] != "4":
            continue
        g = [1000 * float(r["ICI%d" % i]) for i in (1, 2, 3)]
        if min(g) > 0 and g[2] > max(g[:2]) and not 100 <= g[0] + g[1] <= 200:
            out.append((r["grpvar"], r["file"], "C" if g[0] + g[1] < 100 else "S", r["socunit"].strip(), int(float(r["codanum"]))))
    return sorted(out, key=lambda c: (c[0], c[1], c[4]))


def days(rows):
    """day: list of files, each a list of forms in order. Files with 3 calls or more, two such files, 3 calls of each form on the day."""
    d, unit = defaultdict(lambda: defaultdict(list)), {}
    for day, file, form, u, _ in rows:
        d[day][file].append(form)
        unit[day] = u
    out = {}
    for day, files in d.items():
        n = Counter(x for f in files.values() for x in f)
        big = [f for f in files.values() if len(f) >= 3]
        if min(n["C"], n["S"]) >= 3 and len(big) >= 2:
            out[day] = big
    return out, unit


def unlike(files):
    """Share of unlike pairs inside files and between files of one day."""
    c = [(f.count("C"), f.count("S")) for f in files]
    a, b = sum(x for x, _ in c), sum(y for _, y in c)
    inside = sum(x * y for x, y in c)
    pairs = sum(len(f) * (len(f) - 1) / 2 for f in files)
    every = (a + b) * (a + b - 1) / 2
    return inside / pairs, (a * b - inside) / (every - pairs)


def apart(day_list):
    """K = 1 - unlike pairs inside files / unlike pairs between files, each a mean over days. 1 kept apart, 0 not sorted."""
    u = [unlike(f) for f in day_list]
    between = sum(x[1] for x in u)
    return 1 - sum(x[0] for x in u) / between if between else 0.


def neighbours(day_list):
    """Alike neighbours less what a shuffle inside the file gives, mean over files holding both forms, 5 calls or more."""
    out = []
    for f in (f for d in day_list for f in d if len(f) >= 5 and len(set(f)) == 2):
        n, c = len(f), f.count("C")
        out.append(sum(x == y for x, y in zip(f, f[1:])) / (n - 1) - (c * (c - 1) + (n - c) * (n - c - 1)) / (n * (n - 1)))
    return (sum(out) / len(out) if out else 0.), len(out)


def deal(files, rng):
    pool = [x for f in files for x in f]
    rng.shuffle(pool)
    it = iter(pool)
    return [[next(it) for _ in f] for f in files]


def p_sorted(day_list, rng, draws=DRAWS):
    real = apart(day_list)
    return (1 + sum(apart([deal(f, rng) for f in day_list]) >= real - 1e-12 for _ in range(draws))) / (draws + 1)


def p_near(day_list, rng, draws=DRAWS):
    real = neighbours(day_list)[0]
    return (1 + sum(neighbours([[rng.sample(f, len(f)) for f in d] for d in day_list])[0] >= real - 1e-12 for _ in range(draws))) / (draws + 1)


def band(d, unit, rng, draws=DRAWS):
    by = defaultdict(list)
    for day, files in d.items():
        by[unit[day]].append(files)
    by = list(by.values())
    k = sorted(apart([f for u in rng.choices(by, k=len(by)) for f in u]) for _ in range(draws))
    return k[int(.025 * draws)], k[int(.975 * draws) - 1]


def verdict(p, lo, hi, k):
    return "kept apart" if p < .05 and k >= .5 and lo > .25 else "not kept apart" if hi < .5 else "undecided"


def world(d, k, stick, rng):
    """The real files and shares of the days, forms drawn anew: each file gets its own share, spread by k. stick: copies the call before."""
    out = {}
    for day, files in d.items():
        p = sum(f.count("C") for f in files) / sum(map(len, files))
        new = []
        for f in files:
            q = p if k == 0 else float(rng.random() < p) if k == 1 else rng.betavariate(p * (1 - k) / k, (1 - p) * (1 - k) / k)
            s = []
            for _ in f:
                s.append(s[-1] if s and rng.random() < stick else "C" if rng.random() < q else "S")
            new.append(s)
        out[day] = new
    return out


def main():
    rows = calls(sys.argv[1])
    d, unit = days(rows)
    rng = random.Random(20261225)
    if sys.argv[2] == "--counts":
        print(len(rows), "calls of either form;", len(d), "days of", len({unit[k] for k in d}), "families,", sum(map(len, d.values())), "files,", sum(len(f) for x in d.values() for f in x), "calls")
        for day, files in d.items():
            print(f"  day {day} {unit[day]:9} files {len(files)}, calls {' '.join(str(len(f)) for f in files)}, close {sum(f.count('C') for f in files)}, slow {sum(f.count('S') for f in files)}")
    elif sys.argv[2] == "--planted":
        for k, stick in ((0, 0), (0, .5), (.3, 0), (.5, 0), (.7, 0), (.7, .5), (1, 0)):
            seen, ks, near = Counter(), [], 0
            for _ in range(WORLDS):
                w = world(d, k, stick, rng)
                x = apart(list(w.values()))
                ks.append(x)
                seen[verdict(p_sorted(list(w.values()), rng, 100), *band(w, unit, rng, 200), x)] += 1
                near += p_near(list(w.values()), rng, 100) < .05
            ks.sort()
            print(f"planted K {k:.1f}, copies the call before {stick:.1f}: K found {ks[WORLDS // 2]:+.2f} ({ks[5]:+.2f} to {ks[-6]:+.2f});",
                  ", ".join(f"{n} {seen[n] / WORLDS:.2f}" for n in ("kept apart", "undecided", "not kept apart")), f"| neighbours alike found {near / WORLDS:.2f}", flush=True)
    else:
        x = list(d.values())
        k, p, (lo, hi) = apart(x), p_sorted(x, rng), band(d, unit, rng)
        print(f"1. K {k:+.2f} ({lo:+.2f} to {hi:+.2f}), p {p:.4f}: {verdict(p, lo, hi, k)}")
        inside, between = (sum(unlike(f)[i] for f in x) / len(x) for i in (0, 1))
        print(f"   unlike pairs inside a file {inside:.3f}, between files of a day {between:.3f}")
        n, m = neighbours(x)
        print(f"2. neighbours alike, more than by a shuffle inside the file: {n:+.3f}, {m} files with both forms and 5 calls or more, p {p_near(x, rng):.4f}")
        both = sum(len(set(f)) == 2 for y in x for f in y)
        print(f"   files with both forms: {both} of {sum(map(len, x))}")
        for day, files in d.items():
            print(f"  day {day} {unit[day]:9} close/slow by file: {'  '.join('%d/%d' % (f.count('C'), f.count('S')) for f in files)}   without it K {apart([v for q, v in d.items() if q != day]):+.2f}")
        for u in sorted({unit[q] for q in d}):
            print(f"  without family {u}: K {apart([v for q, v in d.items() if unit[q] != u]):+.2f}")


if __name__ == "__main__":
    main()
