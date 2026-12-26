"""Third count, by the reviewing agent, written from the text of plan.md. Shares no code with lemur_next.py or check.py. numpy, scipy.
   python3 -I review_check.py TABLES [DRAWS]     TABLES = folder "analyses" of the supplement"""
import sys, collections
from pathlib import Path
import numpy as np
from scipy.stats import t as student
T = Path(sys.argv[1]); DRAWS = int(sys.argv[2]) if len(sys.argv) > 2 else 199
rng = np.random.default_rng(7)
def lines(p, enc="latin1"): return [l.replace('"', "").split("\t") for l in p.read_text(enc).splitlines() if l.strip()]
KIND = {}
for g in "ABFJ":
    h, *r = lines(T / f"attr_{g}.txt")
    for x in r:
        d = dict(zip(h, x)); KIND[g, d["ID"]] = "s" if d["age"].strip() == "sub" else d["sex"]
# group B: the attribute table calls one male goz, the departures gor
ids = collections.defaultdict(set)
h, *r = lines(T / "numbprec.txt")
raw = collections.defaultdict(list)
for x in r:
    d = dict(zip(h, x[-len(h):])); raw[d["group"], int(d["eventID"])].append(d); ids[d["group"]].add(d["ID"])
if ("B", "gor") not in KIND: KIND["B", "gor"] = KIND.pop(("B", "goz"))
print("names in attributes but not in departures:", [k for k in KIND if k[1] not in ids[k[0]]], "| the other way:", [(g, w) for g in ids for w in ids[g] if (g, w) not in KIND])
ev = []; why = collections.Counter()
for (g, e), rows in sorted(raw.items()):
    if any(x["numbprec"] in ("NA", "") for x in rows): why["no place"] += 1; continue
    rows = sorted(rows, key=lambda x: (int(x["numbprec"]), float(x["lat_ini_f"]) if x["role"] != "ini" and x["lat_ini_f"] != "NA" else -1))
    seen = []; 
    for x in rows:
        if x["ID"] in [s[0] for s in seen]: why["cut"] += 1; break
        seen.append((x["ID"], int(x["numbprec"]), 0. if x["role"] == "ini" else float(x["lat_ini_f"]) if x["lat_ini_f"] != "NA" else None))
    ev.append([g, e, seen])
cnt = collections.Counter(x[0] for x in ev); k = collections.Counter()
for x in ev:
    n = cnt[x[0]]; nb = n // 5 + (n % 5 >= 3); x += [k[x[0]], min(k[x[0]] // 5, nb - 1)]; k[x[0]] += 1
print("departures", len(ev), dict(cnt), dict(why), "| blocks", len({(x[0], x[4]) for x in ev}))

# ---- part 1
def joint(lo, ok, hi=300):
    o = []
    for g, e, s, i, b in ev:
        for u in range(len(s)):
            for v in range(u + 1, len(s)):
                (a, pa, ta), (c, pc, tc) = s[u], s[v]
                if None in (ta, tc) or pa == pc or not lo <= abs(ta - tc) <= hi or not ok(KIND[g, a], KIND[g, c]): continue
                if ta > tc: a, c = c, a
                o.append(((g, a), (g, c), (g, b), i))              # winner, loser, block, number
    return o
def ci(m, bl):
    m = np.array(m, float); u = sorted(set(bl)); ix = np.array([u.index(b) for b in bl]); n = np.bincount(ix).astype(float); s = np.bincount(ix, m)
    est = s.sum() / n.sum(); r = s - est * n; K = len(u); eff = n.sum() ** 2 / (n ** 2).sum()
    half = student.ppf(.975, max(2, eff - 1)) * np.sqrt((r ** 2).sum() * K / (K - 1)) / n.sum(); return est, est - half, est + half
