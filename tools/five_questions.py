"""Five questions to ask before a score is opened. The page is five-questions.md.

  In a program:  sys.path.insert(0, "tools"); from five_questions import try_rule, constant, carried
                 try_rule(rule, {"perfect": f, "nothing": g, "real": h})    questions 1, 2 and 3
                 constant(rows)                                             question 4
                 carried(gains)                                             question 5
  In a shell:    python3 -I tools/five_questions.py rows FILE.csv [--log]   questions 4 and 5 for a finished table
                 python3 -I tools/five_questions.py cases                   one real case for each question

FILE.csv has the columns group, outcome, baseline and, if you have it, cue. A group is a date or an encounter,
an outcome is 0 or 1 or any number, and the last two are forecasts of it. Leave cue out until the score is open.
Python 3.9 or later, standard library only."""

import csv
import math
import random
import sys

PERFECT, NOTHING, REAL = 0.95, 0.10, 0.80  # limits for a remark, a convention and not a law


def interval(k, n, z=1.96):
    """95% range (Wilson) of a share of k in n"""
    p, d = k / n, 1 + z * z / n
    m, w = (p + z * z / 2 / n) / d, z / d * math.sqrt(p * (1 - p) / n + z * z / 4 / n / n)
    return max(0.0, m - w), min(1.0, m + w)


def try_rule(rule, worlds, n=2000, seed=1):
    """Run your own pass rule on made-up studies.

    worlds: name -> function(rng) that returns one made-up study, in the form your rule reads.
    rule(study) returns True (passed), False (not passed) or None (no verdict, counted as not passed).
    Returns name -> (share passed, low, high, share without a verdict)."""
    out = {}
    for name, make in worlds.items():
        rng = random.Random(f"{seed} {name}")
        said = [rule(make(rng)) for _ in range(n)]
        if any(s is not None and s not in (True, False) for s in said):
            raise ValueError("the rule must return True, False or None")
        said = [None if s is None else bool(s) for s in said]  # numpy's True is not the object True
        k = sum(s is True for s in said)
        out[name] = (k / n, *interval(k, n), sum(s is None for s in said) / n)
    return out


def remarks(result):
    """What the shares say about questions 1 to 3"""
    out = []
    if "perfect" in result and result["perfect"][0] < PERFECT:
        out.append("1: a perfect answer does not reach the limit reliably. A miss says nothing about whales.")
    if "nothing" in result and result["nothing"][0] > NOTHING:
        out.append("2: the rule also passes when nothing is there. A pass says nothing about whales.")
    if "real" in result and result["real"][0] < REAL:
        out.append("3: an effect of this size is often missed. A miss does not rule it out.")
    return out or ["no remark on questions 1 to 3"]


def finite(name, values):
    """Refuse nan and infinity. Every comparison with nan is false, so it would pick a winner by itself."""
    if not all(math.isfinite(v) for v in values):
        raise ValueError(f"{name}: every number must be finite, found nan or infinity")


def chances(name, values):
    """Refuse a chance outside 0 to 1. Log loss clips its forecast, so 5 would count as nearly certain."""
    if not all(0 <= v <= 1 for v in values):
        raise ValueError(f"{name}: log loss needs forecasts from 0 to 1")


def sign(x):
    return (x > 0) - (x < 0)


def loss(outcome, forecast, kind):
    if kind == "square":
        d = outcome - forecast
        return d * d  # ** would stop with an error of its own on huge numbers
    p = min(max(forecast, 1e-6), 1 - 1e-6)
    return -math.log(p if outcome else 1 - p)


