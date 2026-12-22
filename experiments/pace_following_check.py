"""Independent check of experiments/pace-following-plan.md (stdlib only).

Usage: python3 -I experiments/pace_following_check.py /path/to/inputs [--no-screen]
Written from the plan text alone; shares no code with pace_following.py.
Post hoc screen (review of #214): a role-1 coda whose click count matches and
whose every inter-click interval lies within 2 ms of a role-1 coda on another
tag recorded the same day is disputed on both tags; a retained event whose
B history (previous, current), target (next B coda) or caller codas include
a disputed row is dropped. --no-screen gives the earlier version.
"""
import csv, hashlib, math, os, sys
from collections import Counter, defaultdict

DEV = {"106a": "2014-04-16", "114b": "2014-04-24", "119b": "2014-04-29",
       "061b": "2015-03-02", "078a": "2015-03-19", "085a": "2015-03-26",
       "090b": "2015-03-31"}
REASONS = ["first", "prev_range", "no_next", "next_early", "next_far",
           "no_caller", "cue_range"]
F = lambda v: "%.6f" % v


def check_sha(d, rel):
    here = os.path.dirname(os.path.abspath(__file__))
    want = {p: h for h, p in (l.split() for l in open(os.path.join(here, "inputs.sha256")) if l.strip())}
    got = hashlib.sha256(open(os.path.join(d, rel), "rb").read()).hexdigest()
    if got != want[rel]:
        sys.exit("SHA-256 mismatch for " + rel)
    print("sha256 ok", rel)


def num(x):
    try:
        v = float(x)
    except ValueError:
        return None
    return None if math.isnan(v) else v


def coda(row_i, unit, role, start, icis):
    while icis and (icis[-1] is None or icis[-1] == 0):
        icis.pop()
    return {"i": row_i, "unit": unit, "role": role, "s": start, "e": start + sum(icis)}


def disputed_rows(rows):
    """0-based indices of role-1 rows duplicated on another same-day tag."""
    groups = defaultdict(list)
    for i, r in enumerate(rows):
        if int(r["Whale"]) != 1:
            continue
        nc = int(r["nClicks"])
        groups[(r["REC"][2:5], nc)].append((r["REC"][2:6], i, [float(r["ICI%d" % j]) for j in range(1, nc)]))
    bad = set()
    for g in groups.values():
        for ta, ia, ga in g:
            for tb, ib, gb in g:
                if ta < tb and max([abs(x - y) for x, y in zip(ga, gb)] or [0]) <= 0.002:
                    bad.update((ia, ib))
    return bad


def load_s01(d):
    rows = list(csv.DictReader(open(os.path.join(d, "S01/sperm-whale-dialogues.csv"), newline="")))
    codas = []
    for i, r in enumerate(rows):
        if r["REC"][2:6] not in DEV:
            continue
        nc = int(r["nClicks"])
        icis = [num(r["ICI%d" % j]) for j in range(1, nc)]
        codas.append(coda(i, r["REC"], int(r["Whale"]), float(r["TsTo"]), icis))
    return rows, codas


def load_s05(d):
    rows = list(csv.DictReader(open(os.path.join(d, "S05/Haifa_annotations.csv"), newline="")))
    codas = [coda(i, r["Recording"], int(r["SegmentWhale"]), float(r["TfS"]),
                  [num(r["ICI%d" % j]) for j in range(1, 40)]) for i, r in enumerate(rows)]
    return rows, codas


def events(unit_codas, B):
    """Yield (reason, event-or-None) for every B coda of the unit."""
    cs = sorted(unit_codas, key=lambda c: (c["s"], c["i"]))
    bs = [c for c in cs if c["role"] == B]
    others = [c for c in cs if c["role"] != B]
    for k, b in enumerate(bs):
        tau = b["e"]
        if k == 0:
            yield "first", None; continue
        P = b["s"] - bs[k - 1]["s"]
        if not 0.5 <= P <= 30:
            yield "prev_range", None; continue
        if k + 1 >= len(bs):
            yield "no_next", None; continue
        nxt = bs[k + 1]
        if nxt["s"] < tau:
            yield "next_early", None; continue
        T = nxt["s"] - b["s"]
        if T > 30:
            yield "next_far", None; continue
        fin = defaultdict(list)
        for c in others:
            if c["e"] <= tau:
                fin[c["role"]].append(c)
        for r in fin:
            fin[r].sort(key=lambda c: (c["e"], c["s"], c["i"]))
        cand = [(fin[r][-1]["e"], fin[r][-1]["s"], -r, r) for r in fin]
        if not cand:
            yield "no_caller", None; continue
        A = max(cand)[3]
        fa = fin[A]
        if not (tau - 10 < fa[-1]["e"] <= tau) or len(fa) < 2:
            yield "no_caller", None; continue
        Q = fa[-1]["s"] - fa[-2]["s"]
        if not 0.5 <= Q <= 30:
            yield "cue_range", None; continue
        n = sum(1 for c in others if tau - 10 < c["e"] <= tau)
        fut = sorted((c for c in others if c["role"] == A and c["s"] > tau),
                     key=lambda c: (c["s"], c["i"]))
        Qf = fut[1]["s"] - fut[0]["s"] if len(fut) >= 2 else None
        dur = b["e"] - b["s"]
        touch = {bs[k - 1]["i"], b["i"], nxt["i"], fa[-1]["i"], fa[-2]["i"]} | {c["i"] for c in fut[:2]}
        yield "retained", {"unit": b["unit"], "P": P, "T": T, "Q": Q, "n": n, "dur": dur, "touch": touch,
                           "Qf": Qf if Qf is not None and 0.5 <= Qf <= 30 else None}