class Rec:
    """share named right by the record of each animal in the other blocks; guard = neighbouring departures also left out"""
    def __init__(s, o, guard=0):
        s.bl = sorted({x[2] for x in o}); s.b = np.array([s.bl.index(x[2]) for x in o]); an = sorted({w for x in o for w in x[:2]})
        s.A = np.zeros((len(o), len(an))); s.N = s.A.copy()
        for n, x in enumerate(o): s.A[n, an.index(x[0])] = 1; s.A[n, an.index(x[1])] = -1
        s.N = np.abs(s.A)
        num = np.array([x[3] for x in o]); gr = np.array([x[2][0] for x in o]); s.tr = []
        for b in range(len(s.bl)):
            me = s.b == b; same = gr == s.bl[b][0]; s.tr.append(same & ((num < num[me].min() - guard) | (num > num[me].max() + guard)) if guard else same & ~me)
        s.M = np.zeros((len(o), len(o)))                            # difference of the two records as a linear form of the signs
        for b in range(len(s.bl)):
            me = np.where(s.b == b)[0]; tr = s.tr[b]; den = s.N[tr].sum(0) + 2
            s.M[np.ix_(me, np.where(tr)[0])] = (s.A[me] / den) @ s.A[tr].T
    def marks(s, sign):
        d = (s.M @ sign) * sign; return np.where(np.abs(d) < 1e-12, .5, d > 0)
    def test(s, draws=20000):
        one = np.ones(len(s.b)); m = s.marks(one); e = m.mean()
        nul = np.array([s.marks(rng.choice([-1., 1.], len(s.bl))[s.b]).mean() for _ in range(draws)])
        return (*ci(m, list(s.b)), len(m), (1 + (np.abs(nul - .5) >= abs(e - .5) - 1e-12).sum()) / (1 + draws))
def show(n, x): print("  %-62s %.1f%% (%.1f to %.1f) of %d  p %.4f" % (n, 100 * x[0], 100 * x[1], 100 * x[2], x[3], x[4]))
ff = lambda a, b: a == b == "f"; ad = lambda a, b: "s" not in (a, b); ss = lambda a, b: a == b and a != "s"; mm = lambda a, b: a == b == "m"
print("PART 1")
show("T-2531's rule, two females (THE TEST)", Rec(joint(1, ff)).test())
o = joint(3, ff); m = []; bl = []
for w, l, b, i in o:
    r = [1 if x[0] == w else -1 for x in o if x[2] != b and {x[0], x[1]} == {w, l}]
    if r: m.append(.5 if sum(r) == 0 else float(sum(r) > 0)); bl.append(b)
print("  T-2023's rule, two females: %.1f%% (%.1f to %.1f) of %d" % (*[100 * v for v in ci(m, bl)], len(m)))
show("all adults", Rec(joint(1, ad)).test(1000))
print(" reviewer's rows")
for G_ in (2, 5): show("two females, %d neighbouring departures also kept out" % G_, Rec(joint(1, ff), G_).test())
show("two males only", Rec(joint(1, mm)).test())
show("two females and two males together (no female-male pair)", Rec(joint(1, ss)).test())
fj = joint(1, ff)
by = collections.defaultdict(dict)
for w, l, b, i in fj: by[tuple(sorted((w, l)))][i] = w
def near(groups, shuffle=False, lags=(1,)):
    """same first animal in two departures of a pair that are lag numbers apart; shuffle = departures of a group in random order"""
    a = n = 0
    pm = {g: rng.permutation(cnt[g]) if shuffle else np.arange(cnt[g]) for g in groups}
    for p, v in by.items():
        if p[0][0] in groups:
            w = {pm[p[0][0]][i]: x for i, x in v.items()}
            for i in w:
                for L in lags:
                    if i + L in w: n += 1; a += w[i] == w[i + L]
    return a, n
for gs in ("A", "B", "F", "J", "ABF", "ABFJ"):
    a, n = near(gs); a2, n2 = near(gs, lags=range(2, 60)); nul = [near(gs, True) for _ in range(2000)]
    print("   two females, same order in neighbouring departures, group %-5s %d of %d = %.0f%%; further apart %.0f%% of %d; p against random order %.4f" % (
        gs, a, n, 100 * a / n, 100 * a2 / n2, n2, (1 + sum(x / max(m, 1) >= a / n for x, m in nul)) / 2001))

# ---- part 2
S = {}; DSI = {}
for g in "ABFJ":
    nm = sorted(ids[g]); S[g] = []
    for gg, e, s, i, b in ev:
        if gg != g: continue
        pl = [x[1] for x in s]
        for j in range(1, len(s)):
            if pl.count(pl[j]) > 1 or pl.count(pl[j - 1]) > 1: continue
            gone = [nm.index(x[0]) for x in s[:j]]; still = np.ones(len(nm), bool); still[gone] = False
            if still.sum() > 1: S[g].append((i, b, gone[-1], nm.index(s[j][0]), still, (j - 1) / (len(nm) - 2) - .5, (e, j)))
    hh, *rr = lines(T / f"dsi_{g}.txt"); hh = [("col" if (g, x) == ("J", "cor") else x) for x in hh if x]
    q = np.array([[float(x.replace(",", ".")) if x not in ("NA", "") else 0. for x in y[-len(hh):]] if len(y) <= len(hh) else [float(x.replace(",", ".")) if x not in ("NA", "") else 0. for x in y[:len(hh)]] for y in rr[:len(hh)]])
    q = np.maximum(q, q.T); np.fill_diagonal(q, 0); ix = [hh.index(w) for w in nm]; DSI[g] = q[np.ix_(ix, ix)]
