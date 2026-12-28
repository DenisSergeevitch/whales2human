"""Own coda in a deep pause of regular clicks -> regular clicks start again within 30 s.

Rules: plan.md in this folder. Writes its own results file.

python3 -I experiments/caller-pause-resume/score.py --repo . --s06 "$D/S06" \
    --s19a "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" --clall "$D/S429C/clall.txt" \
    --out experiments/caller-pause-resume/score.txt
"""
import argparse, csv, glob, hashlib, os, re, sys
from datetime import datetime, timedelta
import numpy as np

DEV = {"sw14_106", "sw14_114", "sw14_119", "sw15_061", "sw15_078", "sw15_085", "sw15_090"}
LATER = {"sw15_091", "sw15_097", "sw15_100", "sw16_103", "sw16_115", "sw16_133", "sw16_134"}
CLALL_NAME = {"sw16_134a": "sw16_134ad"}   # dated note 2026-12-26 in plan.md: the Dominica tag is listed as 134ad
GRID, HORIZON, LAMBDA, SEED = 5, 30, 1.0, 20261226
FEATS = ["depth/100", "vz", "ln_elapsed", "ln_pause", "ln1p_clicks120", "ln_maxdepth", "heard"]

out_lines = []
def say(*a):
    s = " ".join(str(x) for x in a)
    out_lines.append(s)
    print(s)


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def depths(folder, repo):
    sys.path.insert(0, os.path.join(repo, "tools"))
    import s06
    out = {}
    for f in sorted(glob.glob(os.path.join(folder, "sw*prh*.mat"))):
        tag = re.match(r"sw\d\d_\d+[a-z]", os.path.basename(f)).group(0)
        m = s06.loadmat(f, variable_names=["p", "fs"], repair=["faults", "end"])
        rate, p = float(m["fs"].ravel()[0]), m["p"].ravel().astype(float)
        z = p[np.round(np.arange(int((len(p) - 1) / rate)) * rate).astype(int)]
        if tag == "sw15_091a":
            z = np.r_[z[:6433], np.full(11, z[6432]), z[6433:]]
        if tag == "sw15_078c":
            z = z[:16346]
        out[tag] = (z, f)
    return out


def rows(table):
    R = {}
    for r in csv.DictReader(open(table, encoding="utf-8")):
        if not r["Focal"]:
            continue
        tag = "sw%s_%s" % (r["Date"][-2:], r["Tag"].removeprefix("sw"))
        R.setdefault(tag, []).append(dict(t=float(r["TsTo"]), dur=float(r["Duration"]), own=float(r["Focal"]) == 1,
                                          n=int(float(r["nClicks"])), on=r["TagOnTime"]))
    return R


def clicks(table, tags):
    want = {CLALL_NAME.get(t, t): t for t in tags}
    out = {t: [] for t in tags}
    with open(table) as f:
        next(f)
        for line in f:
            _, t, tag, z = line.split()[:4]
            tag = tag.strip('"')
            if tag in want and z != "NA":
                t = float(t)
                out[want[tag]].append((t + 11 * (tag == "sw15_091a" and t > 6433), float(z)))
    return {t: np.array(sorted(v)).reshape(-1, 2) for t, v in out.items()}


def build(tag, z, R, K, pause_min=10, depth_min=100, cue_win=10):
    """Grid rows for one tag. Returns dict of arrays."""
    own = np.array(sorted(r["t"] for r in R if r["own"]))
    heard = np.array(sorted(r["t"] for r in R if not r["own"]))
    allr = np.array([r["t"] for r in R])
    k = K[:, 0]
    keep = np.ones(len(k), bool)
    for r in R:
        keep &= ~((k >= r["t"] - .05) & (k <= r["t"] + r["dur"] + .05))
    removed = int((~keep).sum())
    k = k[keep]
    n = len(z)
    lo, hi = allr.min(), allr.max()
    # dive start for each second: last second <= 10 m before it, or -1
    shallow = z <= 10
    last_sh = np.where(shallow, np.arange(n), -1)
    last_sh = np.maximum.accumulate(last_sh)
    out = []
    for t in range(GRID, n, GRID):
        if t < lo or t > hi or t - 120 < 0 or t + HORIZON > n - 1:
            continue
        if z[t] < depth_min or shallow[t]:
            continue
        ds = last_sh[t]
        if ds < 0:
            continue
        j = np.searchsorted(k, t, side="right")   # clicks <= t
        if j == 0 or k[j - 1] <= ds:
            continue
        lastc = k[j - 1]
        L = t - lastc
        if L < pause_min or L > 600:
            continue
        y = int(np.searchsorted(k, t + HORIZON, side="right") > j)
        o = int(((own > t - cue_win) & (own <= t)).any()) if len(own) else 0
        h = int(((heard > t - cue_win) & (heard <= t)).any()) if len(heard) else 0
        c120 = j - np.searchsorted(k, t - 120, side="right")
        x = [z[t] / 100, (z[t] - z[t - 10]) / 10, np.log(t - ds), np.log(L), np.log1p(c120),
             np.log(z[ds:t + 1].max()), h]
        out.append((t, lastc, y, o, x))
    return out, removed, (lo, hi)


