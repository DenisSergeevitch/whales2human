"""Does a lapwing's call before she leaves the nest foretell that her mate takes over? See plan.md.

  relief.py counts LAPWING.RData            rows, pairs, coverage. No call is set against an outcome.
  relief.py trial SCENARIO RUNS SEED [X]    the whole rule on made-up pairs
  relief.py score LAPWING.RData [WEATHER]   the planned score
"""
import collections
import hashlib
import json
import math
import os
import sys

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import numpy as np
from scipy.stats import t as student

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rdata

SHA = "b88bc3a8ec2597ea0ba22495b02f0782d6adad7fca87d8346b6aa0951c837994"
JOIN = 60.0          # s: next sitting must begin this soon after the recess ends, else the record is broken
NEAR = 12 * 3600.0   # s: neighbouring departures of one bird count as neighbours only this close
CLOSE = 20 * 60.0    # s: departures this close to each other share almost the same mood
TIMES = 3.0          # her call must match its own departure this many times better than the close ones
SMALL = 0.05         # smallest difference in probability of interest
LATE = 3.0           # min: the later look at an empty nest
LOCAL = 2 * 3600.0   # local summer time minus UTC
RIDGE = 1.0          # on standardised predictors in the forecast for unseen pairs
RIDGE_FE = 0.01      # on pair terms and predictors in the within-pair estimate


def rows_from(path):
    raw = open(path, "rb").read()
    if hashlib.sha256(raw).hexdigest() != SHA:
        sys.exit("this is not the version of data_lapwing.RData named in plan.md")
    f = rdata.frame(rdata.load(path)["dd"])
    nests = collections.defaultdict(list)
    for i in range(len(f["sex"])):
        nests[f["ID_Nest"][i]].append((f["datetime_start_bout"][i], f["datetime_start_recess"][i],
                                       f["length"][i], f["sex"][i] == "F", f["voc"][i] == 1,
                                       f["left_type"][i] == "F", f["type_recess"][i] == "exch"))
    return {k: sorted(v, key=lambda r: r[1]) for k, v in sorted(nests.items())}


def table(nests):
    """One line per departure with what was known when the bird left."""
    out = []
    for g, (name, rows) in enumerate(nests.items()):
        partner_end = {True: None, False: None}     # when the partner of this sex-of-leaver last left the nest
        last = {True: [], False: []}                # earlier departures of the same bird: (time, call, exch, chain)
        start, chain, prev = rows[0][0], 0, None
        for r in rows:
            sit, leave, length, female, call, flew, exch = r
            if prev is not None and abs(sit - (prev[1] + 60 * prev[2])) > JOIN:
                chain += 1
                partner_end = {True: None, False: None}
            broken = prev is None or abs(sit - (prev[1] + 60 * prev[2])) > JOIN
            own = last[female]
            known = [o for o in own if o[3] == chain]
            pe = partner_end[female]
            hour = 2 * math.pi * ((leave + LOCAL) % 86400) / 86400
            out.append(dict(
                nest=g, name=name, t=leave, female=female, call=call, exch=exch, length=length, chain=chain,
                hour=hour, day=(leave - start) / 86400, flew=flew, sat=math.log(max((leave - sit) / 60, .1)),
                broken=broken, relieved=(not broken) and prev[6],
                since=math.log(max((leave - pe) / 60, 1)) if pe is not None else math.log(1440), nopartner=pe is None,
                ex1=known[-1][2] if known else 0, call1=known[-1][1] if known else 0, no1=not known,
                ex2=known[-2][2] if len(known) > 1 else 0, no2=len(known) < 2,
                nown=len(own), sumex=sum(o[2] for o in own), sumcall=sum(o[1] for o in own)))
            own.append((leave, call, exch, chain))
            partner_end[not female] = leave
            prev = r
    return out