def constant(rows, kind="square"):
    """Question 4. rows: (group, outcome, baseline forecast or None).

    The constant for a group is the mean outcome of all other groups, so it is known before that group is scored.
    kind: "square" or "log" (outcomes 0 and 1 only).
    Returns the mean loss of the constant and of the baseline, over cases and over groups."""
    groups = {}
    for g, y, b in rows:
        groups.setdefault(g, []).append((float(y), None if b is None else float(b)))
    if len(groups) < 2:
        raise ValueError("at least two groups are needed")
    finite("outcome", (y for v in groups.values() for y, _ in v))
    finite("baseline", (b for v in groups.values() for _, b in v if b is not None))
    if kind == "log" and any(y not in (0, 1) for v in groups.values() for y, _ in v):
        raise ValueError("log loss needs outcomes 0 and 1")
    if kind == "log":
        chances("baseline", (b for v in groups.values() for _, b in v if b is not None))
    total, count = sum(y for v in groups.values() for y, _ in v), sum(map(len, groups.values()))
    con, base = [], []
    for v in groups.values():
        c = (total - sum(y for y, _ in v)) / (count - len(v))
        con.append([loss(y, c, kind) for y, _ in v])
        base.append([loss(y, b, kind) for y, b in v if b is not None])
    over = lambda z: (sum(map(sum, z)) / sum(map(len, z)), sum(sum(v) / len(v) for v in z) / len(z))
    if any(base) and [len(v) for v in base] != [len(v) for v in con]:
        raise ValueError("the baseline must have a forecast for every row, or for none")
    out = {"constant": over(con), "baseline": over(base) if any(base) else None}
    finite("loss", (x for v in out.values() if v for x in v))  # huge numbers can overflow
    return out


def carried(gains):
    """Question 5. gains: (group, gain of one case), above 0 if the cue helped.

    Returns the mean over cases, the mean over groups, the same two with each group left out, and
    the groups without which either mean has another sign. A tie, exactly 0, is a sign of its own:
    a tie that stays a tie is no change, a gain that becomes a tie is one."""
    groups = {}
    for g, x in gains:
        groups.setdefault(g, []).append(float(x))
    if len(groups) < 2:
        raise ValueError("at least two groups are needed")
    finite("gain", (x for v in groups.values() for x in v))

    def both(names):
        v = [groups[g] for g in names]
        # fsum, since .1 + .2 - .1 - .2 is not 0 with sum, and a tie would get a sign
        return math.fsum(x for g in v for x in g) / sum(map(len, v)), math.fsum(math.fsum(x) / len(x) for x in v) / len(v)

    try:
        full = both(groups)
        out = {g: both([h for h in groups if h != g]) for g in groups}
    except OverflowError:
        raise ValueError("mean gain: the gains are too large to add up") from None
    finite("mean gain", (x for v in (full, *out.values()) for x in v))
    flips = [g for g, v in out.items() if (sign(v[0]), sign(v[1])) != (sign(full[0]), sign(full[1]))]
    return {"cases": full[0], "groups": full[1], "without": out, "flips": flips, "n": {g: len(v) for g, v in groups.items()}}


def show_carried(r):
    print(f"5  gain, every case equal {r['cases']:+.4f}, every group equal {r['groups']:+.4f}")
    full = sign(r["cases"]), sign(r["groups"])
    for g, (a, b) in r["without"].items():
        tie = any(x != y and 0 in (x, y) for x, y in zip(full, (sign(a), sign(b))))
        note = "" if g not in r["flips"] else "   the sign changes to or from a tie" if tie else "   the sign turns"
        print(f"     without {g} (n = {r['n'][g]}): {a:+.4f}, {b:+.4f}{note}")
    if full == (0, 0):
        print("   A tie with both weightings: the cue neither helped nor hurt.")
    elif 0 in full:
        print("   One weighting gives a tie, the other does not. Say in the plan which one counts.")
    elif full[0] != full[1]:
        print("   The two weightings disagree in sign. Say in the plan which one counts.")
    print("   One group decides the sign: " + ", ".join(map(str, r["flips"])) if r["flips"] else "   No single group decides the sign.")


def rows_command(path, kind):
    with open(path, encoding="utf-8-sig", newline="") as f:
        table = list(csv.DictReader(f))
    need = {"group", "outcome", "baseline"} - set(table[0] if table else ())
    if need:
        raise SystemExit(f"{path}: no rows, or a column is missing: {', '.join(sorted(need))}")
    rows = [(t["group"], float(t["outcome"]), float(t["baseline"])) for t in table]
    r, gain = constant(rows, kind), None
    if "cue" in table[0]:  # everything is checked and counted before the first line is printed
        cue = [float(t["cue"]) for t in table]
        finite("cue", cue)
        if kind == "log":
            chances("cue", cue)
        gain = carried([(g, loss(y, b, kind) - loss(y, c, kind)) for (g, y, b), c in zip(rows, cue)])
    print(f"4  {kind} loss, lower is better    every case equal   every group equal")
    for name in ("constant", "baseline"):
        print(f"     {name:<27}{r[name][0]:16.4f}{r[name][1]:20.4f}")
    worse = [w for w, c, b in zip(("cases", "groups"), r["constant"], r["baseline"]) if b >= c]
    print(f"   The baseline is no better than one constant number ({' and '.join(worse)} equal)." if worse else "   The baseline beats one constant number.")
    if gain:
        show_carried(gain)
    else:
        print("5  no column cue, so nothing is said about the gain")


