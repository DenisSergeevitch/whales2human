"""Independent second implementation of experiments/sudden-move-plan.md.
Written by a separate agent from the plan alone, without reading sudden_move.py.
Run: python -I experiments/sudden_move_check.py "$D"
"""
import csv, collections, datetime, hashlib, math, sys
from pathlib import Path
import numpy as np
from scipy.io import loadmat
from scipy.optimize import minimize

D = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.home() / "whales2human-inputs"
FS = 10
SEED = 12345  # own seed (deliberately not the plan's)
DEV = ["106a", "106b", "119a", "119b", "078a", "078b", "078c", "090a", "090b"]
TRANSFER = ["091a", "091b", "100a", "100b"]
ABSENT = ["061b", "085a", "114b"]
FLAGS = {"061b": 26830, "078a": 35600, "085a": 34260, "090b": 32485, "106a": 30655,
         "106b": 32175, "114b": 23390, "119a": 33470, "119b": 31620}
LAM = 1.0

def k(t):
    return int(math.floor(t * FS + 1e-9))

# ---------------- S01 rows ----------------
rows = []
with open(D / "S01/sperm-whale-dialogues.csv", newline="") as f:
    for i, r in enumerate(csv.DictReader(f)):
        n = int(r["nClicks"])
        icis = np.array([float(r[f"ICI{j}"]) for j in range(1, n)])
        clicks = float(r["TsTo"]) + np.concatenate([[0.0], np.cumsum(icis)])
        rows.append(dict(i=i, rec=r["REC"], tag=r["REC"][2:6], n=n, icis=icis,
                         role=int(r["Whale"]), clicks=clicks, ts=clicks[0], te=clicks[-1]))
by_tag = collections.defaultdict(list)
for r in rows:
    by_tag[r["tag"]].append(r)

# ---------------- dates ----------------
def pdate(s):
    s = s.strip().replace("/", "-")
    d, m, y = s.split("-")
    return datetime.date(int(y), int(m), int(d))
