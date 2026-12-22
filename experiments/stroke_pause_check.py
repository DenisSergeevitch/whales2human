"""Independent recount for experiments/stroke-pause-plan.md.

Written from the plan without importing stroke_pause.py. Own CSV parsing
(column indexes), own difference-equation filter loop, own crossing search,
own medians and Newton solver in plain Python. SciPy is used only to read
the MAT files and to obtain the same Butterworth coefficients.

    python -I experiments/stroke_pause_check.py "$D" [--cases FILE] [--compare FILE] [--p P] [--zero-ici-unknown] [--diagnostics]
    python -I experiments/stroke_pause_check.py --test    # synthetic self-tests

Reproduces every case label, the leave-one-date-out gains, the MH risk
difference, the dominant-date refit, the later-date scores and the pre-coda
placebo pairs (both timing rules). The random
procedures (bootstrap, permutation) are not repeated; --p passes the scorer's
permutation p to the verdict gates, otherwise p is unknown and the checker's
verdict can be at most inconclusive.
"""
import csv
import hashlib
import math
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

from scipy.io import loadmat
from scipy.signal import butter

DEV = {"2014-04-16", "2014-04-24", "2014-04-29", "2015-03-02", "2015-03-19",
       "2015-03-26", "2015-03-31"}
FEAT = ["depth", "depth_rate", "pitch_deg", "logP", "cv", "amp_deg", "phase", "n_codas30"]


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def read_inputs(root):
    pins = {}
    for line in (Path(__file__).parent / "stroke-pause.sha256").read_text().splitlines():
        if line.strip():
            a, b = line.split()
            pins[b] = a
    for name, h in pins.items():
        if (root / name).exists() and sha(root / name) != h:
            sys.exit(f"checksum mismatch {name}")
    return pins


def date_of(s):
    parts = s.strip().replace("/", "-").split("-")
    return "%04d-%02d-%02d" % (int(parts[2]), int(parts[1]), int(parts[0]))


def codas(root, zero_rule=False):
    with open(root / "S01/DominicaCodas.csv", encoding="utf-8-sig", newline="") as f:
        rd = csv.reader(f)
        head = next(rd)
        iN, iD = head.index("codaNUM2018"), head.index("Date")
        num2date = {r[iN]: date_of(r[iD]) for r in rd}
    out = []
    with open(root / "S19A/dswp-2014-2016-retagged-maor-2025.csv", encoding="utf-8-sig", newline="") as f:
        rd = csv.reader(f)
        head = next(rd)
        col = {h: i for i, h in enumerate(head)}
        for ln, r in enumerate(rd, start=2):
            n = int(r[col["nClicks"]])
            m = min(n - 1, 40)
            g = [Fraction(r[col["ICI%d" % j]]) for j in range(1, m + 1)]
            st = Fraction(r[col["TsTo"]])
            fo = r[col["Focal"]].strip()
            # plan step 8: unknown end only above 40 clicks; --zero-ici-unknown
            # restores the earlier (post hoc) rule that a zero interval also hides the end
            ok = n <= 40 and (not zero_rule or min(g, default=1) > 0)
            out.append({"ln": ln, "tag": r[col["Tag"]][2:], "rec": r[col["REC"]], "n": n,
                        "g": g, "st": st, "en": (st + sum(g)) if ok else None,
                        "fo": 1 if fo == "1.0" else (0 if fo == "0.0" else None),
                        "d": num2date.get(r[col["codaNUM2018"]])})
    tags = defaultdict(Counter)
    for c in out:
        if c["d"]:
            tags[c["tag"]][c["d"]] += 1
    tdate = {t: (v.most_common(1)[0][0] if v else None) for t, v in tags.items()}
    for c in out:
        c["td"] = tdate.get(c["tag"])
    return out, tdate


