"""Does the rule of T-2637 see a marmoset change what it calls when nobody answers?

Plan: plan.md in this folder. The measure, the chance model and the verdict are those of
experiments/same-call-again/score.py, imported and not changed. DATA is the folder with the two sources.
    python3 -I experiments/marmoset-call-again/marmosets.py --test          # invented tables only
    python3 -I experiments/marmoset-call-again/marmosets.py DATA --census   # counts, types hidden
    python3 -I experiments/marmoset-call-again/marmosets.py DATA --trials wild|cage [RUNS]  # real times, made-up types
    python3 -I experiments/marmoset-call-again/marmosets.py DATA --score    # the score, once
    python3 -I experiments/marmoset-call-again/marmosets.py DATA --thin     # its last part alone
"""
import sys
from collections import Counter, defaultdict

import numpy as np

import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tables as T  # noqa: E402
S = T.S
SEED = 20261225
MOVES = 2000                  # as T-2637
TRIAL_MOVES = 200
BAR = .05                     # the cage: a difference must be larger than this over the pairs of animals
T975 = {9: 2.262, 12: 2.179, 13: 2.160, 31: 2.040, 32: 2.037, 33: 2.035, 36: 2.028, 37: 2.026}


def unit(D):
    """What is left out one at a time: the date in the wild, the pair of animals in the cage."""
    return np.array([d[:7] if d.startswith("pair") else d for d in D.day])


def t975(m):
    return T975.get(m - 1) or (1.96 + 2.4 / (m - 1))


class Fast:
    """The same least squares as S.Data.weights, with the fixed terms taken off first."""

    def __init__(self, D, worlds):
        self.D, self.M = D, np.array(worlds)     # world 0 is the real one
        self.u = unit(D)
        self.big = Counter(self.u).most_common(1)[0][0]

    def basis(self, keep):
        F = self.D.fixed[keep]
        u, s, _ = np.linalg.svd(F, full_matrices=False)
        return u[:, s > s[0] * 1e-10]

    def effects(self, y, keep=None, worlds=slice(None)):
        keep = np.ones(self.D.n, bool) if keep is None else keep
        B, M = self.basis(keep), self.M[worlds][:, keep]
        R = M - B @ (B.T @ M)
        return (np.linalg.pinv(R.transpose(0, 2, 1) @ R, rcond=1e-9, hermitian=True) @ (R.transpose(0, 2, 1) @ y[keep])[..., None])[:, :3, 0]

    def interval(self, y):
        us = sorted(set(self.u))
        j = np.array([self.effects(y, self.u != d, slice(0, 1))[0, 0] for d in us])
        m = len(j)
        return j, t975(m) * np.sqrt((m - 1) / m * np.sum((j - j.mean()) ** 2))

    def matched(self, y):
        """Unanswered minus answered inside boxes of one session and one kind of first call."""
        box = defaultdict(lambda: ([], []))
        for i, q in enumerate(self.D.pairs):
            box[q[0], q[2].type][int(self.M[0, i, 0] == 0)].append(y[i])
        up = down = n = 0
        for q, h in box.values():
            if q and h:
                w = len(q) * len(h) / (len(q) + len(h))
                up, down, n = up + w * (np.mean(q) - np.mean(h)), down + w, n + len(q) + len(h)
        return (up / down if down else 0.), n

    def judge(self, y, detail=False):
        c = self.effects(y)
        e, q = c[:, 0], c[:, 0] - c[:, 1:].mean(1)
        e2 = self.effects(y, self.u != self.big, slice(0, 1))[0, 0]
        pe, pq, half = S.pvalue(e[1:], e[0]), S.pvalue(q[1:], q[0]), 1.96 * e[1:].std()
        old = S.verdict(e[0], q[0], pe, pq, e2, half)
        j, wide = self.interval(y)
        m, n = self.matched(y)
        new = old
        if old in ("same again", "another form") and not (abs(e[0]) > wide and m * e[0] > 0):
            new = "not told from the setting"
        size = "above 5" if abs(e[0]) - wide > BAR and new in ("same again", "another form") else \
            "inside 5" if abs(e[0]) + wide < BAR else "between"
        if detail:
            return dict(size=size, e=e[0], q=q[0], before=c[0, 1], after=c[0, 2], pe=pe, pq=pq, half=half, mid=np.median(e[1:]), midq=np.median(q[1:]),
                        without=e2, big=self.big, jack=j, wide=wide, matched=m, boxed=n, old=old, new=new)
        return old, new, e[0], size