def arrays(tab, female=True):
    keep = [r for r in tab if r["female"] == female]
    a = {k: np.array([r[k] for r in keep], float) for k in keep[0] if k != "name"}
    a["nest"] = a["nest"].astype(int)
    return a


def past(a, temp=None):
    """Predictors known before she opens her bill, plus her way of leaving."""
    h = a["hour"]
    cols = [np.sin(h), np.cos(h), np.sin(2 * h), np.cos(2 * h), a["day"], a["flew"], a["sat"], a["sat"] ** 2,
            a["since"], a["since"] ** 2, a["nopartner"], a["relieved"], a["broken"],
            a["ex1"], a["call1"], a["no1"], a["ex2"], a["no2"]]
    if temp is not None:
        cols += [temp, temp ** 2]
    return np.column_stack(cols)


def fit(X, y, pen, steps=30):
    b = np.zeros(X.shape[1])
    for _ in range(steps):
        p = 1 / (1 + np.exp(-np.clip(X @ b, -30, 30)))
        H = (X * (p * (1 - p))[:, None]).T @ X + np.diag(pen)
        d = np.linalg.solve(H, X.T @ (y - p) - pen * b)
        b += d
        if np.abs(d).max() < 1e-7:
            break
    return b, H


def scale(Z, ref=None):
    ref = Z if ref is None else ref
    s = ref.std(0)
    return (Z - ref.mean(0)) / np.where(s > 1e-9, s, 1)


def effect(call, y, Z, nest):
    """Mean difference in probability, call minus no call, within pairs. Returns value and one influence per pair."""
    ids, g = np.unique(nest, return_inverse=True)
    X = np.column_stack([call, np.ones(len(y)), scale(Z), np.eye(len(ids))[g]])
    pen = np.full(X.shape[1], RIDGE_FE)
    pen[0] = pen[1] = 1e-6
    b, H = fit(X, y, pen)
    X1, X0 = X.copy(), X.copy()
    X1[:, 0], X0[:, 0] = 1, 0
    s = lambda e: 1 / (1 + np.exp(-e))
    p1, p0, p = s(X1 @ b), s(X0 @ b), s(X @ b)
    d = p1 - p0
    grad = (X1 * (p1 * (1 - p1))[:, None] - X0 * (p0 * (1 - p0))[:, None]).mean(0)
    each = (d - d.mean()) / len(y) + (X * (y - p)[:, None]) @ np.linalg.solve(H, grad)
    inf = np.zeros(int(nest.max()) + 1)
    np.add.at(inf, nest, each)
    return d.mean(), inf


def band(value, inf):
    inf = inf[inf != 0]
    k = len(inf)
    if k < 3:
        return value, float("nan"), float("nan")
    se = math.sqrt(k / (k - 1) * float(((inf - inf.mean()) ** 2).sum()))
    q = student.ppf(.975, k - 1)
    return value, value - q * se, value + q * se


def gain(a):
    """Forecast for unseen pairs, with and without the call. Bits per departure, nine groups of pairs held out."""
    base = past(a)
    rate, crate = a["exch"].mean(), a["call"].mean()
    hab = np.column_stack([(a["sumex"] + 4 * rate) / (a["nown"] + 4), (a["sumcall"] + 4 * crate) / (a["nown"] + 4)])
    Z, y, nest = np.column_stack([base, hab]), a["exch"], a["nest"]
    diff = np.zeros(len(y))
    for f in range(9):
        te = nest % 9 == f
        tr = ~te
        loss = []
        for extra in (False, True):
            W = np.column_stack([Z, a["call"]]) if extra else Z
            A = np.column_stack([np.ones(tr.sum()), scale(W[tr])])
            B = np.column_stack([np.ones(te.sum()), scale(W[te], W[tr])])
            pen = np.full(A.shape[1], RIDGE)
            pen[0] = 0
            b, _ = fit(A, y[tr], pen)
            p = np.clip(1 / (1 + np.exp(-B @ b)), 1e-6, 1 - 1e-6)
            loss.append(-(y[te] * np.log2(p) + (1 - y[te]) * np.log2(1 - p)))
        diff[te] = loss[0] - loss[1]
    inf = np.zeros(nest.max() + 1)
    np.add.at(inf, nest, (diff - diff.mean()) / len(y))
    return band(diff.mean(), inf)