def duplicates(rows):
    flags = set()
    day = defaultdict(list)
    for c in rows:
        if c["td"]:
            day[c["td"]].append(c)
    lim = Fraction(1, 500)
    for grp in day.values():
        for a in grp:
            if a["fo"] != 1:
                continue
            for b in grp:
                if b["tag"] != a["tag"] and b["n"] == a["n"] and \
                        all(abs(a["g"][i] - b["g"][i]) <= lim for i in range(len(a["g"]))):
                    flags.update((a["ln"], b["ln"]))
    return flags


def bandpass(x, b, a):
    """Direct form I: y[n] = (sum b_i x[n-i] - sum_{i>0} a_i y[n-i]) / a_0."""
    order = len(a) - 1
    xs = [0.0] * order
    ys = [0.0] * order
    out = []
    a0 = a[0]
    for v in x:
        acc = b[0] * v
        for i in range(order):
            acc += b[i + 1] * xs[i] - a[i + 1] * ys[i]
        acc /= a0
        xs = [v] + xs[:-1]
        ys = [acc] + ys[:-1]
        out.append(acc)
    return out


def isfin(v):
    return v == v and v not in (float("inf"), float("-inf"))


class Tag:
    def __init__(self, path):
        m = loadmat(path, variable_names=["p", "pitch", "fs"])
        self.fs = Fraction(str(float(m["fs"].flatten()[0])))
        self.p = [float(v) for v in m["p"].flatten()]
        self.q = [float(v) for v in m["pitch"].flatten()]
        b, a = butter(2, [0.10, 0.35], btype="band", fs=float(self.fs))
        self.y = bandpass([v if isfin(v) else 0.0 for v in self.q], list(b), list(a))
        self.up = [i for i in range(1, len(self.y)) if self.y[i - 1] < 0 <= self.y[i]]

    def marks_between(self, lo, hi):
        """Mark indexes i with lo < i <= hi (linear scan from a bisection-free start)."""
        return [i for i in self.up_window(lo, hi)]

    def up_window(self, lo, hi):
        # simple binary search written out
        L, R = 0, len(self.up)
        while L < R:
            mid = (L + R) // 2
            if self.up[mid] <= lo:
                L = mid + 1
            else:
                R = mid
        i = L
        while i < len(self.up) and self.up[i] <= hi:
            yield self.up[i]
            i += 1


def median(v):
    s = sorted(v)
    n = len(s)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2


def state(t, T):
    fs = T.fs
    k = math.floor(t * fs)
    n30, n10 = int(30 * fs), int(10 * fs)
    if k < n30 or k >= len(T.p):
        return "sensor gap", None
    for i in range(k - n30 + 1, k + 1):
        if not (isfin(T.p[i]) and isfin(T.q[i])):
            return "sensor gap", None
    if T.p[k] < 20:
        return "shallow", None
    marks = T.marks_between(math.floor((t - 30) * fs), k)
    if len(marks) < 4:
        return "no rhythm", None
    exact = [Fraction(marks[i + 1] - marks[i]) / fs for i in range(len(marks) - 1)]
    Pq = median(exact)
    iv = [float(x) for x in exact]
    P = float(Pq)
    mu = sum(iv) / len(iv)
    cv = math.sqrt(sum((x - mu) ** 2 for x in iv) / len(iv)) / mu
    if Pq < 3 or Pq > 10 or cv > 0.25:
        return "irregular rhythm", None
    amp = math.sqrt(sum(T.y[i] ** 2 for i in range(k - n30 + 1, k + 1)) / n30)
    if amp < math.pi / 180:
        return "weak rhythm", None
    cq = Fraction(marks[-1]) / fs
    if cq < t - Pq * 3 / 2:
        return "rhythm already interrupted", None
    m = 1
    while cq + m * Pq <= t:
        m += 1
    return None, {"k": k, "P": P, "Pq": Pq, "F": float(cq + m * Pq), "Fq": cq + m * Pq,
                  "depth": T.p[k],
                  "depth_rate": (T.p[k] - T.p[k - n10]) / 10,
                  "pitch_deg": math.degrees(sum(T.q[k - n10 + 1:k + 1]) / n10),
                  "logP": math.log(P), "cv": cv, "amp_deg": math.degrees(amp),
                  "phase": float((t - cq) / Pq)}