print("PART 2: steps", sum(map(len, S.values())), {g: len(S[g]) for g in S})
def design(st, G, pair, friend=None):
    n = len(st); la = np.array([s[2] for s in st]); x = np.array([s[5] for s in st]); E = np.eye(G)
    c = [np.broadcast_to(E, (n, G, G)), E[None] * x[:, None, None]]; sd = [1.5] * G + [1.] * G
    if pair:
        P = np.zeros((n, G, G * G)); 
        for j in range(G): P[np.arange(n), j, la * G + j] = 1
        c.append(P); sd += [.5] * (G * G)
    if friend is not None: c.append(np.sqrt(friend)[la][:, :, None]); sd += [1.]
    return np.concatenate(c, 2), np.array(sd) ** -2.
def newton(X, mask, y, lam, off0=None):
    b = np.zeros(X.shape[2]); Y = np.eye(X.shape[1])[y]
    for _ in range(30):
        e = np.where(mask, X @ b, -np.inf); e -= e.max(1, keepdims=True); p = np.exp(e); p /= p.sum(1, keepdims=True)
        gr = np.tensordot(p - Y, X, ([0, 1], [0, 1])) + lam * b; mu = (p[:, :, None] * X).sum(1); Z = X * np.sqrt(p)[:, :, None]; Z = Z.reshape(-1, Z.shape[2])
        H = Z.T @ Z - mu.T @ mu + np.diag(lam); d = np.linalg.solve(H, gr); b -= d
        if np.abs(d).max() < 1e-8: break
    return b, np.linalg.inv(H)
def prob(X, mask, b):
    e = np.where(mask, X @ b, -np.inf); e -= e.max(1, keepdims=True); p = np.exp(e); return p / p.sum(1, keepdims=True)
def held(st, G, scale=(1, 1, 1), kinds=(False, True), friend=None):
    i = np.array([s[0] for s in st]); b = np.array([s[1] for s in st]); y = np.array([s[3] for s in st]); mask = np.array([s[4] for s in st]); out = []
    for pair in kinds:
        X, lam = design(st, G, pair, friend); P = np.zeros((len(st), G)); lam = lam.copy(); lam[:G] /= scale[0] ** 2; lam[G:2 * G] /= scale[1] ** 2; lam[2 * G:2 * G + G * G * pair] /= scale[2] ** 2
        for k in set(b):
            te = b == k; tr = (i < i[te].min() - 2) | (i > i[te].max() + 2); w, _ = newton(X[tr], mask[tr], y[tr], lam); P[te] = prob(X[te], mask[te], w)
        out.append(P)
    return out, y, mask, b
def sq(P, y): return ((P - np.eye(P.shape[1])[y]) ** 2).sum(1)
def gain(O, Q, bl):
    u = sorted(set(bl)); ix = np.array([u.index(x) for x in bl]); o = np.bincount(ix, O); q = np.bincount(ix, Q); est = 1 - q.sum() / o.sum(); r = o - q - est * o; K = len(u); eff = o.sum() ** 2 / (o ** 2).sum()
    h = student.ppf(.975, max(2, eff - 1)) * np.sqrt((r ** 2).sum() * K / (K - 1)) / o.sum(); return 100 * est, 100 * (est - h), 100 * (est + h)
R = {g: held(S[g], len(ids[g])) for g in S}
O = np.concatenate([sq(R[g][0][0], R[g][1]) for g in R]); Q = np.concatenate([sq(R[g][0][1], R[g][1]) for g in R]); BL = [(g, x) for g in R for x in R[g][3]]
print("  THE TEST: taken off by the name %+.2f%% (%+.2f to %+.2f); squared error own %.3f, told %.3f" % (*gain(O, Q, BL), O.sum(), Q.sum()))
bl = np.concatenate([1 / R[g][2].sum(1) for g in R]); hit = [np.concatenate([R[g][0][k].argmax(1) == R[g][1] for g in R]).mean() for k in (0, 1)]
print("  named right: blind %.1f%%, own %.1f%%, told %.1f%%; own against blind %+.2f%%" % (100 * bl.mean(), 100 * hit[0], 100 * hit[1], 100 * (1 - O.sum() / (1 - bl).sum())))
# closest friend: does each animal's own eagerness explain it? friends among those still there, ties shared
seen = exp = var = blind = 0.
for g in S:
    for n, s in enumerate(S[g]):
        f = np.where(s[4], DSI[g][s[2]], -1); top = (f == f.max()) / (f == f.max()).sum(); p = R[g][0][0][n]
        seen += top[s[3]]; exp += top @ p; var += (top ** 2) @ p - (top @ p) ** 2; blind += top.sum() / s[4].sum()
