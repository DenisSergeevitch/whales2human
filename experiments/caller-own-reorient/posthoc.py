"""POST HOC calculations for caller-own-reorient, written on 26 December 2026 after the
later-date result and after a second agent's review of the branch. They have no vote:
plan.md's rules, score.py, dev.txt and held.txt are unchanged and so is the verdict.

  A  The rule "drop the first 600 s after tag-on" was taken from a known later-date
     result (tag 115b in T-1938). The same analysis with 300, 120 and 0 s dropped.
  B  Own codas credited to both wearers of a tag pair (rule of duplicate_calls in
     experiments/w02_companions.py): counts, and the scores without them.
  C  The future placebo: per date, on development dates, and against the rotation null.
  D  What could this design have seen? Turns planted at rotated, effect-free own codas,
     then the plan's whole pass rule. And the upper limit on an average extra turn.
  E  Counts the result page quotes that score.py and check.py do not print.

Points, frames, models and the rotation scheme are those of score.py (imported).

About three minutes.

    python3 -I experiments/caller-own-reorient/posthoc.py --retag RETAG.csv --tags S06_DIR --out experiments/caller-own-reorient/posthoc.txt
"""
import argparse
import csv
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as m  # noqa: E402

DRAWS, WORLDS, INNER = 999, 400, 199
T1938 = ("2015-04-01", "2015-04-10", "2016-04-24", "2016-05-13")  # the later dates T-1938 scored
PLANT = (0.0, 1.3, 3.0, 5.0, 8.0, 12.0)
IA, IH, IO = (m.FEATS.index(k) for k in ("activity", "heard5", "ownhist"))
ALL = {**m.DEV, **m.HELD}


def windows(arr, t, lo, hi):
    """number of events of arr in (t + lo, t + hi] for every t"""
    return np.searchsorted(arr, t + hi, "right") - np.searchsorted(arr, t + lo, "right")


class Cover:
    """covered time of one tag, as in score.shifted_own, for fast circular shifts"""

    def __init__(self, segs):
        merged = []
        for a, b in sorted(segs):
            if merged and a <= merged[-1][1]:
                merged[-1][1] = max(merged[-1][1], b)
            else:
                merged.append([a, b])
        self.a = np.array([x[0] for x in merged])
        self.cum = np.concatenate([[0], np.cumsum([b - a for a, b in merged])])

    def shift(self, own, rng):
        # a coda at the very start of a covered stretch is not in (start, end]; score.py leaves it out
        j = np.searchsorted(self.a, own, "left") - 1
        own, j = own[j >= 0], j[j >= 0]
        off = own - self.a[j]
        ok = off <= np.diff(self.cum)[j]
        pos = (self.cum[j] + off)[ok] + rng.uniform(0, self.cum[-1])
        pos %= self.cum[-1]
        k = np.clip(np.searchsorted(self.cum, pos, "right") - 1, 0, len(self.a) - 1)
        return np.sort(self.a[k] + pos - self.cum[k])


class Data:
    """points of one split as arrays"""

    def __init__(self, pts, own, cover):
        self.pts, self.own = pts, own
        self.cover = {t: Cover(c) for t, c in cover.items()}
        self.X = m.mat(pts, m.FEATS)
        self.y = np.array([p["y"] for p in pts])
        self.t = np.array([p["t"] for p in pts])
        self.tag = np.array([p["tag"] for p in pts])
        self.nh = np.array([p["nheard60"] for p in pts])
        self.date = np.array([p["date"] for p in pts])
        self.dates = sorted(set(self.date))
        self.masks = [self.date == d for d in self.dates]
        self.idx = {t: np.flatnonzero(self.tag == t) for t in own if (self.tag == t).any()}

    def rotated(self, own, rng):
        """rival columns, C1 and F1 after a circular shift of every tag's own codas; also the codas"""
        new = {t: self.cover[t].shift(own[t], rng) for t in own}
        return (*self.columns(new), new)

    def columns(self, own):
        X, c, f = self.X.copy(), np.zeros(len(self.y)), np.zeros(len(self.y))
        for t, i in self.idx.items():
            u, o = self.t[i], own[t]
            X[i, IO] = windows(o, u, -m.GAP, -m.CUE)
            X[i, IA] = self.nh[i] + windows(o, u, -m.GAP, 0)
            c[i] = windows(o, u, -m.CUE, 0) > 0
            f[i] = windows(o, u, *m.PLACEBO) > 0
        return X, c, f


