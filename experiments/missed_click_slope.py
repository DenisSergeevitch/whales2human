"""Do T-1298's six negative slopes survive missed and extra clicks? See missed-click-slope-plan.md.

  python -s -E missed_click_slope.py DominicaCodas.csv pacific_coda_data.csv data_MedSpermWhales_AnalysedCodas.csv --count | --control [processes] | --score
  python -s -E missed_click_slope.py --rates sperm-whale-dialogues.csv dswp-2014-2016-retagged-maor-2025.csv DominicaCodas.csv

Rows, date rule, slope and sign-flip test come unchanged from longer_faster.py (T-1298). Needs NumPy.
Corrected after the score: neighbouring dates are one encounter, so the reading flips whole encounters. The test by date is still printed.
Only --score computes a slope with real tempo that T-1298 has not published. --control shuffles tempo within every date first.
"""
import collections
import concurrent.futures
import csv
import datetime
import hashlib
import pathlib
import sys

import numpy as np

import longer_faster as lf
import ornament_agreement as views

SIX = ("EC1", "PALI", "PO", "RI", "SH", "SI")
TOLERANCE = .1  # every gap within 10%, from T-1489
LIMIT = .05  # share of codas with a wrong click count, from --rates
DETECTOR = .3  # share left incomplete by the published automatic detector
RATES = (.01, LIMIT, .1, .2, DETECTOR)
JOIN = 3  # dates of a group up to this many days apart are one encounter. The others are shown beside it
JOINS = (1, 2, JOIN)
SHA = ("53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
       "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
       "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71")


# --- marking errors: gaps of one coda (and of another coda of its date) -> gaps as they would be marked

def merge(g, i):
    return np.r_[g[:i], g[i] + g[i + 1], g[i + 2:]]


def miss_inner(g, other, rng):
    return merge(g, rng.integers(len(g) - 1))


def miss_end(g, other, rng):
    return g[1:] if rng.random() < .5 else g[:-1]


def extra_inner(g, other, rng):
    i, u = rng.choice(len(g), p=g / g.sum()), rng.random()
    return np.r_[g[:i], g[i] * u, g[i] * (1 - u), g[i + 1:]]


def extra_end(g, other, rng):
    return np.r_[g, rng.choice(other)]


def joined(g, other, rng):
    return np.r_[g, 2 * max(g.max(), other.max()), other]


def overlapped(g, other, rng):
    return np.diff(np.sort(np.r_[0, np.cumsum(g), rng.random() * g.sum() + np.r_[0, np.cumsum(other)]]))


ERRORS = {f.__name__: f for f in (miss_inner, miss_end, extra_inner, extra_end, joined, overlapped)}
ERRORS["miss_inner_long"] = miss_inner  # the same, but a coda's chance grows with its number of inner clicks


def damage(rows, kind, rate, rng):
    """Rows with one marking error in a share of codas, and which rows were hit. T-1298's 3 to 10 clicks still apply."""
    days, out, hit = by_date(rows), [], []
    for index in days.values():
        n = np.array([len(rows[i][3]) for i in index])
        p = rate * (n - 1) / (n - 1).mean() if kind == "miss_inner_long" else np.full(len(n), rate)
        for i, bad in zip(index, rng.random(len(n)) < p):
            r = rows[i]
            if bad:
                r = r[:3] + (ERRORS[kind](r[3], rows[rng.choice(index)][3], rng),)
            if 2 <= len(r[3]) <= 9:
                out.append(r)
                hit.append(bad)
    return out, np.array(hit)


def by_date(rows):
    days = collections.defaultdict(list)
    for i, r in enumerate(rows):
        days[r[0], r[2]].append(i)
    return days


def shuffled(rows, rng, b=0, spread=None):
    """Tempo dealt out again among the codas of each date, each keeping its rhythm. Then a slope b, plus a draw from spread, is planted."""
    out = list(rows)
    for (name, _), index in by_date(rows).items():
        tempo = rng.permutation([rows[i][3].mean() for i in index])
        s = b + (rng.choice(spread[name]) if spread and name in spread else 0)
        for i, m in zip(index, tempo):
            g = rows[i][3]
            out[i] = rows[i][:3] + (g / g.mean() * m * len(g) ** s,)
    return out


