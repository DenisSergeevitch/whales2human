"""Do groups of whales that end five-click calls on a long gap end six-click calls the same way?

Repeat of T-1650 (Pacific) on Caribbean and Greek groups. See plan.md. Standard library only.

  python3 -I five_six.py CARIBBEAN.xlsx MEDITERRANEAN.csv --count | --control | --score

--count and --control never pair the two lengths of one group: the sixes are dealt to other groups first.
"""
import collections
import csv
import datetime
import hashlib
import math
import random
import re
import sys
import xml.etree.ElementTree as ET
import zipfile

SHA = ("0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8",
       "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71")
LEAST, SAME, SEED, DRAWS = 10, .002, 20261224, 19999
PACIFIC, EXPECTED = .616, .55  # the second allows for noisier group means here, see plan.md
EXTRA = .027    # calls whose click count differed between two tags off Dominica, T-1554
# group -> labels of column FVUnit. Clans as coloured in figure 1 of the paper.
EC1 = {"A": "A", "F-U": "F,U,F-U", "N": "N", "J": "J", "D": "D", "R": "R", "T-V": "T,V,T-V", "S": "S",
       "14": "14", "8": "8", "DD": "DD", "7-18": "7,18,7-18", "1": "1", "2": "2", "23": "23", "10-11-13": "10-11,10-13", "19-L": "19-L"}
EC2 = {k: k for k in "K P 15 16 4 20-Y 21 5 X H EE 22 6 3".split()}
GROUP = {label: (clan, g) for clan, t in (("EC1", EC1), ("EC2", EC2)) for g, v in t.items() for label in v.split(",")}


def caribbean(path):
    """(clan, group, date, team, gaps) of every coda in sheet FULL whose group is known, and what was left out."""
    z, ns = zipfile.ZipFile(path), "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    text = ["".join(t.text or "" for t in s.iter(ns + "t")) for s in ET.fromstring(z.read("xl/sharedStrings.xml"))]
    head, rows, out = None, [], collections.Counter()
    for _, el in ET.iterparse(z.open("xl/worksheets/sheet2.xml")):
        if el.tag != ns + "row":
            continue
        v = {}
        for c in el:
            x = c.find(ns + "v")
            if x is not None:
                v[re.match("[A-Z]+", c.get("r"))[0]] = text[int(x.text)] if c.get("t") == "s" else x.text
        el.clear()
        if head is None:
            head = {name: k for k, name in v.items()}
            continue
        get = lambda name: v.get(head[name], "")
        out["all rows"] += 1
        if get("FVUnit") not in GROUP:
            out["group unknown, mixed or of clan EC3"] += 1
            continue
        n = int(float(get("NumClicks")))
        gaps = [float(get(f"ICI{i}") or 0) for i in range(1, n + 1)]
        if n < 4 or n > 7:
            out["other length"] += 1
        elif min(gaps[:-1]) <= 0 or gaps[-1] > 0:
            out["gaps do not fit the count"] += 1
        else:
            date = datetime.date(*(int(float(get(k))) for k in ("Year", "Month", "Day")))
            clan, g = GROUP[get("FVUnit")]
            rows.append((clan, g, date, "from 2019" if date.year >= 2019 else "to 2018", gaps[:-1]))
    return rows, out


def greece(path):
    rows, out = [], collections.Counter()
    for r in csv.DictReader(open(path, encoding="utf-8-sig")):
        out["all rows"] += 1
        n, unit = int(r["nclicks"]), r["socunit"]
        if r["loc"] != "HEL" or r["dialectname"] != "fast" or not unit or "UNK" in unit:
            out["not a named Greek family with the fast dialect"] += 1
            continue
        gaps = [float(r[f"ICI{i}"] or 0) for i in range(1, 10)]
        if n < 4 or n > 7:
            out["other length"] += 1
        elif min(gaps[:n - 1]) <= 0 or any(gaps[n - 1:]):
            out["gaps do not fit the count"] += 1
        else:
            rows.append(("GREECE", unit, datetime.date(int(r["year"]), int(r["month"]), int(r["day"])), "Greece", gaps[:n - 1]))
    return rows, out


