#!/usr/bin/env python3
"""Who made the call? One hydrophone answers by the sound of the clicks. The direction from the whole line is the judge.

    python3 whose.py practice near.csv far.csv               19 July 2017 only: the scales, the margin and what they give there
    python3 whose.py test near.csv far.csv every-case.csv    the rules of plan.md on every other encounter, and every case as a line

A case: a call, the last call from its own direction (within .3 ms, not more than 120 s ago) and the last call from another one (1 ms or more away, not more than 300 s ago). Whose sound is nearer?
A stay: the last of the two to call was the caller itself. A turn: it was the other one. "The last caller calls again" is right in every stay and in no turn.
"""
import csv, hashlib, pathlib, sys
import numpy as np
from collections import defaultdict

HERE = pathlib.Path(__file__).resolve().parent; sys.path[1:1] = [str(HERE.parent / "who-calls-next"), str(HERE.parent / "deep-callers")]
import direction as d, voice

PRACTICE, SAME, OTHER, OWN_S, OTHER_S, SHIFT = "2017-07-19", .3, 1., 120., 300., 2         # ms, ms, s, s, steps of .02 ms
SCALE, MARGIN = (.28, .08), 1.5                                                            # set on 19 July: spread of the two differences, and the margin from which the voice may overrule the last caller. At 1.5 it gains most over both ends of the line where 15 of 100 calls are turns
AT = np.zeros(128, int); AT[[ord(c) for c in voice.LETTERS]] = np.arange(64)


def sounds(path):
    """{(encounter, start): (row, tone)}"""
    o = {}
    for r in csv.DictReader(open(path)): a = AT[np.frombuffer(r["row"].encode(), "u1")] - 32.; b = AT[np.frombuffer(r["tone"].encode(), "u1")]; t = (b[::2] * 64 + b[1::2] - 2048) * .005; o[r["encounter"], r["start"]] = a, t / np.linalg.norm(t)
    return o


def rows(a, b):
    """Likeness of two rows of pulses, the best of shifts up to .04 ms."""
    best = -1.
    for s in range(-SHIFT, SHIFT + 1): x = a[SHIFT:-SHIFT]; y = b[SHIFT + s:len(b) - SHIFT + s]; best = max(best, x @ y / max(np.sqrt((x @ x) * (y @ y)), 1e-9))
    return best


def calls(late=False, ok=None):
    """The calls of T-1539 that are likely or clear and whose angle can be used, as in known.py. Copies off the sea floor are left out unless late."""
    R, E = d.tables(); likely, clear = d.rules(R); gone = set() if late else d.late(R); by = defaultdict(list)
    for r in R:
        if (ok or (lambda r: likely(r) or clear(r)))(r) and not {"endfire", "turning"} & set(r["flags"].split()) and (r["encounter"], r["start"]) not in gone: by[r["encounter"]].append(r)
    for v in by.values(): v.sort(key=lambda r: float(r["start"]))
    return by, likely, clear


def cases(by, own_s=OWN_S, other_s=OTHER_S, same=SAME, after=False):
    """(encounter, call, own earlier call, other's earlier call, stay?, s since own, s since other)"""
    o = []
    for e, v in by.items():
        a, b, m = (np.array([float(r[k]) for r in v]) for k in ("start", "end", "delay_ms"))
        for x in range(len(v)):
            ago = a - b[x] if after else a[x] - b; k = ago > 0; A = np.flatnonzero(k & (np.abs(m - m[x]) <= same) & (ago <= own_s)); B = np.flatnonzero(k & (np.abs(m - m[x]) >= OTHER) & (ago <= other_s))
            if len(A) and len(B): i, j = (min(q, key=lambda y: ago[y]) for q in (A, B)); o.append((e, v[x], v[i], v[j], ago[i] < ago[j], ago[i], ago[j]))
    return o


def differences(K, V, U=None):
    """How much nearer the call sounds to its own earlier call than to that of the other whale: by the row, by the tone. V: where the call is heard, U: where the earlier ones are."""
    U = U or V; o = np.full((len(K), 2), np.nan); key = lambda r: (r["encounter"], r["start"])
    for n, (e, x, i, j, *_) in enumerate(K):
        if key(x) in V and key(i) in U and key(j) in U: (r, t), (p, s), (q, u) = V[key(x)], U[key(i)], U[key(j)]; o[n] = rows(r, p) - rows(r, q), t @ s - t @ u
    return o


def auc(t, stay):
    """How often a stay speaks more for the last caller than a turn does. 0.5: the sound cannot tell them apart."""
    a, b = t[stay], t[~stay]; return np.mean((a[:, None] > b) + .5 * (a[:, None] == b)) if len(a) and len(b) else np.nan