def bank(D, rng, k):
    return [D.design(D.oth)[:, :6]] + [D.design(D.moved(rng))[:, :6] for _ in range(k)]


# ------------------------------------------------------------------ made-up types on the real times

KINDS = np.array(["phee", "trill", "twitter", "trillphee", "chirp"])
FAR, NEAR = np.array([.75, .02, .15, .05, .03]), np.array([.15, .45, .15, .15, .10])


def paint(tags, rng, tau=None, strength=.6, stick=.45, hers=0., busy="kind"):
    """Give every call of the callers a made-up type. Nobody waits for an answer here.
    Each caller has favourite calls. A mood goes with the company around her (others' calls within tau s) and
    decides the kind of call (busy="kind") or how often she changes (busy="change").
    hers: share of unknown voices that are really the caller, so that a call of hers is missing between two."""
    taste, answer = {}, {}
    for key, run in tags.items():
        who = key.split("|")[-1] if "eaf" in key else key.split("|")[0] + key[-1]
        if who not in taste:
            taste[who] = [rng.dirichlet(12 * p + .05) for p in (FAR, NEAR)]
        o = np.array([c.start for c in run if not c.own])
        wide = tau or 30
        base = rng.random()
        last = None
        for c in run:
            if not c.own and not (hers and rng.random() < hers):
                continue
            near = np.sum(np.abs(o - c.start) <= wide) - (0 if c.own else 1)
            company = near > 0
            mood = company if rng.random() < strength else base < .5
            keep = stick
            if busy == "change":
                keep = stick - (.25 if company else 0.) * strength / .6
                mood = base < .5
            if last is None or rng.random() > keep:
                last = str(rng.choice(KINDS, p=taste[who][int(not mood)]))
            c.type = last if c.own else c.type
    return tags


def tally(name, r, col=1):
    c, n = Counter(x[col] for x in r), len(r)
    names = ("same again", "another form", "not told from the setting", "not told from shared phases", "no", "undecided")
    print(f"{name:62s}" + " ".join(f"{100 * c[v] / n:5.1f}" for v in names) + f"   mean {100 * np.mean([x[2] for x in r]):+.1f}"
          + f"   T-2637's own rule: yes {100 * sum(x[0] in names[:2] for x in r) / n:.1f}"
          + f"   yes and above 5 points {100 * sum(x[3] == 'above 5' for x in r) / n:.1f}, inside 5 points {100 * sum(x[3] == 'inside 5' for x in r) / n:.1f}", flush=True)


