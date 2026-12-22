"""Do other whales' codas at the surface predict how deep the listener dives next?

Implements experiments/dive-depth-plan.md. Needs NumPy and SciPy:

    python -I experiments/dive_depth.py "$D" [--test] [--details] [--cases FILE]

The "recovered coda ends" sensitivity (added post hoc after the #428 review)
is not part of the frozen plan and never feeds the verdict. Neither do the
POST HOC REVIEW DIAGNOSTICS added after @siriusfreak's recount on #428
(the paired target-blocked dive and the later blocks).

D holds S01/, S19A/ and S06/ as listed in experiments/dive-depth.sha256.
"""
import argparse
import bisect
import csv
import hashlib
import math
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.stats import nct, norm, spearmanr, t as student_t

DEV_DATES = ("2014-04-16", "2014-04-24", "2014-04-29", "2015-03-02",
             "2015-03-19", "2015-03-26", "2015-03-31")
S19A = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
S01 = "S01/DominicaCodas.csv"
SEED = 20261221
TOL = Fraction(2, 1000)
DEEP, SHALLOW, JUMP, MAXD = 100.0, 10.0, 10.0, 2000.0
LAM = 1.0
BASE = ("prev_max", "prev_dur", "surf_min", "descent", "own")
REASONS = ("tag without wearer label", "no sensor file", "starts at record start",
           "sensor glitch", "dive incomplete", "no previous dive",
           "coda end unknown", "duplicate in history", "duplicate in target",
           "retained")


# ---------------------------------------------------------------- inputs

def manifest():
    out = {}
    for line in Path(__file__).with_name("dive-depth.sha256").read_text().splitlines():
        if line.strip():
            h, name = line.split()
            out[name] = h
    return out


def checked(root, name, hashes):
    path = root / name
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != hashes[name]:
            raise ValueError(f"Unexpected input: {name}")
    return path


def iso(s):
    d, m, y = s.strip().replace("/", "-").split("-")
    return f"{int(y):04d}-{int(m):02d}-{int(d):02d}"


def load_codas(root, hashes):
    dates = {}
    with checked(root, S01, hashes).open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            dates[r["codaNUM2018"]] = iso(r["Date"])
    rows = []
    with checked(root, S19A, hashes).open(encoding="utf-8-sig", newline="") as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            n = int(r["nClicks"])
            gaps = [Fraction(r[f"ICI{j}"]) for j in range(1, min(n - 1, 40) + 1)]
            start = Fraction(r["TsTo"])
            known = n <= 40 and all(g > 0 for g in gaps)
            end = start + sum(gaps, Fraction(0)) if known else None
            focal = {"1.0": 1, "0.0": 0}.get(r["Focal"].strip())
            rows.append(dict(line=line, tag=r["Tag"][2:], n=n, gaps=gaps,
                             start=start, end=end, focal=focal,
                             all_gaps=[Fraction(r[f"ICI{j}"]) for j in range(1, 41)],
                             duration=Fraction(r["Duration"]),
                             date=dates.get(r["codaNUM2018"])))
    tagdate = {}
    for t in {r["tag"] for r in rows}:
        c = Counter(r["date"] for r in rows if r["tag"] == t and r["date"])
        tagdate[t] = c.most_common(1)[0][0] if c else None
    for r in rows:
        r["tdate"] = tagdate[r["tag"]]
    return rows, tagdate


RECOVER_TOL = Fraction(1, 10 ** 12)


def recover_ends(rows, mode):
    """POST HOC sensitivity (not in the frozen plan). Returns a copy of `rows`
    with some unknown ends filled; known ends are untouched.

    mode "gaps": take the first n-1 strictly positive values of ICI1-ICI40;
      fill the end only if there are n-1 of them and their sum equals the
      S19A `Duration` within 1e-12 s. Other rows stay unknown.
    mode "duration": end = TsTo + Duration for every unknown end.
    This checks endpoint arithmetic only, not which clicks belong to the coda.
    """
    out, filled = [], []
    for r in rows:
        r = dict(r)
        if r["end"] is None:
            if mode == "duration":
                r["end"] = r["start"] + r["duration"]
                filled.append(r["line"])
            else:
                pos = [g for g in r["all_gaps"] if g > 0]
                if len(pos) >= r["n"] - 1:
                    tot = sum(pos[:r["n"] - 1], Fraction(0))
                    if abs(tot - r["duration"]) <= RECOVER_TOL:
                        r["end"] = r["start"] + tot
                        filled.append(r["line"])
        out.append(r)
    return out, filled


def flag_duplicates(rows):
    """A wearer row matched on another same-date tag flags both rows."""
    by_date = defaultdict(list)
    for r in rows:
        if r["tdate"]:
            by_date[r["tdate"]].append(r)
    flagged = set()
    for group in by_date.values():
        for a in group:
            if a["focal"] != 1:
                continue
            for b in group:
                if b["tag"] == a["tag"] or b["n"] != a["n"]:
                    continue
                if all(abs(x - y) <= TOL for x, y in zip(a["gaps"], b["gaps"])):
                    flagged.add(a["line"])
                    flagged.add(b["line"])
    return flagged


def sensor_name(tag, have):
    for name in have:
        if name.startswith("S06/sw") and name[9:13] == tag:
            return name
    return None


def load_sensor(root, name, hashes):
    m = loadmat(checked(root, name, hashes), variable_names=["p", "fs"])
    fs = Fraction(str(float(np.asarray(m["fs"]).ravel()[0])))
    return dict(p=np.asarray(m["p"], float).ravel(), fs=fs)


# ---------------------------------------------------------------- dives