def period_k(k, T):
    """Median interval (exact) of marks in samples (k - 30 fs, k]; None below four marks."""
    mk = list(T.up_window(k - int(30 * T.fs), k))
    if len(mk) < 4:
        return None
    return median([Fraction(mk[i + 1] - mk[i]) / T.fs for i in range(len(mk) - 1)])


def placebo_moment(st, T):
    """Earliest t_p = st - 1.5 P(t_p) - 0.1 with 3 <= P(t_p) <= 10, P read at t_p."""
    k = math.floor((st - Fraction(151, 10)) * T.fs)
    while k <= math.floor((st - Fraction(23, 5)) * T.fs):
        P = period_k(k, T) if k >= 0 else None
        if P is not None and 3 <= P <= 10:
            tp = st - P * 3 / 2 - Fraction(1, 10)
            if math.floor(tp * T.fs) == k:
                return tp
        k += 1
    return None


def marks_context(t, rows, flags, cue, own=False):
    w = un = dh = near = False
    n30 = 0
    for r in rows:
        if r["st"] > t or r["st"] <= t - 60:
            continue
        me = cue is not None and r["ln"] == cue["ln"]
        if r["en"] is None:
            if r["st"] > t - 30:
                if not me:
                    un = True
                if r["ln"] in flags:
                    dh = True
            continue
        live = r["en"] > t
        if r["fo"] == 1 and not (own and me) and (live or (cue is not None and r["st"] >= cue["st"])):
            w = True
        if r["ln"] in flags and (live or r["en"] > t - 30):
            dh = True
        if live or r["en"] > t - 10:
            near = True
        if not live and r["en"] > t - 30 and not me:
            n30 += 1
    return w, un, dh, near, n30


def judge(t, kind, T, rows, flags, cue=None, own=False):
    why, f = state(t, T)
    if why:
        return why, None
    w, un, dh, near, n30 = marks_context(t, rows, flags, cue, own)
    if w:
        return "wearer calling", None
    if kind == "control" and near:
        return "coda nearby", None
    if un:
        return "coda end unknown", None
    if dh or (cue is not None and cue["ln"] in flags):
        return "duplicate in history", None
    if any(r["ln"] in flags and t < r["st"] <= t + 15 for r in rows):
        return "duplicate in target", None
    fsf = float(T.fs)
    last = math.floor((f["Fq"] + f["Pq"] / 2) * T.fs)
    if last >= len(T.p):
        return "sensor gap in outcome", None
    for i in range(f["k"] + 1, last + 1):
        if not (isfin(T.p[i]) and isfin(T.q[i])):
            return "sensor gap in outcome", None
    nxt = next(iter(T.up_window(f["k"], 10 ** 12)), None)
    f["Y"] = 1 if (nxt is None or nxt > last) else 0
    f["R"] = 2.0 if nxt is None else min(2.0, max(-0.5, (nxt / fsf - f["F"]) / f["P"]))
    f["n_codas30"] = n30
    f["t"] = float(t)
    return None, f