def shifted(a, k):
    """Her call now against the outcome of her k-th next departure. Same short list of controls for every k."""
    n = len(a["t"])
    i = np.arange(max(0, -k), n - max(0, k))
    j = i + k
    ok = (a["nest"][i] == a["nest"][j]) & (np.abs(a["t"][j] - a["t"][i]) <= NEAR) & (a["chain"][i] == a["chain"][j])
    return i[ok], j[ok]


def mirror(a):
    h = a["hour"]
    Z = np.column_stack([np.sin(h), np.cos(h), np.sin(2 * h), np.cos(2 * h), a["day"], a["flew"]])
    # the same departures for every shift: both neighbours known
    before, after = shifted(a, -1)[0], shifted(a, 1)[0]
    use = np.intersect1d(before, after)
    out = {}
    for k in (-1, 0, 1):
        out[k] = effect(a["call"][use], a["exch"][use + k], Z[use], a["nest"][use])
    return out, len(use)


def jump(a):
    """Her call against her own departure now, and against her departures within 20 min before or after it."""
    h = a["hour"]
    Z = np.column_stack([np.sin(h), np.cos(h), np.sin(2 * h), np.cos(2 * h), a["day"], a["flew"]])
    now = effect(a["call"], a["exch"], Z, a["nest"])
    i, j, way = [], [], []
    for k in (-1, 1):
        p, q = shifted(a, k)
        ok = np.abs(a["t"][q] - a["t"][p]) <= CLOSE
        i.append(p[ok]), j.append(q[ok]), way.append(np.full(ok.sum(), k, float))
    i, j, way = map(np.concatenate, (i, j, way))
    W = np.column_stack([Z[i], way, np.abs(a["t"][j] - a["t"][i])])
    close = effect(a["call"][i], a["exch"][j], W, a["nest"][i])
    n = max(len(now[1]), len(close[1]))
    pad = lambda v: np.concatenate([v, np.zeros(n - len(v))])
    return band(*now), band(*close), band(now[0] - TIMES * close[0], pad(now[1]) - TIMES * pad(close[1])), len(i)


def analyse(a, temp=None):
    r = {}
    Z = past(a, temp)
    r["D"] = band(*effect(a["call"], a["exch"], Z, a["nest"]))
    r["gain"] = gain(a)
    m, r["n_mirror"] = mirror(a)
    r["A"] = {k: band(*m[k]) for k in m}
    r["now"], r["close"], r["jump"], r["n_close"] = jump(a)
    late = a["length"] > LATE
    r["n_late"] = int(late.sum())
    r["late"] = band(*effect(a["call"][late], a["exch"][late], Z[late], a["nest"][late]))
    q1 = "yes" if r["D"][1] > 0 and r["D"][0] >= SMALL and r["gain"][1] > 0 else "no" if r["D"][2] < SMALL else "undecided"
    q2 = "yes" if r["jump"][1] > 0 else "no" if r["jump"][2] < 0 else "undecided"
    q3 = "yes" if r["late"][1] > 0 and r["late"][0] >= SMALL else "no" if r["late"][2] < SMALL else "undecided"
    r["beyond the past"], r["more than a mood"], r["after 3 minutes"] = q1, q2, q3
    r["verdict"] = "held" if q1 == q2 == "yes" else "failed" if q1 == "no" or (q1 == "yes" and q2 == "no") else "undecided"
    return r


# ---------------------------------------------------------------- made-up pairs

