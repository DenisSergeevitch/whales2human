"""T-605. Coda variety within families and another whale's second click."""
import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
from itertools import accumulate, combinations, islice, pairwise, product
from math import comb
from pathlib import Path
from random import Random
from statistics import fmean

import openpyxl

# Field facts and version pins in the plan and SOURCES. Times in ns.
UNIT = {i: u for u, ids in {"F": "5130 5560 5561 5563 5722 5703 5727",
                            "U": "5151 5562 6058 6035"}.items() for i in ids.split()}
MALE = {"5703", "5727", "6035"}
CONTROLS = {"5719": "A", "5720": "A", "5978": "J", "5979": "J", "5981": "J", "5987": "J"}
YOUNG = MALE | {"6058", "5719", "5978"}
MS = 1_000_000


def checked(path, expected):
    if sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"Wrong SHA-256 for {path.name}")
    return path


def group(items, key):
    out = defaultdict(list)
    for i in items:
        out[key(i)].append(i)
    return out


@dataclass(frozen=True)
class Call:
    key: int
    day: str
    rec: str
    who: str
    gaps: tuple
    kind: str
    other: str

    @property
    def quick(self):
        return int(self.gaps[0] <= 180*MS)


def load(d, full):
    src = checked(d / "S01/DominicaCodas.csv",
                  "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45")
    path = checked(d / "Results.xlsx",
                   "eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29")
    book = openpyxl.load_workbook(path, read_only=True, data_only=True)
    rows = book["allcodas"].values
    header = next(rows)
    calls, roster = {}, UNIT | CONTROLS
    with src.open(encoding="utf-8-sig") as f:
        for k, r in enumerate(islice(csv.DictReader(f), 4930), 1):
            w = dict(zip(header, next(rows)))
            day = datetime.strptime(r["Date"], "%d/%m/%Y").date()
            if not full and day.year > 2005:
                continue
            who, n = r["IDN"], int(r["nClicks"])
            assert k == int(r["codaNUM2018"]) == w["codaNUM2018"]
            assert day == w["Date"].date() and w["REC"] and n == w["nClicks"]
            assert who == str(w["IDN"]) and w["Unit"] == r["Unit"] == roster.get(who, r["Unit"])
            gaps = tuple(round(float(r[f"ICI{i}"])*1e9) for i in range(1, n))
            assert gaps[0] == round(w["ICI1"]*1e9) and min(gaps) > 0
            kind, alt = r["CodaType"], w["ELKI2name"].split()[-1].upper()
            calls[k] = Call(k, day.isoformat(), w["REC"], who, gaps,
                            "" if "NOISE" in kind else kind, "" if alt in ("NOISE", "699") else alt)
    book.close()
    return calls


def select(calls, roster):
    known = [c for c in calls.values() if c.who in roster]
    bad = set()
    for block in group(known, lambda c: (c.day, len(c.gaps))).values():
        for a, b in combinations(block, 2):
            if a.who != b.who and len(a.gaps) >= 3 and all(
                    abs(x-y) <= 2*MS for x, y in zip(a.gaps, b.gaps)):
                bad.update((a.key, b.key))
    clean = [c for c in known if c.key not in bad]
    print("historical, roster, disputed, retained, clicks, dates, recordings, untyped",
          len(calls), len(known), len(bad), len(clean), sum(len(c.gaps)+1 for c in clean),
          len({c.day for c in clean}), len({c.rec for c in clean}), sum(not c.kind for c in clean))
    print("disputed keys", sorted(bad))
    return clean


def diversity(types):
    n = len(types)
    return 1 - sum(comb(v, 2) for v in Counter(types).values()) / comb(n, 2)


def split_five(n, quick):
    return "5q" if n == 5 and quick else str(n)


def marker_scores(calls, field="kind", draws=2):
    out = {}
    for i, series in group(calls, lambda c: c.who).items():
        kinds = [getattr(c, field) for c in series if getattr(c, field)]
        n = len(kinds)
        if n >= 10:
            if draws == 2:
                out[i] = diversity(kinds)
            else:
                denom = comb(n, draws)
                out[i] = Fraction(sum(denom - comb(n-v, draws) for v in Counter(kinds).values()), denom)
    return out