# --- screens

def near(short, long):
    """For lists of gap vectors: which short ones equal, gap by gap, some long one, and which long ones equal some short one."""
    if not len(short) or not len(long):
        return np.zeros(len(short), bool), np.zeros(len(long), bool)
    a, b = np.array(short), np.array(long)
    ok = (np.abs(b[None] / a[:, None] - 1) <= TOLERANCE).all(2)
    return ok.any(1), ok.any(0)


def suspects(rows):
    """Flags over rows: 'missed' equals another coda of its group and date with one inner click taken out (the screen of T-1489),
    'extra' is that other coda, 'joined' splits at its longest gap, 10% above any other, into two codas that each equal another coda of the date."""
    flag = {k: np.zeros(len(rows), bool) for k in ("missed", "extra", "joined")}
    for index in by_date(rows).values():
        size = collections.defaultdict(list)
        for i in index:
            size[len(rows[i][3])].append(i)
        for k, longer in size.items():
            whole = [rows[i][3] for i in longer]
            short = size.get(k - 1, [])
            for j in range(k - 1):
                a, b = near([rows[i][3] for i in short], [merge(g, j) for g in whole])
                flag["missed"][np.array(short, int)[a]] = True
                flag["extra"][np.array(longer, int)[b]] = True
            for j in range(2, k - 2):
                left = near([g[:j] for g in whole], [rows[i][3] for i in size.get(j, [])])[0]
                right = near([g[j + 1:] for g in whole], [rows[i][3] for i in size.get(k - j - 1, [])])[0]
                pause = np.array([g[j] >= (1 + TOLERANCE) * np.delete(g, j).max() for g in whole])
                flag["joined"][np.array(longer, int)[left & right & pause]] = True
    return flag


def without(rows, flag):
    return [r for r, f in zip(rows, flag) if not f]


def placebo(rows, flag, rng):
    """As many codas taken out at random from the same date and click count."""
    out = np.zeros(len(rows), bool)
    cells = collections.defaultdict(list)
    for i, r in enumerate(rows):
        cells[r[0], r[2], len(r[3])].append(i)
    for index in cells.values():
        out[rng.permutation(index)[:flag[index].sum()]] = True
    return out


# --- the rule

def slopes(rows):
    return {k: np.array([lf.slope(x, y) for x, y in v]) for k, v in lf.by_day(rows).items()}


def tested(b, rng, draws=20000, unit=None):
    """T-1298's sign flips and Holm step on given date slopes. With unit = encounters(rows, join) whole encounters are flipped."""
    flipped = {k: np.bincount(unit[k], d) for k, d in b.items()} if unit else b
    result = lf.test({k: [(v, 0) for v in d] for k, d in flipped.items()}, rng, lambda v, _: v, draws)
    return {k: [b[k].mean(), p, b[k], holm] for k, (_, p, _, holm) in result.items()}


def calendar(group, d):
    """The three tables write year-month-day (Pacific), month/day/year (Mediterranean) and day/month/year (Dominica)."""
    if d[0] > 31:
        return datetime.date(*d)
    return datetime.date(d[2], d[0], d[1]) if group in ("BAL", "HEL") else datetime.date(*d[::-1])


def encounters(rows, join):
    """{group: number of the encounter of each date slope, in the order of slopes(rows)}"""
    days = collections.defaultdict(list)
    for (k, d), index in sorted(by_date(rows).items()):
        n = [len(rows[j][3]) for j in index]
        if len(n) >= 20 and len(n) - max(collections.Counter(n).values()) >= 5:  # as in lf.by_day, checked below
            days[k].append(calendar(k, d).toordinal())
    out = {}
    for k, b in slopes(rows).items():
        assert len(days[k]) == len(b), k
        order = np.argsort(days[k])
        out[k] = np.empty(len(b), int)
        out[k][order] = np.r_[0, np.cumsum(np.diff(np.array(days[k])[order]) > join)]
    return out


def passes(result):
    return {k for k in SIX if k in result and result[k][0] < 0 and result[k][3] <= .05}


