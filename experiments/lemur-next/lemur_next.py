"""When one animal leaves, who goes next? Rules: plan.md in this folder. Needs numpy.

  python3 -I lemur_next.py TABLES --counts               structure only, no order of any named animal
  python3 -I lemur_next.py TABLES --simulate [ROUNDS]    made-up orders on the real departures
  python3 -I lemur_next.py --whales PHOTOS.xlsx          the two published whale numbers with their ranges
  python3 -I lemur_next.py TABLES --score                the frozen test
TABLES is the folder "analyses" of the published supplement.
"""
import collections
import csv
import hashlib
import importlib.util
import math
import os
import random
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SHA = {"numbprec.txt": "1ca91a894fad8657a10203defe2b3bebf384f7343868d9697bf5caa2c495bed0",
       "dsi_A.txt": "8e98dba323c5b35ffa1f0a9ce85be8e4cb1e8339954a32ba016c6e57c18d53e2",
       "dsi_B.txt": "04773ba604c2b6f73016ab699f81d51285744d8dda305d5c277ac52a7fef2163",
       "dsi_F.txt": "776cb681d20ec6e34bf28cb888e0df37f43e0847e72f3c05f1f26c160f929a75",
       "dsi_J.txt": "76acfb2a3173dabc59ab5eff3ac1a3b7d4bbb7e760a4e33d9bee4fa594d5713a"}
CLASS = {"A": dict(cor="f", goz="m", hy="s", le="s", pi="f", pl="f", tr="m", vi="m"),
         "B": dict(al="f", bo="f", gor="m", ko="m", ri="s", bb="s"),
         "F": dict(lu="f", mg="f", my="m", ro="m", hi="s", **{"in": "s"}),
         "J": dict(ba="m", br="s", ca="f", col="f", ge="f", ir="m", ma="f", pa="m", qa="s", om="s", sy="s")}
BLOCK, GUARD = 5, 2                       # departures in a block; neighbours of a block kept out of training
SD_OWN, SD_SLOPE, SD_PAIR = 1.5, 1.0, 0.5   # ridge, as standard deviations of the log odds
WHALE_SPREAD = 1.1, 0.32                  # strength of T-2531's order (61.7%, 55.7 to 67.7) on its own made-up scale, and its error
BAND = 0.513, 0.805                        # shares that females of that strength print here in 95% of made-up tables
SEED = 20261225


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


LEAD = module("dive_lead", HERE.parent / "dive-lead" / "dive_lead.py")      # T-2531, unchanged


# ---- the table ----------------------------------------------------------------------------------------------------

def read(folder, name):
    data = (Path(folder) / name).read_bytes()
    assert hashlib.sha256(data).hexdigest() == SHA[name], name + " differs from the plan"
    lines = [x.replace('"', "").split("\t") for x in data.decode("latin1").splitlines()]
    return lines[0], [x for x in lines[1:] if any(x)]