def rank(scores, male=MALE):
    pairs = [(i, j) for i in scores.keys() & male for j in scores.keys() - male if UNIT[i] == UNIT[j]]
    return sum(1 if scores[i] > scores[j] else .5 if scores[i] == scores[j] else 0
               for i, j in pairs), len(pairs)


def tail(scores, stage):
    strata = group(sorted(scores), lambda i: (UNIT[i], stage and i in YOUNG))
    choices = [combinations(ids, len(set(ids) & MALE)) for ids in strata.values()]
    observed = rank(scores)[0]
    draws = [rank(scores, set().union(*parts))[0] for parts in product(*choices)]
    return sum(x >= observed for x in draws), len(draws)


def ceiling(calls, scores):
    def accuracy(guessed):
        return fmean(fmean((i in guessed) == sex for i in scores if (i in MALE) == sex)
                     for sex in (True, False))

    print("predict young as male", accuracy(YOUNG))
    smallest = min(sum(c.who == i and bool(c.kind) for c in calls) for i in scores)
    for k in range(2, smallest+1):
        s = marker_scores(calls, draws=k)
        best = max(accuracy({i for i in s if s[i] > cut}) for cut in [-1, *s.values()])
        print("draws, rank, best balanced", k, rank(s), best)


def marker(calls, details):
    s = marker_scores(calls)
    daily = {}
    for i, series in sorted(group(calls, lambda c: c.who).items()):
        typed = [c for c in series if c.kind]
        ds = [diversity([c.kind for c in g]) for g in group(typed, lambda c: c.day).values()
              if len(g) >= 2]
        if ds:
            daily[i] = fmean(ds)
        print("whale", i, UNIT[i], "M" if i in MALE else "F", len(series), len(typed),
              "D", s.get(i), "days", len(ds), daily.get(i))
        if i in s and details:
            n = comb(len(typed), 2)
            within = [g for g in group(typed, lambda c: c.day).values() if len(g) >= 2]
            w = sum(comb(len(g), 2) for g in within)
            dif = sum(round(comb(len(g), 2)*diversity([c.kind for c in g])) for g in within)
            print("pairs", i, "within", dif, w, "across", round(n*s[i])-dif, n-w)
    hit = [fmean((s[i] > .5) == sex for i in s if (i in MALE) == sex) for sex in (True, False)]
    print("male and female recall, balanced", *hit, fmean(hit))
    ceiling(calls, s)
    for label, scores in [("primary", s), ("daily", daily), ("other", marker_scores(calls, "other")),
                          ("richness10", marker_scores(calls, draws=10))]:
        print(label, "rank", rank(scores), "unit F U",
              *(rank({i: x for i, x in scores.items() if UNIT[i] == u}) for u in "FU"),
              "tails", tail(scores, False), tail(scores, True))
        if details:
            print(label, sorted((i, float(x)) for i, x in scores.items()))
    for field in ("who", "day"):
        for x in sorted({getattr(c, field) for c in calls}):
            sub = marker_scores([c for c in calls if getattr(c, field) != x])
            print("omit", field, x, "rank", rank(sub))
    outcomes = Counter()
    for (day, rec), g in group([c for c in calls if c.kind], lambda c: (c.day, c.rec)).items():
        v = {i: diversity([c.kind for c in a]) for i, a in group(g, lambda c: c.who).items() if len(a) >= 2}
        for m in sorted(v.keys() & MALE):
            for f in sorted(v.keys() - MALE):
                if UNIT[m] == UNIT[f]:
                    outcomes["win" if v[m] > v[f] else "tie" if v[m] == v[f] else "loss"] += 1
                    if details:
                        print("shared", day, min(c.key for c in g), m, f, v[m], v[f])
    print("within recording", dict(outcomes))