def once(rows):
    """Leave out a call whose every gap is within 2 ms of an earlier call of the same date and length."""
    kept, seen = [], collections.defaultdict(list)
    for r in rows:
        k = r[0] == "GREECE", r[2], len(r[4])
        if any(all(abs(a - b) <= SAME for a, b in zip(r[4], g)) for g in seen[k]):
            continue
        seen[k].append(r[4])
        kept.append(r)
    return kept


def lean(g):
    return math.log(g[-1] / (sum(g[:-1]) / (len(g) - 1)))


def mean(v):
    return sum(v) / len(v)


def table(rows, key=lambda r: r[:2]):
    t = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in rows:
        t[key(r)][len(r[4]) + 1].append(r[4])
    keep = sorted(k for k in t if len(t[k][5]) >= LEAST and len(t[k][6]) >= LEAST)
    return keep, {k: t[k] for k in keep}


def centred(x, s):
    m = {k: mean([a for a, b in zip(x, s) if b == k]) for k in set(s)}
    return [a - m[b] for a, b in zip(x, s)]


def link(x, y, s):
    x, y = centred(x, s), centred(y, s)
    q = math.sqrt(sum(a * a for a in x) * sum(b * b for b in y))
    return sum(a * b for a, b in zip(x, y)) / q if q else 0.


def deal(y, s, rng):
    """Hand the values out again inside each stratum."""
    y = list(y)
    for k in sorted(set(s)):
        at = [i for i, b in enumerate(s) if b == k]
        v = [y[i] for i in at]
        rng.shuffle(v)
        for i, a in zip(at, v):
            y[i] = a
    return y


def test(x, y, s, rng, draws=DRAWS):
    x, y = centred(x, s), centred(y, s)
    q = math.sqrt(sum(a * a for a in x) * sum(b * b for b in y))
    r = sum(a * b for a, b in zip(x, y)) / q
    at = [[i for i, b in enumerate(s) if b == k] for k in sorted(set(s))]
    parts = [([x[i] for i in a], [y[i] for i in a]) for a in at]
    hit = 0
    for _ in range(draws):
        t = 0.
        for a, b in parts:
            rng.shuffle(b)
            t += sum(map(float.__mul__, a, b))
        hit += abs(t / q) >= abs(r) - 1e-12
    return r, (hit + 1) / (draws + 1)


def upper(r, n, strata, z=1.96):
    """Fisher's 95% interval with one mean per stratum taken off."""
    d = z / math.sqrt(n - strata - 2)
    return math.tanh(math.atanh(r) - d), math.tanh(math.atanh(r) + d)


def damage(g, kind, rng):
    if kind == "extra click":
        i, u = rng.randrange(len(g)), rng.random()
        return g[:i] + [g[i] * u, g[i] * (1 - u)] + g[i + 1:]
    if kind == "first click missed":
        return g[1:]
    if kind == "last click missed":
        return g[:-1]
    i = rng.randrange(len(g) - 1)
    return g[:i] + [g[i] + g[i + 1]] + g[i + 2:]


KINDS = "extra click", "first click missed", "last click missed", "inner click missed"


def wrong(keep, t, s, kind, rate, rng, sixes=None):
    """A world with no link in which part of the calls of each length are miscounted calls of the same group.

    The table keeps its numbers of calls. A share of the sixes (fives) equal to rate * (calls of the source
    length) / (calls of the length made) is replaced by damaged calls of the group itself."""
    n = len(keep)
    six = deal(range(n), s, rng) if sixes is None else sixes
    five = [t[k][5] for k in keep]
    six = [t[keep[i]][6] for i in six]
    other = deal(range(n), s, rng)
    x, y = [], []
    for i in range(n):
        a, b = five[i], six[i]
        if kind == "extra click":
            a = mix(a, t[keep[other[i]]][4], rate, kind, rng)
            b = mix(b, five[i], rate, kind, rng)
        else:
            a = mix(a, six[i], rate, kind, rng)
            b = mix(b, t[keep[other[i]]][7], rate, kind, rng)
        x.append(mean([lean(g) for g in a]))
        y.append(mean([lean(g) for g in b]))
    return x, y


