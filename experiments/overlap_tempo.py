"""Does the tag wearer click more slowly when it starts a coda into another whale's clicking?

Implements experiments/overlap-tempo-plan.md. Standard library only:

    python3 -I experiments/overlap_tempo.py "$D" [--test] [--cases FILE]
    python3 -I experiments/overlap_tempo.py --test

D holds S01/DominicaCodas.csv and S19A/dswp-2014-2016-retagged-maor-2025.csv,
checked against experiments/overlap-tempo.sha256.
"""
import argparse
import bisect
import csv
import hashlib
import math
import random
import statistics
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

S19A = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
S01 = "S01/DominicaCodas.csv"
SEED = 20261221
TOL = Fraction(2, 1000)          # duplicate rule: every gap within 2 ms
CUE_W = Fraction(1, 2)           # cue window [t0 - 1/2, t0]
PL_LO, PL_HI = Fraction(7, 2), Fraction(3)   # placebo [t0 - 7/2, t0 - 3]
BASE_W = Fraction(60)            # own baseline must end in [t0 - 60, t0]
SHUFFLES, BOOT, POWER_REPS, POWER_SHUF = 10000, 2000, 20, 500
EFFECT = math.log(1.05)
# Post hoc (added after review of #435, not in the frozen plan):
BOOT_SEEDS, BIG_BOOT, BIG_SHUFFLES = 200, 200000, 100000   # seed-stability check
DET_REPS = 100                   # detectable-effect check
Q_SHUFFLES = 10000               # per-tag heterogeneity check
MISS_R = Fraction(3, 2)          # missed-click screens: a gap >= 1.5x the reference
REASONS = ("target end unknown", "too few clicks", "duplicate in target",
           "wearer already calling", "no recent own baseline", "cue unknown",
           "duplicate in history", "retained")


# ---------------------------------------------------------------- inputs

def manifest():
    out = {}
    for line in Path(__file__).with_name("overlap-tempo.sha256").read_text().splitlines():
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


def make_row(line, tag, n, gap_strings, start, focal, date=None, recover=False):
    """One coda. `clicks` holds the click times that are known: the onset
    and the stored gaps up to the first non-positive one. `end` is the
    last click only if every click is known (n <= 40, all gaps > 0).
    Post hoc `recover` (the gap recovery of #388, not in the plan): if a
    row with n <= 40 has a non-positive gap among its first n - 1, use the
    first n - 1 positive gaps anywhere in the 40 columns when that many
    exist; otherwise keep the frozen rule."""
    gaps = [Fraction(g) for g in gap_strings[:min(n - 1, 40)]]
    if recover and n <= 40 and any(g <= 0 for g in gaps):
        pos = [Fraction(g) for g in gap_strings if Fraction(g) > 0]
        if len(pos) >= n - 1:
            gaps = pos[:n - 1]
    start = Fraction(start)
    clicks = [start]
    for g in gaps:
        if g <= 0:
            break
        clicks.append(clicks[-1] + g)
    known = n <= 40 and len(clicks) == n
    return dict(line=line, tag=tag, n=n, gaps=gaps, start=start,
                gaps0=[Fraction(g) for g in gap_strings[:min(n - 1, 40)]],
                clicks=clicks, end=clicks[-1] if known else None,
                focal=focal, date=date)


def load(root, hashes, recover=False):
    dates = {}
    with checked(root, S01, hashes).open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            dates[r["codaNUM2018"]] = iso(r["Date"])
    rows = []
    with checked(root, S19A, hashes).open(encoding="utf-8-sig", newline="") as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            n = int(r["nClicks"])
            focal = {"1.0": 1, "0.0": 0}.get(r["Focal"].strip())
            rows.append(make_row(line, r["Tag"], n,
                                 [r[f"ICI{j}"] for j in range(1, 41)],
                                 r["TsTo"], focal, dates.get(r["codaNUM2018"]), recover))
            rows[-1]["rec"], rows[-1]["bout"] = r["REC"], r["Bout"]   # reporting only
    tagdate = {}
    for t in sorted({r["tag"] for r in rows}):
        c = Counter(r["date"] for r in rows if r["tag"] == t and r["date"])
        tagdate[t] = c.most_common(1)[0][0] if c else None
    for r in rows:
        r["tdate"] = tagdate[r["tag"]]
    return rows, tagdate


def flag_duplicates(rows):
    """A wearer row matched (same click count, every stored gap within
    2 ms) on another tag of the same date flags both rows."""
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
                if b["tag"] == a["tag"] or b["n"] != a["n"] or len(b["gaps"]) != len(a["gaps"]):
                    continue
                if all(abs(x - y) <= TOL for x, y in zip(a["gaps"], b["gaps"])):
                    flagged.add(a["line"])
                    flagged.add(b["line"])
    return flagged


# ---------------------------------------------------------------- selection

class Tag(list):
    def __init__(self, rows):
        super().__init__(sorted(rows, key=lambda r: (r["start"], r["line"])))
        self.starts = [r["start"] for r in self]

    def started(self, lo, hi):
        """Rows with lo <= start < hi."""
        return self[bisect.bisect_left(self.starts, lo):bisect.bisect_left(self.starts, hi)]


def has_click(r, lo, hi):
    return any(lo <= k <= hi for k in r["clicks"])


def window_state(tag, t0, lo, hi, before):
    """1 if a non-wearer row that started before `before` has a known
    click in [lo, hi]; 0 if none and nothing unknown could still fall
    there; None if an unknown-end row could. Uses rows started before
    `before` <= t0 only, and their clicks up to `hi` <= t0."""
    state, unknown = 0, False
    for r in tag.started(t0 - BASE_W, before):
        if r["focal"] != 0:
            continue
        if has_click(r, lo, hi):
            state = 1
        elif r["end"] is None and r["clicks"][-1] < hi:
            unknown = True
    if state == 1:
        return 1
    return None if unknown else 0


def unsettled_rows(tag, t0):
    """Post hoc per-row reading of step 6: an unknown-end non-wearer row
    started in [t0 - 60, t0) whose own known clicks neither fall in nor
    pass the cue window, or (if it started before t0 - 3) the placebo
    window. Other rows' clicks are not allowed to settle it."""
    for r in tag.started(t0 - BASE_W, t0):
        if r["focal"] != 0 or r["end"] is not None:
            continue
        if not has_click(r, t0 - CUE_W, t0) and r["clicks"][-1] < t0:
            return True
        if (r["start"] < t0 - PL_HI and not has_click(r, t0 - PL_LO, t0 - PL_HI)
                and r["clicks"][-1] < t0 - PL_HI):
            return True
    return False


