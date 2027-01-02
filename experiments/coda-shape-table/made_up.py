"""Do the three models give 0 where nothing is there, and what do they leave of a real link? Codas from a random generator, no whale in them. python3 made_up.py > made-up.txt"""
import math, warnings
import numpy as np, engine as E

warnings.simplefilter("ignore"); rng = np.random.default_rng(20261229); DATES, SIZES, LIMIT = 1500, [6, 8, 12, 20, 40], 2.4e-5; col = lambda *x: np.array([x]).T
UN, EV, LO = (np.log(col(*x)) for x in ([.12, .13, .16, .30], [.2] * 4, [.35, .32, .15, .14])); A, B_, C = col(.2, .1, .1, .05), col(.1, .1, .1, .1), col(.05, .1, .1, .2)
one = lambda z: rng.normal(size=(1, z.shape[1]))


def chain(z, r=.7):
    e = z.copy()
    for k in range(1, 4): e[k] = r * e[k - 1] + math.sqrt(1 - r * r) * z[k]
    return e


def mixed(z, kinds, rhythm):
    """Several whales or types on a date, each with its own pace and, if rhythm > 0, its own rhythm"""
    w = rng.integers(0, kinds, z.shape[1]); return UN + (rng.normal(size=kinds) * .25)[w] + (rng.normal(size=(4, kinds)) * rhythm)[:, w] + .1 * one(z) + .08 * z


NOTHING = {
    "gaps know nothing of each other": lambda z, d: UN + z * col(.1, .2, .2, .3),
    "one pace, equal jitter, even rhythm": lambda z, d: EV + .2 * one(z) + z * B_,
    "one pace, equal jitter, uneven rhythm": lambda z, d: UN + .2 * one(z) + z * B_,
    "one pace, first gap jitters most": lambda z, d: UN + .2 * one(z) + z * A,
    "pace strong on some dates, absent on others": lambda z, d: UN + one(z) * (0, .1, .3)[d % 3] + z * col(.2, .1, .1, .1),
    "another rhythm and jitter on every third date": lambda z, d: (UN, EV, LO)[d % 3] + .2 * one(z) + z * (A, B_, C)[d % 3],
    "two whales, own pace, same rhythm": lambda z, d: mixed(z, 2, 0),
    "each gap follows the one before (.7)": lambda z, d: UN + .25 * chain(z),
    "one pace, and each gap follows the one before": lambda z, d: UN + .2 * one(z) + .15 * chain(z),
    "gaps 1 and 2 move together, 3 and 4 move together": lambda z, d: UN + .2 * np.repeat(rng.normal(size=(2, z.shape[1])), 2, 0) + .1 * z,
    "two whales, own pace, own rhythm": lambda z, d: mixed(z, 2, .2),
    "four types, pace of a type by chance": lambda z, d: mixed(z, 4, .3),
}
THERE = {f"the last gap follows the pace {b} times as much": (lambda b: lambda z, d: UN + .25 * one(z) * col(1, 1, 1, b) + .1 * z)(b) for b in (.5, .75, 1.5)} | {
    f"neighbours tied, and the last gap follows the pace {b} times as much": (lambda b: lambda z, d: UN + .2 * one(z) * col(1, 1, 1, b) + .15 * chain(z) * col(1, 1, 1, b))(b) for b in (.5, 1.5)}
NAMES = ["last gap / first gap", "gap 3 / gap 2", "gap 4 / gap 3", "edge gaps / inner gaps", "second half / first half", "share of first gap", "share of last gap", "unevenness", "unevenness of inner gaps", "longest gap / shortest gap"]
dur = E.SIZES["duration"]


def rests(G, Y, names): return [float(E.rho(dur(G), E.measure(k, G)) - E.link(dur(Y), E.measure(k, Y))) for k in names]


def passes(v): t = (abs(v.mean()) - .05) / (v.std(ddof=1) / math.sqrt(len(v))); return t > 3 and E.beyond(v) <= LIMIT


def there(one, two):
    """In how many of 60 draws of 100 dates does the worst measure pass the limit of the table: by one model, by the other, by both with the same sign"""
    n = np.zeros((3, one.shape[1]))
    for _ in range(60):
        q = rng.choice(len(one), 100, False)
        for k in range(one.shape[1]): x, y = (d[q, k][~np.isnan(d[q, k])] for d in (one, two)); a, b = passes(x), passes(y); n[:, k] += [a, b, a and b and x.mean() * y.mean() > 0]
    return (n / 60).max(1)


def show(title, d): m = np.nanmean(d, 0); print(f"  {title:22s}", " ".join(f"{x:+.3f}" for x in m), f"  largest {np.abs(m).max():.3f}", flush=True); return float(np.abs(m).max())


def world(f): return [np.exp(f(rng.normal(size=(4, n)), d)) for d, n in enumerate(rng.choice(SIZES, DATES))]