def fit(X, y, lam=LAMBDA):
    Xa = np.c_[np.ones(len(X)), X]
    w = np.zeros(Xa.shape[1])
    P = lam * np.eye(Xa.shape[1]); P[0, 0] = 0
    for _ in range(100):
        p = 1 / (1 + np.exp(-Xa @ w))
        g = Xa.T @ (p - y) + P @ w
        if np.abs(g).max() < 1e-9:
            break
        Hm = (Xa * (p * (1 - p))[:, None]).T @ Xa + P
        w -= np.linalg.solve(Hm, g)
    return w


def loglik(w, X, y):
    p = 1 / (1 + np.exp(-np.c_[np.ones(len(X)), X] @ w))
    p = np.clip(p, 1e-12, 1 - 1e-12)
    return y * np.log(p) + (1 - y) * np.log(1 - p)


def assemble(G):
    """G: list of (tag, rows). Returns arrays."""
    T, E, Y, O, X, TAG = [], [], [], [], [], []
    for tag, rs in G:
        for t, lastc, y, o, x in rs:
            T.append(t); E.append(f"{tag}:{lastc:.4f}"); Y.append(y); O.append(o); X.append(x); TAG.append(tag)
    return dict(t=np.array(T), ep=np.array(E), y=np.array(Y, float), o=np.array(O, float),
                X=np.array(X, float).reshape(-1, len(FEATS)), tag=np.array(TAG))


