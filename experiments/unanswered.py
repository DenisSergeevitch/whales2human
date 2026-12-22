"""Does a tagged sperm whale stop calling when the others have gone quiet?

Plan: unanswered-plan.md. NumPy only.
    python -I experiments/unanswered.py --self-test
    python -I experiments/unanswered.py TABLE --census     # marginals, no cue x outcome
    python -I experiments/unanswered.py TABLE --simulate   # invented whales on real counts
    python -I experiments/unanswered.py TABLE              # the score
    python -I experiments/unanswered.py TABLE --variants   # other windows, each date left out
    python -I experiments/unanswered.py TABLE --post-hoc   # added after the score, see unanswered.md
"""
import argparse
import csv
import hashlib
import sys
from collections import defaultdict

import numpy as np

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
QUIET = 60.0    # the wearer has stopped if it starts no coda for this long
CUE = 10.0      # nobody has called for this long, the wearer's coda included
PAST = 60.0     # how far back history reaches
SPLIT = 60.0    # silence of every voice that separates two sessions
SAME = 0.002    # seconds, for a coda credited to the wearers of two tags
RIDGE = 1.0
FLIPS = 20000
SEED = 20261222
FADE = (0.50, 0.24)        # share by which wearer and others slow over a session, --census
FADE_MOST = (0.61, 0.39)   # lower 95% bound of the mean position
OPEN_END = {"sw106a"}   # its last coda is later than its last click in S429C
MONTHS = {"מרץ": "03", "מאי": "05"}


def date(text):
    d, m, y = text.split("-")
    return f"{y}-{MONTHS.get(m, m)}-{d}"


class Tag:
    """Codas of one tag on its own clock. Sorted by start."""

    def __init__(self, name, day, start, end, own, disputed, holes, link=None):
        o = np.argsort(start, kind="stable")
        self.name, self.day, self.holes = name, day, holes
        self.start, self.end = np.asarray(start)[o], np.asarray(end)[o]
        self.own, self.disputed = np.asarray(own)[o], np.asarray(disputed)[o]
        self.link = None if link is None else np.asarray(link)[o]
        reach = np.maximum.accumulate(self.end)
        self.session = np.r_[0, np.cumsum(self.start[1:] - reach[:-1] > SPLIT)]

    def mirror(self):
        m = Tag(self.name, self.day, -self.end, -self.start, self.own, self.disputed,
                [(-b, -a) for a, b in self.holes], None)
        m.session = self.session.max() - m.session
        return m


def load(path):
    raw = open(path, "rb").read()
    if hashlib.sha256(raw).hexdigest() != SHA:
        sys.exit("checksum mismatch")
    rows = defaultdict(list)
    for r in csv.DictReader(raw.decode("utf-8-sig").splitlines()):
        ici = [float(r[f"ICI{k}"] or 0) for k in range(1, 41)]
        rows[r["Tag"]].append(dict(
            day=date(r["Date"]), start=float(r["TsTo"]),
            length=max(float(r["Duration"]), sum(ici)), n=int(float(r["nClicks"])),
            ici=np.array(ici), own=r["Focal"] in ("1", "1.0"), flag=r["Focal"] != "",
            bout=int(float(r["Bout"]))))
    rows = {t: v for t, v in rows.items() if any(x["flag"] for x in v)}
    everything = [(t, x) for t, v in sorted(rows.items()) for x in v]
    for i, (t, x) in enumerate(everything):
        x["id"], x["disputed"], x["twin"] = i, False, []
    for i, (t, x) in enumerate(everything):
        for u, y in everything[i + 1:]:
            if u != t and x["day"] == y["day"] and x["n"] == y["n"] \
                    and np.abs(x["ici"] - y["ici"]).max() <= SAME:
                x["twin"].append(y["id"])
                if x["own"] and y["own"]:
                    x["disputed"] = y["disputed"] = True
    tags = []
    for t, v in sorted(rows.items()):
        bouts = defaultdict(list)
        for x in v:
            bouts[x["bout"]].append(x)
        holes, last, edge = [(-np.inf, 0.0)], 0, 0.0
        for b in sorted(bouts):
            if b != last + 1:
                holes.append((edge, min(x["start"] for x in bouts[b])))
            last, edge = b, max(x["start"] + x["length"] for x in bouts[b])
        if t in OPEN_END:
            holes.append((edge, np.inf))
        tags.append(Tag(t, v[0]["day"], [x["start"] for x in v],
                        [x["start"] + x["length"] for x in v], [x["own"] for x in v],
                        [x["disputed"] for x in v], holes, [x["id"] for x in v]))
    # Sessions that two tags share are one session.
    where = {i: (k, s) for k, t in enumerate(tags) for i, s in zip(t.link, t.session)}
    root = {p: p for p in where.values()}

    def find(p):
        while root[p] != p:
            p = root[p]
        return p
    for _, x in everything:
        for j in x["twin"]:
            a, b = find(where[x["id"]]), find(where[j])
            root[max(a, b)] = min(a, b)
    return tags, {p: find(p) for p in root}


