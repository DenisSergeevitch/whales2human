#!/usr/bin/env python3
"""The count of plan.md again, from rows.csv, pairs.csv and the words of the plan alone. Borrowed: only `factor` of cover.py. Needs numpy.

python3 -B recount.py                the marks, what is left within 10 s and from 10 to 20 s, the answer, checks 2 and 4
python3 -B recount.py --other        the same wherever the plan can be read in another way, and other lots
python3 -B recount.py --firm         how firm the numbers are: rounding of the tables, other lots, other low marks
python3 -B recount.py --check        the tables against themselves, and this program against the example of the plan
python3 -B recount.py --encounters   n, m, w, A, B, a, b of every encounter

Readings fixed before the first result was printed (the other ones stand under --other):
  windows      .6 <= seconds <= 10 on both sides of the row; late is 10 < seconds <= 20, so that no row counts twice
  later look   only rows with 20 s of sound after them, in all four parts: every row is its own yardstick
  arms         made longer on the plain scale of the number, as cover.py does it
  check 2      "alike" is measured like the low marks, sum of l over sum of sqrt(c1 c2)
  lot          numpy's default generator, seed 0"""
import csv, math, pathlib, sys
from collections import Counter, defaultdict
import numpy as np
from cover import factor

HERE = pathlib.Path(__file__).resolve().parent
MARKS = ("minutes", "together")
FIRST, LATE = (lambda t: .6 <= t <= 10), (lambda t: 10 < t <= 20)


def near(text):
    """Rows near by: (seconds, likeness, clearness) each. An empty field is no row near by, not a missing value"""
    return [tuple(map(float, x.split(":"))) for x in text.split(";")] if text else []


def read():
    with open(HERE / "rows.csv", newline="") as f:
        rows = list(csv.DictReader(f))
    with open(HERE / "pairs.csv", newline="") as f:
        pairs = list(csv.DictReader(f))
    for r in rows:
        r["before"], r["after"] = near(r["before"]), near(r["after"])
        if r["table"] == "same":
            r.update({k: float(r[k]) for k in ("start", "end", "clear", "soon", "goes_on", "room_before", "room")})
    for p in pairs:
        p.update({k: float(p[k]) for k in ("alike", "clear_1", "clear_2")})
    return rows, pairs


def alike(pairs, what):
    """Sum of the likeness over the sum of sqrt(c1 c2), and the number of pairs. For minutes and together this is the low mark o"""
    p = [x for x in pairs if x["what"] == what]
    return math.fsum(x["alike"] for x in p) / math.fsum(math.sqrt(x["clear_1"] * x["clear_2"]) for x in p), len(p)


def sure(r):
    """A slow end or an end at full pace, come out as in the table of T-3250, and surely an end"""
    return r["table"] == "same" and r["kind"] in ("slow", "pace") and r["soon"] == 0 and r["goes_on"] < 3


def own(r, side, window, o):
    return math.fsum(l - o * math.sqrt(r["clear"] * c) for t, l, c in r[side] if window(t))


def parts(rows, o, later=False, only_after=False, first=FIRST, late=LATE):
    """{encounter: (n, m, A, B, a, b)} for the encounters with both kinds of end.
    later: A and a are the late rows. only_after: then only A and a are cut down to the rows with 20 s of sound, not B, b, n and m"""
    enc = defaultdict(lambda: {"slow": [], "pace": []})
    for r in rows:
        if sure(r) and (not later or only_after or r["room"] >= 20):
            enc[r["encounter"]][r["kind"]].append(r)
    out = {}
    for e, kinds in enc.items():
        heard = {k: [r for r in v if not later or r["room"] >= 20] for k, v in kinds.items()}
        if all(heard.values()):
            mean = lambda v: math.fsum(v) / len(v)
            A, a = (mean([own(r, "after", late if later else first, o) for r in heard[k]]) for k in ("slow", "pace"))
            B, b = (mean([own(r, "before", first, o) for r in kinds[k]]) for k in ("slow", "pace"))
            out[e] = len(kinds["slow"]), len(kinds["pace"]), A, B, a, b
    return out