# departures (hers, his) of the 63 real pairs, counts only
SIZES = [(10, 13), (12, 34), (17, 7), (19, 23), (20, 14), (22, 26), (22, 38), (23, 15), (27, 15), (30, 50), (31, 22),
         (32, 43), (32, 45), (34, 26), (34, 0), (35, 36), (35, 14), (36, 20), (37, 12), (38, 39), (38, 20), (39, 20),
         (40, 66), (41, 35), (43, 28), (43, 3), (43, 21), (46, 31), (47, 9), (48, 21), (48, 37), (48, 0), (50, 38),
         (51, 15), (52, 45), (52, 38), (52, 1), (53, 29), (53, 58), (56, 39), (58, 20), (61, 4), (63, 44), (65, 3),
         (68, 13), (69, 5), (71, 20), (73, 28), (73, 15), (75, 31), (76, 30), (78, 52), (79, 38), (80, 19), (81, 16),
         (83, 0), (88, 12), (89, 31), (92, 23), (94, 6), (101, 40), (105, 84), (156, 86)]

BASE = dict(link=0.0, pair=0.0, share=0.0, mood=0.0, tau=3.0, near=0.0, late_link=False)
SCENES = {
    "nothing": {},
    "pairs": dict(pair=1.0),                 # pairs that call more also change over more
    "echo": dict(share=1.0),                 # call and changeover both follow hour, last changeover, his last turn
    "mood10": dict(mood=1.5, tau=1 / 6, share=.5, pair=.5),
    "mood20": dict(mood=1.5, tau=1 / 3, share=.5, pair=.5),
    "mood30": dict(mood=1.5, tau=0.5, share=.5, pair=.5),
    "mood1h": dict(mood=1.5, tau=1.0, share=.5, pair=.5),
    "mood3h": dict(mood=1.5, tau=3.0, share=.5, pair=.5),
    "mood10h": dict(mood=1.5, tau=10.0, share=.5, pair=.5),
    "athand": dict(near=0.15, share=.5, pair=.5),   # he stands by, she calls because of it, he sits within 3 min
    "link": dict(share=.5, pair=.5, mood=.7),       # planted link of size X in probability
    "latelink": dict(share=.5, pair=.5, mood=.7, late_link=True),  # planted, and he takes his usual time
}


def invent(rng, link=0.0, pair=0.0, share=0.0, mood=0.0, tau=3.0, near=0.0, late_link=False):
    nests = {}
    logit = lambda p: math.log(p / (1 - p))
    for k, (nf, nm) in enumerate(SIZES):
        shared = rng.normal() * pair
        u_call, u_ex = rng.normal() * .7 + shared, rng.normal() * .5 + shared
        phase = rng.uniform(0, 2 * math.pi)
        his = logit(min(max((nf * .2 + .5) / (nm + 1), .05), .95))       # keeps the ratio of her and his departures
        t = 1.46e9 + rng.uniform(0, 86400)
        female, state, since, last_ex, rows = True, rng.normal(), t - 3600, 0, []
        while len(rows) < nf + nm:
            sit = t
            leave = sit + 60 * float(np.clip(rng.lognormal(math.log(20 if female else 12), 1.1), .2, 600))
            state = state * math.exp(-(leave - (rows[-1][1] if rows else sit)) / 3600 / tau)
            state += rng.normal() * math.sqrt(max(1 - math.exp(-2 * (leave - (rows[-1][1] if rows else sit)) / 3600 / tau), 0))
            h = 2 * math.pi * (leave % 86400) / 86400
            habit = share * (.8 * math.cos(h + phase * .2) + .5 * last_ex + .4 * (math.log(max((leave - since) / 60, 1)) - 4))
            at_hand = female and rng.random() < near
            flew = rng.random() < (.7 if female else .87)
            pc = 1 / (1 + math.exp(-((logit(.41) if female else logit(.12)) + u_call + habit + mood * state + (.8 * flew - .56)
                                     + (2.0 if at_hand else 0))))
            call = rng.random() < pc
            pe = 1 / (1 + math.exp(-((logit(.21) if female else his) + (u_ex if female else 0) + habit + mood * state)))
            if female and call:
                pe = min(pe + link, .98)
            exch = rng.random() < pe
            length = float(np.clip(rng.lognormal(math.log(2.4 if exch else 3.9), 1.0), .1, 300))
            if female and call and exch and link and not late_link:
                length = float(np.clip(rng.lognormal(math.log(1.9), 1.0), .1, 300))
            if at_hand:
                exch, length = True, float(rng.uniform(.1, 2.5))
            rows.append((sit, leave, length, female, call, flew, exch))
            t = leave + 60 * length
            if rng.random() < .032:
                t += 60 * rng.lognormal(math.log(90), 1)                # a hole in the record
            if female:
                last_ex = exch
            else:
                since = leave
            if exch:
                female = not female
        nests[str(k)] = rows
    return nests