def cohort(root, pins, rows, tdate, flags, keep=None):
    bytag = defaultdict(list)
    for r in rows:
        bytag[r["tag"]].append(r)
    cases = []
    placebos = []
    tally = Counter()
    for tag in sorted(bytag):
        tr = bytag[tag]
        nonw = [r for r in tr if r["fo"] == 0]
        if all(r["fo"] is None for r in tr):
            tally["cue: tag without wearer label"] += len(tr)
            continue
        fn = [n for n in pins if n.startswith("S06/") and n[9:13] == tag]
        if not fn or not (root / fn[0]).exists():
            tally["cue: no sensor file"] += len(nonw)
            continue
        T = Tag(root / fn[0])
        if keep is not None:
            keep[tag] = T
        prev = None
        order = sorted(nonw, key=lambda r: (r["en"] is None, r["en"] if r["en"] is not None else 0, r["ln"]))
        for r in order:
            if r["en"] is None:
                tally["cue: cue end unknown"] += 1
                continue
            if math.floor(r["en"] * T.fs) >= len(T.p):
                tally["cue: outside sensor record"] += 1
                continue
            why, f = judge(r["en"], "cue", T, tr, flags, r)
            if why is None and prev is not None and r["en"] - prev < 10:
                why = "spacing"
            if why:
                tally["cue: " + why] += 1
                continue
            prev = r["en"]
            tally["cue: retained"] += 1
            f.update(tag=tag, date=tdate[tag], cue=1, line=r["ln"])
            cases.append(f)
            pl = {"date": tdate[tag], "Y": f["Y"]}
            for key, tp in (("", placebo_moment(r["st"], T)),
                            ("_old", r["st"] - f["Pq"] * 3 / 2 - Fraction(1, 10))):
                if tp is None:
                    why_p, g = "no placebo-local timing", None
                else:
                    why_p, g = judge(tp, "placebo", T, tr, flags)
                    if why_p is None and g["Fq"] + g["Pq"] / 2 >= r["st"]:
                        why_p = "placebo window overlaps cue"
                pl["why" + key] = why_p
                pl["Yp" + key] = None if why_p else g["Y"]
            placebos.append(pl)
        j = 0
        while Fraction(10 * j) * T.fs <= len(T.p) - 1:
            why, f = judge(Fraction(10 * j), "control", T, tr, flags)
            j += 1
            if why:
                tally["control: " + why] += 1
                continue
            tally["control: retained"] += 1
            f.update(tag=tag, date=tdate[tag], cue=0, line=0)
            cases.append(f)
        print("  checked", tag, file=sys.stderr)
    return cases, tally, placebos


# ---------------------------------------------------------------- plain-Python model

def solve(A, b):
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for c in range(n):
        piv = max(range(c, n), key=lambda r: abs(M[r][c]))
        M[c], M[piv] = M[piv], M[c]
        for r in range(n):
            if r != c and M[r][c] != 0:
                fct = M[r][c] / M[c][c]
                M[r] = [x - fct * y for x, y in zip(M[r], M[c])]
    return [M[i][n] / M[i][i] for i in range(n)]


def fit(X, y, lam=1.0):
    d = len(X[0])
    Z = [[1.0] + row for row in X]
    w = [0.0] * (d + 1)
    for _ in range(200):
        g = [0.0] * (d + 1)
        H = [[0.0] * (d + 1) for _ in range(d + 1)]
        for z, yy in zip(Z, y):
            s = sum(a * b for a, b in zip(z, w))
            q = 1 / (1 + math.exp(-s))
            e, v = q - yy, q * (1 - q)
            for i in range(d + 1):
                g[i] += e * z[i]
                vi = v * z[i]
                Hi = H[i]
                for j in range(i, d + 1):
                    Hi[j] += vi * z[j]
        for i in range(d + 1):
            for j in range(i):
                H[i][j] = H[j][i]
        for i in range(1, d + 1):
            g[i] += lam * w[i]
            H[i][i] += lam
        step = solve(H, g)
        w = [a - b for a, b in zip(w, step)]
        if max(abs(s) for s in step) < 1e-10:
            break
    return w


def scale(train, test):
    d = len(train[0])
    mu = [sum(r[i] for r in train) / len(train) for i in range(d)]
    sd = [math.sqrt(sum((r[i] - mu[i]) ** 2 for r in train) / len(train)) for i in range(d)]
    sd = [s if s > 0 else 1.0 for s in sd]
    f = lambda rows: [[(r[i] - mu[i]) / sd[i] for i in range(d)] for r in rows]
    return f(train), f(test)


def prob(w, X):
    return [1 / (1 + math.exp(-(w[0] + sum(a * b for a, b in zip(w[1:], x))))) for x in X]