HISTORY = 5     # columns of own and company history, last in every row


def decisions(tag, quiet=QUIET, cue=CUE, past=PAST):
    """One row per wearer coda: session, stopped, unanswered, history."""
    s, e = tag.start, tag.end
    own, other = np.flatnonzero(tag.own), np.flatnonzero(~tag.own)
    sure = np.flatnonzero(tag.own & ~tag.disputed)
    first = {k: s[tag.session == k].min() for k in set(tag.session.tolist())}
    out, why = [], defaultdict(int)
    for i in own:
        if tag.disputed[i]:
            why["credited to two wearers"] += 1
            continue
        a, b = s[i] - past, e[i] + quiet
        if any(x < b and y > a for x, y in tag.holes):
            why["next to a missing bout or tag-on"] += 1
            continue

        def stops(j):
            return not np.any((s[j] > s[i]) & (s[j] <= e[i] + quiet))
        if stops(own) != stops(sure):
            why["outcome hangs on a disputed coda"] += 1
            continue
        lag = e[i] - s[other]
        before = int(np.sum((lag >= cue) & (lag < past)))
        if not before:
            why["no other voice in the minute"] += 1
            continue
        prev = own[(s[own] < s[i]) & (e[own] > s[i] - past)]
        gap = max(s[i] - e[prev].max(), 0.1) if len(prev) else past
        out.append((tag.session[i], stops(own), not np.any((lag >= 0) & (lag < cue)),
                    np.log(gap), float(len(prev) > 0), np.log1p(len(prev)), np.log1p(before),
                    np.log1p(s[i] - first[tag.session[i]])))
    return np.array(out, float).reshape(-1, 3 + HISTORY), why


def fit(x, y):
    """Ridge logistic regression on standardised columns, intercept free."""
    m, sd = x.mean(0), x.std(0)
    sd[sd == 0] = 1
    z = np.c_[np.ones(len(x)), (x - m) / sd]
    pen = np.r_[0, np.full(x.shape[1], RIDGE)]
    b = np.zeros(z.shape[1])
    for _ in range(50):
        p = 1 / (1 + np.exp(-z @ b))
        step = np.linalg.solve((z * (p * (1 - p))[:, None]).T @ z + np.diag(pen) + 1e-9 * np.eye(len(b)),
                               z.T @ (y - p) - pen * b)
        b += step
        if np.abs(step).max() < 1e-9:
            break
    return lambda q: 1 / (1 + np.exp(-np.c_[np.ones(len(q)), (q - m) / sd] @ b))


def table(tags, roots=None, **kw):
    """Stack both directions of time. Columns: day, session, back, stopped, unanswered, history."""
    days = sorted({t.day for t in tags})
    names, rows = {}, []
    for k, t in enumerate(tags):
        for back, u in ((0, t), (1, t.mirror())):
            d, _ = decisions(u, **kw)
            for r in d:
                key = (k, int(r[0]))
                key = roots.get(key, key) if roots else key
                rows.append((days.index(t.day), names.setdefault(key, len(names)), back, *r[1:]))
    return np.array(rows, float), days


