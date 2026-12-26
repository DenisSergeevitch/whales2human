"""POST HOC, second set: written on 2026-12-26 after the held result and after a second independent review.
Nothing here changes the plan verdict (NOT HELD). score.py, plan.md and posthoc.py are unchanged.

A  What there was to forecast. Grid points by the wearer's motion at t (descending: v0 < 0; ascending: v0 >= 0),
   and how many descending points have net ascent over t+2 to t+32 s (v+ > 0), or are ascending over the last
   10 s of that window (d(t+32) < d(t+22)). "Stretches" joins such points of one tag that are <= 30 s apart.
B  Codas credited to both wearers of a tag pair. Two rows of two tags of one date are one coda if the click
   counts are equal, ICI1 to ICI4 differ by <= 2 ms and the difference of start times lies within 0.5 s of the
   pair's most common difference. If both rows have Focal = 1 the coda is credited twice.
   P3  such codas leave the own codas; grid points with one in (t-5, t] are dropped (as P1 does).
   P3b such codas leave the own codas; all grid points stay (their cue can turn to 0).
   P4  P1 and P3 together: also own codas within 1 s of a Focal != 1 coda.
C  Codas that start while the wearer is level at depth, with the band of T-362 (30 s speed -0.1 to +0.3 m/s
   downward, depth >= 50 m at the coda's start), by tag, for the tags of this study.
D  The planned S06_COMPASS=mag sensitivity, which had not been run.
E  What this test could detect. A shift of v+ is planted at cue points of development and later dates, then the
   whole frozen pipeline runs (cue C1). E1 plants at the real cue points. E2 first rotates every tag's own codas,
   so that the placement has no real link, and repeats this. Only points with the cue are shifted, a
   simplification: a real change of speed would also reach neighbouring windows.
F  Ratio of the placebo's per-date gains to the real gain, and blank Focal values.

    python3 -I experiments/caller-own-climb/posthoc2.py --retag RETAG.csv --tags S06_DIR [--out FILE]
"""
import argparse
import contextlib
import csv
import importlib.util
import io
import math
import os
import sys
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

import numpy as np

spec = importlib.util.spec_from_file_location("score", Path(__file__).with_name("score.py"))
S = importlib.util.module_from_spec(spec)
spec.loader.exec_module(S)
ALL = {**S.DEV, **S.HELD}
CLOCK, ICI_TOL = 0.5, 0.002
MIRROR = ("sw106b", "sw114b", "sw119b")  # the tags whose compass sign tools/s06.py repairs


def load(a, table):
    """score.py's own loader, its printout dropped (it is in dev-output.txt and held-output.txt)"""
    with contextlib.redirect_stdout(io.StringIO()):
        return S.load_all(a, table)


def by_date(pts):
    out = defaultdict(list)
    for p in pts:
        out[p["date"]].append(p)
    return dict(sorted(out.items()))


def stretches(pts):
    n, last = 0, {}
    for p in sorted(pts, key=lambda q: (q["tag"], q["t"])):
        if p["tag"] not in last or p["t"] - last[p["tag"]] > 30:
            n += 1
        last[p["tag"]] = p["t"]
    return n


# ---------------------------------------------------------------- A and C
def part_a(name, pts, depth):
    print(f"\n{name}")
    tot = Counter()
    ups = []
    for d, q in list(by_date(pts).items()) + [("all", pts)]:
        c = Counter()
        for p in q:
            cue = p["C1"]
            if p["v0"] >= 0:
                c["asc"] += 1
                c["asc_cue"] += cue
                continue
            fs, D = depth[p["tag"]]
            at = lambda u: D[int(math.floor(fs * u))]  # noqa: E731
            c["des"] += 1
            c["des_cue"] += cue
            if p["vp"] > 0:
                c["up"] += 1
                c["up_cue"] += cue
                if d == "all":
                    ups.append(p)
            if at(p["t"] + 32) < at(p["t"] + 22):
                c["turn"] += 1
                c["turn_cue"] += cue
        print(f"  {d:10s} points {len(q):4d}: ascending {c['asc']:3d} (cue {c['asc_cue']:3d}), descending {c['des']:4d} "
              f"(cue {c['des_cue']:3d}); of the descending, net ascent over t+2 to t+32 {c['up']:2d} (cue {c['up_cue']}), "
              f"ascending over its last 10 s {c['turn']:2d} (cue {c['turn_cue']})")
        tot = c
    print(f"  the {tot['up']} descending points with net ascent lie in {stretches(ups)} stretches on tags "
          f"{dict(Counter(p['tag'] for p in ups))}")
    print(f"  at these points v0 is {min(p['v0'] for p in ups):+.3f} to {max(p['v0'] for p in ups):+.3f} m/s and the depth "
          f"{min(p['depth'] for p in ups):.0f} to {max(p['depth'] for p in ups):.0f} m")
    v0, y = np.array([p["v0"] for p in pts]), np.array([p["y"] for p in pts])
    for lab, k in (("descending", v0 < 0), ("ascending", v0 >= 0)):
        print(f"  {lab}: median v0 {np.median(v0[k]):+.2f} m/s, SD of y {np.std(y[k]):.3f} m/s")


