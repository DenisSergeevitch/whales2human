import sys, json, warnings
from pathlib import Path
import numpy as np, rdata
from scipy.optimize import minimize
from scipy.special import expit
warnings.simplefilter("ignore")

PAIRS = {"241": ("241a", "241b"), "244": ("244a", "245a"), "255": ("255b", "255c"), "259": ("259a", "259b")}


def load(root):
    d = rdata.read_rda(str(Path(root) / "S160W" / "Supplementary_data.Rdata"))
    m = d["mtab"].assign(base=np.asarray(d["fitBool_baseline"], bool))
    tags = {}
    for name in sorted({t for p in PAIRS.values() for t in p}):
        g = m[m.ind == "sw19_" + name]
        t = g.datetime.to_numpy(float)
        assert np.all(np.abs(np.diff(t) - 60) < 1e-3)
        tags[name] = dict(t=t, d=g.depth_first.to_numpy(float), f=g.fluken.to_numpy(float),
                          b=g.BUZZ_pres.to_numpy(float), ok=g.base.to_numpy(bool) & np.isfinite(g.depth_first.to_numpy(float)))
    return tags


def binary(x):
    return bool(np.all((x == 0) | (x == 1)))


def lull(x):
    return int(x[:3].any() and not x[3:].any())


def cases(tags, cutoff):
    rows, exc = [], {}
    def drop(pair, why):
        exc.setdefault(why, {}).setdefault(pair, 0)
        exc[why][pair] += 1
    for pair, (x, y) in PAIRS.items():
        for a, b in ((x, y), (y, x)):
            A, B = tags[a], tags[b]
            n = len(B["t"])
            for i in range(1, n):
                if B["b"][i - 1] != 1:
                    continue
                if not B["ok"][i]:
                    drop(pair, "1 boundary outside baseline"); continue
                if B["d"][i] < 100:
                    drop(pair, "2 shallower than 100 m"); continue
                back = np.flatnonzero(B["d"][:i] <= 10)
                if not len(back):
                    drop(pair, "3 no earlier shallow boundary"); continue
                s = back[-1]
                if i - s < 5:
                    drop(pair, "4 shallow under five minutes ago"); continue
                if not (B["ok"][s:i + 1].all() and binary(B["b"][s:i]) and np.isfinite(B["f"][i - 5:i]).all()):
                    drop(pair, "5 B history incomplete"); continue
                j = np.searchsorted(A["t"], B["t"][i] - cutoff + 1e-6, side="right") - 1
                lag = B["t"][i] - A["t"][j]
                if j < 10 or lag >= cutoff + 60 - 1e-6 or not (
                        A["ok"][j - 10:j + 1].all() and binary(A["b"][j - 10:j]) and np.isfinite(A["f"][j - 5:j]).all()):
                    drop(pair, "6 A history incomplete"); continue
                ahead = np.flatnonzero(B["d"][i + 1:] <= 10)
                if not len(ahead):
                    drop(pair, "7 record ends before shallow"); continue
                e = i + 1 + ahead[0]
                if not (B["ok"][i:e + 1].all() and binary(B["b"][i:e])):
                    drop(pair, "8 follow-up incomplete"); continue
                d, f, m = B["d"], B["f"], B["b"]
                own = [i - s, d[i], d[i] - d[i - 1], d[i] - d[i - 5], max(0, d[i - 1] - d[i]), d[s:i + 1].max() - d[i],
                       f[i - 1], f[i - 5:i].mean(), m[i - 5:i - 1].sum(), m[s:i].sum()]
                D, F, M = A["d"], A["f"], A["b"]
                other = [D[j], D[j] - D[j - 1], D[j] - D[j - 5], F[j - 1], F[j - 5:j].mean(), M[j - 5:j].sum(), abs(D[j] - d[i])]
                rows.append(dict(pair=pair, dir=a + ">" + b, t=B["t"][i], own=own, other=other, lull=lull(M[j - 5:j]),
                                 old=lull(M[j - 10:j - 5]), y=int(not m[i:e].any()), rise=d[i - 1] - d[i], lag=lag))
    return rows, exc


def fit(X, y):
    mu, sd = X.mean(0), X.std(0)
    sd = np.where(sd == 0, 1, sd)
    Z = np.c_[np.ones(len(X)), (X - mu) / sd]
    pen = np.r_[0, np.ones(X.shape[1])]
    def obj(w):
        e = Z @ w
        return np.logaddexp(0, e).sum() - y @ e + .5 * (pen * w * w).sum(), Z.T @ (expit(e) - y) + pen * w
    w = minimize(obj, np.zeros(Z.shape[1]), jac=True, method="BFGS", options=dict(gtol=1e-9, maxiter=5000)).x
    for _ in range(20):
        p = expit(Z @ w)
        w = w - np.linalg.solve((Z * (p * (1 - p))[:, None]).T @ Z + np.diag(pen), Z.T @ (p - y) + pen * w)
    assert np.abs(obj(w)[1]).max() < 1e-7
    return lambda Q: expit(np.c_[np.ones(len(Q)), (Q - mu) / sd] @ w), w, sd