def trials(root, which, runs):
    tags = T.wild(root) if which == "wild" else T.cage(root)
    rng = np.random.default_rng(SEED)
    D = T.data(tags)
    X = bank(D, rng, TRIAL_MOVES if which == "wild" else TRIAL_MOVES // 2)
    quiet = X[0][:, 0] == 1
    print(f"{which}: {D.n} pairs, {runs} trials a row. Columns: same again, another form, not told from the setting, not told from phases, no, undecided")

    def row(name, plant=0., kinds=None, **kw):
        out, rep = [], []
        for _ in range(runs):
            P = T.data(paint(tags, rng, **kw))
            y = S.plant(P.y, X[0][:, 0], plant, rng) if plant else P.y
            rep.append(y.mean())
            out.append(Fast(P, X).judge(y))
        tally(name + f" (repeats {100 * np.mean(rep):.0f}%)", out)

    row("no link, own favourites only", strength=0.)
    for tau in (10, 30, 120):
        row(f"no link, kind goes with company within {tau} s", tau=tau)
    for tau in (10, 30, 120):
        row(f"no link, more changes with company within {tau} s", tau=tau, busy="change")
    row("no link, the same within 10 s, half as strong again", tau=10, busy="change", strength=.9)
    if which == "wild":
        for h in (.1, .3):
            row(f"no link, {h:.0%} of unknown voices are hers", hers=h)
    for d in (.05, .08, .10, .15, -.05, -.10, -.15):
        row(f"planted {100 * d:+.0f} points", plant=d)
    print("unanswered", int(quiet.sum()), "answered", int((~quiet).sum()))


# ------------------------------------------------------------------ the score

def show(name, tags, rng, moves=MOVES, full=True):
    D = T.data(tags)
    F = Fast(D, bank(D, rng, moves))
    r, quiet = F.judge(D.y, True), F.M[0, :, 0] == 1
    pc = lambda i: f"{int(D.y[i].sum())}/{int(i.sum())} ({100 * D.y[i].mean():.0f}%)" if i.any() else "0/0"
    print(f"\n{name}: {D.n} pairs, {len(set(F.u))} units, {len(D.types)} kinds with a term")
    print(f"  same type again: unanswered {pc(quiet)}, answered {pc(~quiet)}")
    print(f"  effect {100 * r['e']:+.1f} points, 95% over units {100 * (r['e'] - r['wide']):+.1f} to {100 * (r['e'] + r['wide']):+.1f};"
          f" chance {100 * r['mid']:+.1f} +- {100 * r['half']:.1f}, p {r['pe']:.4f}")
    print(f"  one call earlier {100 * r['before']:+.1f}, one call later {100 * r['after']:+.1f}; beyond both {100 * r['q']:+.1f} (chance {100 * r['midq']:+.1f}), p {r['pq']:.4f}")
    print(f"  without {r['big']} {100 * r['without']:+.1f}; leaving out one unit {100 * r['jack'].min():+.1f} to {100 * r['jack'].max():+.1f}")
    print(f"  same session and same first call: {100 * r['matched']:+.1f} points in {r['boxed']} pairs")
    print(f"  T-2637's rule: {r['old']}.   VERDICT here: {r['new']}.   Over units: {r['size']} points")
    if full:
        for u in sorted(set(F.u)):
            i = F.u == u
            print(f"    {u}  unanswered {pc(i & quiet)}, answered {pc(i & ~quiet)}")
    return D, F, r


def subset(tags, keep):
    return {k: v for k, v in tags.items() if keep(k, v)}


def thin(name, tags, rng, sizes, by, draws=200):
    """Random parts of the table: whole dates (by="date") or whole sessions until N pairs are reached (by="pairs")."""
    D = T.data(tags)
    F = Fast(D, bank(D, rng, TRIAL_MOVES))
    groups = [np.flatnonzero(D.day == d) for d in D.days] if by == "date" else [np.flatnonzero(D.sess == s) for s in sorted(set(D.sess))]
    for size in sizes:
        got, eff = Counter(), []
        for _ in range(draws):
            keep, n = np.zeros(D.n, bool), 0
            for g in rng.permutation(len(groups)):
                if n >= size:
                    break
                keep[groups[g]] = True
                n += 1 if by == "date" else len(groups[g])
            c = F.effects(D.y, keep)
            e, q = c[:, 0], c[:, 0] - c[:, 1:].mean(1)
            u = Counter(F.u[keep]).most_common(1)[0][0]
            rest = keep & (F.u != u)      # added after the first run stopped here: a small part can be all of one unit
            e2 = F.effects(D.y, rest, slice(0, 1))[0, 0] if rest.any() else 0.
            got[S.verdict(e[0], q[0], S.pvalue(e[1:], e[0]), S.pvalue(q[1:], q[0]), e2, 1.96 * e[1:].std())] += 1
            eff.append(e[0])
        a, b = np.percentile(eff, [2.5, 97.5])
        print(f"  {name}, {size} {by}: " + ", ".join(f"{k} {100 * v / draws:.0f}%" for k, v in got.most_common())
              + f"; effect from {100 * a:+.1f} to {100 * b:+.1f}", flush=True)


def score(root):
    rng = np.random.default_rng(SEED + 1)
    lost = Counter()
    W = T.wild(root, "real", lost=lost)
    C = T.cage(root, "real")
    print(dict(lost))
    print("=== FIRST TEST"), show("WILD, the followed animal", W, rng)
    print("\n=== SECOND TEST"), show("CAGE, all three settings", C, rng)
    print("\n=== PLANNED READINGS, no verdict rests on them")
    show("wild, pairs with an unknown voice left out", T.wild(root, "real", unknown="left out"), rng, 500, False)
    show("wild, every named animal", T.wild(root, "real", callers="named"), rng, 500, False)
    D = T.data(W)
    top = Counter(q[2].tag.split("|")[1] for q in D.pairs).most_common(1)[0][0]
    grp = Counter(q[2].tag.split("_")[1 if q[2].tag.split("_")[1].lower() != "ccm" else 2].lower() for q in D.pairs).most_common(1)[0][0]
    show(f"wild, without {top}", subset(W, lambda k, v: not k.endswith("|" + top)), rng, 500, False)
    show(f"wild, without group {grp}", subset(W, lambda k, v: f"_{grp}_" not in k.lower()), rng, 500, False)
    for k, name in enumerate(("together", "animal 2 out", "animal 1 out")):
        show("cage, " + name, T.cage(root, "real", condition=(k,)), rng, 500, False)
    show("cage, together, calls from other cages count as answers", T.cage(root, "real", partner_only=False, condition=(0,)), rng, 500, False)
    for name, tags in (("wild", W), ("cage", C)):
        D = T.data(tags)
        quiet = D.design(D.oth)[:, 0] == 1
        print(f"\n{name}, by the kind of the first call")
        for t, n in Counter(q[2].type for q in D.pairs).most_common(8):
            i = np.array([q[2].type == t for q in D.pairs])
            print(f"  {t:14s} unanswered {int(D.y[i & quiet].sum())}/{(i & quiet).sum()}, answered {int(D.y[i & ~quiet].sum())}/{(i & ~quiet).sum()}")
    thinned(W, C, rng)


def thinned(W, C, rng):
    print("\n=== THINNED, T-2637's own rule")
    thin("wild", W, rng, (5, 14, 25), "date")
    thin("cage", C, rng, (300, 600, 1183, 2500, 5000), "pairs")


def census(root):
    for name, f in (("wild, the followed animal", lambda l: T.wild(root, lost=l)), ("wild, unknown voices left out", lambda l: T.wild(root, unknown="left out", lost=l)),
                    ("wild, every named animal", lambda l: T.wild(root, callers="named", lost=l)), ("cage", lambda l: T.cage(root)),
                    ("cage, together", lambda l: T.cage(root, condition=(0,))),
                    ("cage, together, other cages count", lambda l: T.cage(root, partner_only=False, condition=(0,)))):
        lost = Counter()
        D = T.data(f(lost))
        quiet, u = D.design(D.oth)[:, 0] == 1, unit(D)
        print(f"{name}: pairs {D.n}, unanswered {quiet.sum()}, answered {(~quiet).sum()}, units {len(set(u))}, sessions {len(set(D.sess))}; left out {dict(D.lost)} {dict(lost)}")
        if name in ("wild, the followed animal", "cage"):
            for d in sorted(set(u)):
                print(f"    {d}  unanswered {(quiet & (u == d)).sum()}, answered {(~quiet & (u == d)).sum()}")


def test():
    """Invented tables: the quick algebra equals T-2637's, and a planted answer is found."""
    rng = np.random.default_rng(1)
    for d in (0, .15, -.15):
        r = []
        for k in range(40):
            D = S.Data(S.invented(rng, d))
            F = Fast(D, bank(D, rng, 100))
            if k == 0:
                a = np.array([D.weights(np.c_[w, D.fixed])[:3] @ D.y for w in F.M[:5]])
                assert np.allclose(a, F.effects(D.y)[:5]), "algebra"
                i = D.day != D.days[0]
                assert np.allclose(D.weights(np.c_[F.M[0], D.fixed], i)[0] @ D.y, F.effects(D.y, i)[0, 0]), "algebra, part"
            r.append(F.judge(D.y))
        tally(f"invented whales, planted {100 * d:+.0f}", r)


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--test" in a:
        test()
    elif "--census" in a:
        census(a[0])
    elif "--trials" in a:
        k = a.index("--trials")
        trials(a[0], a[k + 1], int(a[k + 2]) if len(a) > k + 2 else 400)
    elif "--thin" in a:
        thinned(T.wild(a[0], "real"), T.cage(a[0], "real"), np.random.default_rng(SEED + 2))
    elif "--score" in a:
        score(a[0])
