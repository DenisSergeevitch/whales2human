"""Does another whale's click in the gap change the vowel of the tag wearer's next click?

Implements experiments/click-vowel-plan.md. Standard library only:

    python3 -I experiments/click_vowel.py "$D" [--rotations 199] [--steps FILE] [--jobs 3]
    python3 -I experiments/click_vowel.py --test

D holds S19A/dswp-2014-2016-retagged-maor-2025.csv, S58B/codasp.csv,
S58B/codamd.csv and S01/DominicaCodas.csv, checked against
experiments/click-vowel.sha256.

Times are exact integers in units of 1e-22 s. The stored decimals have at most
16 places, and rotation offsets are j/1e6 of a cluster length, so every window
edge is compared exactly.
"""
import argparse
import bisect
import csv
import hashlib
import math
import random
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

S19A = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
S58B = "S58B/codasp.csv"
S58M = "S58B/codamd.csv"
S01 = "S01/DominicaCodas.csv"
U = 10 ** 22
SEED = 20261221
ROTATIONS = 199
W20 = U // 50                       # W = 20 ms
TOL = 2 * U // 1000                 # cross-view duplicate: every gap within 2 ms
SHARE = U // 1000                   # same-tag shared click: within 1 ms
JOIN = 30 * U                       # cluster gap
HIST = 60 * U                       # history window for flags and own coda
ACT = 10 * U                        # activity window
UNK = 3 * U                         # unknown-end other row reach
LAM = 1.0
BASE = ("k2", "logk", "lgap", "prev_i", "sw", "own", "own_na", "cprev", "proj", "act")
FULL = BASE + ("z",)
CODA_REASONS = ("no S19A match", "not wearer", "unknown end", "string length",
                "flagged target", "retained")
STEP_REASONS = ("history blocked", "unknown other clicks", "retained")


def ticks(s):
    f = Fraction(s.strip()) * U
    if f.denominator != 1:
        raise ValueError(f"time {s!r} not representable")
    return int(f)


# ---------------------------------------------------------------- inputs

def manifest():
    out = {}
    for line in Path(__file__).with_name("click-vowel.sha256").read_text().splitlines():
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


def make_row(line, tag, n, gap_strings, start, focal, num="", date=None):
    gaps = []
    for g in gap_strings[:min(n - 1, 40)]:
        g = g.strip() if isinstance(g, str) else g
        if g in ("", None):
            break
        v = ticks(g) if isinstance(g, str) else g
        if v <= 0:
            break
        gaps.append(v)
    start = ticks(start) if isinstance(start, str) else start
    clicks = [start]
    for g in gaps:
        clicks.append(clicks[-1] + g)
    complete = n <= 40 and len(clicks) == n
    return dict(line=line, tag=tag, n=n, gaps=gaps, start=start, clicks=clicks,
                last=clicks[-1], complete=complete, focal=focal, num=num, date=date)


def load(root, hashes):
    checked(root, S58M, hashes)
    dates = {}
    with checked(root, S01, hashes).open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            dates[r["codaNUM2018"].strip()] = iso(r["Date"])
    rows = []
    with checked(root, S19A, hashes).open(encoding="utf-8-sig", newline="") as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            focal = {"1.0": 1, "0.0": 0}.get(r["Focal"].strip())
            num = r["codaNUM2018"].strip()
            rows.append(make_row(line, r["Tag"].strip(), int(r["nClicks"]),
                                 [r[f"ICI{j}"] for j in range(1, 41)], r["TsTo"],
                                 focal, num, dates.get(num)))
    with checked(root, S58B, hashes).open(encoding="utf-8-sig", newline="") as f:
        spec = [(r["codanum"].strip(), r["autovpkcodastr"].strip()) for r in csv.DictReader(f)]
    return rows, spec


def tag_dates(rows):
    out = {}
    for t in sorted({r["tag"] for r in rows}):
        c = Counter(r["date"] for r in rows if r["tag"] == t and r["date"])
        out[t] = c.most_common(1)[0][0] if c else None
    return out


# ---------------------------------------------------------------- flags

def same_gaps(a, b):
    if a["n"] != b["n"]:
        return False
    k = min(a["n"] - 1, 40)
    if len(a["gaps"]) < k or len(b["gaps"]) < k:
        return False
    return all(abs(x - y) <= TOL for x, y in zip(a["gaps"][:k], b["gaps"][:k]))


def flag_cross(rows, tdate):
    by_date = defaultdict(list)
    for r in rows:
        if tdate.get(r["tag"]):
            by_date[tdate[r["tag"]]].append(r)
    flagged = set()
    for group in by_date.values():
        for a in group:
            if a["focal"] != 1:
                continue
            for b in group:
                if b["tag"] != a["tag"] and same_gaps(a, b):
                    flagged.add(a["line"])
                    flagged.add(b["line"])
    return flagged


def flag_shared(rows):
    by_tag = defaultdict(list)
    for r in rows:
        by_tag[r["tag"]].append(r)
    out = set()
    for tag, group in by_tag.items():
        wc = sorted(c for r in group if r["focal"] == 1 for c in r["clicks"])
        for r in group:
            if r["focal"] != 0:
                continue
            hits = 0
            for c in r["clicks"]:
                i = bisect.bisect_left(wc, c - SHARE)
                if i < len(wc) and wc[i] <= c + SHARE:
                    hits += 1
            if hits >= 2:
                out.add(r["line"])
    return out


# ---------------------------------------------------------------- clusters / rotation