def error_slope(rows, rate, rng, worlds=100):
    """{kind: {group: mean slope that this marking error alone makes when tempo is shuffled}}"""
    clean = [slopes(shuffled(rows, rng)) for _ in range(worlds)]
    zero = {k: np.mean([w[k].mean() for w in clean]) for k in clean[0]}
    out = {}
    for kind in ERRORS:
        v = [slopes(damage(shuffled(rows, rng), kind, rate, rng)[0]) for _ in range(worlds)]
        out[kind] = {k: np.mean([w[k].mean() for w in v if k in w]) - zero[k] for k in zero}
    return out


def worst(table):
    return {k: min(0, min(t[k] for t in table.values())) for k in next(iter(table.values()))}


def survivors(rows, bias, rng, draws=20000):
    """(all three, T-1298's test, after the screen, after taking off the slope that errors alone make, all three by encounter)"""
    b = slopes(rows)
    kept = without(rows, suspects(rows)["missed"])
    steps = (b, rows), (slopes(kept), kept), ({k: v - bias[k] for k, v in b.items()}, rows)
    raw, screen, offset = (passes(tested(v, rng, draws)) for v, _ in steps)
    own = rng.spawn(1)[0]  # leaves the draws of the test by date as they were
    whole = [passes(tested(v, own, draws, encounters(r, JOIN))) for v, r in steps]
    return raw & screen & offset, raw, screen, offset, set.intersection(*whole)


# --- commands

def line(d, form="{:+.3f}"):
    return "  ".join(f"{k} " + form.format(v) for k, v in d.items())


def rates(dialogues, retagged, catalogue):
    source = list(csv.DictReader(open(dialogues, newline="")))
    times = collections.defaultdict(list)
    for i, r in enumerate(source):
        times[r["REC"][2:6]].append(i)
    total, wrong = collections.Counter(), collections.Counter()
    for a in sorted(times):
        for b in sorted(times):
            if a < b and a[:3] == b[:3]:
                # any window of five starts, 20 ms, as in ornament-agreement.md
                for i, j in links(source, times[a], times[b]):
                    n, m = int(source[i]["nClicks"]), int(source[j]["nClicks"])
                    if min(n, m) <= 10 and max(n, m) >= 3:
                        total[a[:3]] += 1
                        wrong[a[:3]] += n != m
    n, k = sum(total.values()), sum(wrong.values())
    z, p = 1.96, k / n
    high = (p + z * z / 2 / n + z * (p * (1 - p) / n + z * z / 4 / n / n) ** .5) / (1 + z * z / n)
    print(f"one call marked on two tags, 3 to 10 clicks on either: click count differs in {k} of {n} = {p:.1%}, 95% upper limit {high:.1%}")
    print("  by day of year:", {d: f"{wrong[d]} of {total[d]}" for d in total})
    old = {r["codaNUM2018"]: int(r["nClicks"]) for r in csv.DictReader(open(catalogue, encoding="utf-8-sig", newline=""))}
    change = collections.Counter()
    for r in csv.DictReader(open(retagged, newline="")):
        if 3 <= old.get(r["codaNUM2018"], 0) <= 10:
            change[int(float(r["nClicks"])) - old[r["codaNUM2018"]]] += 1
    print(f"later release of 2014-2016 against DominicaCodas, same coda number: change of click count {dict(change)}, "
          f"{1 - change[0] / sum(change.values()):.1%} of {sum(change.values())}")


def links(source, a, b):
    n, r = 5, 20000
    pairs, _, _ = views.match(views.starts(source, a), views.starts(source, b), n, r)
    return {(a[i], b[j]) for i, j in pairs}


SCENARIOS = [(None, 0, 0), ("miss_inner", LIMIT, 0), ("miss_inner_long", LIMIT, 0), ("extra_inner", LIMIT, 0), ("overlapped", LIMIT, 0),
             ("miss_inner", .1, 0), ("miss_inner", DETECTOR, 0)] + [("miss_inner", LIMIT, s) for s in (-.1, -.2, -.3, -.4, -.6, -1)]


