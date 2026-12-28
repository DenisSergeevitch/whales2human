"""POST HOC, 26 December 2026, after a second independent review. Not in the plan; the frozen verdict is unchanged.

(g) T-284's own forecast (experiments/count_order.py, imported unchanged: its classes, streams, blocks and
    smoothing) trained on its own seven S01 dates and scored on the 17 May 2018 worksheets.
(h) Disputed credits. T-493 (theories/current/may-join.md) blocks nine sw140a wearer rows, three in clip 15 and
    six in clip 16, because sw140b views 19 and 21 credit the same codas to the other wearer. Those views are
    not read here, so every possible placement of the nine rows is scored. A disputed row only removes scored
    codas (t, t-1 or t-2 disputed); models and features do not change.
    The narrower set uses what T-202 (theories/failed/sensor-shape.md) prints: clip 15 row 4 is credited to
    both wearers; clip 15 rows 10 and 18 and clip 16 rows 19 and 21 have exactly one credit.
(i) The coda two back and the recent mix, each added alone, first and last.
(j) Influence: worksheets, tags, L2 penalty, single codas.
(k) Codas after a switch, with the returns the rival itself expects.
(l) Development rows after a suspected tag release removed (T-284's rule and cutoffs, 30 s margin).
(m) The sw140a/sw140b credit screen over all launch worksheets, as the plan words it.
Sheet rows count the header as 1.
Usage: python3 -I recheck.py --dialogues DIALOGUES.csv --retag RETAG.csv --may S04_DIR
"""
import argparse, os, sys
from collections import Counter
from decimal import Decimal
from itertools import combinations
from pathlib import Path
import numpy as np
import xlrd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import run as R  # noqa: E402
import count_order as T284  # noqa: E402
import count_order_release as REL  # noqa: E402

ap = argparse.ArgumentParser()
for k in ("--dialogues", "--retag", "--may"):
    ap.add_argument(k, required=True)
a = ap.parse_args()
if R.sha(a.dialogues) != T284.S01 or R.sha(a.retag) != R.SHA["retag"]:
    sys.exit("checksum mismatch")
ref = {p[1][4:-4]: p[0] for p in (ln.split() for ln in open(os.path.join(HERE, "..", "inputs.sha256")))
       if len(p) == 2 and p[1].startswith("S04/")}
for fn in ref:
    if R.sha(os.path.join(a.may, fn + ".xls")) != ref[fn]:
        sys.exit(f"S04 checksum mismatch {fn}")

s19 = R.load_retag(a.retag); fl = R.dispute_flags(s19, lambda c: c["rec"])
allc = R.build_cases(s19, fl, True, True, Counter())
dev = [c for c in allc if c["date"] in R.DEV]; later = [c for c in allc if c["date"] in R.LATER]
may, _ = R.load_may(a.may); test = R.build_cases(may, set(), True, False, Counter())
TAG = np.array([c["tag"] for c in test]); REC = np.array([c["rec"] for c in test])
CL = {k: str(v) if v < 11 else "11+" for k, v in enumerate(R.CLASSES)}
MIX = 2 * (R.K - 1) + 3  # column of the recent-five mix


def prior(rows):
    p = np.bincount([c["y"] for c in rows], minlength=R.K) + 0.5
    return p / p.sum()


def ys(rows):
    return np.array([c["y"] for c in rows])


def model(train, mix, cue):
    """Fit one model; return a function giving log2 p(observed class) per row, and the weights."""
    pi = prior(train)

    def X(rows):
        x = R.design(rows, pi, True, "t2" if cue else None)
        return x if mix else np.delete(x, MIX, axis=2)
    w = R.fit(X(train), ys(train))
    return (lambda rows: R.logp2(X(rows), ys(rows), w)), w, X


def line(g, groups):
    lo, hi = R.boot(g, groups)
    return f"{g.mean():+.4f} [{lo:+.4f}, {hi:+.4f}]"