def mix(own, source, rate, kind, rng):
    if not source:
        return own
    share = min(1., rate * len(source) / len(own))
    return [damage(rng.choice(source), kind, rng) if rng.random() < share else g for g in own]


def quantile(v, q):
    v = sorted(v)
    return v[min(len(v) - 1, int(q * len(v)))]


def false_limit(keep, t, s, rate, rng, worlds=1999):
    """95th percentile of the link in worlds without one where this share of calls has an extra click."""
    return quantile([link(*wrong(keep, t, s, "extra click", rate, rng), s) for _ in range(worlds)], .95)


def judge(x, y, s, teams, limit, rng, draws=DRAWS):
    """The planned rules on one table of group means."""
    r, p = test(x, y, s, rng, draws)
    r2, p2 = test(x, y, teams, rng, draws)
    n = range(len(x))
    low = min((link(*[[v[i] for i in n if i != j] for v in (x, y, s)]), j) for j in n)
    lo, hi = upper(r, len(x), len(set(s)))
    rules = {"1 link": r > 0 and p <= .05, "2 same team": r2 > 0 and p2 <= .10,
             "3 no single group": low[0] >= r / 2 > 0, "4 beyond extra clicks": r > limit}
    word = "HELD" if all(rules.values()) else "NOT HELD AT THE PACIFIC SIZE" if p > .05 and hi < EXPECTED else "UNDECIDED"
    return word, rules, (r, p, lo, hi, r2, p2, low)


def load():
    for p, h in zip(sys.argv[1:3], SHA):
        if hashlib.sha256(open(p, "rb").read()).hexdigest() != h:
            sys.exit(f"{p} is another version")
    a, left_a = caribbean(sys.argv[1])
    b, left_b = greece(sys.argv[2])
    rows = once(a + b)
    print("Caribbean", dict(left_a), "\nGreece", dict(left_b), "\ncalls of 4 to 7 clicks", len(a) + len(b), "after copies", len(rows))
    return rows


def team_of(rows, keep):
    c = collections.defaultdict(collections.Counter)
    for r in rows:
        if len(r[4]) in (4, 5):
            c[r[:2]][r[3]] += 1
    return [k[0] + " " + c[k].most_common(1)[0][0] for k in keep]


def leans(keep, t, a=5, b=6):
    return [[mean([lean(g) for g in t[k][n]]) for k in keep] for n in (a, b)]


def rms(v):
    return math.sqrt(mean([a * a for a in v]))