def find_dives(p):
    """Descents past DEEP. Each dict: s (last <SHALLOW sample before i, or
    None), i (first sample >= DEEP), e (first later sample < SHALLOW, or
    None). NaN is neither shallow nor deep."""
    dives = []
    last_shallow = None
    armed = True          # a shallow sample has occurred since the last dive
    k, n = 0, len(p)
    while k < n:
        v = p[k]
        if v < SHALLOW:
            last_shallow = k
            armed = True
        elif v >= DEEP and armed:
            s = last_shallow
            j = k + 1
            while j < n and not (p[j] < SHALLOW):
                j += 1
            e = j if j < n else None
            dives.append(dict(s=s, i=k, e=e))
            if e is None:
                break
            last_shallow, armed, k = e, True, e + 1
            continue
        k += 1
    return dives


def glitch(p, lo, hi):
    seg = p[lo:hi + 1]
    if len(seg) == 0 or not np.all(np.isfinite(seg)):
        return True
    if len(seg) > 1 and np.max(np.abs(np.diff(seg))) > JUMP:
        return True
    return float(np.max(seg)) > MAXD


class TagRows(list):
    def __init__(self, rows):
        super().__init__(sorted(rows, key=lambda r: (r["start"], r["line"])))
        self.starts = [r["start"] for r in self]

    def started(self, lo, hi):
        """Rows with lo < start <= hi."""
        return self[bisect.bisect_right(self.starts, lo):bisect.bisect_right(self.starts, hi)]

    def ended(self, lo, hi):
        """Rows with a known end, lo < end <= hi (codas last < 60 s)."""
        return [r for r in self.started(lo - 60, hi)
                if r["end"] is not None and lo < r["end"] <= hi]


def evaluate(d, prev, p, fs, tr, flagged):
    """Reason string, or (None, features) for one candidate dive."""
    if d["s"] is None:
        return "starts at record start", None
    lo = prev["s"] if prev is not None and prev["s"] is not None else (
        prev["i"] if prev is not None else d["s"])
    hi = d["e"] if d["e"] is not None else len(p) - 1
    if glitch(p, lo, hi):
        return "sensor glitch", None
    if d["e"] is None:
        return "dive incomplete", None
    if prev is None or prev["s"] is None or prev["e"] is None:
        return "no previous dive", None
    i = d["i"]
    t0 = Fraction(i) / fs
    a = Fraction(prev["e"]) / fs            # surface interval (a, t0]
    tend = Fraction(d["e"]) / fs
    hist = tr.started(a, t0)
    if any(r["end"] is None for r in hist):
        return "coda end unknown", None
    ended = tr.ended(a, t0)
    if any(r["line"] in flagged for r in hist) or any(r["line"] in flagged for r in ended):
        return "duplicate in history", None
    feats = features(d, prev, p, fs, ended)
    feats["dup_target"] = any(r["line"] in flagged for r in tr.started(t0, tend)) or \
        any(r["line"] in flagged for r in tr.ended(t0, tend))
    return None, feats


def features(d, prev, p, fs, ended):
    i = d["i"]
    w = int(30 * fs)
    j = i - w if i - w >= 0 else 0
    n_other = sum(r["focal"] == 0 for r in ended)
    n_own = sum(r["focal"] == 1 for r in ended)
    return dict(
        prev_max=float(np.max(p[prev["i"]:prev["e"] + 1])),
        prev_dur=float(Fraction(prev["e"] - prev["i"]) / fs / 60),
        surf_min=float(Fraction(i - prev["e"]) / fs / 60),
        descent=float((p[i] - p[j]) / float(Fraction(i - j) / fs)),
        own=math.log1p(n_own), n_own=n_own, n_other=n_other,
        cue=math.log1p(n_other), any_coda=int(len(ended) > 0),
        t0=float(Fraction(i) / fs))


def outcome(d, p):
    return float(np.max(p[d["i"]:d["e"] + 1]))


# ---------------------------------------------------------------- cohort

def build(root, hashes, rows, tagdate, flagged, excluded=None):
    excluded = EXCLUDED if excluded is None else excluded
    by_tag = defaultdict(list)
    for r in rows:
        by_tag[r["tag"]].append(r)
    counts = defaultdict(Counter)
    cases = []
    for tag in sorted(by_tag):
        tr = TagRows(by_tag[tag])
        name = sensor_name(tag, hashes)
        if name is None or not (root / name).exists():
            counts[tag]["no sensor file"] += 0
            counts[tag]["_tag_no_sensor"] = 1
            continue
        s = load_sensor(root, name, hashes)
        p, fs = s["p"], s["fs"]
        dives = find_dives(p)
        if all(r["focal"] is None for r in tr):
            counts[tag]["tag without wearer label"] += len(dives)
            continue
        for k, d in enumerate(dives):
            prev = dives[k - 1] if k else None
            reason, f = evaluate(d, prev, p, fs, tr, flagged)
            if reason is None and f["dup_target"]:
                reason = "duplicate in target"
            if reason is None or reason == "duplicate in target":
                f.update(tag=tag, date=tagdate[tag], y=outcome(d, p), k=k)
                nxt = dives[k + 1]["i"] if k + 1 < len(dives) else len(p) - 1
                after = tr.ended(Fraction(d["e"]) / fs, Fraction(nxt) / fs)
                f["placebo_n"] = sum(r["focal"] == 0 for r in after)
                f["placebo"] = math.log1p(f["placebo_n"])
                f["blocked_target"] = reason == "duplicate in target"
                cases.append(f)
            counts[tag][reason or "retained"] += 1
            if reason and reason != "duplicate in target":
                a = Fraction(prev["e"]) / fs if prev is not None and prev["e"] is not None else Fraction(-1)
                hist = tr.started(a, Fraction(d["i"]) / fs)
                n0 = sum(r["focal"] == 0 for r in hist)
                if n0:
                    excluded.append((tagdate[tag], tag, k, reason, n0,
                                     sum(r["focal"] == 1 for r in hist)))
    return cases, counts


EXCLUDED = []


# ---------------------------------------------------------------- model

