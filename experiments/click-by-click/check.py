"""Independent second program, written from plan.md alone. Reads four inputs, prints both parts."""
import argparse, csv, glob, os, re
from collections import Counter, defaultdict
import numpy as np, xlrd

p = argparse.ArgumentParser()
for a in ("s19a", "s04", "s62r", "motion"): p.add_argument("--" + a, required=True)
arg = p.parse_args()
SEED = 777001
SKIP = {"sw140b_Coda_19", "sw140b_Coda_21", "sw140b_Coda_26"}
MONTH = {"מרץ": "03", "מאי": "05"}
notes = Counter()

class Coda:
    def __init__(s, src, unit, rec, side, t, kind=None, line=None, date=None):
        s.src, s.unit, s.rec, s.side, s.kind, s.line, s.date = src, unit, rec, side, kind, line, date
        s.t = np.asarray(t, float); s.g = np.diff(s.t); s.n = len(s.t); s.slip = None

# ---------- reading
def read_s19a(path):
    out = []
    for line, r in enumerate(csv.DictReader(open(path, encoding="utf-8")), 2):
        raw = [float(r[f"ICI{i}"] or 0) for i in range(1, 41)]
        g = [x for x in raw if x > 0]
        if any(x > 0 for x in raw[len(g):]): notes["S19A gap after a zero"] += 1
        if len(g) < 2: notes["S19A under 3 clicks"] += 1; continue
        if r["guy_coda_type"].upper() == "NOISE": notes["S19A noise"] += 1; continue
        d, m, y = r["Date"].split("-")
        out.append(Coda("S19A", r["Tag"], r["REC"], r["Focal"][:1], float(r["TsTo"]) + np.r_[0, np.cumsum(g)],
                        r["guy_coda_type"], line, f"{y}-{MONTH.get(m, m)}-{d}"))
    return out

def read_sheets(folder, src):
    out = []
    for f in sorted(glob.glob(os.path.join(folder, "*.xls"))):
        name = os.path.basename(f)[:-4]
        if name in SKIP: continue
        s = xlrd.open_workbook(f).sheet_by_index(0); kept = []
        for i in range(1 if src == "S04" else 0, s.nrows):
            row = s.row_values(i)
            side = str(row[1]).strip()[:1] if src == "S04" else ""
            t = [x for x in row[4 if src == "S04" else 0:] if isinstance(x, float) and x > 0]
            if len(t) < 4: notes[src + " under 4 clicks"] += 1; continue
            if min(np.diff(t)) <= 0: notes[src + " not rising"] += 1; continue
            if any(len(k) == len(t) and np.abs(np.subtract(k, t)).max() <= .003 for k in kept):
                notes[src + " repeated row"] += 1; continue
            kept.append(t)
            unit = name.split("_")[0] if src == "S04" else re.sub("[a-z]$", "", name)
            out.append(Coda(src, unit, name, side, t))
    return out

def name_kinds(codas, ref):
    pool = defaultdict(list)
    for c in ref:
        if 4 <= c.n <= 10: pool[c.n, c.kind].append(c.g / c.g.sum())
    mid = {k: np.median(v, 0) for k, v in pool.items() if len(v) >= 20}
    good = []
    for c in codas:
        d = sorted((np.abs(c.g / c.g.sum() - m).max(), k) for (n, k), m in mid.items() if n == c.n)
        if d and d[0][0] < .08: c.kind = d[0][1]; good.append(c)
        else: notes[c.src + " no kind"] += 1
    return good

def set_slips(codas):
    grp = defaultdict(list)
    for c in codas: grp[c.src, c.unit, c.side, c.kind, c.n].append(c)
    for v in grp.values():
        if len(v) < 5: continue
        L = np.log([c.g for c in v]); N = len(v)
        for c, own in zip(v, (L - L.mean(0)) * N / (N - 1)): c.slip = own   # equals own minus mean of the others