def controls(keep, t, s, teams, rng):
    x, y = leans(keep, t)
    x, y = centred(x, s), centred(y, s)
    noise = [math.sqrt(mean([mean([(lean(g) - m) ** 2 for g in t[k][n]]) / (len(t[k][n]) - 1)
                             for k in keep for m in [mean([lean(g) for g in t[k][n]])]])) for n in (5, 6)]
    print(f"spread of group means inside clans: fives {rms(x):.3f}, sixes {rms(y):.3f}; from sampling alone {noise[0]:.3f}, {noise[1]:.3f}")
    keepshare = [1 - a * a / b / b for a, b in ((noise[0], rms(x)), (noise[1], rms(y)), (.087, .283), (.071, .195))]
    print(f"the Pacific +{PACIFIC} would show here as about {PACIFIC * math.sqrt(keepshare[0] * keepshare[1] / keepshare[2] / keepshare[3]):+.2f}")
    print("no link, wrong counts: mean false link and its 97.5th percentile, 400 worlds each")
    for kind in KINDS:
        print(f"  {kind:19s}" + "".join(f"  {rate:.1%}: {mean(v):+.2f} {quantile(v, .975):+.2f}" for rate in (0, .01, EXTRA, .05, .1)
                                        for v in [[link(*wrong(keep, t, s, kind, rate, rng), s) for _ in range(400)]]), flush=True)
    limit = false_limit(keep, t, s, EXTRA, rng)
    print(f"rule 4 limit at {EXTRA:.1%} extra clicks {limit:+.3f}, at 5% {false_limit(keep, t, s, .05, rng):+.3f}")
    print("the whole rule in 600 made-up worlds each (999 deals a test)")
    size = rms(x) / rms(y)

    def worlds(name, make):
        c, one = collections.Counter(), collections.Counter()
        for _ in range(600):
            a, b = make()
            w, rules, _ = judge(a, b, s, teams, limit, rng, 999)
            c[w] += 1
            one.update(k for k, v in rules.items() if v)
        print(f"  {name:34s}", ", ".join(f"{w} {c[w] / 6:.1f}%" for w in ("HELD", "UNDECIDED", "NOT HELD AT THE PACIFIC SIZE")),
              "| rules", ", ".join(f"{k} {v / 6:.0f}%" for k, v in sorted(one.items())), flush=True)
    for rho in (0, .3, .45, .55, .65):
        worlds(f"planted link {rho:.2f}", lambda: (x, [rho * a + math.sqrt(1 - rho * rho) * size * b for a, b in zip(x, deal(y, s, rng))]))
    for rate in (EXTRA, .05):
        worlds(f"no link, {rate:.1%} extra clicks", lambda: wrong(keep, t, s, "extra click", rate, rng))


def show(name, keep, t, rng, s=None, pair=(5, 6)):
    s = s or [k[0] for k in keep]
    few = {c for c, n in collections.Counter(s).items() if n < 3}
    at = [i for i, c in enumerate(s) if c not in few]
    if len(at) < 6:
        return print(f"  {name}: {len(at)} groups, too few")
    x, y = leans([keep[i] for i in at], t, *pair)
    z = [s[i] for i in at]
    r, p = test(x, y, z, rng)
    print(f"  {name}: {len(at)} units, {r:+.3f}, p {p:.4f}, 95% {'%+.2f to %+.2f' % upper(r, len(at), len(set(z)))}")


def meetings(rows, by):
    """Dates of one group (or clan) at most two days apart are one meeting."""
    days = collections.defaultdict(set)
    for r in rows:
        days[by(r)].add(r[2])
    first = {}
    for k, d in days.items():
        start = before = None
        for day in sorted(d):
            if before is None or (day - before).days > 2:
                start = day
            first[k, day] = start
            before = day
    return lambda r: (*by(r), first[by(r), r[2]])


def grown(six, fives, near=.10):
    """A six that is one of its group's own fives plus one inner click, every gap within 10%."""
    for i in range(len(six) - 1):
        g = six[:i] + [six[i] + six[i + 1]] + six[i + 2:]
        if any(all(abs(a - b) <= near * b for a, b in zip(g, f)) for f in fives):
            return True
    return False