def evaluate(x, tag, flagged, reading=()):
    """(reason, None) or ("retained", case dict) for one wearer row.
    `reading` (post hoc, see the result page's plan clarifications) may
    hold "literal4" (step 4 over every earlier wearer row, however old) and
    "literal6" (step 6 judged row by row). The default is the frozen
    implementation: step 4 over wearer rows started in [t0 - 60, t0) and
    step 6 as "the cue or placebo is still unsettled"."""
    if x["end"] is None:
        return "target end unknown", None
    if x["n"] < 3:
        return "too few clicks", None
    if x["line"] in flagged:
        return "duplicate in target", None
    t0 = x["start"]
    earlier = [r for r in tag.started(t0 - BASE_W, t0) if r is not x]
    calling = (tag[:bisect.bisect_left(tag.starts, t0)] if "literal4" in reading else earlier)
    for w in calling:
        if w is not x and w["focal"] == 1 and (w["end"] is None or w["end"] > t0):
            return "wearer already calling", None
    base = [w for w in earlier if w["focal"] == 1 and w["n"] == x["n"] and
            w["end"] is not None and t0 - BASE_W <= w["end"] <= t0]
    if not base:
        return "no recent own baseline", None
    b = max(base, key=lambda w: (w["end"], w["start"], w["line"]))
    cue = window_state(tag, t0, t0 - CUE_W, t0, t0)
    # post hoc recognition variant: a qualifying series also has its second
    # click marked by t0 (that second click may be older than t0 - 1/2)
    cue2 = int(any(r["focal"] == 0 and has_click(r, t0 - CUE_W, t0) and
                   len(r["clicks"]) >= 2 and r["clicks"][1] <= t0
                   for r in tag.started(t0 - BASE_W, t0)))
    plac = window_state(tag, t0, t0 - PL_LO, t0 - PL_HI, t0 - PL_HI)
    if cue is None or plac is None or ("literal6" in reading and unsettled_rows(tag, t0)):
        return "cue unknown", None
    hist = {b["line"]}
    hist |= {r["line"] for r in tag.started(b["start"], t0)}
    hist |= {r["line"] for r in tag.started(t0 - BASE_W, t0) if has_click(r, t0 - PL_LO, t0)}
    if hist & flagged:
        return "duplicate in history", None
    mt = sum(x["gaps"], Fraction(0)) / (x["n"] - 1)
    mb = sum(b["gaps"], Fraction(0)) / (b["n"] - 1)
    inside = any(r["focal"] == 0 and has_click(r, t0 + Fraction(1, 10**9), x["end"])
                 for r in tag.started(t0 - BASE_W, x["end"] + Fraction(1, 10**9)))
    # post hoc diagnostics: another voice clicks in (t0, t0 + 0.3]; the
    # baseline's own cue state at its first click
    early = any(r["focal"] == 0 and has_click(r, t0 + Fraction(1, 10**9), t0 + Fraction(3, 10))
                for r in tag.started(t0 - BASE_W, t0 + Fraction(3, 10) + Fraction(1, 10**9)))
    bcue = window_state(tag, b["start"], b["start"] - CUE_W, b["start"], b["start"])
    return "retained", dict(tag=x["tag"], line=x["line"], date=x.get("tdate"), n=x["n"],
                            cue=cue, plac=plac, cue2=cue2, y=math.log(mt) - math.log(mb),
                            base_line=b["line"], inside=inside, early=early, bcue=bcue,
                            rec=x.get("rec"), bout=x.get("bout"),
                            tgaps=list(x["gaps"]), bgaps=list(b["gaps"]))


def select(rows, flagged, reading=()):
    tags = defaultdict(list)
    for r in rows:
        tags[r["tag"]].append(r)
    tags = {t: Tag(v) for t, v in tags.items()}
    table = defaultdict(Counter)
    cases = []
    for t in sorted(tags):
        for x in tags[t]:
            if x["focal"] != 1:
                continue
            reason, case = evaluate(x, tags[t], flagged, reading)
            table[t][reason] += 1
            if case:
                cases.append(case)
    return table, cases


# ---------------------------------------------------------------- models

def solve(A, v):
    """Gaussian elimination with partial pivoting; None if singular."""
    k = len(v)
    M = [list(A[i]) + [v[i]] for i in range(k)]
    for c in range(k):
        p = max(range(c, k), key=lambda i: abs(M[i][c]))
        if abs(M[p][c]) < 1e-12:
            return None
        M[c], M[p] = M[p], M[c]
        for i in range(k):
            if i != c:
                f = M[i][c] / M[c][c]
                M[i] = [a - f * bb for a, bb in zip(M[i], M[c])]
    return [M[i][k] / M[i][i] for i in range(k)]


def design(c, cols):
    return [1.0] + [float(c[k]) for k in cols]


def fit(cases, ys, cols):
    k = len(cols) + 1
    A = [[0.0] * k for _ in range(k)]
    v = [0.0] * k
    for c, y in zip(cases, ys):
        x = design(c, cols)
        for i in range(k):
            v[i] += x[i] * y
            for j in range(k):
                A[i][j] += x[i] * x[j]
    return solve(A, v)


MODELS = {"M0": (), "M1": ("cue",), "Mp": ("plac",), "M2": ("plac", "cue")}


def lodo(cases, ys):
    """Held-out squared errors per model and per-fold cue coefficients."""
    dates = sorted({c["date"] for c in cases})
    err = {m: [0.0] * len(cases) for m in MODELS}
    fold_b = {}
    for d in dates:
        tr = [i for i, c in enumerate(cases) if c["date"] != d]
        te = [i for i, c in enumerate(cases) if c["date"] == d]
        for m, cols in MODELS.items():
            w = fit([cases[i] for i in tr], [ys[i] for i in tr], cols)
            for i in te:
                if w is None:
                    err[m][i] = float("nan")
                else:
                    pred = sum(a * b for a, b in zip(w, design(cases[i], cols)))
                    err[m][i] = (ys[i] - pred) ** 2
            if m == "M1":
                fold_b[d] = None if w is None else w[1]
    return dates, err, fold_b