# ---------- pairs
def find_pairs(codas, echo_first=False, echo_sd=False, slip_first=False):
    byrec = defaultdict(list); out = []; why = Counter()
    for c in codas: byrec[c.src, c.rec].append(c)
    def echo(a, b):
        d = b.t - a.t
        return (d.std() if echo_sd else np.ptp(d)) < .002
    for v in byrec.values():
        for b in v:
            c = [a for a in v if a is not b and a.kind == b.kind and a.n == b.n and a.t[0] < b.t[0] < a.t[-1]
                 and (a.side != b.side or a.side == "") and np.abs(a.t[:, None] - b.t).min() > .003]
            if echo_first: c = [a for a in c if not echo(a, b)]
            if slip_first: c = [a for a in c if a.slip is not None]
            if not c: continue
            a = max(c, key=lambda a: a.t[0])
            if echo(a, b): why["echo"] += 1; continue
            if a.slip is None or b.slip is None: why["no slip"] += 1; continue
            alt = [x for x in v if x is not a and x is not b and x.side == a.side and x.kind == a.kind
                   and x.n == a.n and abs(x.t[0] - a.t[0]) <= 60]
            if not alt: why["no alternate"] += 1; continue
            out.append((a, b, alt))
    return out, why

# ---------- Part A: regress the nuisance columns out inside unit-wise moment sums
def slopes(M):
    """M[..., q, q]: moments of [y, x, nuisance...]; slope of y on x once the nuisance is regressed out."""
    Z = M[..., 2:, 2:]
    R = M[..., :2, :2] - M[..., :2, 2:] @ np.linalg.pinv(Z, rcond=1e-10, hermitian=True) @ M[..., 2:, :2]
    with np.errstate(all="ignore"): return np.where(R[..., 1, 1] > 1e-9, R[..., 0, 1] / R[..., 1, 1], np.nan)

def part_a(pairs, title, coda_end=False, first_too=False, late=.1, draws=20):
    rng = np.random.default_rng(SEED); rows = []
    for i, (a, b, alt) in enumerate(pairs):
        for k in range(1, a.n - 1):                                   # index 1 is gap 2
            end = b.t[-1] if coda_end else b.t[k + 1]
            if end - a.t[k + 1] >= late - 1e-9: rows.append((i, k))
    if not rows: return print(title, "no rows")
    used = sorted({i for i, _ in rows}); units = sorted({(pairs[i][0].src, pairs[i][0].unit) for i in used})
    ks = sorted({k for _, k in rows}); srcs = sorted({u[0] for u in units})
    clip = lambda c: np.clip(c.slip, -.3, .3)
    M = np.zeros((len(units), draws + 1, 4 + len(ks) + len(srcs), 4 + len(ks) + len(srcs)))
    for d in range(draws + 1):
        pick = {i: pairs[i][0] if d == 0 else pairs[i][2][rng.integers(len(pairs[i][2]))] for i in used}
        for i, k in rows:
            b = pairs[i][1]; x, y = clip(pick[i]), clip(b)
            v = np.r_[y[k], x[k], x[:k].mean(), y[:k].mean(), [k == q for q in ks], [b.src == s for s in srcs]]
            M[units.index((b.src, b.unit)), d] += np.outer(v, v)
    s = slopes(M.sum(0)); raw, ex = s[0], s[0] - s[1:].mean()
    W = rng.multinomial(len(units), np.ones(len(units)) / len(units), 2000).astype(float)
    b = np.array([slopes(np.tensordot(w, M, 1)) for w in W]); e = b[:, 0] - b[:, 1:].mean(1); ok = np.isfinite(e)
    lo, hi = np.percentile(e[ok], [2.5, 97.5])
    ver = "FOLLOWING" if lo > 0 and ex >= .1 else ".3 EXCLUDED" if lo <= 0 and hi < .3 else "UNDECIDED"
    print(f"{title:44s} pairs {len(used):4d} gaps {len(rows):4d} units {len(units):2d}  raw {raw:+.3f}  excess {ex:+.3f}"
          f"  95% {lo:+.3f} to {hi:+.3f}  {ver}" + ("" if ok.all() else f"  ({(~ok).sum()} redraws void)"))
    return units, rows, used