def ridge_fit(X, y, lam=LAM):
    mu = X.mean(axis=0)
    sd = X.std(axis=0)
    sd = np.where(sd > 0, sd, 1.0)
    Z = np.column_stack([np.ones(len(X)), (X - mu) / sd])
    P = lam * np.eye(Z.shape[1])
    P[0, 0] = 0.0
    w = np.linalg.solve(Z.T @ Z + P, Z.T @ y)
    return dict(mu=mu, sd=sd, w=w)


def ridge_predict(m, X):
    Z = np.column_stack([np.ones(len(X)), (X - m["mu"]) / m["sd"]])
    return Z @ m["w"]


def matrix(cases, cols):
    return np.array([[c[k] for k in cols] for c in cases], float), \
        np.array([c["y"] for c in cases], float)


def lodo(cases, dates, cue="cue"):
    """Leave one date out over `dates`. Returns per-case predictions and fold info."""
    out, folds = [], []
    for d in dates:
        test = [c for c in cases if c["date"] == d]
        train = [c for c in cases if c["date"] in dates and c["date"] != d]
        if not test or not train:
            continue
        Xb, y = matrix(train, BASE)
        Xf, _ = matrix(train, BASE + (cue,))
        mb, mf = ridge_fit(Xb, y), ridge_fit(Xf, y)
        Tb, ty = matrix(test, BASE)
        Tf, _ = matrix(test, BASE + (cue,))
        pb, pf = ridge_predict(mb, Tb), ridge_predict(mf, Tf)
        folds.append(dict(date=d, coef=float(mf["w"][-1]), n=len(test),
                          gain=float(np.mean((ty - pb) ** 2) - np.mean((ty - pf) ** 2)),
                          cue_n=sum(c[cue] > 0 for c in test)))
        for c, a, b in zip(test, pb, pf):
            out.append(dict(c=c, pb=float(a), pf=float(b)))
    return out, folds


def gain(preds):
    if not preds:
        return float("nan")
    y = np.array([q["c"]["y"] for q in preds])
    pb = np.array([q["pb"] for q in preds])
    pf = np.array([q["pf"] for q in preds])
    return float(np.mean((y - pb) ** 2) - np.mean((y - pf) ** 2))


def cue_residual(preds, cue="cue"):
    r = [q["c"]["y"] - q["pb"] for q in preds if q["c"][cue] > 0]
    return float(np.mean(r)) if r else float("nan"), len(r)


def verdict(cases, dates, cue="cue", quiet=False):
    preds, folds = lodo(cases, dates, cue)
    g1 = gain(preds)
    res, ncue = cue_residual(preds, cue)
    npos = sum(f["coef"] > 0 for f in folds)
    need = 5 if len(folds) == 7 else math.ceil(5 * len(folds) / 7)
    cue_dates = Counter(c["date"] for c in cases if c["date"] in dates and c[cue] > 0)
    dom = max(sorted(cue_dates), key=lambda d: cue_dates[d]) if cue_dates else None
    rest = tuple(d for d in dates if d != dom)
    g3 = gain(lodo([c for c in cases if c["date"] != dom], rest, cue)[0]) if dom else float("nan")
    fold_cue = [f for f in folds if f["cue_n"] > 0]
    g4n = sum(f["gain"] > 0 for f in fold_cue)
    G1 = g1 > 0
    G2 = npos >= need and res > 0
    G3 = g3 > 0
    G4 = bool(fold_cue) and g4n >= math.ceil(len(fold_cue) / 2)
    if G1 and G2 and G3 and G4:
        v = "supported"
    elif not G1 and (not res > 0 or npos < len(folds) / 2):
        v = "refuted"
    else:
        v = "inconclusive"
    info = dict(g1=g1, res=res, ncue=ncue, npos=npos, nfolds=len(folds), need=need,
                dom=dom, g3=g3, g4n=g4n, g4d=len(fold_cue), G=(G1, G2, G3, G4),
                verdict=v, folds=folds, preds=preds)
    if not quiet:
        print(f"  G1 pooled LODO MSE gain {g1:+.4f} m^2 -> {'pass' if G1 else 'fail'}")
        print(f"  G2 cue coefficient > 0 in {npos}/{len(folds)} folds (need {need}); "
              f"mean baseline residual on {ncue} cue dives {res:+.2f} m -> {'pass' if G2 else 'fail'}")
        print(f"  G3 without {dom} (train and test, refit): gain {g3:+.4f} m^2 -> {'pass' if G3 else 'fail'}")
        print(f"  G4 gain > 0 on {g4n}/{len(fold_cue)} test dates with cue dives -> {'pass' if G4 else 'fail'}")
        print(f"  verdict: {v}")
    return info


def bootstrap(preds, dates, draws=2000, seed=SEED, cue="cue"):
    rng = np.random.default_rng(seed)
    by = defaultdict(list)
    for q in preds:
        by[q["c"]["date"]].append(q)
    ds = [d for d in dates if d in by]
    vals, skipped = [], 0
    for _ in range(draws):
        pick = rng.choice(len(ds), size=len(ds), replace=True)
        a = [q["c"]["y"] - q["pb"] for j in pick for q in by[ds[j]] if q["c"][cue] > 0]
        b = [q["c"]["y"] - q["pb"] for j in pick for q in by[ds[j]] if q["c"][cue] == 0]
        if not a or not b:
            skipped += 1
            continue
        vals.append(np.mean(a) - np.mean(b))
    lo, hi = np.percentile(vals, [2.5, 97.5])
    return float(lo), float(hi), skipped


# ------------------------------------------- post hoc review diagnostics