def brier(p, y):
    return sum((a - b) ** 2 for a, b in zip(p, y)) / len(y)


def score(cases, train_dates, test_dates):
    res = {}
    tr = [c for c in cases if c["date"] in train_dates]
    for dt in test_dates:
        te = [c for c in cases if c["date"] == dt]
        if not te or not any(c["cue"] for c in te):
            continue
        trn = [c for c in tr if c["date"] != dt] if dt in train_dates else tr
        yb = [c["Y"] for c in trn]
        yt = [c["Y"] for c in te]
        out = []
        for withcue in (False, True):
            cols = FEAT + (["cue"] if withcue else [])
            a, b = scale([[float(c[x]) for x in cols] for c in trn], [[float(c[x]) for x in cols] for c in te])
            w = fit(a, yb)
            out.append((prob(w, b), w))
        (pb, _), (pc, wc) = out
        cue_i = [i for i, c in enumerate(te) if c["cue"]]
        res[dt] = {"gain": brier(pb, yt) - brier(pc, yt), "coef": wc[-1],
                   "excess": sum(yt[i] - pb[i] for i in cue_i) / len(cue_i)}
    return res


def mh(cases):
    num = den = 0.0
    for tag in sorted({c["tag"] for c in cases}):
        g = [c for c in cases if c["tag"] == tag]
        n1 = sum(1 for c in g if c["cue"])
        n0 = len(g) - n1
        if n1 and n0:
            a = sum(c["Y"] for c in g if c["cue"])
            b = sum(c["Y"] for c in g if not c["cue"])
            num += (a * n0 - b * n1) / (n1 + n0)
            den += n1 * n0 / (n1 + n0)
    return num / den


def decide(folds, rd, dfolds, p):
    """Plan verdict from the gates. p is the permutation p-value, or None when
    the null test was not performed; an unknown p never passes the gate."""
    gain = sum(v["gain"] for v in folds.values()) / len(folds)
    if gain <= 0 or rd <= 0:
        return "fails"
    dgain = sum(v["gain"] for v in dfolds.values()) / len(dfolds) if dfolds else float("nan")
    ok = (sum(v["gain"] > 0 for v in folds.values()) * 2 > len(folds)
          and all(v["coef"] > 0 for v in folds.values())
          and p is not None and p <= 0.05
          and dgain > 0 and bool(dfolds) and all(v["coef"] > 0 for v in dfolds.values()))
    return "supported" if ok else "inconclusive"


def synthetic_tag(marks, n=2000):
    T = object.__new__(Tag)
    T.fs, T.p, T.q, T.y, T.up = Fraction(10), [100.0] * n, [0.0] * n, [0.1] * n, list(marks)
    return T


def self_test():
    # crossing train: ~4.8 s strokes slowing to ~7.8 s just before a coda at 100-101 s
    marks = [100, 150, 199, 249, 297, 343, 387, 434, 484, 537, 582, 627, 678, 725, 774, 854,
             930, 1002, 1084, 1162, 1235, 1307, 1384, 1460, 1540, 1622, 1701, 1774, 1843]
    T = synthetic_tag(marks)
    why, f = judge(Fraction(101), "cue", T, [], set())
    assert why is None
    tp = placebo_moment(Fraction(100), T)
    assert tp == 100 - period_k(math.floor(tp * T.fs), T) * 3 / 2 - Fraction(1, 10)
    _, g = judge(tp, "placebo", T, [], set())
    _, g_old = judge(100 - f["Pq"] * 3 / 2 - Fraction(1, 10), "placebo", T, [], set())
    assert g["Fq"] + g["Pq"] / 2 < 100
    assert (float(tp), g["Y"], g_old["Y"]) == (92.4, 0, 1), (tp, g["Y"], g_old["Y"])
    # later marks cannot move t_p
    T2 = synthetic_tag([m for m in marks if m <= math.floor(tp * 10)] + [930, 931, 1500])
    assert placebo_moment(Fraction(100), T2) == tp
    # gates: every deterministic gate passes, the null test was or was not run
    good = {d: {"gain": 0.01, "coef": 0.5} for d in "abcdef"}
    assert decide(good, 0.1, dict(list(good.items())[:5]), 0.01) == "supported"
    assert decide(good, 0.1, dict(list(good.items())[:5]), None) == "inconclusive"
    assert decide(good, 0.1, dict(list(good.items())[:5]), 0.2) == "inconclusive"
    bad = {d: {"gain": -0.01, "coef": -0.5} for d in "abcdef"}
    assert decide(bad, -0.1, bad, None) == "fails"
    print("checker self-test passed: unknown permutation p (null test not run) gives "
          "inconclusive, never supported")
    print("checker self-test passed: placebo t_p 92.4 s from its own past (label 0), "
          "cue-end rule 88.8 s (label 1); t_p unchanged after replacing later marks")


