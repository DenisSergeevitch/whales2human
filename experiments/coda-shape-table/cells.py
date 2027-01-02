"""Every cell of plan.md. python3 cells.py FOLDER_OF_TABLES scores.json     (about 10 minutes, NumPy)
scores.json: for each cell and date [as it is, the same on the codas that the made-up tables use, first, second, third model] and the same five inside a type; for each group the first five;
for a date with codas of two places the same of each place alone, without the second and third model, for the check by place and year.
words.py turns it into cells.csv"""
import collections, json, sys
import numpy as np
import engine as E, tables as T

B, LEAST, DATES = 400, 6, 8
ONLY = False                                                                   # rule.py again: only duration with ratios, shares and unevenness, 3 times as fast
FIT = {}                                                                       # models two and three for the table, filter and reading at hand: {gaps: (engine.fit_ties, engine.fit_pace_and_ties)}
KEEP = None                                                                    # rule.py family: a dict here collects every draw of the controls
STEP = lambda m: [f"gap {k + 1} / gap {k}" for k in range(1, m)]
LEVELS = ["last gap / first gap", "edge gaps / inner gaps", "second half / first half"]
FIXED = LEVELS + ["share of first gap", "share of last gap", "unevenness", "unevenness of inner gaps", "longest gap / shortest gap"]
CLICKS = ["duration", "mean gap", "first gap", "last gap", "share of first gap", "share of last gap", "unevenness", "unevenness of inner gaps", "middle spread / median gap", "longest gap / shortest gap"]
LONG = ["mean gap", "first gap", "last gap", "share of first gap", "share of last gap", "last minus first share", "unevenness", "unevenness of inner gaps", "middle spread / median gap", "longest gap / shortest gap", "mean step", "last gap / gap before",
        "part of first gap", "part of last gap"]                               # the last two: note of 29 December in plan.md
ANY = ["mean step", "second half / first half", "last gap / first gap", "edge gaps / inner gaps", "last gap / gap before"]
SPREAD = {"SD of IPI": lambda a: a.std(-1), "SD / mean of IPI": lambda a: a.std(-1) / a.mean(-1), "range of IPI": lambda a: a.max(-1) - a.min(-1)}
IPI = [("clicks", "mean IPI"), ("duration", "mean IPI"), ("first gap", "mean IPI"), ("last gap", "mean IPI"), ("mean gap", "mean IPI"), ("duration", "median IPI"), ("mean gap", "median IPI"), *((x, s) for s in SPREAD for x in ("clicks", "duration")), ("duration", "last minus first IPI")]
PEAKS = {"first peak": lambda x: x["mean_pk1"], "second peak": lambda x: x["mean_pk2"], "second minus first peak": lambda x: None if None in (x["mean_pk1"], x["mean_pk2"]) else x["mean_pk2"] - x["mean_pk1"], "spread of first peak": lambda x: x["meandist_pk1"],
         "spread of second peak": lambda x: x["meandist_pk2"], "drift of first peak": lambda x: x["meandiff_pk1"], "share of other vowel": lambda x: x["mismatchpct"], "vowel": lambda x: {"a": 1.0, "i": 0.0}.get(x["vowel"])}


def fits(name, m): return m >= (E.SHAPES[name][0] if name in E.SHAPES else 1)


def part(name, G): return E.measure("share of" + name[7:], G) / G.shape[-2] if name.startswith("part of") else E.measure(name, G)


def average(a): return np.nan_to_num(a).mean(0) if len(a) else a                # a made-up table without variation has no link: 0


def tied(G, rng):
    """Made-up tables of the second and of the third model, or None where there are too few groups to fit them"""
    m = len(G); have = sorted((abs(k - m), k) for k in FIT) if m > 1 else []
    if not have or G.shape[1] < 3: return None
    two, three = FIT[have[0][1]]; return E.tied(G, B, rng, two), E.pace_and_ties(G, B, rng, three)