def paired_target_event(allcases, cases, rows, flagged):
    """POST HOC (after @siriusfreak's #428 recount; not a verdict gate).
    The development dives blocked only by `duplicate in target` are re-admitted
    as one paired event, with both views, and with one view at a time."""
    print("\nPOST HOC REVIEW DIAGNOSTIC 1: the target-blocked development dives "
          "(not a verdict gate; the frozen primary stays primary)")
    blocked = [c for c in allcases if c["blocked_target"] and c["date"] in DEV_DATES]
    by_tag = defaultdict(list)
    for r in rows:
        by_tag[r["tag"]].append(r)
    for c in blocked:
        tr = TagRows(by_tag[c["tag"]])
        t0 = Fraction(str(c["t0"]))
        tend = t0 + Fraction(60 * 120)
        fl = [r for r in tr.started(t0, tend) if r["line"] in flagged and r["start"] - t0 < 600]
        roles = Counter("wearer" if r["focal"] == 1 else "non-wearer" if r["focal"] == 0 else "blank"
                        for r in fl)
        print(f"  {c['date']} {c['tag']} k {c['k']} t0 {c['t0']:.1f} s: {c['n_other']} other / {c['n_own']} own "
              f"codas, max {c['y']:.2f} m; flagged rows in the first 10 min of the dive: "
              f"{', '.join(str(r['line']) for r in fl)} ({dict(roles)})")
    tags = sorted({c["tag"] for c in blocked})
    if len(blocked) == 2 and len(tags) == 2 and blocked[0]["date"] == blocked[1]["date"]:
        a, b = sorted(blocked, key=lambda c: c["tag"])
        ra = [r for r in rows if r["tag"] == a["tag"]]
        rb = [r for r in rows if r["tag"] == b["tag"]]
        offs = []
        for x in ra:
            for y in rb:
                if x["n"] == y["n"] and (x["focal"] == 1 or y["focal"] == 1) and \
                        all(abs(g - h) <= TOL for g, h in zip(x["gaps"], y["gaps"])):
                    offs.append(float(x["start"] - y["start"]))
        off = float(np.median(offs))
        print(f"  clock offset {a['tag']} - {b['tag']} from {len(offs)} duplicate pairs: median {off:.2f} s "
              f"(IQR {np.percentile(offs, 25):.2f} to {np.percentile(offs, 75):.2f}); "
              f"t0 difference after the offset {a['t0'] - b['t0'] - off:+.1f} s")
        ca = [r for r in TagRows(ra).ended(Fraction(str(a["t0"])) - Fraction(str(a["surf_min"] * 60)),
                                        Fraction(str(a["t0"]))) if r["focal"] == 0]
        cb = [r for r in TagRows(rb).ended(Fraction(str(b["t0"])) - Fraction(str(b["surf_min"] * 60)),
                                        Fraction(str(b["t0"]))) if r["focal"] == 0]
        shared = [(x, y) for x in ca for y in cb if abs(float(x["start"] - y["start"]) - off) < 1.0]
        print(f"  cue codas on both tags (start within 1 s after the offset): " + (", ".join(
            f"{x['line']}={y['line']} ({x['n']}/{y['n']} clicks"
            f"{', gaps within 2 ms' if x['n'] == y['n'] and all(abs(g - h) <= TOL for g, h in zip(x['gaps'], y['gaps'])) else ''})"
            for x, y in shared) or "none"))
    for title, keep in (("re-admit both views of the paired dive", {c["tag"] for c in blocked}),
                        *((f"re-admit only the {t} view", {t}) for t in tags)):
        cs = cases + [c for c in blocked if c["tag"] in keep]
        print(f" {title}")
        verdict(cs, DEV_DATES)


def g3_breakdown(cases, info):
    """POST HOC (after @siriusfreak's #428 recount): which date carries G3."""
    print("\nPOST HOC REVIEW DIAGNOSTIC 2: what carries G3 (not a verdict gate)")
    dom = info["dom"]
    rest = tuple(d for d in DEV_DATES if d != dom)
    preds, folds = lodo([c for c in cases if c["date"] != dom], rest)
    n = len(preds)
    print(f"  G3 without {dom}: pooled gain {gain(preds):+.4f} m^2 on {n} dives")
    for f in folds:
        print(f"    {f['date']} n {f['n']:3d} cue {f['cue_n']} date gain {f['gain']:+10.2f} m^2, "
              f"share of pooled gain {f['gain'] * f['n'] / n:+9.2f}, cue coef {f['coef']:+.2f}")
    rc = []
    for q in preds:
        if q["c"]["n_other"] > 0:
            rc.append(q["c"]["y"] - q["pb"])
            print(f"    cue dive {q['c']['date']} {q['c']['tag']} k {q['c']['k']}: max {q['c']['y']:.1f} m, "
                  f"baseline {q['pb']:.1f}, with cue {q['pf']:.1f}, residual {q['c']['y'] - q['pb']:+.1f}")
    print(f"  G3 mean cue-dive baseline residual {np.mean(rc):+.2f} m (n={len(rc)})")
    others = [f for f in folds if f["date"] != "2015-03-26"]
    print(f"  pooled gain without the 2015-03-26 share: "
          f"{sum(f['gain'] * f['n'] for f in others) / n:+.2f} m^2")


def dose_within_cue(cases, info, rows):
    """EXPLORATORY, POST HOC (after @siriusfreak's #428 recount): does a larger
    count go with a deeper dive among the cue dives?"""
    print("\nPOST HOC REVIEW DIAGNOSTIC 3: coda count within cue dives (exploratory, not a verdict gate)")
    cue = [q for q in info["preds"] if q["c"]["n_other"] > 0]
    x = [q["c"]["n_other"] for q in cue]
    r = [q["c"]["y"] - q["pb"] for q in cue]
    rho = spearmanr(x, r).statistic
    print(f"  Spearman rho, non-wearer count vs primary baseline residual on {len(cue)} cue dives: {rho:+.4f}")
    print("  " + ", ".join(f"{n}: {e:+.1f} m" for n, e in sorted(zip(x, r))))
    raw = [dict(c, raw=float(c["n_other"])) for c in cases]
    print(" raw count n_other instead of log(1 + n)")
    verdict(raw, DEV_DATES, "raw")
    by_tag = defaultdict(list)
    for row in rows:
        by_tag[row["tag"]].append(row)
    trs = {t: TagRows(v) for t, v in by_tag.items()}
    for mins in (1, 5, 10):
        out = []
        for c in cases:
            t0 = Fraction(str(c["t0"]))
            a = t0 - Fraction(str(c["surf_min"])) * 60
            lo = max(a, t0 - 60 * mins)
            n = sum(row["focal"] == 0 for row in trs[c["tag"]].ended(lo, t0))
            out.append(dict(c, wcue=math.log1p(n)))
        print(f" cue = non-wearer codas ended in the last {mins} min before t0")
        verdict(out, DEV_DATES, "wcue")


