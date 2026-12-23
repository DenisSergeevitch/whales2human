import sys, json, warnings, itertools
from pathlib import Path
import numpy as np, rdata
from scipy.optimize import minimize, minimize_scalar
from scipy.special import expit
warnings.simplefilter("ignore")

GROUPS = {"241": ("241a", "241b"), "244": ("244a", "245a"), "255": ("255b", "255c"), "259": ("259a", "259b")}
STEP = np.log(1.5)


def load(root):
    d = rdata.read_rda(str(Path(root) / "S160W" / "Supplementary_data.Rdata"))
    m = d["mtab"].assign(base=np.asarray(d["fitBool_baseline"], bool))
    tags = {}
    for name in sorted({t for p in GROUPS.values() for t in p}):
        g = m[m.ind == "sw19_" + name]
        t, dep, f, b = (g[c].to_numpy(float) for c in ("datetime", "depth_first", "fluken", "BUZZ_pres"))
        assert np.all(np.abs(np.diff(t) - 60) < 1e-3)
        tags[name] = dict(t=t, d=dep, f=f, b=b, ok=g.base.to_numpy(bool) & np.isfinite(dep), buzz=(b == 0) | (b == 1))
    return tags


def ready(T, i):
    return i >= 5 and T["ok"][i - 5:i + 1].all() and np.isfinite(T["f"][i - 5:i]).all() and T["buzz"][i - 5:i].all()


def movement(T, i):
    d, f = T["d"], T["f"]
    return [*f[i - 5:i], np.median(f[i - 3:i]), d[i], d[i] - d[i - 1], d[i - 1] - d[i - 2], d[i] - d[i - 5]]


def earlier(B, i, u):
    k = np.searchsorted(B["t"], u - 60 + 1e-6, side="right") - 1
    if k < 5 or not (B["ok"][k - 5:k].all() and np.isfinite(B["f"][k - 5:k]).all()):
        return None
    f, m = B["f"], np.median(B["f"][k - 5:k - 2])
    return None if f[k - 3] > m else int(f[k - 2] > m and f[k - 1] > m)


def cases(tags, group, shift=0):
    x, y = GROUPS[group]
    T = {x: dict(tags[x], t=tags[x]["t"] + shift), y: tags[y]}
    rows, exc = [], {}
    def drop(why):
        exc[why] = exc.get(why, 0) + 1
    for a, b in ((x, y), (y, x)):
        A, B = T[a], T[b]
        for i in range(len(B["t"])):
            t = B["t"][i]
            if not ready(B, i):
                drop("1 B history or baseline"); continue
            if B["d"][i] < 100:
                drop("2 B shallower than 100 m"); continue
            j = np.searchsorted(A["t"], t - 30 + 1e-6, side="right") - 1
            if j < 0 or t - A["t"][j] >= 90 or not ready(A, j):
                drop("3 A history or baseline"); continue
            if A["b"][j - 3:j - 1].any():
                drop("4 A buzz start in the two minutes before cue bin"); continue
            m, X = np.median(B["f"][i - 3:i]), int(A["b"][j - 1])
            if B["f"][i - 1] > m:
                drop("5 B last count already above median"); continue
            if i + 1 >= len(B["t"]) or not np.isfinite(B["f"][i:i + 2]).all():
                drop(f"6 outcome count missing, X={X}"); continue
            if not B["ok"][i + 1]:
                drop(f"7 second minute outside baseline, X={X}"); continue
            u = A["t"][j]
            H = [*movement(B, i), B["b"][i - 1], B["b"][i - 5:i].mean()]
            gap = A["d"][j] - B["d"][i]
            C = [*H, *movement(A, j), A["b"][j - 5], A["b"][j - 4], gap, abs(gap), t - u]
            up = B["f"][i:i + 2] > m
            rows.append(dict(group=group, dir=a + ">" + b, t=t, H=H, C=C, X=X, Y=int(up.all()), first=int(up[0]),
                             flat=B["f"][i - 1] <= B["f"][i - 2], early=earlier(B, i, u)))
    return rows, exc