def columns(P):
    n, m, *four = np.array(list(P.values()), float).T
    return n * m / (n + m), four


def left(w, four):
    A, B, a, b = (w @ x for x in four)
    return (A / B) / (a / b)


def drawn(w, four, seed=0, draws=10_000):
    """Middle 95% of `left` over draws of whole encounters, and how many draws were left out"""
    i = np.random.default_rng(seed).integers(len(w), size=(draws, len(w)))
    A, B, a, b = ((w * x)[i].sum(1) for x in four)
    good = (B > 0) & (a > 0) & (b > 0)
    return np.percentile((A[good] / B[good]) / (a[good] / b[good]), [2.5, 97.5]), int((~good).sum())


def longer(middle, ends, f):
    return middle - f * (middle - ends[0]), middle + f * (ends[1] - middle)


def factor_of(w):
    return factor(np.sort(w)[::-1] / w.max())


def worth(w):
    return w.sum() ** 2 / (w ** 2).sum()


def words(ten, twenty):
    """The table 'The answer' for one low mark, from the two widened ranges"""
    (lo, hi), reaches = ten, twenty[1] >= 1
    if lo <= .5 <= hi:
        return "Open"
    if lo > .5 and hi >= 1:
        return "No sign of a full stop"
    if reaches:
        return "Fewer rows at first"
    return "A full stop, at least half of the time" if hi < .5 else "Sometimes a full stop"


def look(rows, o, **how):
    P = parts(rows, o, **how)
    w, four = columns(P)
    ends, out = drawn(w, four)
    f = factor_of(w)
    return dict(P=P, w=w, four=four, left=left(w, four), ends=ends, out=out, f=f, range=longer(left(w, four), ends, f))


def both(a):
    return f"{a[0]:.4f} to {a[1]:.4f}"


def show(name, L):
    n, m = (sum(v[k] for v in L["P"].values()) for k in (0, 1))
    A, B, a, b = (L["w"] @ x / L["w"].sum() for x in L["four"])
    print(f"  {name}: LEFT {L['left']:.4f}   95% range {both(L['range'])}   (drawn {both(L['ends'])}, arms x {L['f']:.4f}, draws left out {L['out']})")
    print(f"      slow ends: after A {A:.4f}, before B {B:.4f}, A/B {A / B:.4f}    full pace: after a {a:.4f}, before b {b:.4f}, a/b {a / b:.4f}")
    print(f"      {len(L['P'])} encounters with {n} slow ends and {m} at full pace, worth {worth(L['w']):.2f} equal ones, heaviest {L['w'].max() / L['w'].sum():.1%}")


def main(rows, pairs):
    print(f"Table: {len(rows)} rows. Word of check 1: {dict(Counter(r['table'] for r in rows))}. Kinds: {dict(Counter(r['kind'] or 'none' for r in rows))}")
    s = [r for r in rows if sure(r)]
    print(f"Surely ended: {dict(Counter(r['kind'] for r in s))} in {len({r['encounter'] for r in s})} encounters; "
          f"with 20 s of sound after them {dict(Counter(r['kind'] for r in s if r['room'] >= 20))}")
    halves, k = alike(pairs, "halves")
    marks, answers = {}, {}
    for what in MARKS:
        o, count = marks[what] = alike(pairs, what)
        print(f"\nLow mark \"{what}\": {o:.4f} from {count} pairs")
        ten, twenty = look(rows, o), look(rows, o, later=True)
        show(".6 to 10 s", ten)
        show("10 to 20 s", twenty)
        answers[what] = words(ten["range"], twenty["range"])
        print(f"  answer with this mark: {answers[what]}")
        value = worth(ten["w"])
    why = [f'the range with "{k}" holds .5' for k, v in answers.items() if v == "Open"] + ["the two low marks give two answers"] * (len(set(answers.values())) > 1)
    print("\nANSWER:", "Open (" + ", and ".join(why) + ")" if why else answers["minutes"])
    top = max(o for o, _ in marks.values())
    holds = halves >= .5 and halves - top >= .3 and all(c >= 100 for _, c in marks.values())
    print(f"Check 2: first and last clicks of long rows {halves:.4f} ({k} pairs), {halves - top:.4f} over the higher low mark, fewest pairs {min(c for _, c in marks.values())}: {'holds' if holds else 'FAILS'}")
    print(f"Check 4: the encounters are worth {value:.2f} equal ones: {'holds' if value >= 5 else 'FAILS'}")