def trial(scene, runs, seed, x):
    par = dict(BASE, **SCENES[scene])
    par["link"] = x
    tally, vals = collections.Counter(), collections.defaultdict(list)
    for i in range(runs):
        a = arrays(table(invent(np.random.default_rng([seed, i]), **par)))
        r = analyse(a)
        tally["1 " + r["beyond the past"]] += 1
        tally["2 " + r["more than a mood"]] += 1
        tally["3 " + r["after 3 minutes"]] += 1
        tally["verdict " + r["verdict"]] += 1
        if r["verdict"] == "held":
            tally["held and 3 " + r["after 3 minutes"]] += 1
        for k in ("D", "gain", "now", "close", "jump", "late"):
            vals[k].append(r[k][0])
        for k in r["A"]:
            vals["A%+d" % k].append(r["A"][k][0])
        vals["exch"].append(a["exch"].mean())
        vals["call"].append(a["call"].mean())
    print(scene, "link", x, "runs", runs, "seed", seed, {k: round(100 * v / runs, 1) for k, v in sorted(tally.items())})
    print("   means", {k: round(float(np.mean(v)), 3) for k, v in vals.items()}, flush=True)


def counts(path):
    tab = table(rows_from(path))
    a, m = arrays(tab), arrays(tab, False)
    print("pairs", len(set(r["nest"] for r in tab)), "departures", len(tab), "hers", len(a["t"]), "his", len(m["t"]))
    print("breaks in the record", sum(r["broken"] for r in tab) - len(set(r["nest"] for r in tab)))
    print("hers with a call", int(a["call"].sum()), "flying", int(a["flew"].sum()), "nest still empty after 3 min", int((a["length"] > LATE).sum()))
    use = np.intersect1d(shifted(a, -1)[0], shifted(a, 1)[0])
    print("hers with both neighbours known", len(use), "in pairs", len(set(a["nest"][use])))
    print("her departures within 20 min of another of hers, both ways", jump(a)[3])
    print("no earlier departure of hers in the unbroken record", int(a["no1"].sum()), "his last turn unknown", int(a["nopartner"].sum()))


def show(r):
    pct = lambda v: "%+.1f points (%+.1f to %+.1f)" % tuple(100 * x for x in v)
    print("1. call beyond the past, within pairs:", pct(r["D"]), "| forecast for unseen pairs: %+.4f bits a departure (%+.4f to %+.4f)" % r["gain"], "->", r["beyond the past"])
    print("2. her call against her departures before, now, after (n=%d):" % r["n_mirror"], "; ".join("%+d: %s" % (k, pct(r["A"][k])) for k in (-1, 0, 1)))
    print("   her call and her departures within 20 min of it (n=%d):" % r["n_close"], pct(r["close"]), "| now", pct(r["now"]))
    print("   now minus three times the close ones:", pct(r["jump"]), "->", r["more than a mood"])
    print("3. nest still empty after 3 min (n=%d):" % r["n_late"], pct(r["late"]), "->", r["after 3 minutes"])
    print("VERDICT", r["verdict"])