def fixed(G, rng):
    """One date, one number of clicks. G [gaps, codas]. {(kind, a, b): (as it is, the same, first, second, third model)}"""
    m, n = G.shape; shape = [x for x in STEP(m) + FIXED if fits(x, m)] if m > 2 else ["gap 2 / gap 1", "unevenness"]; out = {}; d = G.sum(0); M = np.stack([E.measure(x, G) for x in shape])
    raw = E.rho(d, M); Y = E.deal(G, B, rng); made = np.nan_to_num(E.rho(Y.sum(-2)[:, None], np.stack([E.measure(x, Y) for x in shape], 1))); Y = tied(G, rng) or ()
    tie = [E.link(y.sum(-2)[:, None], np.stack([E.measure(x, y) for x in shape], 1)) for y in Y] or [np.full(len(shape), np.nan)] * 2
    for x, r, a, b, c in zip(shape, raw, made.mean(0), *tie): out["rho", "duration", x] = r, r, a, b, c
    if ONLY: return out
    Y = E.deal(G, B, rng, False); gap = np.nan_to_num(E.rho(Y.sum(-2)[:, None], Y))
    for k, (r, a) in enumerate(zip(E.rho(d, G), gap.mean(0)), 1): out["rho", "duration", f"gap {k}"] = r, r, a, np.nan, np.nan
    if KEEP is not None:
        names = shape + [f"gap {k}" for k in range(1, m + 1)]; free = E.rho(E.shuffled(d[None], B, rng), np.concatenate([M, G]))
        for i, x in enumerate(names): KEEP["dealt", "duration", x] = np.concatenate([made, gap], 1)[:, i]; KEEP["free", "duration", x] = free[:, i]
        for i in range(m):
            for j in range(i): KEEP["zero", f"gap {j + 1}", f"gap {i + 1}"] = E.rho(Y[:, j], Y[:, i])
    R = E.ranks(G); C = R @ R.T; s = np.sqrt(np.diag(C))
    for i in range(m):
        for j in range(i): x = C[i, j] / s[i] / s[j] if s[i] > 0 and s[j] > 0 else np.nan; out["rho", f"gap {j + 1}", f"gap {i + 1}"] = x, x, 0.0, np.nan, np.nan
    return out | levels({m: G}, [x for x in STEP(m) + (LEVELS if m > 2 else []) if fits(x, m)], rng)


def levels(by, names, rng):
    """by: {gaps: array [gaps, codas]}. Mean over the codas, and the same with the gaps of each coda in random order"""
    out = {}; mixed = {m: np.take_along_axis(np.broadcast_to(G, (B, *G.shape)), rng.random((B, *G.shape)).argsort(1), 1) for m, G in by.items()}
    for x in names:
        q = [m for m in by if fits(x, m)]
        if sum(by[m].shape[1] for m in q) < LEAST: continue
        a = 0.0 if x not in ("edge gaps / inner gaps", "second half / first half") else float(np.concatenate([part(x, mixed[m]) for m in q], -1).mean())
        v = float(np.concatenate([part(x, by[m]) for m in q]).mean()); out["level", x, ""] = v, v, a, np.nan, np.nan
        if KEEP is not None: KEEP["zero", "level", x] = np.concatenate([part(x, mixed[m]) for m in q], -1).mean(-1)
    return out