n = len(O); print(" reviewer's rows\n  closest friend goes next: seen %.1f of %d (%.1f%%), blind %.1f, expected from own eagerness %.1f (%.1f%%), z %.2f" % (seen, n, 100 * seen / n, blind, exp, 100 * exp / n, (seen - exp) / var ** .5))
# one pull of friends shared by the four groups on top of eagerness: fitted on all steps, then range by leaving out blocks; and held out
def pooled(drop=None):
    num = den = 0.
    for g in S:
        G = len(ids[g]); st = [s for s in S[g] if drop is None or (g, s[1]) not in drop]; X, lam = design(st, G, False, DSI[g]); lam = lam.copy(); lam[-1] = 1e-6
        b, V = newton(X, np.array([s[4] for s in st]), np.array([s[3] for s in st]), lam); num += b[-1] / V[-1, -1]; den += 1 / V[-1, -1]
    return num / den, den ** -.5
b0, se0 = pooled(); U = sorted(set(BL)); jk = np.array([pooled({u})[0] for u in U]); se = np.sqrt((len(U) - 1) / len(U) * ((jk - jk.mean()) ** 2).sum())
print("  pull of friends %+.3f; range from the curvature %+.3f to %+.3f; range by leaving out blocks %+.3f to %+.3f" % (b0, b0 - 1.96 * se0, b0 + 1.96 * se0, b0 - 1.96 * se, b0 + 1.96 * se))
for nm_, sc in (("as in the plan", (1, 1)), ("eagerness pulled harder (0.5, slope 0.3)", (1 / 3, .3))):
    o_, q_ = [], []
    for g in S:
        G = len(ids[g]); st = S[g]; (P0,), y, mask, b = held(st, G, (*sc, 1), (False,)); X, lam = design(st, G, False, DSI[g]); lam = lam.copy(); lam[:G] /= sc[0] ** 2; lam[G:2 * G] /= sc[1] ** 2; i = np.array([s[0] for s in st]); P1 = np.zeros_like(P0)
        for k in set(b):
            te = b == k; tr = (i < i[te].min() - 2) | (i > i[te].max() + 2); w, _ = newton(X[tr], mask[tr], y[tr], lam)
            # pull taken from all four groups without this block and its neighbours
            nb = {(g, k), (g, k - 1), (g, k + 1)}; w[-1] = pooled(nb)[0]; P1[te] = prob(X[te], mask[te], w)
        o_.append(sq(P0, y)); q_.append(sq(P1, y))
    o_, q_ = np.concatenate(o_), np.concatenate(q_)
    print("  held out, ONE friend number shared by all groups, %s: %+.2f%% (%+.2f to %+.2f); own against blind %+.2f%%" % (nm_, *gain(o_, q_, BL), 100 * (1 - o_.sum() / (1 - bl).sum())))
# p of the main test: departures dealt by the own forecast fitted on all steps
def dealt():
    o = q = 0.
    for g in S:
        G = len(ids[g]); st = S[g]; w = W[g]; nm = sorted(ids[g]); new = []; order = {}
        for gg, e, s, i, b in ev:
            if gg != g: continue
            x = [nm.index(s[0][0])]
            for j in range(1, len(s)):
                u = w[:G] + w[G:] * ((j - 1) / (G - 2) - .5) + rng.gumbel(size=G); u[x] = -np.inf; x.append(int(u.argmax()))
            order[e] = x
        for s in st:
            e, j = s[6]; x = order[e]; m_ = np.ones(G, bool); m_[x[:j]] = False; new.append((s[0], s[1], x[j - 1], x[j], m_, s[5], s[6]))
        (A, B), y, _, _ = held(new, G); o += sq(A, y).sum(); q += sq(B, y).sum()
    return 1 - q / o
W = {}
for g in S:
    X, lam = design(S[g], len(ids[g]), False); W[g] = newton(X, np.array([s[4] for s in S[g]]), np.array([s[3] for s in S[g]]), lam)[0]
nul = np.array([dealt() for _ in range(DRAWS)]); est = 1 - Q.sum() / O.sum()
print("  p of the main test %.3f (%d made-up sets, mean %+.2f%%)" % ((1 + (nul >= est).sum()) / (1 + DRAWS), DRAWS, 100 * nul.mean()))