def mean(v):
    return sum(v) / len(v) if v else float("nan")


def delta(cases, ys, cue=None):
    cue = cue or [c["cue"] for c in cases]
    a = [y for y, q in zip(ys, cue) if q == 1]
    b = [y for y, q in zip(ys, cue) if q == 0]
    return mean(a) - mean(b)


def permutation_p(cases, ys, shuffles, rng):
    if shuffles <= 0:
        return None
    obs = delta(cases, ys)
    by_tag = defaultdict(list)
    for i, c in enumerate(cases):
        by_tag[c["tag"]].append(i)
    cue = [c["cue"] for c in cases]
    hits = 0
    for _ in range(shuffles):
        perm = list(cue)
        for idx in by_tag.values():
            vals = [cue[i] for i in idx]
            rng.shuffle(vals)
            for i, v in zip(idx, vals):
                perm[i] = v
        if delta(cases, ys, perm) >= obs - 1e-15:
            hits += 1
    return (1 + hits) / (1 + shuffles)


def gates(cases, ys, shuffles, rng, report=None):
    dates, err, fold_b = lodo(cases, ys)
    w1 = fit(cases, ys, MODELS["M1"])
    w2 = fit(cases, ys, MODELS["M2"])
    b_all = None if w1 is None else w1[1]
    mse = {m: mean(e) for m, e in err.items()}
    g1 = b_all is not None and b_all > 0 and all(b is not None and b > 0 for b in fold_b.values())
    gain1 = mse["M0"] - mse["M1"]
    per = {}
    for d in dates:
        idx = [i for i, c in enumerate(cases) if c["date"] == d]
        ncue = sum(cases[i]["cue"] for i in idx)
        per[d] = (len(idx), ncue, mean([err["M0"][i] for i in idx]) - mean([err["M1"][i] for i in idx]))
    elig = [d for d in dates if per[d][1] >= 3]
    wins = sum(per[d][2] > 0 for d in elig)
    g2 = gain1 > 0 and len(elig) > 0 and wins * 2 >= len(elig)
    p = permutation_p(cases, ys, shuffles, rng)
    g3 = p is not None and p <= 0.05
    gain2 = mse["Mp"] - mse["M2"]
    b2 = None if w2 is None else w2[2]
    g4 = gain2 > 0 and b2 is not None and b2 > 0
    cue_by_tag = Counter(c["tag"] for c in cases if c["cue"] == 1)
    dom = max(sorted(cue_by_tag), key=lambda t: cue_by_tag[t]) if cue_by_tag else None
    dom_date = next(c["date"] for c in cases if c["tag"] == dom) if dom else None
    keep = [i for i, c in enumerate(cases) if c["date"] != dom_date]
    rc, ry = [cases[i] for i in keep], [ys[i] for i in keep]
    if len({c["date"] for c in rc}) >= 2:
        _, err5, _ = lodo(rc, ry)
        gain5 = mean(err5["M0"]) - mean(err5["M1"])
        w5 = fit(rc, ry, MODELS["M1"])
        b5 = None if w5 is None else w5[1]
    else:
        gain5, b5 = float("nan"), None
    g5 = gain5 > 0 and b5 is not None and b5 > 0
    res = dict(G1=g1, G2=g2, G3=g3, G4=g4, G5=g5, b_all=b_all, fold_b=fold_b,
               mse=mse, gain1=gain1, gain2=gain2, b2=b2, per=per, elig=elig, wins=wins,
               p=p, delta=delta(cases, ys), dom=dom, dom_date=dom_date,
               dom_cues=cue_by_tag.get(dom, 0), gain5=gain5, b5=b5)
    res["supported"] = all(res[g] for g in ("G1", "G2", "G3", "G4", "G5"))
    return res


def shuffled_within_tag(cases, ys, rng):
    out = list(ys)
    by_tag = defaultdict(list)
    for i, c in enumerate(cases):
        by_tag[c["tag"]].append(i)
    for idx in by_tag.values():
        vals = [ys[i] for i in idx]
        rng.shuffle(vals)
        for i, v in zip(idx, vals):
            out[i] = v
    return out


def power(cases, ys, sign, rng):
    passes = supported = 0
    for _ in range(POWER_REPS):
        syn = shuffled_within_tag(cases, ys, rng)
        syn = [y + sign * EFFECT * c["cue"] for y, c in zip(syn, cases)]
        g = gates(cases, syn, POWER_SHUF, rng)
        passes += g["G1"] and g["G2"] and g["G3"] and g["G5"]
        supported += g["supported"]
    return passes / POWER_REPS, supported


def bootstrap(cases, ys, rng):
    dates = sorted({c["date"] for c in cases})
    by = defaultdict(list)
    for c, y in zip(cases, ys):
        by[c["date"]].append((c["cue"], y))
    vals = []
    while len(vals) < BOOT:
        pick = [rng.choice(dates) for _ in dates]
        a = [y for d in pick for q, y in by[d] if q == 1]
        b = [y for d in pick for q, y in by[d] if q == 0]
        if a and b:
            vals.append(mean(a) - mean(b))
    vals.sort()
    return vals[int(0.025 * BOOT)], vals[int(0.975 * BOOT) - 1]


def frozen_score(cases):
    """The frozen gates, bootstrap, power checks and verdict, with the
    published seeds."""
    ys = [c["y"] for c in cases]
    rng = random.Random(SEED)
    g = gates(cases, ys, SHUFFLES, rng)
    ci = bootstrap(cases, ys, rng)
    pw, _ = power(cases, ys, +1, random.Random(SEED + 1))
    rev = power(cases, ys, -1, random.Random(SEED + 2))
    refuted = pw >= 0.8 and ((g["b_all"] is not None and g["b_all"] <= 0) or g["gain1"] <= 0
                             or (g["p"] is not None and g["p"] > 0.05))
    verdict = "supported" if g["supported"] else ("refuted" if refuted else "inconclusive")
    return g, ci, pw, rev, verdict


def pct(x):
    return 100 * (math.exp(x) - 1)


# ---------------------------------------------------------------- post hoc sensitivities
#
# Added after the automated review of #435 and after the frozen score was
# known. They are not part of the plan, cannot change its verdict and are
# reported beside the primary numbers only.