cdate = {}
with open(D / "S01/DominicaCodas.csv", newline="", encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        cdate[r["codaNUM2018"]] = r["Date"]
tagdates = collections.defaultdict(set)
with open(D / "S19A/dswp-2014-2016-retagged-maor-2025.csv", newline="") as f:
    for r in csv.DictReader(f):
        c = r["codaNUM2018"]
        if c in cdate:
            tagdates[r["Tag"][2:]].add(pdate(cdate[c]))
def tag_date(t):
    s = tagdates.get(t, set())
    return next(iter(s)) if len(s) == 1 else None

# ---------------- cross-view duplicates ----------------
flagged = set()
date_groups = collections.defaultdict(list)
for t in by_tag:
    dt = tag_date(t)
    if dt is not None:
        date_groups[dt].append(t)
for dt, tags in date_groups.items():
    own = [r for t in tags for r in by_tag[t] if r["role"] == 1]
    byn = collections.defaultdict(list)
    for r in own:
        byn[r["n"]].append(r)
    for grp in byn.values():
        for a in range(len(grp)):
            for b in range(a + 1, len(grp)):
                x, y = grp[a], grp[b]
                if x["tag"] != y["tag"] and np.all(np.abs(x["icis"] - y["icis"]) <= 0.002 + 1e-12):
                    flagged.add(x["i"]); flagged.add(y["i"])
flag_clicks = collections.defaultdict(list)
for r in rows:
    if r["i"] in flagged:
        flag_clicks[r["tag"]].extend(r["clicks"].tolist())
flag_clicks = {t: np.sort(v) for t, v in flag_clicks.items()}

# ---------------- sensors ----------------
expected = {}
for line in open(Path(__file__).with_name("inputs.sha256")):
    h, name = line.split()
    if name.startswith("S06/"):
        expected[name[4:]] = h
def year(t):
    return "sw14" if t[:3] in ("106", "119", "114") else "sw15"
sensors = {}
for t in DEV + TRANSFER:
    path = D / f"S06/{year(t)}_{t}prh10.mat"
    h = hashlib.sha256(path.read_bytes()).hexdigest()
    assert h == expected[path.name], path
    m = loadmat(path, variable_names=["A", "p", "pitch", "fs"])
    assert float(np.squeeze(m["fs"])) == FS
    A = np.asarray(m["A"], float); p = np.asarray(m["p"], float).ravel()
    pitch = np.asarray(m["pitch"], float).ravel()
    jerk = np.full(len(A), np.nan)
    jerk[1:] = FS * np.linalg.norm(np.diff(A, axis=0), axis=1)
    finite = np.isfinite(A).all(1) & np.isfinite(p) & np.isfinite(pitch)
    finite_j = finite.copy(); finite_j[1:] &= finite[:-1]; finite_j[0] = False
    tr = by_tag[t]
    lo = min(r["ts"] for r in tr) - 600
    hi = max(r["te"] for r in tr) + 600
    lo = max(lo, 0.0); hi = min(hi, (len(A) - 1) / FS)
    if t in FLAGS:
        hi = min(hi, FLAGS[t] - 30.0)
    ilo = max(int(math.ceil(lo * FS - 1e-9)), 1); ihi = int(math.floor(hi * FS + 1e-9))
    sp = jerk[ilo:ihi + 1]
    sp = sp[np.isfinite(sp)]
    sensors[t] = dict(A=A, p=p, pitch=pitch, jerk=jerk, ok=finite_j, lo=lo, hi=hi, ilo=ilo, ihi=ihi,
                      th95=float(np.percentile(sp, 95)), th99=float(np.percentile(sp, 99)),
                      ends=np.sort([r["te"] for r in tr]), n_span=len(sp))

def feats(S, m, cue_i, tag, jerk=None, p=None, pitch=None):
    """Features at moment m; only samples <= k(m) are touched."""
    kk = k(m)
    jerk = S["jerk"] if jerk is None else jerk
    p = S["p"] if p is None else p
    pitch = S["pitch"] if pitch is None else pitch
    f1 = math.log(np.mean(jerk[kk - 99:kk + 1]))
    f2 = math.log(np.max(jerk[kk - 19:kk + 1]))
    f3 = float(np.mean(p[kk - 4:kk + 1]))
    f4 = float(np.mean(np.abs(np.degrees(pitch[kk - 9:kk + 1]))))
    f5 = sum(1 for r in by_tag[tag] if r["i"] != cue_i and m - 30 <= r["te"] <= m)
    return [f1, f2, f3, f4, f5]

def outcome(S, m, th):
    kk = k(m)
    return int(np.any(S["jerk"][kk + 1:kk + 21] > th))

def need(m_list_feat, m_list_out):
    """Jerk sample index range [a, b] needed by features at moments and outcomes."""
    a = min(k(m) - 99 for m in m_list_feat)
    b = max(k(m) + 20 for m in m_list_out)
    return a, b

def in_span(S, a, b):
    return a >= S["ilo"] and b <= S["ihi"]

def finite_ok(S, a, b):
    return a >= 1 and b < len(S["jerk"]) and bool(S["ok"][a:b + 1].all())

# ---------------- eligibility ----------------
STEPS = ["absent", "no_date", "dup", "span", "nonfinite", "spacing"]
def eligibility(tags, role_sel):
    table, kept = {}, []
    for t in tags:
        cand = [r for r in by_tag[t] if role_sel(r["role"])]
        cnt = collections.Counter(); surv = []
        for r in cand:
            m0, m1 = r["ts"] - 2.1, r["te"]
            if t not in sensors:
                cnt["absent"] += 1; continue
            if tag_date(t) is None:
                cnt["no_date"] += 1; continue
            fc = flag_clicks.get(t)
            if fc is not None and np.any((fc >= m0 - 30) & (fc <= r["te"] + 2)):
                cnt["dup"] += 1; continue
            S = sensors[t]
            a, b = need([m0, m1], [m0, m1])
            if not in_span(S, a, b):
                cnt["span"] += 1; continue
            if not finite_ok(S, a, b):
                cnt["nonfinite"] += 1; continue
            surv.append(r)
        surv.sort(key=lambda r: r["ts"])
        prev = -np.inf; acc = []
        for r in surv:
            if r["ts"] - 2.1 >= prev + 2.0:
                acc.append(r); prev = r["te"]
            else:
                cnt["spacing"] += 1
        assert len(cand) == len(acc) + sum(cnt.values())
        table[t] = (len(cand), cnt, len(acc))
        kept += acc
    return table, kept

def print_table(title, table):
    print(f"\n== {title} ==")
    print("tag   cand " + " ".join(f"{s:>9}" for s in STEPS) + "  retained")
    tot = collections.Counter(); tc = tr = 0
    for t, (n, c, a) in table.items():
        print(f"{t:5} {n:5} " + " ".join(f"{c[s]:9d}" for s in STEPS) + f"  {a:8d}")
        tot.update(c); tc += n; tr += a
    print(f"{'all':5} {tc:5} " + " ".join(f"{tot[s]:9d}" for s in STEPS) + f"  {tr:8d}"
          f"   check {tc} == {tr}+{sum(tot.values())}")

# ---------------- data building ----------------
def build(cues, th_key="th95"):
    out = []
    for r in cues:
        t = r["tag"]; S = sensors[t]; m0, m1 = r["ts"] - 2.1, r["te"]
        out.append(dict(r=r, tag=t, date=tag_date(t), rec=r["rec"],
                        x0=feats(S, m0, r["i"], t), x1=feats(S, m1, r["i"], t),
                        y0=outcome(S, m0, S[th_key]), y1=outcome(S, m1, S[th_key])))
    return out

def design(items, cue=True):
    X, y = [], []
    for it in items:
        for c, x, yy in ((0, it["x0"], it["y0"]), (1, it["x1"], it["y1"])):
            X.append(x + ([c] if cue else [])); y.append(yy)
    return np.array(X, float), np.array(y, float)

def fit(X, y):
    mu = X.mean(0); sd = X.std(0); sd[sd == 0] = 1.0
    Z = (X - mu) / sd
    Z1 = np.column_stack([np.ones(len(Z)), Z])
    def obj(w):
        eta = Z1 @ w
        ll = np.sum(np.logaddexp(0, eta) - y * eta)
        g = Z1.T @ (1 / (1 + np.exp(-eta)) - y)
        # 0.5 * LAM * sum(slope^2): the same objective as the scorer's Newton fit
        # (gradient + LAM * w). An earlier version used LAM * sum(slope^2),
        # i.e. twice the scorer's penalty.
        pen = 0.5 * LAM * np.sum(w[1:] ** 2)
        gp = np.concatenate([[0], LAM * w[1:]])
        return ll + pen, g + gp
    res = minimize(obj, np.zeros(Z1.shape[1]), jac=True, method="L-BFGS-B",
                   options=dict(maxiter=5000, gtol=1e-10))
    return mu, sd, res.x

def predict(model, X):
    mu, sd, w = model
    return 1 / (1 + np.exp(-(np.column_stack([np.ones(len(X)), (X - mu) / sd]) @ w)))

def brier_gain(train, test):
    Xb, y = design(train, False); Xc, _ = design(train, True)
    Tb, yt = design(test, False); Tc, _ = design(test, True)
    bb = np.mean((predict(fit(Xb, y), Tb) - yt) ** 2)
    bc = np.mean((predict(fit(Xc, y), Tc) - yt) ** 2)
    return bb, bc, bb - bc

def lodo(items, label):
    dates = sorted({it["date"] for it in items})
    gains = {}
    print(f"\n-- LODO Brier ({label}) --")
    for d in dates:
        tr = [it for it in items if it["date"] != d]; te = [it for it in items if it["date"] == d]
        bb, bc, g = brier_gain(tr, te)
        gains[d] = g
        print(f"  {d}  n_cues={len(te):4d}  Brier base={bb:.6f} cue={bc:.6f} gain={g:+.6f}")
    mg = float(np.mean(list(gains.values())))
    print(f"  equal-weight date mean gain = {mg:+.6f}; positive on {sum(g > 0 for g in gains.values())}/{len(gains)}")
    return gains, mg

def boot(D_arr, recs, rng, B=2000):
    D_arr = np.asarray(D_arr, float)
    cl = collections.defaultdict(list)
    for d, c in zip(D_arr, recs):
        cl[c].append(d)
    keys = list(cl); sums = np.array([np.sum(cl[c]) for c in keys]); ns = np.array([len(cl[c]) for c in keys])
    stats = []
    for _ in range(B):
        idx = rng.integers(0, len(keys), len(keys))
        stats.append(sums[idx].sum() / ns[idx].sum())
    return np.percentile(stats, [2.5, 97.5])

def paired(items, label, rng, ya="y1", yb="y0"):
    Ds = [it[ya] - it[yb] for it in items]
    lo, hi = boot(Ds, [it["rec"] for it in items], rng)
    print(f"\n-- paired D ({label}): n={len(Ds)}  P(Y_a)={np.mean([it[ya] for it in items]):.4f}"
          f" P(Y_b)={np.mean([it[yb] for it in items]):.4f}  mean D={np.mean(Ds):+.4f}  95% REC-boot [{lo:+.4f}, {hi:+.4f}]")
    for d in sorted({it["date"] for it in items}):
        dd = [it[ya] - it[yb] for it in items if it["date"] == d]
        print(f"  {d}  n={len(dd):4d}  mean D={np.mean(dd):+.4f}")
    return float(np.mean(Ds)), (lo, hi)

# ---------------- leakage test ----------------
def leakage_test(items):
    rng = np.random.default_rng(1)
    n_checked = 0
    for it in items[:: max(1, len(items) // 60)]:
        r = it["r"]; t = it["tag"]; S = sensors[t]
        for m in (r["ts"] - 2.1, r["te"]):
            kk = k(m)
            A2 = S["A"].copy(); A2[kk + 1:] += rng.normal(0, 50, A2[kk + 1:].shape)
            j2 = np.full(len(A2), np.nan); j2[1:] = FS * np.linalg.norm(np.diff(A2, axis=0), axis=1)
            p2 = S["p"].copy(); p2[kk + 1:] = rng.normal(0, 500, p2[kk + 1:].shape)
            pi2 = S["pitch"].copy(); pi2[kk + 1:] = rng.normal(0, 3, pi2[kk + 1:].shape)
            assert feats(S, m, r["i"], t) == feats(S, m, r["i"], t, jerk=j2, p=p2, pitch=pi2), "LEAK"
            # sample k(m) itself must matter (sanity: the test can detect change)
            A3 = S["A"].copy(); A3[kk] += 100.0
            j3 = np.full(len(A3), np.nan); j3[1:] = FS * np.linalg.norm(np.diff(A3, axis=0), axis=1)
            assert feats(S, m, r["i"], t) != feats(S, m, r["i"], t, jerk=j3)
            n_checked += 1
    # feature 5 must not count codas finishing after m
    print(f"\nLeakage test passed: {n_checked} moments; perturbing samples > k(m) left features unchanged; "
          f"perturbing sample k(m) changed them.")

# ---------------- main ----------------
def main():
    print(f"seed={SEED}; ridge: summed log loss + 0.5*{LAM}*sum(standardized slope^2), intercept unpenalized; L-BFGS-B")
    print("dates:", {t: str(tag_date(t)) for t in DEV + TRANSFER + ABSENT})
    print(f"\nCross-view duplicates: {len(flagged)} role-1 rows flagged")
    fc = collections.Counter(rows[i]["tag"] for i in flagged)
    print("  flagged by tag:", dict(sorted(fc.items())))
    print("\nthresholds:")
    for t, S in sensors.items():
        print(f"  {t}: span [{S['lo']:.2f}, {S['hi']:.2f}] s, {S['n_span']} jerk samples, "
              f"theta95={S['th95']:.6f} theta99={S['th99']:.6f}")

    other = lambda w: w >= 2
    tab, kept = eligibility(DEV + ABSENT, other)
    print_table("Other-whale cues, development tags (incl. absent)", tab)
    ttab, tkept = eligibility(TRANSFER, other)
    print_table("Other-whale cues, transfer tags", ttab)

    rng = np.random.default_rng(SEED)
    items = build(kept)
    leakage_test(items)
    gains, mg = lodo(items, "primary, theta95")
    obsD, ci = paired(items, "primary other-coda POST-PRE", rng)
    for d in sorted({it["date"] for it in items}):
        print(f"  cues per date {d}: {sum(it['date'] == d for it in items)}")

    # rotation null
    by_t = collections.defaultdict(list)
    for it in items:
        by_t[it["tag"]].append(it)
    null = []
    rr = np.random.default_rng(SEED + 1)
    elig_counts = []
    for _ in range(999):
        Ds = []
        for t, its in by_t.items():
            S = sensors[t]
            off = rr.uniform(60, 600) * (1 if rr.random() < 0.5 else -1)
            L = S["hi"] - S["lo"]
            for it in its:
                ts = S["lo"] + ((it["r"]["ts"] - S["lo"] + off) % L)
                te = ts + (it["r"]["te"] - it["r"]["ts"])
                m0, m1 = ts - 2.1, te
                a, b = need([m0, m1], [m0, m1])
                if not (in_span(S, a, b) and finite_ok(S, a, b)):
                    continue
                Ds.append(outcome(S, m1, S["th95"]) - outcome(S, m0, S["th95"]))
        null.append(np.mean(Ds)); elig_counts.append(len(Ds))
    null = np.array(null)
    p = (1 + np.sum(null >= obsD)) / 1000
    print(f"\n-- rotation null: observed D={obsD:+.4f}; null mean={null.mean():+.4f} sd={null.std():.4f}; "
          f"eligible per rotation median={int(np.median(elig_counts))}; one-sided p={p:.3f}")

    # own-coda
    otab, okept = eligibility(DEV, lambda w: w == 1)
    print_table("Own-coda (role 1) cues, development tags", otab)
    oitems = build(okept)
    paired(oitems, "OWN-coda POST-PRE", rng)

    # already underway & lingering
    ext = []
    for it in items:
        r = it["r"]; S = sensors[it["tag"]]
        me, ml = r["ts"] - 4.1, r["te"] + 4.0
        a, b = need([me], [me, ml])
        a = min(a, k(me) + 1); b = max(b, k(ml) + 20)
        if in_span(S, a, b) and finite_ok(S, a, b):
            e = dict(it); e["ye"] = outcome(S, me, S["th95"]); e["yl"] = outcome(S, ml, S["th95"])
            ext.append(e)
    paired(ext, "already underway: PRE - EARLY(t_s-4.1)", rng, ya="y0", yb="ye")
    paired(ext, "lingering: LATE(t_e+4) - PRE", rng, ya="yl", yb="y0")
    paired(ext, "(same subset) POST - PRE", rng)

    # plan's "wearer quiet" control: no *annotated* wearer click (S01 is a partial
    # annotation; unannotated wearer clicks remain possible)
    wear = collections.defaultdict(list)
    for r in rows:
        if r["role"] == 1:
            wear[r["tag"]].extend(r["clicks"].tolist())
    wear = {t: np.array(v) for t, v in wear.items()}
    quiet = [it for it in items if not np.any((wear.get(it["tag"], np.array([])) >= it["r"]["ts"] - 2.1)
                                              & (wear.get(it["tag"], np.array([])) <= it["r"]["te"] + 2))]
    print(f"\nNo-annotated-wearer-click subset: {len(quiet)} of {len(items)} cues (wearer may still have clicked)")
    lodo(quiet, "no annotated wearer click")
    paired(quiet, "no annotated wearer click POST-PRE", rng)

    # dominant date
    cnt = collections.Counter(it["date"] for it in items)
    dom = cnt.most_common(1)[0][0]
    print(f"\nDominant date dropped: {dom} ({cnt[dom]} cues)")
    lodo([it for it in items if it["date"] != dom], "dominant date dropped")

    # threshold 99
    items99 = build(kept, "th99")
    lodo(items99, "theta99")
    paired(items99, "theta99 POST-PRE", rng)

    # transfer
    titems = build(tkept)
    bb, bc, g = brier_gain(items, titems)
    print(f"\n-- transfer (train all dev dates, test 091a/091b/100a/100b): n_cues={len(titems)} "
          f"Brier base={bb:.6f} cue={bc:.6f} gain={g:+.6f}")
    for d in sorted({it["date"] for it in titems}):
        sub = [it for it in titems if it["date"] == d]
        bb, bc, g = brier_gain(items, sub)
        print(f"  {d} n={len(sub)} gain={g:+.6f}")
    paired(titems, "transfer POST-PRE", rng)

main()