# One real case for each question, from numbers printed in the works named. The authors' verdicts stand.

HELD_WRONG, CLICKS = 7, 234  # #3951, page
BOUNDS = [5.021963, 4.938314, 4.922592, 4.878383, 4.793216, 4.782444, 4.868102]  # km, #3861, experiments/click-range/result.txt
YES = {2005: (241, 245), 2008: (1, 1), 2009: (82, 83), 2010: (39, 42), 2016: (48, 53), 2017: (306, 331)}  # yes, all; #4001, page
DATES = {"29 Apr 2014": (4124, .542 - .478), "19 Mar 2015": (26, .448 - .667), "31 Mar 2015": (27996, .565 - .510),
         "1 Apr 2015": (2278, .576 - .511), "12 May 2016": (144, .833 - .583)}  # comparisons (our recount), gain; #3736, page


def forward_wins(study):
    """#3951: at least 20 clicks on which the two rules differ, and forward right more often than held"""
    forward, held = study
    differ = [(f, h) for f, h in zip(forward, held) if f != h]
    if len(differ) < 20:
        return None
    return sum(f for f, _ in differ) > len(differ) / 2


def perfect_forward(rng):
    held = [i >= HELD_WRONG for i in range(CLICKS)]
    rng.shuffle(held)
    return [True] * CLICKS, held


def start_anywhere(rng):
    """#3861: a start at a random moment of one of the seven minutes, or up to 30 s outside it"""
    return rng.choice(BOUNDS), rng.uniform(-30, 90)


def keeps_floor(study):
    """The distance bound holds at some moment of the minute. At 6 m/s and 1 s of clock error, are 4 km left at the start?"""
    bound, t = study
    return bound - 6 * (max(abs(t), abs(60 - t)) + 1) / 1000 >= 4


def warnings(rate):
    return lambda rng: [rng.random() < rate for _ in range(11)]


def beats_silence(hits):
    """#3746: one point for a hit, minus one for a false alarm, silence has 0"""
    return 2 * sum(hits) > len(hits)


def cases():
    def line(name, r):
        print(f"     {name:<44}passes in {100 * r[0]:5.1f}% ({100 * r[1]:.1f} to {100 * r[2]:.1f})" + (f", no verdict in {100 * r[3]:.0f}%" if r[3] else ""))

    print("1  #3951: can forward motion beat the held position?")
    r = try_rule(forward_wins, {"perfect": perfect_forward})
    line("forward is always right", r["perfect"])
    print("  ", *remarks(r))
    print("2  #3861: does every start keep a distance of 4 km?")
    r = try_rule(keeps_floor, {"nothing": start_anywhere})
    line("a start at any random moment", r["nothing"])
    print("  ", *remarks(r))
    print("3  #3746: does a dive warning beat silence with 11 warnings?")
    r = try_rule(beats_silence, {"perfect": warnings(1), "nothing": warnings(3 / 38), "real": warnings(.4)}, n=20000)
    line("every warning is right", r["perfect"])
    line("as good as the plain rule, 3 of 38", r["nothing"])
    line("five times better, 40% right", r["real"])
    print("  ", *remarks(r))
    print("4  #4001: is the baseline better than one constant?")
    rows = [(y, int(i < yes), None) for y, (yes, n) in YES.items() for i in range(n)]
    c = constant(rows)["constant"][0]
    print(f"     constant from the other years {c:.6f}, baseline on the page 0.050955, lower is better")
    print("   4: the baseline is no better than one constant number. A comparison with it says little.")
    print("5  #3736: does one date carry the gain? Here one value for each date, so the two columns are the same")
    show_carried(carried([(d, g) for d, (_, g) in DATES.items()]))
    small = [n for n, _ in DATES.values() if n < 1000]
    print(f"   The two smallest dates have {sum(small)} of {sum(n for n, _ in DATES.values())} comparisons and two fifths of the weight.")


def main(argv):
    if argv == ["cases"]:
        cases()
    elif len(argv) in (2, 3) and argv[0] == "rows" and (len(argv) == 2 or argv[2] == "--log"):
        rows_command(argv[1], "log" if len(argv) == 3 else "square")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
