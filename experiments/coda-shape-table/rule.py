"""What can the rule of the studies see, and what can ours? python3 rule.py FOLDER power|types|family|again CUT     (NumPy)

  power    codas of the real tables dealt by the first model, then gap 3 / gap 2 tilted with the pace until its mean correlation with duration has risen by a known amount
  types    the same for reading 3, planted inside every type
  family   1,000 tables in which nothing is there: in how many does anything in the whole family pass?
  again    tables dealt by the first model (one pace) and by the third (one pace and tied neighbours), read from the start by both (two more numbers: up to which table, from which)
CUT is the largest p that a single test may have to pass: .05 / size of the family"""
import collections, math, sys, warnings
import numpy as np
import cells as C, engine as E, tables as T

warnings.simplefilter("ignore")
GUARDS = {"S02": lambda c: (20, c.more.get("loc"), c.place == "REG", c.place == "SH"), "S01": lambda c: (20, c.place, c.more["year"] <= 2014, c.more["year"] >= 2015), "S782M": lambda c: (15, c.place, c.place == "BAL", c.place == "HEL")}


def load(table, folder): rows = T.load(table, folder); late = {c.date for c in rows if c.more.get("coarse")}; return [c for c in rows if c.date not in late]


def layout(rows, table):
    """The sets of codas whose scores the rule needs: {date: codas}, and for each guard the sets it averages"""
    by = collections.defaultdict(list); [by[c.date].append(c) for c in rows]; sets = {}; use = {g: collections.defaultdict(list) for g in ("P1", "G1", "G2", "G3", "G4")}; days = [d for d in sorted(by) if len(by[d]) >= 6]
    def put(d, i): return sets.setdefault((d, tuple(i)), len(sets))
    for d in days:
        v = by[d]; q = [GUARDS[table](c) for c in v]; k = put(d, range(len(v))); use["P1"][d].append(k)
        if len(v) >= q[0][0]: use["G1"][d].append(k)
        for u in sorted({x[1] for x in q if x[1]}):
            i = [j for j, x in enumerate(q) if x[1] == u]
            if len(i) >= 6: use["G2"][u if table != "S782M" else (u, d)].append(put(d, i))
        for g, a in (("G3", 2), ("G4", 3)):
            i = [j for j, x in enumerate(q) if x[a]]
            if len(i) >= 6: use[g][d].append(put(d, i))
    return {d: by[d] for d in days}, list(sets), use


def tilt(G, b, skip=None):
    p = np.log(G).mean(0); z = (p - p.mean()) / (p.std() or 1); z = z if skip is None else z * ~skip; G = G.copy(); G[1] *= np.exp(-b * z / 2); G[2] *= np.exp(b * z / 2); return G


def link(G): return float(E.rho(G.sum(0), G[2] / G[1]))


def made(G, rng, B=30): Y = E.deal(G, B, rng); return float(E.link(Y.sum(1), Y[:, 2] / Y[:, 1]))


def below(v, limit, slack=0.0):
    """Is p <= limit? The exact p is worked out only where Student's t leaves it open"""
    v = np.asarray(v, float); t = (abs(v.mean()) - slack) / (v.std(ddof=1) / math.sqrt(len(v)) + 1e-12); low, high = (1.8, 4.5) if limit == .01 else (3, 1e9)
    return False if len(v) > 13 and t < low else True if len(v) > 20 and t > high else (E.beyond(v, slack) if slack else E.signflip(v)) <= limit