def run(rows):
    pair = np.array([r["pair"] for r in rows])
    y = np.array([r["y"] for r in rows], float)
    own = np.array([r["own"] for r in rows], float)
    shared = np.c_[own, np.array([r["other"] for r in rows], float)]
    X = dict(B=own, shared=shared, lull=np.c_[shared, [r["lull"] for r in rows]], decoy=np.c_[shared, [r["old"] for r in rows]])
    P = {k: np.zeros(len(y)) for k in X}
    slope, raw, both = [], [], True
    for g in PAIRS:
        tr = pair != g
        both &= 0 < y[tr].sum() < tr.sum()
        for k, M in X.items():
            f, w, sd = fit(M[tr], y[tr])
            P[k][~tr] = f(M[~tr])
            if k == "lull":
                slope.append(w[-1]); raw.append(w[-1] / sd[-1])
    return pair, y, P, slope, raw, both


def brier(pair, y, p, keep=None):
    keep = np.ones(len(y), bool) if keep is None else keep
    return {g: float(((p - y)[keep & (pair == g)] ** 2).mean()) if (keep & (pair == g)).any() else float("nan") for g in PAIRS}


def mean(v):
    return float(np.mean(list(v.values())))


def main(root):
    tags = load(root)
    rows, exc = cases(tags, 60)
    pair, y, P, slope, raw, both = run(rows)
    L = np.array([r["lull"] for r in rows]); old = np.array([r["old"] for r in rows])
    S = {k: brier(pair, y, p) for k, p in P.items()}
    gain = {k: {g: S[k][g] - S["lull"][g] for g in PAIRS} for k in ("B", "shared", "decoy")}
    drops = {g: float(np.mean([gain["shared"][h] for h in PAIRS if h != g])) for g in PAIRS}
    rows2, exc2 = cases(tags, 120)
    p2, y2, P2, sl2, _, _ = run(rows2)
    s2 = {k: brier(p2, y2, P2[k]) for k in ("shared", "lull")}
    slow = np.array([r["rise"] for r in rows]) < 10
    s3 = {k: brier(pair, y, P[k], slow) for k in ("shared", "lull")}
    older, slice_ = mean(s2["shared"]) - mean(s2["lull"]), mean(s3["shared"]) - mean(s3["lull"])

    n = {g: int((pair == g).sum()) for g in PAIRS}
    fin = {g: int(y[pair == g].sum()) for g in PAIRS}
    dirs = {}
    for r in rows:
        c = dirs.setdefault(r["dir"], dict(cases=0, finals=0, lulls=0)); c["cases"] += 1; c["finals"] += r["y"]; c["lulls"] += r["lull"]
    support = min(n.values()) >= 20 and min(fin.values()) >= 2 and L.sum() >= 20 and (L * y).sum() >= 3 and both
    retire = []
    if mean(gain["shared"]) < .001: retire.append("mean gain over shared below .001")
    if sum(v > 0 for v in gain["shared"].values()) < 3: retire.append("fewer than three pair gains")
    if np.mean(slope) <= 0: retire.append("mean lull slope nonpositive")
    rest = dict(B=mean(gain["B"]) > 0, decoy=mean(gain["decoy"]) > 0, deletions=min(drops.values()) > 0, older=older > 0, slice=slice_ > 0)
    if not support: verdict, why = "inconclusive", "support rule not met"
    elif retire: verdict, why = "fails", "Retirement rule: " + "; ".join(retire)
    elif not all(rest.values()): verdict, why = "inconclusive", "missed: " + ", ".join(k for k, v in rest.items() if not v)
    else: verdict, why = "supported or holds", "all requirements met"
    counts = dict(marked_boundaries=len(rows) + sum(sum(v.values()) for v in exc.values()), scored=len(rows), scored_by_pair=n,
                  finals=int(y.sum()), finals_by_pair=fin, by_direction=dirs, lulls=int(L.sum()), lull_finals=int((L * y).sum()),
                  lulls_by_pair={g: int(L[pair == g].sum()) for g in PAIRS}, decoy_lulls=int(old.sum()), decoy_finals=int((old * y).sum()),
                  exclusions={k: dict(total=sum(v.values()), **v) for k, v in sorted(exc.items())},
                  older_cutoff=dict(cases=len(rows2), finals=int(y2.sum()), lulls=sum(r["lull"] for r in rows2)),
                  restricted_slice=dict(cases=int(slow.sum()), finals=int(y[slow].sum()), by_pair={g: int((slow & (pair == g)).sum()) for g in PAIRS}),
                  errors_at_half={k: dict(false_final=int(((p >= .5) & (y == 0)).sum()), missed_final=int(((p < .5) & (y == 1)).sum())) for k, p in P.items()})
    scores = dict(brier={k: mean(v) for k, v in S.items()}, brier_by_pair=S, gain={k: mean(v) for k, v in gain.items()}, gain_by_pair=gain,
                  shared_gain_without_pair=drops, lull_slope_z=[float(v) for v in slope], lull_slope_raw=[float(v) for v in raw],
                  mean_lull_slope_z=float(np.mean(slope)), mean_lull_slope_raw=float(np.mean(raw)),
                  older_cutoff=dict(shared=mean(s2["shared"]), lull=mean(s2["lull"]), gain=older),
                  restricted_slice=dict(shared=mean(s3["shared"]), lull=mean(s3["lull"]), gain=slice_))
    out = dict(counts=counts, scores=scores, verdict=verdict, verdict_reason=why, blocked=None, saw_published_result=False)
    if "--cases" in sys.argv:
        for k, r in enumerate(rows):
            print(r["dir"], round(r["t"], 1), r["y"], r["lull"], *(f"{P[m][k]:.4f}" for m in P))
    print(json.dumps(out, indent=1))


main(sys.argv[1])