class Count:
    """The three measures of the plan and their limits: encounters drawn by lot, and stretches of five minutes."""
    def __init__(s, K, D, rng=0):
        ok = np.isfinite(D); s.D = D[ok]; s.K = [k for k, q in zip(K, ok) if q]; s.stay = np.array([k[4] for k in s.K]); s.e = np.array([k[0] for k in s.K]); s.t = np.where(s.stay, s.D, -s.D); s.block = np.array([f"{k[0]} {int(float(k[1]['start']) // 300)}" for k in s.K]); s.rng = np.random.default_rng(rng)

    def measures(s, k):
        D, stay, t, e = s.D[k], s.stay[k], s.t[k], s.e[k]; w, v = [], []
        for x in np.unique(e):
            q = e == x; n, m = stay[q].sum(), (~stay[q]).sum()
            if n and m: w.append(n * m / (n + m)); v.append(auc(t[q], stay[q]))
        right = (D > 0) + .5 * (D == 0); veto = np.where(t < -MARGIN, ~stay, stay); return np.array([np.dot(w, v) / np.sum(w) if w else np.nan, right.mean(), veto.mean() - stay.mean(), right[~stay].mean() if (~stay).any() else np.nan, right[stay].mean() if stay.any() else np.nan, stay.mean()])

    def limits(s, by, n=2000):
        G = [np.flatnonzero(by == g) for g in np.unique(by)]; o = np.array([s.measures(np.concatenate([G[i] for i in s.rng.integers(0, len(G), len(G))])) for _ in range(n)]); return np.nanpercentile(o, [2.5, 97.5], axis=0)

    def say(s, name, full=True, check=False):
        if len(s.D) < 2: print(f"{name}: {len(s.D)} cases"); return
        k = np.arange(len(s.D)); x = s.measures(k); L = [s.limits(s.e), s.limits(s.block)] if full else [s.limits(s.block)]; f = lambda i, u=100, p=0: f"{u * x[i]:.{p}f} (" + "; ".join(f"{u * l[0, i]:.{p}f} to {u * l[1, i]:.{p}f}" for l in L) + ")"
        print(f"{name}: {len(s.D)} cases, {s.stay.sum()} stays and {(~s.stay).sum()} turns, {len(set(s.e))} encounters\n   told apart {f(0, 1, 2)}. Right whale {f(1)} of 100, in turns {f(3)}, in stays {f(4)}" + (f"\n   the last caller again: {100 * x[5]:.0f} of 100. With the voice as a check on it {100 * (x[5] + x[2]):.0f}, more by {f(2, 100, 1)}" if check else "")); return x, L


def score(D): return D[:, 0] / SCALE[0] + D[:, 1] / SCALE[1]


def practice(near, far):
    by, *_ = calls(); K = cases({PRACTICE: by[PRACTICE]}); V, U = sounds(near), sounds(far); D = differences(K, V); ok = np.isfinite(D[:, 0]); s = D[ok].std(0); z = (D / s).sum(1)[ok]; print(f"{PRACTICE}: {len(K)} cases, {ok.sum()} with sound. Spread of the differences: row {s[0]:.3f}, tone {s[1]:.3f}")
    for q in (.5, .6, .7, .75, .8): m = np.quantile(np.abs(z), q); print(f"   margin {m:.2f} ({1 - q:.0%} of the cases lie beyond it): right in {np.mean(z[np.abs(z) >= m] > 0):.0%} of these")
    c = Count(K, score(D)); c.say("Row and tone, scales and margin as set", False, True); print(f"   told apart without encounters: {auc(c.t, c.stay):.3f}"); Count(K, D[:, 0]).say("Row alone", False); Count(K, D[:, 1]).say("Tone alone", False); Count(K, score(differences(K, U, V))).say("The call at the far end, the earlier ones at the near end", False); Count(K, score(differences(K, V, U))).say("The call at the near end, the earlier ones at the far end", False); Count(K, score(differences(K, U))).say("All at the far end", False)


def rivals(K):
    """The same question put to things that need no voice."""
    g = lambda r: np.array([float(x) for x in r["gaps_ms"].split()]); by = lambda f: np.array([abs(f(x) - f(j)) - abs(f(x) - f(i)) for _, x, i, j, *_ in K])
    def beat(a, b): a, b = g(a), g(b); return -9. if len(a) != len(b) else -np.abs(np.log(a / b)).mean()
    return {"loudness": by(lambda r: float(r["level_db"])), "length of the call": by(lambda r: np.log(g(r).sum())), "number of clicks": by(lambda r: float(r["clicks"])), "rhythm": np.array([beat(x, i) - beat(x, j) for _, x, i, j, *_ in K])}