# ---------- (g) T-284's own forecast on May 2018
def may_marks():
    recs = {}
    for fn in R.MAY_FILES:
        s = xlrd.open_workbook(os.path.join(a.may, fn + ".xls")).sheet_by_name("Sheet1")
        for i in range(1, s.nrows):
            r = s.row_values(i)
            t = [Decimal(repr(x)) for x in r[4:] if isinstance(x, float)]
            if t and r[1] == 1:
                recs.setdefault(fn, []).append(T284.Mark(i + 1, t[0], tuple(y - x for x, y in zip(t, t[1:]))))
    return recs


def may_blocks(recs):
    audit, out = Counter(), []
    for fn, seq in recs.items():
        day = "2018-05-20" if fn.startswith("sw140") else "2018-05-23"
        seq.sort(key=lambda m: (m.start, m.row))
        out += [T284.Block(day, fn, b) for b in T284.split(seq, set(), audit)]
    return out, audit


print("(g) T-284's forecast, unchanged, on May 2018. Gain in bits per target of two past classes over one (P2 over P1), and of one over none (P1 over P0)")
blocks, audit = may_blocks(may_marks())
sup = T284.describe(blocks)
print(f"  May 2018: {sup['tokens']} wearer codas in {sup['blocks']} blocks from {sup['recs']} worksheets; "
      f"{audit['short_marks']} codas in short fragments; {sup['reorderable']} blocks can be reordered without changing adjacent pairs")
print("  classes (<=4, 5, 6, >=7): " + ", ".join(str(sum(x == k for b in blocks for x in b.seq)) for k in range(4)))
original, _ = T284.load(Path(a.dialogues), T284.S01)
screened, _ = REL.select(Path(a.dialogues), 30)
for name, train in (("T-284 original sample", original), ("T-284 release screen, 30 s margin", screened)):
    own = T284.observed(train)
    fixed = sum(T284.tensors(train).values())
    short = [r for b in train if len((r := b.collapse()).seq) >= 3]
    print(f"  trained on {name} ({sum(len(b.seq) for b in train)} codas); T-284's published leave-one-date-out: "
          f"P2 over P1 {own['second']['equal_date']['gain']:+.5f} on {own['second']['n']}")
    for sel, bl in (("all 17 worksheets", blocks),
                    ("without sw140a clips 15 and 16", [b for b in blocks if b.rec not in ("sw140a_Coda_15", "sw140a_Coda_16")])):
        o = T284.observed(bl, fixed)
        for key, lab in (("second", "P2 over P1"), ("first", "P1 over P0")):
            m = o[key]
            print(f"    {sel}, {lab}: equal dates {m['equal_date']['gain']:+.4f}, pooled {m['pooled']['gain']:+.4f} on {m['n']}; "
                  + ", ".join(f"{d} {v['gain']:+.4f} (n {v['n']})" for d, v in m["days"].items()))
        rows = []; T284.observed(bl, fixed, rows); two = [r for r in rows if r["order"] == 2]
        null, _ = T284.reference(bl, 2, 20261223, o["second"]["equal_date"]["gain"], fixed)
        print(f"      P2 over P1 pooled, worksheet bootstrap {line(np.array([r['gain'] for r in two]), [r['rec'] for r in two])}; "
              f"T-284's pair-preserving shuffles: mean {null['mean']:+.4f}, {null['hits']} of {T284.DRAWS} at or above the equal-date gain")
    runs = [r for b in blocks if len((r := b.collapse()).seq) >= 3]
    c = T284.observed(runs, sum(T284.tensors(short).values()))["second"]
    print(f"    repeats collapsed (T-284's own side check), P2 over P1: equal dates {c['equal_date']['gain']:+.4f}, pooled {c['pooled']['gain']:+.4f} "
          f"on {c['n']} targets in {len(runs)} blocks; " + ", ".join(f"{d} {v['gain']:+.4f} (n {v['n']})" for d, v in c["days"].items()))