def part_c(codas, depth, dual):
    print("\n## C. Codas starting while the wearer is level at depth (30 s speed -0.1 to +0.3 m/s downward, >= 50 m)")
    tot = Counter()
    for tag in sorted(depth):
        fs, D = depth[tag]
        c = Counter()
        for t, foc, _ in codas[tag]:
            i = int(math.floor(fs * t))
            if t < 31 or i >= len(D) or D[i] < 50:
                continue
            c["deep"] += 1
            if -0.1 <= (D[i] - D[int(math.floor(fs * (t - 30)))]) / 30 <= 0.3:
                c["level"] += 1
                c["own"] += foc == 1
                c["own_twice"] += foc == 1 and t in dual[tag]
        split = "development" if tag in S.DEV else "later"
        tot.update({(split, k): v for k, v in c.items()})
        if c["level"]:
            print(f"  {tag} ({split}): {c['level']} of {c['deep']} deep codas, {c['own']} own, "
                  f"of these {c['own_twice']} credited to both wearers of a pair")
    for s in ("development", "later"):
        print(f"  {s} tags together: {tot[s, 'level']} of {tot[s, 'deep']} deep codas, {tot[s, 'own']} own, "
              f"{tot[s, 'own'] - tot[s, 'own_twice']} own and not credited twice")


# ---------------------------------------------------------------- B
def table(path):
    """rows with the first four intervals; load_retag has checked the file's SHA-256 before"""
    rows, blank = defaultdict(list), Counter()
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh):
            if r["Tag"] not in ALL:
                continue
            f = r["Focal"]
            blank[r["Tag"]] += f in ("", "NaN", "nan")
            rows[r["Tag"]].append((float(r["TsTo"]), int(float(f)) if f not in ("", "NaN", "nan") else -1,
                                   int(float(r["nClicks"])), np.array([float(r[f"ICI{k}"]) for k in range(1, 5)])))
    return rows, blank


def dual_credits(rows):
    dual = defaultdict(set)
    for a, b in combinations(sorted(rows), 2):
        if ALL[a] != ALL[b]:
            continue
        m = [(x, y) for x in rows[a] for y in rows[b] if x[2] == y[2] and np.max(np.abs(x[3] - y[3])) <= ICI_TOL]
        if not m:
            print(f"  {a}/{b[2:]}: no shared coda")
            continue
        off = np.array([y[0] - x[0] for x, y in m])
        best = off[int(np.argmax([(np.abs(off - o) <= CLOCK).sum() for o in off]))]
        same = [q for q, o in zip(m, off) if abs(o - best) <= CLOCK]
        both = [(x, y) for x, y in same if x[1] == 1 and y[1] == 1]
        for x, y in both:
            dual[a].add(x[0])
            dual[b].add(y[0])
        print(f"  {a}/{b[2:]}: codas on both tags {len(same)}, credited to both wearers {len(both)}"
              + (f" (of {sum(r[1] == 1 for r in rows[a])} and {sum(r[1] == 1 for r in rows[b])} own codas)" if both else ""))
    return dual


def recue(pts, codas, bad, drop):
    """cue and ownhist from own codas without `bad` {tag: start times}; drop: leave out points with a bad one in (t-5, t]"""
    ok = {t: np.array([c[0] for c in v if c[1] == 1 and c[0] not in bad[t]]) for t, v in codas.items()}
    no = {t: np.array(sorted(bad[t])) for t in codas}
    out = []
    for p in pts:
        x, t = p["t"], p["tag"]
        if drop and S.count_in(no[t], x - S.CUE, x) > 0:
            continue
        out.append({**p, "C1": int(S.count_in(ok[t], x - S.CUE, x) > 0), "ownhist": S.count_in(ok[t], x - S.GAP, x - S.CUE)})
    return out, ok


