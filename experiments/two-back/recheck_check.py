"""POST HOC separate recount of recheck.py (26 December 2026). Shares no code with run.py, recheck.py or
experiments/count_order.py: own readers (csv, xlrd), own features, Newton's method instead of L-BFGS, exact
fractions for T-284's forecast, and direct re-selection of the rows for every placement of the disputed credits.
Usage: python3 -I recheck_check.py DIALOGUES.csv RETAG.csv S04_DIR
"""
import csv, itertools, math, os, sys
from collections import Counter, defaultdict
from fractions import Fraction as F
import numpy as np
import xlrd

dlg, retag, mayd = sys.argv[1:4]
MONTH = {"מרץ": 3, "מאי": 5}
DEVDAYS = {(2014, 4, 16), (2014, 4, 24), (2014, 4, 29), (2015, 3, 2), (2015, 3, 19), (2015, 3, 26), (2015, 3, 31)}
CUT = {"sw061b": 26830, "sw078a": 35600, "sw085a": 34260, "sw090b": 32485, "sw106a": 30655, "sw106b": 32175,
       "sw114b": 23390, "sw119a": 33470, "sw119b": 31620}  # suspected release, seconds (experiments/dive.py)
SHEETS = [f"sw140a_Coda_{k}" for k in (2, 3, 15, 16)] + [f"sw140b_Coda_{k}" for k in (11, 12, 13, 14, 25)] \
    + [f"sw143a_Coda_{k}" for k in (1, 2, 3, 4, 5, 6, 7, 9)]
C15, C16 = "sw140a_Coda_15", "sw140a_Coda_16"


def shared(a, b):
    return len(a) == len(b) and all(abs(float(x) - float(y)) <= 0.002 for x, y in zip(a, b))


# ---- readers: every wearer coda is (row, start, gaps)
s19 = defaultdict(list); s19day = {}
for i, r in enumerate(csv.DictReader(open(retag, encoding="utf-8-sig", newline="")), 2):
    d, m, y = r["Date"].split("-"); s19day[r["Tag"]] = (int(y), MONTH.get(m) or int(m), int(d))
    if r["Focal"] and float(r["Focal"]) == 1:
        s19[r["Tag"]].append((i, float(r["TsTo"]), [r[f"ICI{k}"] for k in range(1, min(41, int(r["nClicks"])))]))
sheets = {}
for f in SHEETS:
    sh = xlrd.open_workbook(os.path.join(mayd, f + ".xls")).sheet_by_name("Sheet1"); q = []
    for r in range(1, sh.nrows):
        t = [F(repr(v)) for v in sh.row_values(r)[4:] if v != ""]
        if t and sh.cell_value(r, 1) == 1:
            q.append((r + 1, t[0], [b - a for a, b in zip(t, t[1:])]))
    sheets[f] = sorted(q, key=lambda c: c[1])


def cases(seq, bad=frozenset()):
    seq = sorted(seq, key=lambda c: float(c[1])); n = [len(c[2]) + 1 for c in seq]; k = [min(x, 11) - 3 for x in n]
    for j in range(2, len(seq)):
        g = [float(seq[j - u][1]) - float(seq[j - u - 1][1]) for u in (0, 1)]
        if min(n[j - 2:j + 1]) < 3 or not all(0 < x <= 120 for x in g) or {c[0] for c in seq[j - 2:j + 1]} & bad:
            continue
        old = [k[u] for u in range(j) if n[u] >= 3]; mix = [k[u] for u in range(max(0, j - 6), j - 1) if n[u] >= 3]
        yield dict(row=seq[j][0], y=k[j], a=k[j - 1], b=k[j - 2], z=math.log(min(max(g[0], .3), 120)) - 1.5, old=Counter(old), mix=Counter(mix))


def s19_cases(limit):
    src = {t: [c for c in q if not limit or t not in CUT or c[1] + sum(map(float, c[2])) < CUT[t] - 30] for t, q in s19.items()}
    bad = set()
    for t, u in itertools.combinations(src, 2):
        if s19day[t] == s19day[u]:
            for c, e in itertools.product(src[t], src[u]):
                if c[2] and shared(c[2], e[2]):
                    bad |= {c[0], e[0]}
    return {t: list(cases(q, bad)) for t, q in src.items()}