# ---------------------------------------------------------------- post hoc diagnostics (review of #426)

def vdir(c):
    r = c["depth_rate"]
    return "descending" if r > 0.3 else ("ascending" if r < -0.3 else "level")


def dives_of(p, surface=10):
    """Dive number per sample: maximal runs of finite depth >= surface m; -1 elsewhere."""
    out, n, inside = [], -1, False
    for v in p:
        deep = isfin(v) and v >= surface
        if deep and not inside:
            n += 1
        inside = deep
        out.append(n if deep else -1)
    return out


def own_cases(tags, bytag, flags, tdate):
    """The wearer's own coda ends scored with the cue rules; the wearer-calling rule
    ignores the cue row itself; spacing among own codas."""
    out = []
    for tag, T in tags.items():
        rows, prev = bytag[tag], None
        for r in sorted((r for r in rows if r["fo"] == 1 and r["en"] is not None),
                        key=lambda r: (r["en"], r["ln"])):
            if math.floor(r["en"] * T.fs) >= len(T.p):
                continue
            why, f = judge(r["en"], "cue", T, rows, flags, r, own=True)
            if why is None and prev is not None and r["en"] - prev < 10:
                why = "spacing"
            if why:
                continue
            prev = r["en"]
            f.update(tag=tag, date=tdate[tag], cue=2, line=r["ln"])
            out.append(f)
    return out