# ---------- Part B
def part_b(pairs, motion, what="tempo", unknown=False, title="", full=True):
    out = []
    for a, b, _ in pairs:
        w = a if a.side == "1" else b if b.side == "1" else None
        if w is None or w.kind != "1+1+3": continue
        o = b if w is a else a
        if o.side == "" and not unknown: continue
        m = motion.get(w.line)
        if not m or m["motion"] != "ok" or float(m["dual_credit"]) != 0: continue
        assert m["tag"] == w.unit
        f = (lambda c: c.slip.mean()) if what == "tempo" else (lambda c: c.slip[0])
        out.append((f(w), f(o), float(m["vertical_ms"]), np.log1p(float(m["depth_m"])), w.date))
    y, x, v, d = np.array([r[:4] for r in out]).T; date = np.array([r[4] for r in out]); D = sorted(set(date))
    def ks(idx):
        def res(q, Z): return q - Z @ np.linalg.lstsq(Z, q, rcond=None)[0]
        r = []
        for Z in (np.ones((len(idx), 1)), np.c_[np.ones(len(idx)), v[idx], d[idx]]):
            xr = res(x[idx], Z); r.append(xr @ res(y[idx], Z) / (xr @ xr))
        return r
    k0, k1 = ks(np.arange(len(y))); rng = np.random.default_rng(SEED + 1)
    where = [np.flatnonzero(date == q) for q in D]
    B = np.array([ks(np.concatenate([where[j] for j in rng.integers(len(D), size=len(D))])) for _ in range(4000)])
    q = lambda z: np.percentile(z, [2.5, 97.5]); i0, i1, h = q(B[:, 0]), q(B[:, 1]), q(B[:, 1] - B[:, 0] / 2)
    ver = "NO AGREEMENT TO EXPLAIN" if i0[0] <= 0 <= i0[1] else "MOSTLY THE DIVE" if h[1] < 0 else \
          "MOSTLY NOT THE DIVE" if h[0] > 0 else "UNDECIDED"
    print(f"{title}: pairs {len(y)}, dates {len(D)}\n  k0 {k0:+.3f} ({i0[0]:+.3f} to {i0[1]:+.3f})  k1 {k1:+.3f} ({i1[0]:+.3f} to {i1[1]:+.3f})"
          f"  k1-k0/2 {k1 - k0 / 2:+.3f} ({h[0]:+.3f} to {h[1]:+.3f})  {ver}")
    if full:
        for q_ in D:
            a, b = ks(np.flatnonzero(date != q_)); print(f"  without {q_} ({(date == q_).sum():3d} pairs)  k0 {a:+.3f}  k1 {b:+.3f}")

# ---------- run
ref = read_s19a(arg.s19a)
s04 = name_kinds(read_sheets(arg.s04, "S04"), ref); s62 = name_kinds(read_sheets(arg.s62r, "S62R"), ref)
motion = {int(r["row"]): r for r in csv.DictReader(open(arg.motion))}
for c in (ref, s04, s62): set_slips(c)
print("codas", {"S19A": len(ref), "S04": len(s04), "S62R": len(s62)}, "left out", dict(notes))
new = s04 + s62; P, why = find_pairs(new); Q, whyq = find_pairs(ref)
print("pairs of rules 6 and 7, new days:", dict(Counter(a.src for a, _, _ in P)), "left out", dict(why))
print("pairs of rules 6 and 7, S19A:", len(Q), "left out", dict(whyq))
print("\nPART A")
of = lambda P, s: [q for q in P if q[0].src == s]
r = part_a(P, "S04 + S62R")
if r: print("   rows by unit:", dict(Counter(P[i][0].unit for i, _ in r[1])))
part_a(of(P, "S04"), "S04 alone"); part_a(of(P, "S62R"), "S62R alone"); part_a(Q, "S19A (seen before)")
print("\nPART A, other readings (S04 + S62R)")
part_a([q for q in P if q[0].unit != "sw143a"], "sw143a left out (unit not named in rule 4)")
part_a(P, "100 ms counted to B's last click of the coda", coda_end=True)
part_a(find_pairs(new, echo_first=True)[0], "echo test before the latest start is taken")
part_a(find_pairs(new, echo_sd=True)[0], "echo test by standard deviation")
part_a(find_pairs(new, slip_first=True)[0], "A must have a slip before choosing")
part_a([q for q in P if q[0].side and q[1].side], "known sides only (S04)")
part_a(P, "200 draws of alternates in place of 20", draws=200)
print("\nPART B"); part_b(Q, motion, title="tempo")
print(); part_b(Q, motion, "first", title="first gap alone (no vote)")
print("\nPART B, other readings"); part_b(Q, motion, unknown=True, title="other side may be unknown", full=False)
part_b(find_pairs(ref, echo_first=True)[0], motion, title="echo test first", full=False)
part_b(find_pairs(ref, echo_sd=True)[0], motion, title="echo by standard deviation", full=False)