def median(v):
    v = sorted(v)
    k = len(v)
    return v[k // 2] if k % 2 else (v[k // 2 - 1] + v[k // 2]) / 2


def missed_click_flags(c):
    """Two post hoc screens for a click lost (or added) under overlap.
    `median`: a target gap >= 1.5x the baseline's median gap (a lost
    interior click merges two gaps into one long one). `pairwise`: at
    the same position, a target gap >= 1.5x or <= 1/1.5 of the baseline
    gap (a lost or extra click in either coda shifts the pattern)."""
    t, b = c["tgaps"], c["bgaps"]
    med = max(t) >= MISS_R * median(b)
    pair = any(x >= MISS_R * y or y >= MISS_R * x for x, y in zip(t, b))
    return med, pair


def variant(label, cases, rng, out=print):
    """Delta, date bootstrap, M0/M1 held-out MSE and p for a variant case set
    (post hoc; the frozen verdict is not recomputed from it)."""
    ys = [c["y"] for c in cases]
    ncue = sum(c["cue"] for c in cases)
    g = gates(cases, ys, SHUFFLES, rng)
    lo, hi = bootstrap(cases, ys, rng)
    out(f"  {label}: cases {len(cases)}, cue {ncue}; Delta {g['delta']:+.6f} "
        f"({pct(g['delta']):+.2f}%, date bootstrap {pct(lo):+.2f}% to {pct(hi):+.2f}%); "
        f"M0 {g['mse']['M0']:.8f}, M1 {g['mse']['M1']:.8f}, gain {g['gain1']:+.3e}; "
        f"b {g['b_all']:+.6f}, folds b>0 "
        f"{sum(1 for b in g['fold_b'].values() if b is not None and b > 0)}/{len(g['fold_b'])}; "
        f"p {g['p']:.4f}; without {g['dom_date']} gain {g['gain5']:+.3e}")
    return g


def plan_reading_section(rows, flagged):
    """Post hoc: the frozen counts rest on two readings of the plan that its
    text does not state (pointed out by @siriusfreak in review of #435)."""
    print("\nPlan clarifications: literal readings of steps 4 and 6 (post hoc sensitivity)")
    print("Frozen implementation: step 4 counts only wearer rows started in [t0 - 60, t0);")
    print("step 6 excludes only when the cue or placebo is still unsettled after all rows.")
    for label, reading in (("literal step 4", ("literal4",)),
                           ("literal step 6", ("literal6",)),
                           ("literal steps 4 and 6", ("literal4", "literal6"))):
        table, cs = select(rows, flagged, reading)
        total = Counter()
        for c in table.values():
            total += c
        by4 = Counter(t for t, c in table.items() for _ in range(c["wearer already calling"]))
        g, (lo, hi), pw, (rp, rs), verdict = frozen_score(cs)
        print(f"  {label}: " + ", ".join(f"{r} {total[r]}" for r in REASONS))
        print(f"    wearer already calling by tag: " +
              ", ".join(f"{t} {k}" for t, k in sorted(by4.items())))
        print(f"    cue {sum(c['cue'] for c in cs)}; Delta {g['delta']:+.6f} ({pct(g['delta']):+.2f}%, "
              f"date bootstrap {pct(lo):+.2f}% to {pct(hi):+.2f}%); M0 {g['mse']['M0']:.8f}, "
              f"M1 {g['mse']['M1']:.8f}, gain {g['gain1']:+.3e}; folds b>0 "
              f"{sum(1 for b in g['fold_b'].values() if b is not None and b > 0)}/{len(g['fold_b'])}; "
              f"p {g['p']:.4f}; gain(M2 over Mp) {g['gain2']:+.3e}; without {g['dom_date']} "
              f"gain {g['gain5']:+.3e}; " + " ".join(f"{k} {'pass' if g[k] else 'fail'}"
                                                     for k in ("G1", "G2", "G3", "G4", "G5")))
        print(f"    power {pw:.0%}, reverse supported {rs} of {POWER_REPS}; verdict {verdict}")


def date_bootstrap(cases, rng, boot):
    """The frozen date-cluster bootstrap (same resampling as `bootstrap`)
    from per-date sums, so many resamples are cheap. Returns sorted Deltas."""
    dates = sorted({c["date"] for c in cases})
    sums = {d: [0, 0.0, 0, 0.0] for d in dates}
    for c in cases:
        s = sums[c["date"]]
        if c["cue"]:
            s[0] += 1
            s[1] += c["y"]
        else:
            s[2] += 1
            s[3] += c["y"]
    vals = []
    while len(vals) < boot:
        n1 = s1 = n0 = s0 = 0
        for d in [rng.choice(dates) for _ in dates]:
            a = sums[d]
            n1, s1, n0, s0 = n1 + a[0], s1 + a[1], n0 + a[2], s0 + a[3]
        if n1 and n0:
            vals.append(s1 / n1 - s0 / n0)
    vals.sort()
    return vals


def random_parts_section(cases):
    """Post hoc (review by @siriusfreak): the published bootstrap bound and
    permutation p come from one seed. Report seed-stable versions."""
    print("\nSeed stability of the random parts (post hoc; frozen values above are unchanged)")
    ys = [c["y"] for c in cases]
    los, his = [], []
    for k in range(BOOT_SEEDS):
        v = date_bootstrap(cases, random.Random(SEED + 1000 + k), BOOT)
        los.append(v[int(0.025 * BOOT)])
        his.append(v[int(0.975 * BOOT) - 1])
    print(f"  date bootstrap 95% over {BOOT_SEEDS} seeds x {BOOT} resamples: lower median "
          f"{pct(median(los)):+.2f}% (range {pct(min(los)):+.2f}% to {pct(max(los)):+.2f}%), "
          f"upper median {pct(median(his)):+.2f}% (range {pct(min(his)):+.2f}% to {pct(max(his)):+.2f}%)")
    v = date_bootstrap(cases, random.Random(SEED + 900), BIG_BOOT)
    print(f"  one run of {BIG_BOOT} resamples: {pct(v[int(0.025 * BIG_BOOT)]):+.2f}% to "
          f"{pct(v[int(0.975 * BIG_BOOT) - 1]):+.2f}%; bootstrap SD of Delta {statistics.pstdev(v):.6f}")
    p = permutation_p(cases, ys, BIG_SHUFFLES, random.Random(SEED + 40))
    print(f"  within-tag permutation p with {BIG_SHUFFLES} shuffles: {p:.4f}")
    return statistics.pstdev(v)


def detectable_section(cases, boot_sd):
    """Post hoc (review by @siriusfreak): what size of slowdown could this
    sample detect? The frozen power check planted only +5%."""
    print("\nDetectable effect (post hoc; the frozen power check planted +5% only)")
    by = defaultdict(lambda: ([], []))
    for c in cases:
        by[c["date"]][c["cue"]].append(c["y"])
    dd = [mean(v[1]) - mean(v[0]) for _, v in sorted(by.items()) if v[0] and v[1]]
    sd = statistics.stdev(dd)
    se = sd / math.sqrt(len(dd))
    z80, z1, z2 = 0.8416212335729143, 1.6448536269514722, 1.959963984540054
    print(f"  per-date Delta over {len(dd)} dates with both groups: SD {sd:.6f}, SE {se:.6f}")
    print(f"  80% power, date SE: one-sided {pct((z1 + z80) * se):+.2f}%, two-sided "
          f"{pct((z2 + z80) * se):+.2f}%; bootstrap SE {boot_sd:.6f}: one-sided "
          f"{pct((z1 + z80) * boot_sd):+.2f}%, two-sided {pct((z2 + z80) * boot_sd):+.2f}%")
    ys = [c["y"] for c in cases]
    for k, eff in enumerate((1.01, 1.02, 1.03, 1.05)):
        rng = random.Random(SEED + 50 + k)
        gates_pass = perm_pass = 0
        for _ in range(DET_REPS):
            syn = [y + math.log(eff) * c["cue"] for y, c in zip(shuffled_within_tag(cases, ys, rng), cases)]
            g = gates(cases, syn, POWER_SHUF, rng)
            gates_pass += g["G1"] and g["G2"] and g["G3"] and g["G5"]
            perm_pass += g["G3"]
        print(f"  planted +{100 * (eff - 1):.0f}% on within-tag shuffled y, {DET_REPS} replicates: "
              f"G1-G3,G5 pass {gates_pass / DET_REPS:.2f}; permutation p <= 0.05 {perm_pass / DET_REPS:.2f}")


def tag_q(cases, cue, least):
    """Cochran's Q of per-tag Delta (inverse-variance weights) over tags with
    at least `least` cases in each group; also the number of negative tags."""
    by = defaultdict(lambda: ([], []))
    for c, q in zip(cases, cue):
        by[c["tag"]][q].append(c["y"])
    ds, ws = [], []
    for t in sorted(by):
        a, b = by[t][1], by[t][0]
        if len(a) >= least and len(b) >= least:
            v = statistics.variance(a) / len(a) + statistics.variance(b) / len(b)
            ds.append(mean(a) - mean(b))
            ws.append(1 / v)
    pooled = sum(w * d for w, d in zip(ws, ds)) / sum(ws)
    return sum(w * (d - pooled) ** 2 for w, d in zip(ws, ds)), len(ds), sum(d < 0 for d in ds)


def diagnostics_section(cases):
    """Post hoc diagnostics suggested by @siriusfreak; same recordings, not tests."""
    print("\nPost hoc diagnostics (added after review; not in the frozen plan)")
    print("  cue | other voice clicks inside the target | cases | mean y | 100(e^mean y - 1)")
    for q in (1, 0):
        for ins in (True, False):
            v = [c["y"] for c in cases if c["cue"] == q and c["inside"] == ins]
            print(f"  {q} | {int(ins)} | {len(v)} | {mean(v):+.6f} | {pct(mean(v)):+.2f}%")
    for q in (1, 0):
        v = [c["y"] for c in cases if c["cue"] == q and c["inside"] and c["early"]]
        print(f"  cue {q}, other voice clicks in (t0, t0 + 0.3 s]: {len(v)} cases, mean y {mean(v):+.6f} "
              f"({pct(mean(v)):+.2f}%)")
    for q in (1, 0):
        sub = [c for c in cases if c["cue"] == q]
        k = sum(1 for c in sub if c["bcue"] == 1)
        print(f"  baseline itself cue-overlapped: cue {q}: {k} of {len(sub)} ({100 * k / len(sub):.1f}%); "
              f"baseline cue unknown {sum(1 for c in sub if c['bcue'] is None)}")
    for label, val in (("clean baseline", 0), ("overlapped baseline", 1), ("baseline cue unknown", None)):
        sub = [c for c in cases if c["bcue"] == val]
        if any(c["cue"] for c in sub) and any(not c["cue"] for c in sub):
            ys = [c["y"] for c in sub]
            print(f"  {label}: {len(sub)} cases ({sum(c['cue'] for c in sub)} cue), Delta "
                  f"{delta(sub, ys):+.6f} ({pct(delta(sub, ys)):+.2f}%)")
        else:
            print(f"  {label}: {len(sub)} cases ({sum(c['cue'] for c in sub)} cue)")
    sub = [c for c in cases if c["bcue"] != 1]
    print(f"  clean or unknown baseline: {len(sub)} cases, Delta {delta(sub, [c['y'] for c in sub]):+.6f}")
    cue = [c["cue"] for c in cases]
    by_tag = defaultdict(list)
    for i, c in enumerate(cases):
        by_tag[c["tag"]].append(i)
    for least in (3, 2):
        q, k, neg = tag_q(cases, cue, least)
        rng = random.Random(SEED + 60 + least)
        hits, negs = 0, []
        for _ in range(Q_SHUFFLES):
            perm = list(cue)
            for idx in by_tag.values():
                vals = [cue[i] for i in idx]
                rng.shuffle(vals)
                for i, v in zip(idx, vals):
                    perm[i] = v
            qs, _, ns = tag_q(cases, perm, least)
            hits += qs >= q
            negs.append(ns)
        print(f"  per-tag heterogeneity, tags with >= {least} cases per group: Cochran Q {q:.2f} on "
              f"{k - 1} df; within-tag permutation P(Q >= obs) {(1 + hits) / (1 + Q_SHUFFLES):.3f} "
              f"({Q_SHUFFLES} shuffles); negative tags {neg} of {k}, expected under shuffling {mean(negs):.1f}")


def missed_click_section(cases):
    print("\nPost hoc missed-click sensitivity (added after review; not in the frozen plan)")
    print("Same-count matching does not protect against a lost interior click: the target then")
    print("has n-1 annotated clicks over the same span and is matched to an (n-1)-click baseline.")
    flags = [missed_click_flags(c) for c in cases]
    for k, name in enumerate(("median", "pairwise")):
        fc = sum(f[k] for f, c in zip(flags, cases) if c["cue"])
        fn = sum(f[k] for f, c in zip(flags, cases) if not c["cue"])
        print(f"  {name} screen flags {fc} of {sum(c['cue'] for c in cases)} cue cases and "
              f"{fn} of {sum(1 - c['cue'] for c in cases)} others")
    rng = random.Random(SEED + 10)
    variant("drop median-screen cases", [c for c, f in zip(cases, flags) if not f[0]], rng)
    variant("drop pairwise-screen cases", [c for c, f in zip(cases, flags) if not f[1]], rng)


def recognition_section(cases):
    print("\nPost hoc recognition sensitivity (added after review; not in the frozen plan)")
    print("cue2 = the cue plus the qualifying series' second click marked by t0; same 826 targets")
    groups = {"cue, second click by t0": [c["y"] for c in cases if c["cue"] and c["cue2"]],
              "cue, first click only": [c["y"] for c in cases if c["cue"] and not c["cue2"]],
              "no cue": [c["y"] for c in cases if not c["cue"]]}
    for k, v in groups.items():
        print(f"  {k}: {len(v)} cases, mean y {mean(v):+.6f}")
    alt = [dict(c, cue=c["cue2"]) for c in cases]
    variant("cue2 vs all other targets", alt, random.Random(SEED + 20))


def recovery_section(root, hashes, cases):
    print("\nPost hoc gap recovery (the #388 rule; added after review; not in the frozen plan)")
    rows, _ = load(root, hashes, recover=True)
    print(f"  rows with recovered gaps: {sum(1 for r in rows if r['gaps'] != r['gaps0'])}")
    flagged = flag_duplicates(rows)
    table, rec = select(rows, flagged)
    total = Counter()
    for c in table.values():
        total += c
    print(f"  duplicate-flagged rows {len(flagged)}; " +
          ", ".join(f"{r} {total[r]}" for r in REASONS))
    old = {c["line"]: c for c in cases}
    new = {c["line"]: c for c in rec}
    changed = [l for l in old if l in new and (old[l]["cue"], old[l]["plac"], old[l]["y"],
                                               old[l]["base_line"]) !=
               (new[l]["cue"], new[l]["plac"], new[l]["y"], new[l]["base_line"])]
    added = [c for c in rec if c["line"] not in old]
    lost = [l for l in old if l not in new]
    print(f"  original cases lost {len(lost)}, changed {len(changed)}; added {len(added)} "
          f"({sum(c['cue'] for c in added)} cue; by tag " +
          ", ".join(f"{t} {k}" for t, k in sorted(Counter(c['tag'] for c in added).items())) + ")")
    variant("recovered gaps", rec, random.Random(SEED + 30))


# ---------------------------------------------------------------- self-tests

def self_test():
    W, O = 1, 0
    F = Fraction

    def tag(rows):
        return Tag(rows)

    base = make_row(1, "t", 5, ["0.2"] * 4, "10", W)          # ends 10.8
    tgt = make_row(2, "t", 5, ["0.25"] * 4, "20", W)
    # 41-click row has no end; a non-positive gap makes the end unknown
    assert make_row(9, "t", 41, ["0.1"] * 40, "0", O)["end"] is None
    assert make_row(9, "t", 5, ["0.1", "0", "0.1", "0.1"], "0", O)["end"] is None
    # no other voice: cue 0
    r, c = evaluate(tgt, tag([base, tgt]), set())
    assert r == "retained" and c["cue"] == 0 and c["plac"] == 0
    assert abs(c["y"] - math.log(1.25)) < 1e-12
    # a click exactly at t0 - 1/2 counts (exact fraction edge)
    o = make_row(3, "t", 2, ["0.3"], "19.2", O)                # clicks 19.2, 19.5
    assert evaluate(tgt, tag([base, o, tgt]), set())[1]["cue"] == 1
    o = make_row(3, "t", 2, ["0.2999999"], "19.2", O)          # 19.4999999 < 19.5
    assert evaluate(tgt, tag([base, o, tgt]), set())[1]["cue"] == 0
    # a click after t0 cannot enter the cue, even from a row that began before t0
    o = make_row(3, "t", 2, ["1.0000001"], "19", O)            # clicks 19, 20.0000001
    assert evaluate(tgt, tag([base, o, tgt]), set())[1]["cue"] == 0
    # a row starting exactly at t0 is not a cue
    o = make_row(3, "t", 3, ["0.1", "0.1"], "20", O)
    assert evaluate(tgt, tag([base, o, tgt]), set())[1]["cue"] == 0
    # placebo uses only rows started before t0 - 3 and clicks in [t0-3.5, t0-3]
    o = make_row(3, "t", 2, ["0.1"], "16.6", O)                # click 16.7 in window
    assert evaluate(tgt, tag([base, o, tgt]), set())[1]["plac"] == 1
    o = make_row(3, "t", 2, ["0.1"], "17.05", O)               # starts after t0 - 3
    assert evaluate(tgt, tag([base, o, tgt]), set())[1]["plac"] == 0
    # an unknown-end row whose known clicks end before the window: cue unknown
    o = make_row(3, "t", 41, ["0.1"] * 40, "10", O)            # known to 14.0
    assert evaluate(tgt, tag([base, o, tgt]), set())[0] == "cue unknown"
    # ...but a known click in the window settles it
    o = make_row(3, "t", 41, ["0.1"] * 40, "15.6", O)          # known 15.6..19.6
    assert evaluate(tgt, tag([base, o, tgt]), set())[1]["cue"] == 1
    # a wearer coda still running at t0 excludes the case
    run = make_row(4, "t", 5, ["0.2"] * 4, "19.5", W)          # ends 20.3
    assert evaluate(tgt, tag([base, run, tgt]), set())[0] == "wearer already calling"
    run = make_row(4, "t", 41, ["0.1"] * 40, "5", W)           # unknown end
    assert evaluate(tgt, tag([base, run, tgt]), set())[0] == "wearer already calling"
    # post hoc plan readings: an unknown-end wearer row started over 60 s
    # earlier excludes only under the literal step 4 reading
    old = make_row(4, "t", 41, ["0.1"] * 40, "-100", W)
    assert evaluate(tgt, tag([old, base, tgt]), set())[0] == "retained"
    assert evaluate(tgt, tag([old, base, tgt]), set(), ("literal4",))[0] == "wearer already calling"
    # an unsettled unknown-end row is excused by another row's cue click only
    # under the frozen (global) reading of step 6
    unk = make_row(3, "t", 41, ["0.1"] * 40, "10", O)          # known to 14.0
    o = make_row(6, "t", 2, ["0.3"], "19.4", O)                # click 19.7 in the cue window
    plc = make_row(7, "t", 2, ["0.1"], "16.6", O)              # settles the placebo
    assert evaluate(tgt, tag([base, unk, o, plc, tgt]), set())[1]["cue"] == 1
    assert evaluate(tgt, tag([base, unk, o, plc, tgt]), set(), ("literal6",))[0] == "cue unknown"
    # baseline must end within 60 s and have the same count
    far = make_row(1, "t", 5, ["0.2"] * 4, "-45", W)           # ends -44.2
    assert evaluate(tgt, tag([far, tgt]), set())[0] == "no recent own baseline"
    other_n = make_row(1, "t", 4, ["0.2"] * 3, "10", W)
    assert evaluate(tgt, tag([other_n, tgt]), set())[0] == "no recent own baseline"
    # post hoc: a lost interior click is NOT protected by same-count matching.
    # A true six-click coda with 0.2 s gaps that loses one interior mark has
    # five clicks over 1 s; against a five-click 0.2 s baseline it reads +25%.
    lost = make_row(2, "t", 5, ["0.2", "0.4", "0.2", "0.2"], "20", W)
    r, c = evaluate(lost, tag([base, lost]), set())
    assert r == "retained" and abs(c["y"] - math.log(1.25)) < 1e-12
    assert missed_click_flags(c) == (True, True)
    # ...and a uniformly slower coda with the same pattern is not flagged
    r, c = evaluate(tgt, tag([base, tgt]), set())
    assert missed_click_flags(c) == (False, False)
    # a lost click in the baseline is caught by the pairwise screen only
    bl = make_row(1, "t", 5, ["0.2", "0.4", "0.2", "0.2"], "10", W)
    ok = make_row(2, "t", 5, ["0.2"] * 4, "20", W)
    assert missed_click_flags(evaluate(ok, tag([bl, ok]), set())[1]) == (False, True)
    # post hoc recognition variant: one marked click is a cue but not cue2
    o = make_row(3, "t", 3, ["0.3", "0.3"], "19.75", O)        # 19.75 by t0, 20.05 after
    r, c = evaluate(tgt, tag([base, o, tgt]), set())
    assert c["cue"] == 1 and c["cue2"] == 0
    o = make_row(3, "t", 3, ["0.1", "0.1"], "19.7", O)         # 19.7, 19.8 by t0
    assert evaluate(tgt, tag([base, o, tgt]), set())[1]["cue2"] == 1
    o = make_row(3, "t", 4, ["0.1", "0.1", "0.4"], "19.0", O)  # 19.6 in window; second 19.1
    assert evaluate(tgt, tag([base, o, tgt]), set())[1]["cue2"] == 1
    # post hoc gap recovery (#388): first n - 1 positive gaps in the 40 columns
    cols = ["0.2", "0", "0.2", "0.2", "0.2"] + ["0"] * 35
    assert make_row(9, "t", 5, cols, "0", O)["end"] is None
    assert make_row(9, "t", 5, cols, "0", O, recover=True)["end"] == F(8, 10)
    short = ["0.2", "0", "0.2", "0.2"] + ["0"] * 36            # only 3 positive gaps
    assert make_row(9, "t", 5, short, "0", O, recover=True)["end"] is None
    full = ["0.2"] * 4 + ["0.3"] + ["0"] * 35                  # complete rows never change
    assert make_row(9, "t", 5, full, "0", O, recover=True)["gaps"] == [F(2, 10)] * 4
    assert make_row(9, "t", 41, ["0.1"] * 40, "0", O, recover=True)["end"] is None
    # a flagged row anywhere in the history excludes the case
    quiet = make_row(5, "t", 3, ["0.1", "0.1"], "12", O)       # no click in windows
    assert evaluate(tgt, tag([base, quiet, tgt]), {5})[0] == "duplicate in history"
    assert evaluate(tgt, tag([base, quiet, tgt]), {1})[0] == "duplicate in history"
    assert evaluate(tgt, tag([base, tgt]), {2})[0] == "duplicate in target"
    # the duplicate flag marks both sides
    a = make_row(10, "a", 3, ["0.100", "0.200"], "0", W, "d")
    b = make_row(11, "b", 3, ["0.1015", "0.1985"], "5", O, "d")
    cc = make_row(12, "b", 3, ["0.103", "0.2"], "9", O, "d")
    for r in (a, b, cc):
        r["tdate"] = "d"
    assert flag_duplicates([a, b, cc]) == {10, 11}
    # gates check the predicted direction
    rng = random.Random(1)
    cases, ys = [], []
    for d in range(4):
        for i in range(40):
            q = i % 2
            cases.append(dict(tag=f"t{d}", date=f"d{d}", cue=q, plac=(i // 2) % 2))
            ys.append(rng.gauss(0, 0.02) + 0.05 * q)
    g = gates(cases, ys, 200, random.Random(2))
    assert g["G1"] and g["G2"] and g["G3"] and g["supported"], g
    g = gates(cases, [y - 0.1 * c["cue"] for y, c in zip(ys, cases)], 200, random.Random(2))
    assert not g["G1"] and not g["G3"] and not g["supported"]
    assert gates(cases, ys, 0, random.Random(2))["p"] is None
    assert not gates(cases, ys, 0, random.Random(2))["supported"]
    print("self-tests passed")


# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", nargs="?")
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--cases")
    args = ap.parse_args()
    if args.test:
        self_test()
    if not args.root:
        return
    rows, tagdate = load(Path(args.root), manifest())
    flagged = flag_duplicates(rows)
    table, cases = select(rows, flagged)
    _, nodup = select(rows, set())
    kept = {c["line"] for c in cases}
    removed = [c for c in nodup if c["line"] not in kept]
    print(f"Rows {len(rows)}; duplicate-flagged rows {len(flagged)}")
    print("\nCandidates (wearer rows) by tag and first failing reason")
    print("tag     date        " + " | ".join(REASONS) + " | total")
    total = Counter()
    for t in sorted(tagdate):
        c = table.get(t, Counter())
        total += c
        print(f"{t:7} {tagdate[t]}  " + " ".join(f"{c[r]:4d}" for r in REASONS) + f"  {sum(c.values()):5d}")
    ncand = sum(1 for r in rows if r["focal"] == 1)
    print("all                 " + " ".join(f"{total[r]:4d}" for r in REASONS) +
          f"  {sum(total.values()):5d}  (wearer rows {ncand}; reconciled {sum(total.values()) == ncand})")
    print(f"sw133b rows without Focal labels (no candidates): {sum(1 for r in rows if r['focal'] is None)}")
    print(f"\nDuplicate rule removed {len(removed)} cases that would otherwise be retained "
          f"({sum(c['cue'] for c in removed)} cue cases)")

    ys = [c["y"] for c in cases]
    ncue = sum(c["cue"] for c in cases)
    print(f"\nRetained cases {len(cases)}: cue {ncue}, no annotated other-voice click in the 0.5 s "
          f"{len(cases) - ncue}; placebo {sum(c['plac'] for c in cases)}")
    print("\nPercent convention: every % is 100 (e^x - 1) of a log quantity x (mean y or a Delta of mean y)")
    print("\nBy date and tag: cases, cue cases, mean y cue (% tempo), mean y no-cue (%), Delta (%)")
    for d in sorted({c["date"] for c in cases}):
        for t in sorted({c["tag"] for c in cases if c["date"] == d}):
            sub = [c for c in cases if c["tag"] == t]
            a = [c["y"] for c in sub if c["cue"]]
            b = [c["y"] for c in sub if not c["cue"]]
            fa = f"{pct(mean(a)):+7.2f}" if a else "     --"
            fb = f"{pct(mean(b)):+7.2f}" if b else "     --"
            fd = f"{pct(mean(a) - mean(b)):+7.2f}" if a and b else "     --"
            print(f"  {d} {t}  {len(sub):4d} {len(a):4d}  {fa}  {fb}  {fd}")
    print("\nClustering (post hoc report): tags, dates, recording files (REC), tag bouts (Tag, Bout)")
    for label, sub in (("cue cases", [c for c in cases if c["cue"]]), ("all retained", cases)):
        files = Counter(c["rec"] for c in sub)
        print(f"  {label} {len(sub)}: tags {len({c['tag'] for c in sub})}, dates "
              f"{len({c['date'] for c in sub})}, files {len(files)}, bouts "
              f"{len({(c['tag'], c['bout']) for c in sub})}; largest file "
              f"{files.most_common(1)[0][0]} {files.most_common(1)[0][1]}")
    for t in sorted({c["tag"] for c in cases if c["cue"]}):
        sub = [c for c in cases if c["cue"] and c["tag"] == t]
        files = Counter(c["rec"] for c in sub)
        print(f"  {t}: cue {len(sub)}, files {len(files)}, bouts {len({c['bout'] for c in sub})}, "
              f"largest file {files.most_common(1)[0][0]} {files.most_common(1)[0][1]}")
    insid = sum(c["inside"] for c in cases if c["cue"])
    print(f"\nCue cases with another voice's click inside the target coda: {insid} of {ncue}")

    g, (lo, hi), pw, (rp, rs), verdict = frozen_score(cases)
    print(f"\nDelta = mean y(cue) - mean y(no cue) = {g['delta']:+.6f} "
          f"({pct(g['delta']):+.2f}% tempo; date bootstrap 95% {pct(lo):+.2f}% to {pct(hi):+.2f}%)")
    print(f"Dominant tag {g['dom']} ({g['dom_date']}): {g['dom_cues']} of {ncue} cue cases")
    print(f"M1 cue coefficient b (all dates) = {g['b_all']:+.6f}; folds with b > 0: "
          f"{sum(1 for b in g['fold_b'].values() if b is not None and b > 0)} of {len(g['fold_b'])}")
    print("Held-out MSE: " + ", ".join(f"{m} {v:.8f}" for m, v in g["mse"].items()))
    print(f"gain(M1 over M0) = {g['gain1']:+.3e}; gain(M2 over Mp) = {g['gain2']:+.3e}, b in M2 = {g['b2']:+.6f}")
    print("Per-date gain (M1 over M0): cases, cue, gain")
    for d, (n, q, v) in g["per"].items():
        print(f"  {d} {n:4d} {q:4d} {v:+.3e}{'  (eligible)' if d in g['elig'] else ''}")
    print(f"Dates with >= 3 cue cases improved: {g['wins']} of {len(g['elig'])}")
    print(f"Permutation p (one-sided, {SHUFFLES} within-tag shuffles) = {g['p']:.4f}")
    print(f"Without {g['dom_date']}: gain {g['gain5']:+.3e}, b {g['b5']:+.6f}")
    for k in ("G1", "G2", "G3", "G4", "G5"):
        print(f"{k}: {'pass' if g[k] else 'fail'}")
    print(f"\nPower (+5% injected on shuffled y): G1-G3,G5 pass in {pw:.0%} of {POWER_REPS}")
    print(f"Reverse (-5% injected): G1-G3,G5 pass in {rp:.0%}; supported in {rs} of {POWER_REPS}")
    print(f"\nVerdict: {verdict}")
    detectable_section(cases, random_parts_section(cases))
    diagnostics_section(cases)
    plan_reading_section(rows, flagged)
    missed_click_section(cases)
    recognition_section(cases)
    recovery_section(Path(args.root), manifest(), cases)
    if args.cases:
        with open(args.cases, "w", newline="") as f:
            w = csv.writer(f, delimiter="\t", lineterminator="\n")
            w.writerow(["tag", "line", "date", "n", "cue", "plac", "base_line", "y"])
            for c in cases:
                w.writerow([c["tag"], c["line"], c["date"], c["n"], c["cue"], c["plac"],
                            c["base_line"], f"{c['y']:.12f}"])


if __name__ == "__main__":
    sys.exit(main())