def stability(calls):
    for i, series in sorted(group(calls, lambda c: c.who).items()):
        counts = Counter()
        trace = []
        for day, chunk in sorted(group(series, lambda c: c.day).items()):
            counts.update(c.kind for c in chunk if c.kind)
            if counts.total() >= 10:
                trace.append((day, round(diversity(list(counts.elements())), 6)))
        print("rolling", i, trace)
    young = [c for c in calls if c.kind and c.who in ("6035", "6058")]

    def gap(rows):
        m, f = ([c.kind for c in rows if c.who == i] for i in ("6035", "6058"))
        return diversity(m) - diversity(f)

    for rec, g in group(young, lambda c: c.rec).items():
        rest = [c for c in young if c.rec != rec]
        print("omit recording starting with", min(c.key for c in g), "M-F", gap(rest))
        counts = Counter(c.who for c in g)
        if min(counts["6035"], counts["6058"]) >= 3:
            diffs = {k.key: gap([c for c in g if c != k]) for k in g}
            print("shared M-F", gap(g), "drop one", min(diffs.values()), max(diffs.values()),
                  "nonpositive", [k for k, v in diffs.items() if v <= 0])


def rate(calls):
    return (1 + sum(c.quick for c in calls)) / (2 + len(calls))


@dataclass(frozen=True)
class Turn:
    fragment: int
    onset: int
    a: Call
    b: Call
    d: float
    h: float
    past: float
    clash: bool
    lead: int
    recent: Call | None

    def predict(self):
        z = self.a.quick - self.h
        return (self.h, self.h + .25*z, self.h + (1-self.d)*z/2, self.h + self.d*z/2,
                self.h + .5*z*(self.a.who not in MALE), self.h + .5*z*(self.a.who not in YOUNG),
                self.h + .25*(self.past-self.h))

    def errors(self):
        return [(p-self.b.quick)**2 for p in self.predict()]


def turns(d, calls, clean, keys=(1, 2, 3, 4, 9, 10, 11)):
    path = checked(d / "borrow-links.csv",
                   "75e311fa035b751639f2c059e75b8bceae54cd90f30a138d79abc33cc378a466")
    fragments = defaultdict(list)
    counts = Counter()
    with path.open() as f:
        for r in csv.DictReader(f):
            k = int(r["uid"])
            if int(r["key"]) in keys and k in calls:
                counts["indexed"] += 1
                counts["clicks"] += len(calls[k].gaps)+1
                if not r["clip"]:
                    counts["unmapped"] += 1
                else:
                    fragments[int(r["group"])].append((int(r["relative_ns"]), k))
    ok = {c.key for c in clean}
    history = group(clean, lambda c: c.who)
    out = []
    for g, members in sorted(fragments.items()):
        seq = sorted(members)
        assert len({(calls[k].day, calls[k].rec) for _, k in seq}) == 1
        starts = Counter(t for t, _ in seq)
        times = {k: list(accumulate(calls[k].gaps, initial=t)) for t, k in seq}
        counts["first"] += 1
        for (ta, i), (tb, j) in pairwise(seq):
            a, b = calls[i], calls[j]
            lead = tb - times[i][1]
            if starts[ta] > 1 or starts[tb] > 1:
                counts["tie"] += 1
            elif i not in ok or j not in ok or a.who == b.who:
                counts["credit/same"] += 1
            elif tb-ta > 2000*MS or lead < 100*MS:
                counts["timing"] += 1
            elif any(abs(t-u) <= 2*MS for key, t in ((i, ta), (i, times[i][1]), (j, tb))
                     for k in times if k != key for u in times[k] if u <= tb):
                counts["competing"] += 1
            else:
                before = [c for c in history[a.who] if c.day < b.day]
                types = [c.kind for c in before if c.kind]
                own = [c for c in history[b.who] if c.day < b.day]
                if len(types) < 10 or not own:
                    counts["history"] += 1
                    continue
                clash = any(abs(t-times[j][1]) <= 2*MS for k in times if k != j for t in times[k])
                prev = [calls[k] for t, k in seq if k in ok and calls[k].who == b.who
                        and starts[t] == 1 and times[k][1] < tb]
                out.append(Turn(g, tb, a, b, diversity(types), rate(own), rate(before), clash, lead,
                                prev[-1] if prev else None))
    print("screen", dict(counts), "scored", len(out))
    for day, i in sorted({(t.a.day, t.a.who) for t in out}):
        earlier = [c for c in history[i] if c.day < day]
        original = [c.kind for c in earlier if c.kind]
        alt = [c.other for c in earlier if c.other]
        print("caller", day, i, "typed", len(original), "D", diversity(original),
              "alternative", diversity(alt) if len(alt) >= 10 else None,
              "by length", diversity([len(c.gaps) for c in earlier]))
    return out