def time_of_day(cases, info, root, hashes):
    """EXPLORATORY, POST HOC (after @siriusfreak's #428 recount). Local hour
    taken as S19A `TagOnTime` + t0; the tag clocks are uncertain (see the
    090a/090b check). Not a verdict gate."""
    print("\nPOST HOC REVIEW DIAGNOSTIC 4: time of day (exploratory, not a verdict gate)")
    on = defaultdict(Counter)
    with checked(root, S19A, hashes).open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if r["TagOnTime"].strip():
                on[r["Tag"][2:]][r["TagOnTime"].strip()] += 1
    hour = {}
    for t, c in on.items():
        hh, mm, ss = map(int, c.most_common(1)[0][0].split(":"))
        hour[t] = hh + mm / 60 + ss / 3600
    if "090a" in hour and "090b" in hour:
        print(f"  TagOnTime 090a - 090b = {(hour['090a'] - hour['090b']) * 3600:.0f} s "
              f"(compare the coda-derived offset in diagnostic 1)")
    preds = info["preds"]
    for q in preds:
        q["h"] = (hour[q["c"]["tag"]] + q["c"]["t0"] / 3600) % 24
    cue = [q for q in preds if q["c"]["n_other"] > 0]
    lo, hi = min(q["h"] for q in cue), max(q["h"] for q in cue)
    hs = ", ".join("%.2f" % q["h"] for q in sorted(cue, key=lambda q: q["h"]))
    print(f"  cue dives start at {hs} h")
    win = [q["c"]["y"] - q["pb"] for q in preds if q["c"]["n_other"] == 0 and lo <= q["h"] <= hi]
    nig = [q["c"]["y"] - q["pb"] for q in preds if q["c"]["n_other"] == 0 and (q["h"] >= 18 or q["h"] < 6)]
    print(f"  non-cue dives between {lo:.2f} and {hi:.2f} h: mean baseline residual {np.mean(win):+.2f} m (n={len(win)})")
    print(f"  non-cue dives from 18 to 6 h: {np.mean(nig):+.2f} m (n={len(nig)})")
    n61 = [q for q in preds if q["c"]["tag"] == "061b" and q["c"]["n_other"] == 0]
    print("  061b non-cue dives at " + ", ".join(f"{q['h']:.2f} h" for q in n61))
    global BASE
    base0 = BASE
    try:
        for cut, flip in ((17.5, False), (18.0, False), (18.0, True), (18.5, False), (19.0, False), (20.0, False)):
            cs = []
            for q in preds:
                night = q["h"] >= cut or q["h"] < 6
                if flip and q["c"]["tag"] == "061b" and q["c"]["n_other"] == 0:
                    night = False
                cs.append(dict(q["c"], night=float(night)))
            BASE = base0 + ("night",)
            v = verdict(cs, DEV_DATES, quiet=True)
            print(f"  baseline + night indicator (from {cut:.1f} to 6 h"
                  f"{', 061b non-cue dive coded day' if flip else ''}): G1 {v['g1']:+.2f} m^2, "
                  f"cue-dive residual {v['res']:+.2f} m, coefficient > 0 in {v['npos']}/{v['nfolds']}, "
                  f"{v['verdict']}")
    finally:
        BASE = base0


def power_note(info):
    """POST HOC (after @siriusfreak's #428 recount): how many cue dives would a
    residual shift of the observed size need? Normal approximation, two-sided
    alpha 0.05, independent dives; plus a t-test on 5 whale means (no
    between-whale variance, so this is optimistic)."""
    print("\nPOST HOC REVIEW DIAGNOSTIC 5: power for the next test (not a verdict gate)")
    rc = [q["c"]["y"] - q["pb"] for q in info["preds"] if q["c"]["n_other"] > 0]
    rn = [q["c"]["y"] - q["pb"] for q in info["preds"] if q["c"]["n_other"] == 0]
    za, zb = norm.ppf(0.975), norm.ppf(0.8)
    for eff in (info["res"], 43.93):
        for label, sd in (("non-cue", float(np.std(rn, ddof=1))), ("cue", float(np.std(rc, ddof=1)))):
            n80 = ((za + zb) * sd / eff) ** 2
            p30 = norm.cdf(eff / (sd / math.sqrt(30)) - za)
            se = sd / math.sqrt(30)
            p5 = 1 - nct.cdf(student_t.ppf(0.975, 4), 4, eff / se)
            print(f"  shift {eff:.2f} m, residual SD {sd:.2f} m ({label}): {n80:.0f} independent cue dives "
                  f"for 80% power; power with 30 dives {p30:.3f}; 30 dives as 5 whale means {p5:.3f}")


# ---------------------------------------------------------------- tests

def synthetic(effect, seed):
    rng = np.random.default_rng(seed)
    cases = []
    for d in DEV_DATES:
        for _ in range(25):
            prev = rng.uniform(400, 1000)
            n_other = int(rng.choice([0, 0, 0, 2, 10, 40]))
            cue = math.log1p(n_other)
            y = 200 + 0.7 * prev + effect * cue + rng.normal(0, 40)
            cases.append(dict(date=d, prev_max=prev, prev_dur=rng.uniform(30, 50),
                              surf_min=rng.uniform(5, 60), descent=rng.uniform(0.5, 2),
                              own=math.log1p(int(rng.choice([0, 1, 5]))), cue=cue,
                              n_other=n_other, y=y))
    return cases


