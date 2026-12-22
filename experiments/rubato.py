"""Rubato pull: does a partner's coda duration pull the listener's next coda?

Implements the frozen plan in experiments/rubato-plan.md. Standard library
only. Reads Assayag et al.'s retagged table (S19A) from outside the
checkout and checks its SHA-256 before parsing.

    python3 -I experiments/rubato.py "$D/S14/dswp-2014-2016-retagged-maor-2025.csv"
    python3 -I experiments/rubato.py FILE --details      # one line per opportunity
    python3 -I experiments/rubato.py --self-check         # synthetic checks only
"""

import csv
import hashlib
import random
import sys
from collections import Counter, defaultdict

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"

DEV = ["sw106a", "sw114b", "sw119b", "sw061b", "sw078a", "sw085a", "sw090b"]
LATER = ["sw091b", "sw097a", "sw100b", "sw115b", "sw133b", "sw134a", "sw103a"]
ALT = {"sw106a": "sw106b", "sw119b": "sw119a", "sw078a": "sw078c",
       "sw090b": "sw090a", "sw091b": "sw091a", "sw100b": "sw100a",
       "sw133b": "sw133a"}
SEED = 20261221
DRAWS = 4000


def load(path):
    raw = open(path, "rb").read()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != SHA:
        sys.exit("S19A checksum mismatch: %s" % digest)
    rows = list(csv.DictReader(raw.decode("utf-8").splitlines()))
    codas = []
    for i, x in enumerate(rows):
        n = int(x["nClicks"])
        gaps = [float(x["ICI%d" % k]) for k in range(1, 41)][: max(0, n - 1)]
        start = float(x["TsTo"])
        dur = sum(gaps)
        codas.append({
            "row": i + 2,  # CSV row number, header = 1
            "tag": x["Tag"], "rec": x["REC"], "role": x["Whale"],
            "type": x["guy_coda_type"], "n": n, "gaps": gaps,
            "start": start, "dur": dur, "end": start + dur,
        })
    return codas


def same_pattern(a, b):
    return a["n"] == b["n"] and all(abs(p - q) < 0.002 for p, q in zip(a["gaps"], b["gaps"]))


def opportunities(codas, tag, buffer=0.5, window=15.0, types=None, listener=None):
    """Return (list of opportunities, Counter of abstentions) for one tag view."""
    out, why = [], Counter()
    byrec = defaultdict(list)
    for c in codas:
        if c["tag"] == tag:
            byrec[c["rec"]].append(c)
    for rec, cs in byrec.items():
        cs.sort(key=lambda c: (c["start"], c["row"]))
        for j, b1 in enumerate(cs):
            B = b1["role"]
            if listener == "wearer" and B != "1":
                continue
            if listener == "other" and B == "1":
                continue
            prevB = [c for c in cs[:j] if c["role"] == B]
            if not prevB:
                why["no b0"] += 1
                continue
            b0 = prevB[-1]
            T = b1["type"]
            if types and T not in types:
                why["type filtered"] += 1
                continue
            if b0["type"] != T:
                why["b0 other type"] += 1
                continue
            if not (0 < b1["start"] - b0["start"] <= window):
                why["b0 too early"] += 1
                continue
            cands = [c for c in cs if c["role"] != B and c["type"] == T
                     and c["start"] >= b0["start"] and c["end"] <= b1["start"] - buffer]
            if not cands:
                why["no past cue"] += 1
                continue
            a1 = max(cands, key=lambda c: (c["end"], c["row"]))
            if same_pattern(a1, b0):
                why["past cue duplicates b0"] += 1
                continue
            A = a1["role"]
            # Revision 1 (before any real outcome): the control must start while
            # b1 is still in progress, so neither whale can have heard the
            # other's complete coda before starting its own.
            fut = [c for c in cs if c["role"] == A and c["type"] == T
                   and b1["start"] <= c["start"] < b1["end"]]
            if not fut:
                why["no future control"] += 1
                continue
            a2 = min(fut, key=lambda c: (c["start"], c["row"]))
            if same_pattern(a2, b1):
                why["future control duplicates b1"] += 1
                continue
            hist = [c for c in prevB[:-1] if c["type"] == T and b0["start"] - c["start"] <= 60.0][-3:]
            m = b0["dur"] - sum(c["dur"] for c in hist) / len(hist) if hist else 0.0
            out.append({
                "tag": tag, "rec": rec, "T": T, "B": B, "A": A,
                "rows": (b0["row"], b1["row"], a1["row"], a2["row"]),
                "y": b1["dur"] - b0["dur"], "xP": a1["dur"] - b0["dur"],
                "xF": a2["dur"] - b0["dur"], "m": m, "d0": b0["dur"],
                "b1": b1["dur"], "a1": a1["dur"], "a2": a2["dur"],
            })
            why["eligible"] += 1
    return out, why