def other(rows, pairs):
    plain = {k: np.mean([x["alike"] for x in pairs if x["what"] == k]) for k in ("halves", *MARKS)}
    print("Check 2 with plain means of the likeness:", ", ".join(f"{k} {v:.4f}" for k, v in plain.items()))
    for name, top in (("plain means for all three", max(plain[k] for k in MARKS)), ("plain mean of the halves against the low marks as defined", max(alike(pairs, k)[0] for k in MARKS))):
        over = plain["halves"] - top
        print(f"  {name}: {over:.4f} over the higher mark: {'holds' if plain['halves'] >= .5 and over >= .3 else 'FAILS'}")
    kinds = defaultdict(set)
    for r in rows:
        if r["kind"] in ("slow", "pace"):
            kinds[r["encounter"]].add(r["kind"])
    every = sum(len(k) == 2 for k in kinds.values())
    for what in MARKS:
        o = alike(pairs, what)[0]
        ten, twenty = look(rows, o), look(rows, o, later=True)
        print(f"\nLow mark \"{what}\" {o:.4f}")
        line = lambda name, L: print(f"  {name:78s} left {L['left']:.4f}  range {both(L['range'])}  x{L['f']:.3f}  {len(L['P'])} encounters")
        line("10 s, as in the main count", ten)
        line("10 s, edges open: .6 < t < 10", look(rows, o, first=lambda t: .6 < t < 10))
        line("10 s, .6 <= t < 10", look(rows, o, first=lambda t: .6 <= t < 10))
        none = np.zeros(every - len(ten["w"]))                 # no sure slow end or no sure end at full pace: weight 0, but it can be drawn
        w, four = np.append(ten["w"], none), [np.append(x, none) for x in ten["four"]]
        ends, out = drawn(w, four)
        with np.errstate(divide="ignore"):
            f = factor_of(w)
        print(f"  {f'10 s, lots from all {every} encounters that have both kinds before the rule for sure ends':90s} left {left(w, four):.4f}  range {both(longer(left(w, four), ends, f))}  x{f:.3f}  worth {worth(w):.2f}")
        line("later, as in the main count", twenty)
        line("later, 10 <= t <= 20 (10.00 counts in both looks)", look(rows, o, later=True, late=lambda t: 10 <= t <= 20))
        line("later, 10 <= t < 20, and before .6 <= t < 10", look(rows, o, later=True, first=lambda t: .6 <= t < 10, late=lambda t: 10 <= t < 20))
        line("later, only A and a from rows with 20 s of sound; B, b, n, m, w as at 10 s", look(rows, o, later=True, only_after=True))
        for name, L in (("10 s", ten), ("later", twenty)):
            m = L["left"]
            print(f"  {name}: arms made longer on the scale of the logarithm:",
                  both([math.exp(x) for x in longer(math.log(m), np.log(L["ends"]), L["f"])]) if L["ends"][0] > 0 else "not possible, the lower end is below 0")
            print(f"  {name}: four parts divided by (1 - o), one sure own row = 1: " + ", ".join(f"{k} {L['w'] @ x / L['w'].sum() / (1 - o):.4f}" for k, x in zip("ABab", L["four"])))
            R = np.array([longer(m, drawn(L["w"], L["four"], seed)[0], L["f"]) for seed in range(1, 501)])
            big = longer(m, drawn(L["w"], L["four"], 1, 400_000)[0], L["f"])
            print(f"  {name}: 500 other lots: lower end {R[:, 0].min():.4f} to {R[:, 0].max():.4f}, upper end {R[:, 1].min():.4f} to {R[:, 1].max():.4f}; 400,000 draws: {both(big)}")