def excess(day, un, r):
    """Within-date difference of residuals, unanswered minus answered."""
    num = den = 0.0
    for d in np.unique(day):
        a, b = (day == d) & (un == 1), (day == d) & (un == 0)
        if a.sum() and b.sum():
            h = a.sum() * b.sum() / (a.sum() + b.sum())
            num += h * (r[a].mean() - r[b].mean())
            den += h
    return num / den if den else np.nan


def residuals(t):
    """Own-history forecast, blind to date and to the direction of time."""
    p = np.empty(len(t))
    for d in np.unique(t[:, 0]):
        o = t[:, 0] == d
        p[o] = fit(t[~o, 5:], t[~o, 3])(t[o, 5:])
    return t[:, 3] - p, p


def sums(t, r):
    """Per session, date and direction: n and sum of r for unanswered and answered."""
    k, d = int(t[:, 1].max()) + 1, int(t[:, 0].max()) + 1
    a = np.zeros((k, d, 2, 4))
    for (day, ses, back, _, un), x in zip(t[:, :5].astype(int), r):
        a[ses, day, back, 0 if un else 2] += 1
        a[ses, day, back, 1 if un else 3] += x
    return a


def from_sums(s):
    """excess() from summed counts, for arrays (..., date, 4)."""
    n1, r1, n0, r0 = np.moveaxis(s, -1, 0)
    ok = (n1 > 0) & (n0 > 0)
    h = np.where(ok, n1 * n0 / np.maximum(n1 + n0, 1), 0)
    v = np.where(ok, r1 / np.maximum(n1, 1) - r0 / np.maximum(n0, 1), 0)
    return (h * v).sum(-1) / np.maximum(h.sum(-1), 1e-12)


def score(t, flips=FLIPS, seed=SEED):
    rng = np.random.default_rng(seed)
    r, p = residuals(t)
    a = sums(t, r)
    f, b = from_sums(a[:, :, 0].sum(0)), from_sums(a[:, :, 1].sum(0))
    # Direction of time: turn whole sessions round.
    turn = rng.integers(0, 2, (flips, len(a)))
    one = np.tensordot(1 - turn, a[:, :, 0], 1) + np.tensordot(turn, a[:, :, 1], 1)
    two = np.tensordot(turn, a[:, :, 0], 1) + np.tensordot(1 - turn, a[:, :, 1], 1)
    null = from_sums(one) - from_sums(two)
    p_turn = (1 + np.sum(np.abs(null) >= abs(f - b) - 1e-12)) / (1 + flips)
    # Association: change the sign of whole sessions' contributions.
    q = t[:, 2] == 0
    u = t[q]
    c = np.zeros(q.sum())
    for d in np.unique(u[:, 0]):
        m = u[:, 0] == d
        n1, n0 = (u[m, 4] == 1).sum(), (u[m, 4] == 0).sum()
        if n1 and n0:
            h = n1 * n0 / (n1 + n0)
            c[m] = np.where(u[m, 4] == 1, h / n1, -h / n0)
    c /= np.abs(c).sum() / 2
    # centre r within date so that a session's own level does not leak in
    rc = r[q].copy()
    for d in np.unique(u[:, 0]):
        rc[u[:, 0] == d] -= rc[u[:, 0] == d].mean()
    g = np.bincount(u[:, 1].astype(int), c * rc, len(a))
    sign = rng.integers(0, 2, (flips, len(a))) * 2 - 1
    p_assoc = (1 + np.sum(np.abs(sign @ g) >= abs(g.sum()) - 1e-12)) / (1 + flips)
    return dict(forward=f, back=b, diff=f - b, p_turn=p_turn, p_assoc=p_assoc,
                sd_turn=null.std(), sd_assoc=(sign @ g).std(), check=g.sum())