def score(rows, keep, t, s, teams, rng):
    x, y = leans(keep, t)
    limit = false_limit(keep, t, s, EXTRA, rng)
    word, rules, (r, p, lo, hi, r2, p2, low) = judge(x, y, s, teams, limit, rng)
    print(f"\nPRIMARY {len(keep)} groups, link {r:+.3f} ({lo:+.2f} to {hi:+.2f}), p {p:.4f}")
    print(f"inside clan and team {r2:+.3f}, p {p2:.4f}; lowest without one group {low[0]:+.3f} (without {keep[low[1]]}); limit from extra clicks {limit:+.3f}, at 5% {false_limit(keep, t, s, .05, rng):+.3f}")
    print("rules", rules, "\nVERDICT", word)
    print("\nSHOWN WITHOUT A VOTE")
    for c in sorted(set(s)):
        show(c, [k for k in keep if k[0] == c], t, rng)
    show("without Greece", [k for k in keep if k[0] != "GREECE"], t, rng)
    new = {"14", "8", "DD", "7-18", "20-Y", "21", "22", "EE", "H"}
    show("groups T-1709 did not score", [k for k in keep if k[1] in new], t, rng)
    show("the others", [k for k in keep if k[1] not in new], t, rng)
    print(f"  clans left in: {link(x, y, [0] * len(s)):+.3f}")
    k2, t2 = table(rows, meetings(rows, lambda r: r[:2]))
    show("meetings of one group", k2, t2, rng)
    k2, t2 = table(rows, meetings(rows, lambda r: r[:1]))
    show("meetings of one clan, as T-1650 joined them", k2, t2, rng)
    less = {k: {**t[k], 6: [g for g in t[k][6] if not grown(g, t[k][5])]} for k in keep}
    k2 = [k for k in keep if len(less[k][6]) >= LEAST]
    print("  sixes that could be an own five plus a click:", sum(len(t[k][6]) - len(less[k][6]) for k in keep), "of", sum(len(t[k][6]) for k in keep))
    show("without them", k2, less, rng)
    v = []
    for _ in range(200):
        half = {}
        for k in keep:
            d = sorted({q[2] for q in rows if q[:2] == k})
            rng.shuffle(d)
            half.update({(k, day): i % 2 for i, day in enumerate(d)})
        a = {k: {n: [q[4] for q in per[k] if len(q[4]) == n - 1 and half[k, q[2]] == n - 5] for n in (5, 6)} for per in [by_group(rows)] for k in keep}
        k2 = [k for k in keep if len(a[k][5]) >= 5 and len(a[k][6]) >= 5]
        few = {c for c, n in collections.Counter(k[0] for k in k2).items() if n < 3}
        k2 = [k for k in k2 if k[0] not in few]
        if len(k2) >= 6:
            v.append((link(*leans(k2, a), [k[0] for k in k2]), len(k2)))
    if v:
        print(f"  fives and sixes from different dates: {len(v)} of 200 splits usable, {mean([q[1] for q in v]):.1f} groups, mean link {mean([q[0] for q in v]):+.3f}")
    for pair in ((4, 5), (6, 7), (5, 7)):
        k2 = sorted(k for k, d in full(rows).items() if min(len(d[pair[0]]), len(d[pair[1]])) >= LEAST)
        show("%d against %d clicks" % pair, k2, full(rows), rng, pair=pair)
    print("\nclan, group, team, fives, sixes, last gap over the mean of the others in fives and sixes")
    for k, team, a, b in zip(keep, teams, x, y):
        print(f"  {k[0]:7s}{k[1]:9s}{team:16s}{len(t[k][5]):5d}{len(t[k][6]):5d}  {math.exp(a):.3f}  {math.exp(b):.3f}")


def by_group(rows):
    d = collections.defaultdict(list)
    for r in rows:
        d[r[:2]].append(r)
    return d


def full(rows):
    t = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in rows:
        t[r[:2]][len(r[4]) + 1].append(r[4])
    return t


def main():
    rows, rng = load(), random.Random(SEED)
    keep, t = table(rows)
    s, teams = [k[0] for k in keep], team_of(rows, table(rows)[0])
    if "--count" in sys.argv:
        print(len(keep), "groups", dict(collections.Counter(s)), dict(collections.Counter(teams)))
        for k in keep:
            print(f"  {k[0]:7s}{k[1]:9s} fives {len(t[k][5]):5d} sixes {len(t[k][6]):4d}")
    if "--control" in sys.argv:
        controls(keep, t, s, teams, rng)
    if "--score" in sys.argv:
        score(rows, keep, t, s, teams, rng)


if __name__ == "__main__":
    main()