def errors_at(rows, rate, rng):
    table = error_slope(rows, rate, rng)
    text = [f"  {rate:4.0%} {kind:16s} {line(t, '{:+.2f}')}" for kind, t in table.items()]
    return "\n".join(text + [f"  {rate:4.0%} most negative    {line(worst(table))}"])


def screen_check(rows, name, rng):
    """Shuffled tempo without errors: share removed, mean slope before, after the screen and after random removal, dates passing."""
    seen = collections.defaultdict(list)
    for _ in range(100):
        world = shuffled(rows, rng)
        flag = suspects(world)[name]
        before, kept, random = slopes(world), slopes(without(world, flag)), slopes(without(world, placebo(world, flag, rng)))
        for k in before:
            if k in kept and k in random:
                share = np.mean([f for r, f in zip(world, flag) if r[0] == k])
                seen[k].append((share, before[k].mean(), kept[k].mean(), random[k].mean()))
    return "\n".join(f"  {name:7s} {k:5s} " + "{:.1%}  {:+.3f}  {:+.3f}  {:+.3f}".format(*np.mean(v, 0)) + f"  ({len(v)} worlds)" for k, v in seen.items())


def found(rows, rng):
    """Real codas, errors planted in 5%, counts only: share of the planted ones that a screen finds."""
    text = []
    for kind, name in (("miss_inner", "missed"), ("extra_inner", "extra"), ("joined", "joined")):
        world, hit = damage(rows, kind, LIMIT, rng)
        flag = suspects(world)[name]
        text.append(f"  {kind:12s} " + line({k: np.mean([f for r, f, h in zip(world, flag, hit) if h and r[0] == k]) for k in SIX}, "{:.0%}"))
    return "\n".join(text)


def power(rows, scenario, rng, worlds=100):
    kind, rate, slope = scenario
    spread = {k: v - v.mean() for k, v in slopes(rows).items()}
    bias = worst(error_slope(rows, LIMIT, np.random.default_rng(lf.SEED)))
    seen = [collections.Counter() for _ in range(5)]
    for _ in range(worlds):
        world = shuffled(rows, rng, slope, spread)
        if kind:
            world, _ = damage(world, kind, rate, rng)
        for c, s in zip(seen, survivors(world, bias, rng, 2000)):
            c.update(s)
    text = [f"  planted {slope:+.1f}, {kind or 'no error'} {rate:.0%}"]
    return "\n".join(text + [f"    {t:9s}" + line({k: c[k] / worlds for k in SIX}, "{:.2f}") for t, c in zip(("survives", "T-1298", "screen", "offset", "by enc."), seen)])


def control(rows, processes):
    """Everything here has tempo shuffled, or only counts. Each part has its own seed, so the number of processes does not matter."""
    parts = [(errors_at, (rate,)) for rate in RATES] + [(screen_check, (n,)) for n in ("missed", "extra", "joined")] + [(found, ())]
    parts += [(power, (s,)) for s in SCENARIOS]
    titles = {errors_at: "slope made by marking errors in a share of codas when tempo is shuffled (100 worlds)",
              screen_check: "screens on shuffled tempo without errors: share removed, slope before, after, after random removal of as many",
              found: "share of errors planted in 5% of real codas that a screen finds (counts, no slope)",
              power: "share of 100 worlds in which each group passes. Dates vary as in T-1298"}
    with concurrent.futures.ProcessPoolExecutor(processes) as pool:
        jobs = [(f, pool.submit(f, rows, *args, np.random.default_rng([lf.SEED, i]))) for i, (f, args) in enumerate(parts)]
        last = None
        for f, job in jobs:
            if f is not last:
                print("\n" + titles[f])
            last = f
            print(job.result(), flush=True)


def count(rows):
    """How many codas and dates are left. No slope."""
    print("codas, dates used by T-1298", {k: (sum(r[0] == k for r in rows), len(v)) for k, v in lf.by_day(rows).items()})
    for name, f in suspects(rows).items():
        left = lf.by_day(without(rows, f))
        print(f"{name:7s} removed", {k: sum(bool(x) for r, x in zip(rows, f) if r[0] == k) for k in lf.by_day(rows)}, "dates left", {k: len(v) for k, v in left.items()})