def run(codas, B_of_unit):
    by_unit = defaultdict(list)
    for c in codas:
        by_unit[c["unit"]].append(c)
    cnt, evs = Counter(), []
    for u in by_unit:
        for B in B_of_unit(by_unit[u]):
            for reason, ev in events(by_unit[u], B):
                cnt[reason] += 1
                if ev:
                    evs.append(ev)
    return cnt, evs


def solve(A, b):
    m = len(b)
    M = [A[i][:] + [b[i]] for i in range(m)]
    for c in range(m):
        p = max(range(c, m), key=lambda r: abs(M[r][c]))
        M[c], M[p] = M[p], M[c]
        for r in range(m):
            if r != c:
                f = M[r][c] / M[c][c]
                M[r] = [x - f * y for x, y in zip(M[r], M[c])]
    return [M[i][m] / M[i][i] for i in range(m)]


def fit(X, y):
    k, N = len(X[0]), len(X)
    mu = [sum(r[j] for r in X) / N for j in range(k)]
    sd = [math.sqrt(sum((r[j] - mu[j]) ** 2 for r in X) / N) or 1.0 for j in range(k)]
    ybar = sum(y) / N
    Z = [[(r[j] - mu[j]) / sd[j] for j in range(k)] for r in X]
    A = [[sum(z[a] * z[b] for z in Z) + (a == b) for b in range(k)] for a in range(k)]
    beta = solve(A, [sum(z[a] * (yy - ybar) for z, yy in zip(Z, y)) for a in range(k)])
    return lambda r: ybar + sum(beta[j] * (r[j] - mu[j]) / sd[j] for j in range(k)), beta


def feats(e, cue):
    base = [math.log(e["P"]), math.log(1 + e["n"]), math.log(e["dur"])]
    return base, base + [cue(e)]


def mse(f, rows, y):
    return sum((f(r) - yy) ** 2 for r, yy in zip(rows, y)) / len(y)


def gain(train, test, cue, yf):
    Xb, Xu = zip(*[feats(e, cue) for e in train])
    yt = [yf(e) for e in train]
    fb, _ = fit(list(Xb), yt)
    fu, beta = fit(list(Xu), yt)
    Tb, Tu = zip(*[feats(e, cue) for e in test])
    ys = [yf(e) for e in test]
    mb, mu_ = mse(fb, Tb, ys), mse(fu, Tu, ys)
    return mb, mu_, mb - mu_, beta[-1]


Z = lambda e: math.log(e["Q"])
ZF = lambda e: math.log(e["Qf"])
Y = lambda e: math.log(e["T"])


def lodo(evs, tags, cue=Z, yf=Y, verbose=True, label=""):
    gs = []
    for t in tags:
        test = [e for e in evs if e["tag"] == t]
        train = [e for e in evs if e["tag"] in tags and e["tag"] != t]
        mb, mu_, g, bz = gain(train, test, cue, yf)
        gs.append(g)
        if verbose:
            print("  %s %s n=%d mse_base=%s mse_upd=%s gain=%s z_coef=%s" %
                  (t, DEV[t], len(test), F(mb), F(mu_), F(g), F(bz)))
    print("%s mean gain=%s positive dates=%d/%d" % (label, F(sum(gs) / len(gs)),
                                                    sum(g > 0 for g in gs), len(gs)))


def median(v):
    v = sorted(v); n = len(v)
    return float("nan") if not n else (v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2)