# ---- models
def tensor(rows, pi, mix, cue):
    X = np.zeros((len(rows), 9, 21))
    for i, r in enumerate(rows):
        for c in range(9):
            if c:
                X[i, c, c - 1] = 1; X[i, c, 7 + c] = r["z"]
            X[i, c, 16:21] = [c == r["a"], (c == r["a"]) * r["z"], math.log((r["old"][c] + 2 * pi[c]) / (sum(r["old"].values()) + 2)),
                              r["mix"][c] / max(1, sum(r["mix"].values())), c == r["b"]]
    return X[:, :, [j for j in range(21) if (mix or j != 19) and (cue or j != 20)]]


def soft(X, w):
    s = X @ w; s -= s.max(1, keepdims=True); p = np.exp(s)
    return p / p.sum(1, keepdims=True)


def newton(X, y, lam):
    n, _, f = X.shape; w = np.zeros(f); pen = np.r_[np.zeros(8), np.full(f - 8, lam)]; obs = X[np.arange(n), y].sum(0)

    def cost(v):
        return -np.log(soft(X, v)[np.arange(n), y]).sum() + .5 * (pen * v * v).sum()
    for _ in range(200):
        p = soft(X, w); mean = np.einsum("nk,nkf->nf", p, X); grad = mean.sum(0) - obs + pen * w
        if np.abs(grad).max() < 1e-9:
            break
        H = np.einsum("nk,nkf,nkg->fg", p, X, X) - mean.T @ mean + np.diag(pen); step = np.linalg.solve(H, grad); h = 1.0
        while cost(w - h * step) > cost(w) + 1e-10 and h > 1e-6:
            h /= 2
        w = w - h * step
    return w


def logp(train, tests, mix, cue, lam=1.0):
    y = [r["y"] for r in train]; pi = [(y.count(c) + .5) / (len(y) + 4.5) for c in range(9)]
    w = newton(tensor(train, pi, mix, cue), np.array(y), lam); P = [soft(tensor(t, pi, mix, cue), w) for t in tests]
    return [np.log2(p[np.arange(len(t)), [r["y"] for r in t]]) for p, t in zip(P, tests)], P


base = s19_cases(False); dev = [r for t in sorted(base) if s19day[t] in DEVDAYS for r in base[t]]
later = [r for t in sorted(base) if s19day[t] not in DEVDAYS for r in base[t]]
may = [dict(r, f=f) for f in SHEETS for r in cases(sheets[f])]; T = [may, later]
m0, m2, mm, mb = (logp(dev, T, *k)[0] for k in ((0, 0), (0, 1), (1, 0), (1, 1)))
g = mb[0] - mm[0]; f = np.array([r["f"] for r in may])
print(f"recount rows: dev {len(dev)}, later {len(later)}, May {len(may)}; frozen G {g.mean():+.4f}")

# ---- (g) T-284's forecast in exact fractions
lab = lambda n: min(3, max(0, n - 4))


def blocks(seq, bad=frozenset()):
    seq = sorted(seq, key=lambda c: (c[1], c[0])); ties = Counter(c[1] for c in seq); run, out = [], []
    for c in seq + [None]:
        stop = c is None or c[0] in bad or ties[c[1]] > 1
        if stop or (run and (c[1] - run[-1][1] > 10 or c[1] - run[-1][1] <= sum(run[-1][2]))):
            out += [run[i:i + 10] for i in range(0, len(run), 10) if len(run[i:i + 10]) >= 3]; run = []
        if not stop:
            run.append(c)
    return [[lab(len(c[2]) + 1) for c in b] for b in out]


PICK = ["sw106a", "sw114b", "sw119a", "sw061b", "sw078a", "sw085a", "sw090a"]
raw = defaultdict(list)
for i, r in enumerate(csv.DictReader(open(dlg, encoding="utf-8-sig", newline="")), 2):
    if int(r["Whale"]) == 1:
        raw[r["REC"]].append((i, F(r["TsTo"]), [F(r[f"ICI{k}"]) for k in range(1, int(r["nClicks"]))]))