def forecast(t):
    """Held-out gain in bits per decision from adding the cue, by date. Forward only."""
    u = t[t[:, 2] == 0]
    gain = {}
    for d in np.unique(u[:, 0]):
        o = u[:, 0] == d
        ll = []
        for col in (list(range(5, u.shape[1])), list(range(4, u.shape[1]))):
            p = fit(u[~o][:, col], u[~o, 3])(u[o][:, col])
            y = u[o, 3]
            ll.append(np.mean(y * np.log2(p) + (1 - y) * np.log2(1 - p)))
        gain[int(d)] = ll[1] - ll[0]
    return gain


def census(tags, roots):
    t, days = table(tags, roots)
    print("date        wearer codas  sessions  | forward: used, stopped, unanswered | mirrored: same")
    for k, d in enumerate(days):
        a = t[t[:, 0] == k]
        f, b = a[a[:, 2] == 0], a[a[:, 2] == 1]
        print(d, f"{sum(int(x.own.sum()) for x in tags if x.day == d):8d}", f"{len(np.unique(a[:, 1])):8d}", "  |",
              *(f"{len(x):5d} {int(x[:, 3].sum()):4d} {int(x[:, 4].sum()):4d}   |" for x in (f, b)))
    for back in (0, 1):
        x = t[t[:, 2] == back]
        print("all", "mirrored" if back else "forward", len(x), int(x[:, 3].sum()), int(x[:, 4].sum()))
    print("sessions", len(np.unique(t[:, 1])))
    for back in (0, 1):
        why = defaultdict(int)
        for x in tags:
            for k, v in decisions(x.mirror() if back else x)[1].items():
                why[k] += v
        print("left out", "mirrored" if back else "forward", dict(why))


def invent(tags, rng, fade=(0.0, 0.0), quit=0.0):
    """Whales that share a session and otherwise ignore each other, on the real session sizes.

    Voices are renewal callers inside a common window. The wearer's own window is shorter by a
    random amount at either end, drawn alike. fade is the share by which the wearer and the others
    slow from start to end. quit is the
    chance that a wearer with company in the last minute gives up after an unanswered coda.
    """
    out = []
    for t in tags:
        start, end, own, at = [], [], [], 0.0
        for k in range(t.session.max() + 1):
            here = t.session == k
            n, m = int(t.own[here].sum()), int((~t.own[here]).sum())
            span = max(t.end[here].max() - t.start[here].min(), 5.0)
            at += 1000.0

            def voice(count, a, b, fade):
                if not count:
                    return np.zeros(0)
                g = rng.gamma(2.0, 1.0, count + 1)
                u = (np.cumsum(g) / g.sum())[:-1]
                # a caller whose rate falls linearly by the share `fade` from start to end
                u = u if not fade else (1 - np.sqrt(1 - fade * (2 - fade) * u)) / fade
                return a + (b - a) * u
            cut = rng.exponential(0.1 * span, 2)
            a, b = (cut[0], span - cut[1]) if cut.sum() < 0.7 * span else (0.0, span)
            w, o = voice(n, a, b, fade[0]), voice(m, 0.0, span, fade[1])
            if quit:
                for i, x in enumerate(w):
                    lag = x + 1 - o
                    if not np.any((lag >= 0) & (lag < CUE)) and np.any((lag >= CUE) & (lag < PAST)) \
                            and rng.random() < quit:
                        w = w[:i + 1]
                        break
            for x, f in ((w, True), (o, False)):
                start += list(at + x)
                end += list(at + x + 1)
                own += [f] * len(x)
            at += span
        out.append(Tag(t.name, t.day, start, end, own, [False] * len(own), [(-np.inf, 0.0)]))
    return out