def simple_z(call, y, nest):
    """Mantel-Haenszel z, strata are pairs."""
    top = var = 0.0
    for g in np.unique(nest):
        k = nest == g
        n, n1, m1 = k.sum(), call[k].sum(), y[k].sum()
        if n > 1:
            top += (call[k] * y[k]).sum() - n1 * m1 / n
            var += n1 * (n - n1) * m1 * (n - m1) / (n * n * (n - 1))
    return top / math.sqrt(var) if var > 0 else 0.0


def needed(a, seed=20261224):
    """How many departures until a plain test sees the link: runs of 25 departures from pairs drawn at random."""
    rng = np.random.default_rng(seed)
    runs = []
    for g in np.unique(a["nest"]):
        i = np.flatnonzero(a["nest"] == g)
        runs += [i[s:s + 25] for s in range(0, len(i) - 24, 25)]
    for k in (1, 2, 4, 8, 16, 32):
        hit = 0
        for _ in range(2000):
            pick = [runs[j] for j in rng.choice(len(runs), k, replace=False)]
            idx = np.concatenate(pick)
            block = np.repeat(np.arange(k), 25)
            hit += abs(simple_z(a["call"][idx], a["exch"][idx], block)) > 1.96
        print("   %4d departures: seen at p<.05 in %.0f%% of draws" % (25 * k, hit / 20))


def score(path, weather=None):
    tab = table(rows_from(path))
    a, m = arrays(tab), arrays(tab, False)
    f = lambda k: 100 * a["exch"][k].mean()
    c, w = a["call"] == 1, a["flew"] == 1
    print("REPLAY of the published raw shares: mate takes over after her")
    for t, k in (("call, flies", c & w), ("silent, flies", ~c & w), ("call, walks", c & ~w), ("silent, walks", ~c & ~w), ("call", c), ("silent", ~c)):
        print("   %-14s %4d of %4d = %.1f%%" % (t, a["exch"][k].sum(), k.sum(), f(k)))
    r = analyse(a)
    show(r)
    sides = collections.Counter()
    for g in np.unique(a["nest"]):
        k = a["nest"] == g
        if c[k].any() and (~c[k]).any():
            d = a["exch"][k & c].mean() - a["exch"][k & ~c].mean()
            sides["up" if d > 0 else "down" if d < 0 else "equal"] += 1
        else:
            sides["cannot be compared"] += 1
    print("pairs in which he comes more often after a call:", dict(sides))
    v, inf = effect(a["call"], a["exch"], past(a), a["nest"])
    one = []
    for g in np.unique(a["nest"]):
        k = a["nest"] != g
        one.append(effect(a["call"][k], a["exch"][k], past(a)[k], a["nest"][k])[0])
    print("1. leaving out one pair at a time: %.1f to %.1f points" % (100 * min(one), 100 * max(one)))
    if weather:
        w = json.load(open(weather))["hourly"]
        t0 = np.datetime64(w["time"][0], "s").astype(int)
        hrs = np.clip(((a["t"] - t0) / 3600).round().astype(int), 0, len(w["time"]) - 1)
        print("1. with air temperature added:", "%+.1f (%+.1f to %+.1f)" % tuple(
            100 * x for x in band(*effect(a["call"], a["exch"], past(a, np.array(w["temperature_2m"])[hrs]), a["nest"]))))
    print("HIS calls, she takes over:", "%+.1f (%+.1f to %+.1f)" % tuple(100 * x for x in band(*effect(m["call"], m["exch"], past(m), m["nest"]))))
    print("HOW MANY DEPARTURES are needed")
    needed(a)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "counts":
        counts(sys.argv[2])
    elif cmd == "trial":
        trial(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5]) if len(sys.argv) > 5 else 0.0)
    elif cmd == "score":
        score(*sys.argv[2:4])