def power(folder, cut, worlds=200):
    print(f"Our test asks for p <= {cut:.2g}. Columns: how often of {worlds} tables 'supported' by main test and four guards; there as it is; there beyond a common pace")
    for table, n, note in (("S02", 5, ""), ("S02", 8, ""), ("S01", 5, ""), ("S01", 6, ""), ("S782M", 4, ""), ("S782M", 6, ""), ("S02", 5, "absent in SH")):
        rng = np.random.default_rng([20261229, n, len(note)]); rows = [c for c in load(table, folder) if len(c.gaps) == n - 1]; by, sets, use = layout(rows, table)
        X = {d: np.array([c.gaps for c in v]).T for d, v in by.items()}; skip = {d: np.array([c.place == "SH" for c in v]) if note else None for d, v in by.items()}; base = [{d: E.deal(G, 1, rng)[0] for d, G in X.items()} for _ in range(12)]
        mean = lambda b: np.nanmean([[link(tilt(G, b, skip[d])) for d, G in W.items()] for W in base]); zero = mean(0.0)
        print(f"{table}, {n} clicks{', ' + note if note else ''}: {len(by)} dates; units in the guards", [len(use[g]) for g in ("G1", "G2", "G3", "G4")], f"; correlation with nothing there {zero:+.3f}", flush=True)
        for want in ((0, .05, .1, .2, .3, .4) if not note else (.2, .3)):
            lo, hi = 0.0, 0.5                                             # further on the tilt turns the link round
            for _ in range(12 if want else 0): mid = (lo + hi) / 2; lo, hi = (mid, hi) if mean(mid) - zero < want else (lo, mid)
            hit = np.zeros(3)
            for _ in range(worlds):
                W = {d: tilt(E.deal(G, 1, rng)[0], lo, skip[d]) for d, G in X.items()}; r = [link(W[d][:, list(i)]) for d, i in sets]; ok = True; m = None
                for g, U in use.items():
                    v = np.array([np.mean([r[k] for k in q if r[k] == r[k]] or [np.nan]) for q in U.values()]); v = v[~np.isnan(v)]; m = np.mean(v) if m is None else m
                    if len(v) < 6 or np.mean(v) * m <= 0 or not below(v, .01): ok = False; break
                raw = np.array([link(G) for G in W.values()]); one = np.array([made(G, rng) for G in W.values()]); q = ~np.isnan(raw); raw, one = raw[q], one[q]; hit += [ok, below(raw, cut), below(raw - one, cut, .05)]
            print(f"   risen by {want:4.2f}: rule {hit[0] / worlds:5.1%}   ours, as it is {hit[1] / worlds:5.1%}   ours, beyond a common pace {hit[2] / worlds:5.1%}", flush=True)


def types(folder, cut, worlds=100):
    """Added after the first cells were seen: how well does reading 3 see a link that is planted inside every type?"""
    print(f"Planted inside every type with 6 codas or more. {worlds} tables, p <= {cut:.2g}")
    for table, n in (("S02", 5), ("S02", 8), ("S01", 5), ("S782M", 4)):
        rng = np.random.default_rng([20261229, n, 3]); by = collections.defaultdict(lambda: collections.defaultdict(list))
        for c in load(table, folder):
            if len(c.gaps) == n - 1 and c.type: by[c.date][c.type].append(c.gaps)
        D = [q for v in by.values() if (q := [np.array(g).T for g in v.values() if len(g) >= 6])]; base = [[[E.deal(G, 1, rng)[0] for G in q] for q in D] for _ in range(12)]
        mean = lambda b: np.nanmean([[np.nanmean([link(tilt(G, b)) for G in q]) for q in W] for W in base]); zero = mean(0.0); out = []
        for want in (.2, .3, .4):
            lo, hi, hit = 0.0, 0.5, 0
            for _ in range(12): mid = (lo + hi) / 2; lo, hi = (mid, hi) if mean(mid) - zero < want else (lo, mid)
            for _ in range(worlds):
                d = []
                for q in D:
                    z = []
                    for G in q: X = tilt(E.deal(G, 1, rng)[0], lo); z.append(link(X) - made(X, rng))
                    if not np.isnan(np.nanmean(z)): d.append(np.nanmean(z))
                hit += below(d, cut, .05)
            out.append(f"+{want:.1f}: {hit / worlds:.0%}")
        print(f"{table}, {n} clicks, {len(D)} dates:", "   ".join(out), flush=True)