def self_test():
    ok = True

    def check(name, cond):
        nonlocal ok
        print(f"  {'ok  ' if cond else 'FAIL'} {name}")
        ok &= bool(cond)

    fs = Fraction(10)
    # synthetic depth: surface, dive 1, surface, dive 2, surface
    p = np.concatenate([np.full(600, 2.0), np.linspace(2, 800, 3000), np.linspace(800, 2, 3000),
                        np.full(3000, 2.0), np.linspace(2, 600, 3000), np.linspace(600, 2, 3000),
                        np.full(600, 2.0)])
    dives = find_dives(p)
    check("two dives found", len(dives) == 2)
    d1, d2 = dives
    i = d2["i"]
    t0 = Fraction(i) / fs
    a = Fraction(d1["e"]) / fs

    def row(line, start, gaps, focal, n=None):
        gaps = [Fraction(g) for g in gaps]
        n = n or len(gaps) + 1
        known = n <= 40 and all(g > 0 for g in gaps)
        return dict(line=line, tag="x", n=n, gaps=gaps, start=Fraction(start),
                    end=Fraction(start) + sum(gaps, Fraction(0)) if known else None,
                    focal=focal)

    base = [row(1, a + 100, ["0.2"] * 4, 0), row(2, a + 200, ["0.2"] * 4, 1)]
    tr = TagRows(base)
    r, f = evaluate(d2, d1, p, fs, tr, set())
    check("baseline case retained", r is None and f["n_other"] == 1 and f["n_own"] == 1)
    # look-ahead: perturbing samples after i cannot change features
    q = p.copy()
    # smooth change after i (no jump), so only the outcome can move
    q[i + 1:] *= 1.05
    r2, f2 = evaluate(d2, d1, q, fs, tr, set())
    same = r2 is None and all(f[k] == f2[k] for k in BASE + ("cue",)) and \
        outcome(d2, q) != outcome(d2, p)
    check("sample after t0 cannot enter any feature", same)
    # coda ending after t0, and one running at t0, are not counted
    tr2 = TagRows(base + [row(3, t0 - Fraction(1, 2), ["0.2"] * 4, 0),
                          row(4, t0 + 1, ["0.2"] * 4, 0)])
    r3, f3 = evaluate(d2, d1, p, fs, tr2, set())
    check("running and later codas excluded from cue", r3 is None and f3["n_other"] == 1)
    # coda ending exactly at t0 counts
    tr3 = TagRows(base + [row(5, t0 - Fraction(8, 10), ["0.2"] * 4, 0)])
    check("coda ending at t0 counts", evaluate(d2, d1, p, fs, tr3, set())[1]["n_other"] == 2)
    # unknown end blocks; flagged row blocks even if not in the cue
    tr4 = TagRows(base + [row(6, a + 300, ["0.1"] * 40 + [], 0, n=45)])
    check("unknown-end row blocks", evaluate(d2, d1, p, fs, tr4, set())[0] == "coda end unknown")
    check("flagged wearer row blocks history", evaluate(d2, d1, p, fs, tr, {2})[0] == "duplicate in history")
    tr5 = TagRows(base + [row(7, t0 - Fraction(1, 2), ["0.2"] * 4, 1)])
    check("flagged running row blocks history", evaluate(d2, d1, p, fs, tr5, {7})[0] == "duplicate in history")
    tr6 = TagRows(base + [row(8, t0 + 50, ["0.2"] * 4, 1)])
    check("flagged row in dive marks target", evaluate(d2, d1, p, fs, tr6, {8})[1]["dup_target"])
    # selection path reasons
    check("first dive has no previous dive", evaluate(d1, None, p, fs, tr, set())[0] == "no previous dive")
    pg = p.copy()
    pg[i + 50] = np.nan
    check("NaN in dive is a glitch", evaluate(d2, d1, pg, fs, tr, set())[0] == "sensor glitch")
    pdeep = np.concatenate([np.full(100, 300.0), p])
    dd = find_dives(pdeep)
    check("dive at record start flagged", dd[0]["s"] is None and
          evaluate(dd[0], None, pdeep, fs, tr, set())[0] == "starts at record start")
    pinc = p[:d2["i"] + 500]
    di = find_dives(pinc)
    check("incomplete dive flagged", evaluate(di[1], di[0], pinc, fs, tr, set())[0] == "dive incomplete")
    # post hoc end recovery: positive gaps must sum to Duration
    def raw(line, n, vals, dur):
        allg = [Fraction(v) for v in vals] + [Fraction(0)] * (40 - len(vals))
        g = allg[:min(n - 1, 40)]
        return dict(line=line, n=n, gaps=g, all_gaps=allg, start=Fraction(10),
                    end=None, duration=Fraction(dur))
    rr = [raw(1, 4, ["0.2", "0", "0.3", "0.1"], "0.6"),      # recoverable
          raw(2, 4, ["0.2", "0", "0.3", "0.1"], "0.7"),      # sum disagrees
          raw(3, 5, ["0.2", "0", "0.3", "0.1"], "0.6")]      # too few gaps
    got, filled = recover_ends(rr, "gaps")
    check("gap recovery fills only a Duration-consistent row",
          filled == [1] and got[0]["end"] == Fraction("10.6") and got[1]["end"] is None)
    got, filled = recover_ends(rr, "duration")
    check("Duration variant fills every unknown end", filled == [1, 2, 3] and got[2]["end"] == Fraction("10.6"))
    # duplicate flags: both sides
    rows = [dict(line=1, tag="a", n=3, gaps=[Fraction("0.2"), Fraction("0.3")], focal=1, tdate="d"),
            dict(line=2, tag="b", n=3, gaps=[Fraction("0.2015"), Fraction("0.298")], focal=0, tdate="d"),
            dict(line=3, tag="b", n=3, gaps=[Fraction("0.2021"), Fraction("0.3")], focal=0, tdate="d")]
    check("duplicate flags both sides, exact 2 ms edge", flag_duplicates(rows) == {1, 2})
    # verdict direction
    v_up = verdict(synthetic(+60, 1), DEV_DATES, quiet=True)["verdict"]
    v_dn = verdict(synthetic(-60, 2), DEV_DATES, quiet=True)["verdict"]
    v_0 = verdict(synthetic(0, 3), DEV_DATES, quiet=True)["verdict"]
    check(f"planted deeper effect -> supported ({v_up})", v_up == "supported")
    check(f"planted shallower effect -> not supported ({v_dn})", v_dn != "supported")
    check(f"no effect -> not supported ({v_0})", v_0 != "supported")
    return ok