def weights(rows):
    n = Counter(t.b.day for t in rows)
    return [1/(len(n)*n[t.b.day]) for t in rows]


def scores(rows):
    w = weights(rows)
    return [sum(x*y for x, y in zip(w, col)) for col in zip(*(t.errors() for t in rows))]


def monotone(rows, weights, details=True):
    # Pool adjacent D levels whose fitted steps rise instead of falling.
    blocks = []
    by_d = group(range(len(rows)), lambda i: rows[i].d)
    for d, idx in sorted(by_d.items()):
        slope = curve = 0.
        for i in idx:
            t = rows[i]
            step = t.a.quick - t.h
            slope += weights[i]*step*(t.b.quick-t.h)
            curve += weights[i]*step**2
        while blocks and slope/curve > blocks[-1][1]/blocks[-1][2]:
            earlier, a, b = blocks.pop()
            idx = earlier + idx
            slope += a
            curve += b
        blocks.append((idx, slope, curve))
    fits = {i: min(.5, max(0., a/b)) for idx, a, b in blocks for i in idx}
    err = sum(weights[i]*(t.h + fits[i]*(t.a.quick-t.h) - t.b.quick)**2 for i, t in enumerate(rows))
    if details:
        print("best monotone", err, sorted({(t.d, fits[i]) for i, t in enumerate(rows)}))
    return err


def older_counts(rows, calls):
    """S605H. Column sizes and our counts of equal-type pairs for 2005 F."""
    ids = "5130 5560 5561 5563 5703 5722 5727".split()
    early = [c for c in calls if c.day.startswith("2005")]
    current = marker_scores(early)
    sizes = Counter(c.who for c in early if c.kind)
    scar = [c.kind for c in early if c.who == "5727"]
    [(kind, largest)] = Counter(filter(None, scar)).most_common(1)
    other = len(scar)-largest
    print("Schulz comparison, Scar S01", kind, largest, "other or untyped", other)
    for source, totals in [
        ("Schulz", [(36, 331), (101, 1433), (62, 840), (32, 174), (29, 82), (36, 630), (22, 57)]),
        ("Antunes", [(36, 266), (103, 1382), (62, 765), (32, 174), (30, 86), (36, 561), (16, 49)])]:
        values = {i: 1-Fraction(same, comb(n, 2)) for i, (n, same) in zip(ids, totals, strict=True)}
        common = {i: v for i, v in values.items() if i in current}
        assert common.keys() == current.keys()
        print(source, "rank, tail, shared rank, shared tail, S01 rank", rank(values), tail(values, False),
              rank(common), tail(common, False), rank(current), "above cutoff", sorted(i for i in ids if values[i] > .5))
        for i in ids:
            print(source, i, float(values[i]), "2005 S01", sizes[i], current.get(i))
        # At least n - other calls must still have the dominant type.
        n = totals[-1][0]
        print(source, "Scar S01 upper bound", n, 1-comb(max(0, n-other), 2)/comb(n, 2))

    # Antunes Table 3.2. All pre-Feb 3 entries of 1+1+3 and 5Reg.
    # Allow any of the remaining types in Table 3.1 to fall before that day.
    def possible(counts, missing):
        for add in product(*(range(k+1) for k in missing)):
            freq = counts + add
            yield 1-sum(comb(k, 2) for k in freq)/comb(sum(freq), 2)

    panel = [t for t in rows if t.b.day == "2005-02-03"]
    choices = {"5727": list(possible((6, 8), (1,))), "5561": list(possible((11, 12), (3, 3, 1)))}
    losses = []
    for levels in product(*choices.values()):
        d = dict(zip(choices, levels, strict=True))
        losses.append(scores([replace(t, d=d[t.a.who]) for t in panel])[2])
    print("Antunes count combinations", len(losses), "D ranges", {i: (min(ds), max(ds)) for i, ds in choices.items()})
    print("Feb 3 history, fixed, original, alternative bounds", *scores(panel)[:3], min(losses), max(losses))