def lot(K, V, n=200):
    """The voices of each encounter dealt out anew among its calls."""
    g = np.random.default_rng(0); by = defaultdict(list); [by[k[0]].append(k) for k in V]; o = []
    for _ in range(n): U = {k: V[q] for v in by.values() for k, q in zip(v, [v[i] for i in g.permutation(len(v))])}; c = Count(K, score(differences(K, U))); o.append(c.measures(np.arange(len(c.D)))[:2])
    return np.array(o)


def test(near, far, out):
    by, likely, clear = calls(); by = {e: v for e, v in by.items() if e != PRACTICE}; V, U = sounds(near), sounds(far); K = cases(by); D = differences(K, V); z = score(D); c = Count(K, z); has = np.isfinite(z)
    print(f"{sum(map(len, by.values()))} calls of {len(by)} encounters, {len(K)} cases, {has.sum()} of them with sound at the near end. Told apart: how often a stay sounds more like one than a turn does, .50 by chance. The first range comes from drawing encounters, the second from drawing stretches of five minutes\n"); x, L = c.say("THE TEST. Near end, own call up to 120 s ago, another whale's up to 300 s ago", check=True); low = lambda i: min(l[0, i] for l in L)
    enough = len(c.D) >= 200 and (~c.stay).sum() >= 30 and len({e for e, t in zip(c.e, c.stay) if not t}) >= 6; word = lambda ok: "held" if ok and enough else "undecided, too few cases" if not enough else "not held"
    print(f"   RULE 1  the sound tells turns from stays, .75 or more and both ranges above .5:            {word(x[0] >= .75 and low(0) > .5)}\n   RULE 2  it names the right whale in 75 of 100 or more, both ranges above 60:              {word(x[1] >= .75 and low(1) > .6)}\n   RULE 3  as a check on the last caller it makes more calls right, both ranges above zero:   {word(low(2) > 0)}\n")
    print("What it is made of"); Count(K, D[:, 0]).say("Row of pulses alone"); Count(K, D[:, 1]).say("Tone alone"); print("\nThe rivals on the same cases"); ok = lambda d: np.where(has, d, np.nan)
    for n, d in rivals(K).items(): Count(K, ok(d)).say(n)
    q = lot(K, V); print(f"voices dealt out by lot, 200 times: told apart {np.nanmean(q[:, 0]):.2f} ({np.nanpercentile(q[:, 0], 2.5):.2f} to {np.nanpercentile(q[:, 0], 97.5):.2f}), right whale {100 * q[:, 1].mean():.0f} of 100 ({100 * np.percentile(q[:, 1], 2.5):.0f} to {100 * np.percentile(q[:, 1], 97.5):.0f})")
    print("\nThe other end of the line, 38 m away"); Count(K, score(differences(K, U, V))).say("The call at the far end, the earlier ones at the near end"); Count(K, score(differences(K, V, U))).say("The call at the near end, the earlier ones at the far end"); Count(K, score(differences(K, U))).say("All at the far end")
    print("\nOther cases"); big = max(set(c.e), key=list(c.e).count); more = lambda name, K: Count(K, score(differences(K, V))).say(name, check=True)
    more(f"Without the biggest encounter, {big}", [k for k in K if k[0] != big]); more("Own call up to 60 s ago, the other's up to 120 s, as in T-2686", cases(by, 60., 120.)); more("Directions within .15 ms are one whale", cases(by, same=.15)); more("Judged by the next calls instead of the last ones", cases(by, after=True))
    for name, rule in (("Only likely calls", likely), ("Only clear calls", clear)): more(name, cases({e: v for e, v in calls(ok=rule)[0].items() if e != PRACTICE}))
    more("With the copies off the sea floor left in", cases({e: v for e, v in calls(late=True)[0].items() if e != PRACTICE}))
    for a, b in ((0, 30), (30, 60), (60, 120)): more(f"Own call {a} to {b} s ago", [k for k in K if a < k[5] <= b])
    print("\nEvery encounter")
    for e in sorted(set(c.e)): k = c.e == e; print(f"   {e}: right whale in {int((c.D[k] > 0).sum())} of {k.sum()}, in turns {int((c.D[k & ~c.stay] > 0).sum())} of {(k & ~c.stay).sum()}")
    with open(out, "w", newline="") as h:
        W = csv.writer(h, lineterminator="\n"); W.writerow("encounter call own_call other_call own_s other_s turn row tone score right".split())
        for (e, x, i, j, stay, a, b), (r, t), s in zip(K, D, z): W.writerow([e, x["start"], i["start"], j["start"], round(a, 2), round(b, 2), int(not stay), *(("", "", "", "") if not np.isfinite(s) else (round(r, 4), round(t, 4), round(s, 3), int(s > 0)))])


if __name__ == "__main__":
    if sys.argv[1:2] == ["practice"]: practice(*sys.argv[2:4])
    elif sys.argv[1:2] == ["test"]: test(*sys.argv[2:5])
    else: sys.exit(__doc__)