def load(folder):
    """Rules 1 to 3. A departure: group, number, block, rows [(who, place, seconds, distance to the first)], place = animals gone before."""
    head, lines = read(folder, "numbprec.txt")
    raw = collections.defaultdict(list)
    for x in lines:
        r = dict(zip(head, x[len(x) - len(head):]))
        raw[r["group"], int(r["eventID"])].append(r)
    out, why = [], collections.Counter()
    for (g, e), rows in sorted(raw.items()):
        assert all(r["ID"] in CLASS[g] for r in rows) and sum(r["role"] == "ini" for r in rows) == 1
        if any(r["numbprec"] in ("NA", "") for r in rows):
            why["left out: one animal without a place in the order"] += 1
            continue
        num = lambda v: None if v in ("NA", "") else float(v)
        seq = [(r["ID"], int(r["numbprec"]), 0.0 if r["role"] == "ini" else num(r["lat_ini_f"]), num(r["dist_ini"])) for r in rows]
        seq.sort(key=lambda r: (r[1], -1 if r[2] is None else r[2]))
        keep, seen = [], set()
        for r in seq:
            if r[0] in seen:                # came back and left again: the departure ends here for us
                why["cut where an animal left a second time"] += 1
                break
            seen.add(r[0])
            keep.append(r)
        out.append(dict(g=g, e=e, rows=keep, cut=len(keep) < len(seq)))
    for g in CLASS:
        ev = [d for d in out if d["g"] == g]
        n = max(1, len(ev) // BLOCK + (len(ev) % BLOCK >= 3))
        for i, d in enumerate(ev):
            d["i"], d["block"] = i, g + str(min(i // BLOCK, n - 1))
    return out, why


def friends(folder):
    out = {}
    for g in CLASS:
        head, lines = read(folder, "dsi_%s.txt" % g)
        names = ["col" if (g, x) == ("J", "cor") else x for x in head if x]
        assert sorted(names) == sorted(CLASS[g])
        m = {(a, b): float(v.replace(",", ".")) for a, x in zip(names, lines) for b, v in zip(names, x[len(x) - len(head):]) if v not in ("", "NA")}
        out[g] = np.array([[0.0 if a == b else m.get((a, b), m.get((b, a), 0.0)) for b in CLASS[g]] for a in CLASS[g]])
    return out


# ---- part 1: the two published rules --------------------------------------------------------------------------------

def joint(deps, low, high, who):
    """T-2531's joint dives: two animals of one departure, low to high seconds apart; the block takes the place of the day."""
    out = []
    for d in deps:
        v = {(d["g"] + "." + w): t for w, _, t, _ in d["rows"] if t is not None and who(d["g"], w)}
        place = {(d["g"] + "." + w): p for w, p, _, _ in d["rows"]}
        for a in sorted(v):
            for b in sorted(v):
                if a < b and low <= abs(v[b] - v[a]) <= high and place[a] != place[b]:
                    out.append(dict(a=a, b=b, day=d["block"], cluster=d["e"], gap=abs(v[b] - v[a]), sign=1 if v[b] > v[a] else -1))
    return out


female = lambda g, w: CLASS[g][w] == "f"
adult = lambda g, w: CLASS[g][w] != "s"
anyone = lambda g, w: True


def pair_votes(js):
    """T-2023's rule: the animal of the pair that went first more often on all other days goes first. Ties count half."""
    by = collections.defaultdict(lambda: collections.defaultdict(list))
    for j in js:
        by[j["a"], j["b"]][j["day"]].append(j["sign"])
    out = []
    for v in by.values():
        if len(v) > 1:
            total = sum(map(sum, v.values()))
            for d, s in v.items():
                rest = total - sum(s)
                out += [(d, 0.5 if rest == 0 else float((rest > 0) == (x > 0))) for x in s]
    return out


def against_whales(share):
    """Made-up lemurs as strong as the whales print a share inside BAND in 95% of tables."""
    return "STRONGER" if share > BAND[1] else "WEAKER" if share < BAND[0] else "NOT TOLD APART"


# ---- part 2: who goes next ------------------------------------------------------------------------------------------

def steps(deps, g):
    """Every moment at which one animal has just left, one animal goes next, and at least two are still there."""
    names = list(CLASS[g])
    out = []
    for d in deps:
        if d["g"] != g:
            continue
        rows = d["rows"]
        for k in range(1, len(rows)):
            place = rows[k][1]
            gone = [r[0] for r in rows if r[1] < place]
            top = max(r[1] for r in rows if r[1] < place)
            last = [r[0] for r in rows if r[1] == top]
            tie = sum(r[1] == place for r in rows) > 1
            left = len(names) - len(gone)
            sec = None if rows[k][2] is None or rows[k - 1][2] is None else rows[k][2] - rows[k - 1][2]
            out.append(dict(d=d, k=k, last=names.index(last[0]), next=names.index(rows[k][0]), gone=[names.index(x) for x in gone],
                            ok=len(last) == 1 and not tie and left > 1, why="two left at once" if len(last) > 1 or tie else "one left to go" if left < 2 else "",
                            before=names.index(gone[-2]) if len(gone) > 1 else -1, sec=sec))
    return out


class Group:
    """Frozen structure of one group: which steps exist, in which departure and block. Orders can be dealt anew."""

    def __init__(self, deps, g):
        self.g, self.names, self.G = g, list(CLASS[g]), len(CLASS[g])
        self.st = [s for s in steps(deps, g)]
        self.deps = [d for d in deps if d["g"] == g]
        self.use = [s for s in self.st if s["ok"]]
        self.i = np.array([s["d"]["i"] for s in self.use])
        self.block = np.array([s["d"]["block"] for s in self.use])
        self.blocks = sorted(set(self.block), key=lambda b: int(b[1:]))
        self.train = []
        for b in self.blocks:
            own = self.i[self.block == b]
            self.train.append((self.i < own.min() - GUARD) | (self.i > own.max() + GUARD))
        self.train = np.array(self.train, float)                      # folds x steps
        self.fold = np.array([self.blocks.index(b) for b in self.block])
        self.where = {d["e"]: [n for n, s in enumerate(self.use) if s["d"] is d] for d in self.deps}

    def arrays(self, orders=None):
        """mask, last, next, x of the scored steps. orders: {departure: list of animals in the order they left}."""
        n = len(self.use)
        mask, last, nxt, x, before = np.ones((n, self.G), bool), np.zeros(n, int), np.zeros(n, int), np.zeros(n), np.full(n, -1)
        for m, s in enumerate(self.use):
            o = [self.names.index(r[0]) for r in s["d"]["rows"]] if orders is None else orders[s["d"]["e"]]
            k = s["k"]
            mask[m, o[:k]] = False
            last[m], nxt[m] = o[k - 1], o[k]
            before[m] = o[k - 2] if k > 1 else -1
            x[m] = (k - 1) / (self.G - 2) - 0.5
        return mask, last, nxt, x, before


def fit(G, mask, last, nxt, x, train, pair, iters=250):
    """Ridge softmax over the animals still there, many copies and folds at once. Accelerated steps with a fixed bound
    on the curvature. mask C x N x G, last/nxt/x C x N, train F x N. Returns the chances C x N x G for every fold's own steps later."""
    C, N, _ = mask.shape
    z = np.concatenate([np.ones((C, N, 1)), x[..., None]] + ([np.eye(G)[last]] if pair else []), axis=2)   # C N q
    lam = np.array([1 / SD_OWN ** 2, 1 / SD_SLOPE ** 2] + ([1 / SD_PAIR ** 2] * G if pair else []))
    B = 0.5 * np.einsum("cnq,fn,cnp->cfqp", z, train, z) + np.diag(lam)
    Bi = np.linalg.inv(B)
    y = np.eye(G)[nxt]
    W = np.zeros((C, len(train), G, z.shape[2]))
    V, t = W.copy(), 1.0
    off = np.where(mask, 0.0, -np.inf)[:, None]
    for _ in range(iters):
        p = chances(np.einsum("cfgq,cnq->cfng", V, z, optimize=True) + off)
        grad = np.einsum("cfng,cnq->cfgq", (p - y[:, None]) * train[None, :, :, None], z, optimize=True) + V * lam
        new = V - np.einsum("cfgq,cfqp->cfgp", grad, Bi, optimize=True)
        t2 = (1 + math.sqrt(1 + 4 * t * t)) / 2
        V = new + (t - 1) / t2 * (new - W)
        move = np.abs(new - W).max()
        W, t = new, t2
        if move < 1e-5:
            break
    return W, z, off


def chances(e):
    e = e - e.max(-1, keepdims=True)
    p = np.exp(e)
    return p / p.sum(-1, keepdims=True)


def errors(grp, arr):
    """Squared error of every step, summed over the animals still there: own forecast and told forecast. arr: copies stacked."""
    mask, last, nxt, x, _ = arr
    out, prob = [], []
    y = np.eye(grp.G)[nxt]
    for pair in (False, True):
        W, z, off = fit(grp.G, mask, last, nxt, x, grp.train, pair)
        p = chances(np.einsum("cngq,cnq->cng", W[:, grp.fold], z, optimize=True) + off[:, 0])
        out.append(((p - y) ** 2).sum(-1))
        prob.append(p)
    return out[0], out[1], prob


def gain(own, told, block):
    """Part of the squared error taken off, with its 95% range, blocks as units."""
    names = sorted(set(block))
    ix = np.array([names.index(b) for b in block])
    O = np.bincount(ix, own, len(names)); T = np.bincount(ix, told, len(names))
    est = 1 - T.sum() / O.sum()
    r = (O - T) - est * O
    k = len(names)
    eff = O.sum() ** 2 / (O ** 2).sum()
    half = LEAD.student(max(2.0, eff - 1)) * math.sqrt((r ** 2).sum() * k / (k - 1)) / O.sum() if k > 2 else float("nan")
    return est, est - half, est + half


def stack(lst):
    return [np.stack(v) for v in zip(*lst)]


def deal(grp, rng, score):
    """New orders on the frozen departures: same first animal, same number of leavers. score(d, gone, last) gives the log odds of all animals."""
    out = {}
    for d in grp.deps:
        o = [grp.names.index(d["rows"][0][0])]
        ask = score(d)
        for _ in range(len(d["rows"]) - 1):
            e = ask(o) + rng.gumbel(size=grp.G)
            e[o] = -np.inf
            o.append(int(e.argmax()))
        out[d["e"]] = o
    return out


def own_model(grp, arr):
    """The own forecast fitted on all steps, as a dealer of orders without any link."""
    a = [v[None] for v in arr]
    W, _, _ = fit(grp.G, a[0], a[1], a[2], a[3], np.ones((1, len(grp.use))), False)
    W = W[0, 0]
    return lambda d: (lambda o: W[:, 0] + W[:, 1] * ((len(o) - 1) / (grp.G - 2) - 0.5))


def null_gains(groups, arrs, rng, draws, batch=25):
    """Gains of made-up departures dealt by the own forecast."""
    O, T = np.zeros(draws), np.zeros(draws)
    for grp, arr in zip(groups, arrs):
        ask = own_model(grp, arr)
        for s in range(0, draws, batch):
            n = min(batch, draws - s)
            a = stack([grp.arrays(deal(grp, rng, ask)) for _ in range(n)])
            own, told, _ = errors(grp, a)
            O[s:s + n] += own.sum(1); T[s:s + n] += told.sum(1)
    return 1 - T / O


def verdict(est, low, high, p):
    if p <= 0.025 and low > 0:
        return "HELPS" if est >= 0.05 else "HELPS, BUT LITTLE"
    return "TOO SMALL TO MATTER" if high < 0.05 else "UNDECIDED"


# ---- a second way to fit, for the planned rows: any features, Newton steps ---------------------------------------------

def newton(X, mask, y, w, lam, iters=12):
    """X N x G x P, ridge lam (P). Returns the weights."""
    b = np.zeros(X.shape[2])
    off = np.where(mask, 0.0, -np.inf)
    for _ in range(iters):
        p = chances(X @ b + off)
        r = (p - np.eye(X.shape[1])[y]) * w[:, None]
        g = np.einsum("ng,ngp->p", r, X) + lam * b
        m = np.einsum("ng,ngp->np", p, X)
        H = np.einsum("ngp,ng,ngq->pq", X, p * w[:, None], X, optimize=True) - np.einsum("np,n,nq->pq", m, w, m, optimize=True) + np.diag(lam)
        s = np.linalg.solve(H, g)
        b -= s
        if np.abs(s).max() < 1e-7:
            break
    return b


KINDS = ("pair", "either way", "friend", "class", "pair+friend", "before last")


def features(grp, arr, kind, dsi, after=None):
    """Columns beside the own forecast. Each: (name, N x G array, ridge sd)."""
    mask, last, nxt, x, before = arr
    N, G = mask.shape
    who = {"before last": before}.get(kind, last) if after is None else after
    cols, sds = [], []
    for i in range(G):
        u = np.zeros((N, G)); u[:, i] = 1
        cols += [u, u * x[:, None]]; sds += [SD_OWN, SD_SLOPE]
    if kind in ("pair", "pair+friend", "before last", "either way"):
        for a in range(G):
            for b in range(G):
                if a < b or (a > b and kind != "either way"):
                    u = np.zeros((N, G)); u[who == a, b] = 1
                    if kind == "either way":
                        u[who == b, a] = 1
                    cols.append(u); sds.append(SD_PAIR)
    if kind in ("friend", "pair+friend"):
        cols.append(np.where((who >= 0)[:, None], np.sqrt(dsi[grp.g])[who], 0)); sds.append(1.0)
    if kind == "class":
        c = np.array([CLASS[grp.g][n] for n in grp.names])
        for a in "fms":
            for b in "fms":
                cols.append(((c[who] == a) & (who >= 0))[:, None] * (c == b)[None, :] * 1.0); sds.append(SD_PAIR)
    return np.stack(cols, 2), np.array(sds) ** -2.0


def row_errors(grp, arr, kind, dsi, use=None, after=None, mask=None):
    """Own and told squared error of the steps in use (others neither train nor score), held-out blocks."""
    m = arr[0] if mask is None else mask
    use = np.ones(len(m), bool) if use is None else use
    y = arr[2]
    X, lam = features(grp, arr, kind, dsi, after)
    P0 = 2 * grp.G
    own, told = np.zeros(len(m)), np.zeros(len(m))
    off = np.where(m, 0.0, -np.inf)
    for f in range(len(grp.blocks)):
        t = use & (grp.fold == f)
        if not t.any():
            continue
        w = grp.train[f] * use
        for P, out in ((P0, own), (X.shape[2], told)):
            b = newton(X[:, :, :P], m, y, w, lam[:P])
            p = chances(X[t][:, :, :P] @ b + off[t])
            out[t] = ((p - np.eye(grp.G)[y[t]]) ** 2).sum(1)
    return own[use], told[use], grp.block[use]


# ---- counts ---------------------------------------------------------------------------------------------------------

def counts(deps, why):
    print("departures kept", len(deps), dict(collections.Counter(d["g"] for d in deps)), "|", dict(why))
    print("blocks of neighbouring departures:", {g: len({d["block"] for d in deps if d["g"] == g}) for g in CLASS})
    for name, who in (("two adult females (as the whales)", female), ("all adults", adult), ("everybody", anyone)):
        for low in (1, 3):
            js = joint(deps, low, 300, who)
            print("  joint departures %d to 300 s, %-34s %5d in %3d departures, %3d pairs, %2d animals" % (
                low, name, len(js), len({j["cluster"] for j in js}), len({(j["a"], j["b"]) for j in js}), len({x for j in js for x in (j["a"], j["b"])})))
    total = collections.Counter()
    for g in CLASS:
        st = steps(deps, g)
        ok = [s for s in st if s["ok"]]
        c = collections.Counter("scored" if s["ok"] else s["why"] for s in st)
        total.update(c)
        print("  group", g, "of", len(CLASS[g]), "animals:", dict(c), "| still there at a scored step, mean %.1f" % (
            sum(len(CLASS[g]) - len(s["gone"]) for s in ok) / len(ok)))
    print("  all steps:", dict(total))
    full = clean(deps)
    print("departures with the distance of every follower to the first animal:", len(full), dict(collections.Counter(d["g"] for d in full)),
          "| two or more distance classes among them:", sum(len({r[3] for r in d["rows"][1:]}) > 1 for d in full))
    first = [d["rows"][1] for d in deps]
    rest = [r for d in deps for r in d["rows"][2:]]
    print("distance to the first animal noted: for the first follower %d of %d, for later ones %d of %d" % (
        sum(r[3] is not None for r in first), len(first), sum(r[3] is not None for r in rest), len(rest)))


def clean(deps):
    return [d for d in deps if len(d["rows"]) > 2 and not d["cut"] and d["rows"][1][1] != d["rows"][2][1] and all(r[3] is not None for r in d["rows"][1:])]


# ---- made-up worlds --------------------------------------------------------------------------------------------------

def world(grp, rng, dsi, eager=1.0, slope=0.0, mood=0.0, drift=0.0, pair=0.0, both=0.0, friend=0.0, shared=0.0, near=0.0, cling=0.7):
    """Log odds of leaving next. eager: spread of lasting eagerness; slope: it changes with the place in the row; mood: new each
    departure; drift: a mood that lasts over neighbouring departures; pair: the last leaver draws some animals more than others;
    both: the same, alike in both directions; friend: it draws its friends; TRAPS without any reaction to the last leaver:
    shared: friends share a mood each departure; near: who sits near whom is dealt anew, friends nearer (cling), the nearest to the last goes."""
    G = grp.G
    a, b = rng.normal(0, eager, G), rng.normal(0, slope, G)
    c = rng.normal(0, pair, (G, G))
    s = np.triu(rng.normal(0, both, (G, G)), 1)
    c = c + s + s.T + friend * np.sqrt(dsi[grp.g])
    k = np.sqrt(dsi[grp.g])
    v, q = np.linalg.eigh(k / max(k.sum(1).max(), 1e-9) + np.eye(G))
    root = q * np.sqrt(np.maximum(v, 0))
    ar = [rng.normal(0, 1, G)]

    def score(d):
        ar[0] = 0.8 * ar[0] + 0.6 * rng.normal(0, 1, G)
        m = rng.normal(0, mood, G) + drift * ar[0] + shared * (root @ rng.normal(0, 1, G))
        # places: friends sit nearer (0 = side by side); one new layout each departure
        far = np.abs(np.triu(rng.normal(0, 1, (G, G)), 1)); far = (far + far.T) * np.exp(-cling * k)
        return lambda o: a + b * ((len(o) - 1) / (G - 2) - 0.5) + m + c[o[-1]] - near * far[o[-1]]
    return score


WORLDS = [("no link: lasting eagerness, spread 0.5", dict(eager=0.5)),
          ("no link: lasting eagerness, spread 1", dict()),
          ("no link: eagerness, spread 2", dict(eager=2.0)),
          ("no link: eagerness that changes down the row", dict(slope=1.5)),
          ("no link: a new mood each departure", dict(mood=1.0)),
          ("no link: a mood over neighbouring departures", dict(drift=1.0)),
          ("LINK: last leaver draws some more, spread 0.5", dict(pair=0.5)),
          ("LINK: last leaver draws some more, spread 1", dict(pair=1.0)),
          ("LINK: the same both ways round, spread 1", dict(both=1.0)),
          ("LINK: draws friends, 1 for each root of the index", dict(friend=1.0)),
          ("TRAP: friends share a mood, nobody follows", dict(shared=1.5)),
          ("TRAP: the same, twice as strong", dict(shared=3.0)),
          ("TRAP: only nearness, friends sit nearer", dict(near=1.5)),
          ("TRAP: only nearness, twice as strong", dict(near=3.0)),
          ("TRAP: only nearness, friends side by side", dict(near=3.0, cling=3.0))]


def simulate(deps, dsi, rounds):
    groups = [Group(deps, g) for g in CLASS]
    rng = np.random.default_rng(SEED)
    block = np.concatenate([g.block for g in groups])
    print("Part 2, %d rounds a world. Limit for p <= .025: the 97.5%% point of the same rule on 400 orders without a link" % rounds)
    print("made-up world                                        gain   range above 0   YES (HELPS, LITTLE)  TOO SMALL  UNDECIDED")
    limit = None
    for name, w in WORLDS:
        own, told = [], []
        n = max(rounds, 400) if limit is None or name.startswith("no link") else rounds
        for grp in groups:
            O, T = [], []
            for s in range(0, n, 25):
                a = stack([grp.arrays(deal(grp, rng, world(grp, rng, dsi, **w))) for _ in range(min(25, n - s))])
                o, t, _ = errors(grp, a)
                O.append(o); T.append(t)
            own.append(np.concatenate(O)); told.append(np.concatenate(T))
        own, told = np.concatenate(own, 1), np.concatenate(told, 1)
        res = [gain(o, t, block) for o, t in zip(own, told)]
        if name == WORLDS[1][0] or limit is None:
            limit = float(np.quantile([r[0] for r in res], 0.975))
        c = collections.Counter(verdict(*r, 0.0 if r[0] > limit else 1.0) for r in res)
        f = lambda k: 100 * c[k] / n
        print("%-50s %+5.1f%%      %5.1f%%      %5.1f%% (%4.1f, %4.1f)      %5.1f%%    %5.1f%%   limit %+.2f%%" % (
            name, 100 * np.mean([r[0] for r in res]), 100 * np.mean([r[1] > 0 for r in res]), f("HELPS") + f("HELPS, BUT LITTLE"), f("HELPS"),
            f("HELPS, BUT LITTLE"), f("TOO SMALL TO MATTER"), f("UNDECIDED"), 100 * limit), flush=True)


def made_up_order(deps, rng, spread, mood=0.0):
    """Same departures, seconds and leavers; the order dealt from a lasting eagerness (spread = standard deviation of the
    difference of two animals in log odds, as in T-2531) and a mood that lasts over neighbouring departures."""
    a = {(g, w): rng.normal(0, spread / math.sqrt(2)) for g in CLASS for w in CLASS[g]}
    ar, new = {k: rng.normal() for k in a}, []
    for d in deps:
        for k in ar:
            if k[0] == d["g"]:
                ar[k] = 0.8 * ar[k] + 0.6 * rng.normal()
        u = {x[0]: a[d["g"], x[0]] + mood / math.sqrt(2) * ar[d["g"], x[0]] + rng.gumbel() for x in d["rows"]}
        new.append(dict(d, rows=[(w,) + x[1:] for w, x in zip(sorted(u, key=lambda w: -u[w]), d["rows"])]))
    return new


def simulate_order(deps, rounds):
    rng, prng = np.random.default_rng(SEED + 1), random.Random(SEED)
    share = lambda new: LEAD.share(LEAD.record(joint(new, 1, 300, female)))["est"]
    ref = [share(made_up_order(deps, rng, abs(rng.normal(*WHALE_SPREAD)))) for _ in range(5 * rounds)]
    low, high = np.quantile(ref, (0.025, 0.975))
    print("\nPart 1, two adult females 1 to 300 s apart. Females as strong as the whales (spread %.1f, error %.2f), %d tables: mean %.1f%%, 95%% from %.1f to %.1f%%" % (
        WHALE_SPREAD + (len(ref), 100 * np.mean(ref), 100 * low, 100 * high)))
    print("spread     T-2531's record    p<=.05 & >50%   above the band  below  | T-2023's rule, share")
    for spread, mood in ((0, 0), (0.5, 0), (1, 0), (1.5, 0), (2, 0), (3, 0), (4, 0), (0, 2), (1, 2)):
        m1, m2, hit = [], [], 0
        for r in range(rounds):
            new = made_up_order(deps, rng, spread, mood)
            js = joint(new, 1, 300, female)
            m1.append(LEAD.share(LEAD.record(js))["est"])
            m2.append(LEAD.share(pair_votes(joint(new, 3, 300, female)))["est"])
            hit += m1[-1] > 0.5 and LEAD.chance_record(js, lambda j: True, prng, 99) <= 0.05
        m = np.array(m1)
        print("%-10s %5.1f%% (%4.1f-%4.1f)   %5.1f%%          %5.1f%%         %5.1f%% | %5.1f%%" % (
            "%.1f%s" % (spread, " mood" if mood else ""), 100 * m.mean(), 100 * np.quantile(m, .025), 100 * np.quantile(m, .975), 100 * hit / rounds,
            100 * (m > high).mean(), 100 * (m < low).mean(), 100 * np.mean(m2)), flush=True)


def whales(path):
    ph = module("photographs", HERE.parent / "dive-order" / "photographs.py")
    rows = LEAD.load(path)
    old = LEAD.old_set(rows)
    d0 = lambda d: LEAD.date(d).isoformat()
    bad = {"2010-02-%02d" % d for d in range(3, 12)} | {"2009-03-18"}
    js = [j for j in LEAD.joint(LEAD.main_groups(LEAD.groups(rows))) if d0(j["day"]) not in bad]
    s = LEAD.share(LEAD.record(js, LEAD.fresh(old)))
    print("T-2531, record on other days, without the days of two clocks: %.1f%% of %d (%.1f to %.1f)" % (100 * s["est"], s["n"], 100 * s["low"], 100 * s["high"]))
    n = collections.Counter(x for j in js for x in (j["a"], j["b"]))
    print("   joint dives behind a whale's record: median over the scored whales %.0f" % np.median([n[x] for j in js if LEAD.fresh(old)(j) for x in (j["a"], j["b"])]))
    J = [dict(a=a, b=b, day=d, sign=1 if first else -1) for a, b, d, first, _, _ in ph.joint(ph.rows(path))]
    for name, use in (("all", J), ("without Knife and without 2015", [j for j in J if "5562" not in (j["a"], j["b"]) and str(j["day"])[:4] != "2015"])):
        s = LEAD.share(pair_votes(use))
        print("T-2023, leader of the pair on other days, %s: %.1f%% of %d (%.1f to %.1f)" % (name, 100 * s["est"], s["n"], 100 * s["low"], 100 * s["high"]))


# ---- the score --------------------------------------------------------------------------------------------------------

def show(name, s, p=None):
    print("  %-66s %5.1f%% of %4d (%5.1f to %5.1f) %d blocks%s" % (name, 100 * s["est"], s["n"], 100 * s["low"], 100 * s["high"], s["days"], "" if p is None else "  p %.4f" % p))


def score_order(deps):
    rng = random.Random(SEED)
    print("PART 1. The two published rules")
    js = joint(deps, 1, 300, female)
    s = LEAD.share(LEAD.record(js))
    p = LEAD.chance_record(js, lambda j: True, rng, 5000)
    show("T-2531, record in other blocks, two adult females, THE TEST", s, p)
    print("  VERDICT: a lasting order is %s; against the whales, band %.0f to %.0f%%: %s" % (
        "shown" if p <= 0.05 and s["est"] > 0.5 else "not shown", 100 * BAND[0], 100 * BAND[1], against_whales(s["est"])))
    j3 = joint(deps, 3, 300, female)
    show("T-2023, leader of the pair in other blocks, two adult females", LEAD.share(pair_votes(j3)))
    print(" Planned rows")
    for name, who in (("all adults", adult), ("everybody", anyone)):
        show("T-2531, " + name, LEAD.share(LEAD.record(joint(deps, 1, 300, who))))
        show("T-2023, " + name, LEAD.share(pair_votes(joint(deps, 3, 300, who))))
    ad = joint(deps, 1, 300, adult)
    kind = lambda x: CLASS[x[0]][x[2:]]
    marks = LEAD.record(ad)
    for name, f in (("two females", "ff"), ("two males", "mm"), ("a female and a male", "fm")):
        show("  of all adults, scored only: " + name, LEAD.share([m for j, m in zip(ad, marks) if "".join(sorted(kind(j["a"]) + kind(j["b"]))) == f]))
    fm = [j for j in ad if kind(j["a"]) != kind(j["b"])]
    show("  the female goes before the male (published direction)", LEAD.share([(j["day"], float((kind(j["a"]) == "f") == (j["sign"] > 0))) for j in fm]))
    for g in CLASS:
        show("two females, group " + g + " alone", LEAD.share(LEAD.record([j for j in js if j["a"][0] == g])))
        show("two females, without group " + g, LEAD.share(LEAD.record([j for j in js if j["a"][0] != g])))
    who = sorted({x for j in js for x in (j["a"], j["b"])})
    out = sorted((LEAD.share(LEAD.record([j for j in js if w not in (j["a"], j["b"])]))["est"], w) for w in who)
    print("  without each female in turn: %.1f%% (without %s) to %.1f%% (without %s)" % (100 * out[0][0], out[0][1], 100 * out[-1][0], out[-1][1]))
    for low_, high_ in ((1, 9), (10, 300), (1, 60)):
        show("two females, %d to %d s apart" % (low_, high_), LEAD.share(LEAD.record(joint(deps, low_, high_, female))))
    each = collections.defaultdict(lambda: [0, 0])
    for j in js:
        for x, first in ((j["a"], j["sign"] > 0), (j["b"], j["sign"] < 0)):
            each[x][0] += first; each[x][1] += 1
    print("  first of two females:", ", ".join("%s %d of %d" % (x, a, n) for x, (a, n) in sorted(each.items(), key=lambda t: -t[1][0] / t[1][1])))
    # does the order hold more between neighbouring departures than between distant ones?
    by = collections.defaultdict(list)
    num = {d["e"]: d["i"] for d in deps}
    for j in js:
        by[j["a"], j["b"]].append((num[j["cluster"]], j["sign"]))
    same = collections.defaultdict(list)
    for v in by.values():
        for a in range(len(v)):
            for b in range(a):
                lag = abs(v[a][0] - v[b][0])
                same["1" if lag == 1 else "2 to 5" if lag <= 5 else "6 and more"].append(v[a][1] == v[b][1])
    print("  same order in two departures that are ... numbers apart:", {k: "%.1f%% of %d" % (100 * np.mean(v), len(v)) for k, v in sorted(same.items())})


def score_next(deps, dsi, draws=999):
    print("\nPART 2. Who goes next")
    groups = [Group(deps, g) for g in CLASS]
    arrs = [g.arrays() for g in groups]
    O, T, Q, res = [], [], [], []
    for grp, arr in zip(groups, arrs):
        o, t, prob = errors(grp, stack([arr]))
        O.append(o[0]); T.append(t[0]); Q.append([q[0] for q in prob])
    own, told, block = np.concatenate(O), np.concatenate(T), np.concatenate([g.block for g in groups])
    est, low, high = gain(own, told, block)
    null = null_gains(groups, arrs, np.random.default_rng(SEED), draws)
    p = (1 + (null >= est).sum()) / (1 + draws)
    print("  %d steps, %d departures, %d blocks" % (len(own), sum(len({s["d"]["e"] for s in g.use}) for g in groups), len(set(block))))
    print("  THE TEST: squared error taken off by the name of the last leaver %+.2f%% (%+.2f to %+.2f), p %.4f; without a link mean %+.2f%%, 97.5%% point %+.2f%%" % (
        100 * est, 100 * low, 100 * high, p, 100 * null.mean(), 100 * np.quantile(null, .975)))
    print("  VERDICT:", verdict(est, low, high, p))
    hit = lambda k: np.concatenate([q[k].argmax(1) == a[2] for q, a in zip(Q, arrs)])
    blind = np.concatenate([1 / a[0].sum(1) for a in arrs])
    print("  named the next one right: blind %.1f%%, own forecast %.1f%%, told %.1f%%" % (100 * blind.mean(), 100 * hit(0).mean(), 100 * hit(1).mean()))
    print("  own forecast against blind guessing: %+.1f%% of the squared error" % (100 * (1 - own.sum() / (1 - blind).sum())))
    print(" Planned rows")
    line = lambda name, o, t, b: print("  %-66s %+6.2f%% (%+.2f to %+.2f)  %d steps" % ((name,) + tuple(100 * v for v in gain(o, t, b)) + (len(o),)))
    for g, o, t in zip(groups, O, T):
        line("group " + g.g + " alone", o, t, g.block)
    for g in groups:
        k = np.array([b[0] != g.g for b in block])
        line("without group " + g.g, own[k], told[k], block[k])
    last = np.concatenate([[g.g + "." + g.names[i] for i in a[1]] for g, a in zip(groups, arrs)])
    nxt = np.concatenate([[g.g + "." + g.names[i] for i in a[2]] for g, a in zip(groups, arrs)])
    out = sorted((gain(own[k], told[k], block[k])[0], w) for w in sorted(set(last)) for k in [(last != w) & (nxt != w)])
    print("  steps without each animal in turn: %+.2f%% (without %s) to %+.2f%% (without %s)" % (100 * out[0][0], out[0][1], 100 * out[-1][0], out[-1][1]))
    sec = np.array([np.nan if s["sec"] is None else s["sec"] for g in groups for s in g.use])
    first = np.array([s["k"] == 1 for g in groups for s in g.use])
    for name, k in (("next one left within 19 s", sec <= 19), ("next one left later", sec > 19), ("first follower", first), ("later followers", ~first),
                    ("without steps of 0 s", ~(sec == 0))):
        line(name, own[k], told[k], block[k])

    def rows(name, kind, **k):
        r = [row_errors(g, a, kind, dsi, **{x: v[i] for x, v in k.items()}) for i, (g, a) in enumerate(zip(groups, arrs))]
        r = [np.concatenate(v) for v in zip(*r)]
        line(name, *r)
        return r
    a1 = rows("the same test by the second way of fitting", "pair")
    for kind, name in (("either way", "pairs alike in both directions"), ("friend", "only the published index of friendship"),
                       ("class", "only age and sex of the two"), ("pair+friend", "names and friendship")):
        rows(name, kind)
    two = [a[4] >= 0 for a in arrs]
    rows("steps with two or more gone: told the last", "pair", use=two)
    rows("  told the one before the last instead", "before last", use=two)
    # mirror in time: the one that leaves AFTER the next one, taken out of the choice in both forecasts
    after, mask, use = [], [], []
    for g, a in zip(groups, arrs):
        af, m, u = np.full(len(a[1]), -1), a[0].copy(), np.zeros(len(a[1]), bool)
        for n, s in enumerate(g.use):
            r = s["d"]["rows"]
            if s["k"] + 1 < len(r) and [x[1] for x in r].count(r[s["k"] + 1][1]) == 1:
                af[n] = g.names.index(r[s["k"] + 1][0])
                m[n, af[n]] = False
                u[n] = m[n].sum() > 1
        after.append(af); mask.append(m); use.append(u)
    rows("mirror, same choice: told the one that left before", "pair", use=use, mask=mask)
    rows("  told the one that left after it", "pair", use=use, mask=mask, after=after)
    dist(deps, groups, arrs, Q)


def dist(deps, groups, arrs, Q):
    """First follower, where the distance of every follower to the first animal is known. Choice among those that followed."""
    full = {(d["g"], d["e"]) for d in clean(deps)}
    cases = []
    for g, a, q in zip(groups, arrs, Q):
        for n, s in enumerate(g.use):
            if s["k"] == 1 and (g.g, s["d"]["e"]) in full:
                w = [g.names.index(r[0]) for r in s["d"]["rows"][1:]]
                far = np.array([[1, 3, 5, 10, 20].index(r[3]) for r in s["d"]["rows"][1:]], float)
                cases.append((np.log(q[0][n, w]), np.log(q[1][n, w]), far))     # the true next one stands first
    err = lambda e: ((chances(e) - np.eye(len(e))[0]) ** 2).sum()
    grid = np.arange(-0.5, 3.01, 0.05)
    own = np.array([[err(o - b * f) for b in grid] for o, _, f in cases])
    lik = np.array([[-np.log(chances(o - b * f)[0]) for b in grid] for o, _, f in cases])
    best = [int((lik.sum(0) - lik[i] + grid ** 2 / 2).argmin()) for i in range(len(cases))]
    e1 = sum(own[i, b] for i, b in enumerate(best)); e0 = sum(err(o) for o, _, _ in cases)
    e2 = sum(err(t - grid[b] * f) for b, (_, t, f) in zip(best, cases)); e3 = sum(err(t) for _, t, _ in cases)
    near = [(float(f[0] == f.min()) / (f == f.min()).sum(), 1 / len(f)) for _, _, f in cases]
    print("  Distance, %d first followers with every distance noted:" % len(cases))
    print("    the nearest one went first %.1f of %d, blind %.1f; slope for each class of distance %.2f" % (
        sum(x for x, _ in near), len(cases), sum(y for _, y in near), grid[(lik.sum(0) + grid ** 2 / 2).argmin()]))
    print("    squared error: own %.2f, own and distance %.2f, own and name %.2f, all three %.2f" % (e0, e1, e3, e2))


if __name__ == "__main__":
    if "--whales" in sys.argv:
        whales(sys.argv[sys.argv.index("--whales") + 1])
        sys.exit()
    table, why = load(sys.argv[1])
    index = friends(sys.argv[1])
    if "--counts" in sys.argv:
        counts(table, why)
    elif "--simulate" in sys.argv:
        rest = sys.argv[sys.argv.index("--simulate") + 1:]
        n = int(rest[0]) if rest else 200
        simulate(table, index, n)
        simulate_order(table, n)
    elif "--score" in sys.argv:
        score_order(table)
        score_next(table, index)
