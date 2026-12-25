"""T-1093: do a unit's identity codas forecast another unit on the next field day?

Implements the frozen plan in experiments/unit-arrival-plan.md (plan commit 44f78c93).
Standard library only. Inputs are passed as paths and checked against pinned SHA-256:

  S120 Unit_presence_absence.csv  e51b2361abfebf0857cee7e579634df2d68068fe67d6e52c778bc6ec3283a664
  S01  DominicaCodas.csv          53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45

  python3 -I experiments/unit_arrival.py --presence P.csv --codas C.csv            # frozen score
  python3 -I experiments/unit_arrival.py --presence P.csv --codas C.csv --posthoc  # + labelled post hoc
"""
import argparse, bisect, collections, csv, datetime as dt, hashlib, math, random, sys

SHA = {
    "presence": "e51b2361abfebf0857cee7e579634df2d68068fe67d6e52c778bc6ec3283a664",
    "codas": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
}
NOT_UNITS = {"Male", "UNK", "NoUnit"}
N_DAYS = 2            # next field day must be at d+1 or d+2
MIN_CODAS = 10        # classified codas that day, and over earlier dates
IDENTITY = {"EC1": "1+1+3"}
TRAIN_END = dt.date(2009, 12, 31)
RESERVED = (dt.date(2010, 1, 1), dt.date(2015, 3, 31))
SPENT_FROM = dt.date(2015, 4, 1)
SEED = 20261222
NPERM = NBOOT = 10000
RIDGE = 0.01


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


# ---------- inputs ----------
def read_presence(path, unk_is_unit=False):
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.reader(f))
    cols = rows[0][2:]
    pres = {}
    for r in rows[1:]:
        d = dt.date.fromisoformat(r[1])
        s = set()
        for c, v in zip(cols, r[2:]):
            if v.strip() != "1":
                continue
            if c == "F&U":
                s |= {"F", "U"}
            elif c == "UNK" and unk_is_unit:
                s.add("UNK")
            elif c not in NOT_UNITS:
                s.add(c)
        pres[d] = s
    return pres


def parse_dmy(s):
    a, b, c = s.replace("-", "/").split("/")
    return dt.date(int(c), int(b), int(a))


def read_codas(path, include_noise=False):
    """Return {date: {unit: [n_classified, n_identity]}}, unit->clan."""
    out = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0]))
    clan = {}
    with open(path, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            d, u, c, t = parse_dmy(r["Date"]), r["Unit"], r["Clan"], r["CodaType"]
            assert clan.setdefault(u, c) == c, u
            if t.endswith("-NOISE") and not include_noise:
                out[d][u]  # date/unit still recorded as a coda unit
                continue
            out[d][u][0] += 1
            out[d][u][1] += t == IDENTITY.get(c)
    return out, clan


# ---------- cue ----------
def unit_deviations(codas, clan):
    """dev[(d,u)] = share today - pooled share on all earlier dates of u (None if not qualifying)."""
    dev, by_unit = {}, collections.defaultdict(list)
    for d in sorted(codas):
        for u, (n, k) in codas[d].items():
            by_unit[u].append((d, n, k))
    for u, lst in by_unit.items():
        cn = ck = 0
        for d, n, k in lst:
            ok = clan[u] in IDENTITY and n >= MIN_CODAS and cn >= MIN_CODAS
            dev[(d, u)] = (k / n - ck / cn) if ok else None
            cn, ck = cn + n, ck + k
    return dev


def date_cue(d, codas, dev):
    num = den = 0
    for u, (n, k) in codas[d].items():
        if dev.get((d, u)) is not None:
            num += n * dev[(d, u)]
            den += n
    return (num / den) if den else None


# ---------- presence features ----------
class Log:
    def __init__(self, pres):
        self.p = pres
        self.days = sorted(pres)
        self.ix = {d: i for i, d in enumerate(self.days)}

    def step(self, d, k):
        j = self.ix[d] + k
        return self.days[j] if 0 <= j < len(self.days) else None

    def window(self, a, b):
        i, j = bisect.bisect_left(self.days, a), bisect.bisect_right(self.days, b)
        return self.days[i:j]


def features(log, d, C, sign, lo=None, hi=None):
    """Return (x, y) for date d, caller set C; sign=+1 forward, -1 reverse. None if abstain.
    lo/hi: every presence row used must lie in [lo, hi]."""
    if d not in log.ix:
        return None
    nxt = log.step(d, sign)
    if nxt is None or abs((nxt - d).days) > N_DAYS:
        return None
    win = log.window(d - dt.timedelta(7), d - dt.timedelta(1)) if sign > 0 else \
        log.window(d + dt.timedelta(1), d + dt.timedelta(7))
    used = [d, nxt] + win
    run, cur = 0, d
    while run < 5:
        prv = log.step(cur, -sign)
        if prv is None or abs((cur - prv).days) > N_DAYS or not (log.p[prv] & C):
            break
        run, cur = run + 1, prv
        used.append(prv)
    if lo is not None and (min(used) < lo or max(used) > hi):
        return None
    others = set()
    for t in win:
        others |= log.p[t] - C
    m = d.month
    x = [1.0, float(bool(log.p[d] - C)), float(len(others)),
         float(abs((nxt - d).days) == 2), float(m == 3), float(4 <= m <= 10), run / 5]
    y = int(bool(log.p[nxt] - C))
    return x, y


# ---------- logistic fitting (Newton / IRLS) ----------
def solve(A, b):
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(M[r][c]))
        M[c], M[p] = M[p], M[c]
        for r in range(n):
            if r != c and M[r][c]:
                f = M[r][c] / M[c][c]
                M[r] = [a - f * e for a, e in zip(M[r], M[c])]
    return [M[i][n] / M[i][i] for i in range(n)]


