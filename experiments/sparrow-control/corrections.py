"""Made after the review. Four questions the review raised, on the sets of score.py.

  corrections.py BIRDS S19A.csv OUT PART     OUT: the scored lines of score.py. PART: luck, answers, moved, rests or all

luck     T-2381 if 3 instead of 4 of 16 pairs were enough, from the scored lines
answers  which pairs of birds answer within 0.1 to 0.3 s
moved    real pairs with every quick answer taken away: one bird moved by 3 to 10 s. For T-866, which the review left out, and
         for the simple count of T-2381 in own code, with its window at 36 s and at 3 s of a sparrow
rests    whales that never met, now with their long rests: a spell ends at a pause of 600 s instead of 60 s
"""
import collections
import csv
import json
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as s  # noqa: E402

BIRDS, WHALES, OUT, PART = sys.argv[1:5]
data = s.read(BIRDS)


def luck():
    of = lambda k: sum(math.comb(16, i) * .05 ** i * .95 ** (16 - i) for i in range(k, 17))
    print(f"T-2381: chance that 3 or more of 16 fair pairs reach p <= .05: {of(3):.1%}, 4 or more: {of(4):.1%}")
    for name in ("T-2381", "T-2381-whole"):
        by = collections.defaultdict(list)
        for line in open(Path(OUT) / f"{name}.jsonl"):
            r = json.loads(line)
            by[r["kind"]].append(round(16 * r["size"]))
        for kind in ("lonely", "strangers", "real", "real thinned", "shared pauses", "split"):
            v = np.array(by[kind])
            print(f"  {name:13s} {kind:14s} 4 or more {np.mean(v > 3):6.1%}   3 or more {np.mean(v > 2):6.1%}   single pairs {v.mean() / 16:6.1%}")


def answers():
    by, each = collections.defaultdict(lambda: [0, 0, 0]), []
    for a, b, _, u, v in data["real"]:
        hit = sum(any(.1 < y[0] - x[1] <= .3 for y in q) for p, q in ((u, v), (v, u)) for x in p)
        for i, n in enumerate((hit, len(u) + len(v), 1)):
            by["-".join(sorted((a, b)))][i] += n
        each.append(hit / (len(u) + len(v)))
    total = np.sum(list(by.values()), 0)
    print(f"Calls the other bird follows 0.1 to 0.3 s after their end: {total[0]} of {total[1]} = {total[0] / total[1]:.1%}; "
          f"middle session {np.median(each):.1%}; under 3% in {sum(x < .03 for x in each)} of {len(each)} sessions")
    for k, (h, n, m) in sorted(by.items(), key=lambda x: -x[1][0] / x[1][1]):
        print(f"  {k}: {h:3d} of {n:4d} = {h / n:5.1%}   sessions {m}")


def shifted(x, d):
    return sorted(((a + d) % s.LENGTH, (a + d) % s.LENGTH + e - a) for a, e in x)


def pairs_of(i, move):
    rng = random.Random(f"corrections {i}")
    return [(u, shifted(v, rng.uniform(3, 10) * rng.choice((-1, 1)))) if move else (u, v) for u, v in s.make(data, "real", i)]


def turns(x, y, window):
    """Calls in rows of two alternating birds, three or more long, each at most `window` s after the last call."""
    total, row, last = 0, 0, (-math.inf, None)
    for t, w in sorted([(t, 0) for t in x] + [(t, 1) for t in y]):
        if t - last[0] > window:
            total, row = total + row * (row > 2), 1
        elif w != last[1]:
            row += 1
        last = t, w
    return total + row * (row > 2)


def moved():
    print("Real pairs, as they are and with one bird moved by 3 to 10 s")
    f = s.USUAL["T-866"] / s.BIRD
    for move in (False, True):
        s.summary([s.t866([tuple([(a * f, e * f) for a, e in x] for x in p) for p in pairs_of(i, move)], i) for i in range(40)],
                  "T-866, " + ("moved" if move else "as is"))
    for window in (3 * s.BIRD / s.USUAL["T-2381"], 3.):
        for move in (False, True):
            rng, hits = np.random.default_rng(7), []
            for i in range(100):
                n = 0
                for u, v in pairs_of(i, move):
                    x, y = (np.array([c[0] for c in z]) for z in (u, v))
                    real = turns(x, y, window)
                    n += np.mean([turns((x + rng.uniform(0, 900)) % 900, (y + rng.uniform(0, 900)) % 900, window) >= real for _ in range(100)]) <= .05
                hits.append(n)
            v = np.array(hits)
            print(f"  T-2381 simple, own code, window {window:4.1f} s, {'moved' if move else 'as is'}: 4 or more {np.mean(v > 3):6.1%}   "
                  f"3 or more {np.mean(v > 2):6.1%}   single pairs {v.mean() / 16:6.1%}", flush=True)


def codas():
    by = collections.defaultdict(list)
    for r in csv.DictReader(open(WHALES, encoding="utf-8-sig")):
        if float(r["Focal"] or 0) == 1:
            a = float(r["TsTo"])
            by[r["Tag"], r["Date"].replace("מרץ", "03").replace("מאי", "05")].append(
                (a, a + max(.05, sum(float(r[f"ICI{k}"] or 0) for k in range(1, min(40, int(float(r["nClicks"]))))))))
    return {k: s.tidy(v) for k, v in by.items()}


def cut(by, pause):
    out = []
    for (tag, date), v in sorted(by.items()):
        t = np.array([c[0] for c in v])
        for run in np.split(np.arange(len(v)), np.flatnonzero(np.diff(t) > pause) + 1):
            if len(run) >= s.LEAST:
                out.append((tag, "tag", date, [(v[i][0] - t[run[0]], v[i][1] - t[run[0]]) for i in run]))
    return out


def rests():
    by = codas()
    gaps = lambda lists: np.concatenate([np.diff([c[0] for c in v]) for v in lists])
    f = s.USUAL["T-124"] / s.BIRD
    for name, g in (("lonely birds, on the whale clock", gaps([x[3] for x in data["alone"]]) * f), ("tag wearers, all codas", gaps(by.values())),
                    ("spells cut at 60 s (planned)", gaps([x[3] for x in cut(by, 60)])), ("spells cut at 600 s", gaps([x[3] for x in cut(by, 600)]))):
        print(f"  {name:34s} gaps {len(g):5d}   over 30 s {np.mean(g > 30):5.1%}   over 60 s {np.mean(g > 60):5.1%}")
    s.t2381.scaled = False
    for pause in (60, 600):
        long = cut(by, pause)
        print(f"Whales that never met, spells cut at {pause} s: {len(long)} spells, {len({x[0] for x in long})} tags, {len({x[2] for x in long})} dates, "
              f"{sum(len(x[3]) for x in long)} codas, 16 pairs a set")
        for test, n in (("T-124", 200), ("T-178", 200), ("T-1027", 200), ("T-465", 100), ("T-548", 100)):
            rows = []
            for i in range(n):
                rng = random.Random(f"whales {i}")
                rows.append(s.TESTS[test]([(u, [(a + d, e + d) for a, e in v]) for u, v in s.glued(long, rng, 16) for d in [rng.uniform(0, 10)]], i))
            s.summary(rows, test)
            v = [r["size"] for r in rows if r["size"] is not None]
            print(f"  {'':22s} size from {min(v):.2f} to {max(v):.2f}", flush=True)


for part, do in (("luck", luck), ("answers", answers), ("moved", moved), ("rests", rests)):
    if PART in (part, "all"):
        print(f"== {part}", flush=True)
        do()
