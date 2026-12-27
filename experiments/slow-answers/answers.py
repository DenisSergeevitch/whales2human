"""When two males make slow clicks in one recording, does the second begin soon after the first?

    python3 -I answers.py supply      counts only, and the published rate rebuilt with our own code
    python3 -I answers.py worlds      false yes, false no and power on made-up whales
    python3 -I answers.py score       the rule of plan.md

Reads the tables of T-2038 in ../slow-listeners. Needs numpy."""
import csv
import re
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SEASONS = ("2022", "2023", "2024")
APART, SOON, SEEN = 15, 60, 10                # degrees between two callers; s counted as soon; s of quiet before a beginning we trust
THIRD = 1 / 3                                 # share of second callers that answer if they are "half as often again" as chance
KEEP = 0.75                                   # share of close pairs the detector still lists, the low end of overlap.csv, set before the score
turn = lambda x: (x + 180) % 360 - 180


def when(rec):
    d, h, m = re.search(r"\.(\d{8})T(\d\d)(\d\d)", rec).groups()
    return int((np.datetime64(f"{d[:4]}-{d[4:6]}-{d[6:]}T{h}:{m}") - np.datetime64("2022-01-03T00:00")) / np.timedelta64(1, "m"))


def read(seasons=SEASONS, scatter=1.0, clicks=5, apart=APART):
    """One dictionary a recording: time, length, and one row (begin, end, gap) for every calling direction, in order of beginning"""
    out = []
    for s in seasons:
        rows = defaultdict(list)
        for r in csv.DictReader(open(HERE.parent / f"slow-listeners/{s}-bouts.csv")):
            v = {k: float(x) for k, x in r.items() if k != "recording"}
            if v["scatter"] < scatter and v["clicks"] >= clicks:
                rows[r["recording"]].append(v)
        for r in csv.DictReader(open(HERE.parent / f"slow-listeners/{s}-recordings.csv")):
            d = []
            for v in sorted(rows.get(r["recording"], []), key=lambda v: v["begin"]):
                same = [x for x in d if abs(turn(v["bearing"] - x["bearing"])) <= apart]
                if same:
                    same[0]["last"] = max(same[0]["last"], v["end"])
                else:
                    d.append(dict(v, last=v["end"]))
            out.append(dict(rec=r["recording"], season=s, minute=when(r["recording"]), seconds=int(r["seconds"]), long=int(r["seconds"]) > 400,
                            all=rows.get(r["recording"], []), rows=np.array([(v["begin"], v["end"], v["gap"], v["last"]) for v in d]).reshape(-1, 4)))
    return out


# ------------------------------------------------------------------ the score
def echo(x):
    """x (..., 2 callers, begin end gap): one sound in two directions begins, ends and beats alike"""
    return (abs(x[..., 0, 0] - x[..., 1, 0]) < 8) & (abs(x[..., 0, 1] - x[..., 1, 1]) < 8) & (abs(np.log(x[..., 0, 2] / x[..., 1, 2])) < 0.02)


def soon(x, within=SOON, how="begin"):
    """x (n, k callers, begin end gap last): does one caller begin at most `within` s from another"""
    hit = np.zeros(len(x), bool)
    k = x.shape[1]
    for i in range(k):
        for j in range(k):
            if i == j:
                continue
            if how == "begin":
                y = abs(x[:, i, 0] - x[:, j, 0]) <= within
            elif how == "end":
                y = abs(x[:, i, 1] - x[:, j, 1]) <= within
            else:                                                              # after the other has stopped
                y = (x[:, j, 0] > x[:, i, 1]) & (x[:, j, 0] - x[:, i, 1] <= within)
            hit |= y & ~echo(x[:, [i, j]])
    return hit


def spread(q):
    """Chances of 0, 1, 2 ... hits among recordings with chances q"""
    p = np.ones(1)
    for v in q:
        p = np.convolve(p, [1 - v, v])
    return p


def share(q, f, keep=1.0):
    """Chance of a hit if a share f of the second callers answer, and close pairs are listed `keep` times as often"""
    q = f + (1 - f) * q
    return q * keep / (q * keep + 1 - q)


def decide(hit, q, week, keep=KEEP):
    """Two tests. Each must also stand without the week that helps it most."""
    def p(m):
        c = int(hit[m].sum())
        yes = spread(q[m])[c:].sum()                                           # as many by chance
        no = spread(share(q[m], THIRD, keep))[:c + 1].sum()                    # as few if a third answer
        return yes, no
    every = np.ones(len(hit), bool)
    by = {w: (hit - q)[week == w].sum() for w in np.unique(week)}
    best, worst = max(by, key=by.get), min(by, key=by.get)
    yes, no = p(every)
    yes2, no2 = p(week != best)[0], p(week != worst)[1]
    word = "BEGIN TOGETHER" if max(yes, yes2) <= 0.05 else "NOT ANSWERED" if max(no, no2) <= 0.05 else "undecided"
    if word == "BEGIN TOGETHER" and max(no, no2) <= 0.05:
        word = "BEGIN TOGETHER, less than a third"
    return word, yes, yes2, no, no2