if __name__ == "__main__":
    print("Columns:", "; ".join(NAMES), f"\nMean over {DATES} dates with {SIZES} codas of 5 clicks. Standard error about .01. 'Called there': in how many of 60 draws of 100 dates the measure that does so most often passes p <= {LIMIT} beyond .05\n"); worst, both = {}, {}
    for part, W in (("1. SHAPE HAS NO RULE THAT TIES IT TO THE PACE. Duration against shape", NOTHING), ("\n2. A REAL LINK. What do the models leave of it?", THERE)):
        print(part)
        for w, f in W.items():
            X = world(f); fit = E.fit_ties(X, rng); more = E.fit_pace_and_ties([x for x in X]); print(w + ". Ties by distance", np.round(fit["P"], 2), "in the second model", np.round(fit["made"], 2)); show("as it is", np.array([[E.rho(dur(x), E.measure(k, x)) for k in NAMES] for x in X]))
            got = {}
            for title, make in (("minus independent gaps", lambda x: E.deal(x, 40, rng, False)), ("minus a common pace", lambda x: E.deal(x, 40, rng)), ("minus distance only", lambda x: E.tied(x, 40, rng, fit)), ("minus pace and ties", lambda x: E.pace_and_ties(x, 40, rng, more))): got[title] = np.array([rests(x, make(x), NAMES) for x in X]); worst[w, title] = show(title, got[title])
            n = there(got["minus a common pace"], got["minus pace and ties"]); k = there(got["minus distance only"], got["minus distance only"]); both[w] = n; print(f"  called there: first model (a common pace) up to {n[0]:.0%}, second (distance only) up to {k[0]:.0%}, third (pace and ties) up to {n[1]:.0%}, first and third up to {n[2]:.0%}", flush=True)
    first = list(NOTHING)[:7]; print("\nLargest error over the first seven worlds, one pace or none:", {t: round(max(worst[w, t] for w in first), 3) for t in ("minus independent gaps", "minus a common pace", "minus distance only", "minus pace and ties")}); print("Called there by the first and third, worst of the twelve worlds without a rule:", f"{max(both[w][2] for w in NOTHING):.0%}"); print("Largest error over all twelve:", {t: round(max(worst[w, t] for w in NOTHING), 3) for t in ("minus a common pace", "minus distance only", "minus pace and ties")})

    print("\n3. A SINGLE GAP WITH DURATION, independent gaps (gap 1 to 4)")
    for w in list(NOTHING)[:2]: X = world(NOTHING[w]); g = [f"gap {k}" for k in range(1, 5)]; print(w); show("as it is", np.array([[E.rho(dur(x), E.measure(k, x)) for k in g] for x in X])); show("minus independent gaps", np.array([rests(x, E.deal(x, 40, rng, False), g) for x in X]))

    print("\n4. CLICKS WITH ANYTHING. Codas of 4 to 8 clicks, even rhythm, jitter 15%, pace has nothing to do with clicks: share of last gap, unevenness, longest / shortest, mean gap, duration")
    k = ["share of last gap", "unevenness", "longest gap / shortest gap", "mean gap", "duration"]; R, D = [], []
    for n in rng.choice(SIZES, 500):
        L = [math.log(.2) + .2 * rng.normal() + .15 * rng.normal(size=m) for m in rng.integers(3, 8, n)]; c = np.array([len(x) for x in L]); s = lambda q: [E.rho(c, np.array([E.measure(j, np.exp(x)[:, None])[0] for x in q])) for j in k]
        R.append(s(L)); D.append(np.nan_to_num([s(q) for q in E.deal_clicks(L, 15, rng)]).mean(0))
    show("as it is", np.array(R)); show("minus the deal", np.array(R) - np.array(D))

    print("\n5. TYPES CUT OUT OF ONE CLOUD. One pace, equal jitter, nothing there. A coda gets its type from the nearest of 4 centres in the gaps themselves. Inside a type"); S = []
    for _ in range(400):
        x = np.exp(UN + .25 * rng.normal(size=(1, 60)) + .15 * rng.normal(size=(4, 60))); cen = x[:, rng.choice(60, 4, False)]
        for _ in range(10): q = ((x[:, :, None] - cen[:, None]) ** 2).sum(0).argmin(1); cen = np.stack([x[:, q == j].mean(1) if (q == j).any() else cen[:, j] for j in range(4)], 1)
        S.append([x[:, q == j] for j in range(4) if (q == j).sum() >= 6])
    fit = E.fit_ties([g for q in S for g in q], rng); more = E.fit_pace_and_ties([g for q in S for g in q]); over = lambda f: np.array([np.nanmean([f(g) for g in q], 0) for q in S])
    show("as it is", over(lambda g: [E.rho(dur(g), E.measure(k, g)) for k in NAMES])); show("minus a common pace", over(lambda g: rests(g, E.deal(g, 40, rng), NAMES))); show("minus distance only", over(lambda g: rests(g, E.tied(g, 40, rng, fit), NAMES))); show("minus pace and ties", over(lambda g: rests(g, E.pace_and_ties(g, 40, rng, more), NAMES)))