def near_heard(codas):
    """P1's rule: own codas within 1 s of a Focal != 1 coda"""
    out = {}
    for t, v in codas.items():
        h = np.array([c[0] for c in v if c[1] != 1])
        out[t] = {c[0] for c in v if c[1] == 1 and len(h) and np.min(np.abs(h - c[0])) <= 1.0}
    return out


# ---------------------------------------------------------------- fast scoring, checked against score.py below
class Later:
    """the later points as arrays, so that many rotations can be scored"""

    def __init__(self, pts, cov):
        self.X = S.mat(pts)
        self.y = np.array([p["y"] for p in pts])
        self.t = np.array([p["t"] for p in pts])
        self.c = np.array([p["C1"] for p in pts])
        self.dates = sorted({p["date"] for p in pts})
        self.d = np.array([self.dates.index(p["date"]) for p in pts])
        tag = np.array([p["tag"] for p in pts])
        self.idx = {t: np.where(tag == t)[0] for t in sorted(set(tag))}
        self.cov, self.h = cov, S.FEATS.index("ownhist")

    def cue(self, own, lo=S.CUE, hi=0.0):
        """own coda starting in (t - lo, t - hi]"""
        out = np.zeros(len(self.t), int)
        for t, i in self.idx.items():
            out[i] = np.searchsorted(own[t], self.t[i] - hi, "right") - np.searchsorted(own[t], self.t[i] - lo, "right")
        return out

    def rotate(self, own, rng):
        return {t: S.rotate(own[t], np.ones(len(own[t])), self.cov[t], rng)[0] for t in self.idx}

    def fit(self, y, c, hist):
        X = self.X.copy()
        X[:, self.h] = hist
        return S.fit(X, y), S.fit(np.column_stack([X, c]), y)

    def score(self, m, y, c, hist):
        """per date: number of cue points, gain, contrast"""
        X = self.X.copy()
        X[:, self.h] = hist
        rb = y - S.pred(m[0], X)
        rc = y - S.pred(m[1], np.column_stack([X, c]))
        k, on = len(self.dates), c == 1
        n, nc = np.bincount(self.d, minlength=k), np.bincount(self.d[on], minlength=k)
        gain = np.bincount(self.d, rb ** 2 - rc ** 2, k) / n
        with np.errstate(invalid="ignore", divide="ignore"):
            K = np.bincount(self.d[on], rb[on], k) / nc - np.bincount(self.d[~on], rb[~on], k) / (n - nc)
        return nc, gain, K


def trial(dev, lat, ydev, ylat, owndev, ownlat, rng, draws, placebo=False):
    """the frozen pipeline for given y and own codas"""
    cd, hd = (dev.cue(owndev) > 0).astype(int), dev.cue(owndev, S.GAP, S.CUE)
    cl, hl = (lat.cue(ownlat) > 0).astype(int), lat.cue(ownlat, S.GAP, S.CUE)
    m = dev.fit(ydev, cd, hd)
    coef = m[1][2][-1] / m[1][1][-1]
    sgn = 1 if coef > 0 else -1
    nc, g, k = lat.score(m, ylat, cl, hl)
    sc = nc >= 5
    out = {"coef": coef, "cue": int(cl.sum()), "nd": int(sc.sum()), "npos": int((g[sc] > 0).sum()), "per": g, "sc": sc}
    if not sc.any():
        return {**out, "G": math.nan, "K": math.nan, "p": 1.0, "pK": 1.0, "verdict": "INCONCLUSIVE"}
    G, K = float(g[sc].mean()), float(k[sc].mean())
    nG, nK = np.empty(draws), np.empty(draws)
    for j in range(draws):
        o = lat.rotate(ownlat, rng)
        _, a, b = lat.score(m, ylat, (lat.cue(o) > 0).astype(int), lat.cue(o, S.GAP, S.CUE))
        nG[j] = a[sc].mean()
        nK[j] = np.nanmean(b[sc]) if np.isfinite(b[sc]).any() else math.nan
    p, pK = (1 + int((nG >= G).sum())) / (1 + draws), (1 + int((sgn * nK >= sgn * K).sum())) / (1 + draws)
    out.update(G=G, K=K, p=p, pK=pK, null=float(nG.mean()))
    if placebo:
        fd, fl = ((q.cue(o, -S.PLACEBO[0], -S.PLACEBO[1]) > 0).astype(int) for q, o in ((dev, owndev), (lat, ownlat)))
        gf = float(lat.score(dev.fit(ydev, fd, hd), ylat, fl, hl)[1][sc].mean())
        if out["nd"] < 3:
            v = "INCONCLUSIVE"
        elif G > 0 and out["npos"] >= math.ceil(2 * out["nd"] / 3) and p <= .05 and gf < G / 2 and sgn * K > 0 and pK <= .05:
            v = "HELD"
        elif G <= 0 or p > .20:
            v = "NOT HELD"
        else:
            v = "INCONCLUSIVE"
        out.update(verdict=v, placebo=gf)
    return out