def score(rows, rng):
    b = slopes(rows)
    table = {rate: error_slope(rows, rate, np.random.default_rng([lf.SEED, i])) for i, rate in enumerate(RATES)}  # as in --control
    bias = worst(table[LIMIT])
    flag = suspects(rows)
    steps = {"T-1298 again": tested(b, rng),
             "SCREEN, without codas that look like another one with a missed click": tested(slopes(without(rows, flag["missed"])), rng),
             "OFFSET, slope that errors alone make at the limit taken off": tested({k: v - bias[k] for k, v in b.items()}, rng)}
    for title, result in steps.items():
        lf.show(title, result)
    print("\ntaken off:", line(bias))
    for k in SIX:
        failed = [title.split(",")[0] for title, result in steps.items() if k not in passes(result)]
        print(f"  {k:5s} " + ("falls: " + ", ".join(failed) if failed else "SURVIVES"))
    print(f"BY DATE: {len(set.intersection(*map(passes, steps.values())))} of 6 survive")
    for rate in RATES:
        w = worst(table[rate])
        print(f"errors in {rate:.0%}: pass with the slope taken off", sorted(passes(tested({k: v - w[k] for k, v in b.items()}, rng))), " taken off", line(w))
    for name in ("extra", "joined"):
        lf.show(f"without suspects: {name}", tested(slopes(without(rows, flag[name])), rng))
    lf.show("without all three kinds of suspects", tested(slopes(without(rows, flag["missed"] | flag["extra"] | flag["joined"])), rng))
    for name, f in flag.items():
        v = [slopes(without(rows, placebo(rows, f, rng))) for _ in range(200)]
        print(f"as many codas removed at random, {name}: ", line({k: np.mean([w[k].mean() for w in v if k in w]) for k in b}))
    by_encounter(rows, b, flag, {rate: worst(t) for rate, t in table.items()})


def by_encounter(rows, b, flag, bias):
    """Correction after the score: whole encounters are flipped. Holm step over all ten groups, however few encounters a group has."""
    kept, strict = without(rows, flag["missed"]), without(rows, flag["missed"] | flag["extra"] | flag["joined"])
    steps = {"T-1298": (b, rows), "screen": (slopes(kept), kept), "offset": ({k: v - bias[LIMIT][k] for k, v in b.items()}, rows)}
    others = {"all three kinds of suspects out": (slopes(strict), strict)}
    others |= {f"offset at {rate:.0%} errors": ({k: v - bias[rate][k] for k, v in b.items()}, rows) for rate in RATES}
    for join in JOINS:
        rng, passed = np.random.default_rng([lf.SEED, join]), []
        print(f"\nBY ENCOUNTER, dates up to {join} days apart joined" + (" (main rule)" if join == JOIN else ""))
        for title, (v, r) in steps.items():
            unit = encounters(r, join)
            result = tested(v, rng, 200000, unit)
            passed.append(passes(result))
            for k, (mean, p, d, holm) in result.items():
                print(f"  {title:7s} {k:5s} {len(d):3d} dates {unit[k].max() + 1:3d} encounters  {mean:+.3f}  p {p:.5f}  adjusted {holm:.5f}")
        survive = set.intersection(*passed)
        print(f"  {'READING' if join == JOIN else 'reading'}: {len(survive)} of 6 survive, {sorted(survive)}")
        for title, (v, r) in others.items():
            print(f"  {title}: pass", sorted(passes(tested(v, rng, 200000, encounters(r, join)))))


def main():
    if sys.argv[1] == "--rates":
        return rates(*sys.argv[2:5])
    for path, digest in zip(sys.argv[1:4], SHA):
        if hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest() != digest:
            sys.exit(f"unexpected version of {path}")
    rows = [r[:3] + (np.array(r[3]),) for r in lf.load(sys.argv[1:4])[0]]
    rng = np.random.default_rng(lf.SEED)
    if "--count" in sys.argv:
        count(rows)
    if "--control" in sys.argv:
        control(rows, int(sys.argv[-1]) if sys.argv[-1].isdigit() else 1)
    if "--score" in sys.argv:
        score(rows, rng)


if __name__ == "__main__":
    main()