def sig(z):
    return 1 / (1 + math.exp(-z)) if z >= 0 else math.exp(z) / (1 + math.exp(z))


def fit_logit(X, y, offset=None, ridge=None, iters=100):
    k = len(X[0])
    offset = offset or [0.0] * len(y)
    ridge = ridge or [0.0] * k
    w = [0.0] * k
    for _ in range(iters):
        H = [[ridge[i] if i == j else 0.0 for j in range(k)] for i in range(k)]
        g = [-ridge[i] * w[i] for i in range(k)]
        for x, t, o in zip(X, y, offset):
            p = sig(o + sum(a * b for a, b in zip(w, x)))
            v = p * (1 - p)
            for i in range(k):
                g[i] += (t - p) * x[i]
                for j in range(k):
                    H[i][j] += v * x[i] * x[j]
        step = solve(H, g)
        w = [a + s for a, s in zip(w, step)]
        if max(abs(s) for s in step) < 1e-10:
            break
    return w


def ll(p, y):
    p = min(max(p, 1e-12), 1 - 1e-12)
    return -math.log(p if y else 1 - p)


# ---------- one analysis ----------
def build(log, codas, clan, dev, sign, train_pred, test_pred, train_rows_hi):
    """Fit baseline on presence rows, recalibrate on training coda dates, return model and rows."""
    lo = log.days[0]
    Xb, yb = [], []
    for t in log.days:
        if t > train_rows_hi or not train_pred(t, kind="presence"):
            continue
        for X_ in sorted(log.p[t]):
            r = features(log, t, {X_}, sign, lo, train_rows_hi)
            if r:
                Xb.append(r[0]); yb.append(r[1])
    wb = fit_logit(Xb, yb, ridge=[0.0] + [RIDGE] * 6)

    def rows(pred):
        out = []
        for d in sorted(codas):
            if not pred(d, kind="coda"):
                continue
            units = set(codas[d])
            if any(clan[u] not in IDENTITY for u in units):
                continue
            cue = date_cue(d, codas, dev)
            if cue is None:
                continue
            r = features(log, d, units, sign)
            if not r:
                continue
            z = sum(a * b for a, b in zip(wb, r[0]))
            dom = max(units, key=lambda u: codas[d][u][0] if dev.get((d, u)) is not None else -1)
            out.append(dict(d=d, units=units, dom=dom, cue=cue, y=r[1], z=z,
                            n=sum(codas[d][u][0] for u in units)))
        return out

    tr, te = rows(train_pred), rows(test_pred)
    a0 = fit_logit([[1.0] for _ in tr], [r["y"] for r in tr], offset=[r["z"] for r in tr])[0] if tr else 0.0
    ab = fit_logit([[1.0, r["cue"]] for r in tr], [r["y"] for r in tr], offset=[r["z"] for r in tr]) if tr else [0.0, 0.0]
    return dict(wb=wb, nb=len(yb), yb=sum(yb), a0=a0, a=ab[0], b=ab[1], train=tr, test=te)