def diagnose(root, pins, cases, tags, rows, flags, tdate):
    print("DIAGNOSTICS (post hoc, review of #426; random dive bootstrap not repeated)")
    bytag = defaultdict(list)
    for r in rows:
        bytag[r["tag"]].append(r)
    dv = {t: dives_of(T.p) for t, T in tags.items()}
    for c in cases:
        c["dive"] = dv[c["tag"]][c["k"]]
    dev = [c for c in cases if c["date"] in DEV]
    cues = [c for c in dev if c["cue"]]
    top = Counter(c["tag"] for c in cues).most_common(1)[0][0]

    def line(label, g):
        a = [c["Y"] for c in g if c["cue"]]
        b = [c["Y"] for c in g if not c["cue"]]
        print(f"  {label}: cues {sum(a)}/{len(a)}, controls {sum(b)}/{len(b)}, MH RD {mh(g):+.3f}")
    for d in ("descending", "level", "ascending"):
        line(d, [c for c in dev if vdir(c) == d])
    for lab, lo, hi in (("20-100 m", 20, 100), ("100-300 m", 100, 300), (">=300 m", 300, 1e9)):
        line(lab, [c for c in dev if lo <= c["depth"] < hi])
    for lab, g in (("all", dev), ("without " + top, [c for c in dev if c["tag"] != top])):
        obs = exp = n = 0
        for c in g:
            if c["cue"]:
                m = [x["Y"] for x in g if not x["cue"] and x["tag"] == c["tag"] and vdir(x) == vdir(c)
                     and abs(x["depth"] - c["depth"]) <= 25]
                if m:
                    n += 1
                    obs += c["Y"]
                    exp += sum(m) / len(m)
        print(f"  matched (tag, direction, depth within 25 m), {lab}: {n} cues, {obs} observed vs {exp:.2f} expected")
    for lab, g in (("cue cases", cues), ("delayed", [c for c in cues if c["Y"]])):
        ep = set()
        for c in g:
            ts = sorted(x["t"] for x in cues if x["tag"] == c["tag"])
            i = ts.index(c["t"])
            while i > 0 and ts[i] - ts[i - 1] <= 600:
                i -= 1
            ep.add((c["tag"], ts[i]))
        print(f"  {lab}: {len(g)}, tags {len({c['tag'] for c in g})}, episodes (600 s) {len(ep)}, "
              f"dives {len({(c['tag'], c['dive']) for c in g})}")
    own = [c for c in own_cases(tags, bytag, flags, tdate) if c["date"] in DEV]
    for c in own:
        c["dive"] = dv[c["tag"]][c["k"]]
    both = {(c["tag"], c["dive"]) for c in cues} & {(c["tag"], c["dive"]) for c in own}
    for lab, keep in (("all tags", lambda c: True), ("without " + top, lambda c: c["tag"] != top),
                      ("without " + top + ", dives with both",
                       lambda c: c["tag"] != top and (c["tag"], c["dive"]) in both)):
        a = [c["Y"] for c in cues if keep(c)]
        b = [c["Y"] for c in own if keep(c)]
        print(f"  other-whale vs own coda, {lab}: {sum(a)}/{len(a)} vs {sum(b)}/{len(b)}")
    win = [c for c in dev if not c["cue"] and any(
        c["t"] < r["st"] <= c["Fq"] + c["Pq"] / 2 for r in bytag[c["tag"]])]
    print(f"  controls with a coda starting in (t, F + P/2]: {len(win)}, delayed {sum(c['Y'] for c in win)}")
    acc = {}
    tally = Counter()
    for c in cues:
        if c["tag"] not in acc:
            fn = [n for n in pins if n.startswith("S06/") and n[9:13] == c["tag"]][0]
            m = loadmat(root / fn, variable_names=["Aw"])
            b, a = butter(2, [0.10, 0.35], btype="band", fs=float(tags[c["tag"]].fs))
            z = bandpass([v if isfin(v) else 0.0 for v in m["Aw"][:, 2].tolist()], list(b), list(a))
            acc[c["tag"]] = [i for i in range(1, len(z)) if z[i - 1] < 0 <= z[i]]
        last = math.floor((c["Fq"] + c["Pq"] / 2) * tags[c["tag"]].fs)
        tally[(c["Y"], any(c["k"] < i <= last for i in acc[c["tag"]]))] += 1
    print(f"  Aw z crossing in the outcome window: delayed {tally[(1, True)]}/{tally[(1, True)] + tally[(1, False)]}, "
          f"not delayed {tally[(0, True)]}/{tally[(0, True)] + tally[(0, False)]}")