def fit(X, y):
    mu, sd = X.mean(0), X.std(0)
    sd = np.where(sd == 0, 1, sd)
    Z = np.c_[np.ones(len(X)), (X - mu) / sd]
    pen = np.r_[0, np.full(X.shape[1], 5.)]
    def obj(w):
        e = Z @ w
        return np.logaddexp(0, e).sum() - y @ e + (pen * w * w).sum(), Z.T @ (expit(e) - y) + 2 * pen * w
    w = minimize(obj, np.zeros(Z.shape[1]), jac=True, method="BFGS", options=dict(gtol=1e-8, maxiter=5000)).x
    for _ in range(20):
        p = expit(Z @ w)
        w = w - np.linalg.solve((Z * (p * (1 - p))[:, None]).T @ Z + 2 * np.diag(pen), obj(w)[1])
    assert np.abs(obj(w)[1]).max() < 1e-7
    return lambda Q: np.c_[np.ones(len(Q)), (Q - mu) / sd] @ w


def col(rows, k):
    return np.array([r[k] for r in rows], float)


def loss(eta, y):
    return np.logaddexp(0, eta) - y * eta


def by_group(v, g, keep=None):
    keep = np.ones(len(v), bool) if keep is None else keep
    return {k: float(v[keep & (g == k)].mean()) if (keep & (g == k)).any() else float("nan") for k in GROUPS}


def mean(d):
    return float(np.mean(list(d.values())))


def rates(rows, key):
    out = {}
    for x in (0, 1):
        s = [r for r in rows if r["X"] == x]
        out[f"X={x}"] = dict(n=len(s), events=sum(r[key] for r in s), rate=float(np.mean([r[key] for r in s])))
    diffs = []
    for g in GROUPS:
        v = [[r[key] for r in rows if r["group"] == g and r["X"] == x] for x in (0, 1)]
        if v[0] and v[1]:
            diffs.append(np.mean(v[1]) - np.mean(v[0]))
    out["pooled_difference"] = out["X=1"]["rate"] - out["X=0"]["rate"]
    out["group_mean_difference"] = float(np.mean(diffs)); out["groups"] = len(diffs)
    return out