def solve(XtX, Xty):
    n = len(XtX)
    M = [row[:] + [Xty[i]] for i, row in enumerate(XtX)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        if abs(M[piv][col]) < 1e-12:
            return None
        M[col], M[piv] = M[piv], M[col]
        for r in range(n):
            if r != col:
                f = M[r][col] / M[col][col]
                for k in range(col, n + 1):
                    M[r][k] -= f * M[col][k]
    return [M[i][n] / M[i][i] for i in range(n)]


def design(ops, cols, mu):
    X = []
    for o in ops:
        row = [1.0]
        for c in cols:
            row.append(o["d0"] - mu.get(o["T"], o["d0"]) if c == "z" else o[c])
        X.append(row)
    return X


def ols(ops, cols, mu):
    X = design(ops, cols, mu)
    y = [o["y"] for o in ops]
    k = len(X[0])
    XtX = [[sum(r[a] * r[b] for r in X) for b in range(k)] for a in range(k)]
    Xty = [sum(r[a] * yy for r, yy in zip(X, y)) for a in range(k)]
    return solve(XtX, Xty)


def type_means(ops):
    s, n = defaultdict(float), Counter()
    for o in ops:  # b0 durations of training opportunities define the type mean
        s[o["T"]] += o["d0"]
        n[o["T"]] += 1
    return {t: s[t] / n[t] for t in s}


def predict(beta, ops, cols, mu):
    return [sum(b * v for b, v in zip(beta, row)) for row in design(ops, cols, mu)]


def mse(beta, ops, cols, mu):
    p = predict(beta, ops, cols, mu)
    return sum((pp - o["y"]) ** 2 for pp, o in zip(p, ops)) / len(ops)


HIST, CUE, CTRL, JOINT = ["m", "z"], ["m", "z", "xP"], ["m", "z", "xF"], ["m", "z", "xP", "xF"]


def joint_contrast(ops):
    mu = type_means(ops)
    b = ols(ops, JOINT, mu)
    bp = ols(ops, CUE, mu)
    return (None if b is None else (b[3], b[4], b[3] - b[4])), (None if bp is None else bp[3])


def bootstrap(bydate, draws=DRAWS, seed=SEED):
    rng = random.Random(seed)
    dates = sorted(bydate)
    d_list, p_list = [], []
    for _ in range(draws):
        pick = [rng.choice(dates) for _ in dates]
        ops = [o for d in pick for o in bydate[d]]
        if len(ops) < 6:
            continue
        j, bp = joint_contrast(ops)
        if j is None or bp is None:
            continue
        d_list.append(j[2])
        p_list.append(bp)
    def ci(v):
        v = sorted(v)
        return v[int(0.025 * len(v))], v[int(0.975 * len(v)) - 1]
    return ci(d_list), ci(p_list), len(d_list)


def date_mean_mse(train_ops_by_date, test_by_date, cols, lodo):
    errs = {}
    for d, test in test_by_date.items():
        if not test:
            continue
        train = [o for dd, v in train_ops_by_date.items() if not (lodo and dd == d) for o in v]
        mu = type_means(train)
        beta = ols(train, cols, mu)
        errs[d] = mse(beta, test, cols, mu)
    return errs


def evaluate(train_by_date, test_by_date, lodo, label):
    ops = [o for v in test_by_date.values() for o in v]
    print("\n== %s: %d opportunities on %d dates" % (label, len(ops), sum(1 for v in test_by_date.values() if v)))
    if len(ops) < 6:
        print("too few opportunities to fit")
        return None
    j, bp = joint_contrast(ops)
    print("joint fit on these opportunities: betaP %.4f  betaF %.4f  delta %.4f   betaP alone %.4f" % (j[0], j[1], j[2], bp))
    absP = sum(abs(o["b1"] - o["a1"]) for o in ops) / len(ops)
    absF = sum(abs(o["b1"] - o["a2"]) for o in ops) / len(ops)
    print("mean |d(b1)-d(a1)| %.4f s   mean |d(b1)-d(a2)| %.4f s   (published-style contrast)" % (absP, absF))
    ciD, ciP, nb = bootstrap(test_by_date)
    print("date bootstrap (%d draws): delta 95%% [%.4f, %.4f]   betaP 95%% [%.4f, %.4f]" % (nb, ciD[0], ciD[1], ciP[0], ciP[1]))
    pos = tot = 0
    for d in sorted(test_by_date):
        v = test_by_date[d]
        line = "  %s n=%3d" % (d, len(v))
        if len(v) >= 15:
            jd, bpd = joint_contrast(v)
            if jd is not None:
                tot += 1
                pos += jd[2] > 0
                line += "  betaP %+.4f betaF %+.4f delta %+.4f" % jd
        print(line)
    print("delta > 0 on %d of %d dates with >= 15 opportunities" % (pos, tot))
    eh = date_mean_mse(train_by_date, test_by_date, HIST, lodo)
    ec = date_mean_mse(train_by_date, test_by_date, CUE, lodo)
    ef = date_mean_mse(train_by_date, test_by_date, CTRL, lodo)
    mh, mc, mf = (sum(e.values()) / len(e) for e in (eh, ec, ef))
    gP, gF = mh - mc, mh - mf
    print("date-mean MSE (s^2): history %.6f  cue %.6f  control %.6f   gainP %+.6f  gainF %+.6f" % (mh, mc, mf, gP, gF))
    for d in sorted(eh):
        print("  %s history %.6f cue %.6f control %.6f" % (d, eh[d], ec[d], ef[d]))
    if len(ops) < 60:
        verdict = "inconclusive (fewer than 60 opportunities)"
    elif j[2] <= 0 or gP <= gF:
        verdict = "retire: shared situation suffices"
    elif bp > 0 and ciP[0] > 0 and ciD[0] > 0 and tot and pos * 3 >= 2 * tot and gP > max(0.0, gF):
        verdict = "candidate response"
    else:
        verdict = "inconclusive"
    print("VERDICT:", verdict)
    return verdict


def collect(codas, tags, **kw):
    bydate, why = {}, Counter()
    for t in tags:
        ops, w = opportunities(codas, t, **kw)
        bydate[t] = ops
        why.update(w)
    return bydate, why


def report(codas, details=False):
    dev, wdev = collect(codas, DEV)
    later, wlat = collect(codas, LATER)
    print("Abstentions, development:", dict(sorted(wdev.items())))
    print("Abstentions, later:", dict(sorted(wlat.items())))
    v1 = evaluate(dev, dev, True, "PRIMARY development, leave-one-date-out")
    v2 = evaluate(dev, later, False, "LATER dates, fit on all development")
    print("\n-- pre-listed sensitivity (development, never used to rescue a verdict)")
    variants = [
        ("buffer 1.5 s", dict(buffer=1.5)),
        ("window 8 s", dict(window=8.0)),
        ("type 1+1+3 only", dict(types={"1+1+3"})),
        ("wearer listener (B = role 1)", dict(listener="wearer")),
        ("non-wearer listener", dict(listener="other")),
    ]
    for name, kw in variants:
        d, _ = collect(codas, DEV, **kw)
        evaluate(d, d, True, "SENS " + name)
    d = {k: v for k, v in dev.items() if k != "sw061b"}
    evaluate(d, d, True, "SENS development without sw061b")
    alt_tags = [ALT.get(t, t) for t in DEV]
    d, _ = collect(codas, alt_tags)
    evaluate(d, d, True, "SENS alternate views " + " ".join(alt_tags))
    if details:
        print("\ntag rec type B A rows(b0,b1,a1,a2) y xP xF m")
        for bd in (dev, later):
            for t in sorted(bd):
                for o in bd[t]:
                    print(o["tag"], o["rec"], o["T"], o["B"], o["A"], ",".join(map(str, o["rows"])),
                          "%+.4f %+.4f %+.4f %+.4f" % (o["y"], o["xP"], o["xF"], o["m"]))
    return v1, v2


def synthetic(kind, seed, n_events=900):
    """Fake tag: two roles calling at overlapping random times.

    drift: duration = slow shared random walk + role offset + noise.
    copy:  duration pulled toward the other role's last *completed* coda
           (mutual copying), around a fixed mean, no shared drift.
    both:  copying on top of the shared drift.
    """
    rng = random.Random(seed)
    starts = []
    for role in ("1", "2"):
        t = rng.random()
        while t < n_events * 1.2:
            starts.append((t, role))
            t += 0.6 + 2.4 * rng.random()
    starts.sort()
    cs, last_own, row = [], {}, 2
    walk_t, walk = 0.0, 1.0
    for t, role in starts:
        while walk_t < t:  # shared drift sampled on a 1 s grid
            walk += rng.gauss(0, 0.01)
            walk_t += 1.0
        offset = 0.05 if role == "1" else -0.05
        heard = [c for c in cs if c["role"] != role and c["end"] <= t]
        other = heard[-1]["dur"] if heard else 1.0
        own = last_own.get(role, 1.0 + offset)
        if kind == "drift":
            d = walk + offset + rng.gauss(0, 0.03)
        elif kind == "copy":
            d = 1.0 + offset + 0.4 * (own - 1.0 - offset) + 0.4 * (other - own) + rng.gauss(0, 0.03)
        else:
            d = walk + offset + 0.4 * (other - own) + rng.gauss(0, 0.03)
        last_own[role] = d
        cs.append({"row": row, "tag": "syn", "rec": "r%d" % int(t // 300), "role": role, "type": "X",
                   "n": 5, "gaps": [d / 4] * 4, "start": t, "dur": d, "end": t + d})
        row += 1
    return cs


def self_check():
    for kind in ("drift", "copy", "both"):
        bydate = {}
        for s in range(6):
            cs = synthetic(kind, s)
            for c in cs:
                c["tag"] = "syn%d" % s
            ops, _ = opportunities(cs, "syn%d" % s)
            bydate["syn%d" % s] = ops
        ops = [o for v in bydate.values() for o in v]
        j, bp = joint_contrast(ops)
        print("synthetic %-5s n=%d betaP %+.3f betaF %+.3f delta %+.3f" % (kind, len(ops), j[0], j[1], j[2]))
        if kind == "drift":
            assert j[2] <= 0.05, "drift alone must not produce a past-over-control advantage"
        else:
            assert j[2] > 0.15, "copying must produce a past-over-control advantage"
    print("self-check passed")


if __name__ == "__main__":
    if "--self-check" in sys.argv:
        self_check()
    else:
        args = [a for a in sys.argv[1:] if not a.startswith("--")]
        if not args:
            sys.exit(__doc__)
        report(load(args[0]), details="--details" in sys.argv)