def family(folder, cut, worlds=1000):
    """Draws of the controls take the place of the real codas. The mean of the other draws is the control"""
    C.B = worlds; C.FIT = {}; hits = np.zeros((3, worlds), int); tests = 0
    def take(M, slack):                                                            # M [dates, worlds]
        nonlocal tests
        if len(M) < 8: return None
        t = M.mean(0) - np.copysign(slack, M.mean(0)) * (np.abs(M.mean(0)) > slack); t[np.abs(M.mean(0)) <= slack] = 0; big = np.flatnonzero(np.abs(t) / (M.std(0, ddof=1) / math.sqrt(len(M))) > 3); tests += 1
        return [i for i in big if E.beyond(M[:, i], slack) <= cut]
    for table in T.FILES:
        if table == "S19A": continue
        rows = load(table, folder); rng = np.random.default_rng([20261229, len(rows)])
        for filt, sel, todo in C.filters(table, rows):
            by = collections.defaultdict(list); [by[c.date].append(c) for c in sel]; D = collections.defaultdict(list)
            for d, v in by.items():
                if len(v) < 6: continue
                C.KEEP = {}; C.score(v, filt, todo, rng)
                for k, x in C.KEEP.items(): D[k].append(x)
                S = collections.defaultdict(list)
                if table != "S03" and filt not in ("1+1+3", "5R1"):
                    q = collections.defaultdict(list); [q[c.type].append(c) for c in v if c.type]
                    for w in q.values():
                        if len(w) < 6: continue
                        C.KEEP = {}
                        C.anylength([c.gaps for c in w], rng, clicks=False) if filt == "4+ clicks" else C.score(w, filt, [t for t in todo if t[0] not in ("type 1+1+3 against 5R1", "clicks")], rng)
                        for k, x in C.KEEP.items():
                            if k[0] != "free": S[k].append(x)
                for k, x in S.items(): D["type", *k].append(np.mean(x, 0))
            for k, L in D.items():
                M = np.nan_to_num(np.array(L)); j = 2 if k[0] == "type" else 0 if k[0] == "free" else 1; kk = k[1:] if k[0] == "type" else k
                h = take(M - (M.sum(1, keepdims=True) - M) / (M.shape[1] - 1), 0.05 if kk[0] == "dealt" else 0)
                if h: hits[j, h] += 1
            print(table, filt, tests, "tests so far; tables with anything:", int((hits.sum(0) > 0).sum()), flush=True)
    C.KEEP = None; print(f"{tests} tests, p <= {cut:.2g}. Of {worlds} tables without any relation, anything passes in {(hits.sum(0) > 0).mean():.1%}; as it is {(hits[0] > 0).mean():.1%}, reading 2 {(hits[1] > 0).mean():.1%}, in a type {(hits[2] > 0).mean():.1%}")


def again(folder, cut, worlds=20, first=0):
    """Is anything found where only one pace, or only tied neighbours, are at work? Duration with ratios, shares and unevenness, S01, S02, S782M"""
    C.B = 40; C.ONLY = True; done = collections.defaultdict(list); off = collections.defaultdict(lambda: collections.defaultdict(list))
    base = {table: load(table, folder) for table in ("S01", "S02", "S782M")}
    for w in range(first, worlds):
        for how in ("one pace", "one pace and tied neighbours"):
            for typed in (False, True):
                rng = np.random.default_rng([20261229, 7, w, typed, len(how)]); n = np.zeros(2, int)
                for table, rows in base.items():
                    by = collections.defaultdict(list); new = []; fit = C.fits_for(rows, rng, typed)
                    for c in rows: by[c.date, len(c.gaps), c.type if typed else 0].append(c)
                    for v in by.values():
                        G = np.array([c.gaps for c in v]).T; C.B = 1; C.FIT = fit; Y = (E.deal(G, 1, rng) if how == "one pace" else (C.tied(G, rng) or (None, None))[1]) if len(v) >= 3 else None; new += v if Y is None else [c._replace(gaps=tuple(map(float, g))) for c, g in zip(v, Y[0].T)]
                    C.B = 40; new = [c for c in new if c.type] if typed else new
                    for k, v in C.run(table, new, rng, groups=False, types=typed).items():
                        A = np.array(list(v["d"].values())); o = 5 * typed
                        for j in (0, 1):
                            x = A[:, o + 1] - A[:, o + 2 + 2 * j]; x = x[~np.isnan(x)]
                            if len(x) >= 8: n[j] += below(x, cut, .05)
                            if len(x) >= 20: off[how, typed, j][k].append(x.mean())
                done[how, typed].append(n); print(w, how, "in a type" if typed else "whole dates", "found by the first model", n[0], "by the third", n[1], flush=True)
    for (how, typed), v in done.items():
        v = np.array(v); print(f"{how}, {'in a type' if typed else 'whole dates'}, {len(v)} tables: finds per table first model {v[:, 0].mean():.2f}, third {v[:, 1].mean():.2f}; tables with any {(v[:, 0] > 0).sum()} and {(v[:, 1] > 0).sum()}")
    for (how, typed, j), m in off.items(): e = {k: float(np.mean(v)) for k, v in m.items()}; far = max(e, key=lambda k: abs(e[k])); print(f"error of the {('first', 'third')[j]} model, {how}, {'in a type' if typed else 'whole dates'}: {len(e)} cells with 20 dates or more, 95% within {np.quantile(np.abs(list(e.values())), .95):.3f}, furthest {e[far]:+.3f} {' | '.join(far)}")


if __name__ == "__main__": {"power": power, "types": types, "family": family, "again": again}[sys.argv[2]](sys.argv[1], float(sys.argv[3]), *map(int, sys.argv[4:]))