def anylength(codas, rng, clicks=True, level=True):
    """One date (or one type of it), codas of 4 clicks or more. codas: list of gap tuples"""
    by = collections.defaultdict(list); out = {}
    for g in codas:
        if len(g) >= 3: by[len(g)].append(g)
    by = {m: np.array(v).T for m, v in sorted(by.items())}
    if level and by and not ONLY: out |= levels(by, ANY, rng)
    two = {m: G for m, G in by.items() if G.shape[1] >= 4}; Y = {m: E.deal(G, B, rng) for m, G in two.items()}; Z = {m: E.deal(G, B, rng, False) for m, G in two.items()}; W = {m: tied(G, rng) for m, G in two.items()}
    for x in LONG:
        single = x in ("first gap", "last gap", "mean gap"); q = [m for m in by if fits(x, m)]; q2 = [m for m in two if fits(x, m)]
        if (single and ONLY) or sum(by[m].shape[1] for m in q) < LEAST: continue
        f = lambda A, k: (np.concatenate([A[m].sum(-2) for m in k], -1), np.concatenate([part(x, A[m]) for m in k], -1)); r = float(E.rho(*f(by, q))); enough = sum(two[m].shape[1] for m in q2) >= LEAST
        if not enough: out["rho", "duration", x] = r, *(np.nan,) * 4; continue
        made = np.nan_to_num(E.rho(*f(Z if single else Y, q2))); out["rho", "duration", x] = r, float(E.rho(*f(two, q2))), float(made.mean()), *((np.nan, np.nan) if single or any(W[m] is None for m in q2) else (float(E.link(*f({m: W[m][j] for m in q2}, q2))) for j in (0, 1)))
        if KEEP is not None: KEEP["dealt", "duration", x] = made; KEEP["free", "duration", x] = E.rho(E.shuffled(f(by, q)[0][None], B, rng)[:, 0], f(by, q)[1])
    if clicks and len(by) > 1 and not ONLY:
        L = {m: np.log(G) for m, G in by.items()}; pace = np.concatenate([a.mean(0) for a in L.values()]); dev = np.concatenate([((a - a.mean(0)) * np.sqrt(m / (m - 1))).T.ravel() for m, a in L.items()])
        P = np.take_along_axis(np.broadcast_to(pace, (B, len(pace))), rng.random((B, len(pace))).argsort(-1), -1); D = np.take_along_axis(np.broadcast_to(dev, (B, len(dev))), rng.random((B, len(dev))).argsort(-1), -1); M = {}; i = j = 0
        for m, a in L.items(): n = a.shape[1]; M[m] = np.exp(P[:, None, i:i + n] + D[:, j:j + n * m].reshape(B, n, m).swapaxes(1, 2)); i += n; j += n * m
        for x in CLICKS:
            q = [m for m in by if fits(x, m)]
            if len(q) < 2 or sum(by[m].shape[1] for m in q) < LEAST: continue
            c = np.concatenate([np.full(by[m].shape[1], m + 1.0) for m in q]); y = np.concatenate([part(x, by[m]) for m in q]); made = E.rho(c, np.concatenate([part(x, M[m]) for m in q], -1)); v = float(E.rho(c, y)); out["rho", "clicks", x] = v, v, float(np.nan_to_num(made).mean()), np.nan, np.nan
            if KEEP is not None: KEEP["dealt", "clicks", x] = made; KEEP["free", "clicks", x] = E.rho(E.shuffled(c[None], B, rng)[:, 0], y)
    return out


def plain(c, name):
    if name == "clicks": return len(c.gaps) + 1.0
    if name == "duration": return sum(c.gaps)
    if name == "mean gap": return sum(c.gaps) / len(c.gaps)
    if name in ("first gap", "last gap"): return c.gaps[0 if name[0] == "f" else -1]
    if name == "second gap": return c.gaps[1]
    if name == "type 1+1+3 against 5R1": return {"1+1+3": 1.0, "5R1": 0.0}.get(c.type)
    if name == "label of the wearer": return c.more["focal"] if c.more["focal"] in (0, 1) else None
    if name in PEAKS: return PEAKS[name](c.more)
    v = c.more["ipi"]
    if name == "mean IPI": return sum(v) / len(v) if v else None
    if name == "median IPI": return float(np.median(v)) if v else None
    if len(v) < 3: return None
    return {"last minus first IPI": lambda: v[-1] - v[0], "ln last / first IPI": lambda: float(np.log(v[-1] / v[0]))}[name]() if name not in SPREAD else float(SPREAD[name](np.array(v)))


def pairs(codas, todo, rng):
    """Measures from other columns. No common part, so made-up codas give 0, but for the spread of pulses, measured on more or fewer clicks"""
    out = {}
    for a, b in todo:
        v = [(x, y, c) for c in codas if (x := plain(c, a)) is not None and (y := plain(c, b)) is not None] if b else [(x, 0, c) for c in codas if (x := plain(c, a)) is not None]
        if len(v) < LEAST: continue
        x, y = np.array([q[:2] for q in v], float).T
        if not b: out["level", a, ""] = float(x.mean()), float(x.mean()), 0.0, np.nan, np.nan; continue
        if set(x) <= {0.0, 1.0} and min((x == 0).sum(), (x == 1).sum()) < 3: continue
        z = 0.0
        if b in SPREAD:
            P = [np.array(c.more["ipi"]) for *_, c in v]; o = np.argsort([len(p) for p in P], kind="stable"); dev = np.concatenate([(P[i] - P[i].mean()) * np.sqrt(len(P[i]) / (len(P[i]) - 1)) for i in o]); D = np.take_along_axis(np.broadcast_to(dev, (B, len(dev))), rng.random((B, len(dev))).argsort(-1), -1)
            Y = np.empty((B, len(P))); j = 0
            for i in o: n = len(P[i]); Y[:, i] = SPREAD[b](D[:, j:j + n] + P[i].mean()); j += n
            z = float(E.link(x, Y))
        v = float(E.rho(x, y)); out["rho", a, b] = v, v, z, np.nan, np.nan
        if KEEP is not None: KEEP["zero", a, b] = E.rho(E.shuffled(x[None], B, rng)[:, 0], y)
    return out