def main():
    if "--test" in sys.argv:
        self_test()
        return
    root = Path(sys.argv[1])
    out = sys.argv[sys.argv.index("--cases") + 1] if "--cases" in sys.argv else None
    cmp_ = sys.argv[sys.argv.index("--compare") + 1] if "--compare" in sys.argv else None
    pins = read_inputs(root)
    zero = "--zero-ici-unknown" in sys.argv
    print("coda end rule:", "zero interval or more than 40 clicks = unknown (post hoc sensitivity)"
          if zero else "more than 40 clicks = unknown (plan rule)")
    rows, tdate = codas(root, zero)
    flags = duplicates(rows)
    tags = {} if "--diagnostics" in sys.argv else None
    cases, tally, placebos = cohort(root, pins, rows, tdate, flags, tags)
    print("duplicate-flagged rows", len(flags))
    for k in sorted(tally):
        print(f"  {k}: {tally[k]}")
    cue_total = sum(v for k, v in tally.items() if k.startswith("cue:"))
    ctl_total = sum(v for k, v in tally.items() if k.startswith("control:"))
    print(f"  cue candidates {cue_total} (non-wearer rows plus unlabelled-tag rows), control candidates {ctl_total}")
    if out:
        with open(out, "w", newline="") as f:
            w = csv.writer(f, delimiter="\t")
            w.writerow(["tag", "date", "cue", "line", "t", "Y", "R"] + FEAT)
            for c in cases:
                w.writerow([c["tag"], c["date"], c["cue"], c["line"], f"{c['t']:.4f}", c["Y"],
                            f"{c['R']:.6f}"] + [f"{float(c[x]):.9f}" for x in FEAT])
    if cmp_:
        with open(cmp_) as f:
            other = list(csv.DictReader(f, delimiter="\t"))
        key = lambda r: (r["tag"], r["cue"], r["line"], r["t"])
        a = {key({k: str(v) if k != "t" else f"{v:.4f}" for k, v in c.items()}): c for c in cases}
        b = {key(r): r for r in other}
        same = set(a) & set(b)
        ydiff = sum(1 for k in same if str(a[k]["Y"]) != b[k]["Y"])
        fdiff = max((abs(float(a[k][x]) - float(b[k][x])) for k in same for x in FEAT), default=0)
        print(f"compare: checker {len(a)} cases, scorer {len(b)}, shared {len(same)}, "
              f"only checker {len(set(a) - set(b))}, only scorer {len(set(b) - set(a))}, "
              f"Y disagreements {ydiff}, max feature difference {fdiff:.2e}")
    dev = [c for c in cases if c["date"] in DEV]
    dates = sorted(DEV)
    folds = score(dev, set(dates), dates)
    for d, v in folds.items():
        print(f"  fold {d}: gain {v['gain']:+.9f} coef {v['coef']:+.6f} excess {v['excess']:+.6f}")
    mg = sum(v["gain"] for v in folds.values()) / len(folds)
    print(f"development mean gain {mg:+.10f}, positive {sum(v['gain'] > 0 for v in folds.values())}/{len(folds)}, "
          f"MH RD {mh(dev):+.6f}")
    per = Counter(c["date"] for c in dev if c["cue"])
    dom = max(dates, key=lambda d: per[d])
    rest = [d for d in dates if d != dom]
    df = score([c for c in dev if c["date"] != dom], set(rest), rest)
    print(f"dominant {dom} dropped: mean gain {sum(v['gain'] for v in df.values()) / len(df):+.10f}, "
          f"coefs " + " ".join(f"{v['coef']:+.6f}" for v in df.values()))
    for key, lab in (("", "placebo P at the placebo moment"), ("_old", "earlier version, P at cue end")):
        sc = [p for p in placebos if p["why" + key] is None and p["date"] in DEV]
        pairs = Counter((p["Y"], p["Yp" + key]) for p in sc)
        print(f"{lab}: reasons {dict(sorted(Counter(p['why' + key] or 'scored' for p in placebos).items()))}; "
              f"development pairs {len(sc)}, cue-only {pairs[(1, 0)]}, before-only {pairs[(0, 1)]}, "
              f"both {pairs[(1, 1)]}")
    pval = float(sys.argv[sys.argv.index("--p") + 1]) if "--p" in sys.argv else None
    print(f"verdict from the gates with permutation p {pval if pval is not None else 'unknown (not repeated here)'}: "
          f"{decide(folds, mh(dev), df, pval)}")
    later = sorted({c["date"] for c in cases} - DEV)
    tf = score(cases, set(dates), later)
    for d, v in tf.items():
        print(f"  later {d}: gain {v['gain']:+.9f} excess {v['excess']:+.6f}")
    print(f"later mean gain {sum(v['gain'] for v in tf.values()) / len(tf):+.10f}, "
          f"MH RD {mh([c for c in cases if c['date'] not in DEV]):+.6f}")
    if "--diagnostics" in sys.argv:
        diagnose(root, pins, cases, tags, rows, flags, tdate)


if __name__ == "__main__":
    main()