def variant(label, dpts, hpts, hcov, ok, draws):
    res = S.lodo(dpts, "C1")
    G, npos, nd, _, _ = S.summary(res)
    dev, lat = Later(dpts, None), Later(hpts, hcov)
    r = trial(dev, lat, dev.y, lat.y, {t: ok[t] for t in dev.idx}, {t: ok[t] for t in lat.idx}, np.random.default_rng(S.SEED), draws)
    print(f"  {label}: development {len(dpts)} points ({dev.c.sum()} cue), leave one date out {G:+.6f} ({npos}/{nd}); "
          f"later {len(hpts)} points ({lat.c.sum()} cue), gain {r['G']:+.6f} on {r['npos']}/{r['nd']} scored dates, rotation p {r['p']:.3f}, "
          f"contrast {r['K']:+.4f}, one-sided p {r['pK']:.3f}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--retag", required=True)
    ap.add_argument("--tags", required=True)
    ap.add_argument("--draws", type=int, default=999)
    ap.add_argument("--worlds", type=int, default=200, help="placements per planted shift in E2")
    ap.add_argument("--out")
    a = ap.parse_args()
    if a.out:
        sys.stdout = S.Tee(sys.stdout, open(a.out, "w", encoding="utf-8"))
    if os.environ.get("S06_COMPASS", "acc") != "acc" or os.environ.get("S06_REPAIR"):
        raise SystemExit("run with the default S06_COMPASS and S06_REPAIR")
    print("POST HOC, after the held result and a second review. The plan verdict stays NOT HELD.")
    dpts, dcov, dcod = load(a, S.DEV)
    hpts, hcov, hcod = load(a, S.HELD)
    codas = {**dcod, **hcod}
    depth = {}
    for tag in codas:
        rec = S.load_prh(a.tags, tag)
        depth[tag] = (rec["fs"], rec["depth"])

    print("\n## A. What there was to forecast")
    part_a("development dates", dpts, depth)
    part_a("later dates", hpts, depth)

    print("\n## B. Codas credited to both wearers of a tag pair")
    rows, blank = table(a.retag)
    dual = dual_credits(rows)
    for lab, pts in (("development", dpts), ("later", hpts)):
        c = Counter()
        for p in pts:
            if p["C1"]:
                own = [x[0] for x in codas[p["tag"]] if x[1] == 1 and p["t"] - S.CUE < x[0] <= p["t"]]
                c[p["tag"], "cue"] += 1
                c[p["tag"], "dual"] += any(x in dual[p["tag"]] for x in own)
        print(f"  {lab} cue points with such a coda: " + ", ".join(
            f"{t} {c[t, 'dual']} of {c[t, 'cue']}" for t in sorted({k[0] for k in c}) if c[t, "dual"])
            + f"; together {sum(v for k, v in c.items() if k[1] == 'dual')} of {sum(v for k, v in c.items() if k[1] == 'cue')}")
    own_all = {t: np.array([c[0] for c in v if c[1] == 1]) for t, v in codas.items()}
    variant("as scored", dpts, hpts, hcov, own_all, a.draws)
    near = near_heard(codas)
    for lab, bad, drop in (("P3", dual, True), ("P3b", dual, False), ("P4", {t: near[t] | dual[t] for t in codas}, True)):
        bad = {t: bad[t] for t in codas}
        d1, ok = recue(dpts, codas, bad, drop)
        h1, _ = recue(hpts, codas, bad, drop)
        variant(lab, d1, h1, hcov, ok, a.draws)

    part_c(codas, depth, dual)

    print("\n## D. The planned S06_COMPASS=mag sensitivity")
    before = {t: S.load_prh(a.tags, t)["roll"] for t in MIRROR}
    os.environ["S06_COMPASS"] = "mag"
    for t in MIRROR:
        r = S.load_prh(a.tags, t)
        print(f"  {t} [{r['notes']}]: against the default the roll only changes sign, largest |roll + roll before| "
              f"{np.max(np.abs(r['roll'] + before[t])):.1e} rad")
    dm, _, _ = load(a, S.DEV)
    hm, _, _ = load(a, S.HELD)
    os.environ["S06_COMPASS"] = "acc"
    print(f"  same points: {[(p['tag'], p['t']) for p in dpts + hpts] == [(p['tag'], p['t']) for p in dm + hm]}; largest "
          f"difference in any feature or y: {max(abs(p[f] - q[f]) for p, q in zip(dpts + hpts, dm + hm) for f in S.FEATS + ['y']):.1e}")
    variant("mag", dm, hm, hcov, own_all, a.draws)

    print("\n## E. What this test could detect")
    dev, lat = Later(dpts, dcov), Later(hpts, hcov)
    od, ol = {t: own_all[t] for t in dev.idx}, {t: own_all[t] for t in lat.idx}
    ref = S.scores(S.models(dpts, "C1"), hpts, "C1")
    r = trial(dev, lat, dev.y, lat.y, od, ol, np.random.default_rng(S.SEED), a.draws, placebo=True)
    gap = max(abs(ref[d]["mb"] - ref[d]["mc"] - g) for d, g in zip(lat.dates, r["per"]))
    print(f"  arrays against score.py: largest difference of a per-date gain {gap:.0e}; verdict {r['verdict']}, "
          f"placebo {r['placebo']:+.6f}")
    print("  E1. shift planted at the real cue points (on top of whatever is there)")
    for s in (-.10, -.05, -.03, 0.0, .03, .05, .10):
        q = trial(dev, lat, dev.y + s * dev.c, lat.y + s * lat.c, od, ol, np.random.default_rng(S.SEED), a.draws, placebo=True)
        print(f"    {s:+.2f} m/s: gain {q['G']:+.6f}, {q['npos']}/{q['nd']} dates, rotation p {q['p']:.3f}, contrast p {q['pK']:.3f}, {q['verdict']}")
    print(f"  E2. {a.worlds} rotated placements of all own codas for each shift, 199 rotations each")
    for s in (0.0, .03, .05, .10, .15):
        rng = np.random.default_rng([S.SEED, round(1000 * s)])
        c, cues = Counter(), []
        for _ in range(a.worlds):
            wd, wl = dev.rotate(od, rng), lat.rotate(ol, rng)
            q = trial(dev, lat, dev.y + s * (dev.cue(wd) > 0), lat.y + s * (lat.cue(wl) > 0), wd, wl, rng, 199, placebo=True)
            c["p"] += q["p"] <= .05
            c[q["verdict"]] += 1
            cues.append(q["cue"])
        print(f"    {s:+.2f} m/s: rotation p <= .05 in {c['p'] / a.worlds:.0%}, HELD {c['HELD'] / a.worlds:.0%}, "
              f"INCONCLUSIVE {c['INCONCLUSIVE'] / a.worlds:.0%}, NOT HELD {c['NOT HELD'] / a.worlds:.0%} "
              f"(later cue points: median {np.median(cues):.0f})")

    print("\n## F. Two small points")
    fm = S.models(dpts, "F1")
    fut = S.scores(fm, hpts, "F1")
    G = float(np.mean([v["mb"] - v["mc"] for v in ref.values()]))
    ratio = [abs(v["mb"] - v["mc"]) / G for v in fut.values()]
    print(f"  per-date placebo gains, absolute, against the real mean gain: {min(ratio):.1f} to {max(ratio):.1f} times")
    print(f"  blank Focal on the 22 tags with an own coda: {sum(blank[t] for t in codas)}; on sw133b (not used): {blank['sw133b']}")
    for lab, tags in (("development", S.DEV), ("later", S.HELD)):
        c = Counter(x[1] for t in tags if t in codas for x in codas[t])
        print(f"  {lab}: Focal 1 {c[1]}, Focal 0 {c[0]}")


if __name__ == "__main__":
    main()