mb4 = {s: blocks(q) for s, q in sheets.items()}
for name, on in (("original", False), ("release screen", True)):
    src = {k: [c for c in q if not on or k[:6] not in CUT or c[1] + sum(c[2]) < CUT[k[:6]] - 30] for k, q in raw.items()}
    B = []
    for tag in PICK:
        rival = [c[2] for k, q in src.items() if k[:5] == tag[:5] and k[:6] != tag for c in q]
        for k in src:
            if k[:6] == tag:
                B += blocks(src[k], {c[0] for c in src[k] if any(len(v) == len(c[2]) and all(abs(x - y) < F(2, 1000) for x, y in zip(v, c[2])) for v in rival)})
    n1, n2, n3 = Counter(x for b in B for x in b), Counter(p for b in B for p in zip(b, b[1:])), Counter(p for b in B for p in zip(b, b[1:], b[2:]))
    p0 = lambda x: (n1[x] + F(1, 2)) / (sum(n1.values()) + 2)
    p1 = lambda b, x: (n2[b, x] + 4 * p0(x)) / (sum(n2[b, v] for v in range(4)) + 4)
    p2 = lambda a, b, x: (n3[a, b, x] + 4 * p1(b, x)) / (sum(n3[a, b, v] for v in range(4)) + 4)
    day = defaultdict(list)
    for s, bs in mb4.items():
        for b in bs:
            day[s[:5]] += [math.log2(p2(*t) / p1(*t[1:])) for t in zip(b, b[1:], b[2:])]
    print(f"recount (g) trained on T-284 {name}, {sum(map(len, B))} codas: May P2 over P1 equal dates {np.mean([np.mean(v) for v in day.values()]):+.4f}, "
          f"pooled {np.mean(sum(day.values(), [])):+.4f} on {sum(map(len, day.values()))}")

# ---- (h) disputed credits, rows selected again for each placement
val = {(r["f"], r["row"]): x for r, x in zip(may, g)}; rest = [x for (s, _), x in val.items() if s not in (C15, C16)]


def lots(s, k, need=(), ban=()):
    for ch in itertools.combinations([c[0] for c in sheets[s]], k):
        if set(need) <= set(ch) and not set(ch) & set(ban):
            left = [val[s, r["row"]] for r in cases(sheets[s], set(ch))]; yield len(left), sum(left)


for name, one, two in (("any rows", ((), ()), ((), ())), ("rows allowed by T-202", ((4,), (10, 18)), ((), (19, 21)))):
    G = [(sum(rest) + u[1] + v[1]) / (len(rest) + u[0] + v[0]) for u, v in itertools.product(list(lots(C15, 3, *one)), list(lots(C16, 6, *two)))]
    print(f"recount (h) {name}: {len(G)} placements, G {min(G):+.4f} to {max(G):+.4f}, above 0: {sum(x > 0 for x in G)}")
print(f"recount (h) without both clips: G {np.mean(rest):+.4f} on {len(rest)}")

# ---- (i) to (l)
for i, name in enumerate(("S04", "S19A later")):
    print(f"recount (i) {name}: two back on base {(m2[i] - m0[i]).mean():+.4f}, mix on base {(mm[i] - m0[i]).mean():+.4f}, two back after mix {(mb[i] - mm[i]).mean():+.4f}, "
          f"mix after two back {(mb[i] - m2[i]).mean():+.4f}, two back minus mix {(m2[i] - mm[i]).mean():+.4f}, both on base {(mb[i] - m0[i]).mean():+.4f}")
one = {s: g[f != s].mean() for s in SHEETS}
print("recount (j) leave one worksheet out: " + f"{min(one.values()):+.4f} (without {min(one, key=one.get)}) to {max(one.values()):+.4f} (without {max(one, key=one.get)}), above 0: {sum(x > 0 for x in one.values())}; "
      + "penalty " + ", ".join(f"{v:g} {(logp(dev, [may], 1, 1, v)[0][0] - logp(dev, [may], 1, 0, v)[0][0]).mean():+.4f}" for v in (.1, .3, 1, 3, 10)))
for i, (name, rows) in enumerate((("S04", may), ("S19A later", later))):
    P = logp(dev, [rows], 1, 0)[1][0]; sw = [j for j, r in enumerate(rows) if r["a"] != r["b"]]
    print(f"recount (k) {name}: {len(sw)} after a switch, returned {sum(rows[j]['y'] == rows[j]['b'] for j in sw)}, rival expects {sum(P[j, rows[j]['b']] for j in sw):.1f}, "
          f"gain {np.mean([(mb[i] - mm[i])[j] for j in sw]):+.4f}")
scr = s19_cases(True); d2 = [r for t in sorted(scr) if s19day[t] in DEVDAYS for r in scr[t]]
print(f"recount (l) release screen: dev {len(d2)}, G {(logp(d2, [may], 1, 1)[0][0] - logp(d2, [may], 1, 0)[0][0]).mean():+.4f}")