def main(root):
    tags = load(root)
    built = {g: cases(tags, g) for g in GROUPS}
    rows = [r for g in GROUPS for r in built[g][0]]
    g, X, Y = np.array([r["group"] for r in rows]), col(rows, "X"), col(rows, "Y")
    H, C = col(rows, "H"), col(rows, "C")
    eH, eC, q, shifted = np.zeros(len(Y)), np.zeros(len(Y)), np.zeros(len(Y)), {-20: {}, 20: {}}
    for k in GROUPS:
        tr = g != k
        fH, fC, fq = fit(H[tr], Y[tr]), fit(C[tr], Y[tr]), fit(C[tr], X[tr])
        eH[~tr], eC[~tr], q[~tr] = fH(H[~tr]), fC(C[~tr]), expit(fq(C[~tr]))
        for s in shifted:
            r, _ = cases(tags, k, s)
            c, y, x = col(r, "C"), col(r, "Y"), col(r, "X")
            e = fC(c)
            shifted[s][k] = float((loss(e, y) - loss(e + STEP * (x - expit(fq(c))), y)).mean())
    res = X - q
    eta = dict(H=eH, C=eC, F=eC + STEP * res, opposite=eC - STEP * res)
    L = {k: by_group(loss(e, Y), g) for k, e in eta.items()}
    M = {k: mean(v) for k, v in L.items()}
    gain = {k: L["C"][k] - L["F"][k] for k in GROUPS}
    best = minimize_scalar(lambda w: mean(by_group(loss(eC + w * res, Y), g)), bounds=(0, 10), method="bounded", options=dict(xatol=1e-8))
    w_best = best.x if best.fun < M["C"] else 0.
    drops = {k: float(np.mean([gain[h] for h in GROUPS if h != k])) for k in GROUPS}
    flat = np.array([r["flat"] for r in rows])
    diff = loss(eta["C"], Y) - loss(eta["F"], Y)
    flat_gain = mean(by_group(diff, g, flat))

    strata = {}
    for n, r in enumerate(rows):
        strata.setdefault((r["dir"], int(r["t"] // 3600)), []).append(n)
    rng, observed, hits = np.random.default_rng(241), mean(gain), 0
    idx = [np.array(v) for v in strata.values()]
    lossC = loss(eC, Y)
    for _ in range(1999):
        z = res.copy()
        for v in idx:
            z[v] = np.roll(res[v], rng.integers(len(v)))
        hits += mean(by_group(lossC - loss(eC + STEP * z, Y), g)) >= observed - 1e-15
    p = (hits + 1) / 2000
    boot = [np.mean(c) for c in itertools.product(gain.values(), repeat=4)]

    per = {k: dict(scored=int((g == k).sum()), starts=int(X[g == k].sum()), comparisons=int((1 - X[g == k]).sum()), positives=int(Y[g == k].sum()),
                   start_positives=int((X * Y)[g == k].sum())) for k in GROUPS}
    good = [k for k, v in per.items() if v["starts"] >= 5 and v["comparisons"] >= 10 and v["positives"] >= 5]
    save = {k: (M[k] - M["F"]) / M[k] for k in ("H", "C")}
    wins = sum(v > 0 for v in gain.values())
    retire = [f"saves {100 * save[k]:.3f}% against {k} (<1%)" for k in save if save[k] < .01]
    if wins < 3: retire.append(f"wins against C on {wins} groups")
    if gain["241"] <= 0: retire.append("does not improve 241")
    checks = dict(drop_one=min(drops.values()) > 0, nonrising=flat_gain > 0, minus20=mean(shifted[-20]) > 0, plus20=mean(shifted[20]) > 0, rotation=p <= .05)
    if X.sum() < 50 or len(good) < 3 or "241" not in good: verdict, why = "inconclusive", "support rule not met"
    elif retire: verdict, why = "fails", "Retirement rule: " + "; ".join(retire)
    elif not all(checks.values()): verdict, why = "inconclusive", "missed: " + ", ".join(k for k, v in checks.items() if not v)
    else: verdict, why = "supported or holds", "all candidate checks met"
    early = [r for r in rows if r["early"] is not None]
    dirs = {}
    for r in rows:
        c = dirs.setdefault(r["dir"], dict(scored=0, starts=0, positives=0)); c["scored"] += 1; c["starts"] += r["X"]; c["positives"] += r["Y"]
    exc = {}
    for k in GROUPS:
        for why_, n in built[k][1].items():
            exc.setdefault(why_, dict(total=0))[k] = n; exc[why_]["total"] += n
    first = [r for r in rows if r["first"]]
    counts = dict(b_boundaries=len(rows) + sum(v["total"] for v in exc.values()), scored=len(rows), starts=int(X.sum()), comparisons=int((1 - X).sum()),
                  positives=int(Y.sum()), by_group=per, by_direction=dirs, supported_groups=good, exclusions=dict(sorted(exc.items())),
                  first_minute_rises={f"X={x}": dict(rises=sum(r["X"] == x for r in first), not_persisting=sum(r["X"] == x and not r["Y"] for r in first)) for x in (0, 1)},
                  nonrising=int(flat.sum()), rotation_strata=len(strata), early_eligible=len(early))
    scores = dict(log_loss=M, log_loss_by_group=L, saving_fraction=save, gain_C_minus_F=observed, gain_by_group=gain, H_minus_F_by_group={k: L["H"][k] - L["F"][k] for k in GROUPS},
                  best_weight=float(w_best), best_weight_loss=float(min(best.fun, M["C"])), gain_without_group=drops, nonrising_gain=flat_gain,
                  shifted_gain={str(s): dict(mean=mean(v), **v) for s, v in shifted.items()}, rotation_p=p,
                  resampling_95=[float(v) for v in np.quantile(boot, [.025, .975])], later_rates=rates(rows, "Y"),
                  earlier_rates=rates(early, "early"), later_rates_on_early_rows=rates(early, "Y"))
    if "--cases" in sys.argv:
        for n, r in enumerate(rows):
            print(r["dir"], round(r["t"], 1), r["X"], r["Y"], f"{q[n]:.4f}", *(f"{expit(e[n]):.4f}" for e in eta.values()))
    print(json.dumps(dict(counts=counts, scores=scores, verdict=verdict, verdict_reason=why, checks={k: bool(v) for k, v in checks.items()}, blocked=None, saw_published_result=False), indent=1))


main(sys.argv[1])