def scores(D, y, X, c, rival, full, need=5):
    """{date: (gain, contrast)}; the same arithmetic as score.date_scores"""
    er = y - m.predict(rival, X)
    ec = y - m.predict(full, np.column_stack([X, c]))
    out = {}
    for d, s in zip(D.dates, D.masks):
        k = c[s] > 0
        if k.sum() < need:
            continue
        a = er[s]
        out[d] = (float((a ** 2).mean() - (ec[s] ** 2).mean()),
                  float(a[k].mean() - a[~k].mean()) if k.any() and not k.all() else float("nan"))
    return out


def mean(sc, i=0):
    return float(np.nanmean([v[i] for v in sc.values()])) if sc else float("nan")


def upper(null, v):
    return (1 + int(np.sum(np.asarray(null) >= v))) / (1 + len(null))


def lower(null, v):
    return (1 + int(np.sum(np.asarray(null) <= v))) / (1 + len(null))


def load(args, first, tags, recs, disputed=None):
    """points of the given tags with the first `first` seconds dropped; disputed own codas count as heard"""
    m.T0 = float(first)
    codas = recs["codas"]
    pts, own, cover, skipped = [], {}, {}, Counter()
    for tag in sorted(tags):
        cs = codas[tag]
        if disputed:
            bad = disputed.get(tag, set())
            cs = [(c[0], 0 if c[0] in bad else c[1], *c[2:]) for c in cs]
        p, o, cv = m.build(tag, ALL[tag], cs, recs["prh"][tag], skipped)
        pts += p
        own[tag], cover[tag] = o, cv
    m.T0 = 600.0
    return Data(pts, own, cover)


def models(D, cue="C1"):
    return m.fit(D.pts, m.FEATS), m.fit(D.pts, m.FEATS + [cue])


def null(D, rival, full, seed=m.SEED, draws=DRAWS):
    rng, out = np.random.default_rng(seed), []
    for _ in range(draws):
        X, c, _, _ = D.rotated(D.own, rng)
        s = scores(D, D.y, X, c, rival, full)
        if s:
            out.append((mean(s), mean(s, 1)))
    return np.array(out)


def c1(D):
    return np.array([p["C1"] for p in D.pts], float)


def report(log, label, dv, lt, detail=False):
    """development choice, later gain, contrast and the rule, for one variant"""
    dev = {}
    for cue in ("C1", "C3"):
        r = m.lodo(dv.pts, cue)
        dev[cue] = (m.summary(r)[0], m.summary(r)[2], len(r))
    best = max(dev, key=lambda k: dev[k][0])
    pick = best if dev[best][0] > 0 else "C1"
    rival, full = models(dv)
    c = c1(lt)
    sc = scores(lt, lt.y, lt.X, c, rival, full)
    n = null(lt, rival, full)
    g, k = mean(sc), mean(sc, 1)
    pos = sum(v[0] > 0 for v in sc.values())
    pg, pk = upper(n[:, 0], g), upper(n[:, 1], k)
    f = np.array([p["F1"] for p in lt.pts], float)
    pl = scores(lt, lt.y, lt.X, f, rival, m.fit(dv.pts, m.FEATS + ["F1"]), need=0)
    pg1 = float(np.mean([pl[d][0] for d in sc]))
    four = [len(sc) >= 3, g > 0 and pos >= math.ceil(2 * len(sc) / 3), pg <= .05, k > 0 and pk <= .05]
    rule = ("INCONCLUSIVE (too few dates)" if len(sc) < 3 else "HELD" if all(four) and pg1 < g / 2
            else "NOT HELD" if g <= 0 or pg > .20 else "INCONCLUSIVE")
    log(f"  {label}")
    log(f"    development: {len(dv.y)} points, {int(c1(dv).sum())} with C1; "
        + "; ".join(f"{q} {v[0]:+.3f} deg^2 ({v[1]}/{v[2]} dates)" for q, v in dev.items())
        + f"; the plan's choice would be {pick}")
    log(f"    later, C1: {len(lt.y)} points, {int(c.sum())} with C1; gain {g:+.3f} deg^2 on {pos}/{len(sc)} dates, p {pg:.3f}; "
        f"contrast {k:+.2f} deg, p {pk:.3f}; placebo {pg1:+.3f}; the plan's rule would print {rule}")
    if detail:
        for d, v in sc.items():
            s = lt.date == d
            log(f"      {d}: gain {v[0]:+.3f}, contrast {v[1]:+.2f}, points {int(s.sum())}, cue {int(c[s].sum())}")
    return sc, n