def spacing(calls, data):
    """Position of click three within a five-click train, including untyped calls."""
    fives = [c for c in calls if len(c.gaps) == 4]

    def position(c):
        return Fraction(sum(c.gaps[:2]), sum(c.gaps))

    scar = [c for c in fives if c.who == "5727" and c.day.startswith("2005")]
    for key, block in [("Scar 2005", scar), ("Jan 23", [c for c in scar if c.day == "2005-01-23"]),
                       ("Jan 26", [c for c in scar if c.day == "2005-01-26"])]:
        p = [position(c) for c in block]
        print("spacing", key, len(p), float(min(p)), float(max(p)),
              "both longer", sum(min(c.gaps[:2]) > max(c.gaps[2:]) for c in block))

    print("spacing Jan 26 all IDs", Counter(c.who for c in data.values()
                                            if c.day == "2005-01-26" and len(c.gaps) == 4))
    for within in [False, True]:
        scores = {}
        for i, block in sorted(group(fives, lambda c: c.who).items()):
            p = [(c.rec, position(c)) for c in block]
            diffs = [abs(x-y) for (a, x), (b, y) in combinations(p, 2) if not within or a == b]
            if len(block) >= 10 and diffs:
                scores[i] = sum(diffs)/len(diffs)
            print("spacing", within, i, len(block), len(diffs), float(scores[i]) if i in scores else None)
        print("spacing within", within, rank(scores), tail(scores, False), tail(scores, True))


def audit(rows, calls):
    older_counts(rows, calls)
    # Derivatives for all rules that increase copying up to a D cutoff.
    w = weights(rows)
    for d in sorted({t.d for t in rows}):
        print("prefix", d, sum(2*a*(t.h-t.b.quick)*(t.a.quick-t.h)
                               for a, t in zip(w, rows) if t.d <= d))
    for day in sorted({t.a.day for t in rows}):
        sub = [t for t in rows if t.a.day != day]
        print("oracle without", day, scores(sub)[0], monotone(sub, weights(sub), False))
    print("equal turns", *map(fmean, zip(*(t.errors() for t in rows))))
    print("first per fragment", *scores([g[0] for g in group(rows, lambda t: t.fragment).values()]))
    def opening(c):
        return split_five(len(c.gaps)+1, c.quick)

    for label, category in [("alternative types", lambda c: c.other),
                            ("count", lambda c: str(len(c.gaps)+1) if c.kind else ""),
                            ("split five", lambda c: opening(c) if c.kind else ""),
                            ("all openings", opening)]:
        alt = []
        recoded = [replace(c, kind=category(c)) for c in calls]
        for t in rows:
            kinds = [c.kind for c in recoded if c.who == t.a.who and c.day < t.a.day and c.kind]
            assert len(kinds) >= 10
            alt.append(replace(t, d=diversity(kinds)))
        print(label, rank(marker_scores(recoded)), *scores(alt))
    shifts = []
    for block in group(range(len(rows)), lambda i: (rows[i].b.day, rows[i].a.who)).values():
        losses = {}
        for k in range(len(block)):
            seq = tuple(rows[j].a.quick for j in block[k:]+block[:k])
            losses[seq] = sum(w[i]*(rows[i].h+(1-rows[i].d)*(x-rows[i].h)/2-rows[i].b.quick)**2
                              for x, i in zip(seq, block))
        shifts.append(losses.values())
    observed = scores(rows)[2]
    dist = [sum(s) for s in product(*shifts)]
    print("exact tail", sum(x <= observed+1e-12 for x in dist), len(dist))


def challenge(rows):
    # A constant weight with access to the outcomes is an optimistic benchmark.
    w = weights(rows)
    x = [t.a.quick-t.h for t in rows]
    slope = sum(a*b*(t.b.quick-t.h) for a, b, t in zip(w, x, rows))
    curve = sum(a*b*b for a, b in zip(w, x))
    best = min(.5, max(0., slope/curve))
    h, _, obs, *_ = scores(rows)
    print("best constant w and Brier", best, h - 2*slope*best + curve*best*best)
    monotone(rows, w)
    blocks = list(group(range(len(rows)), lambda i: (rows[i].b.day, rows[i].a.who)).values())
    print("block sizes, distinct rotations",
          [(len(b), len({tuple(rows[i].a.quick for i in b[k:]+b[:k]) for k in range(len(b))}))
           for b in blocks])
    rng, count = Random(713), 1
    for _ in range(9999):
        err = 0.
        for b in blocks:
            k = rng.randrange(len(b))
            for i, j in zip(b, b[k:]+b[:k]):
                t = rows[i]
                p = t.h + (1-t.d)*(rows[j].a.quick-t.h)/2
                err += w[i]*(p-t.b.quick)**2
        count += err <= obs + 1e-12
    print("rotation tail", count, "/ 10000")