def score(m, rows, cues=None):
    g = br = 0.0
    det = []
    for i, r in enumerate(rows):
        c = r["cue"] if cues is None else cues[i]
        p0, p1 = sig(r["z"] + m["a0"]), sig(r["z"] + m["a"] + m["b"] * c)
        gi = ll(p0, r["y"]) - ll(p1, r["y"])
        g += gi
        br += (p0 - r["y"]) ** 2 - (p1 - r["y"]) ** 2
        det.append((p0, p1, gi))
    n = len(rows) or 1
    return g / n, br / n, det


def perm_p(m, rows, rng):
    G = score(m, rows)[0]
    groups = collections.defaultdict(list)
    for i, r in enumerate(rows):
        groups[r["d"].year].append(i)
    hits = 0
    for _ in range(NPERM):
        cues = [None] * len(rows)
        for idx in groups.values():
            vals = [rows[i]["cue"] for i in idx]
            rng.shuffle(vals)
            for i, v in zip(idx, vals):
                cues[i] = v
        hits += score(m, rows, cues)[0] >= G
    return hits / NPERM, (hits + 1) / (NPERM + 1)


def boot(rows, det, rng):
    gs = [x[2] for x in det]
    n = len(gs)
    ms = sorted(sum(gs[rng.randrange(n)] for _ in range(n)) / n for _ in range(NBOOT))
    return ms[int(0.025 * NBOOT)], ms[int(0.975 * NBOOT) - 1]


def wrong_date(m, rows, dev, pool):
    """Replace each cue with the same dominant unit's deviation on its nearest other date in pool."""
    keep, cues = [], []
    for r in rows:
        cand = [(abs((q["d"] - r["d"]).days), q["d"]) for q in pool
                if q["d"] != r["d"] and dev.get((q["d"], r["dom"])) is not None]
        if not cand:
            continue
        keep.append(r)
        cues.append(dev[(min(cand)[1], r["dom"])])
    return score(m, keep, cues)[0], len(keep)


def summarize(label, m, rows):
    G, B, det = score(m, rows)
    print(f"{label}: dates={len(rows)} outcome+={sum(r['y'] for r in rows)} "
          f"gain={G:+.4f} nats/date brier_gain={B:+.4f}")
    return G, det