# ---------- frozen models
fR, wR, XR = model(dev, True, False); fC, wC, _ = model(dev, True, True)
f0, _, _ = model(dev, False, False); fA, _, _ = model(dev, False, True)
g = fC(test) - fR(test)
print(f"\nfrozen comparison again: G {g.mean():+.4f} on {len(g)}")

# ---------- (h) disputed credits
wear = {f: [c["row"] for c in sorted((c for c in may if c["rec"] == f and c["focal"] == 1), key=lambda c: c["t"])]
        for f in ("sw140a_Coda_15", "sw140a_Coda_16")}
at = {(c["rec"], c["row"]): i for i, c in enumerate(test)}


def placements(f, k, must=(), never=()):
    """(scored codas lost, summed gain lost) for each choice of k disputed rows of worksheet f."""
    rows = wear[f]; out = []
    for ch in combinations(rows, k):
        s = {r + 1 for r in ch}
        if not set(must) <= s or s & set(never):
            continue
        lost = [at[f, r] for j, r in enumerate(rows) if (f, r) in at and any(x in ch for x in rows[max(0, j - 2): j + 1])]
        out.append((len(lost), g[lost].sum()))
    return out


print("(h) disputed credits: G over every placement of three disputed rows in sw140a clip 15 and six in clip 16")
print(f"  wearer rows: clip 15 {len(wear['sw140a_Coda_15'])}, clip 16 {len(wear['sw140a_Coda_16'])}")
aS, aN = g[TAG == "sw140a"].sum(), int((TAG == "sw140a").sum())
for name, kw15, kw16 in (("any rows", {}, {}),
                         ("rows allowed by T-202", dict(must=(4,), never=(10, 18)), dict(never=(19, 21)))):
    p15 = placements("sw140a_Coda_15", 3, **kw15); p16 = placements("sw140a_Coda_16", 6, **kw16)
    G = np.array([(g.sum() - x[1] - y[1]) / (len(g) - x[0] - y[0]) for x in p15 for y in p16])
    n = [len(g) - x[0] - y[0] for x in p15 for y in p16]
    A = np.array([(aS - x[1] - y[1]) / (aN - x[0] - y[0]) for x in p15 for y in p16])
    print(f"  {name}: {len(G)} placements, codas left {min(n)} to {max(n)}, G {G.min():+.4f} to {G.max():+.4f}, "
          f"placements with G > 0: {int((G > 0).sum())}; sw140a alone {A.min():+.4f} to {A.max():+.4f}")
m = ~np.isin(REC, ["sw140a_Coda_15", "sw140a_Coda_16"])
print(f"  without both clips: n {m.sum()}, G {line(g[m], list(REC[m]))}; sw140a then n {(m & (TAG == 'sw140a')).sum()}")

# ---------- (i) symmetric comparison
print("(i) gain in bits per coda, worksheet or date bootstrap 95%. Base = repeat-last with time, record repertoire, class time slopes")
L = {n: {k: f(rows) for k, f in (("0", f0), ("t2", fA), ("mix", fR), ("both", fC))} for n, rows in (("S04", test), ("later", later))}
for lab, x, y in (("coda two back added to base", "t2", "0"), ("recent mix added to base", "mix", "0"),
                  ("coda two back added after the mix (frozen)", "both", "mix"), ("recent mix added after the coda two back", "both", "t2"),
                  ("coda two back alone minus mix alone", "t2", "mix"), ("both added to base", "both", "0")):
    print(f"  {lab}: S04 {line(L['S04'][x] - L['S04'][y], list(REC))}; "
          f"S19A later {line(L['later'][x] - L['later'][y], [c['date'] for c in later])}")

# ---------- (j) influence
print("(j) influence on the frozen G")
o = sorted((g[REC != f].mean(), f) for f in sorted(set(REC)))
print(f"  leave one worksheet out: {o[0][0]:+.4f} (without {o[0][1]}) to {o[-1][0]:+.4f} (without {o[-1][1]}); "
      f"above 0 in {sum(x > 0 for x, _ in o)} of {len(o)}; next highest {o[-2][0]:+.4f} (without {o[-2][1]})")