def score(rows, filt, todo, rng):
    """All cells of one table and filter for a list of codas of one date"""
    if filt == "4+ clicks": return anylength([c.gaps for c in rows], rng)
    if filt == "all": return pairs(rows, todo, rng)
    return fixed(np.array([c.gaps for c in rows]).T, rng)


def inside(rows, filt, todo, rng):
    """The same five numbers, mean over the types of the date with 6 codas or more"""
    by = collections.defaultdict(list); S = collections.defaultdict(list)
    for c in rows:
        if c.type: by[c.type].append(c)
    for v in by.values():
        if len(v) < LEAST: continue
        r = anylength([c.gaps for c in v], rng, clicks=False) if filt == "4+ clicks" else score(v, filt, [t for t in todo if t[0] not in ("type 1+1+3 against 5R1", "clicks")], rng)
        for k, x in r.items():
            if not np.isnan(x[:3]).any(): S[k].append(x)
    return {k: tuple(np.mean(v, 0)) for k, v in S.items()}


def filters(table, rows):
    """[(filter, codas, pairs of other columns)]"""
    out = [(f"{n} clicks", [c for c in rows if len(c.gaps) == n - 1], []) for n in range(3, 11)]
    if table == "S01": out += [(t, [c for c in rows if c.type == t and len(c.gaps) == 4], []) for t in ("1+1+3", "5R1")] + [("all", [c for c in rows if len(c.gaps) == 4], [("type 1+1+3 against 5R1", "duration")])]
    out.append(("4+ clicks", [c for c in rows if len(c.gaps) >= 3], []))
    if table == "S19A": out.append(("all", rows, IPI + [("label of the wearer", x) for x in ("duration", "clicks", "mean gap")] + [("ln last / first IPI", "")]))
    if table == "S03": out.append(("all", rows, [(x, p) for p in PEAKS if p != "vowel" for x in ("clicks", "duration", "first gap", "second gap", "last gap", "mean gap")] + [("first peak", "second peak")] + [("vowel", x) for x in ("duration", "clicks", "first gap", "mean gap", "spread of first peak")]))
    return out


def fits_for(sel, rng, typed):
    """{gaps: models two and three} from the groups with 6 codas or more: a date, or a date and type"""
    by = collections.defaultdict(lambda: collections.defaultdict(list))
    for c in sel:
        if not typed or c.type: by[len(c.gaps)][c.date, c.type if typed else 0].append(c.gaps)
    q = {m: [np.array(v).T for v in g.values() if len(v) >= LEAST] for m, g in by.items()}; return {m: (E.fit_ties(v, rng), E.fit_pace_and_ties(v)) for m, v in sorted(q.items()) if len(v) >= DATES and m > 1}


def site(c, table):
    """The place of a coda for the check by place and year: island or region (S02), basin (S782M). The other tables have one place"""
    return c.more.get("loc", "") if table == "S02" else c.place if table == "S782M" else ""


def apart(v, table, filt, todo, typed):
    """{"place year": {cell: ten numbers}} for one of the dates with codas of several places, each place scored by itself if it has 6 codas or more. Only the first model, the
    check needs no other. The draws have a seed of their own, so the order of the rows does not matter and all other numbers stay as they are"""
    global FIT
    out = {}; FIT = {}
    for s in sorted({site(c, table) for c in v}):
        w = sorted((c for c in v if site(c, table) == s), key=lambda c: c.line)
        if len(w) < LEAST: continue
        rng = np.random.default_rng([20261229, *map(ord, f"{table} {filt} {v[0].date} {s}")]); r = score(w, filt, todo, rng); t = inside(w, filt, todo, rng) if typed else {}
        out[f"{s} {v[0].date[:4]}"] = {k: [*x, *t.get(k, (np.nan,) * 5)] for k, x in r.items() if not np.isnan(x[0])}
    return out