def verdict(m, rows, G, p, lo, Grev):
    npos = sum(r["y"] for r in rows)
    if len(m["train"]) < 15 or len(rows) < 25 or npos < 5 or len(rows) - npos < 5:
        return "INCONCLUSIVE - underpowered"
    if G <= 0:
        return "FAILED"
    if G >= 0.02 and p <= 0.05 and lo > 0 and m["b"] > 0 and Grev < G:
        return "SUPPORTED"
    return "INCONCLUSIVE"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--presence", required=True)
    ap.add_argument("--codas", required=True)
    ap.add_argument("--posthoc", action="store_true")
    ap.add_argument("--train-only", action="store_true", help="development step: no reserved score")
    a = ap.parse_args()
    for k in ("presence", "codas"):
        h = sha256(getattr(a, k))
        print(f"{k} sha256 {h} {'OK' if h == SHA[k] else 'MISMATCH'}")
        if h != SHA[k]:
            sys.exit(2)

    pres = read_presence(a.presence)
    log = Log(pres)
    codas, clan = read_codas(a.codas)
    dev = unit_deviations(codas, clan)

    def train(d, kind):
        return d <= TRAIN_END

    def reserved(d, kind):
        return RESERVED[0] <= d <= RESERVED[1]

    def spent(d, kind):
        return d >= SPENT_FROM

    print(f"\n== Frozen rule (plan 44f78c93). N={N_DAYS} days, min {MIN_CODAS} classified codas ==")
    print(f"coda dates {len(codas)}; EC1-only dates "
          f"{sum(all(clan[u] in IDENTITY for u in codas[d]) for d in codas)}")
    print("exclusions by split: dates / EC2 unit / no EC1 unit qualifies / no presence row / "
          "next row > 2 days / kept")
    for lab, pr in (("training", train), ("reserved", reserved), ("spent", spent)):
        t = collections.Counter()
        for d in codas:
            if not pr(d, "coda"):
                continue
            t["dates"] += 1
            if any(clan[u] not in IDENTITY for u in codas[d]):
                t["ec2"] += 1
            elif date_cue(d, codas, dev) is None:
                t["nocue"] += 1
            elif d not in log.ix:
                t["norow"] += 1
            elif features(log, d, set(codas[d]), +1) is None:
                t["gap"] += 1
            else:
                t["kept"] += 1
        print(f"  {lab}: {t['dates']} / {t['ec2']} / {t['nocue']} / {t['norow']} / {t['gap']} / {t['kept']}")
    fw = build(log, codas, clan, dev, +1, train, reserved, TRAIN_END)
    print(f"baseline rows (presence 2004-2009, unit-days) {fw['nb']}, positives {fw['yb']}")
    print("baseline weights [int, sameday_other, n_other_7d, gap2, march, apr_oct, caller_run]:",
          " ".join(f"{w:+.3f}" for w in fw["wb"]))
    print(f"training coda dates {len(fw['train'])} (outcome+ {sum(r['y'] for r in fw['train'])}); "
          f"recalibration a0={fw['a0']:+.3f}; cue model a={fw['a']:+.3f} b={fw['b']:+.3f}")
    Gtr, _ = summarize("training (in-sample)", fw, fw["train"])
    if a.train_only:
        for r, (p0, p1_, gi) in zip(fw["train"], score(fw, fw["train"])[2]):
            print(f"  {r['d']} {'+'.join(sorted(r['units'])):5s} {r['n']:4d} {r['cue']:+.3f} {r['y']} "
                  f"{p0:.3f} {p1_:.3f} {gi:+.4f}")
        print(f"reserved dates that qualify (count only): {len(fw['test'])}")
        return
    G, det = summarize("RESERVED 2010-01..2015-03", fw, fw["test"])
    rng = random.Random(SEED)
    p, p1 = perm_p(fw, fw["test"], rng)
    lo, hi = boot(fw["test"], det, rng)
    print(f"within-year cue permutation: p={p:.4f} ((k+1)/(N+1)={p1:.4f}); "
          f"date bootstrap 95% [{lo:+.4f}, {hi:+.4f}]")
    Gw, nw = wrong_date(fw, fw["test"], dev, fw["test"])
    print(f"wrong-date control (same unit, nearest other reserved date): gain={Gw:+.4f} on {nw} dates")
    rv = build(log, codas, clan, dev, -1, train, reserved, TRAIN_END)
    Grev, _ = summarize(f"REVERSE time (b={rv['b']:+.3f}) reserved", rv, rv["test"])
    print("\nby year:")
    for y in sorted({r["d"].year for r in fw["test"]}):
        sub = [r for r in fw["test"] if r["d"].year == y]
        print(f"  {y}: dates={len(sub)} +{sum(r['y'] for r in sub)} gain={score(fw, sub)[0]:+.4f}")
    print("by dominant caller unit:")
    for u in sorted({r["dom"] for r in fw["test"]}):
        sub = [r for r in fw["test"] if r["dom"] == u]
        print(f"  {u}: dates={len(sub)} +{sum(r['y'] for r in sub)} gain={score(fw, sub)[0]:+.4f}")
    print("\nreserved dates: date units codas cue y p_base p_cue gain")
    for r, (p0, p1_, gi) in zip(fw["test"], det):
        print(f"  {r['d']} {'+'.join(sorted(r['units'])):5s} {r['n']:4d} {r['cue']:+.3f} {r['y']} "
              f"{p0:.3f} {p1_:.3f} {gi:+.4f}")
    print(f"\nVERDICT: {verdict(fw, fw['test'], G, p, lo, Grev)}")

    if not a.posthoc:
        return
    print("\n== POST HOC / EXPLORATORY (after the frozen score) ==")
    te = fw["test"]
    base = sum(r["y"] for r in fw["train"]) / len(fw["train"])
    llc = sum(ll(base, r["y"]) for r in te) / len(te)
    ll0 = sum(ll(sig(r["z"] + fw["a0"]), r["y"]) for r in te) / len(te)
    print(f"reserved log loss: training base rate {llc:.4f}, recalibrated baseline {ll0:.4f}")
    for lab, bb in (("expected sign, b=+|b_train|", abs(fw["b"])), ("b=0 (cue ignored)", 0.0)):
        m2 = dict(fw, b=bb)
        print(f"  {lab}: gain={score(m2, te)[0]:+.4f}")
    pos = [r["cue"] for r in te if r["y"]]
    neg = [r["cue"] for r in te if not r["y"]]
    print(f"reserved mean cue: outcome+ {sum(pos)/len(pos):+.3f} (n={len(pos)}), "
          f"outcome- {sum(neg)/len(neg):+.3f} (n={len(neg)})")
    b_res = fit_logit([[1.0, r["cue"]] for r in te], [r["y"] for r in te], offset=[r["z"] for r in te])
    print(f"b refitted on reserved dates alone (in-sample, descriptive): {b_res[1]:+.3f}")
    sp = build(log, codas, clan, dev, +1, train, spent, TRAIN_END)
    summarize("spent dates >=2015-04-01, frozen rule", sp, sp["test"])
    for r, (p0, p1_, gi) in zip(sp["test"], score(sp, sp["test"])[2]):
        print(f"  {r['d']} {'+'.join(sorted(r['units'])):5s} {r['n']:4d} {r['cue']:+.3f} {r['y']} "
              f"{p0:.3f} {p1_:.3f} {gi:+.4f}")
    print("leave-one-year-out (train all other years <=2015-03, presence rows <=2015-03-31):")
    for y in sorted({d.year for d in codas if d <= RESERVED[1]}):
        m = build(log, codas, clan, dev, +1,
                  lambda d, kind, y=y: d <= RESERVED[1] and d.year != y,
                  lambda d, kind, y=y: d.year == y and d <= RESERVED[1], RESERVED[1])
        if m["test"]:
            g = score(m, m["test"])[0]
            print(f"  {y}: test dates={len(m['test'])} +{sum(r['y'] for r in m['test'])} "
                  f"b={m['b']:+.3f} gain={g:+.4f}")
    print("drop one dominant caller unit from reserved scoring (frozen model):")
    for u in sorted({r["dom"] for r in fw["test"]}):
        sub = [r for r in fw["test"] if r["dom"] != u]
        print(f"  without {u}: dates={len(sub)} gain={score(fw, sub)[0]:+.4f}")
    sub = [r for r in fw["test"] if len(r["units"]) == 1]
    print(f"single-unit reserved dates only: dates={len(sub)} gain={score(fw, sub)[0]:+.4f}")
    s01dev = [r for r in fw["test"] if r["d"] >= dt.date(2014, 1, 1)]
    print(f"S01 dialogue development dates only: dates={len(s01dev)} gain={score(fw, s01dev)[0]:+.4f}")
    no_s01 = [r for r in fw["test"] if r["d"] < dt.date(2014, 1, 1)]
    print(f"reserved without S01 dialogue dates: dates={len(no_s01)} gain={score(fw, no_s01)[0]:+.4f}")
    for lab, pr, cn in (("UNK counted as a recipient", read_presence(a.presence, True), None),
                        ("-NOISE codas in the share", None, True)):
        lg = Log(pr) if pr else log
        cd, cl = read_codas(a.codas, include_noise=bool(cn)) if cn else (codas, clan)
        dv = unit_deviations(cd, cl) if cn else dev
        m = build(lg, cd, cl, dv, +1, train, reserved, TRAIN_END)
        summarize(f"{lab} (b={m['b']:+.3f})", m, m["test"])


if __name__ == "__main__":
    main()