def double_credits(path, log):
    """duplicate_calls of w02_companions.py on own (Focal = 1) codas: two tags of one date, same click count,
    first four gaps within 1 ms, clock offset within 1 s of that of at least one other such pair"""
    rows = defaultdict(list)
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh):
            if r["Tag"] in ALL:
                rows[r["Tag"]].append((float(r["TsTo"]), r["Focal"] in ("1", "1.0"), r["nClicks"],
                                       [float(r[f"ICI{k}"]) for k in range(1, 5)], r["REC"]))
    out, offsets = defaultdict(set), {}
    tags = sorted(ALL)
    for i, a in enumerate(tags):
        for b in tags[i + 1:]:
            if a[:5] != b[:5]:
                continue

            def match(own):
                return [(x[0] - z[0], x[0], z[0]) for x in rows[a] for z in rows[b]
                        if (x[1] and z[1] or not own) and x[2] == z[2]
                        and all(abs(u - v) < .001 for u, v in zip(x[3], z[3]))]
            keep = {}
            for own in (True, False):
                ps = match(own)
                keep[own] = [p for p in ps if sum(abs(p[0] - q[0]) < 1.0 for q in ps) >= 2]
            for _, ta, tb in keep[True]:
                out[a].add(ta)
                out[b].add(tb)
            if keep[False]:
                offsets[a, b] = float(np.median([p[0] for p in keep[False]]))
            if keep[True]:
                log(f"  {a}/{b}: {len(keep[True])} pairs of own codas, offset {np.median([p[0] for p in keep[True]]):.1f} s; "
                    f"own codas {sum(r[1] for r in rows[a])} and {sum(r[1] for r in rows[b])}")
    log(f"  own codas credited to both wearers: {sum(len(v) for v in out.values())}")
    return out, offsets, rows


def touched(D, bad, lo, hi):
    return np.array([any(p["t"] + lo < x <= p["t"] + hi for x in bad.get(p["tag"], ())) for p in D.pts])


def without(D, drop):
    keep = [p for p, d in zip(D.pts, drop) if not d]
    E = Data(keep, D.own, {})
    E.cover = D.cover
    return E


def detect(log, dv, lt, label):
    """planted turns: every world rotates the own codas once (no link left), adds a fixed turn to the
    outcome of its cue points and applies the plan's five conditions with INNER further rotations"""
    rival, full = models(dv)
    plac = m.fit(dv.pts, m.FEATS + ["F1"])
    rng = np.random.default_rng(m.SEED + 1)
    tally = {d: Counter() for d in PLANT}
    gains = {d: [] for d in PLANT}
    for _ in range(WORLDS):
        X, c, f, own = lt.rotated(lt.own, rng)
        rot = [lt.rotated(own, rng)[:2] for _ in range(INNER)]
        for d in PLANT:
            y = lt.y + d * c
            sc = scores(lt, y, X, c, rival, full)
            if len(sc) < 3:
                tally[d]["INCONCLUSIVE"] += 1
                continue
            g, k, pos = mean(sc), mean(sc, 1), sum(v[0] > 0 for v in sc.values())
            gains[d].append(g)
            n = np.array([(mean(s), mean(s, 1)) for s in (scores(lt, y, a, b, rival, full) for a, b in rot) if s])
            pg, pk = upper(n[:, 0], g), upper(n[:, 1], k)
            pl = scores(lt, y, X, f, rival, plac, need=0)
            pg1 = float(np.mean([pl[q][0] for q in sc]))
            four = g > 0 and pos >= math.ceil(2 * len(sc) / 3) and pg <= .05 and k > 0 and pk <= .05
            tally[d]["first four"] += four
            tally[d]["HELD" if four and pg1 < g / 2 else "NOT HELD" if g <= 0 or pg > .20 else "INCONCLUSIVE"] += 1
    log(f"  {label}: {WORLDS} made-up worlds, {INNER} rotations each")
    for d in PLANT:
        q = tally[d]
        log(f"    planted {d:4.1f} deg: mean gain {np.mean(gains[d]):+.2f}, gain at or below 0 in {np.mean(np.array(gains[d]) <= 0):.0%}; conditions 1-4 met {q['first four'] / WORLDS:.0%}; "
            f"HELD {q['HELD'] / WORLDS:.0%}, INCONCLUSIVE {q['INCONCLUSIVE'] / WORLDS:.0%}, NOT HELD {q['NOT HELD'] / WORLDS:.0%}")