print("  leave one tag out: " + ", ".join(f"{t} {g[TAG != t].mean():+.4f}" for t in ("sw140a", "sw140b", "sw143a")))
lo, hi = R.boot(g, list(TAG))
print(f"  resampling the 3 tags: [{lo:+.4f}, {hi:+.4f}]")
keep = R.LAM; res = []
for lam in (0.1, 0.3, 1.0, 3.0, 10.0):
    R.LAM = lam
    res.append(f"{lam:g} {(model(dev, True, True)[0](test) - model(dev, True, False)[0](test)).mean():+.4f}")
R.LAM = keep
print("  L2 penalty (frozen value 1): " + ", ".join(res))
order = np.argsort(g)
for lab, ix in (("largest losses", order[:4]), ("largest gains", order[::-1][:4])):
    print(f"  {lab}: " + "; ".join(f"{REC[i]} row {test[i]['row'] + 1}, {CL[test[i]['l2']]},{CL[test[i]['l1']]} then {CL[test[i]['y']]}, {g[i]:+.2f} bits" for i in ix))
print(f"  total {g.sum():+.2f} bits; sw140a {g[TAG == 'sw140a'].sum():+.2f}")

# ---------- (k) after a switch
print("(k) after a switch (type of t-1 differs from t-2). Expected returns are the rival's own probabilities of the type two back")
for name, rows, key in (("S04", test, "rec"), ("S19A later", later, "date")):
    s = XR(rows) @ wR; p = np.exp(s - s.max(1, keepdims=True)); p /= p.sum(1, keepdims=True)
    l2 = np.array([c["l2"] for c in rows]); back = ys(rows) == l2; exp = p[np.arange(len(rows)), l2]
    sw = np.array([c["l1"] != c["l2"] for c in rows]); gg = fC(rows) - fR(rows); grp = np.array([c[key] for c in rows])
    print(f"  {name}: {sw.sum()} codas in {len(set(grp[sw]))} {'worksheets' if key == 'rec' else 'dates'}, returned {back[sw].sum()}, rival expects {exp[sw].sum():.1f}, "
          f"difference per coda {line((back - exp)[sw], list(grp[sw]))}; gain of the cue {line(gg[sw], list(grp[sw]))}; "
          f"other {(~sw).sum()} codas, gain {line(gg[~sw], list(grp[~sw]))}")

# ---------- (l) release screen on the fitting rows
kept = [c for c in s19 if c["rec"] not in REL.FLAGS or c["t"] + sum(c["iv"]) < REL.FLAGS[c["rec"]] - 30]
gone = [c for c in s19 if not (c["rec"] not in REL.FLAGS or c["t"] + sum(c["iv"]) < REL.FLAGS[c["rec"]] - 30) and c["focal"] == 1]
kc = R.build_cases(kept, R.dispute_flags(kept, lambda c: c["rec"]), True, True, Counter()); kd = [c for c in kc if c["date"] in R.DEV]
gl = model(kd, True, True)[0](test) - model(kd, True, False)[0](test)
print(f"(l) release screen on S19A: wearer codas removed {dict(Counter(c['rec'] for c in gone))}; development rows {len(kd)}; G {line(gl, list(REC))}")

# ---------- (m) credit screen over all launch worksheets
files, R.MAY_FILES = R.MAY_FILES, sorted(f for f in ref if f.startswith("sw140"))
full, _ = R.load_may(a.may); nf = len(R.dispute_flags(full, lambda c: c["tag"]))
print(f"(m) credit screen over all {len(R.MAY_FILES)} sw140a and sw140b launch worksheets: {nf} rows flagged "
      f"({sum(c['focal'] == 1 for c in full)} wearer rows; views 19, 21 and 26 are not in the launch list)")
R.MAY_FILES = files