def limit(hit, q, keep=KEEP):
    """Largest share of answers that would still give as few hits in 5% of studies"""
    c, f = int(hit.sum()), np.linspace(0, 1, 201)
    ok = [v for v in f if spread(share(q, v, keep))[:c + 1].sum() > 0.05]
    return max(ok) if ok else 0.0


def cases(R):
    return [r for r in R if len(r["rows"]) >= 2 and r["rows"][:, 0].min() >= SEEN]


def chance(r, pool, day, rng, draws=4000, **how):
    """The same number of callers, each from a recording of that length on another day"""
    k = np.flatnonzero(day != r["minute"] // 1440)
    x = pool[k][rng.integers(0, len(k), (draws, len(r["rows"])))]
    return soon(x, **how).mean()


def test(R, two=False, **how):
    rng, C = np.random.default_rng(0), cases(R)
    P = {}
    for long in (True, False):
        v = [(x, r["minute"] // 1440) for r in (C if two else R) if r["long"] == long and len(r["rows"]) and r["rows"][:, 0].min() >= SEEN for x in r["rows"]]
        P[long] = np.array([a for a, _ in v]).reshape(-1, 4), np.array([b for _, b in v])
    q = np.array([chance(r, *P[r["long"]], rng, **how) for r in C])
    hit = np.array([soon(r["rows"][None], **how)[0] for r in C])
    return C, hit, q, np.array([r["minute"] // 10080 for r in C])


# ------------------------------------------------------------------ the published rate, rebuilt
def rate(R):
    B = [(r, v) for r in R for v in r["all"]]
    other = lambda r, v: any(abs(turn(w["bearing"] - v["bearing"])) > APART for w in r["all"])
    t = np.array([r["minute"] for r in R])
    same = [other(r, v) for r, v in B]
    near = np.array([[sum(other(R[j], v) for j in k), len(k)] for r, v in B for k in [np.flatnonzero((abs(t - r["minute"]) >= 15) & (abs(t - r["minute"]) <= 45))]])
    return np.mean(same), near[:, 0].sum() / near[:, 1].sum(), len(B)


def supply():
    for s in (("2022", "2024"), ("2023",)):
        print("+".join(s), "another slow clicker %.3f, recordings 15 to 45 minutes away %.3f, %d bouts" % rate(sorted(read(s), key=lambda r: r["minute"])))
    R = read()
    C = cases(R)
    f = lambda C: f"{len(C)} recordings with two callers or more, on {len({r['minute'] // 1440 for r in C})} days in {len({r['minute'] // 10080 for r in C})} weeks, {sum(len(r['rows']) > 2 for r in C)} with three"
    print("all:", f([r for r in R if len(r["rows"]) >= 2]))
    print("every beginning at least 10 s into the recording:", f(C))
    print("by season:", {s: sum(r["season"] == s for r in C) for s in SEASONS}, "short recordings:", sum(not r["long"] for r in C))
    print("callers for the comparison:", sum(len(r["rows"]) for r in R if len(r["rows"]) and r["rows"][:, 0].min() >= SEEN))


# ------------------------------------------------------------------ made-up whales
def bouts(rng, n, L, lengths):
    """Rows of slow clicks that begin at any time from two minutes before the recording to its end, cut by its edges"""
    out = np.zeros((0, 4))
    while len(out) < n:
        d = rng.choice(lengths, 4 * n)
        a = rng.uniform(-120, L, 4 * n)
        b, a = np.minimum(a + d, L), np.maximum(a, rng.uniform(0, 6, 4 * n))
        ok = (b - a > 25) & (a >= SEEN)
        out = np.r_[out, np.c_[a, b, rng.uniform(5.2, 7, 4 * n), b][ok]]
    return out[:n]


def study(rng, shape, lengths, answer=0.0, lost=0.0, window=0.0, one=0.0, two=0.0):
    pool = {long: bouts(rng, 500 if long else 170, 533 if long else 292, lengths) for long in (True, False)}
    q = {(long, k): soon(pool[long][rng.integers(0, len(pool[long]), (2000, k))]).mean() for long, k in {(a, b) for a, b, _ in shape}}
    hit, Q, W = [], [], []
    for long, k, w in shape:
        L = 533 if long else 292
        while True:
            x = bouts(rng, k, L, lengths)
            u = rng.random()
            if u < two:                                                        # one whale that has moved: the second row comes after the first
                a = bouts(rng, 1, L, lengths)[0]
                b = a[1] + rng.uniform(20, 120)
                if b > L - 25:
                    continue
                x[:2] = a, (b, min(b + rng.choice(lengths), L), a[2], 0)
            elif u < two + one:                                                # one whale heard from two directions
                x[1] = x[0] + np.r_[rng.uniform(-6, 6, 2), 0.03, 0]
            elif u < two + one + window:                                       # both can be heard in one half of the recording only
                x[:, :2] = np.sort(rng.uniform(0, L / 2, (k, 2)), 1) + rng.uniform(0, L / 2)
                if (x[:, 1] - x[:, 0] < 25).any() or x[:, 0].min() < SEEN:
                    continue
            elif rng.random() < answer:
                x[1, 0] = x[0, 0] + rng.uniform(5, SOON)
                x[1, 1] = x[1, 0] + rng.choice(lengths)
                if x[1, 0] > L - 25:
                    continue
            h = soon(x[None])[0]
            if h and rng.random() < lost:
                continue
            break
        hit.append(h), Q.append(q[long, k]), W.append(w)
    return decide(np.array(hit), np.array(Q), np.array(W))[0]


def worlds(n=1000):
    R = read()
    shape = [(r["long"], len(r["rows"]), r["minute"] // 10080) for r in cases(R)]
    lengths = np.array([v["end"] - v["begin"] for r in R for v in r["all"]])
    print(f"{len(shape)} recordings a study, {n} studies a row")
    print(f"{'':66s} together  not answered  undecided")
    for name, how in (
            ("nobody answers", {}),
            ("nobody answers, 25% of close pairs are not listed", dict(lost=0.25)),
            ("a third of the second callers answer within a minute", dict(answer=THIRD)),
            ("  and 14% of close pairs are not listed, as measured", dict(answer=THIRD, lost=0.14)),
            ("  and 25% of close pairs are not listed", dict(answer=THIRD, lost=0.25)),
            ("a quarter answer", dict(answer=0.25)),
            ("a sixth answers", dict(answer=1 / 6)),
            ("FAULT one whale heard from two directions in a fifth", dict(one=0.2)),
            ("FAULT a fifth is one whale that moved, nobody answers", dict(two=0.2)),
            ("FAULT a fifth is one whale that moved, a third of the rest answer", dict(two=0.2, answer=THIRD)),
            ("FAULT both heard in one half of the recording only, in a fifth", dict(window=0.2)),
            ("FAULT the same, in half of them", dict(window=0.5))):
        rng = np.random.default_rng(11)
        w = [study(rng, shape, lengths, **how) for _ in range(n)]
        print(f"{name:66s} {np.mean([v.startswith('BEGIN') for v in w]):8.3f} {np.mean([v == 'NOT ANSWERED' for v in w]):13.3f} {np.mean([v == 'undecided' for v in w]):10.3f}", flush=True)


# ------------------------------------------------------------------
def line(name, R, two=False, vote=False, **how):
    C, hit, q, week = test(R, two, **how)
    if len(C) < 8:
        print(f"{name:58s} {len(C)} recordings, too few")
        return
    w, yes, yes2, no, no2 = decide(hit, q, week)
    print(f"{name:58s} {hit.sum():3d} of {len(hit)}, {q.sum():5.1f} by chance, p {yes:.3f} ({yes2:.3f} without the week that helps most); "
          f"as few if a third answered: {no:.4f} ({no2:.4f}); at most {limit(hit, q):.0%} answer" + (f"\n   -> {w}" if vote else ""))
    return C, hit, q


def score():
    R = read()
    print("another slow clicker: same recording %.3f, 15 to 45 minutes away %.3f (published 0.132 and 0.143)" % rate(sorted(read(("2022", "2024")), key=lambda r: r["minute"]))[:2])
    C, hit, q = line("begin at most 60 s apart", R, vote=True)
    print("Without a vote")
    line("  every close pair is listed (no loss)", R) if KEEP == 1 else print(f"   if no close pair is lost: at most {limit(hit, q, 1.0):.0%} answer")
    line("begin at most 30 s apart", R, within=30)
    line("begin at most 120 s apart", R, within=120)
    line("begins at most 60 s after the other has stopped", R, how="after")
    line("stop at most 60 s apart (the mirror in time)", R, how="end")
    line("more than 40 degrees apart", read(apart=40))
    line("steadier rows, 6 clicks or more, within 8%", read(scatter=0.08, clicks=6))
    line("the years of the published test, 2022 and 2024 to 2025", read(("2022", "2024")))
    line("2023 to 2024", read(("2023",)))
    line("chance from recordings with two callers only", R, two=True)
    n = sum(echo(r["rows"][None][:, [i, j]])[0] for r in C for i in range(len(r["rows"])) for j in range(i))
    print(f"pairs that look like one sound in two directions: {n}")
    with open(HERE / "cases.csv", "w") as f:
        f.write("recording,callers,begins_s,ends_s,gaps_s,at_most_60_s_apart,chance\n")
        for r, h, c in zip(C, hit, q):
            z = r["rows"]
            f.write(f"{r['rec']},{len(z)},{' '.join(f'{v:.1f}' for v in z[:, 0])},{' '.join(f'{v:.1f}' for v in z[:, 1])},{' '.join(f'{v:.2f}' for v in z[:, 2])},{int(h)},{c:.3f}\n")


if __name__ == "__main__":
    dict(supply=supply, worlds=worlds, score=score)[sys.argv[1]]()