def simulate(tags, runs, seed=SEED):
    print("world                      used stops unanswered   F      R      D    D 95th  p_assoc<=.05  p_turn<=.05  passes")
    bar = None
    for name, kw in (("fades at the upper bound", dict(fade=FADE_MOST)), ("fades as measured", dict(fade=FADE)),
                     ("no fading", {}), ("fades, quits 5%", dict(fade=FADE, quit=.05)),
                     ("fades, quits 10%", dict(fade=FADE, quit=.1)),
                     ("fades, quits 20%", dict(fade=FADE, quit=.2)),
                     ("fades, quits 30%", dict(fade=FADE, quit=.3))):
        rng = np.random.default_rng(seed)
        got = []
        for i in range(runs):
            t, _ = table(invent(tags, rng, **kw))
            s, f = score(t, 999, seed + i), t[t[:, 2] == 0]
            got.append((len(f), f[:, 3].sum(), f[:, 4].sum(), s["forward"], s["back"], s["diff"],
                        s["p_assoc"] <= .05 and s["forward"] > 0, s["p_turn"] <= .05 and s["diff"] > 0))
        got = np.array(got, float)
        g, top = got.mean(0), np.percentile(got[:, 5], 95)
        bar = top if bar is None else bar
        ok = (got[:, 6] == 1) & (got[:, 7] == 1) & (got[:, 5] > bar)
        print(f"{name:25s} {g[0]:5.0f} {g[1]:5.0f} {g[2]:8.0f}   {g[3]:+.3f} {g[4]:+.3f} {g[5]:+.3f} {top:+.3f}"
              f"   {g[6]:8.3f}  {g[7]:12.3f} {ok.mean():9.3f}", flush=True)
    print(f"bar for D: {bar:+.4f}")


def fading(tags, least=8, seed=SEED):
    """Mean position of the inner codas of a session, 0 start to 1 end. Below .5 calling thins out."""
    rng = np.random.default_rng(seed)
    for name, pick in (("every voice", lambda t: np.ones(len(t.own), bool)),
                       ("wearer", lambda t: t.own), ("others", lambda t: ~t.own)):
        u = []
        for t in tags:
            for k in range(t.session.max() + 1):
                s = t.start[(t.session == k) & pick(t)]
                if len(s) >= least:
                    u.append((len(s) - 2, ((s[1:-1] - s[0]) / (s[-1] - s[0])).mean()))
        n, m = np.array(u).T
        w = [np.average(m[i], weights=n[i]) for i in rng.integers(0, len(m), (4000, len(m)))]
        f = np.linspace(0, 1, 1001)
        mean = (0.5 - f / 3) / (1 - f / 2)
        lo, hi = np.percentile(w, [2.5, 97.5])
        print(f"{name:12s} sessions {len(m):3d}  mean position {np.average(m, weights=n):.3f}"
              f" [{lo:.3f}, {hi:.3f}]  per session {m.mean():.3f}"
              f"  fade {f[np.argmin(abs(mean - np.average(m, weights=n)))]:.2f}, at most {f[np.argmin(abs(mean - lo))]:.2f}")


def report(tags, roots):
    t, days = table(tags, roots)
    f = t[t[:, 2] == 0]
    r, p = residuals(t)
    print("date        unanswered: n stopped expected | answered: n stopped expected | mirrored, the same")
    for k in [*range(len(days)), None]:
        line = []
        for back in (0, 1):
            for un in (1, 0):
                m = (t[:, 2] == back) & (t[:, 4] == un) & (True if k is None else t[:, 0] == k)
                line.append(f"{m.sum():4d} {int(t[m, 3].sum()):3d} {p[m].sum():6.2f}")
        print("all       " if k is None else days[k], " | ".join(line))
    s = score(t)
    a = sums(t, r)
    rng = np.random.default_rng(SEED + 1)
    w = rng.multinomial(len(a), np.full(len(a), 1 / len(a)), 10000)
    fw, bw = (from_sums(np.tensordot(w, a[:, :, x], 1)) for x in (0, 1))
    each, turned = ([from_sums(a[:, [k], x].sum(0)) for k in range(len(days))
                     if a[:, k, x, 0].sum() * a[:, k, x, 2].sum()] for x in (0, 1))
    for name, v, b, q in (("F forward", s["forward"], fw, s["p_assoc"]), ("R mirrored", s["back"], bw, None),
                          ("D = F - R", s["diff"], fw - bw, s["p_turn"])):
        lo, hi = np.percentile(b, [2.5, 97.5])
        print(f"{name:11s} {v:+.4f} [{lo:+.4f}, {hi:+.4f}]" + (f"  p = {q:.4f}" if q else ""))
    print(f"F with dates equal {np.mean(each):+.4f}, positive on {sum(x > 0 for x in each)} of {len(each)} dates")
    print(f"R with dates equal {np.mean(turned):+.4f}, positive on {sum(x > 0 for x in turned)} of {len(turned)} dates,"
          f" D {np.mean(each) - np.mean(turned):+.4f}")  # added after review
    g = forecast(t)
    n = [np.sum(f[:, 0] == k) for k in g]
    print(f"cue added to history: {np.average(list(g.values()), weights=n):+.5f} bits a coda,"
          f" better on {sum(x > 0 for x in g.values())} of {len(g)} dates")
    return s