def moved(rows, rng):
    """The sure rows, every printed value moved at random within its last digit. Nothing in the tables lies below .6 s, so .60 is not moved below it"""
    shake = lambda x, half: x + rng.uniform(-half, half)
    return [{**r, "clear": max(shake(r["clear"], 5e-5), 0),
             **{side: [(max(shake(t, .005), .6), shake(l, 5e-5), max(shake(c, 5e-5), 0)) for t, l, c in r[side]] for side in ("before", "after")}} for r in rows if sure(r)]


def firm(rows, pairs):
    rng = np.random.default_rng(3)
    tables = [moved(rows, rng) for _ in range(200)]
    for what in MARKS:
        o = alike(pairs, what)[0]
        ten, twenty = look(rows, o), look(rows, o, later=True)
        for name, L, later in (("10 s", ten, False), ("later", twenty, True)):
            v = [left(*columns(parts(t, o, later))) for t in tables]
            print(f"{what}, {name}: left {L['left']:.4f}; rounding of the tables alone: {min(v):.4f} to {max(v):.4f} in 200 tries")
        said = Counter(words(longer(ten["left"], drawn(ten["w"], ten["four"], s)[0], ten["f"]), longer(twenty["left"], drawn(twenty["w"], twenty["four"], s)[0], twenty["f"])) for s in range(1, 501))
        print(f"{what}: words over 500 other lots: {dict(said)}")
    print("\nOther low marks: left, range and draws left out within 10 s, own rows B and b before the row, words")
    for o in (.20, .24, .26, .28, .29, .30, .31, .32, .33, .34, .35, .36):
        ten, twenty = look(rows, o), look(rows, o, later=True)
        B, b = (ten["w"] @ ten["four"][k] / ten["w"].sum() for k in (1, 3))
        print(f"  {o:.2f}  {ten['left']:8.4f}  {both(ten['range']):20s} {ten['out']:5d}  {B:7.4f} {b:7.4f}  {words(ten['range'], twenty['range'])}")


def check(rows, pairs):
    one = np.ones(1)
    print("Example of the plan (30 after and 60 before, against 60 and 60): left =", left(one, [30 * one, 60 * one, 60 * one, 60 * one]))
    by = defaultdict(list)
    for r in rows:
        if r["table"] == "same":
            by[r["deployment"], r["file"]].append(r)
    c = Counter()
    for group in by.values():
        for r in group:
            for j in group:
                if j is r:
                    continue
                for side, t in (("after", j["start"] - r["end"]), ("before", r["start"] - j["end"])):
                    if not .61 <= t <= 29.99:
                        continue
                    hit = [x for x in r[side] if abs(x[0] - t) < .0061 and abs(x[2] - j["clear"]) < 1e-9]
                    c[side, "found" if len(hit) == 1 else "missing" if not hit else "more than one"] += 1
                    if len(hit) == 1:
                        back = [x for x in j["before" if side == "after" else "after"] if abs(x[2] - r["clear"]) < 1e-9 and abs(x[1] - hit[0][1]) < 1e-9]
                        c[side, "same likeness from the other row" if back else "likeness differs from the other row"] += 1
    print("Table rows near other table rows, looked up in the lists before and after:", *sorted(c.items()), sep="\n  ")


if __name__ == "__main__":
    data = read()
    if "--other" in sys.argv:
        other(*data)
    elif "--firm" in sys.argv:
        firm(*data)
    elif "--check" in sys.argv:
        check(*data)
    elif "--encounters" in sys.argv:
        for what in MARKS:
            for later in (False, True):
                print(f"{what}, {'10 to 20 s' if later else '.6 to 10 s'}\nencounter,n,m,w,A,B,a,b")
                P = parts(data[0], alike(data[1], what)[0], later)
                for e in sorted(P, key=int):
                    n, m, *four = P[e]
                    print(e, n, m, f"{n * m / (n + m):.4f}", *(f"{x:.6f}" for x in four), sep=",")
    else:
        main(*data)