def main(d, screen=True):
    for rel in ("S01/sperm-whale-dialogues.csv", "S05/Haifa_annotations.csv"):
        check_sha(d, rel)
    rows1, c1 = load_s01(d)
    cnt1, ev1 = run(c1, lambda cs: [1])
    unused = sum(1 for r in rows1 if r["REC"][2:6] not in DEV)
    ctx = sum(1 for c in c1 if c["role"] != 1)
    print("\nS01 reconciliation: total=%d unused_tag=%d dev_nonB_context=%d dev_B=%d"
          % (len(rows1), unused, ctx, sum(cnt1.values())))
    for r in REASONS + ["retained"]:
        print("  %s=%d" % (r, cnt1[r]))
    print("  check: %d == %d" % (len(rows1), unused + ctx + sum(cnt1.values())))
    bad = disputed_rows(rows1) if screen else set()
    print("  duplicate screen %s: disputed role-1 rows=%d" % ("on" if screen else "OFF", len(bad)))
    dup = [e for e in ev1 if e["touch"] & bad]
    print("  retained events touching a disputed row (dropped)=%d -> scored %d" % (len(dup), len(ev1) - len(dup)))
    ev1 = [e for e in ev1 if not e["touch"] & bad]
    zero1 = [e for e in ev1 if e["dur"] <= 0]
    print("  retained with zero duration (unscorable, dropped)=%d" % len(zero1))
    ev1 = [e for e in ev1 if e["dur"] > 0]
    for e in ev1:
        e["tag"] = e["unit"][2:6]
    tags = list(DEV)
    print("\nMain LODO (real z):")
    lodo(ev1, tags, label="MAIN")
    per = Counter(e["tag"] for e in ev1)
    dom = max(tags, key=lambda t: per[t])
    print("\nDrop-dominant (dropped %s, n=%d):" % (dom, per[dom]))
    lodo(ev1, [t for t in tags if t != dom], label="DROP")

    rows5, c5 = load_s05(d)
    cnt5, ev5 = run(c5, lambda cs: sorted({c["role"] for c in cs}))
    print("\nS05 reconciliation: total=%d B_candidates=%d" % (len(rows5), sum(cnt5.values())))
    for r in REASONS + ["retained"]:
        print("  %s=%d" % (r, cnt5[r]))
    zero5 = [e for e in ev5 if e["dur"] <= 0]
    print("  retained with zero duration (unscorable, dropped)=%d" % len(zero5))
    ev5 = [e for e in ev5 if e["dur"] > 0]
    Xb, Xu = zip(*[feats(e, Z) for e in ev1])
    fb, _ = fit(list(Xb), [Y(e) for e in ev1])
    fu, beta = fit(list(Xu), [Y(e) for e in ev1])
    print("S05 transfer (frozen on all 7 dates, z_coef=%s):" % F(beta[-1]))
    gs = []
    for u in sorted({e["unit"] for e in ev5}):
        te = [e for e in ev5 if e["unit"] == u]
        Tb, Tu = zip(*[feats(e, Z) for e in te])
        ys = [Y(e) for e in te]
        g = mse(fb, Tb, ys) - mse(fu, Tu, ys)
        print("  %s n=%d gain=%s%s" % (u, len(te), F(g), "" if len(te) >= 10 else " (excluded, <10)"))
        if len(te) >= 10:
            gs.append(g)
    print("TRANSFER mean gain=%s positive=%d/%d" % (F(sum(gs) / len(gs)), sum(g > 0 for g in gs), len(gs)))

    pl = [e for e in ev1 if e["Qf"] is not None]
    print("\nPlacebo events: %d of %d" % (len(pl), len(ev1)))
    print("Real z on placebo events:")
    lodo(pl, tags, label="PLACEBO_REAL")
    print("Future z_f on placebo events:")
    lodo(pl, tags, cue=ZF, label="PLACEBO_FUTURE")

    print("\nPower check y' = y + 0.25(z - ln P):")
    lodo(ev1, tags, yf=lambda e: Y(e) + 0.25 * (Z(e) - math.log(e["P"])), verbose=False, label="POWER")

    print("\nDescriptive median T/P by date (Q<P | Q>=P):")
    for t in tags:
        a = [e["T"] / e["P"] for e in ev1 if e["tag"] == t and e["Q"] < e["P"]]
        b = [e["T"] / e["P"] for e in ev1 if e["tag"] == t and e["Q"] >= e["P"]]
        print("  %s n=%d med=%s | n=%d med=%s" % (t, len(a), F(median(a)), len(b), F(median(b))))
    a = [e["T"] / e["P"] for e in ev1 if e["Q"] < e["P"]]
    b = [e["T"] / e["P"] for e in ev1 if e["Q"] >= e["P"]]
    print("Pooled median T/P (Q<P | Q>=P): n=%d med=%s | n=%d med=%s | difference %s"
          % (len(a), F(median(a)), len(b), F(median(b)), F(median(b) - median(a))))


if __name__ == "__main__":
    main(sys.argv[1], screen="--no-screen" not in sys.argv[2:])