def variants(tags, roots):
    print("variant                      n  stops unanswered    F  p_assoc      R       D   p_turn")

    def line(name, some, **kw):
        ids = {id(t): k for k, t in enumerate(tags)}
        back = {k: ids[id(t)] for k, t in enumerate(some)}
        local = {(k, s): roots.get((back[k], s), (back[k], s)) for k, t in enumerate(some)
                 for s in range(t.session.max() + 1)}
        t, _ = table(some, local, **kw)
        s, f = score(t), t[t[:, 2] == 0]
        print(f"{name:25s} {len(f):4d} {int(f[:, 3].sum()):5d} {int(f[:, 4].sum()):7d}   {s['forward']:+.4f}"
              f"  {s['p_assoc']:.4f} {s['back']:+.4f} {s['diff']:+.4f}  {s['p_turn']:.4f}")
    line("frozen", tags)
    line("without sw061b", [t for t in tags if t.name != "sw061b"])
    for c in (5.0, 15.0, 20.0):
        line(f"cue {c:.0f} s", tags, cue=c)
    for q in (30.0, 120.0):
        line(f"stop {q:.0f} s", tags, quiet=q)
    for d in sorted({t.day for t in tags}):
        line(f"without {d}", [t for t in tags if t.day != d])


def plant(tags, roots, rng, quit):
    """Real sessions with their direction of time drawn by lot, then a wearer that gives up with
    chance `quit` after an unanswered coda. Whatever sessions really share is kept."""
    coin, out = {}, []
    for k, t in enumerate(tags):
        s, e, keep = t.start.copy(), t.end.copy(), np.ones(len(t.own), bool)
        for z in range(t.session.max() + 1):
            here = t.session == z
            if coin.setdefault(roots[k, z], rng.random() < .5):
                edge = t.start[here].min() + t.end[here].max()
                s[here], e[here] = edge - t.end[here], edge - t.start[here]
            own, other = np.flatnonzero(here & t.own), np.flatnonzero(here & ~t.own)
            for i in own[np.argsort(s[own])] if quit else ():
                lag = e[i] - s[other]
                if np.any((lag >= CUE) & (lag < PAST)) and not np.any((lag >= 0) & (lag < CUE)) \
                        and rng.random() < quit:
                    keep[own[s[own] > s[i]]] = False
                    break
        new = Tag(t.name, t.day, s[keep], e[keep], t.own[keep], t.disputed[keep], t.holes)
        new.session = t.session[keep][np.argsort(s[keep], kind="stable")]
        out.append(new)
    return out