# ---------------------------------------------------------------- report

def report_counts(counts, cases):
    tot = Counter()
    for tag in sorted(counts):
        tot.update({k: v for k, v in counts[tag].items() if not k.startswith("_")})
    cand = sum(tot.values())
    print(f"Candidate dives past {DEEP:.0f} m on tags with sensors: {cand}")
    for k in REASONS:
        print(f"  {k:28s} {tot[k]}")
    assert sum(tot[k] for k in REASONS) == cand
    print(f"  reconciled: {' + '.join(str(tot[k]) for k in REASONS)} = {cand}")
    nos = sorted(t for t in counts if counts[t].get("_tag_no_sensor"))
    print(f"  tags without a sensor file (no dives can be formed): {', '.join(nos) or 'none'}")
    print("Per tag (retained / candidates):")
    for tag in sorted(counts):
        c = counts[tag]
        n = sum(v for k, v in c.items() if not k.startswith("_"))
        if n:
            print(f"  {tag}: {c['retained']}/{n}")


def describe(cases, title):
    print(title)
    by = defaultdict(list)
    for c in cases:
        by[c["date"]].append(c)
    print("  date        dives  cue  med_depth_cue  med_depth_nocue  tags")
    for d in sorted(by):
        cs = by[d]
        a = [c["y"] for c in cs if c["n_other"] > 0]
        b = [c["y"] for c in cs if c["n_other"] == 0]
        fa = f"{np.median(a):.0f}" if a else "-"
        fb = f"{np.median(b):.0f}" if b else "-"
        print(f"  {d}  {len(cs):5d} {len(a):4d}  {fa:>13s}  {fb:>15s}  "
              f"{','.join(sorted({c['tag'] for c in cs}))}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", type=Path)
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--details", action="store_true")
    ap.add_argument("--cases", type=Path)
    a = ap.parse_args()
    if a.test:
        print("Self-tests")
        if not self_test():
            sys.exit(1)
    hashes = manifest()
    rows, tagdate = load_codas(a.root, hashes)
    flagged = flag_duplicates(rows)
    print(f"S19A rows {len(rows)}; cross-view duplicate rule flags {len(flagged)} rows")
    print("Tag dates (from S01 Date): " + ", ".join(f"{t} {tagdate[t]}" for t in sorted(tagdate)))
    allcases, counts = build(a.root, hashes, rows, tagdate, flagged)
    report_counts(counts, allcases)
    cases = [c for c in allcases if not c["blocked_target"]]
    nb = sum(c["blocked_target"] for c in allcases)
    print(f"Duplicate rule removed {counts_total(counts, 'duplicate in history')} dives in history "
          f"and {nb} in the target window")
    dev = [c for c in cases if c["date"] in DEV_DATES]
    later = [c for c in cases if c["date"] not in DEV_DATES]
    later_dates = tuple(sorted({c["date"] for c in later}))
    describe(dev, "Development dates (retained dives; depth in m; 'cue' = >=1 annotated non-wearer coda)")
    describe(later, "Later dates (spent; secondary)")
    print("\nPRIMARY (development dates, leave one date out)")
    info = verdict(cases, DEV_DATES)
    print("  folds: date  n  cue_dives  gain  cue_coef")
    for f in info["folds"]:
        print(f"    {f['date']} {f['n']:3d} {f['cue_n']:3d} {f['gain']:+10.3f} {f['coef']:+8.3f}")
    mb = gain([q for q in info["preds"]])
    ys = np.array([q["c"]["y"] for q in info["preds"]])
    pb = np.array([q["pb"] for q in info["preds"]])
    pf = np.array([q["pf"] for q in info["preds"]])
    print(f"  held-out MSE baseline {np.mean((ys - pb) ** 2):.6f}, with cue {np.mean((ys - pf) ** 2):.6f} "
          f"(MAE {np.mean(np.abs(ys - pb)):.2f} vs {np.mean(np.abs(ys - pf)):.2f} m); gain {mb:+.6f}")
    rn = [q["c"]["y"] - q["pb"] for q in info["preds"] if q["c"]["cue"] == 0]
    print(f"  mean baseline residual: cue dives {info['res']:+.2f} m (n={info['ncue']}), "
          f"no annotated non-wearer coda {np.mean(rn):+.2f} m (n={len(rn)})")
    rc = [q["c"]["y"] - q["pb"] for q in info["preds"] if q["c"]["cue"] > 0]
    print(f"  cue dives deeper than the baseline forecast: {sum(r > 0 for r in rc)} of {len(rc)}; "
          f"on sw061b: {sum(q['c']['tag'] == '061b' for q in info['preds'] if q['c']['cue'] > 0)} of {len(rc)}")
    lo, hi, sk = bootstrap(info["preds"], DEV_DATES)
    print(f"  date bootstrap 95% of (cue - no-cue) residual: {lo:+.2f} to {hi:+.2f} m ({sk} draws skipped)")
    print(f"  PRIMARY verdict: {info['verdict']}")

    print("\nSENSITIVITY (not verdict gates)")
    for title, cs, cue in (
            ("binary cue (n_other >= 1)", [dict(c, bcue=float(c['n_other'] > 0)) for c in cases], "bcue"),
            ("annotated surface intervals only", [c for c in cases if c["any_coda"]], "cue"),
            ("without the target-window duplicate block", allcases, "cue"),
            ("placebo: non-wearer codas after the dive", cases, "placebo")):
        print(f" {title}")
        verdict(cs, DEV_DATES, cue)
    paired_target_event(allcases, cases, rows, flagged)
    g3_breakdown(cases, info)
    dose_within_cue(cases, info, rows)
    time_of_day(cases, info, a.root, hashes)
    power_note(info)
    print("\nPOST HOC SENSITIVITY: recovered coda ends (added after the #428 review; "
          "not a verdict gate, the frozen rule above stays primary)")
    for mode, title in (("gaps", "first n-1 strictly positive ICIs, only where their sum equals Duration"),
                        ("duration", "TsTo + Duration for every unknown end")):
        rr, filled = recover_ends(rows, mode)
        acs, _ = build(a.root, hashes, rr, tagdate, flagged, excluded=[])
        cs = [c for c in acs if not c["blocked_target"]]
        ndev = sum(c["date"] in DEV_DATES for c in cs)
        new = sorted((c["date"], c["tag"], c["k"], round(c["t0"], 1), c["n_other"], c["n_own"], round(c["y"], 2))
                     for c in cs if (c["tag"], c["k"]) not in {(x["tag"], x["k"]) for x in cases})
        print(f" {title}: {len(filled)} of {sum(r['end'] is None for r in rows)} unknown ends filled; "
              f"{ndev} development dives")
        unresolved = sorted(r["line"] for r in rr if r["end"] is None)
        print(f"  rows still unknown: {', '.join(map(str, unresolved)) or 'none'}")
        for x in new:
            print(f"  added dive: date {x[0]} tag {x[1]} k {x[2]} t0 {x[3]} s, "
                  f"{x[4]} other / {x[5]} own codas, max {x[6]} m")
        si = verdict(cs, DEV_DATES)
        print(f"  verdict would {'change to ' + si['verdict'] if si['verdict'] != info['verdict'] else 'stay ' + info['verdict']}")
    print("\nSECONDARY transfer (train all development dates, test later dates; spent)")
    tr = [c for c in cases if c["date"] in DEV_DATES]
    if later:
        Xb, y = matrix(tr, BASE)
        Xf, _ = matrix(tr, BASE + ("cue",))
        mb_, mf_ = ridge_fit(Xb, y), ridge_fit(Xf, y)
        Tb, ty = matrix(later, BASE)
        Tf, _ = matrix(later, BASE + ("cue",))
        pb2, pf2 = ridge_predict(mb_, Tb), ridge_predict(mf_, Tf)
        g = float(np.mean((ty - pb2) ** 2) - np.mean((ty - pf2) ** 2))
        rc = [yy - b for yy, b, c in zip(ty, pb2, later) if c["n_other"] > 0]
        print(f"  {len(later)} dives on {len(later_dates)} dates, {len(rc)} cue dives; gain {g:+.4f} m^2; "
              f"cue coef {mf_['w'][-1]:+.3f}; mean cue-dive residual "
              f"{(np.mean(rc) if rc else float('nan')):+.2f} m")
        print(f"  MSE baseline {np.mean((ty - pb2) ** 2):.6f}, with cue {np.mean((ty - pf2) ** 2):.6f}")
        for c, yy, b, f_ in zip(later, ty, pb2, pf2):
            if c["n_other"] > 0:
                print(f"  cue dive {c['date']} {c['tag']} k {c['k']} t0 {c['t0']:.1f} s: {c['n_other']} other / "
                      f"{c['n_own']} own, max {yy:.2f} m (baseline {b:.1f}, with cue {f_:.1f})")
        old = [i for i, c in enumerate(later) if c["tag"] != "103a"]
        go = float(np.mean((ty[old] - pb2[old]) ** 2) - np.mean((ty[old] - pf2[old]) ** 2))
        print(f"  earlier version, without 103a (not pinned before the #428 review): "
              f"{len(old)} dives, gain {go:+.4f} m^2")
    if a.details:
        print("\nDETAILS (development held-out predictions)")
        print("  date tag k t0_s n_other n_own surf_min prev_max y pred_base pred_cue placebo_n")
        for q in sorted(info["preds"], key=lambda q: (q["c"]["date"], q["c"]["tag"], q["c"]["k"])):
            c = q["c"]
            print(f"  {c['date']} {c['tag']} {c['k']} {c['t0']:.1f} {c['n_other']} {c['n_own']} "
                  f"{c['surf_min']:.1f} {c['prev_max']:.1f} {c['y']:.1f} {q['pb']:.1f} {q['pf']:.1f} {c['placebo_n']}")
    if a.details:
        print("\nEXCLUDED dives whose surface interval holds annotated non-wearer codas")
        print("  date tag k reason n_other_started n_own_started")
        for e in sorted(EXCLUDED):
            print("  " + " ".join(str(x) for x in e))
    if a.cases:
        with a.cases.open("w") as f:
            f.write("tag\tk\tdate\tt0\tn_other\tn_own\tprev_max\tprev_dur\tsurf_min\tdescent\ty\tblocked\tpb\tpf\n")
            pr = {(q["c"]["tag"], q["c"]["k"]): q for q in info["preds"]}
            for c in sorted(allcases, key=lambda c: (c["tag"], c["k"])):
                q = pr.get((c["tag"], c["k"]))
                f.write(f"{c['tag']}\t{c['k']}\t{c['date']}\t{c['t0']:.1f}\t{c['n_other']}\t{c['n_own']}\t"
                        f"{c['prev_max']:.6f}\t{c['prev_dur']:.6f}\t{c['surf_min']:.6f}\t{c['descent']:.6f}\t"
                        f"{c['y']:.6f}\t{int(c['blocked_target'])}\t"
                        f"{'' if q is None else format(q['pb'], '.6f')}\t{'' if q is None else format(q['pf'], '.6f')}\n")


def counts_total(counts, key):
    return sum(c[key] for c in counts.values())


if __name__ == "__main__":
    main()