def clusters(group):
    out = []
    for r in sorted(group, key=lambda r: (r["start"], r["line"])):
        if out and r["start"] <= out[-1][1] + JOIN:
            out[-1][1] = max(out[-1][1], r["last"])
            out[-1][2].append(r)
        else:
            out.append([r["start"], r["last"], [r]])
    return [(a, b, m) for a, b, m in out]


def rotation_shifts(ctx, R, seed=SEED):
    """For each rotation, {tag: {wearer row line: shift}}."""
    rng = random.Random(seed)
    out = []
    for _ in range(R):
        rot = {}
        for tag in sorted(ctx):
            sh = {}
            for a, b, members in ctx[tag]["clusters"]:
                L = b - a
                if L <= 0:
                    continue
                j = rng.randrange(1000000)
                if (j * L) % 1000000:
                    raise ValueError("offset not integral")
                u = j * L // 1000000
                for r in members:
                    if r["focal"] == 1:
                        sh[r["line"]] = u - L if r["start"] + u >= b else u
            rot[tag] = sh
        out.append(rot)
    return out


# ---------------------------------------------------------------- features

class Others:
    """Clicks of unflagged other-voice rows on one tag."""

    def __init__(self, group, flagged):
        rows = [r for r in group if r["focal"] == 0 and r["line"] not in flagged]
        self.rows = sorted(rows, key=lambda r: (r["start"], r["line"]))
        self.starts = [r["start"] for r in self.rows]
        self.clicks = sorted(c for r in self.rows for c in r["clicks"])
        span = max([r["last"] - r["start"] + (max(r["gaps"]) if r["gaps"] else 0)
                    for r in self.rows] or [0])
        if span >= HIST:
            raise ValueError("other row too long for 60 s candidate window")

    def any_in(self, lo, hi, lo_open=True, hi_open=False):
        """Any click c with lo < c <= hi (defaults) or other edge rules."""
        i = bisect.bisect_right(self.clicks, lo) if lo_open else bisect.bisect_left(self.clicks, lo)
        if i >= len(self.clicks):
            return False
        c = self.clicks[i]
        return c < hi if hi_open else c <= hi

    def near(self, t):
        lo = bisect.bisect_left(self.starts, t - HIST)
        hi = bisect.bisect_right(self.starts, t)
        return self.rows[lo:hi]

    def proj(self, tk, w):
        cut = tk - w
        for r in self.near(cut):
            cl = r["clicks"]
            m = bisect.bisect_right(cl, cut)
            if m >= 2:
                p = cl[m - 1] + (cl[m - 1] - cl[m - 2])
                if tk - w <= p <= tk + w:
                    return 1
        return 0

    def act(self, tk, w):
        cut = tk - w
        n = 0
        for r in self.near(cut):
            cl = r["clicks"]
            i = bisect.bisect_right(cl, tk - ACT)
            if i < len(cl) and cl[i] <= cut:
                n += 1
        return n