def run(D, R, K, tags, say_detail=False, drop_dual=None, fit_skip=(), **kw):
    per = {}
    for tag in tags:
        rs, removed, span = build(tag, D[tag][0], R[tag], K[tag], **kw)
        per[tag] = rs
    dev = assemble([(t, per[t]) for t in tags if t[:8] in DEV and t not in fit_skip])
    lat = assemble([(t, per[t]) for t in tags if t[:8] in LATER])
    if drop_dual is not None:
        bad = np.array([(tg, tt) in drop_dual for tg, tt in zip(lat["tag"], lat["t"])], bool)
        for key in lat:
            lat[key] = lat[key][~bad]
    mu, sd = dev["X"].mean(0), dev["X"].std(0)
    sd[sd == 0] = 1
    Zd, Zl = (dev["X"] - mu) / sd, (lat["X"] - mu) / sd
    wr = fit(Zd, dev["y"])
    wf = fit(np.c_[Zd, dev["o"]], dev["y"])
    g = loglik(wf, np.c_[Zl, lat["o"]], lat["y"]) - loglik(wr, Zl, lat["y"])
    return dict(dev=dev, lat=lat, wr=wr, wf=wf, g=g, Zl=Zl, per=per)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True); ap.add_argument("--s06", required=True)
    ap.add_argument("--s19a", required=True); ap.add_argument("--clall", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    say("caller-pause-resume score.py")
    say("inputs sha256:")
    say(" ", sha(a.s19a), os.path.basename(a.s19a))
    say(" ", sha(a.clall), os.path.basename(a.clall))
    D = depths(a.s06, a.repo)
    for tag, (z, f) in sorted(D.items()):
        say(" ", sha(f), os.path.basename(f))
    R = rows(a.s19a)
    tags = sorted(t for t in R if t in D)
    say("S19A tags without depth:", sorted(set(R) - set(D)))
    K = clicks(a.clall, tags)
    say("\nPer tag: group, clicks, median |S06-clall| depth m, clicks beyond depth record, clicks inside codas, own rows, grid rows, cue rows")
    use = []
    for tag in tags:
        z, k = D[tag][0], K[tag]
        if not len(k):
            say(f"  {tag} no clicks, left out"); continue
        beyond = int((k[:, 0] >= len(z) - 1).sum())
        kk = k[k[:, 0] < len(z) - 1]
        off = float(np.median(np.abs(z[kk[:, 0].astype(int)] - kk[:, 1])))
        grp = "dev" if tag[:8] in DEV else "later"
        rs, removed, span = build(tag, z, R[tag], k)
        nown = sum(r["own"] for r in R[tag])
        flag = ""
        if off > 20:
            flag = " LEFT OUT (depth check)"
        else:
            use.append(tag)
        say(f"  {tag} {grp:5s} {len(k):6d} {off:6.2f} {beyond:5d} {removed:4d} own {nown:4d} grid {len(rs):5d} cue {sum(r[3] for r in rs):4d}{flag}")
    K2 = {t: K[t] for t in use}
    res = run(D, R, K2, use)
    dev, lat = res["dev"], res["lat"]
    say(f"\nDevelopment: {len(dev['y'])} grid rows, {int(dev['o'].sum())} cue rows, {len(set(dev['ep']))} pause episodes, Y share {dev['y'].mean():.4f}")
    say("Dev cue rows: Y=1 %d, Y=0 %d" % (int(dev['y'][dev['o'] == 1].sum()), int((1 - dev['y'][dev['o'] == 1]).sum())))
    say("Rival coefficients (intercept, " + ", ".join(FEATS) + "):", " ".join(f"{v:+.4f}" for v in res["wr"]))
    say("Full coefficients (+ own coda last):", " ".join(f"{v:+.4f}" for v in res["wf"]))
    say(f"Fitted sign of the own-coda term on development: {'positive (restart sooner)' if res['wf'][-1] > 0 else 'negative (restart later)'}")

    # dual-credit check on later cue rows
    def abs_time(r):
        h, m, s = (int(x) for x in r["on"].split(":"))
        return h * 3600 + m * 60 + s + r["t"]
    dual_codas = set()
    for tag in use:
        for r in R[tag]:
            if not r["own"] or not r["on"]:
                continue
            for other in R:
                if other == tag or other[:8] != tag[:8]:
                    continue
                for q in R[other]:
                    if q["own"] and q["on"] and q["n"] == r["n"] and abs(abs_time(q) - abs_time(r)) <= 5:
                        dual_codas.add((tag, r["t"]))
    dual_rows = set()
    for tag in use:
        for t, lastc, y, o, x in res["per"][tag]:
            if o and any(tg == tag and t - 10 < tt <= t for tg, tt in dual_codas):
                dual_rows.add((tag, t))
    say(f"\nOwn codas also credited (Focal=1, same nClicks, within 5 s on TagOnTime+TsTo) to another tag of the same date: {len(dual_codas)}; cue grid rows touched: dev {sum(1 for tg, t in dual_rows if tg[:8] in DEV)}, later {sum(1 for tg, t in dual_rows if tg[:8] in LATER)}")

    # gate
    lo_ = lat["o"] == 1
    dates_cue = sorted({tg[:8] for tg in lat["tag"][lo_]})
    n1, n0 = int(lat["y"][lo_].sum()), int((1 - lat["y"][lo_]).sum())
    say(f"\nGATE: later cue rows {int(lo_.sum())} (need >=20), dates with cue rows {len(dates_cue)} {dates_cue} (need >=3), cue Y=1 {n1}, Y=0 {n0} (need >=5 each)")
    gate = lo_.sum() >= 20 and len(dates_cue) >= 3 and n1 >= 5 and n0 >= 5
    say("GATE:", "passed" if gate else "FAILED -> inconclusive")

    g = res["g"]
    G = g.sum()
    say(f"\nLater: {len(lat['y'])} grid rows, {len(set(lat['ep']))} pause episodes, Y share {lat['y'].mean():.4f}")
    say(f"Later cue rows: observed Y share {lat['y'][lo_].mean():.4f}; without cue {lat['y'][~lo_].mean():.4f}")
    Zl = res["Zl"]
    pr = 1 / (1 + np.exp(-np.c_[np.ones(len(Zl)), Zl] @ res["wr"]))
    pf = 1 / (1 + np.exp(-np.c_[np.ones(len(Zl)), Zl, lat["o"]] @ res["wf"]))
    say(f"Later cue rows: mean predicted Y, rival {pr[lo_].mean():.4f}, full {pf[lo_].mean():.4f}")
    say(f"G (nats, full - rival, all later rows) = {G:+.4f}; over cue rows {g[lo_].sum():+.4f}; over other rows {g[~lo_].sum():+.4f}")
    # bootstrap over pause episodes
    eps = lat["ep"]
    uniq, inv = np.unique(eps, return_inverse=True)
    ge = np.bincount(inv, weights=g)
    rng = np.random.default_rng(SEED)
    B = np.array([ge[rng.integers(0, len(ge), len(ge))].sum() for _ in range(2000)])
    blo, bhi = np.percentile(B, [2.5, 97.5])
    say(f"Bootstrap over {len(ge)} pause episodes: 95% interval {blo:+.4f} to {bhi:+.4f}")
    # per date
    pos = 0
    say("Per later date: rows, cue rows, G")
    for d in sorted({tg[:8] for tg in lat["tag"]}):
        m = np.array([tg[:8] == d for tg in lat["tag"]])
        nc = int(lat["o"][m].sum())
        say(f"  {d} {int(m.sum()):5d} {nc:4d} {g[m].sum():+.4f}")
        if nc and d in dates_cue:
            pos += g[m].sum() > 0
    need = 3 if len(dates_cue) <= 4 else int(np.ceil(0.75 * len(dates_cue)))
    say(f"Dates with cue rows and G>0: {pos} of {len(dates_cue)} (need {need})")
    # rotation null
    rng = np.random.default_rng(SEED)
    rot = []
    later_tags = [t for t in use if t[:8] in LATER]
    idx = {t: np.flatnonzero(lat["tag"] == t) for t in later_tags}
    for _ in range(1000):
        o2 = lat["o"].copy()
        for t in later_tags:
            own = np.array([r["t"] for r in R[t] if r["own"]])
            if not len(own) or not len(idx[t]):
                continue
            allr = np.array([r["t"] for r in R[t]])
            lo, hi = allr.min(), allr.max()
            sh = rng.uniform(0, hi - lo)
            o3 = lo + (own - lo + sh) % (hi - lo)
            tt = lat["t"][idx[t]]
            o2[idx[t]] = [((o3 > x - 10) & (o3 <= x)).any() for x in tt]
        gg = loglik(res["wf"], np.c_[Zl, o2], lat["y"]) - loglik(res["wr"], Zl, lat["y"])
        rot.append(gg.sum())
    rot = np.array(rot)
    prot = (1 + (rot >= G).sum()) / (1 + len(rot))
    say(f"Rotation null: G larger or equal in {(rot >= G).sum()} of 1000 rotations, p = {prot:.4f}; rotated G median {np.median(rot):+.4f}")

    c1, c2, c3, c4 = G > 0, blo > 0, pos >= need, prot <= .05
    say(f"\nPASS RULE: (1) G>0 {c1}; (2) bootstrap lower bound>0 {c2}; (3) dates {c3}; (4) rotation p<=.05 {c4}")
    verdict = "INCONCLUSIVE (gate)" if not gate else ("HELD" if (c1 and c2 and c3 and c4) else "NOT HELD")
    say("VERDICT:", verdict)

    say("\nSensitivities (do not decide): G, later cue rows, fitted own-coda slope")
    for name, kw, extra in [("S1 pause >=20 s", dict(pause_min=20), {}), ("S2 depth >=200 m", dict(depth_min=200), {}),
                            ("S3 cue window 20 s", dict(cue_win=20), {}),
                            ("S4 fit without sw15_061b", {}, dict(fit_skip=("sw15_061b",))),
                            ("S5 drop dual-credit cue rows", {}, dict(drop_dual=dual_rows))]:
        r2 = run(D, R, K2, use, **kw, **extra)
        say(f"  {name}: G {r2['g'].sum():+.4f}, cue rows {int(r2['lat']['o'].sum())}, slope {r2['wf'][-1]:+.4f}")
    for d in dates_cue:
        m = np.array([tg[:8] != d for tg in lat["tag"]])
        say(f"  S6 without {d}: G {g[m].sum():+.4f}")
    with open(a.out, "w") as f:
        f.write("\n".join(out_lines) + "\n")


if __name__ == "__main__":
    main()