def local_pace(rows):
    updated = [replace(t, h=(t.h+t.recent.quick)/2) if t.recent else t for t in rows]
    present = [t for t in updated if t.recent]
    for t in present:
        print("recent", t.b.key, t.recent.key, *t.predict()[:3])
    for panel, sample in [("all", updated), ("with_prior", present)]:
        if not sample:
            print("local", panel, 0)
            continue
        for label, part in [*sorted(group(sample, lambda t: t.b.day).items()), ("total", sample)]:
            print("local", panel, len(part), label, *scores(part)[:3])
        for date in sorted({t.b.day for t in sample}):
            rest = [t for t in sample if t.b.day != date]
            if rest:
                print("local", panel, "without", date, *scores(rest)[:3])


def matched_size(calls, i, n):
    """Count actual subsets, weighting each type profile by its multiplicity."""
    calls.sort()
    types = [r[2] for r in calls]
    counts = Counter(types)
    pairs = comb(n, 2)
    ways = Counter({(0, 0): 1})
    for freq in counts.values():
        new = Counter()
        for (size, equal), num in ways.items():
            for j in range(min(n-size, freq)+1):
                new[size+j, equal+comb(j, 2)] += num*comb(freq, j)
        ways = new
    above = sum(num for (size, equal), num in ways.items() if size == n and 2*equal < pairs)
    total = comb(len(types), n)
    assert total == sum(num for (size, _), num in ways.items() if size == n)
    windows = [diversity(types[k:k+n]) for k in range(len(types)-n+1)]
    print("matched", i, n, above, total, "windows", sum(v > .5 for v in windows), len(windows),
          min(windows), max(windows))
    print("strict types", i, dict(counts), "count D", diversity([r[3] for r in calls]))
    for rec, block in group(calls, lambda r: r[1]).items():
        inside, rest = [r[2] for r in block], [r[2] for r in calls if r[1] != rec]
        print("section", i, rec, len(block), diversity(inside) if len(inside) >= 10 else None,
              "without", diversity(rest) if len(rest) >= 10 else None)