def post_hoc(tags, roots, seen, runs=300):
    print("\nplanted    F      R      D    sd D   p(D)<=.05 and D>.083   D no larger than seen")
    for q in (0, .05, .1, .15, .2, .3):
        rng = np.random.default_rng(5)
        got = []
        for i in range(runs):
            s = score(table(plant(tags, roots, rng, q), roots)[0], 999, i)
            got.append((s["forward"], s["back"], s["diff"], s["p_turn"] <= .05 and s["diff"] > .083,
                        s["diff"] <= seen))
        got = np.array(got, float)
        g = got.mean(0)
        print(f"{q:6.0%}  {g[0]:+.3f} {g[1]:+.3f} {g[2]:+.3f} {got[:, 2].std():.3f} {g[3]:12.3f} {g[4]:20.3f}", flush=True)
    print("\nwhat the others did in the 60 s after the wearer's coda")
    n = defaultdict(int)
    for t in tags:
        rows, _ = decisions(t)
        ok = iter(rows)
        nxt = next(ok, None)
        for i in np.flatnonzero(t.own):
            hist = nxt is not None and nxt[0] == t.session[i] and np.isclose(
                nxt[-1], np.log1p(t.start[i] - t.start[t.session == t.session[i]].min()))
            if hist:
                o = t.start[~t.own]
                n[nxt[2], nxt[1], bool(np.any((o > t.end[i]) & (o <= t.end[i] + QUIET)))] += 1
                nxt = next(ok, None)
        assert nxt is None
    for un in (1, 0):
        for st in (1, 0):
            print("unanswered" if un else "answered  ", "wearer stopped" if st else "wearer went on",
                  "| others silent", n[un, st, False], "| others called", n[un, st, True])


def self_test():
    # Wearer at 100, 120, 140; another voice at 70, 95, 118, 121.5. Codas last one second.
    s = [100, 120, 140, 70, 95, 118, 121.5]
    t = Tag("x", "d", s, [x + 1 for x in s], np.array([1, 1, 1, 0, 0, 0, 0], bool),
            np.zeros(7, bool), [(-np.inf, 0.0)])
    d, _ = decisions(t)
    assert d[:, 1].tolist() == [0, 0, 1] and d[:, 2].tolist() == [0, 0, 1], d
    assert np.allclose(np.exp(d[:, 3]), [60, 19, 19]) and np.allclose(np.expm1(d[:, 6]), [1, 2, 3]), d
    # Turned round, 140 and 120 have no company ten seconds back. For 100 the last voices are
    # 122.5 and 119, the nearest 19 s away, and no wearer coda comes before it.
    m, _ = decisions(t.mirror())
    assert m[:, 1:3].tolist() == [[1, 1]] and np.isclose(np.expm1(m[0, 6]), 2), m
    back = t.mirror().mirror()
    assert np.allclose(back.start, t.start) and (back.own == t.own).all()
    assert np.allclose(decisions(back)[0], d)
    rng = np.random.default_rng(1)
    n = 600
    y = rng.integers(0, 2, (n, 1)).astype(float)
    tab = np.c_[rng.integers(0, 4, n), rng.integers(0, 40, n), rng.integers(0, 2, n), y,
                rng.integers(0, 2, n), rng.normal(size=(n, 5))]
    tab[:, 1] += 40 * tab[:, 0]
    r, _ = residuals(tab)
    a = sums(tab, r)
    for b in (0, 1):
        q = tab[:, 2] == b
        assert np.isclose(excess(tab[q, 0], tab[q, 4], r[q]), from_sums(a[:, :, b].sum(0)))
    s = score(tab, 999)
    assert np.isclose(s["check"], s["forward"]) and s["p_turn"] > .01
    x = rng.normal(size=(4000, 1))
    assert abs(fit(x, (rng.random(4000) < 1 / (1 + np.exp(-x[:, 0]))) * 1.0)(np.zeros((1, 1)))[0] - .5) < .04
    print("self-test passed")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("table", nargs="?")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--census", action="store_true")
    ap.add_argument("--simulate", action="store_true")
    ap.add_argument("--variants", action="store_true")
    ap.add_argument("--post-hoc", action="store_true")
    o = ap.parse_args()
    if o.self_test:
        self_test()
        sys.exit()
    tags, roots = load(o.table)
    if o.census:
        census(tags, roots)
        fading(tags)
    elif o.simulate:
        simulate(tags, 400)
    elif o.variants:
        variants(tags, roots)
    elif o.post_hoc:
        post_hoc(tags, roots, score(table(tags, roots)[0])["diff"])
    else:
        report(tags, roots)