class CircOthers(Others):
    """Unflagged other-voice rows of one activity cluster, seen on the cluster circle.

    Post hoc implementation correction (review of #565): a rotated wearer coda can start
    before the cluster end b and still have later clicks past b. On the circle of length
    L = b - a those times continue at a. Every query below asks whether some
    representative c + m*L of an other-voice click (m any integer) satisfies the window,
    so a window that crosses b also sees the clicks at the start of the cluster. act counts
    each other row once, however many of its representatives fall in the window.
    """

    def __init__(self, rows, L):
        super().__init__(rows, set())
        self.L = L
        self.lo_c = self.clicks[0] if self.clicks else 0
        self.hi_c = self.clicks[-1] if self.clicks else 0

    def _ms(self, lo, hi, cmin, cmax):
        return range((lo - cmax) // self.L - 1, (hi - cmin) // self.L + 2)

    def any_in(self, lo, hi, lo_open=True, hi_open=False):
        if not self.clicks:
            return False
        for m in self._ms(lo, hi, self.lo_c, self.hi_c):
            if Others.any_in(self, lo - m * self.L, hi - m * self.L, lo_open, hi_open):
                return True
        return False

    def proj(self, tk, w):
        cut = tk - w
        for r in self.rows:
            cl = r["clicks"]
            g = max(r["gaps"]) if r["gaps"] else 0
            for m in self._ms(tk - w - g, cut, cl[0], cl[-1]):
                c0 = cut - m * self.L          # the row shifted by m*L, cut shifted back
                if not (c0 - HIST <= cl[0] <= c0):
                    continue
                k = bisect.bisect_right(cl, c0)
                if k >= 2:
                    p = cl[k - 1] + (cl[k - 1] - cl[k - 2])
                    if tk - w <= p + m * self.L <= tk + w:
                        return 1
        return 0

    def act(self, tk, w):
        cut = tk - w
        n = 0
        for r in self.rows:
            cl = r["clicks"]
            for m in self._ms(tk - ACT, cut, cl[0], cl[-1]):
                i = bisect.bisect_right(cl, tk - ACT - m * self.L)
                if i < len(cl) and cl[i] <= cut - m * self.L:
                    n += 1
                    break
        return n


def step_features(oth, tprev, tk, tnext, w=W20, cue_end=None):
    """Features from other-voice clicks for one transition (wearer clicks given)."""
    ce = tk - w if cue_end is None else tk - cue_end
    z = 1 if oth.any_in(tprev + w, ce) else 0
    cprev = 1 if oth.any_in(tprev - w, min(tprev + w, tk - w), lo_open=False) else 0
    proj = oth.proj(tk, w)
    act = math.log1p(oth.act(tk, w))
    a = 1 if oth.any_in(tk - w, tk + w, lo_open=False) else 0
    zn = None
    if tnext is not None:
        zn = 1 if oth.any_in(tk + w, tnext - w) else 0
    return z, cprev, proj, act, a, zn


# ---------------------------------------------------------------- build

def build(rows, spec, tdate, cross, shared, w=W20, cue_end=None):
    flagged = cross | shared
    by_num = defaultdict(list)
    for r in rows:
        by_num[r["num"]].append(r)
    by_tag = defaultdict(list)
    for r in rows:
        by_tag[r["tag"]].append(r)
    ctx = {t: dict(group=g, clusters=clusters(g), others=Others(g, flagged), flagged=flagged,
                   flag_clicks=sorted(c for r in g if r["line"] in flagged for c in r["clicks"]),
                   unknown=[r for r in g if r["focal"] == 0 and not r["complete"]
                            and r["line"] not in flagged])
           for t, g in by_tag.items()}
    why = Counter()
    valid = []
    for num, s in spec:
        m = by_num.get(num, [])
        if len(m) != 1:
            why["no S19A match"] += 1
            continue
        r = m[0]
        if r["focal"] != 1:
            why["not wearer"] += 1
            continue
        if not r["complete"]:
            why["unknown end"] += 1
            continue
        if len(s) != r["n"] or set(s) - {"a", "i"}:
            why["string length"] += 1
            continue
        valid.append((r, s))
    vt = defaultdict(list)
    for r, s in valid:
        vt[r["tag"]].append((r, s))
    for t in vt:
        vt[t].sort(key=lambda x: (x[0]["start"], x[0]["line"]))
    steps, swhy = [], Counter()
    flag_rule = Counter()
    for r, s in valid:
        if r["line"] in flagged:
            why["flagged target"] += 1
            flag_rule["target cross" if r["line"] in cross else "target shared"] += 1
            flag_rule["target transitions"] += r["n"] - 1
            continue
        why["retained"] += 1
        tag = r["tag"]
        c = ctx[tag]
        t1 = r["clicks"][0]
        prev = None
        for q, qs in vt[tag]:
            if q["line"] != r["line"] and q["last"] <= t1 and q["last"] >= t1 - HIST:
                if prev is None or (q["last"], q["line"]) > (prev[0]["last"], prev[0]["line"]):
                    prev = (q, qs)
        if prev is not None:
            ch = sum(prev[1][i] != prev[1][i - 1] for i in range(1, len(prev[1])))
            own, own_na = ch / (len(prev[1]) - 1), 0
        else:
            own, own_na = 0.0, 1
        nsw = 0
        for k in range(2, r["n"] + 1):
            tk, tp = r["clicks"][k - 1], r["clicks"][k - 2]
            tn = r["clicks"][k] if k < r["n"] else None
            y = 1 if s[k - 1] != s[k - 2] else 0
            fz = c["flag_clicks"]
            i = bisect.bisect_right(fz, tk - HIST)
            blocked = (i < len(fz) and fz[i] <= tk) or (prev is not None and prev[0]["line"] in flagged)
            if blocked:
                swhy["history blocked"] += 1
                flag_rule["history"] += 1
                nsw += y
                continue
            z, cprev, proj, act, a, zn = step_features(c["others"], tp, tk, tn, w, cue_end)
            if z == 0 and any(u["clicks"][0] <= tk - w and u["last"] >= tp + w - UNK
                              for u in c["unknown"]):
                swhy["unknown other clicks"] += 1
                nsw += y
                continue
            swhy["retained"] += 1
            steps.append(dict(tag=tag, date=tdate[tag], num=r["num"], line=r["line"], k=k,
                              tk=tk, tp=tp, tn=tn, y=y,
                              k2=1 if k == 2 else 0, logk=math.log(k),
                              lgap=math.log((tk - tp) / U), prev_i=1 if s[k - 2] == "i" else 0,
                              sw=math.log1p(nsw), own=own, own_na=own_na,
                              cprev=cprev, proj=proj, act=act, z=z, a=a, zn=zn))
            nsw += y
    return steps, why, swhy, ctx, flag_rule


def circles(ctx):
    """{(tag, wearer row line): CircOthers of its activity cluster} (post hoc correction)."""
    out = {}
    for tag in sorted(ctx):
        flagged = ctx[tag]["flagged"]
        for a, b, members in ctx[tag]["clusters"]:
            if b - a <= 0:
                continue
            circ = CircOthers([r for r in members if r["focal"] == 0
                               and r["line"] not in flagged], b - a)
            for r in members:
                if r["focal"] == 1:
                    out[(tag, r["line"])] = circ
    return out


def refeature(steps, ctx, rot, w=W20, cue_end=None, circ=None):
    """Recompute other-voice features of shifted wearer clicks.

    With circ = circles(ctx) (post hoc correction, used for every reported rotation) the
    other-voice clicks of the coda's own cluster are queried on the cluster circle. With
    circ=None this is the first published version: the shifted times query the tag's
    nonperiodic other-click index.
    """
    out = []
    for s in steps:
        u = rot.get(s["tag"], {}).get(s["line"], 0)
        tn = s["tn"] + u if s["tn"] is not None else None
        oth = ctx[s["tag"]]["others"]
        if circ is not None:
            oth = circ.get((s["tag"], s["line"]), oth)
        z, cprev, proj, act, a, zn = step_features(oth, s["tp"] + u,
                                                   s["tk"] + u, tn, w, cue_end)
        d = dict(s)
        d.update(z=z, cprev=cprev, proj=proj, act=act, a=a, zn=zn)
        out.append(d)
    return out


# ---------------------------------------------------------------- model

def solve(A, b):
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for c in range(n):
        piv = max(range(c, n), key=lambda r: abs(M[r][c]))
        M[c], M[piv] = M[piv], M[c]
        for r in range(n):
            if r != c and M[r][c] != 0.0:
                f = M[r][c] / M[c][c]
                for k in range(c, n + 1):
                    M[r][k] -= f * M[c][k]
    return [M[i][n] / M[i][i] for i in range(n)]


def standardize(train, names):
    mu, sd = [], []
    n = len(train)
    for f in names:
        v = [s[f] for s in train]
        m = sum(v) / n
        d = math.sqrt(sum((x - m) ** 2 for x in v) / n)
        mu.append(m)
        sd.append(d)
    return mu, sd


def xrow(s, names, mu, sd):
    return [1.0] + [((s[f] - m) / d) if d > 0 else 0.0 for f, m, d in zip(names, mu, sd)]


def fit(train, names, lam=LAM):
    """Return (beta incl. intercept on standardized scale, mu, sd)."""
    mu, sd = standardize(train, names)
    X = [xrow(s, names, mu, sd) for s in train]
    Y = [s["y"] for s in train]
    p = len(names) + 1
    beta = [0.0] * p
    for _ in range(200):
        g = [0.0] + [-lam * b for b in beta[1:]]
        H = [[(lam if (r == c and r > 0) else 0.0) for c in range(p)] for r in range(p)]
        for x, y in zip(X, Y):
            eta = sum(b * v for b, v in zip(beta, x))
            pr = 1.0 / (1.0 + math.exp(-eta)) if eta >= 0 else math.exp(eta) / (1.0 + math.exp(eta))
            r_ = y - pr
            wt = pr * (1 - pr)
            for i in range(p):
                if x[i] == 0.0:
                    continue
                g[i] += r_ * x[i]
                xi = wt * x[i]
                Hi = H[i]
                for j in range(i, p):
                    Hi[j] += xi * x[j]
        for i in range(p):
            for j in range(i):
                H[i][j] = H[j][i]
        step = solve(H, g)
        beta = [b + s for b, s in zip(beta, step)]
        if max(abs(s) for s in step) < 1e-10:
            break
    else:
        raise RuntimeError("Newton did not converge")
    return beta, mu, sd


def objective(train, names, beta, mu, sd, lam=LAM):
    tot = 0.0
    for s in train:
        x = xrow(s, names, mu, sd)
        eta = sum(b * v for b, v in zip(beta, x))
        tot += math.log1p(math.exp(-abs(eta))) + max(eta, 0) - s["y"] * eta
    return tot + 0.5 * lam * sum(b * b for b in beta[1:])


def raw_coef(fitres, names, f):
    beta, mu, sd = fitres
    i = names.index(f)
    return beta[i + 1] / sd[i] if sd[i] > 0 else 0.0


def loglik(s, names, fitres):
    beta, mu, sd = fitres
    eta = sum(b * v for b, v in zip(beta, xrow(s, names, mu, sd)))
    lp = -(math.log1p(math.exp(-abs(eta))) + max(-eta, 0))      # log sigmoid(eta)
    lq = -(math.log1p(math.exp(-abs(eta))) + max(eta, 0))       # log sigmoid(-eta)
    return lp if s["y"] else lq


def heldout(steps):
    dates = sorted({s["date"] for s in steps})
    per, tot, n = {}, 0.0, 0
    for d in dates:
        tr = [s for s in steps if s["date"] != d]
        te = [s for s in steps if s["date"] == d]
        ff, fb = fit(tr, FULL), fit(tr, BASE)
        g = sum(loglik(s, FULL, ff) - loglik(s, BASE, fb) for s in te)
        per[d] = (g / len(te), len(te), sum(s["y"] for s in te), sum(s["z"] for s in te))
        tot += g
        n += len(te)
    return tot / n, per


def jackknife(steps, f="z", names=FULL):
    dates = sorted({s["date"] for s in steps})
    bs = [raw_coef(fit([s for s in steps if s["date"] != d], names), names, f) for d in dates]
    G = len(bs)
    m = sum(bs) / G
    return math.sqrt((G - 1) / G * sum((b - m) ** 2 for b in bs)), bs


def phi(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def verdict(n, nz, yz, beta, p_lower, p_upper, gain, per_scored, beta_dom, beta_guard, or_hi):
    if n < 500 or nz < 100 or yz < 20:
        return "evidence gap"
    pos = sum(1 for g in per_scored if g > 0)
    if (beta > 0 and p_upper is not None and p_upper <= 0.05 and gain > 0
            and per_scored and pos * 2 >= len(per_scored) and beta_dom > 0 and beta_guard > 0):
        return "supported"
    if (beta <= 0 and or_hi < 1.5) or (beta < 0 and p_lower is not None and p_lower <= 0.05):
        return "refuted"
    return "inconclusive"


# ---------------------------------------------------------------- rotations

_POOL = {}
AUDIT = FULL + ("a",)


def _rot_job(rot):
    g = _POOL
    st = refeature(g["steps"], g["ctx"], rot, circ=g["circ"])
    # post hoc (review of #565): the same rotation refitted without each date, for the
    # paired leave-date-out jackknife of the rotation-centred effect
    lodo = tuple(raw_coef(fit([s for s in st if s["date"] != d], FULL), FULL, "z")
                 for d in g["dates"])
    return raw_coef(fit(st, FULL), FULL, "z"), raw_coef(fit(st, AUDIT), AUDIT, "a"), lodo


def run_rotations(steps, ctx, R, jobs, circular=True):
    shifts = rotation_shifts(ctx, R)
    _POOL.update(steps=steps, ctx=ctx, circ=circles(ctx) if circular else None,
                 dates=sorted({s["date"] for s in steps}))
    if jobs > 1 and R > 0:
        import multiprocessing as mp
        with mp.get_context("fork").Pool(jobs) as pool:
            return pool.map(_rot_job, shifts, chunksize=2)
    return [_rot_job(s) for s in shifts]


def pvals(obs, null):
    R = len(null)
    if R == 0:
        return None, None
    return (1 + sum(1 for b in null if b <= obs)) / (1 + R), (1 + sum(1 for b in null if b >= obs)) / (1 + R)


# ---------------------------------------------------------------- analysis

def rate(xs):
    return f"{sum(s['y'] for s in xs)}/{len(xs)}" + (f" ({sum(s['y'] for s in xs) / len(xs):.4f})" if xs else "")


def analyse(rows, spec, R=ROTATIONS, out=print, steps_file=None, jobs=1, extras=True,
            circular=True):
    tdate = tag_dates(rows)
    for t in ("sw115b", "sw133b", "sw134a"):
        if t in tdate and not (tdate[t] or "").startswith("2016"):
            raise AssertionError(f"{t} date {tdate[t]} not in 2016")
    cross, shared = flag_cross(rows, tdate), flag_shared(rows)
    steps, why, swhy, ctx, flag_rule = build(rows, spec, tdate, cross, shared)
    out(f"Tag dates (from S01 Date): " + ", ".join(f"{t} {d}" for t, d in sorted(tdate.items())))
    out(f"Flags: cross-view {len(cross)} rows "
        f"({sum(1 for r in rows if r['line'] in cross and r['focal'] == 1)} wearer), "
        f"same-tag shared {len(shared)} other-voice rows, union {len(cross | shared)}")
    out("Codas: " + ", ".join(f"{k} {why[k]}" for k in CODA_REASONS)
        + f"; total {sum(why.values())} (candidates {len(spec)})")
    assert sum(why.values()) == len(spec)
    out("Transitions of retained codas: " + ", ".join(f"{k} {swhy[k]}" for k in STEP_REASONS)
        + f"; total {sum(swhy.values())}")
    out(f"Flag removals: flagged target codas {flag_rule['target cross']} cross-view, "
        f"{flag_rule['target shared']} shared ({flag_rule['target transitions']} transitions); "
        f"transitions history-blocked {flag_rule['history']}")
    _, _, sw_cross, _, _ = build(rows, spec, tdate, cross, set())
    out(f"  with the cross-view flags alone, {sw_cross['history blocked']} transitions are "
        f"history-blocked; the shared-click flags add {flag_rule['history'] - sw_cross['history blocked']}")
    n = len(steps)
    nz = sum(s["z"] for s in steps)
    yz = sum(s["y"] for s in steps if s["z"])
    out(f"Retained transitions {n}, label changes {sum(s['y'] for s in steps)}, "
        f"cue transitions {nz}, changes among cue {yz}")
    out(f"Change rate: cue {rate([s for s in steps if s['z']])}, "
        f"no cue {rate([s for s in steps if not s['z']])}")
    for zz in (0, 1):
        for aa in (0, 1):
            out(f"  z={zz} a={aa}: {rate([s for s in steps if s['z'] == zz and s['a'] == aa])}")
    if steps_file:
        with open(steps_file, "w", newline="") as f:
            wr = csv.writer(f)
            cols = ["tag", "date", "num", "line", "k", "y"] + list(BASE) + ["z", "a", "zn"]
            wr.writerow(cols + ["tk"])
            for s in steps:
                wr.writerow([s[c] if not isinstance(s[c], float) else f"{s[c]:.12g}"
                             for c in cols] + [str(Fraction(s["tk"], U))])
    if n == 0:
        out("Verdict: evidence gap")
        return {}
    ff = fit(steps, FULL)
    beta = raw_coef(ff, FULL, "z")
    gain, per = heldout(steps)
    se, bs_jk = jackknife(steps)
    lo, hi = math.exp(beta - 1.96 * se), math.exp(beta + 1.96 * se)
    power = phi(math.log(1.5) / se - 1.96) if se > 0 else float("nan")
    by_date = Counter(s["date"] for s in steps if s["z"])
    dom = max(sorted(by_date), key=lambda d: by_date[d])
    dom_tags = Counter(s["tag"] for s in steps if s["z"] and s["date"] == dom)
    beta_dom = raw_coef(fit([s for s in steps if s["date"] != dom], FULL), FULL, "z")
    guard = [s for s in steps if s["a"] == 0]
    beta_guard = raw_coef(fit(guard, FULL), FULL, "z")
    out(f"Full model beta_z {beta:.10f}, OR {math.exp(beta):.4f}, "
        f"jackknife SE {se:.6f}, OR 95% {lo:.4f}-{hi:.4f}, power at OR 1.5 {power:.3f}")
    out(f"Held-out gain {gain:.10f} nats per transition")
    scored = []
    out("Per date: date, transitions, changes, cue transitions, gain")
    for d, (g, nt, ny, nzd) in sorted(per.items()):
        mark = ""
        if ny >= 10:
            scored.append(g)
            mark = " scored"
        out(f"  {d} {nt} {ny} {nzd} {g:+.8f}{mark}")
    out(f"Scored dates positive {sum(1 for g in scored if g > 0)}/{len(scored)}")
    out(f"Dominant date {dom} ({by_date[dom]}/{nz} cue transitions; tags "
        + ", ".join(f"{t} {c}" for t, c in sorted(dom_tags.items()))
        + f"); refit without it beta_z {beta_dom:.6f} (OR {math.exp(beta_dom):.4f})")
    out(f"Contamination guard (no other click within 20 ms of click k): {len(guard)} transitions, "
        f"beta_z {beta_guard:.6f} (OR {math.exp(beta_guard):.4f})")
    fa = fit(steps, AUDIT)
    beta_a = raw_coef(fa, AUDIT, "a")
    res = run_rotations(steps, ctx, R, jobs, circular)
    out("Rotation features: " + ("queried on the cluster circle (post hoc correction)"
                                 if circular else "first published version (no wrap of windows)"))
    bz = [r_[0] for r_ in res]
    ba = [r_[1] for r_ in res]
    p_lower, p_upper = pvals(beta, bz)
    _, pa_upper = pvals(beta_a, ba)
    fmt = lambda p: "unknown" if p is None else f"{p:.4f}"
    out(f"Rotations {R}: p_upper {fmt(p_upper)}, p_lower {fmt(p_lower)}"
        + (f", rotated beta_z mean {sum(bz) / len(bz):.6f}" if bz else ""))
    if bz:
        q = sorted(bz)
        mean_rot = sum(bz) / len(bz)
        out(f"  rotated beta_z 2.5%/50%/97.5%: {q[int(0.025 * len(q))]:.6f} / "
            f"{q[len(q) // 2]:.6f} / {q[min(len(q) - 1, int(0.975 * len(q)))]:.6f}")
        c = beta - mean_rot
        out(f"  post hoc: OR relative to the rotation mean {math.exp(c):.4f}; first version "
            f"shifted the uncentred interval: upper bound {math.exp(c + 1.96 * se):.4f}")
        # post hoc correction after review: paired leave-date-out centring. For each date d,
        # c_(-d) = beta_(-d) - mean over rotations of the same rotation refitted without d.
        G = len(bs_jk)
        cs_ = [bs_jk[i] - sum(r_[2][i] for r_ in res) / len(res) for i in range(G)]
        mr_ = [sum(r_[2][i] for r_ in res) / len(res) for i in range(G)]
        jse = lambda v: math.sqrt((G - 1) / G * sum((x - sum(v) / G) ** 2 for x in v))
        se_c = jse(cs_)
        out(f"  post hoc: paired leave-date-out jackknife of the centred effect: SE {se_c:.6f} "
            f"(uncentred {se:.6f}, rotation mean alone {jse(mr_):.6f}); centred OR 95% "
            f"{math.exp(c - 1.96 * se_c):.4f}-{math.exp(c + 1.96 * se_c):.4f}")
        out("  leave-date-out centred beta_z: " + ", ".join(f"{x:+.4f}" for x in cs_))
    v = verdict(n, nz, yz, beta, p_lower, p_upper, gain, scored, beta_dom, beta_guard, hi)
    out(f"Verdict (H_react): {v}")
    out(f"Audit: coincident click a, OR_a {math.exp(beta_a):.4f} (beta {beta_a:.6f}), "
        f"p_upper {fmt(pa_upper)}; z in audit model OR {math.exp(raw_coef(fa, AUDIT, 'z')):.4f}")
    result = dict(n=n, nz=nz, yz=yz, beta=beta, gain=gain, se=se, lo=lo, hi=hi,
                  beta_dom=beta_dom, beta_guard=beta_guard, p_upper=p_upper,
                  p_lower=p_lower, verdict=v, beta_a=beta_a, pa_upper=pa_upper, dom=dom)
    if not extras:
        return result
    out("Audit change rates by date: date, z=0 a=0 | z=1 a=0 | z=0 a=1 | z=1 a=1")
    for d in sorted({s["date"] for s in steps}):
        sd_ = [s for s in steps if s["date"] == d]
        out(f"  {d} " + " | ".join(rate([s for s in sd_ if s["z"] == zz and s["a"] == aa])
                                   for zz, aa in ((0, 0), (1, 0), (0, 1), (1, 1))))
    pl = [s for s in steps if s["zn"] is not None]
    PN = FULL + ("zn",)
    fp = fit(pl, PN)
    out(f"Future-gap placebo ({len(pl)} transitions with k < n): OR z_next "
        f"{math.exp(raw_coef(fp, PN, 'zn')):.4f}, OR z {math.exp(raw_coef(fp, PN, 'z')):.4f}")
    for label, kw in (("cue window ends 100 ms before t_k", dict(cue_end=U // 10)),
                      ("W = 10 ms", dict(w=U // 100))):
        st2, *_ = build(rows, spec, tdate, cross, shared, **kw)
        b2 = raw_coef(fit(st2, FULL), FULL, "z")
        out(f"Sensitivity {label}: {len(st2)} transitions, {sum(s['z'] for s in st2)} cue, "
            f"OR {math.exp(b2):.4f}")
    out("Post hoc (after scoring, not in the plan): odds ratio of z with subsets of the base")
    for label, names in (("z alone", ("z",)), ("z + lgap", ("lgap", "z")),
                         ("z + base without lgap", tuple(f for f in BASE if f != "lgap") + ("z",)),
                         ("z + lgap + k2 + logk", ("lgap", "k2", "logk", "z")),
                         ("z + own + own_na", ("own", "own_na", "z")),
                         ("z + sw", ("sw", "z")),
                         ("z + prev_i", ("prev_i", "z")),
                         ("z + act", ("act", "z")),
                         ("z + cprev + proj", ("cprev", "proj", "z")),
                         ("z + base without own, own_na", tuple(f for f in BASE if f not in ("own", "own_na")) + ("z",))):
        out(f"  {label}: OR {math.exp(raw_coef(fit(steps, names), names, 'z')):.4f}")
    out("Per tag: tag, transitions, cue, change rate cue | no cue")
    for t in sorted({s["tag"] for s in steps}):
        st = [s for s in steps if s["tag"] == t]
        out(f"  {t} {len(st)} {sum(s['z'] for s in st)} "
            f"{rate([s for s in st if s['z']])} | {rate([s for s in st if not s['z']])}")
    return result


# ---------------------------------------------------------------- self-tests

def T(x):
    return int(Fraction(x) * U)


def self_test():
    ok = True

    def check(cond, msg):
        nonlocal ok
        print(("PASS " if cond else "FAIL ") + msg)
        ok = ok and cond

    # no look-ahead in z and other features
    oth_rows = [make_row(10, "t", 2, ["0.5"], "1.0", 0)]
    o = Others(oth_rows, set())
    tp, tk = T("0.9"), T("1.2")
    # other clicks at 1.0 and 1.5
    z, cprev, proj, act, a, zn = step_features(o, tp, tk, None)
    check(z == 1, "click in gap gives z=1")
    o2 = Others([make_row(11, "t", 1, [], str(Fraction(tk - W20, U) + Fraction(1, 10 ** 9)), 0)], set())
    z, cprev, proj, act, a, _ = step_features(o2, tp, tk, None)
    check(z == 0 and cprev == 0 and proj == 0 and act == 0.0, "click at t_k - W + eps enters no feature")
    check(a == 1, "the same click is seen by the audit coincidence a")
    o3 = Others([make_row(12, "t", 1, [], "1.25", 0)], set())
    f3 = step_features(o3, tp, tk, None)
    check(f3[:4] == (0, 0, 0, 0.0), "click after t_k enters no forecast feature")
    o4 = Others([make_row(13, "t", 1, [], str(Fraction(tk - W20, U)), 0)], set())
    check(step_features(o4, tp, tk, None)[0] == 1, "click exactly at t_k - W is in the cue window")
    o5 = Others([make_row(14, "t", 3, ["0.1", "0.1"], "0.95", 0)], set())
    # clicks 0.95, 1.05, 1.15; cut = 1.18 -> last two 1.05,1.15 project 1.25 (> tk + W = 1.22) -> 0
    check(step_features(o5, tp, tk, None)[2] == 0, "projection outside window gives proj=0")
    o6 = Others([make_row(15, "t", 2, ["0.1"], "1.0", 0)], set())
    check(step_features(o6, tp, tk, None)[2] == 1, "projection 1.2 inside window gives proj=1")

    # selection path
    def wrow(line, tag, start, gaps, num):
        return make_row(line, tag, len(gaps) + 1, gaps, start, 1, num, "2015-01-01")
    rows = [wrow(2, "A", "10.0", ["0.25", "0.25", "0.25"], "1"),    # retained
            wrow(3, "A", "40.0", ["0.2", "0.2", "0.2"], "2"),       # flagged target (cross)
            wrow(4, "B", "40.0", ["0.2005", "0.2", "0.2"], "99"),   # its twin on tag B
            wrow(5, "A", "70.0", ["0.3", "0.3", "0.3"], "3"),       # history blocked by row 3
            wrow(6, "A", "200.0", ["0.2", "0.2"], "4"),             # string length
            make_row(7, "A", 41, ["0.1"] * 40, "300.0", 1, "5", "2015-01-01"),  # unknown end
            make_row(8, "A", 3, ["0.2", "0.2"], "400.0", 0, "6", "2015-01-01"),  # not wearer
            wrow(9, "A", "500.0", ["0.3", "0.3"], "7"),             # unknown other clicks
            make_row(10, "A", 45, ["0.05"] * 40, "498.0", 0, "", "2015-01-01"),
            wrow(11, "A", "600.0", ["0.3", "0.3"], "8"),            # prev coda flagged? no
            ]
    spec = [("1", "aaia"), ("2", "aaaa"), ("3", "aaaa"), ("4", "aaaa"), ("5", "a" * 41),
            ("6", "aaa"), ("7", "aaa"), ("8", "aia"), ("404", "aa")]
    td = {"A": "2015-01-01", "B": "2015-01-01"}
    cross = flag_cross(rows, td)
    check(cross == {3, 4}, "cross-view flag marks both sides")
    steps, why, swhy, ctx, fr = build(rows, spec, td, cross, flag_shared(rows))
    check(why["no S19A match"] == 1 and why["not wearer"] == 1 and why["unknown end"] == 1
          and why["string length"] == 1 and why["flagged target"] == 1 and why["retained"] == 4,
          f"coda reasons {dict(why)}")
    check(swhy["history blocked"] == 3, f"history blocked by flagged row ({swhy['history blocked']})")
    check(swhy["unknown other clicks"] >= 1, f"unknown other clicks abstain ({swhy['unknown other clicks']})")
    check(sum(swhy.values()) == 3 + 3 + 2 + 2, "transitions reconcile")
    ys = [s["y"] for s in steps if s["num"] == "1"]
    check(ys == [0, 1, 1], "labels from per-click string")
    check([s["sw"] for s in steps if s["num"] == "1"] == [0.0, 0.0, math.log(2)], "prior changes count only earlier transitions")
    # shared-click flag
    rows2 = [wrow(2, "A", "10.0", ["0.2", "0.2"], "1"),
             make_row(3, "A", 3, ["0.2", "0.2"], "10.0005", 0)]
    check(flag_shared(rows2) == {3}, "same-tag shared-click row flagged")

    # rotated windows on the cluster circle (post hoc correction after review)
    w_ = make_row(2, "A", 3, ["0.38", "0.38"], "10.0", 1, "1", "d")
    o_ = make_row(3, "A", 2, ["0.4"], "10.1", 0)
    (ca, cb, _), = clusters([w_, o_])
    L_ = cb - ca
    circ = CircOthers([o_], L_)
    flat = Others([o_], set())
    u_ = T("0.38")
    tp_, tk_ = w_["clicks"][1] + u_, w_["clicks"][2] + u_     # 10.76 -> 11.14, past b = 10.76
    check(step_features(flat, tp_, tk_, None)[0] == 0,
          "boundary case: nonperiodic query misses the wrapped click (first version)")
    check(step_features(circ, tp_, tk_, None)[0] == 1,
          "boundary case: circular query sees the click at 10.1 (gap wraps to 10.02-10.36)")
    same = all(step_features(circ, w_["clicks"][k - 1] + u_, w_["clicks"][k] + u_, None)
               == step_features(circ, w_["clicks"][k - 1] + u_ - L_, w_["clicks"][k] + u_ - L_, None)
               for k in (1, 2))
    check(same, "circular features are the same for shifts u and u - L")
    rng_ = random.Random(5)
    agree = True
    o7 = [make_row(20 + i, "A", 4, ["0.13", "0.21", "0.08"], str(Fraction(10, 1) + Fraction(rng_.randrange(700), 1000)), 0)
          for i in range(3)]
    end7 = max(r["last"] for r in o7)
    c7 = CircOthers(o7, end7 - T("10"))
    L7 = end7 - T("10")
    copies = [make_row(100 + 10 * m + i, "A", 4, ["0.13", "0.21", "0.08"], str(Fraction(r["start"] + m * L7, U)), 0)
              for m in range(-30, 31) for i, r in enumerate(o7)]
    f7 = Others(copies, set())
    for _ in range(300):
        t0 = T("10") + rng_.randrange(2 * L7)
        g0 = T("0.05") + rng_.randrange(T("0.4"))
        a1, a2 = step_features(c7, t0, t0 + g0, t0 + 2 * g0), step_features(f7, t0, t0 + g0, t0 + 2 * g0)
        # act counts rows once on the circle; copies count every representative
        agree = agree and a1[:3] == a2[:3] and a1[4:] == a2[4:] and a1[3] <= a2[3]
    check(agree, "circular queries match explicit periodic copies of the other rows")

    # planted effect, reverse effect, zero rotations, Newton vs grid
    def synth(effect, seed):
        rng = random.Random(seed)
        st = []
        for i in range(3000):
            z = 1 if rng.random() < 0.3 else 0
            lgap = rng.gauss(-1.5, 0.4)
            eta = -2.0 + effect * z + 0.3 * lgap
            y = 1 if rng.random() < 1 / (1 + math.exp(-eta)) else 0
            st.append(dict(y=y, z=z, k2=rng.random() < 0.2, logk=math.log(2 + i % 5), lgap=lgap,
                           prev_i=i % 2, sw=0.0, own=rng.random() * 0.2, own_na=i % 3 == 0,
                           cprev=0, proj=rng.random() < 0.1, act=math.log1p(i % 4),
                           date=f"d{i % 6}"))
        for s in st:
            for f in FULL:
                s[f] = float(s[f])
        return st
    for eff, name in ((0.8, "planted reaction"), (-0.8, "planted reverse")):
        st = synth(eff, 7)
        b = raw_coef(fit(st, FULL), FULL, "z")
        gain, per = heldout(st)
        se, _ = jackknife(st)
        bd = raw_coef(fit([s for s in st if s["date"] != "d0"], FULL), FULL, "z")
        null = [0.0] * 19
        pl, pu = pvals(b, null)
        v = verdict(len(st), 900, 200, b, pl, pu, gain, [g for g, *_ in per.values()], bd, b,
                    math.exp(b + 1.96 * se))
        if eff > 0:
            check(b > 0 and v == "supported", f"{name}: beta {b:.3f}, verdict {v}")
            pl0, pu0 = pvals(b, [])
            v0 = verdict(len(st), 900, 200, b, pl0, pu0, gain, [g for g, *_ in per.values()], bd, b, 9)
            check(pu0 is None and v0 != "supported", f"zero rotations: p unknown, verdict {v0}")
        else:
            check(b < 0 and v != "supported", f"{name}: beta {b:.3f}, verdict {v}")
    st = synth(0.5, 3)
    names = ("lgap", "z")
    fr_ = fit(st, names)
    best = objective(st, names, *fr_)
    worse = min(objective(st, names, [fr_[0][0] + d0, fr_[0][1] + d1, fr_[0][2] + d2], fr_[1], fr_[2])
                for d0 in (-0.01, 0, 0.01) for d1 in (-0.01, 0, 0.01) for d2 in (-0.01, 0, 0.01)
                if (d0, d1, d2) != (0, 0, 0))
    check(best < worse, "Newton optimum beats every neighbouring grid point")
    print("ALL PASS" if ok else "SOME FAILED")
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", nargs="?")
    ap.add_argument("--rotations", type=int, default=ROTATIONS)
    ap.add_argument("--steps")
    ap.add_argument("--jobs", type=int, default=1)
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--noncircular", action="store_true",
                    help="earlier version: rotated windows not wrapped on the cluster circle")
    a = ap.parse_args()
    if a.test:
        sys.exit(0 if self_test() else 1)
    if not a.root:
        ap.error("data directory required")
    root = Path(a.root)
    rows, spec = load(root, manifest())
    analyse(rows, spec, a.rotations, steps_file=a.steps, jobs=a.jobs,
            circular=not a.noncircular)


if __name__ == "__main__":
    main()