def tags(d, april_sizes=None):
    """Separate marker tests. No tag calls enter the historical forecast."""
    roster = {("19", "6070"): ("sw078c", "TWEAK"), ("19", "5151"): ("sw078a", "FORK"),
              ("31", "5560"): ("sw090a", "PINCHY"), ("31", "5151"): ("sw090b", "FORK")}
    roster["26", "5151"] = ("sw085a", "FORK")
    stop = {"sw078a": 35600, "sw085a": 34260, "sw090b": 32485}  # dive.py
    dates = ("19/03/2015", "26/03/2015", "31/03/2015")
    if april_sizes:
        roster = {("16", "5720"): ("sw106a", "FRUIT"), ("16", "5719"): ("sw106b", "SOURSOP")}
        stop = {"sw106a": 30655, "sw106b": 32175}
        dates = ("16/04/2014",)
    path = checked(d / "S01/sperm-whale-dialogues.csv",
                   "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2")
    with path.open(encoding="utf-8-sig") as f:
        dialogue = group(csv.DictReader(f), lambda r: r["REC"][:6])
    path = checked(d / "retag.csv", "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    with path.open(encoding="utf-8-sig") as f:
        retag = group(csv.DictReader(f), lambda r: r["codaNUM2018"])
    with (d / "S01/DominicaCodas.csv").open(encoding="utf-8-sig") as f:
        tagged = [r for r in csv.DictReader(f) if r["IDN"] != "0" and
                  r["Date"].replace("-", "/") in dates]

    def match(a, b, ms):
        return a["nClicks"] == b["nClicks"] and all(
            abs(round(float(a[f"ICI{j}"])*1e9)-round(float(b[f"ICI{j}"])*1e9)) <= ms*MS
            for j in range(1, int(a["nClicks"])))

    for (day, i), label in roster.items():
        reasons = Counter()
        kinds, strict, openings, untyped = [], [], [], []
        retained = []
        for r in tagged:
            if (r["Date"][:2], r["IDN"]) != (day, i):
                continue
            if int(r["nClicks"]) >= 4 and any(s["Date"][:2] == day and s["IDN"] != i
                                               and match(r, s, 2) for s in tagged):
                reasons["disputed"] += 1
                continue
            candidates = retag[r["codaNUM2018"]]
            if len(candidates) != 1:
                reasons["nonunique/missing"] += 1
                continue
            s = candidates[0]
            if (s["Tag"], s["Name"]) != label or s["IDN"] != i or s["Whale"] != "1" or (
                    float(s["Focal"]) != 1 or not match(r, s, 1)):
                reasons["mismatch"] += 1
            elif "NOISE" in r["CodaType"]:
                reasons["untyped"] += 1
                untyped.append(split_five(int(r["nClicks"]), float(r["ICI1"]) <= .180))
            else:
                kinds.append(r["CodaType"])
                n = int(r["nClicks"])
                openings.append(split_five(n, float(r["ICI1"]) <= .180))
                t = float(s["TsTo"])
                same = [o for o in dialogue[s["Tag"]] if abs(t-float(o["TsTo"])) <= .001 and match(r, o, 1)]
                if (len(same) == 1 and same[0]["Whale"] == "1"
                        and t+float(s["Duration"]) < stop.get(s["Tag"], float("inf"))-30):
                    strict.append(r["CodaType"])
                    retained.append((t, s["REC"], r["CodaType"], n))
        pairs = list(combinations(kinds, 2))
        dif = sum(a != b for a, b in pairs)
        value = diversity(kinds) if len(kinds) >= 10 else None
        assert value is None or abs(value - dif/len(pairs)) < 1e-12
        print("tag", day, i, dict(reasons), "typed", len(kinds), dif, len(pairs), "D", value)
        print("strict", day, i, len(strict), diversity(strict) if len(strict) >= 10 else None)
        if april_sizes:
            matched_size(retained, i, april_sizes[i])
        if len(kinds) >= 10:
            print("count and split five", day, i, diversity([x.rstrip("q") for x in openings]),
                  diversity(openings), "quick fives", openings.count("5q"),
                  "including untyped", diversity(openings+untyped))
        if i == "5151":
            # Extreme completions put all missing calls in the largest type or each in a new one.
            n = reasons.total()
            major, freq = Counter(kinds).most_common(1)[0]
            print("Fork", day, "multiplicities", sorted(Counter(kinds).values(), reverse=True),
                  "restore all", diversity(kinds+[major]*n), diversity(kinds+list(range(n))))
            if day == "19":
                # The most common type remains largest even after dropping 29 of it.
                assert freq-(len(kinds)-32) > len(kinds)-freq
                balanced = [major]*(freq-len(kinds)+32) + [k for k in kinds if k != major]
                print("max D at n=32", diversity(balanced))


def report(rows, details, families=False):
    print("Brier H fixed variety reverse female adult prior")
    by_day = group(rows, lambda t: t.b.day)
    eras = [] if families else [("2005", [t for t in rows if t.b.day < "2006"]),
                                ("2010", [t for t in rows if t.b.day >= "2010"])]
    for label, part in [*sorted(by_day.items()), *eras, ("all", rows)]:
        if part:
            print(label, len(part), "quick", sum(t.b.quick for t in part),
                  *(f"{s:.9f}" for s in scores(part)))
    if not rows:
        return
    print("groups", len({t.fragment for t in rows}), "male A", sum(t.a.who in MALE for t in rows),
          "B2 clashes", sum(t.clash for t in rows))
    for label, sub in [("male", [t for t in rows if t.a.who in MALE]),
                       ("female", [t for t in rows if t.a.who not in MALE]),
                       ("clear B2", [t for t in rows if not t.clash])]:
        print(label, len(sub), *scores(sub)[:3])
    for x in sorted(set(by_day) | {c.who for t in rows for c in (t.a, t.b)}):
        keep = [t for t in rows if x not in (t.b.day, t.a.who, t.b.who)]
        if keep or families:
            print("without", x, len(keep), *scores(keep)[:3])
    challenge(rows)
    if details:
        print("turn date group A B IDA IDB lead_ms clash D X Y probabilities then losses")
        for t in rows:
            print("case", t.b.day, t.fragment, t.a.key, t.b.key, t.a.who, t.b.who, t.lead/MS,
                  int(t.clash), t.d, t.a.quick, t.b.quick, *t.predict(), *t.errors())
        local_pace(rows)


def credit_bound(data):
    shared = [c for c in data.values() if c.rec == data[43].rec]
    assert {c.key for c in shared} == set(range(42, 72))
    counts = Counter((c.who, c.kind) for c in shared)
    print("2009 credits", dict(counts))
    assert counts == {("5720", "4R2"): 12, ("5719", "1+1+3"): 15,
                      ("0", "4R2"): 1, ("0", "1+1+3"): 2}

    def allocations(total):
        # The balance goes to neither whale.
        return [(m, d) for m in range(total+1) for d in range(total-m+1)]

    cases = []
    for (m4, d4), (m5, d5) in product(allocations(13), allocations(17)):
        if min(m4+m5, d4+d5) >= 10:
            # Fill each original owner's slots with her credited calls first.
            errors = max(0, 12-m4) + max(0, 15-d5)
            cases.append((errors, m4*m5/comb(m4+m5, 2), d4*d5/comb(d4+d5, 2)))
    print("free anonymous maxima", *(max(r[i] for r in cases if r[0] == 0) for i in (1, 2)))
    print("minimum credit errors mother, daughter, both",
          *(min(r[0] for r in cases if all(r[i] > .5 for i in ids)) for ids in [(1,), (2,), (1, 2)]))


def family_test(d, data, original, details):
    """Test the fixed cutoff against female controls, keeping panels separate."""
    extra = select(data, CONTROLS)
    credit_bound(data)
    calls = original + extra
    roster = UNIT | CONTROLS
    kinds = marker_scores(calls)
    for i, g in sorted(group(calls, lambda c: c.who).items()):
        print("whale", i, roster[i], "M" if i in MALE else "F", len(g),
              sum(bool(c.kind) for c in g), "D", kinds.get(i))
    for sample in (CONTROLS.keys(), CONTROLS.keys() - {"5978"}):
        eligible = kinds.keys() & sample
        print("false male", sorted(i for i in eligible if kinds[i] > .5), "of", sorted(eligible))
    families = [("5703", "5722"), ("5727", "5560"), ("6035", "5151"),
                ("5719", "5720"), ("5978", "5987")]
    for field in ("kind", "other"):
        scores_by_id = marker_scores(calls, field)
        recordings = group(calls, lambda c: (c.day, c.rec))
        for child, mother in families:
            gap = None
            if {child, mother} <= scores_by_id.keys():
                gap = scores_by_id[child] - scores_by_id[mother]
            paired = []
            for (date, _), g in recordings.items():
                a, b = ([getattr(c, field) for c in g if c.who == i and getattr(c, field)]
                        for i in (child, mother))
                if min(len(a), len(b)) >= 2:
                    paired.append(diversity(a)-diversity(b))
                    if details:
                        print("paired", field, child, date, min(c.key for c in g),
                              len(a), len(b), paired[-1])
            print("gap", field, child, mother, gap, "shared", len(paired),
                  fmean(paired) if paired else None)
    tags(d, Counter(c.who for c in extra if c.kind and CONTROLS[c.who] == "A"))
    panel = turns(d, data, extra, keys=(5, 6, 7, 8))
    report(panel, details, families=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--audit", action="store_true", help="post hoc checks on the full panel")
    parser.add_argument("--tags", action="store_true", help="additional March 2015 check")
    parser.add_argument("--families", action="store_true", help="separate A and J controls")
    args = parser.parse_args()
    if args.families and (not args.all or args.tags or args.audit):
        parser.error("use --families with --all, separately from --tags and --audit")
    if args.audit and not args.all:
        parser.error("--audit requires --all")
    data = load(args.folder, args.all)
    good = select(data, UNIT)
    if args.families:
        family_test(args.folder, data, good, args.details)
        raise SystemExit
    marker(good, args.details)
    panel = turns(args.folder, data, good)
    report(panel, args.details)
    if args.audit:
        stability(good)
        audit(panel, good)
        spacing(good, data)
    if args.tags:
        tags(args.folder)