def run(table, rows, rng, groups=True, types=True, fits=None, more=True):
    """{cell: {"d": {date: [r, r2, a, b, c, and the same inside a type]}, "g": {group: {date: [r, r2, a, b, c]}}, "b": {place and year: {date: as d}}}}, b only for dates with several places. fits: a dict that collects the models. more=False: only the first model"""
    global FIT
    out = {}; empty = (np.nan,) * 5; several = collections.defaultdict(set)
    for c in rows: several[c.date].add(site(c, table))
    for filt, sel, todo in filters(table, rows):
        by = collections.defaultdict(list); within = types and table != "S03" and filt not in ("1+1+3", "5R1") and filt != "all"
        for c in sel: by[c.date].append(c)
        ties = fits_for(sel, rng, False) if more and filt != "all" else {}; tight = fits_for(sel, rng, True) if more and within else {}
        if fits is not None: fits[f"{table} | {filt}"] = {"date": ties, "type": tight}
        for d, v in sorted(by.items()):
            if len(v) < LEAST: continue
            FIT = ties; r = score(v, filt, todo, rng); FIT = tight; t = inside(v, filt, todo, rng) if types and table != "S03" and filt not in ("1+1+3", "5R1") else {}
            for k, x in r.items():
                if not np.isnan(x[0]): out.setdefault((table, filt, *k), {"d": {}, "g": {}})["d"][d] = [*x, *t.get(k, empty)]
            if groups and len(several[d]) > 1:
                for b, x in apart(v, table, filt, todo, types and filt not in ("1+1+3", "5R1")).items():
                    for k, y in x.items(): out.setdefault((table, filt, *k), {"d": {}, "g": {}}).setdefault("b", {}).setdefault(b, {})[d] = y
            if groups and v[0].place:
                q = collections.defaultdict(list); FIT = ties
                for c in v: q[c.place].append(c)
                for g, w in q.items():
                    if g in ("", "UNK", "ZZZ") or len(w) < LEAST: continue
                    for k, x in (r if len(w) == len(v) else score(w, filt, todo, rng)).items():
                        if not np.isnan(x[:3]).any(): out.setdefault((table, filt, *k), {"d": {}, "g": {}})["g"].setdefault(g, {})[d] = list(x)
    return {k: v for k, v in out.items() if len(v["d"]) >= DATES}


if __name__ == "__main__":
    import time, warnings; warnings.simplefilter("ignore"); out = {}; block = {}; seen = {}
    want = sys.argv[3].split(",") if len(sys.argv) > 3 else list(T.FILES)                              # so that two processes can share the tables
    for table in want:
        rows = T.load(table, sys.argv[1]); late = {c.date for c in rows if c.more.get("coarse")}; place = collections.defaultdict(set)
        for c in rows: place[c.date].add(site(c, table))
        block[table] = {d: f"{min(s)} {d[:4]}" if len(s) == 1 else None for d, s in place.items()}      # None: several places, scored apart
        sets = [(table, [c for c in rows if c.date not in late])] + ([(table + " with the coarse days", rows), (table + " without the coarse rows", [c for c in rows if not c.more["coarse"]])] if table == "S02" else [])
        for name, sel in sets:
            t0 = time.time(); r = run(table, sel, np.random.default_rng([20261229, sum(map(ord, name))]), groups=name == table, fits=seen if name == table else None, more=name == table); print(name, len(sel), "codas", len({c.date for c in sel}), "dates", len(r), "cells", round(time.time() - t0), "s", flush=True)
            for k, v in r.items(): out[" | ".join((name, *k[1:]))] = v
    json.dump({"cells": out, "blocks": block, "ties": {k: {w: {m + 1: {x: [round(float(z), 3) for z in np.atleast_1d(y)] for f in two for x, y in f.items()} for m, two in q.items()} for w, q in v.items()} for k, v in seen.items()}}, open(sys.argv[2], "w"), default=float)