def limit(log, dv, lt, label):
    """largest average extra turn at cue points not rejected at one-sided 5%: take it off the outcome of
    the real cue points and ask whether the contrast left is still within the rotation null"""
    rival, full = models(dv)
    c, rng = c1(lt), np.random.default_rng(m.SEED + 2)
    rot = [lt.rotated(lt.own, rng)[:2] for _ in range(DRAWS)]
    last = None
    for d in np.arange(0, 15.01, .25):
        y = lt.y - d * c
        k = mean(scores(lt, y, lt.X, c, rival, full), 1)
        n = [mean(s, 1) for s in (scores(lt, y, a, b, rival, full) for a, b in rot) if s]
        if d == 0:
            low = lower(n, k)
        if lower(n, k) <= .05:
            break
        last = d
    log(f"  {label}: a contrast this low or lower comes in a share {low:.3f} of rotations; an average extra turn of " + ("0 deg or more" if last is None else f"more than {last:.2f} deg")
        + " is rejected at one-sided 5% (steps of 0.25 deg)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--retag", required=True)
    ap.add_argument("--tags", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    lines = []

    def log(s):
        print(s, flush=True)
        lines.append(s)

    codas, _ = m.load_retag(args.retag, ALL)
    recs = {"codas": codas, "prh": {t: m.load_prh(m.prh_path(args.tags, t)) for t in ALL}}
    log("caller-own-reorient: POST HOC, no vote. plan.md, score.py, dev.txt and held.txt are unchanged.")
    log(f"rotation null {DRAWS} draws, seed {m.SEED}; p = share of draws at least as large")

    dv, lt = load(args, 600, m.DEV, recs), load(args, 600, m.HELD, recs)
    X, c, f = lt.columns(lt.own)
    assert np.array_equal(X, lt.X) and np.array_equal(c, c1(lt)), "column rebuild differs from score.py"

    log("A. Seconds after tag-on that are dropped (600 = the plan; its reason was tag 115b, a later date)")
    data = {}
    for a, b in ((600, 600), (300, 300), (120, 120), (0, 0), (600, 0)):
        data[a, b] = (load(args, a, m.DEV, recs), load(args, b, m.HELD, recs))
        name = f"{a} s on every tag" if a == b else f"{a} s on development tags (models as filed), {b} s on later tags"
        sc, _ = report(log, name, *data[a, b], detail=True)
        if (a, b) == (600, 600):
            filed = set(sc)
        elif b == 0:
            old, new = [sc[d][0] for d in sc if d in filed], [sc[d][0] for d in sc if d not in filed]
            log(f"      mean gain on the {len(old)} dates of the filed run {np.mean(old):+.3f}, on the {len(new)} added dates {np.mean(new):+.3f}, "
                f"on the four dates T-1938 scored {np.mean([sc[d][0] for d in T1938]):+.3f}")

    log("B. Own codas credited to both wearers of a pair (rule of duplicate_calls, w02_companions.py)")
    bad, offsets, rows = double_credits(args.retag, log)
    for split, D in (("development", dv), ("later", lt)):
        hit, cue = touched(D, bad, -m.CUE, 0), c1(D) > 0
        log(f"  {split}: {int((hit & cue).sum())} of {int(cue.sum())} cue points have such a coda as cue: "
            + ", ".join(f"{d} {int((hit & cue & s).sum())}/{int((cue & s).sum())}" for d, s in zip(D.dates, D.masks) if (hit & cue & s).any()))
    log("  the count the plan promised (lines 219-223): later cue points whose cue coda lies in an excerpt that overlaps an excerpt of the other tag")
    span = defaultdict(list)
    for tag, rr in rows.items():
        by = defaultdict(list)
        for r in rr:
            by[r[4]].append(r[0])
        span[tag] = [(min(v), max(v)) for v in by.values()]
    for a, b in (("sw091a", "sw091b"), ("sw100a", "sw100b")):
        if (a, b) not in offsets:
            log(f"    {a}/{b}: no shared clock offset found")
            continue
        off, txt = offsets[a, b], []
        for tag, other, sign in ((a, b, -off), (b, a, off)):
            both = [s for s in span[tag] if any(s[0] + sign <= e and q <= s[1] + sign for q, e in span[other])]
            pts = [p for p in lt.pts if p["tag"] == tag and p["C1"]]
            n = sum(any(p["t"] - m.CUE < x <= p["t"] and any(q <= x <= e for q, e in both) for x in lt.own[tag]) for p in pts)
            txt.append(f"{tag} {n} of {len(pts)}")
        log(f"    {a}/{b} (offset {off:.1f} s from codas of any credit): " + ", ".join(txt))
    report(log, "as filed", dv, lt)
    dq, lq = load(args, 600, m.DEV, recs, bad), load(args, 600, m.HELD, recs, bad)
    report(log, "these codas not counted as own (they stay in the heard counts)", dq, lq, detail=True)
    report(log, "points left out when such a coda is their cue", without(dv, touched(dv, bad, -m.CUE, 0) & (c1(dv) > 0)),
           without(lt, touched(lt, bad, -m.CUE, 0) & (c1(lt) > 0)))
    report(log, "points left out when such a coda starts in the 60 s before", without(dv, touched(dv, bad, -m.GAP, 0)),
           without(lt, touched(lt, bad, -m.GAP, 0)))
    report(log, "not counted as own, and no seconds dropped after tag-on",
           load(args, 0, m.DEV, recs, bad), load(args, 0, m.HELD, recs, bad), detail=True)

    log("C. Future placebo F1 (own coda in t + 10 to t + 15 s). Its test was chosen after its value was seen.")
    for (D, L), name in ((data[600, 600], "600 s dropped, as filed"), (data[0, 0], "nothing dropped"), ((dq, lq), "600 s dropped, double credits not own")):
        r = m.lodo(D.pts, "F1")
        rival, full = models(D)
        plac = m.fit(D.pts, m.FEATS + ["F1"])
        on = list(scores(L, L.y, L.X, c1(L), rival, full))
        fl = np.array([p["F1"] for p in L.pts], float)
        sc = {d: v for d, v in scores(L, L.y, L.X, fl, rival, plac, need=1).items() if d in on}
        rng, ns = np.random.default_rng(m.SEED), []
        for _ in range(DRAWS):
            Xr, _, fr, _ = L.rotated(L.own, rng)
            s = {d: v for d, v in scores(L, L.y, Xr, fr, rival, plac, need=1).items() if d in on}
            if s:
                ns.append((mean(s), mean(s, 1)))
        ns = np.array(ns)
        log(f"  {name}: development {m.summary(r)[0]:+.3f} deg^2 ({m.summary(r)[2]}/{len(r)} dates); later {mean(sc):+.3f} "
            f"({sum(v[0] > 0 for v in sc.values())}/{len(sc)}), null mean {ns[:, 0].mean():+.2f}, 95th {np.percentile(ns[:, 0], 95):+.2f}, p {upper(ns[:, 0], mean(sc)):.3f}; "
            f"contrast {mean(sc, 1):+.2f} deg, p {upper(ns[:, 1], mean(sc, 1)):.3f}")
        for d, v in sc.items():
            rest = {q: w for q, w in sc.items() if q != d}
            log(f"      {d}: gain {v[0]:+.3f}, contrast {v[1]:+.2f}, placebo points {int(fl[L.date == d].sum())}; without this date {mean(rest):+.3f} and {mean(rest, 1):+.2f}")

    log("D. What could the later dates have shown?")
    rival, full = models(dv)
    log(f"  the frozen model adds {full['beta'][-1] / full['sd'][-1]:.2f} deg at a cue point (fitted on development dates)")
    detect(log, dv, lt, "600 s dropped, as filed")
    detect(log, *data[0, 0], "nothing dropped")
    limit(log, dv, lt, "600 s dropped, as filed")
    limit(log, *data[0, 0], "nothing dropped")

    log("E. Counts quoted on the result page")
    whole = data[0, 0][1]
    for tag in ("sw091a", "sw115b", "sw134a"):
        cs = codas[tag]
        grid = sorted({t for a, b in m.bouts([x[0] for x in cs])
                       for t in range(int(a // 5) * 5 + 5, int(b + m.GAP) + 1, 5) if m.count_in(np.array([x[0] for x in cs]), t - m.GAP, t)})
        s = whole.tag == tag
        log(f"  {tag}: {len(grid)} grid times, {grid[0]} to {grid[-1]} s after tag-on; with nothing dropped {int(s.sum())} points, {int(c1(whole)[s].sum())} with C1"
            + (f", {whole.X[s, m.FEATS.index('depth')].min():.1f} to {whole.X[s, m.FEATS.index('depth')].max():.1f} m deep" if s.any() else ""))
    er, c = lt.y - m.predict(rival, lt.X), c1(lt) > 0
    sh = lt.X[:, m.FEATS.index("shallow")] == 1
    for d, s in zip(lt.dates, lt.masks):
        log(f"  {d}: rival residual {er[s & c].mean():+.2f} deg on cue points, {er[s & ~c].mean():+.2f} on the others; "
            f"cue points shallower than 10 m {int((s & c & sh).sum())} of {int((s & c).sum())}")
    Path(args.out).write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
